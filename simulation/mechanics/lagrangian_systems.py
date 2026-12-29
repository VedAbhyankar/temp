"""Systems in generalized coordinates in a scene: Tier 10's support, a component the Scene holds.

A system lives in the scene by name (A10.17): a catalogue entry built with its parameters,
drawn by the places of its masses, and stepped on the scene's one clock by its own
integrator, in as many equal substeps as keep each at or under its chosen dt. Its state is
held in Hamilton's form, (q, p), in floats; every reading is worked in the proven
arithmetic from that state. Beside the run a shadow run at half the substep gives
Richardson's estimate of the truncation (A10.10), and every SYMPLECTIC_EVERY steps the
step's Jacobian is checked symplectic (A10.7).

A twin is a second system, a copy of the first, started a set offset away in one
coordinate (A10.20); their separation is read every step. A phase cloud is a loop of states
about a system's own, stepped with it, its area read with its estimate (A10.19). A section
is a surface q_i = c of one system's states: every substep that crosses it adds a point
(q, p) with its window (A10.14). The laws a
system keeps are read from its Lagrangian's symmetries (A10.18): each promised quantity is
checked against its start every step.

The statistical systems of Tier 12 are the Scene's other kind of system (simulation.mixins.systems).

Derivation: docs/notes/tier_notes/tier10.md, "The simulation".
"""

import math

from mathematics.core.quantity import SECOND, Quantity
from physics.analytical import catalog, central, chaos, integrators, krawczyk, noether
from physics.analytical.cloud import PhaseCloud
from physics.analytical import typed
from physics.analytical.coordinates import Coordinates, PhaseState, State
from physics.analytical.lagrangian import LagrangianSystem
from mathematics.linalg.linear import SingularMassError
from physics.analytical.section import PoincareSection
from simulation.solvers import handover
from simulation.mechanics import subsystems

READS_METRIC = ("central power",)  # A1.3: the kinds whose pull measures by the universe's metric
UNIVERSE_KEYS = {"metric": "A1.3", "exponent": "A5.3"}  # a central pull's laws, as bent (A0.43)
ON_TURNING_GROUND = ("foucault pendulum", "eastward fall")  # A5.30: their places turn
METHODS = ("implicit-midpoint", "stormer-verlet", "yoshida4", "rk4", "rk45", "forward-euler")
SYMPLECTIC_EVERY = 100  # steps between checks of a step's Jacobian (A10.7, question Q5)
KEPT_SHARE = 1e-9  # a kept quantity's drift from rounding, as a share of its scale (A10.18)


class SystemError(ValueError):
    """A system's step the scene cannot take; the scene raises it as a ValidationError."""


