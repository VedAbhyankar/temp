"""Induction in a scene: rings, coils, magnets carried by bodies, ramped solenoids, bars on
rails and copper tubes, as one system the Scene holds and advances after each step.

Each step the system reads the bodies that carry magnets and rings at the step's two ends.
The EMF round each ring is -dPhi/dt, from the relative motion, the solenoids' ramps and the
other rings' changing currents (A11.20, A11.23). A ring alone takes Tier 11b's exact step; rings
that couple, and lumped coils, take the implicit midpoint rule (A11.28). The currents at the
step's end push the magnets and the rings' carriers through the next step, a named force
"induction" on each body (A11.30); the push and the step's EMF are thus one step apart, and the
energy account below says by how much. The heat, the field's energy and the work of the pushes
are booked in a ledger (A11.31). A "what if" is flagged in every reading (A11.32).

The calls a preset and the sandbox make are InductionMixin's; the Scene inherits them.
Derivation: docs/tier_notes/tier11b.md, "The simulation".
"""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    SECOND,
    Quantity,
    require,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import NEWTON
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation import calculus
from engine.tier11a_charge.functions import sin
from engine.tier11a_charge.magnetic import PointDipole
from engine.tier11a_charge.units import (
    AMPERE,
    AMPERE_METRE_SQUARED,
    COULOMB,
    FARAD,
    HENRY,
    OHM,
    VOLT,
    WEBER,
)
from engine.tier11b_induction import eddy, flux, quasi_static
from engine.tier11b_induction.induced_field import TESLA_PER_SECOND, SolenoidRamp
from engine.tier11b_induction.network import ELASTANCE, CoupledCircuits
from engine.tier11b_induction.ring import COPPER_RESISTIVITY, OHM_METRE, Ring
from simulation import universe

FORCE = "induction"  # the name of the push each carrier feels (A11.30)
BALANCE_SHARE = 0.01  # the ledger is read as kept while its gap is below this share (A11.31)


class RingRecord:
    """A ring as the scene holds it: its engine Ring, its place or carrier, its axis, its turns,
    its load, its drive, and what the last step read of it."""

    def __init__(self, name, ring, centre, axis, turns, load, carrier):
        self.name, self.ring, self.centre, self.axis = name, ring, centre, axis
        self.turns, self.load, self.carrier = turns, load, carrier
        self.drive = None  # a function of the time, in volts
        self.lumped = False
        self.angular_frequency = None
        self.elastance, self.charge = None, None
        self.flux = Quantity(0.0, WEBER)
        self.emf = Quantity(0.0, VOLT)
        self.start_current = ring.current

    @property
    def inductance(self):
        return self.turns * self.turns * self.ring.inductance

    @property
    def resistance(self):
        load = Quantity(0.0, OHM) if self.load is None else self.load
        return self.turns * self.ring.resistance + load


class LumpedCoil:
    """A coil of given L and R with no shape: it couples to nothing (A11.28)."""

    def __init__(self, inductance, resistance):
        self.inductance, self.resistance = inductance, resistance
        self.current = Quantity(0.0, AMPERE)
        self.radius = None
        self.perfect = False

    def magnetic_energy(self):
        return 0.5 * self.inductance * self.current * self.current


