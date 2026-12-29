"""Charges, electromagnetic sources, springs, drag, chains, and strings mixins for Scene (Tiers 9 and 11a)."""

import logging

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    Quantity,
    SECOND,
    between,
    require,
)
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.geometry.vector import Vector
from physics.electromagnetism.charge import electrostatics
from physics.electromagnetism.charge import lorentz as lorentz_force
from physics.electromagnetism.charge import magnetic
from physics.electromagnetism.charge.units import TESLA, VOLT_PER_METRE
from physics.oscillation import air_drag, driving
from physics.oscillation import spring as elements
from simulation.mechanics import charges as charging
from simulation.mechanics import oscillation
from simulation.scene_records import ValidationError
from simulation.spacetime import relativity

logger = logging.getLogger("simulation.scene")


class ChargesMixin:
    """Charges, electrostatic/magnetic sources, and field query methods of Scene (Tier 11a)."""

    def set_charge(self, object_id, charge):
        """A11.1, A11.15: a body's charge in coulombs, at any moment; None takes it away.
        A charged body is stepped by Boris (A11.12)."""
        if charge is not None:
            self._norm_refuses("a charge, its speed over c")  # A1.26
            self._hand_refuses("a charge, its Lorentz force")  # A1.27
        self._charges.set_charge(self, object_id, charge)
        self._fields_changed()
        logger.info("set_charge: %s %s at t=%s", object_id, charge, self._time)

    def set_stokes_drag(self, object_id, radius, viscosity, slip=None):
        """A11.88: Stokes's drag on a charged drop of radius a in a gas of viscosity eta,
        -6 pi eta a v / (1 + slip), slip Cunningham's term A l / a (zero if None); a radius of
        None ends it. The drop relaxes to its terminal velocity exactly within each step."""
        if radius is not None:
            self._massive(object_id)
        none = Quantity(0.0, DIMENSIONLESS)
        try:
            self._charges.set_stokes_drag(object_id, radius, viscosity,
                                          none if slip is None else slip)  # fmt: skip
        except ValueError as refused:
            raise ValidationError(str(refused)) from refused
        self._fields_changed()
        logger.info("set_stokes_drag: %s %s %s %s", object_id, radius, viscosity, slip)

    def share_charge(self, first_id, second_id):
        """A11.89: two equal conducting balls touch, and each takes half their total charge."""
        try:
            self._charges.share(self, first_id, second_id)
        except ValueError as refused:
            raise ValidationError(str(refused)) from refused
        self._fields_changed()
        logger.info("share_charge: %s %s at t=%s", first_id, second_id, self._time)

    def charge_of(self, object_id):
        """A11.1: a body's charge now, in coulombs; None if it has none."""
        return self._charges.charges.get(object_id)

    def charges(self):
        """A11.1: {object id: charge} for every charged body."""
        return dict(self._charges.charges)

    def set_electrostatics(self, on):
        """A11.3, A11.15: whether the charged bodies push one another by Coulomb's law."""
        self._charges.interacting = bool(on)
        self._fields_changed()

    def set_magnetism_between_charges(self, on):
        """A11.13, A11.15: whether each moving charge's slow-speed field acts on the others."""
        self._charges.between = bool(on)
        self._fields_changed()

    @property
    def electrostatics(self):
        """A11.3: whether the charged bodies push one another by Coulomb's law now."""
        return self._charges.interacting

    @property
    def magnetism_between_charges(self):
        """A11.13: whether each moving charge's slow-speed field acts on the others now."""
        return self._charges.between

    def _source(self, name, made, table):
        if table is self._charges.magnetic:
            self._hand_refuses(f"the magnetic source {name}, its B")  # A1.27
        self._charges.add_source(name, made, table)  # A11.15: named, at any moment
        self._fields_changed()
        logger.info("add source: %s %r at t=%s", name, made, self._time)
        return name

    def add_uniform_electric_field(self, name, field):
        """A11.4, A11.15: the same E everywhere, in V/m, as between two wide plates."""
        made = electrostatics.UniformElectricField(self._checked(field, VOLT_PER_METRE, "E"))
        return self._source(name, made, self._charges.electric)

    def add_point_charge(self, name, at, charge):
        """A11.3, A11.15: a fixed charge at `at`, a source of E that never moves."""
        made = electrostatics.PointCharge(
            self._checked(at, METRE, "a place"), charge, self._charges.law
        )
        return self._source(name, made, self._charges.electric)

    def add_shell(self, name, centre, radius, charge):
        """A11.3, A11.15: a fixed, uniformly charged shell, under the scene's Coulomb law."""
        made = electrostatics.Shell(
            self._checked(centre, METRE, "a centre"), radius, charge, self._charges.law
        )
        return self._source(name, made, self._charges.electric)

    def add_uniform_magnetic_field(self, name, field):
        """A11.4, A11.7, A11.15: the same B everywhere: B_z across a flat scene, a vector in
        space."""
        if self._axes == 3:
            field = self._checked(field, TESLA, "B")
        elif isinstance(field, Vector):  # A11.7: a flat scene's B is one number across it
            raise ValueError("a flat scene's magnetic field is one number, B_z, across the plane")
        return self._source(name, magnetic.UniformMagneticField(field), self._charges.magnetic)

    def add_wire(self, name, start, end, current, radius):
        """A11.9, A11.15: a straight wire from start to end carrying `current`."""
        made = magnetic.WireSegment(
            self._checked(start, METRE, "an end"), self._checked(end, METRE, "an end"),
            current, radius,
        )  # fmt: skip
        return self._source(name, made, self._charges.magnetic)

    def add_loop(self, name, centre, radius, current, axis=None):
        """A11.9, A11.10, A11.15: a circular loop of current, its field by K and E."""
        made = magnetic.Loop(self._checked(centre, METRE, "a centre"), radius, current, axis)
        return self._source(name, made, self._charges.magnetic)

    def add_magnet(self, name, at, moment):
        """A11.11, A11.15: a magnet as a point dipole: m_z in a flat scene, a vector in space."""
        made = magnetic.PointDipole(self._checked(at, METRE, "a place"), moment)
        return self._source(name, made, self._charges.magnetic)

    def add_monopole(self, name, at, strength):
        """A11.18: a magnetic pole, in a universe that bends A11.9; ours has none."""
        if self.rule("A11.9"):  # A11.9, as the universe has it: B's lines close
            raise ValueError(
                "B's lines close in this universe, so it holds no magnetic pole: bend A11.9 "
                "first (A11.9)"
            )
        made = charging.Monopole(self._checked(at, METRE, "a place"), strength)
        return self._source(name, made, self._charges.magnetic)

    def remove_source(self, name):
        """A11.15: take a source of E or B out, at any moment."""
        self._charges.remove_source(name)
        self._fields_changed()

    def sources(self):
        """A11.15: {name: ("electric" or "magnetic", source)} for every source."""
        found = {n: ("electric", s) for n, s in self._charges.electric.items()}
        found.update({n: ("magnetic", s) for n, s in self._charges.magnetic.items()})
        return found

    def set_coulomb_exponent(self, exponent):
        """A11.18: Coulomb's law as 1/r^exponent, the bend of A11.3 to delta = exponent - 2."""
        self.bend("A11.3", Quantity(float(exponent) - 2.0, DIMENSIONLESS))

    def set_like_charges_attract(self, on):
        """A11.18: a universe where like charges pull together, the bend of A11.81."""
        repel = not bool(on)
        self.bend("A11.81", repel)

    def set_lorentz_what_if(self, fraction):
        """A11.18: a magnetic force with `fraction` of its size along v, the bend of A11.6."""
        self.bend("A11.6", Quantity(float(fraction), DIMENSIONLESS))

    def set_leak(self, object_id, rate):
        """A11.18: a charge that leaks away as exp(-rate t), rate in 1/s, where A11.1 is bent;
        0 stops it."""
        require(rate, DIMENSIONLESS / SECOND, "a leak's rate")
        if rate.value != 0.0 and self.rule("A11.1"):  # A11.1, as the universe has it
            raise ValueError("no step changes a charge in this universe: bend A11.1 first (A11.1)")
        if not self._charges.holds(object_id):
            raise ValueError("only a charged body leaks charge")
        if rate.value == 0.0:
            self._charges.leaks.pop(object_id, None)
        else:
            self._charges.leaks[object_id] = rate
        self._fields_changed()

    def what_ifs(self):
        """A11.18: each bent law in force, in words, for every reading to flag."""
        return self._charges.what_ifs()

    def electric_field_at(self, x):
        """A11.4, A5.12: E at the place x, in V/m, from the sources and the charges."""
        return self._charges.electric_at(self, self._checked(x, METRE, "a place"))

    def electric_potential_at(self, x):
        """A11.5, A5.12: phi at the place x, in volts, zero far away."""
        return self._charges.potential_at(self, self._checked(x, METRE, "a place"))

    def _charge_state(self):
        held = self._charges.held(self)
        return {o.id: o.particle.x for o in held}, {o.id: o.particle.v for o in held}

    def magnetic_field_at(self, x):
        """A11.4, A11.9: B at the place x, in teslas: B_z in a flat scene."""
        places, speeds = self._charge_state()
        at = self._checked(x, METRE, "a place")
        return self._charges.magnetic_at(self, at, None, places, speeds)

    def vector_potential_at(self, x):
        """A11.9: A at the place x, in T m, from the sources of B."""
        return self._charges.vector_potential_at(self, self._checked(x, METRE, "a place"))

    def charge_forces(self, object_id):
        """A11.6: a charged body's (electric force, magnetic force, the magnetic part's
        power) now; the power agrees with zero."""
        v = self._objects[object_id].particle.v
        e, b, _ = self._charges.forces(self, *self._charge_state())[object_id]
        q = self._charges.charges[object_id]
        return e, q * lorentz_force.magnetic_part(v, b), lorentz_force.magnetic_power(q, v, b)

    def betas(self):
        """A11.14: {object id: (speed over c, whether past the Newtonian flag)}."""
        return self._charges.betas(self)