class Record:
    """A system as the scene holds it: its kind and parameters, its engine system, its start
    (q, q_dot) in floats, its integrator and its largest substep, its state now (q, p), its
    shadow at half the substep, and what each step logged."""

    __slots__ = (
        "name", "kind", "parameters", "system", "start", "method", "dt", "phase", "shadow", "quarter", "spans", "ledger", "validity", "handovers",
        "history", "twin_of", "offset", "symplectic", "kept_start", "promises", "steps", "mass",
        "universe", "e_start",
    )  # fmt: skip

    def __init__(self, name, kind, parameters, system, start):
        self.name, self.kind, self.parameters, self.system = name, kind, parameters, system
        self.start = start
        self.method, self.dt = default_method(system), None
        self.twin_of, self.offset = None, None
        self.universe = ()  # the parameters the scene's universe sets for the caller (A0.43)
        self.restart()

    def restart(self):
        """Back to the start: the state, the shadow and the logs (A0.24)."""
        q, q_dot = self.start
        variants = getattr(self.system, "variants", None)
        if variants:  # A4: an adaptive world starts in the theory its start lies in (simulation/handover.py)
            self.system = variants[self.system.start_theory]
            if self.system.method is None and self.method in ("stormer-verlet", "yoshida4", "implicit-midpoint"):
                self.method = default_method(self.system)
        self.validity, self.handovers = [], []  # A4: (t, theory, margin) each step; each handover's log
        self.phase = self.system.to_phase(State(q, q_dot, 0.0))
        self.shadow = self.quarter = self.phase
        self.spans = None  # a world of the action's rows: each run's substep states over the last step (A10.10)
        self.ledger = subsystems.Ledger() if getattr(self.system, "parts", ()) else None  # A19.8: the energy taken
        self.mass = None
        if self.method in ("stormer-verlet", "yoshida4"):  # A10.9: M checked constant once, then kept
            self.mass = integrators.separable_mass(self.system, list(q), 0.0)
        self.history = [(0.0, self.phase, self.hamiltonian(self.phase))]
        self.symplectic, self.steps = None, 0
        judged = [(q, q_dot, 0.0)]
        if getattr(self.system, "probed", False):  # a world of the action's rows: also a generic state beside the
            # start, so a symmetry the start holds by its place alone (a body on an axis) is not promised (A10.6)
            judged.append(([x + 0.37 * (i + 1) for i, x in enumerate(q)],
                           [v + 0.23 * (i + 1) for i, v in enumerate(q_dot)], 0.41))
        self.promises = noether.promised_quantities(self.system, judged)
        self.kept_start = self.kept_now()
        self.e_start = _e(self, self.phase)

    def hamiltonian(self, phase):
        return self.system.hamiltonian(phase.q, phase.p, phase.t)

    def retheory(self):
        """A4: after a handover, the integrator the new theory's H admits (A10.9) and its mass matrix."""
        self.method = self.system.method or default_method(self.system)
        self.mass = None
        if self.method in ("stormer-verlet", "yoshida4"):
            self.mass = integrators.separable_mass(self.system, list(self.system.to_state(self.phase).q), 0.0)
        # A4.8: each theory keeps its own H; the kept quantities are judged from the crossing on, and H's jump there,
        # the edge's model error, is logged with the handover (simulation/handover.py) and shown in the map
        self.kept_start = self.kept_now()

    def kept_now(self, phase=None):
        """Noether's quantity for each symmetry, at the state now (or `phase`), in floats."""
        state = self.system.to_state(phase or self.phase)
        return [
            noether.kept_quantity(self.system, symmetry, state.q, state.q_dot, state.t)
            for symmetry, _ in self.promises
        ]

    def __repr__(self):
        return f"Record({self.name!r}, {self.kind!r}, {self.method}, t = {self.phase.t})"


class Section:
    """A Poincare section of one system: the surface q_[coordinate] = value, crossed in one
    sense, and the crossings found so far (A10.14)."""

    __slots__ = ("name", "of", "surface", "points")

    def __init__(self, name, of, coordinate, value, upward, period=None):
        self.name, self.of = name, of
        self.surface = PoincareSection(coordinate, value, upward, period)
        self.points = []


class Cloud:
    """A loop of states about a system's start, stepped with it (A10.19)."""

    __slots__ = ("name", "of", "spread", "count", "coordinate", "loop", "start_area")

    def __init__(self, name, of, spread, count, coordinate):
        self.name, self.of, self.spread = name, of, spread
        self.count, self.coordinate = count, coordinate
        self.loop, self.start_area = None, None


def default_method(system):
    """Stormer-Verlet where H is separable with a constant mass matrix (A10.9); else the
    implicit midpoint rule, symplectic for any H. Checked at a state of unequal coordinates,
    where a mass matrix that moves with q shows its slope."""
    try:
        integrators.separable_mass(
            system, [0.3 - 0.9 * k for k in range(len(system.coordinates))], 0.3
        )
    except (integrators.NotSeparableError, ValueError):
        return "implicit-midpoint"
    return "stormer-verlet"