class Induction:
    """The scene's rings, coils, magnets, solenoids, bars and tubes; its settings; its ledger."""

    kind = "induction"

    def __init__(self, scene):
        self.name = "Induction"
        self.scene = scene
        self.rings, self.magnets, self.solenoids, self.bars, self.tubes = {}, {}, {}, {}, {}
        self.on, self.ignore_inductance = True, False
        self.lenz_sign = int(scene.rule("A11.21"))  # A11.21: the sign of the scene's universe
        self.tolerance = quasi_static.TOLERANCE
        self.reset_ledger()

    # --- the clock -------------------------------------------------------------------------

    def begin(self, time):
        self.time = time
        self.changed()

    def changed(self):
        """A11.30: a ring, magnet or setting changed; the next step reads every flux afresh."""
        self._last = self._states()
        self._previous, self._gradients = None, {}

    def reset(self):
        for record in self.rings.values():
            record.ring.current = record.start_current
            record.ring.heat = Quantity(0.0, JOULE)
            if not record.lumped:
                record.ring._kept_flux = (
                    None  # A11.22: a perfect ring keeps the flux it starts with
                )
            record.ring.work = Quantity(0.0, JOULE)
            if record.elastance is not None:
                record.charge = record.start_charge
        self.reset_ledger()
        self.changed()

    def reset_ledger(self):
        self.heat = Quantity(0.0, JOULE)  # A11.27: Joule heat, rings, bars and tubes
        self.pushes = Quantity(0.0, JOULE)  # the work the induction pushes did on bodies
        self.drives = Quantity(0.0, JOULE)  # the work the sources did
        self.start_magnetic = None
        self.last_step = Quantity(0.0, JOULE)  # the account's rows moved by the last step
        self.time = 0.0 * SECOND

    # --- the bodies' states ----------------------------------------------------------------

    def _body(self, object_id):
        particle = self.scene.get_object(object_id).particle
        return particle.x, particle.v

    def _states(self):
        """Every carrier's (place, velocity) now."""
        ids = {m["carrier"] for m in self.magnets.values()}
        ids |= {r.carrier for r in self.rings.values() if r.carrier is not None}
        ids |= {b["body"] for b in self.bars.values()}
        return {i: self._body(i) for i in ids}

    def _ring_place(self, record, states):
        if record.carrier is None:
            return record.centre, None
        return states[record.carrier]

    # --- flux ------------------------------------------------------------------------------

    def _magnet_flux(self, record, magnet, states):
        """(Phi, dPhi/dt, grad of Phi in the magnet's place) of one magnet through one ring."""
        place, velocity = states[magnet["carrier"]]
        centre, ring_velocity = self._ring_place(record, states)
        relative = velocity if ring_velocity is None else velocity - ring_velocity
        offset = place - centre
        a, moment = record.ring.radius, magnet["moment"]
        if not isinstance(offset, Vector):  # a line: the ring's axis is the line (A11.30)

            def along(z):
                return flux.dipole_flux_on_axis(moment, a, z)

            slope = flux.slope(along, offset)
            return along(offset), slope * relative, slope
        if offset.axes == 3 and _on_axis(offset, record.axis):
            z = offset.dot(record.axis)
            along_axis = moment.dot(record.axis)

            def along(height):
                return flux.dipole_flux_on_axis(along_axis, a, height)

            slope = flux.slope(along, z)
            return along(z), slope * relative.dot(record.axis), slope * record.axis
        return self._general_flux(record, centre, moment, place, relative)

    def _general_flux(self, record, centre, moment, place, relative):
        normal = record.axis if record.axis is not None else place
        _, e1, e2 = flux.ring_frame(normal)

        def through(at):
            dipole = PointDipole(at, moment)
            return flux._circulation(centre, e1, e2, record.ring.radius,
                                     dipole.vector_potential_at, flux.POINTS)  # fmt: skip

        gradient = calculus.gradient(through, place)
        return through(place), gradient.dot(relative), gradient

    def _solenoid_flux(self, record, coil, time):
        """(Phi, dPhi/dt) of a solenoid through a ring on its axis (A11.25, A11.30)."""
        centre, _ = self._ring_place(record, self._last)
        offset = centre - coil.centre
        across = offset if coil.axis is None else offset - offset.dot(coil.axis) * coil.axis
        if any(c.value != 0.0 or c.radius != 0.0 for c in across):  # A11.30: rings on its axis
            raise ValueError(f"the ring {record.name!r} is off the solenoid's axis")
        area_radius = record.ring.radius
        if (coil.radius - area_radius).lower < 0.0:
            area_radius = coil.radius
        area = PI * area_radius * area_radius
        return area * (coil.start_field + coil.rate * time), area * coil.rate

    def _external(self, states, time):
        """{ring: (Phi_ext, dPhi_ext/dt)} from the magnets and the solenoids."""
        found = {}
        for name, record in self.rings.items():
            if record.lumped:
                continue
            total, rate = Quantity(0.0, WEBER), Quantity(0.0, WEBER / SECOND)
            for key, magnet in self.magnets.items():
                phi, phi_rate, gradient = self._magnet_flux(record, magnet, states)
                self._gradients[(name, key)] = gradient
                total, rate = total + phi, rate + phi_rate
            for coil in self.solenoids.values():
                phi, phi_rate = self._solenoid_flux(record, coil, time)
                total, rate = total + phi, rate + phi_rate
            found[name] = (record.turns * total, record.turns * rate)
        return found

    # --- the step --------------------------------------------------------------------------

    def advance_to(self, time):
        """One scene step of the rings, then the pushes for the next step (A11.30)."""
        h = time - self.time
        if h.value <= 0.0:
            return
        states = self._states()
        if self.start_magnetic is None:
            self.start_magnetic = self.magnetic_energy()
        start = (
            self._previous if self._previous is not None else self._external(self._last, self.time)
        )
        self._gradients = {}
        end = self._external(states, time)
        self._previous = end  # the next step's start: the bodies are where this step left them
        before = abs(self.heat) + abs(self.pushes) + abs(self.drives)
        self._step_rings(h, start, end)
        self._push(h, states)
        self._brake(h, states)
        self._last, self.time = states, time
        self.last_step = abs(self.heat) + abs(self.pushes) + abs(self.drives) - before

    def _emf(self, name, external, time):
        """The EMF round a ring: -s dPhi_ext/dt plus its drive (A11.20, A11.21)."""
        record = self.rings[name]
        emf = Quantity(0.0, VOLT)
        if self.on and name in external:
            emf = emf - self.lenz_sign * external[name][1]
        if record.drive is not None:
            emf = emf + record.drive(time)
        return emf

    def _step_rings(self, h, start, end):
        names = list(self.rings)
        if not names:
            return
        coupled = len([n for n in names if not self.rings[n].lumped]) > 1
        if coupled or any(self.rings[n].lumped or self.rings[n].turns != 1 for n in names):
            self._step_network(h, names, start, end)
            return
        for name in names:
            record = self._step_alone(h, name, start, end)
            record.flux = end[name][0] if name in end else record.flux

    def _step_alone(self, h, name, start, end):
        """A ring alone: Tier 11b's exact step, its EMF's change estimated from the step's two
        ends (A11.24, A11.30)."""
        record = self.rings[name]
        ring = record.ring
        first = self._emf(name, start, self.time)
        last = self._emf(name, end, self.time + h)
        record.emf = last
        rate = 2.0 * abs(last - first) / h  # A11.30: the rate bound, estimated from the ends
        if ring.perfect:  # A11.22: a perfect ring keeps its flux
            ring.keep_flux(end[name][0] if name in end else Quantity(0.0, WEBER))
            return record
        if self.ignore_inductance:  # A11.32: a what if, the current follows EMF/R at once
            ring.current = last / ring.resistance
            heat = h * ring.resistance * ring.current * ring.current
            ring.heat, ring.work = ring.heat + heat, ring.work + heat
            self.heat = self.heat + heat
            return record
        before = ring.heat
        ring.step(h, first, rate)
        self.heat = self.heat + (ring.heat - before)
        if record.drive is not None:
            self.drives = self.drives + h * record.drive(self.time) * ring.current
        return record

    def _step_network(self, h, names, start, end):
        """Coupled rings and coils: Kirchhoff round each, by the implicit midpoint rule, the
        external EMF taken as a straight line between the step's two ends (A11.28, A11.30)."""
        records = [self.rings[n] for n in names]
        matrix = self._inductance_matrix(records)
        t0 = self.time

        def source(name):
            first, last = self._emf(name, start, t0), self._emf(name, end, t0 + h)
            return lambda t: first + (last - first) * ((t - t0) / h)

        network = CoupledCircuits(
            matrix,
            [r.resistance for r in records],
            elastances=[_or(r.elastance, Quantity(0.0, ELASTANCE)) for r in records],
            sources=[source(n) for n in names],
            charges=[_or(r.charge, Quantity(0.0, COULOMB)) for r in records],
            currents=[r.ring.current for r in records],
        )
        network.time = t0
        network.step(h)
        self.heat = self.heat + network.heat
        middle = t0 + 0.5 * h
        for record, current, charge, name in zip(records, network.currents, network.charges, names):
            if record.drive is not None:  # the sources' work alone; the magnets' is the pushes'
                mean = 0.5 * (record.ring.current + current)
                self.drives = self.drives + h * record.drive(middle) * mean
            record.ring.current = current
            if record.elastance is not None:
                record.charge = charge
            record.emf = self._emf(name, end, t0 + h)
            if name in end:
                record.flux = end[name][0]

    def _inductance_matrix(self, records):
        size = len(records)
        matrix = [[None] * size for _ in range(size)]
        for i, first in enumerate(records):
            matrix[i][i] = first.inductance
            for j in range(i):
                second = records[j]
                matrix[i][j] = matrix[j][i] = self._mutual(first, second)
        return matrix

    def _mutual(self, first, second):
        """Maxwell's mutual inductance of two coaxial rings, times their turns; a lumped coil
        couples to nothing; rings off one axis are refused (A11.23)."""
        if first.lumped or second.lumped:
            return Quantity(0.0, HENRY)
        a, b = self._ring_place(first, self._last)[0], self._ring_place(second, self._last)[0]
        gap = b - a
        if isinstance(gap, Vector):
            along = gap.dot(first.axis) if first.axis is not None else None
            if along is None or not _on_axis(gap, first.axis):  # A11.23: coaxial rings alone
                raise ValueError(f"rings {first.name!r} and {second.name!r} are off one axis")
            gap = along
        coupling = flux.mutual_inductance_of_rings(first.ring.radius, second.ring.radius, abs(gap))
        return first.turns * second.turns * coupling

    def _push(self, h, states):
        """Each magnet's push, I grad(Phi) summed over the rings, applied to its carrier for the
        next step; the ring's carrier feels the opposite (A11.30, A11.31)."""
        pushes = {}
        for key, magnet in self.magnets.items():
            carrier = magnet["carrier"]
            for name, record in self.rings.items():
                if record.lumped:
                    continue
                gradient = self._gradients[(name, key)]
                force = record.turns * record.ring.current * gradient
                force = force if self.on else 0.0 * force
                pushes[carrier] = force if carrier not in pushes else pushes[carrier] + force
                if record.carrier is not None:
                    pushes[record.carrier] = pushes.get(record.carrier, 0.0 * force) - force
        for carrier, force in pushes.items():
            self._book_and_set(h, carrier, force, states)

    def _book_and_set(self, h, carrier, force, states):
        _, velocity = states[carrier]
        was = self.scene.get_object(carrier).forces.get(FORCE)
        if was is not None:
            power = was * velocity if not isinstance(velocity, Vector) else was.dot(velocity)
            self.pushes = self.pushes + h * power
        self._set(carrier, _newtons(force))

    def _set(self, carrier, force):
        obj = self.scene.get_object(carrier)
        if obj.mass is None:  # a body without a mass is carried: its carrier's hand does the work
            obj.forces[FORCE] = force
            return
        self.scene._put_force(obj, FORCE, force)
        self.scene._begin_phase(obj)

    def _brake(self, h, states):
        """Bars on rails and copper tubes: a push -k v along the motion, its work turned to heat
        (A11.20, A11.29)."""
        for bar in self.bars.values():
            self._drag(h, bar["body"], bar["coefficient"], bar.get("axis"), states)
        for tube in self.tubes.values():
            carrier = self.magnets[tube["magnet"]]["carrier"]
            self._drag(h, carrier, tube["coefficient"], tube.get("axis"), states)

    def _drag(self, h, body, coefficient, axis, states):
        _, velocity = states[body]
        along = velocity if axis is None else velocity.dot(axis) * axis
        sign = float(self.lenz_sign)  # A11.21: reversed, the brake drives
        force = (-sign * coefficient) * along if self.on else 0.0 * coefficient * along
        force = _newtons(force)  # A11.30: at its nominal value
        speed2 = along * along if not isinstance(along, Vector) else along.dot(along)
        if self.on:
            self.heat = self.heat + h * coefficient * speed2  # A11.27: R I^2, either sign of Lenz
            self.pushes = self.pushes - sign * h * coefficient * speed2
        name = f"{FORCE} brake"
        obj = self.scene.get_object(body)
        if obj.mass is None:
            obj.forces[name] = force
            return
        self.scene._put_force(obj, name, force)
        self.scene._begin_phase(obj)

    # --- readings --------------------------------------------------------------------------

    def magnetic_energy(self):
        """(1/2) sum L_ij I_i I_j over the scene's rings and coils, with (1/2) q^2/C (A11.31)."""
        records = list(self.rings.values())
        if not records:
            return Quantity(0.0, JOULE)
        matrix = self._inductance_matrix(records)
        total = Quantity(0.0, JOULE)
        for i, first in enumerate(records):
            for j, second in enumerate(records):
                total = total + 0.5 * matrix[i][j] * first.ring.current * second.ring.current
            if first.elastance is not None:
                total = total + 0.5 * first.elastance * first.charge * first.charge
        return total

    def ledger(self):
        """The induction's energy account: what the pushes took from the bodies and the sources
        gave, against the heat and the field's gain (A11.31)."""
        now = self.magnetic_energy()
        start = now if self.start_magnetic is None else self.start_magnetic  # before any step
        stored = now - start
        gap = self.drives - self.pushes - self.heat - stored
        # A11.31: the share is of every energy the account moves, the field's own included, so
        # a circuit that passes its energy between two fields is read against that energy
        scale = abs(self.heat) + abs(now) + abs(start) + abs(self.pushes) + abs(self.drives)
        kept = gap.lower <= 0.0 <= gap.upper or abs(gap).value <= BALANCE_SHARE * scale.value
        return {
            "heat": self.heat,
            "field gain": stored,
            "work by pushes": self.pushes,
            "work by sources": self.drives,
            "gap": gap,
            "kept": kept,
            "what if": self.what_ifs(),
        }

    def pushed_bodies(self):
        """The ids of every body an induction force acts on: the magnets' and rings' carriers,
        the bars."""
        found = {magnet["carrier"] for magnet in self.magnets.values()}
        found |= {r.carrier for r in self.rings.values() if r.carrier is not None}
        return found | {bar["body"] for bar in self.bars.values()}

    def booked(self):
        """(whether the scene's energy is promised with this account's rows, the reason): every
        pushed body has a mass, so the pushes' work is the bodies' own, and no law is bent
        (A11.31, A11.32)."""
        bent = self.what_ifs()
        if bent:  # A11.32: a bent law keeps no account
            return False, f"{bent[0]}: the induction makes or loses energy"
        for body in self.pushed_bodies():
            if self.scene.get_object(body).mass is None:  # A11.31: a carrier's hand does work
                name = self.scene.get_object(body).name
                return False, f"{name} is carried at a given velocity, by work from outside"
        return True, "counting the rings' field energy and Joule heat, less the sources' work"

    def energy_rows(self):
        """What the bodies' energy gains to be kept: the field's energy, plus the heat, less the
        sources' work (A11.31)."""
        return self.magnetic_energy() + self.heat - self.drives

    def lag_allowance(self):
        """The gap the one step between an EMF and its push leaves in the bodies' energy: the
        work one step's pushes move, plus the account's share of all it moves (A11.31). The
        push found at a step's end acts through the next, so the bodies' energy trails the
        heat by one step's work."""
        return self.last_step + BALANCE_SHARE * self.energy_scale()

    def energy_scale(self):
        """The size of the energy the account moves, for the one-step lag's share (A11.31)."""
        start = self.start_magnetic if self.start_magnetic is not None else 0.0 * self.heat
        return (
            abs(self.heat)
            + abs(self.magnetic_energy())
            + abs(start)
            + abs(self.pushes)
            + abs(self.drives)
        )

    def what_ifs(self):
        """Every bent law the scene runs under, named with its assumption (A11.32)."""
        found = []
        if not self.on:
            found.append("induction switched off (A11.20)")
        if self.lenz_sign < 0:
            found.append("Lenz's law reversed (A11.21)")
        if self.ignore_inductance:
            found.append("the rings' inductance ignored (A11.22)")
        return found

    def quasi_static(self):
        """(size, time scale, ratio, flagged): light's crossing over the sources' shortest time
        (A11.26)."""
        size = Quantity(0.0, METRE)
        scales = []
        for record in self.rings.values():
            if record.ring.radius is not None:
                size = _larger(size, 2.0 * record.ring.radius)
            live = not record.ring.perfect and not self.ignore_inductance
            if live and record.drive is not None:  # a switched source changes over L/R
                scales.append(record.inductance / record.resistance)
            if record.angular_frequency is not None:
                scales.append(1.0 / record.angular_frequency)
        for coil in self.solenoids.values():
            size = _larger(size, 2.0 * coil.radius)
        for magnet in self.magnets.values():
            _, velocity = self._last.get(magnet["carrier"], (None, None))
            speed = _speed(velocity)
            for record in self.rings.values():
                if record.ring.radius is not None and speed is not None and speed.value > 0.0:
                    scales.append(record.ring.radius / speed)
        if not scales or size.value == 0.0:
            return None
        shortest = min(scales, key=lambda s: s.value)
        ratio = quasi_static.quasi_static_ratio(size, shortest)
        return size, shortest, ratio, quasi_static.flagged(ratio, self.tolerance)


