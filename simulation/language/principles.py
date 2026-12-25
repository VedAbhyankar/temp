"""The principles report of a world (section 3 of docs/project/plans/action_language.md): what its action keeps and
why, read from the ActionWorld and checked over the run.

- symmetries and what they keep (Noether): a shift in time keeps the energy E = T + U where the places hold no t,
  else the Jacobi integral h = sum q_dot dL/dq_dot - L (a bead on a turning hoop); a translation keeps the momentum
  along it; a turn about an anchor keeps the angular momentum. Each verdict is physics.analytical.noether.verdict at
  states of the run, in the proven arithmetic, and each kept quantity's drift over the run is shown beside it.
- the framework's invariance: the kinetic term 1/2 m |v|^2 with potentials of relative places only is Galilean
  invariant (every translation kept); an anchor or the planet, a field held fixed, breaks boosts (m/M small).
- well-posedness: every mass positive (the kinetic term positive definite); for a central power U ~ r^n about an
  anchor, Bertrand's theorem (closed bound orbits for n = -1 and n = 2 alone).
- the non-variational parts by name, and what they do to the kept quantities (a Rayleigh function lowers E at 2R).
- the regime: v/c over the run, G M / (r c^2) and m/M for the planet, the step's estimate.
- the assumptions, grouped as principles, limits and idealizations, by their registry ids.

report(world, scene, names) gives the sections as (title, lines); for_program(path) checks, runs and reports.

Standard library, mathematics/, physics/, the simulation's readings and the sibling modules of simulation/language.
"""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

from mathematics import numbers
from mathematics.quantity import DIMENSIONLESS, METRE, SECOND, Quantity
from physics.analytical import noether
from physics.analytical.coordinates import State
from physics.gravitation.units import G, PLANETS
from simulation import readings
from simulation.language import action, table

C = 299792458.0  # m/s, exact (SI 2019)
SAMPLES = 6  # states of the run at which each symmetry is judged


def _float(x):
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _title(identifier):
    import physics.assumptions as registry
    return next((e.title for e in registry.ASSUMPTIONS if e.id == identifier), "")


# ---- the systems and their states ------------------------------------------------------------------------------------


def _groups(world, scene, names):
    """[(label, system, states, rows-world kind)]: each group's system and states of its run as (q, q_dot, t)."""
    found = []
    if world.form is None:  # a world of the action's rows: its system stepped in the Scene
        record = scene.lagrangian_component().records.get("world") if scene is not None else None
        if record is None:  # no run: the system built from the world, judged at its start
            from simulation import action_world
            system = action_world.build(action.encode(world))
            q, q_dot = system.start
            found.append(("the world", system, [(list(q), list(q_dot), Quantity(0.0, SECOND))]))
            return found
        _RECORD["world"] = record
        found.append(("the world", record.system, _picks(record, SAMPLES)))
        return found
    for group in action.systems(world):
        start = (list(group.q), list(group.q_dot), Quantity(0.0, SECOND))
        states = [start]
        bodies = [names.get(("body", name)) if names else None for name in group.names]
        if scene is not None and all(body is not None for body in bodies):
            x, v = [], []
            for body in bodies:  # a group of Tier 2 holds every particle a pair joins, in the group's order
                end = readings.reading_of(scene, getattr(body, "id", body))
                x += list(end.x.components) if hasattr(end.x, "components") else [end.x]
                v += list(end.v.components) if hasattr(end.v, "components") else [end.v]
                if group.system.inertias:  # Tier 6 (decision A7.4): the angle and its rate
                    turning = scene.turning_of(getattr(body, "id", body))
                    x.append(Quantity.from_ends(turning["orientation"].value, turning["orientation"].lower,
                                                turning["orientation"].upper, DIMENSIONLESS))
                    v.append(Quantity.from_ends(turning["omega"].value, turning["omega"].lower,
                                                turning["omega"].upper, group.q_dot[2].dimension))
            for coordinate in group.system.coordinates.names[len(x):]:  # decision A10.3: a ring's charge and current
                current = scene.induction().rings[coordinate[:-2]].ring.current
                x.append(0.0 * current * SECOND)  # Q enters L through Q_dot alone
                v.append(current)
            states.append((x, v, Quantity(_float(scene.time), SECOND)))
        label = " and ".join(group.names) or " and ".join(group.system.coordinates.names)
        found.append((label, group.system, states))
    return found


# ---- symmetries ------------------------------------------------------------------------------------------------------


def _translation(system, axis, axes):
    """The family that shifts every free particle along `axis` by eps metres."""
    indices = [i for i, name in enumerate(system.coordinates.names)
               if name.endswith("." + action.AXIS_NAMES[axis]) and system.coordinates.dimensions[i] == METRE]

    def change(q, t, eps, p):
        unit = Quantity(1.0, METRE) if p.proven else 1.0
        return [x + eps * unit if i in indices else x for i, x in enumerate(q)]

    return noether.Family(f"a translation along {action.AXIS_NAMES[axis]}", change), bool(indices)


def _turn(system, centre, anchored=False):
    """The family that turns every free particle in the plane about `centre` by eps radians."""
    names = system.coordinates.names
    pairs = [(i, i + 1) for i, n in enumerate(names) if n.endswith(".x") and i + 1 < len(names)
             and names[i + 1].endswith(".y")]

    def change(q, t, eps, p):
        from mathematics import numbers
        out = list(q)
        c, s = numbers.cos(eps), numbers.sin(eps)
        cx, cy = (centre[0], centre[1]) if p.proven else (_float(centre[0]), _float(centre[1]))
        for i, j in pairs:
            dx, dy = q[i] - cx, q[j] - cy
            out[i], out[j] = cx + c * dx - s * dy, cy + s * dx + c * dy
        for i in turned:  # Tier 6 (decision A7.4): a rigid body's angle turns with its place
            out[i] = q[i] + eps * (Quantity(1.0, DIMENSIONLESS) if p.proven else 1.0)
        return out

    turned = [i for i, n in enumerate(names) if n.endswith(".theta")]

    return noether.Family("a turn about the anchor" if anchored else "a turn about the origin", change), bool(pairs)


def _evaluable(system, state):
    """Whether L can be evaluated at the state in the proven arithmetic. A state of the run whose ranges have grown
    wide (an electron far along its helix) can hold a square root of a range that reaches below zero (A0.11); such a
    state is left out of the judgement, and its kept quantity is read from its middles."""
    from mathematics.quantity import IndeterminateError

    q, v, t = state
    try:
        system.lagrangian(q, v, t)
    except (IndeterminateError, ZeroDivisionError):
        return False
    return True


def _drift(system, symmetry, states):
    """The kept quantity at the first and the last state: quantities, with their ranges, where the states are the
    engine's readings (Tiers 0 and 1), else floats of the run (also where a state's ranges are too wide for L)."""
    if all(isinstance(x, Quantity) for x in states[0][0]) and all(_evaluable(system, s) for s in (states[0], states[-1])):
        first, last = states[0], states[-1]
        return (noether.kept_quantity(system, symmetry, *first), noether.kept_quantity(system, symmetry, *last))

    def at(state):
        q, v, t = state
        return _float(noether.kept_quantity(system, symmetry, [_float(x) for x in q], [_float(x) for x in v],
                                            _float(t)))
    return at(states[0]), at(states[-1])


def _long_run_note(system, name, states, a, b, scene):
    """The check of a long run whose ranges outgrew the distances (decision A12.3). Where the run's states are proven
    ranges but L cannot be evaluated at the stop (A0.11), the kept quantity is read from the middles; a momentum or
    the angular momentum is then judged against the rounding bound of the steps, N u S (Higham 2002, section 3.1):
    N steps, u = 2^-53 per operation and S = sum |p_i dq_i| at the stop, the scale of the terms whose sum cancels.
    A variational step keeps these exactly in real arithmetic (Marsden and West 2001), so the drift is rounding alone.
    E is not judged here: the step's own drift is bounded by (h omega)^2 (section "Phase space")."""
    if name == "a shift in time" or not all(isinstance(x, Quantity) for x in states[-1][0]):
        return ""
    if _evaluable(system, states[-1]):
        return ""
    family = None
    if name.startswith("a translation"):
        axis = action.AXIS_NAMES.index(name.rsplit(" ", 1)[-1])
        family = _translation(system, axis, 3)[0]
    elif name.startswith("a turn about the origin"):
        family = _turn(system, [Quantity(0.0, METRE), Quantity(0.0, METRE)])[0]
    if family is None:
        return ""
    q, v, t = ([_float(x) for x in states[-1][0]], [_float(x) for x in states[-1][1]], _float(states[-1][2]))
    terms = [abs(_float(m) * _float(d)) for m, d in zip(system.momenta(q, v, t), noether.variation(system, family, q, t))]
    step = _float(scene.step_size) if scene is not None and getattr(scene, "step_size", None) is not None else None
    steps = max(1, round(t / step)) if step else max(1, len(states))
    bound = steps * 2.0 ** -53 * sum(terms)
    within = abs(b - a) <= bound
    return (f"ranges wider than r at the stop (A0.11): middles; {'within' if within else 'BEYOND'} N u S = "
            f"{table.num(bound)} (N = {steps}, decision A12.3)")


def _shown(x, digits: int = 6):
    """A figure of the report. A quantity with a range: its value as the shortest decimal inside the range
    (table.shortest), then +- the larger distance to an end (one figure); a quantity with no
    width, or a float of the run, in `digits` significant digits (table.num)."""
    if isinstance(x, Quantity):
        if x.radius > 0 and math.isfinite(x.radius):
            value = table.shortest(float(x.lower), float(x.value), float(x.upper))
            reach = max(float(value) - float(x.lower), float(x.upper) - float(value))  # from the figure printed
            return f"{value} +-{table.num(reach, 1)}"
        return table.num(float(x.value), digits)
    return table.num(_float(x), digits)


def section(title, *blocks):
    """One section of the report: its title and its blocks of aligned lines (table.keys or table.columns), the
    blocks one after the other, an empty block left out. Every section is built here, so every one looks the same."""
    return (title, [line for block in blocks for line in block])


class _Header(str):
    """The header line of a table: printed as any line, told apart by markdown()."""


def _table(header, rows):
    """table.columns, with an empty cell as - and no lines where there are no rows."""
    if not rows:
        return []
    lines = table.columns(header, [["-" if str(c) == "" else c for c in row] for row in rows])
    return [_Header(lines[0])] + lines[1:]


def _energy(system, state):
    q, v, t = ([_float(x) for x in state[0]], [_float(x) for x in state[1]], _float(state[2]))
    if getattr(system, "linear_in_v", False) or getattr(system, "relativistic", None) is not None:
        # decision A9.2: L holds q A . v, E = h = 1/2 m |v|^2 + q phi; A11.11: E = h = gamma m c^2 + U
        return _float(system.energy_function(q, v, t))
    return _float(system.kinetic_energy(q, v, t)) + _float(system.potential_energy(q, t))


def _picks(record, count):
    """`count` states of a system's run, evenly spread over its history, as (q, q_dot, t) in floats."""
    history = record.history
    if len(history) < 2:
        picks = history
    else:
        picks = [history[round(k * (len(history) - 1) / (count - 1))] for k in range(count)]
    states = []
    for _t, phase, _h in picks:
        s = record.system.to_state(phase)
        states.append((list(s.q), list(s.q_dot), s.t))
    return states


def _rayleigh_work(system, states):
    """The energy the Rayleigh function takes over the run, the integral of 2R dt by the trapezoid rule on the
    states given (R quadratic in the velocities, so the power drawn is 2R)."""
    total = 0.0
    for (q0, v0, t0), (q1, v1, t1) in zip(states, states[1:]):
        r0 = _float(system.rayleigh_value([_float(x) for x in q0], [_float(x) for x in v0], _float(t0)))
        r1 = _float(system.rayleigh_value([_float(x) for x in q1], [_float(x) for x in v1], _float(t1)))
        total += (r0 + r1) * (_float(t1) - _float(t0))
    return total


def _probe(state):
    """A generic state beside the start: each coordinate and rate moved by an offset of no special value, so that a
    symmetry the run's states hold by their place alone (a body on the axis of a turn) is not taken for L's own."""
    q, v, t = state
    return ([x + 0.37 * (i + 1) * _unit(x) for i, x in enumerate(q)],
            [w + 0.23 * (i + 1) * _unit(w) for i, w in enumerate(v)], t + 0.41 * _unit(t))


def _unit(x):
    return Quantity(1.0, x.dimension) if isinstance(x, Quantity) else 1.0


def _turning(world):
    """The world's turning frame (decision A9.1), or None. Its places hold t in the frame of the stars, and L in the
    turning axes holds no t: the time shift keeps Jacobi's h = E - Omega . J, and no constraint moves."""
    return next((t for t in world.terms if t.kind == "turning frame"), None)


JACOBI_TURNING = "h (Jacobi, E - Omega . J): L holds no t in the turning axes"


def _tube_dragged(world, system):
    """Decision A11.8: whether a copper tube brakes a body of this system (the carrier of the tube's magnet)."""
    def plain(v):
        return getattr(v, "text", None) or getattr(v, "name", None) or str(v)

    magnets = {plain(p.data.get("magnet")) for p in world.nonvariational if p.kind == "tube drag"}
    if not magnets:
        return False
    names = set(getattr(system, "name", "").split(" and "))
    carriers = {t.bodies[0] for t in world.terms if t.kind == "carried magnet" and t.bodies
                and plain(t.data.get("name")) in magnets}
    return bool(carriers & names)


def symmetries(world, system, states):
    """[(symmetry, verdict, quantity name, start, end)] for a shift in time, each translation and a turn, each judged
    at the run's states and at a generic probe beside the start."""
    rows = []
    judged = [state for state in list(states) + [_probe(states[0])] if _evaluable(system, state)]
    for term in world.terms:  # a scheduled field acts from its moment: judge L while it acts as well
        if term.kind == "scheduled field" or _switched(term):
            start = term.data["time"].to_quantity()
            until = term.data.get("until")
            end = until.to_quantity() if hasattr(until, "to_quantity") else start + Quantity(2.0, SECOND)
            q, v, _t = _probe(states[0])
            judged.append((q, v, 0.5 * (start + end)))
    scheduled = any(t.kind == "scheduled field" or _switched(t) for t in world.terms)
    moving = _places_move(system, states[0])
    verdict = noether.BROKEN if scheduled else noether.verdict(system, noether.TimeShift(), judged)
    a, b = _drift(system, noether.TimeShift(), states)
    kept = "E" if not moving else "h (Jacobi; not E: the constraint moves)"
    if moving and _turning(world) is not None:  # decision A9.1: the axes turn, no constraint moves
        kept = JACOBI_TURNING
    if scheduled:
        what = "field" if any(t.kind in ("scheduled field", "field switch") for t in world.terms) else "force"
        kept = f"nothing: the {what} switches at its moment, L jumps in t"
    if any(p.kind == "dissipation" for p in world.nonvariational) or getattr(system, "rayleigh", None) is not None \
            or _tube_dragged(world, system):
        # decision A8.3: a dashpot or a drag on the group's bodies is a Rayleigh function of its system; decision
        # A11.8: a copper tube's eddy rings, 1/2 k v^2 on the body that carries the tube's magnet
        verdict = f"{verdict} by L alone, broken by the Rayleigh force"
        kept = "nothing: dE/dt = -2R, Rayleigh force (E falls for b > 0)"
    forced = getattr(system, "generalized", None) is not None  # decision A10.2: a force Q with no potential
    if forced and getattr(system, "q_does_work", False):  # A11.6 bent: Q has a part along v, so it does work
        verdict = f"{verdict} by L alone, broken by Q"
        kept = "nothing: dE/dt = Q . v, a force with a part along v (A11.6 bent)"
    rows.append(("a shift in time", verdict, kept, a, b))
    for axis in range(world.axes):
        family, any_free = _translation(system, axis, world.axes)
        if not any_free:
            continue
        verdict = noether.verdict(system, family, judged)
        kept = f"p_{action.AXIS_NAMES[axis]}"
        verdict, kept = _by_rayleigh(system, states, verdict, kept, [i for i, name in enumerate(
            system.coordinates.names) if name.endswith(f".{action.AXIS_NAMES[axis]}")])
        if forced:  # decision A10.2: Q is no pair of equal and opposite forces (A11.13), so it moves p
            verdict, kept = _by_q(verdict, kept, system)
        a, b = _drift(system, family, states)
        rows.append((family.name, verdict, kept, a, b))
    for i, (name, dimension) in enumerate(zip(system.coordinates.names, system.coordinates.dimensions)):
        if dimension == METRE:
            continue  # a place's component: its translation is judged above
        shift = noether.Shift(i, f"a shift of the {'charge' if name.endswith('.Q') else 'angle'} {name}")
        verdict = noether.verdict(system, shift, judged)
        verdict, kept = _by_rayleigh(system, states, verdict, f"p_{name}", [i])
        a, b = _drift(system, shift, states)
        rows.append((shift.name, verdict, kept, a, b))
    if world.axes >= 2:
        anchors = [a for a in world.anchors]
        centre = None
        if anchors:
            place = anchors[0].place
            centre = [c.to_quantity() for c in place.components]
        family, any_pair = _turn(system, centre or [Quantity(0.0, METRE), Quantity(0.0, METRE)], bool(centre))
        if any_pair:
            verdict = noether.verdict(system, family, judged)
            kept = "J (angular momentum)"
            if forced:
                verdict, kept = _by_q(verdict, kept, system)
            a, b = _drift(system, family, states)
            rows.append((family.name, verdict, kept, a, b))
    return rows