class Systems:
    """The scene's systems, twins and clouds, by name."""

    def __init__(self):
        self.records, self.clouds, self.sections = {}, {}, {}

    # --- building ------------------------------------------------------------------------

    def add(self, name, kind, parameters, q, q_dot, universe=None):
        """A10.17: a catalogue system named `name`, started at (q, q_dot). `universe`: the
        scene's bent laws a central pull reads ({"metric": ..., "exponent": ...}), each taken
        where the caller gives no value of its own (A0.43)."""
        if name in self.records:
            raise ValueError(f"a system named {name!r} is already in the scene")
        parameters = dict(parameters or {})
        taken = ()
        if kind in READS_METRIC and universe:
            taken = tuple(key for key in UNIVERSE_KEYS if key not in parameters)
            parameters.update({key: universe[key] for key in taken})  # A1.3, A5.3 as bent
        system = catalog.build(kind, **parameters)
        start = _start(system, q, q_dot)
        self.records[name] = Record(name, kind, parameters, system, start)
        self.records[name].universe = taken
        return self.records[name]

    def add_typed(self, name, coordinates, parameters, kinetic, potential, q, q_dot):
        """A10.17, A10.1: a system whose T and U are typed as text, read by a parser of
        arithmetic with no eval (physics.analytical.typed), started at (q, q_dot)."""
        if name in self.records:
            raise ValueError(f"a system named {name!r} is already in the scene")
        system = typed.typed_system(Coordinates(*coordinates), dict(parameters), kinetic,
                                    potential, name=name)  # fmt: skip
        start = _start(system, q, q_dot)
        self.records[name] = Record(name, "typed", dict(parameters), system, start)
        return self.records[name]

    def add_built(self, name, system, kind="action"):
        """A system built elsewhere (a world of the action's rows, simulation.solvers.action_world): its own start and, where
        it names one, its own integrator (RK4 for a Rayleigh function, which a variational step would drop)."""
        if name in self.records:
            raise ValueError(f"a system named {name!r} is already in the scene")
        start = _start(system, *system.start)
        record = Record(name, kind, dict(system.parameters), system, start)
        if getattr(system, "method", None):
            record.method = system.method
            record.restart()
        self.records[name] = record
        return record

    def set_start(self, name, q, q_dot):
        """A10.21: a new start, typed or dragged; the run begins again from it."""
        record = self.get(name)
        record.start = _start(record.system, q, q_dot)
        record.restart()
        for twin in self.twins_of(name):
            self._twin_start(twin, record)

    def set_integrator(self, name, method, dt=None):
        """A10.7 to A10.9: the system's integrator and its largest substep."""
        if method not in METHODS:
            raise ValueError(f"an integrator is one of {', '.join(METHODS)}, not {method!r}")
        record = self.get(name)
        if method in ("stormer-verlet", "yoshida4"):  # A10.9: Verlet/Yoshida only where H is separable
            try:
                integrators.separable_mass(record.system, list(record.phase.q), record.phase.t)
            except integrators.NotSeparableError as reason:
                raise ValueError(f"{name}: {reason}") from reason
        record.method = method
        if dt is not None:
            if dt.lower <= 0.0:  # A0.35: a step is surely positive
                raise ValueError(f"a substep must be a surely positive time, not {dt!r}")
            record.dt = dt.value
        record.restart()

    def universe_changed(self, universe):
        """A1.3, A5.3: each central system rebuilt by the universe's metric and power where
        the universe sets them, from its start, its sign kept (A10.1)."""
        for record in self.records.values():
            changed = {
                k: universe[k] for k in record.universe if record.parameters[k] != universe[k]
            }
            if not changed:
                continue
            sign = record.system.sign
            record.parameters.update(changed)  # A1.3, A5.3: the bent rules, read on this line
            record.system = catalog.build(record.kind, **record.parameters)
            record.restart()
            if sign != 1:
                self.set_sign(record.name, sign)

    def set_sign(self, name, sign):
        """A10.1: L = T - U (1) or the what-if L = T + U (-1), flagged in the laws."""
        record = self.get(name)
        old = record.system
        record.system = LagrangianSystem(
            old.coordinates, old.parameters, old.potential, places=old.places_of,
            masses=old.masses, turns=old.turns_of, inertias=old.inertias, kinetic=old.kinetic,
            sign=sign, name=old.name,
        )  # fmt: skip
        record.restart()

    def add_twin(self, name, of, coordinate, offset):
        """A10.20: a copy of `of`, started `offset` away in its coordinate `coordinate`, the coordinate's name or its
        index (the language's count, Tier 10 K13: an index is taken as it is, and checked against the coordinates)."""
        original = self.get(of)
        names = original.system.coordinates.names
        if isinstance(coordinate, int):
            if not 0 <= coordinate < len(names):
                raise ValueError(f"{of} has {len(names)} coordinates; number {coordinate} lies outside them")
            index = coordinate
        else:
            if coordinate not in names:
                raise ValueError(f"{of} has the coordinates {names}, not {coordinate!r}")
            index = names.index(coordinate)
        twin = self.add(name, original.kind, original.parameters, *original.start)
        twin.twin_of, twin.offset = of, (index, float(offset))  # A0.48: a ranged offset is refused here, as floats hold no range
        twin.method, twin.dt = original.method, original.dt
        self._twin_start(twin, original)
        return twin

    def _twin_start(self, twin, original):
        index, delta = twin.offset
        q = list(original.start[0])
        q[index] += delta
        twin.start = (q, list(original.start[1]))
        twin.method, twin.dt = original.method, original.dt
        twin.restart()

    def add_cloud(self, name, of, spread_q, spread_p, count, coordinate=0):
        """A10.19: a loop of `count` states about the system `of`'s start."""
        self.get(of)
        if name in self.clouds:
            raise ValueError(f"a cloud named {name!r} is already in the scene")
        cloud = Cloud(name, of, (float(spread_q), float(spread_p)), count, coordinate)
        self.clouds[name] = cloud
        self._cloud_start(cloud)
        return cloud

    def _cloud_start(self, cloud):
        record = self.records[cloud.of]
        q, q_dot = record.start
        centre = record.system.to_phase(State(q, q_dot, 0.0))
        cloud.loop = PhaseCloud.disc(centre, *cloud.spread, cloud.count, cloud.coordinate)
        cloud.start_area = cloud.loop.area()

    def add_section(self, name, of, coordinate, value=0.0, upward=True, period=None):
        """A10.14: the section q_[coordinate] = value of the system `of`, its crossings read
        every substep from then on."""
        record = self.get(of)
        if name in self.sections:
            raise ValueError(f"a section named {name!r} is already in the scene")
        if not 0 <= coordinate < len(record.system.coordinates):
            raise ValueError(f"{of} has no coordinate {coordinate}")
        period = None if period is None else float(period)  # a rad quantity's float (the language's period, K14)
        self.sections[name] = Section(name, of, coordinate, float(value), upward, period)
        return self.sections[name]

    def remove(self, name):
        self.records.pop(name, None)
        for key in [k for k, c in self.sections.items() if c.of == name or k == name]:
            del self.sections[key]
        for key in [k for k, c in self.clouds.items() if c.of == name or k == name]:
            del self.clouds[key]

    def get(self, name):
        if name not in self.records:
            raise KeyError(f"no system named {name!r} in the scene")
        return self.records[name]

    def twins_of(self, name):
        return [r for r in self.records.values() if r.twin_of == name]

    # --- running -------------------------------------------------------------------------

    def reset(self):
        for record in self.records.values():
            record.restart()
        for section in self.sections.values():
            section.points = []
        for cloud in self.clouds.values():
            self._cloud_start(cloud)

    def step(self, scene):
        """Every system to the scene's time, in equal substeps (A10.17)."""
        span = scene.step_size.value
        for record in self.records.values():
            n, h = _substeps(span, record.dt)
            cuts = [c for c in self.sections.values() if c.of == record.name]
            spans = [[record.phase]] if getattr(record.system, "probed", False) and record.twin_of is None else None
            step_start = record.phase
            try:
                for _ in range(n):
                    before = record.phase
                    record.phase = _one(record, before, h)
                    if spans is not None:
                        spans[0].extend(_events(record) + [record.phase])
                    record.steps += 1
                    for cut in cuts:  # A10.14: each crossing with its window
                        self._cross(record, cut, before)
                    if record.steps % SYMPLECTIC_EVERY == 0:
                        record.symplectic = self._symplectic(record, before, h)
                if record.twin_of is None:  # A10.10: a shadow at half the substep, twins aside
                    shadow = [record.shadow]
                    for _ in range(2 * n):
                        record.shadow = _one(record, record.shadow, 0.5 * h)
                        shadow.extend(_events(record) + [record.shadow])
                if spans is not None:  # A10.10: an action world's watches also need a run at a quarter of it
                    quarter = [record.quarter]
                    for _ in range(4 * n):
                        record.quarter = _one(record, record.quarter, 0.25 * h)
                        quarter.extend(_events(record) + [record.quarter])
                    spans += [shadow, quarter]
                record.spans = spans
                if spans is not None and record.ledger is not None:  # A19.8: dissipation into the subsystems
                    record.ledger.add(record.system, spans)
                if getattr(record.system, "variants", None) and record.twin_of is None:  # A4: up or down an edge
                    handover.check(record, step_start)
            except (
                integrators.UnsolvedStepError,
                SingularMassError,
                integrators.NotSeparableError,
            ) as why:
                raise SystemError(f"{record.name} at t = {record.phase.t:.6g} s: {why}") from why
            record.history.append((record.phase.t, record.phase, record.hamiltonian(record.phase)))
        for cloud in self.clouds.values():
            record = self.records[cloud.of]
            n, h = _substeps(span, record.dt)
            for _ in range(n):
                cloud.loop = cloud.loop.stepped(lambda phase: _one(record, phase, h))

    @staticmethod
    def _cross(record, cut, before):
        system = record.system
        hit = cut.surface.crossing(system, system.to_state(before), system.to_state(record.phase))
        if hit is not None:
            energy = record.hamiltonian(record.phase)
            cut.points.append({"t": hit.t, "q": hit.q, "p": hit.p, "window": hit.window,
                               "energy": energy})  # fmt: skip

    def _symplectic(self, record, before, h):
        """A10.7: the last step's Jacobian, worked in the proven arithmetic from the state it
        started at, and whether every entry of its defect agrees with zero. Verlet's step is
        seeded by duals; the implicit midpoint rule's is first proven by Krawczyk's test
        (A10.8), its Jacobian the Cayley transform at the proven midpoint."""
        if record.method in ("rk4", "forward-euler"):
            return False  # A10.7: neither keeps phase-space area; the readings name them so
        system = record.system
        if record.method == "implicit-midpoint":
            proven = krawczyk.prove_midpoint_step(system, before, record.phase, h)
            if proven is None:  # A10.8: the step is not proven, so neither is its Jacobian
                return False
            jacobian = krawczyk.midpoint_jacobian(system, before, proven, h)
        else:
            c = system.coordinates
            q = [Quantity(x, d) for x, d in zip(before.q, c.dimensions)]
            p = [Quantity(x, d) for x, d in zip(before.p, c.momentum_dimensions())]
            t, dt = Quantity(before.t, SECOND), Quantity(h, SECOND)
            mass = integrators.separable_mass(system, q, t)  # A10.9

            def step(z):
                if record.method == "yoshida4":
                    return integrators.yoshida4(system, z, dt, mass)
                return integrators.stormer_verlet(system, z, dt, mass)

            jacobian = integrators.step_jacobian(step, PhaseState(q, p, t))
        return integrators.is_symplectic(integrators.symplectic_defect(jacobian))

    # --- readings ------------------------------------------------------------------------

    def rows(self):
        """Each system's state, H against its start, the truncation estimate, the symplectic
        check, and its promised quantities, as plain data."""
        return [self._row(record) for record in self.records.values()]

    def _row(self, record):
        system, phase = record.system, record.phase
        names = system.coordinates.names
        order = integrators.ORDERS[record.method]
        estimate = [abs(a - b) / (2.0**order - 1.0) for a, b in zip(phase.q, record.shadow.q)]
        if record.twin_of is not None:  # A10.10: a twin carries its original's estimate
            estimate = [None] * len(phase.q)
        state = system.to_state(phase)
        h_now, h_start = record.history[-1][2], record.history[0][2]
        return {
            "name": record.name,
            "kind": record.kind,
            "method": record.method,
            "what_if": system.what_if,
            "time": phase.t,
            "coordinates": [
                {"name": n, "q": q, "q_estimate": e, "q_dot": v, "p": p}
                for n, q, e, v, p in zip(names, phase.q, estimate, state.q_dot, phase.p)
            ],
            "hamiltonian": h_now,
            "hamiltonian_start": h_start,
            "hamiltonian_drift": h_now - h_start,
            "symplectic": record.symplectic,
            "twin_of": record.twin_of,
            "places": [_flat(x) for x in system.places(list(phase.q), phase.t)],
            "eccentricity": _eccentricity(record),
        }

    def symmetries(self):
        """The Noether table: for each system, each symmetry checked at its start, its verdict
        (A10.6), its quantity at the start and now, and whether it was kept (A10.18)."""
        rows = []
        for record in self.records.values():
            now = record.kept_now()
            order = integrators.ORDERS[record.method]
            shadow = record.kept_now(record.shadow) if record.twin_of is None else now
            for (symmetry, verdict), start, value, half in zip(
                record.promises, record.kept_start, now, shadow
            ):
                scale = max(abs(start), abs(value), _energy_scale(record), 1e-300)
                estimate = abs(value - half) * 2.0**order / (2.0**order - 1.0)  # A10.10
                kept = abs(value - start) <= 3.0 * estimate + KEPT_SHARE * scale  # A10.18
                rows.append({
                    "system": record.name,
                    "symmetry": _symmetry_name(record.system, symmetry),
                    "verdict": verdict,
                    "start": start,
                    "now": value,
                    "estimate": estimate,
                    "kept": kept,
                    "broken_promise": verdict == noether.PROMISED and not kept,
                })  # fmt: skip
        return rows

    def section_rows(self, name):
        """A10.14: a section's points, each its time, q and p (floats), its window, and the
        energy of the run then, for the section view's colours."""
        if name not in self.sections:
            raise KeyError(f"no section named {name!r} in the scene")
        cut = self.sections[name]
        record = self.records[cut.of]
        names = record.system.coordinates.names
        return {"name": name, "system": cut.of, "coordinate": names[cut.surface.coordinate],
                "value": cut.surface.value, "upward": cut.surface.upward, "names": list(names),
                "period": cut.surface.period,
                "points": list(cut.points)}  # fmt: skip

    def law_rows(self):
        """A10.18, A10.15: the laws each system keeps, from its Lagrangian's symmetries, as rows
        of the Laws table: each symmetry's quantity, whether L promises it (exactly, or as
        evidence at the start), whether the run kept it, and the bent assumptions that took a
        promise away (A0.43): a symmetry our universe's L has and this one's lacks."""
        rows = []
        for record in self.records.values():
            if record.twin_of is not None:
                continue
            ours = _ours(record)
            for row in (r for r in self.symmetries() if r["system"] == record.name):
                expected = row["verdict"] in (noether.PROMISED, noether.EVIDENCE)
                kept = row["kept"]
                if kept:
                    verdict = "kept"
                elif expected:
                    verdict = "BROKEN"  # A10.18: a promise of L the run did not keep
                else:
                    verdict = "changes, as L allows"
                bent = []
                if not expected and ours.get(row["symmetry"]) in (noether.PROMISED,
                                                                  noether.EVIDENCE):  # fmt: skip
                    bent = ["A1.3"]  # A1.3 bent: our universe's L has this symmetry
                rows.append({
                    "law": f"{record.name}: {_quantity_name(row['symmetry'])}",
                    "system": record.name,
                    "symmetry": row["symmetry"],
                    "expected": expected,
                    "reason": _reason(row, bent),
                    "kept": kept,
                    "broken_at": None,
                    "verdict": verdict,
                    "bent": bent,
                    "at_once": True,  # A10.15: U of the coordinates at one moment
                })  # fmt: skip
            if record.e_start is not None:
                rows.append(_eccentricity_law(record))
        return rows

    def twin_rows(self):
        """Each twin and its original: their separation now and its history (A10.20)."""
        rows = []
        for twin in self.records.values():
            if twin.twin_of is None:
                continue
            original = self.records[twin.twin_of]
            pairs = list(zip(original.history, twin.history))
            separations = [(a[0], chaos.separation(a[1], b[1])) for a, b in pairs]
            rows.append({
                "twin": twin.name,
                "of": original.name,
                "offset": twin.offset[1],
                "coordinate": twin.system.coordinates.names[twin.offset[0]],
                "separation": separations[-1][1],
                "history": separations,
            })  # fmt: skip
        return rows

    def cloud_rows(self):
        rows = []
        for cloud in self.clouds.values():
            area, estimate = cloud.loop.area()
            start, start_estimate = cloud.start_area
            rows.append({
                "cloud": cloud.name,
                "of": cloud.of,
                "area": area,
                "estimate": estimate,
                "start_area": start,
                "start_estimate": start_estimate,
                "points": [(p.q[cloud.coordinate], p.p[cloud.coordinate]) for p in cloud.loop.points],
            })  # fmt: skip
        return rows

    def phase(self, name, coordinate=0, cells=24):
        """The phase plane (q_i, p_i) of one system: its path, and H on a grid about it with
        the other coordinates and momenta held at their values now, for the contours."""
        record = self.get(name)
        path = [(ph.q[coordinate], ph.p[coordinate]) for _, ph, _ in record.history]
        qs = [q for q, _ in path]
        ps = [p for _, p in path]
        q_lo, q_hi = _snapped(*_padded(min(qs), max(qs)))
        p_lo, p_hi = _snapped(*_padded(min(ps), max(ps)))
        held = tuple(v for i, v in enumerate(record.phase.q) if i != coordinate) + tuple(
            v for i, v in enumerate(record.phase.p) if i != coordinate)  # fmt: skip
        key = (id(record.system), coordinate, cells, q_lo, q_hi, p_lo, p_hi, held,
               None if _autonomous(record) else record.phase.t)  # fmt: skip
        grids = self.__dict__.setdefault("_grids", {})  # the grid of H, worked again only when what it reads changes
        if grids.get(name, (None,))[0] != key:
            grids[name] = (key, self._hamiltonian_grid(record, coordinate, cells, q_lo, q_hi, p_lo, p_hi))
        return {
            "system": name,
            "coordinate": record.system.coordinates.names[coordinate],
            "path": path,
            "q_range": (q_lo, q_hi),
            "p_range": (p_lo, p_hi),
            "hamiltonian": grids[name][1],
            "clouds": [r for r in self.cloud_rows() if r["of"] == name],
        }

    @staticmethod
    def _hamiltonian_grid(record, coordinate, cells, q_lo, q_hi, p_lo, p_hi):
        grid = []
        for i in range(cells + 1):
            q = q_lo + (q_hi - q_lo) * i / cells
            row = []
            for j in range(cells + 1):
                p = p_lo + (p_hi - p_lo) * j / cells
                qq, pp = list(record.phase.q), list(record.phase.p)
                qq[coordinate], pp[coordinate] = q, p
                try:
                    row.append(record.system.hamiltonian(qq, pp, record.phase.t))
                except SingularMassError:  # A10.3: no H where the mass matrix fails
                    row.append(None)
            grid.append(row)
        return grid

    def trajectory(self, name):
        """A system's run as the scene logged it, one row a step: the time, every coordinate
        and momentum, and H (floats), with the coordinates' names and the system's parameters
        as floats, for the 3D phase view and for what presets read of a run."""
        record = self.get(name)
        parameters = {}
        for key, value in record.system.parameters.items():
            found = getattr(value, "value", value)
            if isinstance(found, (int, float)):
                parameters[key] = float(found)
        return {
            "system": name,
            "names": list(record.system.coordinates.names),
            "times": [t for t, _, _ in record.history],
            "q": [list(ph.q) for _, ph, _ in record.history],
            "p": [list(ph.p) for _, ph, _ in record.history],
            "hamiltonian": [h for _, _, h in record.history],
            "parameters": parameters,
        }

    def proven_hamiltonian(self, name):
        """H at the state now, worked in quantities: the state's floats taken as exact."""
        record = self.get(name)
        system, phase = record.system, record.phase
        c = system.coordinates
        q = [Quantity(x, d) for x, d in zip(phase.q, c.dimensions)]
        p = [Quantity(x, d) for x, d in zip(phase.p, c.momentum_dimensions())]
        return system.hamiltonian(q, p, Quantity(phase.t, SECOND))


