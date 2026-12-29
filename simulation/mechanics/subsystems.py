"""The subsystems of a world of the action's rows and the energy that passes between them (docs/project/plans/
action_language.md, part C, step 2).

A dissipation row with `into S` names where the energy it takes from the motion goes: Lagrange-d'Alembert gives
dE/dt = -P, P = q_dot . dR/dq_dot, the Rayleigh function's power, and the subsystem S, a lumped body of heat capacity C,
takes it as internal energy, dU = P dt, its temperature T = T0 + U/C. A dissipation with no `into` puts its energy
into the surroundings, counted under None.

Each run of the system (its substep h, the shadow at h/2, the quarter run at h/4: simulation/mechanics/lagrangian_systems.py)
carries its own ledger. A substep adds the integral of P by the trapezoid with Euler-Maclaurin's end correction,
h/2 (P0 + P1) + h^2/12 (P0' - P1'), in error by order h^5 a substep, so of order four over the run as RK4 is; the
entropy the subsystem gains is C ln(T1/T0), exact for a constant C. The second law's check is on the line of A19.8:
P >= 0 at every substep's end, so the entropy produced, dU/T, is never negative.

The balance closes where E0 - E - sum U is zero: each run's residual r_h is its integration error, and the
residuals at h, h/2, h/4 give Richardson's verdict as an action watch's window does (simulation/mechanics/action_watches.py):
R_a and R_b, the order-p term eliminated, and the true residual, zero, must lie in R_b +- |R_a - R_b| where the
leading term falls by at least half from pair to pair. A labelled estimate.

Standard library, mathematics/ and physics/.
"""

from __future__ import annotations

import math

from mathematics.core.enforcement import enforce
from physics.analytical import integrators
from physics.theories import grid


class SecondLawError(ValueError):
    """A Rayleigh function that gives energy to the motion: negative entropy production (A19.8)."""


class Ledger:
    """For each run (0: main, 1: half, 2: quarter), the energy each subsystem (or None, the surroundings) has taken."""

    __slots__ = ("taken", "least_power")

    def __init__(self, runs=3):
        self.taken = [{} for _ in range(runs)]
        self.least_power = math.inf

    def add(self, system, spans):
        """Each run's substeps of the Scene's step just taken (lists of PhaseStates)."""
        for k, states in enumerate(spans):
            book = self.taken[k]
            for before, after in zip(states, states[1:]):
                h = after.t - before.t
                s0, s1 = system.to_state(before), system.to_state(after)
                system.slip = _piece(system, s0, s1)  # A19.10: a piece ending or starting at a stop
                try:
                    ends0 = system.power_rates(list(s0.q), list(s0.q_dot), s0.t)
                    ends1 = system.power_rates(list(s1.q), list(s1.q_dot), s1.t)
                finally:
                    system.slip = None
                for (into, p0, d0), (_, p1, d1) in zip(ends0, ends1):
                    # A19.8: a Rayleigh function drains energy from the motion (P >= 0), so dS = dU/T >= 0
                    enforce("A19.8", p1 >= 0.0, f"the dissipation into {into or 'the surroundings'} has the power "
                            f"{p1:.3g} W at t = {s1.t:.6g} s: it gives the motion energy, and the entropy produced "
                            "would be negative", SecondLawError)
                    self.least_power = min(self.least_power, p1)
                    book[into] = book.get(into, 0.0) + 0.5 * h * (p0 + p1) + h * h / 12.0 * (d0 - d1)


def _piece(system, s0, s1):
    """The slip's direction over a piece of a world with Coulomb's friction (A19.10): q_dot's at its start, or at its
    end where it starts at rest; None where it rests throughout, or where R is smooth."""
    if not getattr(system, "coulomb", False):
        return None
    for s in (s0, s1):
        v = [_float(x) for x in s.q_dot]
        size = math.sqrt(sum(x * x for x in v))
        if size > 0.0:
            return [x / size for x in v]
    return None


def _richardson(r1, r2, r4, p):
    """(R_b, |R_a - R_b|, ratio): the residuals at h, h/2, h/4 extrapolated (action_watches' rule)."""
    c = 2.0**p - 1.0
    r_a, r_b = r2 + (r2 - r1) / c, r4 + (r4 - r2) / c
    ratio = abs(r2 - r1) / abs(r4 - r2) if r4 != r2 else math.inf
    return r_b, abs(r_a - r_b), ratio


def report(record):
    """The subsystems of an action world's record after its run, as plain data: each subsystem's place on the grid,
    U, T and the entropy it gained; the balance's residual at h, h/2, h/4 and Richardson's verdict; or None where the
    world has no dissipation."""
    system = record.system
    ledger = getattr(record, "ledger", None)
    if ledger is None or not system.parts:
        return None
    world = system.world or {}
    theory = world.get("theory") or "newtonian"
    subsystems = {s["label"]: s for s in world.get("subsystems", [])}
    rows = []
    for name, sub in subsystems.items():
        data = sub["data"]
        c, t0 = _float(data["capacity"]), _float(data["temperature"])
        u = ledger.taken[0].get(name, 0.0)
        t1 = t0 + u / c
        rows.append({"name": name, "place": grid.Place(theory if theory in grid.tree.NODES else "newtonian",
                                                       (data.get("grain") or {}).get("text", grid.LUMPED)),
                     "capacity": c, "t0": t0, "u": u, "t": t1, "entropy": c * math.log(t1 / t0),
                     "relaxation": _float(data["relaxation"]) if data.get("relaxation") else None})
    h0 = record.history[0][2]
    phases = (record.phase, record.shadow, record.quarter)
    residuals = [_float(h0) - _float(record.hamiltonian(ph)) - sum(book.values())
                 for ph, book in zip(phases, ledger.taken)]
    p = integrators.ORDERS[record.method]
    r_b, width, ratio = _richardson(*residuals, p)
    asymptotic = ratio >= 2.0
    return {"subsystems": rows, "surroundings": ledger.taken[0].get(None, 0.0), "e0": _float(h0),
            "e": _float(record.hamiltonian(record.phase)), "residuals": residuals, "extrapolated": r_b,
            "window": width, "ratio": ratio, "order": p, "asymptotic": asymptotic,
            "closed": asymptotic and abs(r_b) <= width, "least_power": ledger.least_power}


def _float(x):
    if isinstance(x, dict) and "quantity" in x:
        return float(x["quantity"][0])
    while not isinstance(x, (float, int)):
        x = x.value
    return float(x)