def _by_rayleigh(system, states, verdict, kept, indices):
    """A symmetry of L whose momentum the Rayleigh force moves (decision A10.3): the force -dR/dq_dot has a part along
    the shift at the start or the stop. A dashpot between two bodies has none along a translation; a drag has."""
    if getattr(system, "rayleigh", None) is None or verdict.startswith(noether.BROKEN):
        return verdict, kept
    for q, q_dot, t in (states[0], states[-1]):
        qf, vf = [_float(x) for x in q], [_float(x) for x in q_dot]
        total, scale = 0.0, 0.0
        for i in indices:
            tag = numbers.new_tag(False)
            v = list(vf)
            v[i] = numbers.seeded(v[i], 1.0, tag)
            force = numbers.slope(system.rayleigh(qf, v, _float(t), system.p(False)), tag)
            total += _float(force)
            scale = max(scale, abs(_float(force)))
        if abs(total) > 1e-9 * max(scale, 1e-300) and scale > 0.0:
            return f"{verdict} by L alone, broken by the Rayleigh force", f"nothing: the Rayleigh force moves {kept}"
    return verdict, kept


def _by_q(verdict, kept, system):
    """A symmetry of L that a force Q with no potential breaks (decision A10.2): the quantity is shown, not judged."""
    if verdict.startswith(noether.BROKEN):
        return verdict, kept
    return f"{verdict} by L alone, broken by Q", f"nothing: Q moves {kept}, {system.q_reason}"


_HIT = set()  # the bodies an impact of the run took (Tier 4), read by the report's sections


def _hit(label):
    return any(name in _HIT for name in label.split(" and "))


def _switched(term):
    """Whether a term holds t: a Tier 2 force set or ended at a moment (A0.26), a field switched at a moment (A5.15)."""
    return term.kind in action.FORCE_KINDS + ("field switch",) and term.data.get("time") is not None


def _places_move(system, state):
    """Whether the places hold t (a rheonomic constraint): h and E then differ."""
    if getattr(system, "linear_in_v", False):  # decision A9.2: q A . v is linear in v, no place moves
        return False
    q, v, t = ([_float(x) for x in state[0]], [_float(x) for x in state[1]], _float(state[2]))
    h = _float(system.energy_function(q, v, t))
    e = _float(system.kinetic_energy(q, v, t)) + _float(system.potential_energy(q, t))
    return abs(h - e) > 1e-9 * max(1.0, abs(e))


# ---- the report ------------------------------------------------------------------------------------------------------


def _verdict(verdict):
    """A symmetry's verdict as a cell: promised by L's form (A10.6), evidence at the states judged (A10.13), or
    broken; a suffix after the verdict (a Rayleigh force) is kept."""
    head, _, rest = verdict.partition(" ")
    tail = " + Rayleigh breaks it" if "Rayleigh" in rest else " + Q breaks it" if rest.endswith("by Q") else \
        (f" ({rest})" if rest else "")
    if head == noether.PROMISED:
        return f"promised A10.6{tail}"
    if head == noether.EVIDENCE:
        return f"evidence A10.13{tail}"
    return f"broken{tail}"


def rays(world, scene):
    """Tier 11d (decision A10.5): Fermat's principle as the action of a ray, and each traced corner against it."""
    from simulation import action_world
    pairs = [("action", "S = integral n(x) |dx|, the optical length, stationary with the ends held (Fermat)"),
             ("regular form", "L = 1/2 n(x)^2 |x'|^2 in a parameter sigma with ds = n dsigma: the same rays, the "
                              "geodesics of the metric n^2 |dx|^2 (Jacobi)"),
             ("Euler-Lagrange", "d/ds (n dx/ds) = grad n: the ray bends toward a larger n (the hot road's mirage)"),
             ("Noether", "n independent of x along a surface: p = n dx/ds along it is kept, Snell's law "
                         "n1 sin(theta1) = n2 sin(theta2); a mirror keeps the angle"),
             ("waves", "the sum over paths of exp(i k S) gives the wave bench; its stationary points are the rays")]
    lines = table.keys(pairs)
    if scene is None:
        return lines
    rows = []
    for system in scene.systems():
        if not hasattr(system, "paths"):
            continue
        corners = action_world.fermat_corners(system)
        if corners:
            worst = max(max(abs(r[3].lower), abs(r[3].upper)) / r[4] for r in corners)
            held = sum(1 for r in corners if r[3].lower <= 0.0 <= r[3].upper)
            colours = len({id(r[5]) if not hasattr(r[5], "value") else r[5].value for r in corners})
            where = f"{len(corners)} corners" + (f", {colours} wavelengths: n(lambda)" if colours > 1 else "")
            rows.append((system.name, where, f"{worst:.1e}",
                         f"{held} of {len(corners)} enclose 0" + (": Snell's law, stationary S" if held == len(corners)
                                                                  else ": NOT stationary")))
        strata = action_world.fermat_strata(system)
        if strata:  # decision A11.3: the road's strata, by the Noether momentum n cos(theta) along x
            count, held = sum(r[1] for r in strata), sum(r[3] for r in strata)
            worst = max(r[2] for r in strata)
            rows.append((system.name, f"{len(strata)} rays, {count} strata corners", f"{worst:.1e}",
                         f"{held} of {count} keep n cos(theta)" + (": the Noether momentum along x, stationary S"
                                                                   if held == count else ": NOT kept")))
        for name, record in getattr(system, "fermat", {}).items():
            d1, d2 = action_world.fermat_crossing_check(record)
            least = d2.lower > 0.0
            rows.append((name, "the crossing", f"{max(abs(d1.lower), abs(d1.upper)):.1e} s/m",
                         ("encloses 0" if d1.lower <= 0.0 <= d1.upper else "NOT 0")
                         + (f"; d2S = {_shown(d2)}: least time" if least else "")))
    if rows:
        lines += [""] + table.columns(("table or path", "where", "|dS/dxi| / n", "verdict"), rows)
    return lines


BOOST = 0.6  # decision A11.11: the boost of the interval check, v = 0.6 c along x (gamma = 1.25, exact in binary64)


def relativity(world, groups, scene=None, names=None):
    """Tier 13b (decision A11.11): S = -m c^2 integral d tau for each free particle, and Lorentz invariance as the
    symmetry. For each body the check takes its start and stop events (t, x) and the interval
    d tau^2 = dt^2 - |dx|^2 / c^2 between them, in the lab and in a frame boosted by 0.6 c along x, in the proven
    arithmetic; the two hold the same value. Where the scene keeps the body's own clock, the body's tau is shown beside
    the interval's: they agree for a body in uniform motion, and the clock reads less for one that turns back (the
    twins)."""
    c = action.relativity_c(world)
    pairs = [("action", "S = -m c^2 integral d tau = integral -m c^2 sqrt(1 - |v|^2/c^2) dt for each free particle, "
                        "minus integral U dt"),
             ("interval", "d tau^2 = dt^2 - |dx|^2 / c^2, the proper time: a Lorentz scalar"),
             ("Euler-Lagrange", "d/dt (gamma m v) = -grad U, gamma = 1 / sqrt(1 - |v|^2/c^2); so |v| < c for every "
                                "finite E"),
             ("Noether", "the time shift keeps E = gamma m c^2 + U; a translation keeps p = gamma m v; a turn keeps J; "
                         "a Lorentz boost keeps d tau, so S, and its charge is the uniform motion of the centre of "
                         "energy, E x / c^2 - p t"),
             ("symmetry", "the Lorentz group (boosts and turns) with the translations: the Poincare group; Galileo's "
                          "boosts change d tau, so they are no symmetry of this L"),
             ("c", f"{_shown(c)} m/s" + ("" if abs(c.value - 299792458.0) < 1.0 else " (a what-if universe, A13.25)"))]
    lines = table.keys(pairs)
    beta = Quantity(BOOST, DIMENSIONLESS)
    gamma = Quantity(1.25, DIMENSIONLESS)  # 1 / sqrt(1 - 0.6^2), exact in binary64
    rows = []
    for label, system, states in groups:
        if len(states) < 2 or not getattr(system, "relativistic", None) is not None:
            continue
        (q0, _v0, t0), (q1, _v1, t1) = states[0], states[-1]
        axes = world.axes
        for k, name in enumerate(label.split(" and ")):
            x0, x1 = q0[k * axes:(k + 1) * axes], q1[k * axes:(k + 1) * axes]
            dt = t1 - t0
            dx = [b - a for a, b in zip(x0, x1)]
            squared = dt * dt - sum((d * d for d in dx[1:]), dx[0] * dx[0]) / (c * c)
            dt_b = gamma * (dt - beta * dx[0] / c)
            dx_b = [gamma * (dx[0] - beta * c * dt)] + dx[1:]
            boosted = dt_b * dt_b - sum((d * d for d in dx_b[1:]), dx_b[0] * dx_b[0]) / (c * c)
            gap = boosted - squared
            held = gap.lower <= 0.0 <= gap.upper
            tau = squared.value ** 0.5 if squared.value > 0.0 else 0.0
            clock = "-"
            body = names.get(("body", name)) if names else None
            if scene is not None and body is not None and hasattr(scene, "proper_time"):
                try:
                    clock = f"{_float(scene.proper_time(getattr(body, 'id', body))):.6g} s"
                except (KeyError, ValueError, AttributeError):
                    clock = "-"
            rows.append((name, f"{_float(dt):.6g} s", f"{tau:.6g} s", clock,
                         f"{max(abs(gap.lower), abs(gap.upper)) / max(abs(squared.value), 1e-300):.1e}",
                         "kept" if held else "NOT kept"))
    if rows:
        lines += [""] + table.columns(("body", "dt (lab)", "tau of the interval", "tau of its clock",
                                       "|d tau'^2 - d tau^2| / d tau^2 at 0.6 c", "interval"), rows)
    return lines


STATISTICAL_KINDS = ("langevin", "markov", "map", "state", "event", "noisy wall", "moving wall", "born")


def statistics_section(world, scene=None):
    """Tier 12 (decision A11.13): the statistical worlds. A gas is billiards, variational; its place on the tree's grain
    axis is read from the run: Kn = lambda / L and 1/sqrt(N). Brownian grains: the Onsager-Machlup action of each step,
    S = |dx|^2 / (4 D dt) an axis, read from the run; its mean is 1/2 where the walk is the engine's Gaussian. The
    rest is labelled noise with its source."""
    from physics.thermodynamics import kinetic
    pairs = [("billiards", "a gas of hard discs: L = sum 1/2 m |v|^2, contacts and still walls unilateral constraints "
                           "(variational); the statistics come from the seeded start"),
             ("Onsager-Machlup", "a path x(t) of dx = sqrt(2 D) dW has probability ~ exp(-S), S = integral |x_dot|^2 / "
                                 "(4 D) dt; a step dx in dt has S = |dx|^2 / (4 D dt) an axis, mean 1/2 (chi-square)"),
             ("noise", "a thermal wall, a Markov rule and a Brownian kick draw from the seeded generator: "
                       "non-variational, no L")]
    lines = table.keys(pairs)
    rows = []
    for part in world.nonvariational:
        if part.kind in STATISTICAL_KINDS:
            rows.append((part.kind, part.label))
    if rows:
        lines += [""] + table.columns(("kind", "what"), rows)
    if scene is None:
        return lines
    grains = []
    for system in getattr(scene, "systems", lambda: [])():
        if getattr(system, "kind", None) != "brownian grains" or not system.kicks or not system.steps:
            continue
        dt, d = system.interval.value, system.diffusion
        actions = [c * c / (4.0 * d * dt) for c in (x for tick in system.steps for step in tick for x in step)]
        n = len(actions)
        mean = math.fsum(actions) / n
        spread = math.sqrt(math.fsum((a - mean) ** 2 for a in actions) / (n - 1) / n)
        z = (mean - 0.5) / spread
        rows_g = (system.name, f"{n}", f"{mean:.5f} +- {spread:.5f}",
                  f"{z:+.1f} sigma", "agree" if abs(z) < 3.0 else ("disagree" if abs(z) >= 5.0 else "between"))
        grains.append(rows_g)
    if grains:
        lines += [""] + table.columns(("grains", "steps x axes", "mean S a step and an axis", "from 1/2",
                                       "3 sigma agree, 5 disagree"), grains)
    bells = []  # decision A11.24: the edge of local realism, CHSH S = E(a,b) - E(a,b') + E(a',b) + E(a',b') against 2
    for system in getattr(scene, "systems", lambda: [])():
        if getattr(system, "kind", None) != "spin pairs" or not all(system.counts):
            continue
        e = [s / n for s, n in zip(system.sums, system.counts)]
        value = e[0] - e[1] + e[2] + e[3]
        sigma = math.sqrt(math.fsum((1.0 - x * x) / n for x, n in zip(e, system.counts)))
        z = (value - 2.0) / sigma if sigma else 0.0
        side = ("beyond every local model" if z >= 5.0 else "within the local bound" if z <= 3.0 else "between")
        bells.append((system.name, system.model, f"{sum(system.counts)}", f"{value:.4f} +- {sigma:.4f}",
                      f"{z:+.1f} sigma", side))
    if bells:
        lines += [""] + table.columns(("pairs", "model", "drawn", "S", "from 2 (local bound)",
                                       "the tree's edge (3 sigma, 5 sigma)"), bells)
    gases = []
    for part in world.terms:
        if part.kind != "gas":
            continue
        name = part.data["name"].text
        try:
            gas = scene.gas(name)
        except (KeyError, ValueError, AttributeError):
            continue
        size = [float(getattr(x, "value", x)) for x in gas.size]
        density = gas.count / math.prod(size)
        sigma = float(getattr(gas.diameter, "value", gas.diameter))
        free = kinetic.mean_free_path(gas.axes, density, sigma)
        kn = free / min(size)
        root = 1.0 / math.sqrt(gas.count)
        grain = "particles" if kn > 0.1 or root > 0.1 else "continuum within Kn^2 and 1/sqrt(N)"
        gases.append((name, f"{gas.count}", f"{free:.3g} m", f"{kn:.3g}", f"{kn * kn:.2g}", f"{root:.3g}", grain))
    if gases:
        lines += [""] + table.columns(("gas", "N", "free path", "Kn", "Kn^2", "1/sqrt(N)", "grain (the tree's axis)"),
                                      gases)
    return lines