# --- helpers ------------------------------------------------------------------------------


def _start(system, q, q_dot):
    """(q, q_dot) as floats, each quantity checked against its coordinate's dimension."""
    c = system.coordinates
    q = c.checked(q, "a start")
    q_dot = c.checked(q_dot, "a start's velocity", per_second=1)
    return [float(getattr(x, "value", x)) for x in q], [
        float(getattr(v, "value", v)) for v in q_dot
    ]


def _substeps(span, dt):
    """(n, h): the fewest equal substeps of the scene's step, each at most dt."""
    if dt is None or dt >= span:
        return 1, span
    n = math.ceil(span / dt - 1e-9)
    return n, span / n


def _one(record, phase, h):
    """One substep of `phase` by the record's integrator, in Hamilton's form."""
    system, method = record.system, record.method
    if method == "stormer-verlet":
        return integrators.stormer_verlet(system, phase, h, record.mass)
    if method == "yoshida4":
        return integrators.yoshida4(system, phase, h, record.mass)
    if method == "implicit-midpoint":
        return integrators.implicit_midpoint(system, phase, h)
    step = integrators.STEPS[method]
    if getattr(system, "unilateral", False):  # decision I1: event-driven through each impact and each release
        *system.events, end = system.unilateral_substep(step, phase, h)
        return end
    if getattr(system, "coulomb", False):  # A19.10: event-driven through each stop of Coulomb's friction
        *system.events, end = system.coulomb_substep(step, phase, h)
        return end
    return system.to_phase(step(system, system.to_state(phase), h))