ON_AXIS = 1e-12  # across the axis by at most this share of the length: on it (A11.30)


def _on_axis(offset, axis, scale=None):
    """Whether the offset lies on the axis: its part across it below ON_AXIS of the offset (or
    of `scale`). The axial formula's error there is of order (rho/a)^2, below 1e-24 (A11.30)."""
    across = offset - offset.dot(axis) * axis
    size = offset.magnitude() if scale is None else scale
    return across.magnitude().upper <= ON_AXIS * size.upper


def _or(value, default):
    return default if value is None else value


def _larger(a, b):
    return a if a.value >= b.value else b


def _speed(velocity):
    if velocity is None:
        return None
    return abs(velocity) if not isinstance(velocity, Vector) else velocity.magnitude()


def _newtons(force):
    """A push in newtons at its nominal value (A11.30): a push that follows the bodies' own
    velocities and currents, carried with its range through the coupling, would widen by
    (1 + k h / m) a step from the wrapping effect alone. The push's error is the one-step lag,
    estimated by the ledger's gap and by a run at half the step."""
    if isinstance(force, Vector):
        return Vector(*(Quantity(c.value, NEWTON) for c in force))
    return Quantity(force.value, NEWTON)


def _unit(axis):
    return None if axis is None else axis * (1.0 / axis.magnitude())  # a unit vector, unitless