def continuum(world, scene=None):
    """Tier 13a (decision A11.20): the continuum by the density of its Lagrangian. An ideal fluid is variational in the
    labels of its parcels, with incompressibility a holonomic constraint and the pressure its multiplier; viscosity is
    a Rayleigh density; diffusion is first order in t and has no L. After a run: each dye grid's dimensionless numbers
    and its dye kept, and each flow's place on the tree's edge to the ideal fluid, 1/Re, with the constraint's residual
    and the kinetic energy at the start and now."""
    pairs = [("density", "L = integral [1/2 rho |x_dot(a, t)|^2 - rho e(rho)] da over the labels a of the parcels; "
                         "incompressible: det(dx/da) = 1, the pressure p its multiplier (Arnold 1966)"),
             ("Euler-Lagrange", "rho (u_t + u . grad u) = -grad p: Euler's equations; the projection step makes "
                                "div u = 0, the constraint"),
             ("Rayleigh", "F = integral (rho nu / 2) |grad u|^2 dA: viscosity, non-variational; the edge to the ideal "
                          "fluid is 1/Re"),
             ("Noether", "the time shift keeps integral 1/2 rho |u|^2 dA where nu = 0; the shift of a label keeps "
                         "the circulation (Kelvin); a viscous flow loses energy at the rate 2 F"),
             ("diffusion", "c_t + u c_x = D c_xx: no L; the gradient flow of integral c ln c dx (Jordan, Kinderlehrer "
                           "and Otto 1998); its walkers have the Onsager-Machlup action |x_dot - u|^2 / (4 D)")]
    lines = table.keys(pairs)
    rows = [(p.kind, p.label) for p in world.nonvariational if p.kind in ("diffusion", "viscosity")]
    rows += [(t.kind, t.label) for t in world.terms if t.kind == "fluid"]
    if rows:
        lines += [""] + table.columns(("kind", "what"), rows)
    if scene is None:
        return lines
    grids = []
    for name in getattr(scene, "grid_fields", lambda: [])():
        grid = scene.system(name)
        dx, dt, d = grid.dx.value, grid.dt.value, grid.diffusivity.value
        start = math.fsum(grid.initial_profile) * dx
        now = math.fsum(grid.c) * dx
        t = grid.ticks * dt
        spread = math.sqrt(2.0 * abs(d) * t) / dx if t > 0.0 else 0.0
        courant = abs(grid.speed) * dt / dx
        peclet = abs(grid.speed) * dx / abs(d)
        kept = abs(now - start) / start if start else 0.0
        grids.append((name, f"{grid.r:.3g}", f"{courant:.3g}", f"{peclet:.3g}", f"{spread:.3g}",
                      f"{start:.6g} -> {now:.6g} ({kept:.1e})"))
    if grids:
        lines += [""] + table.columns(("dye grid", "r = D dt/dx^2", "C = u dt/dx", "Pe = u dx/D",
                                       "sqrt(2 D t)/dx", "integral c dx kg/m^2 (start -> now)"), grids)
    flows = []
    for name in getattr(scene, "flow_names", lambda: [])():
        flow = scene.system(name)
        reading = scene.flow_readings(name)
        now = _kinetic(reading["places"], flow.h)
        held = flow.state
        try:
            flow.state = flow.initial
            start = _kinetic(flow.velocities(), flow.h)
        finally:
            flow.state = held
        re = flow.reynolds
        t = flow.time().value
        edge = "0: the ideal fluid" if re is None else f"{1.0 / re:.3g}"
        if re is None and flow.flow == "taylor_green" and 0.0 < now < start and t > 0.0:
            # the vortex u = (sin x cos y, -cos x sin y) loses energy as exp(-4 nu t): the step's own viscosity, read
            # from the run, against U = 1 m/s and the vortex's length 1 m (A13a.2.1)
            edge += f"; the step's own 1/Re = {math.log(start / now) / (4.0 * t):.3g}"
        kept = f" ({abs(now - start) / start:.1e})" if start else ""
        projected = "on" if getattr(flow, "projected", True) else "off (A13a.2.1 bent)"
        flows.append((name, flow.flow, f"{flow.n}", "inf" if re is None else f"{re:g}", edge, projected,
                      f"{reading['max_divergence'].value:.2e}", f"{start:.6g} -> {now:.6g}{kept}"))
    if flows:
        lines += [""] + table.columns(("flow", "kind", "places", "Re", "1/Re (the tree's edge)", "constraint",
                                       "max div u 1/s", "T / rho, m^4/s^2 (start -> now)"), flows)
    return lines


CALCULATOR_TIERS = {  # decision A11.23: the body is a marker at rest; the figures are closed forms of the evidence
    "14b": [("action", "the electron's Schrodinger action in V = -k e^2 / r (decision A11.22's density); its "
                       "stationary states are the levels E_n = -R_inf h c / n^2"),
            ("evidence", "the levels, the lines, the clouds and H2+ are closed forms of these states, read beside "
                         "their datasets; the body at rest marks the atom")],
    "14d": [("action", "none in t: an ensemble at equilibrium; its variational principle is the free energy "
                       "F = E - T S at its least (Gibbs), with Bose's or Fermi's counting"),
            ("evidence", "the black body, the condensate and the degenerate stars are closed forms of the ensembles; "
                         "the body at rest marks the system")],
    "14e": [("action", "none: a decay is a first-order rate law dN/dt = -lambda N, a Markov process with no L; a "
                       "binding energy is the semi-empirical mass formula, a fitted model with its model error"),
            ("evidence", "the decay chains, the binding energies and the Sun's core are closed forms; the body at "
                         "rest marks the nucleus or the star")],
}


def geodesic(world, scene=None):
    """Tiers 15a to 15d (decision A11.26): each body follows a geodesic of the metric, S = -m c integral
    sqrt(-g_mu_nu dx^mu dx^nu); the metric has the Einstein-Hilbert action. In the weak field the geodesic's L is
    -m c^2 + 1/2 m |v|^2 - m Phi + O(c^-2): Newton's L, which the engine steps, is its leading term. After a run: for each
    body in the field of another, the strong-field parameter GM / (r c^2) and v^2 / c^2 at the start and now, the share
    of the first omitted (1PN) term, and the place on the tree's edge between Newton and post-Newtonian gravity."""
    from physics.gravitation.units import G, PLANETS

    light = 299792458.0
    pairs = [("geodesic", "S = -m c integral sqrt(-g_mu_nu dx^mu dx^nu) for each body in the given metric"),
             ("metric", "S_EH = c^4 / (16 pi G) integral R sqrt(-g) d^4x, with the bodies' matter action as its "
                        "source; its weak field is g_00 = -(1 + 2 Phi / c^2), g_ij = (1 - 2 Phi / c^2) delta_ij"),
             ("weak field", "L = -m c^2 + 1/2 m |v|^2 - m Phi + (1PN terms of order (Phi / c^2, v^2 / c^2) times "
                            "1/2 m |v|^2): Newton's L is the leading term, and the engine steps it"),
             ("model error", "the first omitted term, a share GM / (r c^2) + v^2 / c^2 of the Newtonian terms "
                             "(docs/guides/data.md, item 72); the evidence carries the 1PN and higher terms"),
             ("edge", "GM / (r c^2) << 1: Newton; near 0.1 and above: the strong field, the post-Newtonian expansion "
                      "breaks down at GM / (r c^2) = 1/2, the horizon")]
    lines = table.keys(pairs)
    if scene is None:
        return lines
    sources = []
    planet = next((t for t in world.terms if t.kind == "planet field"), None)
    if planet is not None:
        gm, radius = PLANETS[planet.data["planet"].text]
        sources.append(("the planet's centre", gm.value, None, radius.value))
    for obj in scene.objects():
        gm = obj.gm.value if getattr(obj, "gm", None) is not None else (
            G.value * obj.mass.value if getattr(obj, "mass", None) is not None else None)
        if gm:
            sources.append((obj.name, gm, obj.id, 0.0))
    rows = []
    for obj in scene.objects():
        now = scene.reading(obj.id)
        for name, gm, source_id, lift in sources:
            if source_id == obj.id:
                continue
            values = []
            for state in ((obj.start[0], obj.start[1]), (now.x, now.v)):
                place, speed = state
                if source_id is None:  # the planet's pull: the scene's origin on its surface, y up (A5.27)
                    parts = [c.value for c in place.components]
                    r = math.hypot(*parts[:-1], parts[-1] + lift)
                else:
                    other = scene.get_object(source_id)
                    there = other.start[0] if state is not None and place is obj.start[0] else scene.reading(source_id).x
                    r = math.sqrt(sum((a.value - b.value) ** 2 for a, b in zip(place.components, there.components)))
                v2 = sum(c.value * c.value for c in speed.components) / (light * light)
                values.append((gm / (r * light * light) if r else float("inf"), v2))
            (e0, w0), (e1, w1) = values
            share = max(e0 + w0, e1 + w1)
            edge = ("Newton within the share" if share < 1e-3 else "post-Newtonian" if share < 0.1
                    else "a null ray: v = c, the expansion in v^2 / c^2 fails; the evidence's null geodesic"
                    if max(w0, w1) >= 1.0 - 1e-9 else "the strong field" if max(e0, e1) < 0.5
                    else "past the horizon's bound")  # decision A12.1: a ray at c is no slow body
            rows.append((obj.name, name, f"{e0:.3e} -> {e1:.3e}", f"{w0:.3e} -> {w1:.3e}", f"{share:.1e}", edge))
    if rows:
        lines += [""] + table.columns(("body", "in the field of", "GM / (r c^2) (start -> now)",
                                       "v^2 / c^2 (start -> now)", "1PN share", "the tree's edge"), rows)
    return lines


def matter_waves(world, scene=None):
    """Tier 14a (decision A11.22): each wave function by Schrodinger's Lagrangian density. After a run: the norm (the
    Noether charge of the phase) and <H> (the charge of the time shift) at the start and now, in the discrete H that
    Crank-Nicolson keeps, and the place on the tree's edge to the classical particle: k0 sigma = <p> sigma_x / hbar and
    the product sigma_x sigma_p / hbar, 1/2 for a packet of least uncertainty."""
    from physics.quantum.waves.constants import HBAR
    from physics.quantum.waves.grid import hamiltonian_bands

    pairs = [("density", "L = integral [i hbar / 2 (psi* psi_t - psi psi*_t) - hbar^2 / (2 m) |psi_x|^2 - V |psi|^2] "
                         "dx (A14a.2)"),
             ("Euler-Lagrange", "in psi*: i hbar psi_t = -hbar^2 / (2 m) psi_xx + V psi, Schrodinger's equation"),
             ("Noether", "the phase psi -> exp(i a) psi keeps L: its charge is integral |psi|^2 dx; the time shift keeps "
                         "<H>"),
             ("integrator", "Crank-Nicolson is the implicit midpoint rule of L: it keeps each quadratic invariant, "
                            "the norm and the discrete <H>, to rounding"),
             ("edge", "the classical particle is the limit k0 sigma >> 1, many wavelengths in the packet; the packet's "
                      "centre then follows Newton (Ehrenfest)")]
    lines = table.keys(pairs)
    if scene is None:
        return lines
    rows = []
    hbar = HBAR.value
    for t in world.terms:
        if t.kind != "matter wave":
            continue
        name = t.data["name"].text
        try:
            wave = scene.wave_function(name)
        except (KeyError, ValueError):
            continue
        if wave.start is None or wave.psi is None:
            continue
        grid = wave.grid
        diag, off = hamiltonian_bands(grid, wave.potential, wave.mass)

        def norm_and_energy(psi):
            norm = math.fsum(abs(z) ** 2 for z in psi) * grid.dx
            parts = []
            for j, z in enumerate(psi):
                h = diag[j] * z + off * ((psi[j - 1] if j > 0 else 0.0) + (psi[j + 1] if j + 1 < len(psi) else 0.0))
                parts.append((z.conjugate() * h).real)
            return norm, math.fsum(parts) * grid.dx / norm

        n0, e0 = norm_and_energy(wave.start)
        n1, e1 = norm_and_energy(wave.psi)
        reading = wave.reading()
        k0_sigma = abs(reading.mean_momentum) * reading.spread_place / hbar
        product = reading.spread_place * reading.spread_momentum / hbar
        rows.append((name, f"{wave.steps}", f"{n0:.12f} -> {n1:.12f} ({abs(n1 - n0) / n0:.1e})",
                     f"{e0:.6e} -> {e1:.6e} J ({abs(e1 - e0) / abs(e0) if e0 else 0.0:.1e})",
                     f"{k0_sigma:.3g}", f"{product:.3g}",
                     "classical" if k0_sigma > 10.0 else "quantum: the packet holds few wavelengths"))
    if rows:
        lines += [""] + table.columns(("wave", "steps", "norm (start -> now)", "<H> (start -> now)", "k0 sigma",
                                       "sigma_x sigma_p / hbar", "the tree's edge"), rows)
    return lines


def atoms(world, scene=None):
    """Tier 16b (A16b.4, A16b.5): each atom's levels at the world's alpha; the tree's edge from quantum mechanics to the
    Core Theory, (v/c)^2 = (Z alpha)^2; and what breaks: Bohr's levels past (Z alpha)^2 ~ 1, Dirac's ground state at
    Z alpha = 1."""
    pairs = [("action", "the electron's Dirac action in V = -Z alpha hbar c / r (a point nucleus at rest); its "
                        "stationary states are the levels; Schrodinger's is its limit v/c -> 0 (A16b.2)"),
             ("edge", "quantum mechanics -> the Core Theory by (v/c)^2 = (Z alpha)^2 for the ground state's electron: "
                      "Bohr's levels carry it as their model error (the fine structure)"),
             ("breaks", "the expansion in (Z alpha)^2 at Z alpha -> 1; Dirac's 1s level E = m c^2 sqrt(1 - (Z alpha)^2) "
                        "at Z alpha = 1, where it reaches zero and past which it is refused (A16b.5); a finite nucleus "
                        "and the vacuum's pairs, outside, take over near Z alpha = 1.24")]
    lines = table.keys(pairs)
    if scene is None:
        return lines
    rows = []
    for t in world.terms:
        if t.kind != "atom":
            continue
        r = scene.atom_reading(t.data["name"].text)
        verdict = ("Bohr within the share" if r["correction"] < 1e-2 else "Dirac needed: the fine structure is "
                   "large" if r["ground"] is not None else "broken: " + r["refused"])
        rows.append((t.data["name"].text, f"{r['z']}", f"{r['alpha']:.6g} (1/{1.0 / r['alpha']:.4g})",
                     f"{r['z_alpha']:.4g}", f"{r['correction']:.3g}",
                     "-" if r["ground"] is None else f"{r['ground']:.6g}",
                     "-" if r["splitting"] is None else f"{r['splitting']:.4g} ({r['splitting_leading']:.4g})",
                     verdict))
    if rows:
        lines += [""] + table.columns(("atom", "Z", "alpha", "Z alpha", "(v/c)^2", "E_1s / m c^2",
                                       "2P3/2 - 2P1/2 / m c^2 (leading)", "the tree"), rows)
    return lines


def wave_planes(world, scene=None):
    """Tier 14a's plane (A14a.17 to A14a.21): the density, the split step and its invariants, and for each wave plane
    the tree's edge hbar t/(m L^2) at the world's hbar, the theory it picks, the map of a hand-over to Newton, and after
    a run the norm and <H>'s drift."""
    pairs = [("density", "L = integral [i hbar / 2 (psi* psi_t - psi psi*_t) - hbar^2 / (2 m) |grad psi|^2 - V |psi|^2] "
                         "dx dy (A14a.17)"),
             ("integrator", "Crank-Nicolson factors along x and y, alternated (Strang): each unitary, so the norm is "
                            "kept to rounding; <H> to O(dt^2), refused past 2 % of <T> (A14a.18)"),
             ("edge", "hbar t / (m L^2), t the horizon and L the extent (the gap): at or above the share the grid "
                      "steps the wave; below it the ball takes <r> and <p> (Ehrenfest) and Newton moves it (A14a.21)")]
    lines = table.keys(pairs)
    if scene is None:
        return lines
    rows = []
    for t in world.terms:
        if t.kind != "matter wave plane":
            continue
        wave = scene.wave_plane(t.data["name"].text)
        if wave.start is None:
            continue
        r = wave.reading()
        h = r.handover
        coupling = "-" if h["map"] is None else f"{h['map']}; model error {h['parameter']:.2g} (the edge)"
        rows.append((wave.name, f"{scene.hbar_value:.4g}", f"{r.wavelength:.3g} m", f"{h['parameter']:.3g}",
                     f"{h['share']:.2g}", h["theory"], f"{r.norm:.12f}", f"{r.drift:+.1e}", coupling))
    if rows:
        lines += [""] + table.columns(("wave", "hbar J s", "wavelength", "hbar t/(m L^2)", "share", "theory", "norm",
                                       "<H> drift / <T>", "hand-over"), rows)
    return lines


def _kinetic(places, h):
    """1/2 sum |u|^2 h^2 over the places, the kinetic energy per unit density and unit depth (a labelled estimate)."""
    total = []
    for item in places:
        v = item[-1] if isinstance(item, tuple) else item
        total.extend(c.value * c.value for c in v.components)
    return 0.5 * math.fsum(total) * h * h