def _events(record):
    """The stops inside the substep just taken (A19.10), cleared."""
    found = getattr(record.system, "events", None)
    if not found:
        return []
    record.system.events = []
    return found


def _eccentricity(record):
    """For a body about a centre, the eccentricity vector (e_x, e_y), its size and its angle
    in degrees: fixed at n = 2, turning with the apse elsewhere (A10.16); else None."""
    if record.kind != "central power":
        return None
    e = central.eccentricity_vector(record.system, list(record.phase.q), list(record.phase.p))
    return {"e": (e[0], e[1]), "size": math.hypot(e[0], e[1]),
            "angle": math.degrees(math.atan2(e[1], e[0]))}  # fmt: skip


def _flat(place):
    return [float(getattr(c, "value", c)) for c in place]


def _padded(lo, hi):
    pad = 0.25 * (hi - lo) or 0.25 * max(abs(lo), 1.0)
    return lo - pad, hi + pad


def _snapped(lo, hi):
    """(lo, hi) widened outward to whole multiples of the power of two at or below a quarter of the span: a path that
    grows widens the phase plane by whole steps, so its grid of H is worked again a few times a swing, and every
    frame of play reads the same grid between."""
    unit = 2.0 ** math.floor(math.log2((hi - lo) / 4.0)) if hi > lo else 1.0
    return math.floor(lo / unit) * unit, math.ceil(hi / unit) * unit