class SpringsMixin:
    """Springs, dashpots, air drag, chains, slinkies, and plucked strings methods of Scene (Tier 9)."""

    def _held_body(self, object_id):
        """A body a spring may act on: one with a mass, a point, free to move (A9.17)."""
        obj = self._massive(object_id)
        if obj.shape is not None or obj.static:  # A9.17: a spring joins point bodies' centres
            raise ValueError(f"{obj.name} has a shape: a spring here joins bodies with a mass "
                             "and no shape, at their centres (A9.17)")  # fmt: skip
        return obj

    def _ends(self, first_id, second_id, anchor):
        """The far end of a spring or a dashpot: a second body, or a fixed point (A9.17)."""
        self._held_body(first_id)
        if (second_id is None) == (anchor is None):
            raise ValueError("a spring or a dashpot joins a body to a second body or to a fixed "
                             "point, `anchor`")  # fmt: skip
        if second_id is not None:
            if second_id == first_id:
                raise ValueError("a spring joins two bodies, or a body and a fixed point")
            return self._held_body(second_id).particle.x
        return self._checked(anchor, METRE, "an anchor")

    def add_spring(self, name, first_id, stiffness, second_id=None, rest_length=None,
                   anchor=None, cubic=None, meets=False):  # fmt: skip
        """A9.1, A9.17: a spring named `name` from the body `first_id` to the body `second_id`,
        or to the fixed point `anchor`: k in N/m, its rest length (the distance between its
        ends now if None), and a cubic term in N/m^3 (None for none). `meets`: its two bodies
        meet and stick if they would pass each other (A9.13). Added at any moment."""
        self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: a spring is a body
        there = self._ends(first_id, second_id, anchor)
        here = self._objects[first_id].particle.x
        rest = (there - here).magnitude() if rest_length is None else rest_length
        made = elements.Spring(stiffness, rest, cubic, self.rule("A9.1"))  # A9.1, as bent
        record = oscillation.Record(made, first_id, second_id, anchor, meets)
        self._oscillation.add(self._oscillation.springs, name, record)
        self._springs_changed(f"the spring {name} was added")
        logger.info("add_spring: %s %s-%s k=%s", name, first_id, second_id or anchor, stiffness)
        return name

    def add_dashpot(self, name, first_id, damping, second_id=None, anchor=None, source=None):
        """A9.3, A9.17: a dashpot named `name` from the body `first_id` to the body
        `second_id`, or to the fixed point `anchor`: b in kg/s, surely at least zero unless
        `source` names what feeds a damping below zero ("wind", "walkers"). Added at any
        moment."""
        self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: a dashpot acts at once too
        self._ends(first_id, second_id, anchor)
        record = oscillation.Record(elements.Dashpot(damping, source), first_id, second_id, anchor)
        self._oscillation.add(self._oscillation.dashpots, name, record)
        self._springs_changed(f"the dashpot {name} was added")
        logger.info("add_dashpot: %s %s-%s b=%s", name, first_id, second_id or anchor, damping)
        return name

    def add_contact_spring(self, name, first_id, reach, second_id=None, anchor=None,
                           law="hooke", stiffness=None, modulus=None, radius=None,
                           friction=None, creep=None):  # fmt: skip
        """A9.12, A9.17: a contact spring named `name` from the body `first_id` to the body
        `second_id`, or to the fixed point `anchor`. Closer than `reach` it pushes them apart
        along the line between them, and apart it gives no force. `law` "hooke": k d with
        `stiffness` in N/m; "hertz": (4/3) E sqrt(R d) d with `modulus` E in Pa and `radius` R
        in m; d the compression. `friction` mu (a dimensionless number) and `creep` v_c in m/s
        add Coulomb's friction across the normal, mu N rounded below v_c (A9.33). Added at any
        moment."""
        self._ends(first_id, second_id, anchor)
        made = elements.ContactSpring("hooke" if law is None else law, reach,  # A9.12, A9.33
                                      stiffness=None if law == "hertz" else stiffness,
                                      modulus=modulus if law == "hertz" else None,
                                      radius=radius if law == "hertz" else None,
                                      friction=friction, creep=creep)
        record = oscillation.Record(made, first_id, second_id, anchor)
        self._oscillation.add(self._oscillation.contacts, name, record)
        self._springs_changed(f"the contact spring {name} was added")
        logger.info("add_contact_spring: %s %s-%s %s", name, first_id, second_id or anchor, law)
        return name

    def contact_springs(self):
        """{name: record} of every contact spring, as springs() gives each spring (A9.12)."""
        return dict(self._oscillation.contacts)

    def remove_spring(self, name):
        """A9.17: take the spring or the dashpot `name` away, at any moment."""
        self._oscillation.remove(name)
        self._springs_changed(f"{name} was taken away")
        logger.info("remove_spring: %s at t=%s", name, self._time)

    def set_drag(self, object_id, damping):
        """A9.3: linear drag on the body, -b v with b in kg/s; None takes it away."""
        self._held_body(object_id)
        self._oscillation.set_drag(object_id, damping)
        self._springs_changed("a drag was set")
        logger.info("set_drag: %s %s", object_id, damping)

    def set_driving_force(self, object_id, name, amplitude, angular_frequency, phase=None):
        """A9.4: a driving force F_0 cos(Omega t + phi) on the body, `amplitude` a vector of
        newtons, Omega in rad/s, phi in radians (zero if None), t the scene's clock; an
        amplitude of None takes it away."""
        self._held_body(object_id)
        drive = None
        if amplitude is not None:
            self._checked(amplitude, NEWTON, "a drive's amplitude")
            phase = Quantity(0.0, DIMENSIONLESS) if phase is None else phase
            drive = driving.DrivingForce(amplitude, angular_frequency, phase)  # A9.4
        self._oscillation.set_drive(object_id, name, drive)
        self._springs_changed(f"the drive {name} was set")
        logger.info("set_driving_force: %s %s %s", object_id, name, amplitude)

    def springs(self):
        """{name: record} of every spring: its engine element, its ends' ids (second None for
        a fixed point, `anchor`), whether its ends meet and stick (A9.17)."""
        return dict(self._oscillation.springs)

    def dashpots(self):
        """{name: record} of every dashpot, as springs() gives each spring."""
        return dict(self._oscillation.dashpots)

    def drags(self):
        return dict(self._oscillation.drags)

    def set_air_drag(self, object_id, drag_coefficient, area=None, length=None, density=None,
                     viscosity=None, regime=None):  # fmt: skip
        """A9.27: air drag that grows as the square of the speed on the body,
        -(1/2) rho C_d A |v| v: `drag_coefficient` C_d (a pure number), `area` A in m^2 (the
        cross-section facing the flow), `length` L in m across the flow (a sphere's diameter,
        for Re = rho |v| L / mu), the still air's `density` rho in kg/m^3 and `viscosity` mu
        in Pa s; `regime` the (lowest, highest) Re in which C_d is held, the sphere's 10^3 to
        2 x 10^5 if None. A drag coefficient of None takes it away. Outside the regime the run
        flags the span (air_drag_flags) and keeps running."""
        self._held_body(object_id)
        drag = None
        if drag_coefficient is not None:
            drag = air_drag.AirDrag(drag_coefficient, area, length, density, viscosity,
                                    air_drag.SPHERE_REGIME if regime is None else regime)  # fmt: skip
        self._oscillation.set_air_drag(object_id, drag)
        self._springs_changed("an air drag was set")
        logger.info("set_air_drag: %s %s %s %s", object_id, drag_coefficient, area, density)

    def air_drags(self):
        """{body id: AirDrag} of every quadratic drag (A9.27)."""
        return dict(self._oscillation.airs)

    def air_drag_flags(self):
        """{body id: [span]}: each span of the run in which the body's Reynolds number lay
        outside its drag's regime, a dict of "start" and "end" (moments), "low" and "high"
        (the Reynolds numbers met) and "reason" (A9.27)."""
        return {i: [dict(span) for span in spans]
                for i, spans in self._oscillation.flags.items() if spans}  # fmt: skip

    def air_drag_reading(self, object_id):
        """A9.28: the body's drag now: "force" (a vector), "kappa" (1/2 rho C_d A),
        "reynolds", "inside" the regime, "pull" (every other force on it now, a vector),
        "terminal speed" sqrt(W / kappa) for W the size of that pull, and for a body that
        started at rest at t = 0, "closed form speed" and "closed form distance", v_t tanh(s)
        and (v_t^2 / a_0) ln cosh(s), W taken over every value the pull took between its
        start and now, so that the planet's pull, which weakens with height, lies in range."""
        obj = self._held_body(object_id)
        drag = self._oscillation.airs.get(object_id)
        if drag is None:
            return None
        v = obj.particle.v
        speed = v.magnitude()
        pull_at = self._planet_pull(obj)
        constant = self._constant_force(obj)
        here = constant if pull_at is None else constant + pull_at(obj.particle.x.nominal())
        found = {"force": drag.force(v), "kappa": drag.coefficient(),
                 "reynolds": drag.reynolds(speed), "inside": drag.inside(speed), "pull": here,
                 "terminal speed": None if here.magnitude().upper <= 0.0
                 else drag.terminal_speed(here.magnitude()),
                 "closed form speed": None, "closed form distance": None}  # fmt: skip
        x0, v0 = obj.start[0], obj.start[1]
        still = v0 is not None and all(c.value == 0.0 for c in v0.components)
        if still and found["terminal speed"] is not None:  # A9.28: a fall from rest, pulled
            first = constant if pull_at is None else constant + pull_at(x0.nominal())
            weight = between(first.magnitude(), here.magnitude())
            speed, distance = drag.fall_from_rest(obj.mass, weight, self._time)
            found["closed form speed"], found["closed form distance"] = speed, distance
        return found

    def drives(self):
        """{(body id, name): DrivingForce} of every drive (A9.4)."""
        return dict(self._oscillation.drives)

    def held(self, object_id):
        """Whether a spring, a dashpot, drag or a drive acts on the body (A9.17)."""
        return self._oscillation.holds(object_id)

    def oscillator_state(self, object_id, time=None):
        """The oscillator's closed form for a body held alone on one line, (x, v) at `time`
        (now if None), or None where the body has none (A9.25)."""
        found = self._oscillation.calculators.get(object_id)
        return None if found is None else found.state(self._time if time is None else time)

    def spring_meetings(self):
        """[(time, Meeting)]: the bodies that met and stuck, each with its heat (A9.13)."""
        return list(self._oscillation.log)

    def spring_heat(self):
        """The energy the dashpots, drag and meetings have turned to heat so far (A9.18)."""
        return self._oscillation.heat

    def drive_work(self):
        """The work the drives have done so far (A9.18)."""
        return self._oscillation.work

    def add_chain(self, name, count, start, end, mass, stiffness, ends="free", rest_length=None,
                  meets=False):  # fmt: skip
        """A9.13, A9.16: a chain named `name` of `count` bodies of `mass` from `start` to `end`,
        joined by springs of `stiffness`; `ends` "free", "fixed" or "fixed-free" (fixed at
        `start`); `meets`: neighbours that would pass each other meet and stick. Returns the
        bodies' ids, from `start`."""
        self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: its links act at once
        ids = oscillation.add_chain(self, name, count, start, end, mass, stiffness, ends,
                                    rest_length, meets)  # fmt: skip
        logger.info("add_chain: %s of %d, %s", name, count, ends)
        return ids

    def add_slinky(self, name, mass, stiffness, count, top):
        """A9.13: an ideal slinky named `name`, of `mass` and `stiffness` end to end, as `count`
        bodies hung in balance below the fixed point `top` in the scene's pull; remove the
        spring "<name> top" to let it go. Returns the bodies' ids, from the top."""
        self._refuse_at_once(relativity.SPRING_AT_ONCE)  # A13.15: its links act at once
        ids = oscillation.add_slinky(self, name, mass, stiffness, count, top)
        logger.info("add_slinky: %s of %d", name, count)
        return ids

    def chains(self):
        """{name: {"ids", "mass", "stiffness", "ends", ...}} of every chain and slinky built."""
        return dict(self._oscillation.chains)

    def chain_modes(self, name):
        """A9.16: [(angular frequency, energy)] of the chain's normal modes now, lowest first."""
        return oscillation.chain_modes(self, name)


    def add_string(self, name, length, cells, wave_speed, ends=("fixed", "fixed"), courant=1.0,
                   start=None, direction=None, mass_per_length=None):  # fmt: skip
        """A9.8 to A9.10: a string named `name`, `length` long on `cells` cells, its waves at
        `wave_speed`, its `ends` each "fixed" or "free", or both "periodic", stepped at the
        Courant number `courant` (at most 1). It steps on the scene's clock, so the scene's
        step must be courant ds / c. Laid from `start` along `direction` (the origin and the
        x axis if None); `mass_per_length` in kg/m (1 if None) gives its energy."""
        if start is None:
            start = Vector.zero(self.axes, METRE)
        if direction is None:
            zero = Quantity(0.0, METRE)
            direction = Vector(Quantity(1.0, METRE), *[zero] * (self.axes - 1))
        density = Quantity(1.0, KILOGRAM / METRE) if mass_per_length is None else mass_per_length
        oscillation.add_string(self, name, length, cells, wave_speed, ends, courant, start,
                               direction, density)  # fmt: skip
        logger.info("add_string: %s of %d cells, %s, r = %s", name, cells, ends, courant)
        return name

    def pluck(self, name, at, width, height):
        """A9.8: draw the string `name` into a triangle of `height` at `at` along it, falling
        to zero `width` either side, and hold it there at rest from now."""
        self._oscillation.strings[name]["string"].pluck(at, width, height)
        logger.info("pluck: %s at %s", name, at)

    def strings(self):
        """{name: String} of every string (A9.8)."""
        return {name: held["string"] for name, held in self._oscillation.strings.items()}

    def watch_arrival(self, object_id, displacement, axis=None):
        """A9.22: when does a wave arrive at the body? The moment it first passes its place now
        moved by `displacement` (a length with its sign, on `axis` in two or three axes)."""
        along = self._watched_axis(axis)
        here = self._objects[object_id].particle.x
        now = here[0 if along is None else along] if isinstance(here, Vector) else here
        return self.watch_position(object_id, now + displacement, axis)