def moving_charges(scene):
    """Tier 11c (decision A11.5): the driven charges. Each field is the retarded solution of the field's Euler-Lagrange
    equations, Lienard and Wiechert's potentials; the engine evaluates E by its closed form, and the check takes
    E = -grad phi - dA/dt of the potentials by Jets at each other charge's place, at half the stop and at the stop."""
    from simulation import action_world
    pairs = [("field action", "S = integral [eps0/2 |E|^2 - 1/(2 mu0) |B|^2 + J . A - rho phi] d^4x; the path of "
                              "each charge is given (A11.53), so J and rho are sources, not coordinates"),
             ("solution", "phi = k q / (R - R . v / c), A = phi v / c^2 at the retarded time c (t - t_r) = |R| "
                          "(Lienard and Wiechert): the retarded Green's function of the Euler-Lagrange equations"),
             ("a charge in it", "L = -m c^2 / gamma - q phi + q A . v; the watchers here are given, so their L is "
                                "not varied"),
             ("engine", "E and B by their closed form from r, v and a at t_r (retarded.lienard_wiechert), proven ranges")]
    lines = table.keys(pairs)
    charges = getattr(getattr(scene, "moving_fields", None), "charges", {})
    stop = getattr(scene, "_stop", None)
    if not charges or not hasattr(stop, "value"):
        return lines
    rows = []
    for source, (q, path) in charges.items():
        for other, (_q, where) in charges.items():
            if other == source:
                continue
            for t in (0.5 * stop.value, stop.value):
                place = tuple(float(getattr(v, "value", v)) for v in where.position(t))
                try:
                    engine, made = action_world.lienard_wiechert_check(q, path, place, t)
                except ValueError:  # A11.43: the field at its own charge's place
                    continue
                size = math.sqrt(sum(e * e for e in engine))
                gap = math.sqrt(sum((a - b) ** 2 for a, b in zip(engine, made)))
                rows.append((source, other, f"{t:.3g} s", f"{size:.6g} V/m", f"{gap / max(size, 1e-300):.1e}"))
    if rows:
        lines += [""] + table.columns(("source", "at", "t", "|E| engine", "|E - (-grad phi - dA/dt)| / |E|"), rows)
    return lines


def fields(world):
    """Tier 11c (decision A10.4): the field as the coordinates of the action, the Yee step as its Stormer-Verlet step,
    and a check of that on each line grid: the engine's YeeGrid against the discrete action's own step."""
    from simulation import action_world
    pairs = [("density", "L = -1/4 F_munu F^munu + J . A = eps0/2 |E|^2 - 1/(2 mu0) |B|^2 + J . A - rho phi (SI)"),
             ("gauge", "temporal, phi = 0: the coordinates are A on the grid's nodes, E = -A_dot, B = curl A"),
             ("discrete L", "sum over cells ds^d [eps0/2 |A_dot|^2 - 1/(2 mu0) |curl_h A|^2] + sum ds^d J . A, curl_h "
                            "the difference across one cell"),
             ("Euler-Lagrange", "eps0 A_ddot = -(1/mu0) curl_h^T curl_h A + J: Ampere-Maxwell; Faraday's law is "
                                "B = curl A itself"),
             ("Noether", "the residual gauge A -> A + grad chi(x), chi constant in t, leaves L alone: its charge is "
                         "Gauss's law, div E - rho/eps0, kept by each step; the time shift keeps the grid's "
                         "staggered energy; a translation of a periodic line keeps the field's momentum"),
             ("integrator", "the Yee step is the Stormer-Verlet step of the discrete L: the drift of A is Faraday's "
                            "half-step, the kick Ampere-Maxwell's (Stern, Tong, Desbrun and Marsden 2015); so it is "
                            "variational, and keeps a nearby energy and the discrete Gauss law")]
    lines = table.keys(pairs)
    rows = []
    for t in world.terms:
        if t.kind != "field":
            continue
        cells = t.data.get("cells")  # decision A11.6: the counts' builder, one count for each axis
        parts = getattr(cells, "args", {}) if cells is not None else {}
        counts = [getattr(parts[k], "n", parts[k]) for k in sorted(parts, key=lambda k: int(k[1:]))
                  if k.startswith("v")] or [getattr(parts.get("count"), "n", parts.get("count"))]
        courant = t.data.get("courant")
        courant = getattr(courant, "args", {}).get("number", courant)
        courant = float(getattr(courant, "value", 0.5) if courant is not None else 0.5)
        polarization = getattr(t.data.get("polarization"), "word", None) or "in plane"
        if not all(isinstance(n, int) for n in counts):
            rows.append((_text_of(t), "-", "-", "cells not counted: not checked"))
            continue
        if len(counts) == 3:  # decision A11.18: space, by MaxwellSpace; the stencil is local, so a box of at most
            box = counts if counts[0] * counts[1] * counts[2] <= 4096 else [min(n, 16) for n in counts]  # 16 a side
            de, db = action_world.yee_space_against_the_action(box, courant, steps=20)
            where = f"{box[0]} x {box[1]} x {box[2]} cells, S = {courant:g}, 20 steps"
        elif len(counts) == 1:
            de, db = action_world.yee_against_the_action(counts[0], courant, steps=100)
            where = f"{counts[0]} cells, S = {courant:g}, 100 steps"
        else:  # decision A11.7: the plane, by MaxwellPlane
            de, db = action_world.yee_plane_against_the_action(counts, courant, polarization, steps=20)
            where = f"{counts[0]} x {counts[1]} cells, {polarization}, S = {courant:g}, 20 steps"
        rows.append((_text_of(t), where, f"{de:.1e} / {db:.1e}",
                     "agree to rounding" if max(de, db) < 1e-11 else "DIFFER"))
    if rows:
        lines += [""] + table.columns(("grid", "check (periodic)", "|dE| / |d cB| over max |E|",
                                       "verdict"), rows)
    return lines


def _text_of(part):
    name = part.data.get("name")
    return getattr(name, "text", str(name))


def circuits(world, groups):
    """Tier 11b (decision A10.3): each ring a coordinate Q with Q_dot = I; L, R, the Euler-Lagrange equations, and the
    flux linkage p_Q = dL/dQ_dot = L_s I + Phi at the last state of the run."""
    sign = next((p.data["sign"] for p in world.nonvariational if p.kind == "lenz reversed"), 1.0)
    pairs = [("L", "sum 1/2 m |v|^2 + sum_i [1/2 L_i Q_dot_i^2 + Q_dot_i Phi_i(x)], Phi_i the flux of the carried "
                   "magnets through ring i (A11.19)"),
             ("R", f"sum 1/2 s R_i Q_dot_i^2 + sum 1/2 s (B l)^2 / R v^2 (bars on rails), s = {sign:g} "
                   + ("(ours)" if sign > 0 else "(Lenz reversed, A11.21: R feeds energy in)")),
             ("Euler-Lagrange", "d/dt (L_i I_i + Phi_i) = -s R_i I_i: Faraday's law, L_i I_dot_i + s R_i I_i = "
                                "-dPhi_i/dt (A11.20); m x_ddot = sum_i I_i dPhi_i/dx: the push on the magnet (A11.30)"),
             ("Q", "cyclic: L holds Q_dot alone, so p_Q = L_i I_i + Phi_i, the flux linkage, is kept by L; the "
                   "resistance takes it"),
             ("step", "the engine's induction (A11.28, A11.30): the push lags the EMF by one step, so the "
                      "Euler-Lagrange check is read after the first step")]
    lines = table.keys(pairs)
    rows = []
    for label, system, states in groups:
        names = system.coordinates.names
        if not any(n.endswith(".Q") for n in names):
            continue
        q, q_dot, t = states[-1]
        p = system.momenta(q, q_dot, t)
        for i, n in enumerate(names):
            if n.endswith(".Q") and p is not None:
                rows.append((n[:-2], _shown(q_dot[i]), _shown(p[i]), f"t = {_float(t):g} s"))
    if rows:
        lines += [""] + table.columns(("ring", "I A", "p_Q = L I + Phi Wb", "at"), rows)
    return lines


def _name(symmetry):
    return symmetry[2:] if symmetry.startswith("a ") else symmetry


def report(world, scene=None, names=None):
    """The sections of the principles report, each (title, [lines])."""
    sections = []
    outside = [b for b in action.UNSTEPPED_BENDS if b in world.bends]
    einstein = action.relativity_c(world) is not None  # Tier 13b (decision A11.11)
    pairs = [("theory", world.theory), ("relativity", "Einstein's: the interval d tau is kept by Lorentz boosts "
                                                      "(A13.19)" if einstein else "Galilean, absolute time (A0.1)"),
             ("interaction", "action at a distance (A5.1)"),
             ("motion", "stationary action (A10.1)" if not outside else
              f"engine-stepped, outside the action: {', '.join(outside)} bent")]
    if world.bends:
        pairs.insert(1, ("bends", f"{', '.join(world.bends)} (an alternate universe)"))
    sections.append(section("The theory", table.keys(pairs)))
    groups = _groups(world, scene, names)
    _SCENE["scene"] = scene
    impacted = {p.bodies[0] for p in world.nonvariational if p.kind == "impact" and p.bodies}
    _HIT.clear()
    if scene is not None and hasattr(scene, "collisions"):  # Tier 4: a body an impact took (A4.10)
        _HIT.update(scene.get_object(i).name for found in scene.collisions() for i in found.object_ids)
        if hasattr(scene, "contacts"):  # Tier 7 (decision A7.6): a body a contact took
            _HIT.update(scene.get_object(i).name for found in scene.contacts() for i in found.moving_ids)
        impacted |= _HIT
    rows = []
    invariance = []
    for label, system, states in groups:
        found = symmetries(world, system, states)
        for name, verdict, kept, a, b in found:
            said, symmetry = _verdict(verdict), _name(name)
            if verdict == noether.BROKEN:
                if kept.startswith("nothing: "):
                    rows.append((label, symmetry, said, "-", "", "", "", kept.split(": ", 1)[1]))
                else:
                    rows.append((label, symmetry, said, f"not {kept}", "", "", "", ""))
                continue
            if len(states) == 1:
                rows.append((label, symmetry, said, kept, _shown(a), "", "", "at the start"))
                continue
            if isinstance(a, Quantity) and label in impacted:
                where = "an impact takes it" if label in _HIT else "the impact at its watch takes it"
                rows.append((label, symmetry, said, kept, _shown(a), "", "", f"until {where} (non-variational)"))
                continue
            if isinstance(a, Quantity) and kept.startswith("nothing: "):  # the Rayleigh force takes E: shown, not judged
                rows.append((label, symmetry, said, "-", _shown(a), _shown(b), "", kept.split(": ", 1)[1]))
                continue
            if isinstance(a, Quantity):
                from mathematics.quantity import agrees
                rows.append((label, symmetry, said, kept, _shown(a), _shown(b), "",
                             "agree" if agrees(a, b) else "DISAGREE beyond ranges"))
                continue
            share = abs(b - a) / max(abs(a), 1e-300) if a != 0.0 else abs(b - a)
            rows.append((label, symmetry, said, kept, _shown(a), _shown(b),
                         table.num(share) if a != 0.0 else f"abs {table.num(share)}",
                         _long_run_note(system, name, states, a, b, scene)))
        if len(states) > 1 and _places_move(system, states[0]) and _turning(world) is not None:
            # decision A9.1: E is the energy in the frame of the stars; U or a constraint that turns with the axes
            # does work there, a pull symmetric about Omega's axis does none
            e0, e1 = _energy(system, states[0]), _energy(system, states[-1])
            share = abs(_float(e1) - _float(e0)) / max(abs(_float(e0)), 1e-300)
            said = ("kept: U and the constraints are symmetric about Omega's axis" if share <= 1e-9 else
                    "not kept: U or a constraint turns with the axes and does work in the frame of the stars")
            rows.append((label, "E = T + U (stars)", said.split(":")[0], "E", _shown(e0), _shown(e1),
                         table.num(share), "the axes turn; " + said.split(": ", 1)[1]))
        elif len(states) > 1 and _places_move(system, states[0]):
            e0, e1 = _energy(system, states[0]), _energy(system, states[-1])
            who = "; ".join(what for what, _whom in drivers(world)) or "what holds the constraint to its motion"
            rows.append((label, "E = T + U", "not kept", "E", _shown(e0), _shown(e1), "",
                         f"the constraint moves; {who} does work"))
        translations = [v for n, v, *_ in found if n.startswith("a translation")]
        if translations and all(v != noether.BROKEN for v in translations) and getattr(system, "relativistic", None) is not None:
            invariance.append((label, "no", "Galilean boosts", "Lorentz: yes; L dt = -m c^2 d tau, and a boost keeps "
                               "d tau; all translations kept (decision A11.11)"))
        elif translations and all(v != noether.BROKEN for v in translations):
            invariance.append((label, "yes", "-", "all translations kept, T = 1/2 m |v|^2; boost adds a total "
                               "time derivative; centre of mass uniform"))
        elif any(t.kind in ("given force", "one-sided pair force") and t.bodies[0] in label.split(" and ")
                 for t in world.terms):
            source = "push with no reaction (A2.19)" if any(
                t.kind == "one-sided pair force" and t.bodies[0] in label.split(" and ") for t in world.terms) \
                else "force from outside"
            invariance.append((label, "yes", "translation along the force", f"{source}; U = -F . x; boost adds F . u t, "
                               "a total time derivative"))
        elif any(t.kind == "gravity field" for t in world.terms) or (
                any(t.kind == "uniform field" for t in world.terms)
                and label in [t.bodies[0] for t in world.terms if t.bodies]):
            invariance.append((label, "yes", "translation along the field", "boost adds a total time derivative; "
                               "all bodies fall alike"))
        elif any(t.kind in action.EM_SOURCES.values() for t in world.terms) and \
                any(n in action.charged_names(world) for n in label.split(" and ")):
            invariance.append((label, "no", "translations, boosts", "the given fields' sources held fixed, no recoil "
                               "(A11.15); a boost turns E and B into each other, which Galilean axes do not hold "
                               "(Tier 13a)"))
        else:
            held = "planet" if any(t.kind == "planet field" for t in world.terms) else "anchor"
            invariance.append((label, "no", "translations, boosts", f"{held} held fixed; idealization, small "
                               "parameter m/M"))
        if any(p.kind == "dissipation" for p in world.nonvariational) and "world" in _RECORD and scene is not None:
            record = scene.lagrangian_component().records["world"]
            dense = _picks(record, 400)
            energies = [_energy(system, s) for s in dense]
            work = _rayleigh_work(system, dense)
            rows.append((label, "Rayleigh work", "non-variational", "E", _shown(energies[0]), _shown(energies[-1]),
                         "", f"E falls {table.num(energies[0] - energies[-1], 6)} J; int 2R dt = "
                             f"{table.num(work, 6)} J (trapezoid, 400 states)"))
    header = ("body", "symmetry", "verdict", "keeps", "start", "stop", "drift", "note")
    sections.append(section("Symmetries and what they keep (Noether)",
                            _table(header, rows) or ["none: no system with degrees of freedom"]))
    sections.append(section("The framework's invariance", _table(("body", "Galilean", "breaks", "note"), invariance)
                            or ["none: no free particle the action holds"]))
    if einstein:  # Tier 13b (decision A11.11): the work-energy theorem of T = 1/2 m |v|^2 is Newton's
        sections.append(("Relativity (Lorentz)", relativity(world, groups, scene, names)))
    elif world.form is not None and any(p.mass is not None for p in world.free):
        sections.append(("Work and energy", work_and_energy(world, groups, scene, names)))
    if any(p.kind in ("impact law", "variable mass") for p in world.nonvariational) or any(
            t.kind == "pair force" for t in world.terms):  # Tier 4: impacts, pairs and recoil (A6.6)
        sections.append(("Impacts and momentum", impacts(world, scene, names)))
    if world.form is not None and (action.in_gravitation(world) or action._centred(world)):  # Tier 5 (decision A7.3)
        sections.append(("Orbits (Kepler)", orbits(world, groups)))
    if any("rigid" in p.data or "spin" in p.data for p in world.particles):  # Tier 6 (decisions A7.4, A7.5)
        sections.append(("Rotation (Euler)", rotation(world, groups, scene)))
    if any(p.kind == "contact law" for p in world.nonvariational):  # Tier 7 (decision A7.6)
        sections.append(("Contacts (unilateral constraints)", contacts(world, scene, names)))
    if action.charged_names(world):  # Tier 11a (decision A9.2)
        sections.append(("Charges in fields (Lorentz)", charges_in_fields(world, groups)))
        from simulation.language import principles_magnetic as magnetic_sections
        if magnetic_sections.applies(scene):  # the showcase's bottle (decisions B1, B2)
            sections.append(("The guiding centre (adiabatic invariants)", magnetic_sections.guiding_centre(scene)))
            poles = magnetic_sections.monopole(scene)
            if poles is not None:
                sections.append(("Magnetic charge (Poincare)", poles))
    if any(t.kind == "ring" for t in world.terms) or any(p.kind == "rails drag" for p in world.nonvariational):
        sections.append(("Circuits (Faraday)", circuits(world, groups)))  # Tier 11b (decision A10.3)
    if any(t.kind == "field" for t in world.terms):  # Tier 11c (decision A10.4)
        sections.append(("Fields (Maxwell)", fields(world)))
    if any(t.kind == "gas" for t in world.terms) or any(p.kind in STATISTICAL_KINDS for p in world.nonvariational):
        sections.append(("Statistics (Onsager-Machlup)", statistics_section(world, scene)))  # decision A11.13
    if any(t.kind == "fluid" for t in world.terms) or any(p.kind == "diffusion" for p in world.nonvariational):
        sections.append(("Continuum (the density of L)", continuum(world, scene)))  # decision A11.20
    if any(t.kind == "matter wave" for t in world.terms):  # decision A11.22
        sections.append(("Waves of matter (Schrodinger)", matter_waves(world, scene)))
    if any(t.kind == "atom" for t in world.terms):  # A16b.4, A16b.5
        sections.append(("Atoms (Dirac), and where the theory breaks", atoms(world, scene)))
    if any(t.kind == "matter wave plane" for t in world.terms):  # A14a.17 to A14a.21
        sections.append(("Waves of matter on a plane (Schrodinger, or Newton below the tree's edge)",
                         wave_planes(world, scene)))
    stated = str(getattr(getattr(world.form, "tier", None), "stated", "") or "") if world.form is not None else ""
    if stated in CALCULATOR_TIERS:  # decision A11.23: the worlds of a marker body, their figures in the evidence
        sections.append(("The world's own theory", table.keys(CALCULATOR_TIERS[stated])))
    from simulation.language import principles_late as late
    if stated in late.ACTIONS:  # decisions A12.4 on: Tiers 16a to 19, the tier's action or its reason for none
        sections.append(("The world's own theory", table.keys(late.ACTIONS[stated])))
        found = late.edges(world, scene)
        if found:
            sections.append(("The tree's edges, read from the run", found))
    if stated in ("15a", "15b", "15c", "15d"):  # decision A11.26: Newton's L as the geodesic action's leading term
        sections.append(("Gravity (the geodesic action)", geodesic(world, scene)))
    if scene is not None and getattr(getattr(scene, "moving_fields", None), "charges", None):  # decision A11.5
        sections.append(("Moving charges (Lienard-Wiechert)", moving_charges(scene)))
    if any(t.kind in ("ray", "fermat path", "waves") for t in world.terms):  # Tier 11d (decision A10.5)
        sections.append(("Rays (Fermat)", rays(world, scene)))
    sections.append(("Phase space (Hamilton)", phase_space(world, groups, scene)))
    sections.append(("Well-posedness", _posedness(world, groups)))
    sections.append(("Constraints", _constraints(world)))
    ideal = ideal_parts(world, scene)
    if ideal:
        sections.append(("Ideal parts and impacts", ideal))
    sections.append(("The non-variational parts", _nonvariational(world)))
    if world.subsystems or any("into" in part.data for part in world.nonvariational):
        sections.append(("Subsystems and couplings", subsystem_lines(world, scene)))
    sections.append(("The regime", _regime(world, groups, scene, names)))
    sections.append(("The assumptions", _assumptions(world, groups, scene)))
    return sections


