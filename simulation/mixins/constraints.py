"""Constraints, friction, joints, and contact resolution mixin for Scene (Tier 8)."""

import logging

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    require,
)
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from mathematics.geometry.vector import Vector
from physics.constraints.friction import ReposeLaw, SaturatingRepose
from physics.dynamics import closed_form as dynamics
from physics.dynamics.particle import Particle as MassiveParticle
from physics.rotation.body import RigidBody
from simulation.mechanics import constraints as holding
from simulation.mechanics import contacts as touching
from simulation.mechanics import rigidity
from simulation.scene_records import Phase, Spin, ValidationError

logger = logging.getLogger("simulation.scene")


class ConstraintsMixin:
    """Constraint solver, friction, joints, and contact-resolution methods of Scene (Tier 8)."""

    def constraint_state(self):
        """The scene's constraints: solver, surfaces, joints, memory (simulation.constraints)."""
        return self._constraints

    @property
    def solver(self):
        """Whose solver the scene's contacts and joints are solved by: "tier 7" or "tier 8"."""
        return self._constraints.solver

    def set_solver(self, kind):
        """A8.20: "tier 7", sequential impulses with no memory (the default), or "tier 8", which
        solves joints and friction and remembers (warm starting, on when chosen; A8.6). Chosen
        before a run. Tier 7's is refused
        where joints or friction need Tier 8's."""
        kind = holding.checked_solver(kind)
        if not self._at_start():
            raise ValueError("the solver is chosen before a run")
        state = self._constraints
        if kind == "tier 7" and (state.joints or state.surfaces.table or state.memory):
            raise ValueError(
                "Tier 7's solver has no joints, no friction and no memory: remove them first"
            )
        if kind == "tier 8" and state.solver != kind:
            state.memory = True  # A8.6: warm started by default; set_warm_starting(False) after
        state.solver = kind
        logger.info("set_solver: %s", kind)

    def _tier8(self, what):
        """Tier 8's solver, chosen for what needs it, before a run."""
        if self._constraints.solver != "tier 8":
            if not self._at_start():
                raise ValueError(f"{what} needs Tier 8's solver, chosen before a run")
            self._constraints.solver = "tier 8"
            self._constraints.memory = True  # A8.6: Tier 8's solver remembers unless told not to
            logger.info("the scene's solver becomes Tier 8's, warm started, for %s", what)

    @property
    def warm_starting(self):
        """Whether each persistent constraint starts its solve from its impulse of the step
        before (A8.6)."""
        return self._constraints.memory

    def set_warm_starting(self, on):
        """A8.6: whether each persistent contact and joint starts each step's solve from its
        impulse of the step before, and its force acts through the next step. Tier 8's;
        chosen before a run."""
        if not self._at_start():
            raise ValueError("warm starting is chosen before a run (A8.6)")
        if on:
            self._tier8("warm starting")
        self._constraints.memory = bool(on)
        logger.info("set_warm_starting: %s", on)

    @property
    def iterations(self):
        """The solver's passes a step (A7.7)."""
        return self._constraints.iterations

    def set_iterations(self, count):
        """A7.7: how many passes the solver makes a step, a whole number, at least one."""
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:  # A7.7
            raise ValueError(
                f"the solver makes a whole number of passes, at least one, not {count!r}"
            )
        self._tier8("a count of passes")
        self._constraints.iterations = count
        logger.info("set_iterations: %s", count)

    def set_error_frame(self, kind):
        """A8.22: how an island of bodies held at their centres by distance joints carries its
        error: "lohner", in a frame turned by a QR factorisation each step, the default; or
        "axes", a box per axis, which wraps a turning error. Chosen before a run."""
        if kind not in holding.FRAMES:  # A8.22
            raise ValueError(f"an error frame is one of {holding.FRAMES}, not {kind!r}")
        if not self._at_start():
            raise ValueError("an error frame is chosen before a run (A8.22)")
        self._constraints.frame = kind

    def error_frame(self):
        """ "lohner" or "axes": how a joint island's error is carried (A8.22)."""
        return self._constraints.frame

    @property
    def position_correction(self):
        """(kind, fraction, slop): how bodies are moved back onto their constraints (A8.7)."""
        state = self._constraints
        return state.correction, state.fraction, state.slop

    def set_position_correction(self, kind, fraction=None, slop=None):
        """A8.7: "none"; "projection", bodies moved back onto their constraints after the
        solve, velocities untouched, the distance declared; or "baumgarte", -beta C / dt added
        to the velocity solve's target. fraction: Baumgarte's beta, 0.2 if None; slop: the
        overlap a contact keeps, 0.01 mm if None. Chosen before a run."""
        if kind not in holding.CORRECTIONS:  # A8.7
            raise ValueError(f"a position correction is one of {holding.CORRECTIONS}, not {kind!r}")
        if not self._at_start():
            raise ValueError("a position correction is chosen before a run (A8.7)")
        state = self._constraints
        if fraction is not None:
            require(fraction, DIMENSIONLESS, "Baumgarte's fraction")
            if fraction.lower <= 0.0 or fraction.upper > 1.0:  # A8.7
                raise ValueError(f"Baumgarte's fraction lies above 0 and at most 1, not {fraction}")
            state.fraction = fraction
        if slop is not None:
            require(slop, METRE, "a contact's slop")
            if slop.lower < 0.0:
                raise ValueError(f"a slop is at least zero, not {slop}")
            state.slop = slop
        if kind != "none":
            self._tier8("a position correction")
        state.correction = kind
        logger.info("set_position_correction: %s %s %s", kind, fraction, slop)

    def surface(self, object_id):
        """The body's surface, or None (A8.16)."""
        self._objects[object_id]
        return self._constraints.surfaces.of.get(object_id)

    def set_surface(self, object_id, surface):
        """A8.16: the body's surface, a name such as "mild steel", for its friction with
        others; None takes it away. Tier 8's; chosen before a run."""
        obj = self._objects[object_id]
        if obj.shape is None and not obj.static:
            raise ValueError(f"{obj.name} has no shape to touch with (A7.13)")
        if not self._at_start():
            raise ValueError("a surface is chosen before a run (A8.16)")
        self._tier8("friction")
        self._constraints.surfaces.set_surface(object_id, surface)
        logger.info("set_surface: %s %r", object_id, surface)

    def set_friction(self, first, second, static, kinetic, repose=None):
        """A8.3, A8.16: a pair of surfaces' coefficients of static and kinetic friction, each a
        plain number (chosen) or a dataset's Measurement (measured); both None take the row
        away. repose: None for a constant static coefficient; (mu0, b, c), plain numbers, for
        Dieterich's law mu_s(t) = mu0 + b ln(1 + t / c) of the time at rest; or a
        SaturatingRepose, mu_s(t) = mu_inf - (mu_inf - mu0) exp(-t / tau) (A8.24). Chosen
        before a run."""
        if not self._at_start():
            raise ValueError("friction is chosen before a run (A8.16)")
        self._tier8("friction")
        if repose is None or isinstance(repose, SaturatingRepose):
            law = repose  # A8.24: the saturating form, built by the caller
        else:
            law = ReposeLaw(*repose)  # A8.24: Dieterich's form, from its three numbers
        self._constraints.surfaces.set_friction(
            first, second, static, kinetic, self.rule("A8.3"), law
        )  # A8.3, as bent; A8.24 the law
        logger.info("set_friction: %r %r %s %s repose %s", first, second, static, kinetic, repose)

    def set_rest_age(self, first_id, second_id, seconds):
        """A8.24: a pair in contact at the start with `seconds` already at rest, a quantity of
        time. Its sticking counter starts there, from the start of the run, so a run can begin at a rest time
        (Coulomb's rest ages, arts. 9 and 10); the counter runs on while the pair sticks and
        stops when it slides. Chosen before a run, with the pair's surfaces (A8.16)."""
        if not self._at_start():
            raise ValueError("a rest age is chosen before a run (A8.24)")
        require(seconds, SECOND, "a rest age")
        if seconds.lower < 0.0:  # A8.24: a rest age is at least zero
            raise ValueError(f"a rest age is at least zero, not {seconds} (A8.24)")
        for object_id in (first_id, second_id):
            if object_id not in self._objects:  # A8.16: a pair is two bodies that touch
                raise ValueError(f"no body {object_id!r} in this scene (A8.24)")
        self._tier8("rest age")
        self._constraints.rest[frozenset((first_id, second_id))] = seconds.value  # A8.24
        logger.info("set_rest_age: %s %s %s", first_id, second_id, seconds)

    def friction_of(self, first, second):
        """The pair of surfaces' row, a simulation.surfaces.Pair, or None: frictionless."""
        return self._constraints.surfaces.table.get(frozenset((first, second)))

    def friction_table(self):
        """[(first surface, second surface, Pair)] for every row of the table (A8.16)."""
        rows = []
        for key, pair in self._constraints.surfaces.table.items():
            names = sorted(key)
            rows.append((names[0], names[-1], pair))
        return sorted(rows, key=lambda row: row[:2])

    def add_distance_joint(self, name, first_id, anchor_first, second_id=None,
                           anchor_second=None, length=None):  # fmt: skip
        """A8.15: a distance joint `name` holding the point `anchor_first` of the first body
        (a place in the scene, now) at `length` from `anchor_second`, a point of the second
        body or, with no second body, a fixed place; the length they are apart now if None."""
        return self._add_joint("distance", name, first_id, anchor_first, second_id,
                               anchor_second, length)  # fmt: skip

    def add_rope(self, name, first_id, anchor_first, second_id=None, anchor_second=None,
                 length=None):  # fmt: skip
        """A8.13, A8.15: a rope `name`, a distance joint that pulls and cannot push."""
        return self._add_joint("rope", name, first_id, anchor_first, second_id, anchor_second,
                               length)  # fmt: skip

    def add_pulley(self, name, first_id, anchor_first, second_id, anchor_second, axle, radius,
                   length=None, wheel_mass=None):  # fmt: skip
        """A8.26: a string `name` over a fixed wheel, its centre `axle` and radius `radius`
        (places and a length now), its ends at the anchors of the first and second bodies. The
        string leaves the wheel at the tangent points axle -/+ radius x, and is held taut at
        its legs' length now if `length` is None. With `wheel_mass` None the wheel is ideal, of no
        inertia (A8.26); with a mass, a disc of the radius pinned at the axle by a revolute joint,
        the string taking two rows, one a leg, without slip (A8.27)."""
        if second_id is None:
            raise ValueError("a pulley's string runs between two bodies; a fixed place is refused")
        self._checked(axle, METRE, "a pulley's axle")
        require(radius, METRE, "a pulley's radius")
        if radius.lower <= 0.0:
            raise ValueError(f"a pulley's radius is above zero, not {radius!r}")
        if length is None:
            across = radius * Vector(1.0 * DIMENSIONLESS, 0.0 * DIMENSIONLESS)  # R x
            tangent_1, tangent_2 = axle - across, axle + across
            length = (anchor_first - tangent_1).magnitude() + (anchor_second - tangent_2).magnitude()
        wheel_id = None
        if wheel_mass is not None:  # A8.27: a disc of the radius, pinned at the axle
            from physics.rotation import shapes

            wheel = self.add_rigid_body(
                f"{name} wheel", x=axle, v=Vector(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                mass=wheel_mass, shape=shapes.Disc(radius))  # fmt: skip
            self.add_revolute_joint(f"{name} axle", wheel.id, axle)
            wheel_id = wheel.id
        return self._add_joint("pulley", name, first_id, anchor_first, second_id, anchor_second,
                               length, axle=axle, radius=radius, wheel_id=wheel_id)  # fmt: skip

    def add_revolute_joint(self, name, first_id, pivot, second_id=None):
        """A8.15: a revolute joint `name` pinning the first body to the second, or to a fixed
        place, at `pivot`, a place in the scene now, about which they turn freely."""
        return self._add_joint("revolute", name, first_id, pivot, second_id, pivot, None)

    def _add_joint(self, kind, name, first_id, anchor_first, second_id, anchor_second, length,
                   axle=None, radius=None, wheel_id=None):  # fmt: skip
        """A joint, its anchors kept in each body's own frame; at any moment (A8.15)."""
        state = self._constraints
        if name in state.joints:
            raise ValueError(f"the scene has a joint named {name!r} already")
        if second_id == first_id:
            raise ValueError("a joint holds two bodies, or a body and a fixed place")
        bodies = [self._rigid(first_id)] + ([] if second_id is None else [self._rigid(second_id)])
        self._checked(anchor_first, METRE, "a joint's anchor")
        anchor_second = anchor_first if anchor_second is None else anchor_second
        self._checked(anchor_second, METRE, "a joint's anchor")
        if kind != "revolute" and length is None:
            length = (anchor_second - anchor_first).magnitude()
        local_first = holding.local(bodies[0].particle, anchor_first)
        local_second = (
            anchor_second if second_id is None else holding.local(bodies[1].particle, anchor_second)
        )
        self._tier8("a joint")
        record = holding.JointRecord(name, kind, first_id, local_first, second_id, local_second,
                                     length, axle, radius, wheel_id)  # fmt: skip
        state.joints[name] = record
        self._laws_restart(f"the joint {name} was added")  # A8.15
        logger.info("add_%s_joint: %s %s %s", kind, name, first_id, second_id)
        return record

    def remove_joint(self, name):
        """A8.15: the joint `name` taken away, at any moment; the laws begin a new stretch."""
        del self._constraints.joints[name]
        self._laws_restart(f"the joint {name} was removed")  # A8.15
        logger.info("remove_joint: %s", name)

    def joints(self):
        """The scene's joints by name."""
        return dict(self._constraints.joints)

    def joint(self, name):
        return self._constraints.joints[name]

    def constraint_forces(self, object_id):
        """{name: (force, torque)}: what the body's constraints gave it, acting through the next
        step (A8.10)."""
        return dict(self._constraints.forces.get(object_id, {}))

    def constraint_log(self):
        """Every island Tier 8's solver solved, step by step (A8.8)."""
        return list(self._constraints.log)

    def free_acceleration(self, obj):
        """The body's acceleration from its weight and named forces alone, its constraints'
        left out: what it would do free (A8.19)."""
        return self._body_acceleration(obj, held=False)  # A2.2, A2.21, A2.7

    def hold(self, obj, kind, acceleration=None, scale=1.0):
        """A8.19: a body whose closed form the scene knows keeps one stretch of its calculator
        across steps: "rest", held still by its constraints, or "slide", sliding on a fixed
        face at `acceleration`, the contact's forces in it. A rest stretch already running is
        kept."""
        last = obj.phases[-1]
        if kind == "rest" and last.cause == "rest":
            return
        t0, x0, v0 = self._time, self._held_from(obj), obj.particle.v
        forces = {**obj.forces, **dict(self._constraints.force_on(obj.id))}
        g = self._g_on(obj)
        weight = None if g is None else dynamics.weight(obj.mass, g, self.rule("A2.2"))  # A2.2
        if kind == "rest":
            still = Vector.zero(self._axes, METRE_PER_SECOND)
            phase = Phase(t0, x0, still, Vector.zero(self._axes, METRE_PER_SECOND_SQUARED),
                          "rest", forces, weight)  # fmt: skip
        else:
            planet = self._fields["planet"] if self._acts_on("planet", obj) else None  # A5.28
            pulled_at = None if planet is None else obj.particle.x
            phase = Phase(t0, x0, v0, acceleration, kind, forces, weight, pulled_at,
                          planet)  # fmt: skip
            phase.scale = scale
        obj.phases.append(phase)
        theta, _ = obj.spins[-1].state(self._time)
        zero = 0.0 * RADIAN_PER_SECOND
        obj.spins.append(Spin(self._time, theta, zero, zero / SECOND, kind, dict(obj.torques)))
        self._refresh_watches(obj.id, teleported=False)

    def _held_from(self, obj):
        """Where a body's next stretch begins: where its calculator has it, or, at the first
        step, where it was placed, for a body placed in contact at rest, whose contact held it
        from the start and kept the step's pull from moving it (A8.6, A8.19)."""
        last = obj.phases[-1]
        if self._steps == 1 and last.cause == "start" and obj.id in self._constraints.from_start:
            return last.x0
        return last.position(self._time)

    def continue_after_constraint(self, obj, unforeseen=None):
        """A8.19: a body a persistent constraint moved, whose closed form the scene does not know,
        begins a new stretch from the velocity and spin the solve set; the change is motion, so
        its watches go on (A0.36). unforeseen: what the last stretch left out of the place, the
        constraint's impulse beyond the force it held, widening where the new one begins."""
        x0 = self._held_from(obj)
        if unforeseen is not None:  # A8.19: the constraint's force changed within the step
            x0 = x0.widened_by(unforeseen)
        self._begin_phase(obj, edited="contact")
        obj.phases[-1].x0 = x0
        obj.phases[-1].cause = "constraint"
        theta, _ = obj.spins[-1].state(self._time)
        obj.spins.append(self._spin(obj, theta, obj.particle.omega, "constraint"))
        self._refresh_watches(obj.id, teleported=False)

    def begin_after_correction(self, obj):
        """A8.7: a body a position correction moved begins a new stretch from where it was put,
        with the velocity and spin it has; a move by no law of motion, so its watches start
        over (A0.36)."""
        self._begin_phase(obj, edited="x")
        obj.phases[-1].cause = "correction"
        obj.phases[-1].v0 = obj.particle.v
        obj.spins.append(self._spin(obj, obj.particle.orientation, obj.particle.omega,
                                    "correction"))  # fmt: skip
        self._refresh_watches(obj.id, teleported=True)

    def _resolve_contacts(self, was):
        """In contact mode, every touching pair solved after the step. A contact the step
        cannot resolve fails it; the failure's cause names the assumption it breaks."""
        engaged = self._constraints.engaged(self)
        if self._collisions != "contact" and not engaged:
            return
        if engaged:
            self._refuse_bent_reaction()
        try:
            found = holding.resolve(self, was) if engaged else touching.resolve(self, was)
        except touching.ContactError as reason:
            raise ValidationError(f"at t = {self._time}: {reason}") from reason
        if found:
            self._restart_world()
            for contact in found:
                logger.info("contact: %s", contact)

    def _refuse_bent_reaction(self):
        """Tier 8's friction and joints solve their rows as pairs, so they refuse a bend
        of A4.3: no row keeps our pair while the universe has another (A4.3)."""
        if self._universe.is_bent("A4.3"):  # A4.3: Tier 8's rows keep the pair
            raise ValidationError(
                f"at t = {self._time}: friction and joints solve their rows as pairs, and this "
                f"universe bends A4.3: {self._universe.rule('A4.3')}; unbend it, or take the "
                "friction and joints away (A4.3)"
            )