class InductionMixin:
    """The Scene's calls for induction (A11.30)."""

    def induction(self):
        """The scene's induction system, made on its first use."""
        for system in self.systems():
            if system.kind == Induction.kind:
                return system
        return self.add_system(Induction(self))

    def add_ring(self, name, centre, radius, wire_radius, resistivity=None, axis=None,
                 turns=1, load=None, carried_by=None, surface=False):  # fmt: skip
        """A ring of round wire, copper unless told; on a line its axis is the line; turns > 1
        makes a coil of bunched turns; load, a resistance closing it (A11.22, A11.30)."""
        system = self.induction()
        if name in system.rings:  # A11.30: a name names one ring
            raise ValueError(f"the scene already holds a ring named {name!r}")
        if isinstance(turns, bool) or not isinstance(turns, int) or turns < 1:  # A11.30
            raise ValueError(f"a coil has a whole number of turns, at least 1, not {turns!r}")
        rho = COPPER_RESISTIVITY if resistivity is None else resistivity
        require(rho, OHM_METRE, "a resistivity")
        if self.axes == 3 and axis is None:  # A11.30: a ring in space has an axis
            raise ValueError("a ring in three axes needs its axis")
        ring = Ring(radius, wire_radius, rho, surface=surface, lenz_sign=system.lenz_sign)
        record = RingRecord(name, ring, centre, _unit(axis), turns, load, carried_by)
        system.rings[name] = record
        system.changed()
        return record

    def add_coil(self, name, inductance, resistance, capacitance=None, charge=None):
        """A lumped coil of L and R, with a capacitor C charged to q or none: Tier 9's
        oscillator in L, R and 1/C; it has no shape and couples to nothing (A11.28)."""
        system = self.induction()
        require(inductance, HENRY, "an inductance")
        require(resistance, OHM, "a resistance")
        coil = LumpedCoil(inductance, resistance)
        record = RingRecord(name, coil, None, None, 1, None, None)
        record.lumped = True
        if capacitance is not None:
            require(capacitance, FARAD, "a capacitance")
            record.elastance = 1.0 / capacitance
            record.charge = Quantity(0.0, COULOMB) if charge is None else charge
            record.start_charge = record.charge
        system.rings[name] = record
        return record

    def drive_ring(self, name, emf, switched_on_at=None, switched_off_at=None):
        """A steady source in the ring, on between two times (A11.24, A11.30)."""
        require(emf, VOLT, "an EMF")
        on = Quantity(0.0, SECOND) if switched_on_at is None else switched_on_at
        off = switched_off_at

        def drive(t):
            live = t.value >= on.value and (off is None or t.value < off.value)
            return emf if live else 0.0 * emf

        self.induction().rings[name].drive = drive

    def drive_ring_alternating(self, name, amplitude, angular_frequency):
        """A source EMF_0 sin(omega t) in the ring (A11.30)."""
        require(amplitude, VOLT, "an EMF's amplitude")
        record = self.induction().rings[name]
        record.angular_frequency = angular_frequency
        record.drive = lambda t: amplitude * sin(angular_frequency * t)

    def carry_magnet(self, name, moment, carried_by):
        """A point magnet carried by a body: on a line its moment along the line, in a plane
        m_z across it, in space a vector (A11.11, A11.30)."""
        system = self.induction()
        if self.axes == 1:
            require(moment, AMPERE_METRE_SQUARED, "a magnetic moment")
        system.magnets[name] = {"moment": moment, "carrier": carried_by}
        system.changed()

    def ramp_solenoid(self, name, centre, radius, rate, axis=None, field=None):
        """A long solenoid whose field inside rises at a steady rate, in a plane or in space
        (A11.25, A11.30)."""
        require(rate, TESLA_PER_SECOND, "a rate of change of B")
        if self.axes == 1:  # A11.30: a solenoid's induced field circles its axis, off any line
            raise ValueError("a solenoid needs a scene of two or three axes")
        made = SolenoidRamp(centre, radius, rate, axis=axis, field=field)
        self.induction().solenoids[name] = made
        self._charges.changing[name] = made  # A11.25: its E and B push the scene's charges
        self._charges.changed()
        return made

    def add_bar_on_rails(self, name, body_id, length, field, resistance, axis=None):
        """A body slides as a bar of length l on rails through B, the circuit of resistance R:
        it feels -(B l)^2 v / R along the rails (A11.20, A11.30)."""
        require(resistance, OHM, "a resistance")
        coefficient = (field * length) * (field * length) / resistance
        system = self.induction()
        system.bars[name] = {"body": body_id, "coefficient": _drag_units(coefficient),
                             "axis": _unit(axis)}  # fmt: skip
        system.changed()

    def add_copper_tube(self, name, magnet, inner, outer, conductivity=None, axis=None):
        """A tube round a magnet's line of travel: its eddy rings brake the magnet with -k v, k
        from the ring stack (A11.29, A11.30)."""
        system = self.induction()
        sigma = Quantity(58e6, eddy.SIEMENS_PER_METRE) if conductivity is None else conductivity
        moment = system.magnets[magnet]["moment"]
        size = abs(moment) if not isinstance(moment, Vector) else moment.magnitude()
        coefficient = eddy.TubeOfRings(inner, outer, sigma).drag_coefficient(size)
        system.tubes[name] = {"magnet": magnet, "coefficient": coefficient, "inner": inner,
                              "outer": outer, "axis": _unit(axis)}  # fmt: skip
        return coefficient

    def set_induction(self, on):
        """Induction on or off; off is a what if, flagged (A11.32)."""
        system = self.induction()
        system.on = bool(on)
        system.changed()

    def set_lenz_sign(self, sign):
        """+1 for our universe; -1 reverses Lenz's law: scene.bend("A11.21", sign), a bend
        flagged as a what if (A0.43, A11.21, A11.32)."""
        self.bend("A11.21", sign)

    def set_inductance_what_if(self, on):
        """Each ring's current follows EMF/R at once, its inductance ignored (A11.32)."""
        self.induction().ignore_inductance = bool(on)

    def set_superconducting(self, name):
        """A ring with no resistance: it keeps its flux (A11.22)."""
        record = self.induction().rings[name]
        old = record.ring
        record.ring = Ring(old.radius, old.wire_radius, Quantity(0.0, OHM_METRE),
                           lenz_sign=old.lenz_sign)  # fmt: skip

    def set_quasi_static_tolerance(self, tolerance):
        """The ratio l/(c T) above which a run is flagged (A11.26)."""
        self.induction().tolerance = tolerance