# ---- contacts (Tier 7, decision A7.6) -----------------------------------------------------------------------------


def contacts(world, scene=None, names=None):
    """Lines of the section "Contacts (unilateral constraints)": the constraint and its impact law, each restitution
    the program sets with what it does to T, what keeps or breaks the total momentum, the friction law, and after a
    run each contact of the Scene's log and the total momentum (as Tier 4's impacts)."""
    law = [("constraint", "g(q) >= 0, the gap between two outlines (A7.1, A7.3); at g = 0 an impulse along the normal "
                          "at the contact point, which changes v and w (A7.5): non-variational")]
    rest = [p for p in world.apparatus if p.kind == "restitution"]
    if not rest:
        law.append(("e", "the Scene's default, by Newton's law of impact (A7.6, fitted)"))
    for part in rest:
        e = part.data["e"]
        value = e.to_quantity().value if hasattr(e, "to_quantity") else None
        who = " and ".join(part.bodies) if part.bodies else "every contact"
        effect = ("T kept" if value == 1.0 else "the bodies stay together (T falls by mu v_n^2 / 2)" if value == 0.0
                  else "T grows by (e^2 - 1) mu v_n^2 / 2: an alternate universe (A7.6 bent), energy from nowhere"
                  if value is not None and value > 1.0 else "T falls by (1 - e^2) mu v_n^2 / 2")
        law.append(("e", f"{who}: e = {table.num(value, 6) if value is not None else e}, fitted (A7.6): {effect}"))
    static = [p.name for p in world.particles if p.held == "static"]
    law.append(("P", ("kept across a contact of two free bodies: equal and opposite impulses (A4.3)"
                      + (f"; {', '.join(static)}, held still (A7.8), takes the momentum of a contact with it"
                         if static else ""))))
    if "A4.3" in world.bends:
        law.append(("A4.3 bent", "reaction a share of the action: impulses not equal and opposite, P not kept"))
    if any(p.kind == "friction" for p in world.nonvariational):  # Tier 8 (decision A8.2)
        law.append(("friction", "Coulomb's set-valued law at each contact (A8.3, A19.10): |f_t| <= mu_s N at rest, "
                                "-mu_k N v_t/|v_t| in a slip; R = mu_k N |v_t| of degree one, so T falls at R in a "
                                "slip; fitted mu, the engine's tangential impulse (A7.7)"))
    else:
        law.append(("friction", "none: the impulse has no tangential part, so a sliding contact keeps its tangential "
                                "velocity; Coulomb's set-valued law (A19.10, event-driven, as FRICTION_HEATS_FLOOR) "
                                "enters with set_friction (Tier 8)"))
    law.append(("idealization", "rigid outlines: a contact lasts no time (an infinite speed of sound, A4.5); "
                                "sequential impulses, a fixed number of passes (A7.7), a method"))
    lines = table.keys(law)
    if scene is not None and hasattr(scene, "contacts"):  # the Scene's contact log (A7.17), island by island
        rows = []
        for found in scene.contacts():
            who = " + ".join(scene.get_object(i).name for i in list(found.moving_ids) + list(found.static_ids))
            kept = ", ".join(f"{law_} {'kept' if found.kept[law_] else 'changed'}"
                             + ("" if found.expected[law_] or not found.kept[law_] else "")
                             for law_ in ("momentum", "angular momentum", "energy") if found.expected[law_]
                             or not found.kept[law_])
            rows.append((_shown(found.time), who, _vector_shown(found.before["momentum"]),
                         _vector_shown(found.after["momentum"]), _shown(found.before["energy"]),
                         _shown(found.after["energy"]), kept))
        if rows:
            shown = rows if len(rows) <= 12 else rows[:10] + [("...", f"{len(rows) - 10} more", "", "", "", "", "")]
            lines += _table(("t s", "bodies", "P before", "P after", "T before J", "T after J", "laws"), shown)
            return lines + impacts(replace(world, nonvariational=()), scene, names)[1:]
    return lines + impacts(replace(world, nonvariational=()), scene, names)


# ---- rotation (Tier 6, decisions A7.4 and A7.5) -------------------------------------------------------------------


def rotation(world, groups, scene=None):
    """Lines of the section "Rotation (Euler)": for a rigid body in a plane its T, its torques as -tau theta and its
    angular momentum about the origin, m x x v + I w; for a body turning in space Euler's equations from the action
    (decision A7.5) beside Euler's own at the start, L in space and E kept or not, and the axis-stability verdict."""
    lines = []
    for label, system, states in groups:
        if not system.inertias:
            continue
        torques = [t for t in world.terms if t.kind == "given torque" and t.bodies[0] == label]
        inertia = _float(getattr(system.p(False), "I"))
        lines.append(f"{label}: q = (x, y, theta), T = 1/2 m |v|^2 + 1/2 I theta_dot^2 with I = "
                     f"{table.num(inertia, 6)} kg m^2 from its shape (A6.2)"
                     + (f"; its torque{'s' if len(torques) > 1 else ''} about a fixed axis, U = -tau theta, "
                        "variational (A6.10)" if torques else "; no torque"))
        if len(states) > 1:
            ends = []
            for q, v, _t in (states[0], states[-1]):
                qf, vf = [_float(c) for c in q], [_float(c) for c in v]
                m = _float(getattr(system.p(False), "m"))
                ends.append(m * (qf[0] * vf[1] - qf[1] * vf[0]) + inertia * vf[2])
            pushed = any(t.kind == "given force" and t.bodies[0] == label for t in world.terms)
            kept = ("a force from outside acts; its moment about the origin decides" if pushed else
                    "kept: no torque and no force from outside")
            lines.append(f"{label}: the angular momentum m x x v + I w about the origin, {table.num(ends[0], 6)} "
                         f"kg m^2/s at the start, {table.num(ends[1], 6)} at the stop"
                         + (": changed by the torque's angular impulse" if torques else f" ({kept})"))
    for particle in world.particles:
        if "spin" not in particle.data:
            continue
        lines.extend(_spin_lines(world, particle, scene))
    return lines or ["no rigid body"]


def _spin_lines(world, particle, scene):
    from simulation import action_world
    from simulation.bodies_in_space import sign_changes
    name = particle.name
    held = scene.system(name) if scene is not None else None
    if held is None:
        return [f"{name}: a rigid body in space; Euler's equations and its record are read after a run"]
    body = held.body
    moments = [_float(i) for i in body.tensor.moments]
    omega = [_float(w) for w in held.start[1]]
    chart = action_world.euler_chart_system(name, moments)
    found = [_float(a) for a in chart.accelerations([0.0, 0.0, 0.0], omega, 0.0)]
    euler = [(moments[1] - moments[2]) / moments[0] * omega[1] * omega[2],
             (moments[2] - moments[0]) / moments[1] * omega[2] * omega[0],
             (moments[0] - moments[1]) / moments[2] * omega[0] * omega[1]]
    scale = max(max(abs(e) for e in euler), 1e-300)
    gap = max(abs(a - b) for a, b in zip(found, euler)) / scale
    lines = [f"{name}: its orientation a rotation (SO(3)), T = 1/2 Omega . I Omega, I = diag("
             + ", ".join(table.num(i, 6) for i in moments) + ") kg m^2 on its principal axes (A6.16)",
             f"{name}: Euler's equations from the action: Lagrange's equations in the chart R0 exp([phi]x) at phi = 0 "
             "(Euler-Poincare) give Omega_dot = (" + ", ".join(table.num(a, 6) for a in found) + ") rad/s^2 at the "
             f"start; Euler's I Omega_dot = -Omega x I Omega gives ("
             + ", ".join(table.num(e, 6) for e in euler) + f"): they differ by {table.num(gap, 2)} of the largest"
             + (" (a free spin about a principal axis: both zero)" if scale == 1e-300 else "")]
    rec = held.record
    l0, l1 = rec["L"][0], rec["L"][-1]
    size = max(math.sqrt(sum(c * c for c in l0)), 1e-300)
    drift_l = math.sqrt(sum((a - b) ** 2 for a, b in zip(l0, l1))) / size
    e0, e1 = rec["energy"][0], rec["energy"][-1]
    drift_e = abs(e1 - e0) / max(abs(e0), 1e-300)
    if held.free:
        lines.append(f"{name}: no torque, so space's rotation symmetry keeps L in space and the time shift keeps E "
                     f"(Noether): |L| = {table.num(size, 6)} kg m^2/s, drift {table.num(drift_l, 2)}; E = "
                     f"{table.num(e0, 6)} J, drift {table.num(drift_e, 2)} over the run (the RK4 sub-step's, A6.18)")
    else:
        lines.append(f"{name}: its orbiters' gravity gradient is a torque (a potential of the orientation that holds "
                     f"t as they move), so L in space is not kept: it turns by {table.num(drift_l, 3)} of its size "
                     "over the run (the precession), and E changes by "
                     f"{table.num(drift_e, 3)} of itself")
    order = sorted(range(3), key=lambda k: moments[k])
    spin = max(range(3), key=lambda k: abs(omega[k]))
    if abs(omega[spin]) == 0.0:
        return lines
    small, middle, large = (moments[k] for k in order)
    w = abs(omega[spin])
    if spin == order[1] and small < middle < large:
        rate = w * math.sqrt((middle - small) * (large - middle) / (small * large))
        flips = sign_changes(held, spin)
        lines.append(f"{name}: the spin is about the axis of the middle moment, which is unstable (Euler; the tennis "
                     f"racket theorem): a small wobble grows as exp(sigma t), sigma = Omega sqrt((I2 - I1)(I3 - I2) / "
                     f"(I1 I3)) = {table.num(rate, 4)} 1/s; the run's spin about that axis changes sign {len(flips)} "
                     "times" + (f", first at {table.num(_float(flips[0]), 4)} s" if flips else ""))
    else:
        a, b = (moments[k] for k in range(3) if k != spin)
        i0 = moments[spin]
        product = (i0 - a) * (i0 - b) / (a * b)
        which = "smallest" if spin == order[0] else "largest"
        if product > 0.0:
            lines.append(f"{name}: the spin is about the axis of the {which} moment, which is stable: a small wobble "
                         f"nutates at Omega sqrt((I - Ia)(I - Ib) / (Ia Ib)) = {table.num(w * math.sqrt(product), 4)} "
                         "rad/s and stays small")
        else:
            lines.append(f"{name}: two moments are equal: a symmetric top, its wobble precesses steadily")
    return lines


# ---- orbits (Tier 5, decision A7.3) -------------------------------------------------------------------------------


C_LIGHT = 299792458.0  # m/s, exact by the SI's definition of the metre (1983)


def _cross(a, b):
    """a x b of two places in 2 or 3 axes: the z component alone in a plane (a vector there)."""
    if len(a) == 2:
        return [a[0] * b[1] - a[1] * b[0]]
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _eccentricity(r, v, k, mu):
    """The Runge-Lenz vector over mu k, e = (v x (r x v)) mu / k - r / |r|, of the relative place r and velocity v of
    a pair with U = -k / r and reduced mass mu: its length the eccentricity, its direction the pericentre's."""
    size = math.sqrt(sum(c * c for c in r))
    rv = _cross(r, v)
    if len(r) == 2:
        vxl = [v[1] * rv[0], -v[0] * rv[0]]
    else:
        vxl = _cross(v, rv)
    return [mu * a / k - b / size for a, b in zip(vxl, r)]


def _pairs_of(world, group_names):
    """[(name, mass, strength k_i: G M, or G m)] of a group's members in gravitation, in the group's order."""
    from physics.gravitation.units import G
    out = []
    for name in group_names:
        p = world.particle(name)
        if p.mass is None:  # a body given its motion per unit mass (a clock on the ground) pulls nothing
            continue
        m = _float(p.mass.to_quantity())
        k = _float(p.data["gm"].to_quantity()) if "gm" in p.data else _float(G) * m
        out.append((name, m, k))
    return out