def _autonomous(record):
    """Whether the system's H reads no time: H at the state now, at its time and a second later, is the same."""
    phase = record.phase
    try:
        return record.system.hamiltonian(phase.q, phase.p, phase.t) == record.system.hamiltonian(
            phase.q, phase.p, phase.t + 1.0)  # fmt: skip
    except (SingularMassError, ArithmeticError, ValueError, TypeError):
        return False


def _energy_scale(record):
    return abs(record.history[0][2]) if record.history else 0.0


def _symmetry_name(system, symmetry):
    if isinstance(symmetry, noether.TimeShift):
        return "a shift in time"
    if isinstance(symmetry, noether.Shift):
        return f"a shift of {system.coordinates.names[symmetry.coordinate]}"
    return getattr(symmetry, "name", repr(symmetry))


def _ours(record):
    """The verdicts our universe's L gives each symmetry of the record's system: where the
    scene bends the metric, a system rebuilt with Euclid's (A1.3, A0.43)."""
    if record.kind not in READS_METRIC or record.parameters.get("metric", "euclidean") == (
        "euclidean"
    ):
        return {}
    ours = catalog.build(record.kind, **{**record.parameters, "metric": "euclidean"})
    q, q_dot = record.start
    found = noether.promised_quantities(ours, [(q, q_dot, 0.0)])
    return {_symmetry_name(ours, s): v for s, v in found}