def _drag_units(coefficient):
    """(B l)^2 / R in kg/s: a newton per metre per second."""
    return Quantity(coefficient.value, NEWTON / (METRE / SECOND), radius=coefficient.radius)


def rows(scene):
    """Each ring's and coil's current, EMF, flux and field energy, with ranges (A11.31)."""
    found = []
    for name, record in scene.induction().rings.items():
        ring = record.ring
        row = {
            "name": name,
            "current": ring.current,
            "emf": record.emf,
            "flux": record.flux,
            "magnetic energy": 0.5 * record.inductance * ring.current * ring.current,
        }
        if record.charge is not None:
            row["charge"] = record.charge
        found.append(row)
    return found


def report_lines(scene, name):
    """The induction in words, for tools/run_preset.py: each ring, the ledger, the ratio."""
    system = scene.induction()
    lines = []
    for row in rows(scene):
        text = f"  ring {row['name']}: I = {row['current']}, EMF = {row['emf']}, "
        text += f"flux = {row['flux']}, (1/2) L I^2 = {row['magnetic energy']}"
        if "charge" in row:
            text += f", q = {row['charge']}"
        lines.append(text)
    ledger = system.ledger()
    lines.append(
        f"  induction ledger: heat {ledger['heat']}, field gain {ledger['field gain']}, work "
        f"by pushes {ledger['work by pushes']}, by sources {ledger['work by sources']}; gap "
        f"{ledger['gap']}, {'kept' if ledger['kept'] else 'BROKEN'}"
    )
    for what in ledger["what if"]:
        lines.append(f"  what if: {what}")
    found = system.quasi_static()
    if found is not None:
        size, shortest, ratio, flagged = found
        lines.append(
            f"  quasi-static ratio: l = {size}, T = {shortest}, l/(c T) = {ratio}"
            + (", FLAGGED (A11.26)" if flagged else "")
        )
    return lines