def orbits(world, groups):
    """Lines of the section "Orbits (Kepler)": the law and Bertrand's verdict, the angular momentum, the Runge-Lenz
    vector where U ~ 1/r, and the weak-field edge of the tree read from the run (the start and the stop)."""
    power, metric, rate = action.gravitation_law(world)
    lines = []
    n = 1 - power  # U ~ r^n
    lines.append(f"the law: U = -G m_i m_j / r{'' if power == 2 else f' (R/r)^{power - 2} / {power - 1}'} for each "
                 f"pair, a pull 1/r^{power} (A5.3{', bent' if power != 2 else ''}); the distance by the {metric} metric"
                 + ("; G grows as exp(rate t) (A5.2 bent): L holds t, so E is not kept" if rate is not None else ""))
    if metric != "euclidean":
        lines.append(f"the {metric} metric has no turn that keeps distances: L has no rotation symmetry, so the angular "
                     "momentum is not kept (Noether); Bertrand's theorem does not apply")
    elif power == 2:
        lines.append("U ~ r^-1: by Bertrand's theorem (1873) every bound orbit of two bodies closes, an ellipse "
                     "(Kepler's first law); the extra symmetry keeps the Runge-Lenz vector, the pericentre fixed")
    else:
        lines.append(f"U ~ r^{n}: by Bertrand's theorem no bound orbit closes" + (
            "; for the inverse-cube pull (n = -2) the centrifugal term L^2/(2 mu r^2) has the same power as U, so an "
            "orbit with L^2 < 2 mu k spirals in (Cotes's spirals, 1722)" if power == 3 else
            "; the pericentre precesses") + (f"; in {world.axes} axes Gauss's law gives this power (Ehrenfest 1917)"
                                             if world.axes > 3 else ""))
    for label, system, states in groups:
        names = label.split(" and ")
        members = [m for m in _pairs_of(world, names) if m[0] in action.in_gravitation(world)]
        if len(states) < 2 or not members:
            continue
        axes = world.axes
        ends = []
        for q, v, _t in (states[0], states[-1]):
            xs = [[_float(c) for c in q[i * axes:(i + 1) * axes]] for i in range(len(names))]
            vs = [[_float(c) for c in v[i * axes:(i + 1) * axes]] for i in range(len(names))]
            ends.append((xs, vs))
        masses = [_float(world.particle(nm).mass.to_quantity()) for nm in names]
        total = []
        for xs, vs in ends:
            parts = [_cross(x, [m * c for c in w]) for x, w, m in zip(xs, vs, masses)]
            total.append([sum(p[i] for p in parts) for i in range(len(parts[0]))])
        a, b = total
        size = max(math.sqrt(sum(c * c for c in a)), 1e-300)
        drift = math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))) / size
        kept = metric == "euclidean" and not any(t.kind in ("planet field", "gravity field", "given force")
                                                 for t in world.terms if not t.bodies or t.bodies[0] in names) \
            or action._centred(world)
        lines.append(f"{label}: the angular momentum sum m x x v about the origin, {_vec(a)} kg m^2/s at the start, "
                     f"{_vec(b)} at the stop (drift {table.num(drift)} of it): "
                     + ("kept, U holds the distances alone (rotation symmetry)" if kept else
                        "not kept by L: a field held fixed or the metric breaks the turn"))
        if power != 2 or metric != "euclidean" or rate is not None:
            continue
        heaviest = max(range(len(names)), key=lambda i: masses[i])
        for i in range(len(names)):
            if i == heaviest or names[i] not in [m[0] for m in members]:
                continue
            k = dict((m[0], m[2]) for m in members)[names[heaviest]] * masses[i]
            mu = masses[i] * masses[heaviest] / (masses[i] + masses[heaviest])
            k_pair = k  # U = -k / r for the pair (A5.43: the heavier's G M times the lighter's mass)
            found = []
            for xs, vs in ends:
                r = [p - c for p, c in zip(xs[i], xs[heaviest])]
                w = [p - c for p, c in zip(vs[i], vs[heaviest])]
                e = _eccentricity(r, w, k_pair, mu)
                dist = math.sqrt(sum(c * c for c in r))
                energy = 0.5 * mu * sum(c * c for c in w) - k_pair / dist
                found.append((e, dist, math.sqrt(sum(c * c for c in w)), energy))
            (e0, r0, v0, en0), (e1, _r1, _v1, _en1) = found
            ecc0, ecc1 = math.sqrt(sum(c * c for c in e0)), math.sqrt(sum(c * c for c in e1))
            two = len(names) == 2
            turn = math.degrees(math.atan2(e1[1], e1[0]) - math.atan2(e0[1], e0[0])) if ecc0 > 1e-3 else None  # a near circle has no pericentre to read
            if turn is not None:
                turn = (turn + 180.0) % 360.0 - 180.0
            said = (f"{names[i]} about {names[heaviest]}: the Runge-Lenz vector over mu k, length the eccentricity "
                    f"{table.num(ecc0, 6)} at the start, {table.num(ecc1, 6)} at the stop")
            if turn is not None:
                said += f"; its direction turns {table.num(turn * 3600.0, 4)} arcseconds"
            said += (": kept by the pair's 1/r symmetry, the drift the step's" if two else
                     ": not kept, the other bodies perturb the pair")
            lines.append(said)
            gm = k_pair / masses[i] * (masses[i] + masses[heaviest]) / masses[heaviest]
            phi = gm / (r0 * C_LIGHT ** 2)
            line = (f"{names[i]} about {names[heaviest]}: the weak-field edge (Newtonian to post-Newtonian) at the start, "
                    f"G M/(r c^2) = {table.num(phi, 3)} (M the pair's mass) and v/c = {table.num(v0 / C_LIGHT, 3)}")
            if en0 < 0.0 and ecc0 < 1.0:
                semi = -k_pair / (2.0 * en0)
                advance = 6.0 * math.pi * gm / (C_LIGHT ** 2 * semi * (1.0 - ecc0 ** 2))
                line += (f"; the first omitted term, Einstein's pericentre advance 6 pi G M/(c^2 a (1 - e^2)) at "
                         f"a = {table.num(semi, 6)} m, is {table.num(math.degrees(advance) * 3600.0, 3)} arcseconds an "
                         "orbit, a model error of the Newtonian orbit (note 72)")
            lines.append(line)
    return lines


def _vec(xs):
    return xs and (table.num(xs[0], 6) if len(xs) == 1 else "(" + ", ".join(table.num(x, 6) for x in xs) + ")")


# ---- work and energy (Tier 3, decision A6.3) ----------------------------------------------------------------------



def _q(found):
    """A figure of readings (value, radius) as a Quantity of no dimension, for the report's figures."""
    return Quantity(found["value"], DIMENSIONLESS, found["radius"])


def _windows_of(world):
    """[(label, from, until)]: the terms of L that hold t, each with its window (A0.26, A5.15)."""
    found = []
    for term in world.terms:
        if (_switched(term) and term.kind != "field switch") or term.kind == "scheduled field":
            found.append(term.label)
    for name in action.SWITCHED_FIELDS:
        window = action._window(world.terms, name)
        if window is not None and (window[0] is not None or window[1] is not None):
            start, until = window
            when = (f"from {_shown(start)} s" if start is not None else "from the start") + (
                f" to {_shown(until)} s" if until is not None else "")
            found.append(f"the {name} acts {when}")
    return found


def work_and_energy(world, groups, scene=None, names=None):
    """Tier 3 read from the action. E = T + U is kept where L holds no t (the time shift, Noether); a term of L that
    holds t (a force or a field switched at a moment) changes H by dH/dt = -dL/dt, and that change is the work of
    what switched it. After a run: each body's work by each force against its change of T (A3.11, the work-energy
    theorem), and each group's E at the start and the stop."""
    held_t = _windows_of(world)
    if held_t:
        law = table.keys([("t in L", "; ".join(held_t)),
                          ("law", "dH/dt = -dL/dt: the work of what switches the term; E = T + U not kept (A5.5)")])
    else:
        law = table.keys([("t in L", "none"),
                          ("law", "time shift keeps E = T + U (Noether); constant uniform F is -F . x in U, "
                                  "its work a change of U")])
    named = action.named_integrator(world)
    if scene is None or names is None:
        return section("", law, table.keys([("run", "work and E balance read over a run: tools/world.py principles")]))[1]
    balance, work = [], []
    for label, system, states in groups:
        if len(states) > 1:
            e0, e1 = _energy(system, states[0]), _energy(system, states[-1])
            what = ("work of the terms that hold t" if held_t else
                    "forward Euler drift, 1/2 m g^2 t h in a uniform field; step not variational"
                    if named is not None and abs(e1 - e0) > 1e-9 * max(abs(e0), 1.0) else
                    "kept between impacts; the impact law took it (non-variational)" if _hit(label)
                    else "not kept: the Rayleigh force takes it, dE/dt = -2R" if getattr(system, "rayleigh", None)
                    is not None else "not kept: Q . v adds dE (A11.6 bent)" if getattr(system, "generalized", None)
                    is not None else "kept (Noether)")  # the verdict of the Noether table's time shift (decision A10.2)
            balance.append((label, _shown(e0), _shown(e1), table.num(e1 - e0, 6), what))
    for particle in world.free:
        if particle.mass is None:
            continue
        body = names.get(("body", particle.name))
        if body is None:
            continue
        try:
            account = readings.work_done(scene, getattr(body, "id", body))
        except (ValueError, KeyError, IndexError):
            continue
        since = table.num(account["since"]["value"], 6)
        parts = [(name, _shown(_q(w))) for name, w in account["by_force"].items()]
        if account["by_weight"] is not None:
            parts.append(("weight", _shown(_q(account["by_weight"]))))
        if not parts:
            continue
        verdict = "agree" if account["agrees"] else "DISAGREE beyond ranges"
        for name, value in parts:
            work.append((particle.name, since, f"W {name}", value, ""))
        work.append((particle.name, since, "W total", _shown(_q(account["total"])), ""))
        work.append((particle.name, since, "dT", _shown(_q(account["kinetic_change"])), f"{verdict} (A3.11)"))
    return section("", law, _table(("body", "E start J", "E stop J", "dE J", "note"), balance),
                   _table(("body", "since s", "term", "J", "work-energy theorem"), work))[1]


# ---- impacts and momentum (Tier 4, decision A6.6) ------------------------------------------------------------------


def _vector_shown(v):
    parts = list(v.components) if hasattr(v, "components") else [v]
    return "(" + ", ".join(_shown(c) for c in parts) + ")"


def impacts(world, scene=None, names=None):
    """Tier 4 read from the action: each impact is a unilateral constraint with Newton's law of impact, a fitted law;
    the total momentum is kept across it by translation symmetry (the impulse is equal and opposite, A4.3, A4.5), and
    T is lost by the stated restitution. After a run: each impact from the scene's log (A4.10), and the total momentum
    and the centre of mass at the start and the stop."""
    law = []
    for part in world.nonvariational:
        if part.kind == "impact law":
            e = part.data["e"]
            law += [("law", f"|x1-x2| >= r1+r2, Newton's impact law, e = {e:g} (fitted: {FITTED_NOTE})"),
                    ("P", "kept: equal and opposite impulse along the line of centres (A4.3, A4.5)"),
                    ("T", "kept (e = 1)" if e == 1.0 else
                     "falls (1 - e^2) mu v_n^2 / 2, mu = m1 m2 / (m1 + m2), v_n the closing speed")]
        elif part.kind == "variable mass":
            law.append(("law", f"{part.label}"))
    pairs = {(t.bodies, _text_of_name(t)) for t in world.terms if t.kind == "pair force"}
    for bodies, name in sorted(pairs):
        law.append(("pair", f"{name!r} on {bodies[0]}, {bodies[1]}: U = -F . (x1 - x2); P kept, recoil "
                            f"dp({bodies[0]}) = -dp({bodies[1]}) (A2.15)"))
    if "A4.16" in world.bends:
        law.append(("A4.16 bent", "Descartes's rules keep m |v| in place of m v: P lost across an impact"))
    if "A4.3" in world.bends:
        law.append(("A4.3 bent", "reaction a share of the action: impulses not equal and opposite, P not kept"))
    lines = table.keys(law)
    if scene is None:
        return lines + table.keys([("run", "impacts and P read over a run: tools/world.py principles")])
    events = []
    for found in scene.collisions():
        who = " + ".join(scene.get_object(i).name for i in found.object_ids)
        loss = found.kinetic_before - found.kinetic_after
        events.append((_shown(found.time), who, found.kind, _vector_shown(found.momentum_before),
                       _vector_shown(found.momentum_after), "kept" if found.momentum_kept else "NOT kept",
                       _shown(found.kinetic_before), _shown(found.kinetic_after), _shown(loss)))
    if events:
        lines += _table(("t s", "bodies", "kind", "P before", "P after", "P", "T before J", "T after J", "T lost J"),
                        events)
    else:
        lines += table.keys([("impacts", "none in the run")])
    massive = [p for p in world.particles if p.mass is not None and p.velocity is not None]
    total = scene.total_momentum()
    if massive and total is not None:
        start = None
        mass = None
        for particle in massive:
            m = particle.mass.to_quantity()
            v = action._vector(particle.velocity, world.axes)
            start = m * v if start is None else start + m * v
            mass = m if mass is None else mass + m
        outside = [t for t in world.terms if t.kind in ("planet field", "gravity field", "given force",
                                                          "one-sided pair force")]
        why = ("kept: no force from outside" if not outside else
               "changed by outside forces: " + ", ".join(sorted({t.kind for t in outside})))
        lines += _table(("total", "start", "stop", "unit", "note"),
                        [("P", _vector_shown(start), _vector_shown(total), "kg m/s", why),
                         ("v_cm = P/M", _vector_shown(start * (1.0 / mass)), _vector_shown(total * (1.0 / mass)),
                          "m/s", f"M = {_shown(mass)} kg")])
    return lines


FITTED_NOTE = "not derived from the root, physics/theories/mapping.py"


def _text_of_name(term):
    name = term.data.get("name")
    return getattr(name, "text", None) or getattr(name, "word", None) or str(name)


# ---- phase space (milestone A2) --------------------------------------------------------------------------------------

EPS = 2.0 ** -52  # the binary64 spacing at 1
CLOUD_POINTS = 32  # the cloud's loop: an even count of at least 8, so Richardson's rule has every other point (A10.19)
CLOUD_STEPS = 200  # steps the cloud is carried, or the run's own count where it is shorter
CLOUD_SPREAD = 1e-3  # the cloud's half-axes as a share of the start's scale in q and in p: a small region


def _floats(xs):
    return [_float(x) for x in xs]


def _by_hand(label, system, q, p, t):
    """A2: a world written as H(q, p): Hamilton's equations from the H written (the rows' H plus U, by one seed a
    component) against the compiler's, which steps L, H's Legendre transform; their largest gap a share of each."""
    from mathematics import numbers
    par = system.p(False)

    def whole(qs, ps):
        return system.rows_hamiltonian(qs, ps, t, par) + system.potential(qs, t, par)

    n = len(q)
    direct_q, direct_p = [], []
    for i in range(n):
        tag = numbers.new_tag(False)
        ps = list(p)
        ps[i] = numbers.seeded(p[i], 1.0, tag)
        direct_q.append(_float(numbers.slope(whole(q, ps), tag)))
        tag = numbers.new_tag(False)
        qs = list(q)
        qs[i] = numbers.seeded(q[i], 1.0, tag)
        direct_p.append(-_float(numbers.slope(whole(qs, p), tag)))
    q_dot, p_dot = system.phase_velocity(q, p, t)

    def gap(a, b):
        return max(abs(x - _float(y)) for x, y in zip(a, b)) / max(max(abs(x) for x in a), 1e-300)
    return [("H", f"{label}: written by hand (the `hamiltonian` row + potential rows + planet's pull); the compiler "
                  "steps L = p . q_dot - H at q_dot = dH/dp (A10.5)"),
            ("hand vs compiler", f"{label}: q_dot = dH/dp to {table.num(gap(direct_q, q_dot))}, p_dot = -dH/dq to "
                                 f"{table.num(gap(direct_p, p_dot))} of their size")]