def _e(record, phase):
    """The eccentricity vector (floats) of a body about a centre, else None (A10.16)."""
    if record.kind != "central power":
        return None
    found = central.eccentricity_vector(record.system, list(phase.q), list(phase.p))
    return float(found[0]), float(found[1])


def _eccentricity_law(record):
    """A10.16 as a law: the eccentricity vector, kept by the inverse square's hidden symmetry
    and by no other power; Richardson's estimate from the shadow run (A10.10). Bent: the
    power the scene's universe gives the pull (A5.3)."""
    exponent = float(record.parameters.get("exponent", 2.0))
    now, half = _e(record, record.phase), _e(record, record.shadow)
    order = integrators.ORDERS[record.method]
    moved = math.hypot(now[0] - record.e_start[0], now[1] - record.e_start[1])
    estimate = math.hypot(now[0] - half[0], now[1] - half[1]) * 2.0**order / (2.0**order - 1.0)
    kept = moved <= 3.0 * estimate + KEPT_SHARE  # A10.10, A10.18
    expected = exponent == 2.0  # A10.16: promised at n = 2 alone
    bent = ["A5.3"] if not expected and "exponent" in record.universe else []
    if kept:
        verdict = "kept"
    elif expected:
        verdict = "BROKEN"
    else:
        verdict = "changes, as L allows"
    reason = (
        "the inverse square's hidden symmetry keeps it (A10.16)"
        if expected
        else f"the pull falls as r^-{exponent:g}, which has no such symmetry "
        + (f"({', '.join(bent)} bent)" if bent else "(a what-if, A10.16)")
    )
    return {"law": f"{record.name}: the eccentricity vector, from the inverse square's hidden "
            "symmetry", "system": record.name, "symmetry": "the inverse square's hidden symmetry",
            "expected": expected, "reason": reason, "kept": kept, "broken_at": None,
            "verdict": verdict, "bent": bent, "at_once": True, "moved": moved,
            "estimate": estimate}  # fmt: skip


def _quantity_name(symmetry):
    if symmetry == "a shift in time":
        return "the energy function h, from a shift in time"
    if symmetry.startswith("a shift of "):
        return f"the momentum p_{symmetry[len('a shift of '):]}, from {symmetry}"
    return f"the quantity of {symmetry}"


def _reason(row, bent):
    at_once = "; U acts at once, of the coordinates at one moment (A10.15)"
    if row["verdict"] == noether.PROMISED:
        return f"L is unchanged by {row['symmetry']}, exactly by its form (A10.6){at_once}"
    if row["verdict"] == noether.EVIDENCE:
        return (f"L's slope along {row['symmetry']} holds zero at the start: evidence there "
                f"(A10.6){at_once}")  # fmt: skip
    if bent:
        return f"L changes along {row['symmetry']} in this universe ({', '.join(bent)} bent)"
    return f"L changes along {row['symmetry']}: nothing is promised (A10.6)"


def phase_state(record):
    """The record's state now (for tests and tools)."""
    return PhaseState(record.phase.q, record.phase.p, record.phase.t)