def _lenz_sign(value):
    """A11.21's parameter as the scene keeps it, the sign of Faraday's law: "+1" or "-1", from
    the sign as a number or as the sandbox's choice."""
    text = value.strip().replace("\u2212", "-") if isinstance(value, str) else value
    found = {1: "+1", -1: "-1", "+1": "+1", "1": "+1", "-1": "-1"}
    if isinstance(value, bool) or not isinstance(text, (int, str)) or text not in found:  # A11.21
        raise ValueError(f"Faraday's law has the sign +1 or -1, not {value!r}")
    return found[text]


def _lenz_rule(value):
    if value == "+1":
        return "the induced EMF opposes the change of flux that drives it"
    return "the induced EMF aids the change of flux that drives it: a ring's current feeds itself"


def _lenz_withholds(scene, value):
    if value == "+1":
        return {}
    return {"energy": "Lenz's law reversed: a ring's current feeds itself, from nothing"}


def _lenz_changed(scene):
    """A11.21: the induction reads the scene's sign of Faraday's law on the line of its check."""
    system, _, _ = scene.induction_account()
    if system is None:
        return
    system.lenz_sign = int(scene.rule("A11.21"))  # A11.21
    for record in system.rings.values():
        if not record.lumped:
            record.ring.lenz_sign = system.lenz_sign
    system.changed()


universe.register_bend(
    "A11.21",
    "Lenz's law",
    tier="11b",
    ours=_lenz_rule("+1"),
    parameter="the sign of Faraday's law",
    kind="choice",
    choices=("+1", "-1"),
    ours_value="+1",
    allowed="+1, ours, or -1",
    meaning="With the sign reversed a ring's own changing current drives itself: any current "
    "grows as e^(t/tau), tau = L/R, and its heat and its field's energy come from nothing. A "
    "brake drives, and a magnet is drawn into a ring.",
    checked=_lenz_sign,
    rule=_lenz_rule,
    when=universe.AT_ANY_MOMENT,
    withholds=_lenz_withholds,
    changed=_lenz_changed,
)