def phase_space(world, groups, scene=None):
    """Lines of the section "Phase space (Hamilton)": H from the Legendre transform and whether H = E; for a world of
    the action's rows after a run, the step's symplectic defect (integrators.symplectic_defect, A10.7) and Liouville's
    theorem on a small cloud of starting states (cloud.PhaseCloud, A10.19)."""
    from physics.analytical import integrators
    notes, rows = [], []
    record = _RECORD.get("world") if world.form is None and scene is not None else None
    for label, system, states in groups:
        if not getattr(system, "coordinates", None):
            continue
        q, v, t = _floats(states[0][0]), _floats(states[0][1]), _float(states[0][2])
        p = _floats(system.momenta(q, v, t))
        h = _float(system.hamiltonian(q, p, t))
        e = _energy(system, states[0])
        if getattr(system, "rows_hamiltonian", None) is not None:
            notes.extend(_by_hand(label, system, q, p, t))
        what = (f"Jacobi T2 - T0 + U; E = {_shown(e)} J differs: the places hold t"
                if _places_move(system, states[0]) else "= T + U = E: no t in the places, T quadratic in q_dot")
        if getattr(system, "linear_in_v", False):  # decision A9.2
            what = "= 1/2 m |v|^2 + q phi = E: q A . v is linear in v and leaves H; p = m v + q A"
        if getattr(system, "relativistic", None) is not None and not _places_move(system, states[0]):  # A11.11
            what = "= sqrt(m^2 c^4 + |p|^2 c^2) + U = gamma m c^2 + U = E: p = gamma m v"
        if _places_move(system, states[0]) and _turning(world) is not None:  # decision A9.1
            what = f"Jacobi E - Omega . J; E = {_shown(e)} J (stars) differs: the axes turn"
        row = [label, _shown(h), "", "", "", what]
        if len(states) > 1:
            q1, v1, t1 = _floats(states[-1][0]), _floats(states[-1][1]), _float(states[-1][2])
            h1 = _float(system.hamiltonian(q1, _floats(system.momenta(q1, v1, t1)), t1))
            share = abs(h1 - h) / abs(h) if h != 0.0 else None
            kept = "kept" if not any(part.kind == "dissipation" for part in world.nonvariational) else "not kept"
            if action.named_integrator(world) is not None:
                kept = f"kept by L; the drift is the program's own step, {action.named_integrator(world)}"
            if any(t.kind == "scheduled field" or _switched(t) for t in world.terms):
                kept = "not kept: L holds t where a force or a field switches"
            elif _hit(label):
                kept = "kept between impacts; an impact changes it"
            row[2] = _shown(h1)
            row[3] = table.num(share) if share is not None else f"abs {table.num(h1 - h)}"
            row[4] = kept
        rows.append(row)
    lines = []
    if rows:
        lines += table.keys([("H", "p . q_dot - L at p = dL/dq_dot, Legendre transform of L (A10.5)")])
    lines += table.keys(notes)
    lines += _table(("body", "H start J", "H stop J", "drift", "kept", "H is"), rows)
    if record is None:
        return lines or ["none: no system with degrees of freedom"]
    from simulation import lagrangian_systems
    _n, dt = lagrangian_systems._substeps(_float(scene.step_size), record.dt)  # the substep the Scene takes (A10.17)
    system, phase = record.system, record.history[0][1]
    step = integrators.phase_step(system, record.method, dt, record.mass)
    jacobian = integrators.step_jacobian(step, phase)
    n2 = len(jacobian)
    largest = max(abs(_float(x)) for row in jacobian for x in row)
    defect = max(abs(_float(x)) for row in integrators.symplectic_defect(jacobian) for x in row)
    ratio = _float(integrators.area_ratio(jacobian))
    # a labelled estimate of the rounding in a defect entry: a sum of n products of two entries, each entry carried
    # through ~2n operations at relative EPS, so (2n)^2 EPS |Phi|^2 with a factor 4 for the Newton tolerance
    bound = 4.0 * n2 * n2 * EPS * max(1.0, largest) ** 2
    symplectic = defect <= bound
    lines += table.keys([("step", f"{record.method}, h = {table.num(dt, 6)} s"),
                         ("defect", f"max |Phi^T Omega Phi - Omega| = {table.num(defect)} at the start; rounding "
                                    f"{table.num(bound)} (estimate): " + ("symplectic (A10.7)" if symplectic else
                                                                          "NOT symplectic")),
                         ("det Phi - 1", table.num(ratio - 1))])
    count = min(CLOUD_STEPS, max(1, len(record.history) - 1))
    m00 = abs(_float(system.mass_and_offset(list(phase.q), phase.t)[0][0][0]))
    q_scale = max(abs(_float(phase.q[0])), 1.0)
    p_scale = max(abs(_float(phase.p[0])), math.sqrt(2.0 * m00 * max(abs(h), abs(e), 1e-300)))
    try:
        from physics.analytical.cloud import PhaseCloud
        cloud = PhaseCloud.disc(phase, CLOUD_SPREAD * q_scale, CLOUD_SPREAD * p_scale, CLOUD_POINTS)
        end = cloud
        for _ in range(count):
            end = end.stepped(step)
    except (ValueError, ArithmeticError) as reason:
        lines += table.keys([("Liouville", f"cloud not carried ({reason})")])
        return lines
    a0, a1 = cloud.invariant(), end.invariant()
    # the polygon through N points misses the curve's area by O(N^-2) at each end; Richardson's rule on the change
    # itself, from the loops of every point, every 2nd and every 4th, gives the change of the curve's area and the
    # size of its own error (A10.19): c* = c_N + (c_N - c_N/2) / 3, its error |c*_N - c*_N/2|
    c = [end.invariant(k) - cloud.invariant(k) for k in (1, 2, 4)]
    fine, coarse = c[0] + (c[0] - c[1]) / 3.0, c[1] + (c[1] - c[2]) / 3.0
    allowed = abs(fine - coarse) + count * 16.0 * EPS * abs(a0)
    verdict = ("kept within the bound (Liouville)" if abs(fine) <= allowed else
               "falls: the Rayleigh force contracts phase space" if fine < 0 and record.method == "rk4" else
               "NOT kept within the bound")
    lines += table.keys([("Liouville", f"loop of {CLOUD_POINTS} states about the start in (q1, p1), {count} steps: "
                                       f"area {_shown(a0)} -> {_shown(a1)} J s; Richardson change "
                                       f"{table.num(fine / abs(a0))} of it, bound {table.num(allowed / abs(a0))} "
                                       f"(rule's error + {count} x 16 EPS, estimate): {verdict}")])
    return lines


def _posedness(world, groups):
    pairs = []
    masses = [(p.name, p.mass.to_quantity()) for p in world.particles if p.mass is not None]
    negative = [n for n, m in masses if m.upper < 0.0]
    if negative:
        pairs.append(("ill-posed", f"{', '.join(negative)}: negative mass, T not positive definite, E has no floor; "
                                   "with a positive partner the pair runs away together (Bondi 1957)"))
    else:
        pairs.append(("masses", "all positive: T positive definite" if masses else
                      "none: L per unit mass, T = 1/2 |v|^2"))
    for label, system, states in groups:
        power = _central_power(world, system, states[0])
        if power is not None:
            n = power
            closed = abs(n + 1.0) < 1e-6 or abs(n - 2.0) < 1e-6
            pairs.append(("Bertrand", f"{label}: U ~ r^{n:.4g} about the anchor: "
                          + ("closed bound orbits (n = -1 or 2)" if closed else
                             "no closed orbits, a bound orbit precesses" + ("; n = -2 (inverse cube) spirals in or out"
                                                                            if abs(n + 2.0) < 1e-6 else ""))))
            if abs(n + 2.0) < 1e-6:
                pairs.append(("Ehrenfest 1917", "d axes give a force 1/r^(d-1) (Gauss); d = 4, the inverse cube: no "
                                                 "stable orbit, one reason for three axes"))
    return table.keys(pairs)


def _central_power(world, system, state):
    """The power n of U ~ r^n about the one anchor, read from U along the start's ray at r, 2r and 4r; None where the
    world has no anchor, more than one particle or no single power."""
    if world.form is not None or len(world.anchors) != 1 or len(world.particles) != 1 or world.constraints:
        return None
    if any(t.kind == "planet field" for t in world.terms):
        return None
    q = [_float(x) for x in state[0]]
    centre = [_float(c.value) for c in world.anchors[0].place.components]
    if len(q) != len(centre):
        return None

    def u(scale):
        place = [c + scale * (x - c) for x, c in zip(q, centre)]
        return _float(system.potential_energy(place, 0.0))

    u1, u2, u4 = u(1.0), u(2.0), u(4.0)
    if u1 == 0.0 or u2 / u1 <= 0.0 or u4 / u2 <= 0.0:
        return None
    n1, n2 = math.log2(u2 / u1), math.log2(u4 / u2)
    return n1 if abs(n1 - n2) < 1e-9 else None


def _nonvariational(world):
    rows = []
    for p in world.nonvariational:
        into = p.data.get("into")
        effect = {"dissipation": "dE/dt = -q_dot . dR/dq_dot (2R for R quadratic, R for degree one); breaks the time "
                                 "shift and the momenta it touches; E goes into " + (into.text if into is not None
                                                                                      else "the surroundings"),
                  "impact": "takes p and T at the event; no symmetry survives it",
                  "impact law": "acts at the unilateral constraint alone, L between impacts; impulse equal and "
                                "opposite, P kept; T kept for e = 1, falls for e < 1",
                  "variable mass": "rocket + exhaust momentum kept (A4.13); the rocket alone is open",
                  "rate law": "v = k x has no L = T - U: outside the action",
                  "dashpot": "a Rayleigh function: dE/dt = -2R; with b < 0 fed from outside it puts E in",
                  "drag": "a Rayleigh function of a medium outside: dE/dt = -2R; breaks the time shift and the "
                          "translations",
                  "air drag": "-1/2 rho C_d A |v| v: dE/dt = -|F| |v|; breaks the time shift and the translations",
                  "friction": "set-valued, R of degree one: E falls at R in a slip, nothing at rest (A19.10)",
                  "rope": "a unilateral constraint: no work while taut; a jerk taut takes T",
                  "pulley": "a unilateral constraint: no work while taut (an ideal wheel)",
                  "chain": "the engine's beads: their springs are potentials, the run keeps E between meetings"}.get(
            p.kind, "")
        label = p.label
        if p.kind == "impact law":
            e = p.data["e"]
            label = f"|x1-x2| = r1+r2, Newton e = {e:g}" + (", the bodies stick" if e == 0.0 else "") + \
                " (fitted, A4.8; P kept A4.10)"
        elif "Lagrangian" in label:
            effect = "outside the action"
        rows.append((p.kind, label, effect))
    return _table(("kind", "what", "effect"), rows) or table.keys([("none", "the world is variational whole")])


def subsystem_lines(world, scene):
    """Each subsystem's place on the grid and its state after the run, each coupling's place, and the balance."""
    from physics.theories import grid
    from simulation import subsystems
    theory = world.theory if world.theory in grid.tree.NODES else grid.tree.NEWTONIAN
    mechanics = grid.Place(theory, grid.PARTICLES)
    pairs = [("motion", mechanics.name())]
    places = {"motion": mechanics}
    for part in world.subsystems:
        places[part.label] = grid.Place(theory, part.data["grain"].text)
        pairs.append((part.label, places[part.label].name()))
    for part in world.nonvariational:
        into = part.data.get("into")
        if into is None:
            continue
        coupling = grid.Coupling("dissipation", part.label, ("motion", into.text),
                                 (mechanics, places.get(into.text, mechanics)))
        pairs.append((part.label, f"motion -> {into.text}, {coupling.note}; fitted where its coefficient is "
                                  "measured (A19.8)"))
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    found = subsystems.report(record) if record is not None else None
    if found is None:
        return table.keys(pairs)
    for row in found["subsystems"]:
        n = grid.particles_of_a_solid(row["capacity"])
        tau = table.num(row["relaxation"] / record.phase.t) if row["relaxation"] and record.phase.t else "not read"
        pairs += [(f"{row['name']}.U", f"{table.num(row['u'], 6)} J"),
                  (f"{row['name']}.T", f"{table.num(row['t0'], 6)} K -> {table.num(row['t'], 8)} K "
                                       f"(dT = U/C = {table.num(row['u'] / row['capacity'], 4)} K)"),
                  (f"{row['name']}.S", f"+{table.num(row['entropy'], 4)} J/K >= 0 (least P "
                                       f"{table.num(found['least_power'], 3)} W)"),
                  (f"{row['name']}.grain", f"tau/t {tau}; 1/sqrt(N) {table.num(1 / math.sqrt(n))} "
                                           "(N = C/3k_B, Dulong-Petit)")]
    r = found["residuals"]
    pairs += [("E0 - E - U", f"{table.num(r[0], 3)} J at h; {table.num(r[1], 3)} at h/2; {table.num(r[2], 3)} at h/4"),
              ("balance", f"{'closed' if found['closed'] else 'NOT closed'}: extrapolated "
                          f"{table.num(found['extrapolated'])} +- {table.num(found['window'])} J (order "
                          f"{found['order']}, ratio {table.num(found['ratio'], 3)}), estimate (A19.8)")]
    return table.keys(pairs)


def _constraints(world):
    """The constraints, each variational: an ideal holonomic constraint does no work in a virtual displacement
    (d'Alembert), so it enters the action by eliminating coordinates; one that moves with t keeps h, not E."""
    rows = []
    for p in world.constraints:
        if p.kind == "prescribed path":
            rows.append(("prescribed path", p.label, "motion given rather than found; zero dof; the driver supplies the "
                                                    "energy"))
        elif p.kind == "joint":  # decision I1
            rows.append(("holonomic", p.label, "ideal: no work in a virtual displacement; held by a Lagrange multiplier, "
                                              "the step projected back onto g = 0"))
        elif p.kind == "unilateral":  # decision I1
            rows.append(("unilateral", p.label, "pushes only (lambda >= 0), no work while it holds; lets go where "
                                               "lambda falls to 0; an inelastic impact where it closes takes energy"))
        elif p.kind in ("distance joint", "hinge"):
            rows.append(("holonomic", p.label, "ideal: no work in a virtual displacement; solved by impulses, "
                                              "Lagrange's multipliers (A7.7)"))
        else:
            tail = "" if "eliminated" in p.label else "; eliminated by its coordinate"
            rows.append(("holonomic", p.label, f"ideal: no work in a virtual displacement (d'Alembert){tail}"))
    frame = _turning(world)
    if frame is not None:  # decision A9.1: the turning axes, a part of T
        rows.append(("turning frame", frame.label, "T = 1/2 m |v + Omega x r|^2: Coriolis -2 m Omega x v and "
                     "centrifugal -m Omega x (Omega x r) from L, no force typed; h kept, no motor"))
    for particle in world.particles:
        if particle.held == "by":
            moving = _holds_t(particle.data.get("tree"))
            rows.append(("holonomic", f"{particle.name}'s place = r(q, t)", "moves with t (rheonomic): the motor does work, "
                         "h kept, not E" if moving else "fixed (scleronomic): no work"))
    return _table(("kind", "what", "effect"), rows) or table.keys([("none", "every particle is free")])


def ideal_parts(world, scene):
    """Decision I2: each ideal part's edge with its small parameter read from the run, and decision I1's energy
    ledger: the energy each unilateral impact takes, and the balance E0 - E - (the impacts) over the main run."""
    from physics.theories import tree as theory_tree
    from simulation.language import regime
    rows = []
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    system = record.system if record is not None else None
    states = regime.states_of(world, scene, None) if system is not None else []
    read = {s.term.parameter.key.split(".", 1)[1]: s for s in theory_tree.judge_ideal(states)}
    for p in world.terms:
        if p.kind != "idealization":
            continue
        edge = p.data["edge"].text
        resolved = p.data["resolved"].text if "resolved" in p.data else "-"
        step = read.get(edge)
        if step is None:
            rows.append((p.label.split(":")[0], edge, "-", "-", resolved))
        else:
            size = "" if step.term.exact else "~"
            rows.append((p.label.split(":")[0], edge, f"{step.largest:.3g}", f"{size}{step.correction:.3g}", resolved))
    out = _table(("part", "edge", "small max", "correction", "resolved by"), rows)
    held = [c for c in world.constraints if c.kind in ("joint", "unilateral")]
    if system is None or not held or len(record.history) < 2:
        return out
    h = max((i[3] for i in system.impacts), default=None)
    main = [i for i in system.impacts if i[3] == h]
    first, last = record.history[0], record.history[-1]

    def energy(phase):
        st = system.to_state(phase)
        q = [float(getattr(x, "value", x)) for x in st.q]
        v = [float(getattr(x, "value", x)) for x in st.q_dot]
        return float(getattr(system.energy_function(q, v, st.t), "value", system.energy_function(q, v, st.t)))

    e0, e1 = energy(first[1]), energy(last[1])
    taken = sum(i[2] for i in main)
    by = {}
    for i in main:
        by.setdefault(i[1], [0, 0.0])
        by[i[1]][0] += 1
        by[i[1]][1] += i[2]
    out += _table(("constraint", "impacts", "energy taken J"), [(k, n, f"{e:.6g}") for k, (n, e) in by.items()])
    dissipated = "" if system.rayleigh is None else " (a Rayleigh function also takes energy: see its ledger)"
    out += table.keys([("E start", f"{e0:.9g} J"), ("E stop", f"{e1:.9g} J"), ("impacts", f"{taken:.9g} J"),
                       ("balance", f"E0 - E - impacts = {e0 - e1 - taken:.3g} J{dissipated}")])
    return out


def _regime(world, groups, scene=None, names=None):
    """The tree's inference over the run's states (simulation/language/regime.py: infer, then walk from the node it
    picks to the root), and the steps; at the start alone (the sandbox's Guide, no run) the walk is left to the run."""
    from simulation.language import regime
    pairs, walk = [], []
    if scene is None:
        pairs.append(("regime walk", "read from a run: tools/world.py principles or theory"))
    else:
        states = regime.states_of(world, scene, names)
        precision, basis = regime.precision_of(scene, names, states)
        inference = regime.infer(world, states, precision, basis)
        pairs += [("theory", regime.tree.SHORT[inference.node]), ("precision", f"{table.num(precision)} m, {basis}")]
        walk = list(inference.lines)
        if inference.warning:
            walk.append(f"warning: {inference.warning}")
    if world.form is not None:
        pairs.append(("steps", integrator(world, groups, _SCENE.get("scene"))[0]))
    else:
        method, _ids = integrator(world, groups, None)
        why = {"rk4": "RK4 (non-variational): a variational step drops the Rayleigh force or needs a positive M",
               "stormer-verlet": "Stormer-Verlet, variational (Marsden and West 2001): H = T(p) + U(q), M constant",
               "implicit-midpoint": "implicit midpoint, variational (Marsden and West 2001): M depends on q"}
        pairs.append(("steps", f"{why.get(method, method)}; Richardson's estimate in the Systems panel"))
    return table.keys(pairs) + walk


_RECORD = {}
_SCENE = {}


def system_record(groups):
    return _RECORD.get("world")


def _speeds(system, q, v, t):
    from mathematics import numbers
    qf, vf, tf = [_float(x) for x in q], [_float(x) for x in v], _float(t)
    tag = numbers.new_tag(False)
    qs = [numbers.seeded(x, w, tag) for x, w in zip(qf, vf)]
    ts = numbers.seeded(tf, 1.0, tag)
    out = []
    for x in system.places_of(qs, ts, system.p(False)):
        velocity = numbers.slope(x, tag)
        out.append(math.sqrt(sum(_float(c) ** 2 for c in velocity.components)))
    return out


def _holds_t(tree):
    """Whether an expression tree of the action's rows holds the time."""
    if isinstance(tree, dict):
        return "t" in tree or any(_holds_t(v) for v in tree.values())
    if isinstance(tree, list):
        return any(_holds_t(v) for v in tree)
    return False


def drivers(world):
    """[(what, on whom)]: what outside the bodies does work on them, read from the world: a constraint that moves (a
    place_by that holds t, driven by a motor), a prescribed path, a field switched on at a moment, a Rayleigh force."""
    found = []
    for particle in world.particles:
        if particle.held == "by" and _holds_t(particle.data.get("tree")):
            found.append((f"motor of {particle.name}'s place = r(q, t) (holds t)", particle.name))
    for term in world.terms:
        if term.kind == "scheduled field":
            found.append((f"field switched at its moment ({term.label})", term.bodies[0]))
        elif _switched(term) and term.kind == "field switch":
            found.append((f"field switch at its moment ({term.label})", "the bodies"))
        elif term.kind == "given force" and term.data.get("force") is not None:
            found.append((f"push from outside ({term.label})", term.bodies[0]))
        elif term.kind == "one-sided pair force" and term.data.get("force") is not None:
            found.append((f"push with no reaction ({term.label})", term.bodies[0]))
    for part in world.nonvariational:
        if part.kind == "dissipation":
            found.append(("Rayleigh force, drag of a medium outside", ", ".join(part.bodies) or
                          "the bodies"))
    return found


BORIS = ("Boris, the engine's step (A11.12): second order, time-reversible, volume-preserving in phase space (Qin et al., "
         "Phys. Plasmas 20, 084503, 2013); not variational for a general field (Ellison, Burby and Qin, J. Comput. Phys. "
         "301, 489, 2015); in a uniform B it turns v by 2 atan(qBh/2m), not qBh/m, a phase error that is proven")


def charges_in_fields(world, groups):
    """Tier 11a (decision A9.2): the charges' L = 1/2 m |v|^2 - q phi + q A . v, its terms by source, the canonical
    momentum p = m v + q A beside the mechanical m v at the start, the gauge symmetry (L moves by q dchi/dt, a total
    derivative: the equations do not change, checked at the start in a second gauge) and the integrator."""
    pairs = [("L", "sum 1/2 m |v|^2 - q phi(x) + q A(x) . v, SI units (A11.4); E = -grad phi, B = curl A")]
    for t in world.terms:
        if t.kind in action.EM_SOURCES.values():
            pairs.append((t.kind, t.label))
        elif t.kind == "coulomb":
            pairs.append(("Coulomb pairs", t.label))
    pairs.append(("Euler-Lagrange", "d/dt (m v + q A) = q grad(A . v) - q grad phi, so m dv/dt = q (E + v x B): the "
                  "Lorentz force (A11.6), from L"))
    rows = []
    magnetic = any(t.kind in ("uniform B", "wire", "loop", "magnet", "monopole") for t in world.terms)
    charged = [g for g in groups if any(n in action.charged_names(world) for n in g[0].split(" and "))]
    for label, system, states in charged:
        q, v, t = states[-1]  # the last state the run reached: the charge has moved off its start
        qf, vf, tf = _floats(q), _floats(v), _float(t)
        canonical = _floats(system.momenta(qf, vf, tf))
        par = system.p(False)
        axes = world.axes
        for k, name in enumerate(label.split(" and ")):
            m = _float(getattr(par, f"m{k}"))
            mech = [m * x for x in vf[k * axes:(k + 1) * axes]]
            can = canonical[k * axes:(k + 1) * axes]
            gap = [c - w for c, w in zip(can, mech)]
            rows.append((name, _vec(mech), _vec(can), _vec(gap),
                         "p = m v + q A: differs, A is not zero here" if any(abs(g) > 0.0 for g in gap)
                         else "p = m v: A = 0 here in this gauge" if magnetic else
                         "p = m v: no source of B, A = 0 in this gauge"))
    lines = table.keys(pairs)
    pairs_at = "at the last state of the run" if charged and len(charged[0][2]) > 1 else "at the start"
    if rows:
        lines += table.keys([("momenta", pairs_at)]) + _table(("body", "m v kg m/s", "p = dL/dv", "q A", "note"), rows)
    gauge = _gauge_check(world, charged)
    lines += table.keys([("gauge", "A -> A + grad chi, phi -> phi - d chi/dt moves L by q d chi/dt, a total time "
                          "derivative: the same paths (a symmetry of the action; by Noether's second theorem it "
                          "goes with the conservation of charge)"), ("gauge check", gauge),
                         ("integrator", BORIS)])
    return lines


def _vec(xs):
    return "(" + ", ".join(table.num(x, 6) for x in xs) + ")"


def _gauge_check(world, charged):
    """The Euler-Lagrange accelerations at the start in the world's gauge and in a second one, A' = A + grad chi with
    chi = g x y (g = 1 T): equal within the rounding, or why the check is left out."""
    if not charged:
        return "left out: no system of the charges (a part the action does not evaluate)"
    from simulation import action_world
    _label, system, states = charged[0]
    q, v, t = (_floats(states[-1][0]), _floats(states[-1][1]), _float(states[-1][2]))
    shifted = action_world.regauged(system)
    a = [_float(x) for x in system.accelerations(q, v, t)]
    b = [_float(x) for x in shifted.accelerations(q, v, t)]
    worst = max(abs(x - y) for x, y in zip(a, b)) / max(max(abs(x) for x in a), 1e-300)
    p0, p1 = system.momenta(q, v, t), shifted.momenta(q, v, t)
    moved = any(not _same(x, y) for x, y in zip(p0, p1))
    return (f"chi = (1 T) x y, at the last state: the accelerations agree to {table.num(worst, 2)} of the largest; "
            f"the canonical momentum {'moves by q grad chi' if moved else 'does not move here'}: p depends on the "
            "gauge, m v does not")


def _same(x, y):
    return _float(x) == _float(y)


def integrator(world, groups, scene):
    """(name, registry ids) of the method that steps the world's free bodies."""
    if world.form is None:
        record = _RECORD.get("world")
        method = getattr(record, "method", None) or (getattr(groups[0][1], "method", None) if groups else None)
        if method is None and groups:
            from simulation import lagrangian_systems
            system = groups[0][1]
            method = "rk4" if system.rayleigh is not None or system.indefinite else \
                lagrangian_systems.default_method(system)
        method = method or "stormer-verlet"
        return method, {"stormer-verlet": ("A10.9", "A10.7"), "implicit-midpoint": ("A10.8", "A10.7"),
                        "rk4": ("A10.10",), "forward-euler": ("A10.10",)}.get(method, ())
    massive = any(p.mass is not None for p in world.free)
    if action.charged_names(world):  # decision A9.2: Boris steps the charges
        return BORIS, ("A11.12", "A5.6")
    named = action.named_integrator(world)
    dissipative = any(p.kind in ("dashpot", "drag", "air drag", "friction") for p in world.nonvariational)
    if massive and named is not None and dissipative:  # decision A8.3: the program's own step, with a Rayleigh force
        return (f"{named.replace('_', ' ')}, the program's own (A6.2), for the bodies with a mass: the engine's spring "
                "world steps them with their springs, dashpots and drag; a Rayleigh force is outside a variational "
                "step", ("A9.6", "A5.5", "A5.6"))
    if massive and named is not None and named.replace("_", " ") == "velocity verlet":  # decision A7.1
        return ("velocity verlet, the program's own integrator, for the bodies with a mass: it is Stormer-Verlet, the "
                "variational step of L = T - U (Marsden and West 2001), so the engine's World steps the action's own "
                "discrete equations", ("A5.5", "A5.6", "A10.9"))
    if massive and named is not None:  # A6.2: the program's own step is its subject
        return (f"{named}, the program's own, for bodies with a mass (the method is its subject; the engine gives "
                "the step)", ("A5.5", "A5.6", "A0.18"))
    held = bool(getattr(scene, "_action_bodies", None)) if scene is not None else massive and action.STEP_BY_ACTION
    if massive and held:
        return ("Stormer-Verlet, variational for L = T - U, bodies with a mass (truncation estimated, A5.6); exact "
                "x(t) for bodies with no mass", ("A10.9", "A5.6", "A0.18"))
    planet = any(t.kind == "planet field" for t in world.terms)
    stepped = getattr(scene, "integrator", None) if scene is not None else None
    if massive and stepped and stepped != "explicit euler":
        return f"{stepped} for bodies with a mass, closed form for the rest", ("A5.5", "A5.6", "A0.18")
    if massive and planet:
        return ("closed form of the planet's pull held over each step, error bounded (A5.28)",
                ("A0.15", "A0.18"))
    return "closed form of a constant acceleration (exact)", ("A0.15", "A0.18")


def _assumptions(world, groups=(), scene=None):
    """The assumptions the run relies on, derived from the world: its particles, axes, fields, constraints, integrator
    and non-variational parts, each by its registry id where the registry has one."""
    principles_, limits, idealizations, notes = ["A10.1", "A0.1", "A0.4", "A1.1"], [], [], []
    masses = [p for p in world.particles if p.mass is not None]
    planet = any(t.kind == "planet field" for t in world.terms)
    potentials = [t for t in world.terms if t.kind in ("potential", "lagrangian")]
    if masses and not any("A2.2" in b for b in world.bends):
        principles_.append("A2.2")
    if groups:
        principles_.append("A10.6")
    if world.form is None or world.constraints:
        principles_.append("A10.4")
    if planet:
        principles_ += ["A5.3", "A5.4"]
        limits.append("A5.1")
    if world.form is not None and action.in_gravitation(world):  # Tier 5 (decision A7.3)
        principles_ += ["A5.3", "A5.4", "A5.12"]
        limits.append("A5.1")
        if any("gm" in p.data for p in world.particles):
            principles_.append("A5.43")
    if planet or potentials or len(masses) > 1:
        limits.append("A10.15")
    method, ids = integrator(world, groups, scene)
    if world.axes == 1:
        idealizations.append("A0.13")
    if all(p.mass is None or p.mass.to_quantity().lower > 0 for p in masses):
        idealizations.append("A2.1")
    driven = drivers(world)
    if not driven and not any(p.kind in ("impact", "rate law") for p in world.nonvariational):
        idealizations.append("A0.3")
    rows = []
    for group, chosen in (("principle", principles_), ("limit", limits), ("idealization", idealizations)):
        rows += [(group, i, _title(i)) for i in dict.fromkeys(chosen) if _title(i)]
    rows.append(("steps", " ".join(i for i in ids if _title(i)) or "-", method.split(",")[0]))
    shape = {1: "a point on a line", 2: "a point in a plane", 3: "a point in space"}.get(world.axes,
                                                                                     f"a point in {world.axes} axes")
    free = [p.name for p in world.particles if p.held not in ("path", "static")]

    if free:
        rows.append(("idealization", "-", f"{', '.join(free)}: {'each ' if len(free) > 1 else ''}{shape}, no size, "
                                          "shape or spin"))
    for what, whom in driven:
        rows.append(("open system", "-", f"{what} does work on {whom}: the bodies' energy not kept"))
    if planet:
        rows.append(("idealization", "A5.1", "planet held still, its pull felt at once; small parameters in the regime"))
    if world.anchors:
        rows.append(("idealization", "-", f"{', '.join(a.name for a in world.anchors)} held fixed, infinite mass"))
    held = [a.name for a in world.anchors] + (["the planet"] if planet else [])
    if held and "A0.3" in idealizations:
        rows.append(("closed in E", "-", f"{' and '.join(held)}, held still: a static field, no work over the run; "
                                         "it takes the momentum the bodies lose"))
    if any(c.kind == "rod" for c in world.constraints):
        rows.append(("idealization", "-", "rod rigid: a push travels at once (infinite speed of sound)"))
    if any(p.held == "by" for p in world.particles):
        rows.append(("idealization", "-", "place = r(q, t): an ideal holonomic constraint: frictionless, no work in a "
                                          "virtual displacement (d'Alembert)"))
    return _table(("kind", "id", "assumption"), rows)


def text(sections) -> str:
    out = []
    for title, lines in sections:
        out.append(title)
        out.extend(f"  {line}" for line in lines)
    return "\n".join(out)


def markdown(sections) -> str:
    """The report for a Markdown pane (the sandbox's Guide): a title in bold, then each run of lines with the same
    count of cells (cells are told apart by two spaces) as a table, its first line the header."""
    import re
    out = []
    for title, lines in sections:
        out.append(f"**{title}**\n")
        runs = []
        for line in lines:
            cells = [c.replace("|", "\\|") for c in re.split(r"  +", line.strip())]
            head = isinstance(line, _Header)
            if runs and not head and len(runs[-1][1][0]) == len(cells):
                runs[-1][1].append(cells)
            else:
                runs.append((head, [cells]))
        for head, run in runs:
            width = len(run[0])
            out.append("| " + " | ".join(run[0] if head else [" "] * width) + " |")
            out.append("|" + "---|" * width)
            out.extend("| " + " | ".join(row) + " |" for row in (run[1:] if head else run))
            out.append("")
    return "\n".join(out)


def world_of(text, file):
    """The ActionWorld of a program's text, or None where it has an error or the action does not hold it."""
    from simulation.language import pipeline
    checked = pipeline.check(text, file=str(file))
    if checked.errors or checked.form is None:
        return None
    _form, world = action.through(checked.form)
    return _rows_world(checked.form) if isinstance(world, str) else world


def for_program(path):
    """(sections, errors): check and run a program, then report its principles."""
    from simulation.language import pipeline, run as language_run
    path = Path(path)
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path))
    if checked.errors or checked.form is None:
        return None, checked
    form, world = action.through(checked.form)
    if isinstance(world, str):
        world = _rows_world(form)
        if world is None:
            return None, checked
    result = language_run.run(form)
    return report(world, result.scene, result.names), checked


def _rows_world(form):
    """The ActionWorld a form of the action's rows carries in its add_action_system call."""
    call = next((c for c in form.calls if c.method == "add_action_system"), None)
    if call is None:
        return None
    return action.decode(call.args["system"].value.args["text"].text)
