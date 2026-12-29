"""Special relativity, proper-time clocks, flashes, and inertial frames mixin for Scene (Tier 13b)."""

import logging

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    between,
    require,
)
from mathematics.geometry.vector import Vector, agrees
from physics.dynamics.particle import Particle as MassiveParticle
from physics.gravitation.units import PLANETS, SIDEREAL_RATES
from physics.kinematics.vector_particle import Particle
from physics.relativity.general import clocks as weak_clocks
from physics.relativity.general import metric as weak_field
from physics.relativity.special import dynamics as dynamics_light
from physics.relativity.special import light_clock, lorentz
from simulation.scene_records import QUARTER_TURN, ValidationError
from simulation.scene_types import Watch
from simulation.spacetime import relativity

logger = logging.getLogger("simulation.scene")


class RelativityMixin:
    """Special-relativistic dynamics, clocks, light clocks, events, and frames of Scene (Tier 13b)."""

    @property
    def relativistic(self):
        """Whether the scene's mechanics is Einstein's (A13.19)."""
        return self._relativity.on

    def set_relativity(self, on):
        """Newton's mechanics (False) or Einstein's (True), chosen before a run (A13.19)."""
        if on:
            self._norm_refuses("Einstein's mechanics, its speed of light")  # A1.26
        if not self._at_start():  # A13.19: one mechanics through a run
            raise ValueError("the mechanics is chosen before a run; reset the scene first")
        if on and (refused := self._relativity.refusals(self)):
            raise relativity.RelativityError(refused)
        if on and "planet" in self._fields:  # A15a.3: a planet held before the switch
            self._carry_planet_term(self._fields["planet"].planet)
        self._relativity.on = bool(on)
        if not on:
            self._relativity.gravity_at_c = False  # A13.30: a relativistic scene's alone
        for obj in self._objects.values():
            if on:
                self._relativity.adopt(obj, self)
            elif obj.mass is None:
                x, v, _ = obj.start
                obj.particle = Particle(x=x, v=v, a=self._total_acceleration(obj))
            else:
                x, v, _ = obj.start
                obj.mass = self._relativity.start_masses.get(obj.id, obj.mass)
                obj.particle = MassiveParticle(
                    x=x, v=v, mass=obj.mass, signs=self.rule("A2.2")
                )  # A2.2, as the universe has it
            self._restart(obj)
        self._world = None
        logger.info("set_relativity: %s", on)

    def planet_refusal(self, planet):
        """Why a planet's pull is refused in a relativistic scene, or None (A13.16 as 15a
        re-opens it, item 112). Its weak field must hold (A15a.1), and the next order it leaves
        out, (G M / r c^2)^2 at the planet's radius, must not surely pass the model tolerance
        (A15a.3)."""
        if planet not in PLANETS:
            return None  # an unknown planet is refused by the field itself, as before
        gm, radius = PLANETS[planet]
        try:
            term = weak_field.next_order(gm, radius)  # A15a.1 is checked inside
        except ValueError as refusal:
            return str(refusal)
        if term.lower > self._relativity.tolerance.upper:  # A15a.3: surely past the tolerance
            return (f"{planet}'s next order of the weak field, (G M / r c^2)^2 = {term}, passes "
                    f"the model tolerance {self._relativity.tolerance} (A15a.3)")
        return None

    def _weak_field_of_planet(self, planet):
        """Refuse a planet whose weak field fails, else carry its next order as its model error."""
        refused = self.planet_refusal(planet)
        if refused is not None:
            raise relativity.RelativityError(refused)
        self._carry_planet_term(planet)

    def _carry_planet_term(self, planet):
        """The next order of a planet's weak field, carried as its model error (A0.40, A15a.3)."""
        gm, radius = PLANETS[planet]
        self.carry_model_error(
            f"{planet}'s weak field, next order (G M / r c^2)^2",
            weak_field.next_order(gm, radius),
            "first omitted term",
            "A15a.3: the first-order metric's omitted term at the planet's radius",
        )
        self.carry_model_error(
            f"{planet}'s clock rate, first-order remainder at its surface",
            Quantity(weak_clocks.rate_truncation(weak_field.newtonian_potential(gm, radius)), DIMENSIONLESS),
            "first omitted term",
            "A15a.3: the rate's remainder |sqrt(1 + 2u) - (1 + u)| at the planet's surface",
        )

    def _refuse_at_once(self, reason):
        """A13.14 to A13.16: a relativistic scene refuses a force that acts at once across a
        distance, with the reason naming what replaces it."""
        if self._relativity.on:  # A13.15, A13.16: no signal faster than light
            raise relativity.RelativityError(reason)

    @property
    def gravity_at_light_speed(self):
        """Whether each body is pulled toward the others' retarded places (A13.30)."""
        return self._relativity.gravity_at_c

    def set_gravity_at_light_speed(self, on):
        """A13.30: in a relativistic scene, each body with a mass pulled by every other toward
        its retarded place, G M m / r^2, the pull's change carried at c; chosen before a run.
        Before the start each body is taken to have moved uniformly at its start velocity."""
        if on and not self._relativity.on:  # A13.30: Newton's scene has its pull at once (A5.1)
            raise relativity.RelativityError(
                "gravity at light's speed is a relativistic scene's: a Newtonian scene's pull "
                "acts at once (A5.1); choose Einstein's mechanics first (A13.30)"
            )
        if not self._at_start():  # A13.30: one law of gravity through a run
            raise ValueError("gravity at light's speed is chosen before a run; reset first")
        self._relativity.gravity_at_c = bool(on)
        logger.info("set_gravity_at_light_speed: %s", on)

    def _pull_at_light_speed(self):
        """A13.30: each body's pull from the others' retarded places, set for the step ahead
        as its force "gravity at c", its calculator's stretch begun with it (A13.7)."""
        totals = {}
        for row in relativity.retarded_pulls(self):
            force = row["force"]
            totals[row["id"]] = force if row["id"] not in totals else totals[row["id"]] + force
        for object_id, force in totals.items():
            obj = self._objects[object_id]
            obj.forces["gravity at c"] = force
            self._begin_phase(obj, edited="gravity")

    @property
    def speed_of_light(self):
        return self._relativity.c

    def set_speed_of_light(self, c):
        """A "what if" universe with light at c, chosen before a run; flagged (A13.25). One c
        for the clocks and the fields: Tier 11c's grids and retarded fields travel at it, mu0
        kept and eps0 = 1 / (mu0 c^2), flagged in their readings too (A11.51)."""
        if not self._at_start():  # A13.25
            raise ValueError("the speed of light is chosen before a run")
        self._relativity.c = relativity.checked_speed_of_light(c)
        self.moving_fields.set_speed(self._relativity.c.value)  # A11.51: the fields' c is it
        if self._relativity.on:
            for obj in self._objects.values():
                self._relativity.adopt(obj, self)
                self._restart(obj)
        logger.info("set_speed_of_light: %s", c)

    @property
    def model_tolerance(self):
        return self._relativity.tolerance

    def set_model_tolerance(self, fraction):
        """The share of Newton's model error past which a body is flagged (A13.13)."""
        self._relativity.tolerance = require(fraction, DIMENSIONLESS, "a model tolerance")

    def proper_time(self, object_id):
        """The time the body's own clock reads; the scene's clock in a Newtonian scene (A0.1)."""
        if not self._relativity.on:
            return self._time
        return self._objects[object_id].particle.proper_time + self.gravity_proper_time(object_id)  # A13.20

    def relativistic_proper_time(self, object_id):
        """Tier 13b's part of the body's clock alone: the closed form's proper time, its own interval (A13.20)."""
        return self._objects[object_id].particle.proper_time

    def gravity_proper_time(self, object_id):
        """The part of the body's clock the planet's weak field adds to Tier 13b's clock (A15a.5): zero with no
        planet, else the sum over the steps of the excess rate sqrt(1 + 2Φ/c^2 - v^2/c^2) - 1/γ, as an interval
        whose radius is the declared error of the trapezoid rule over the steps (clocks.trapezoid_error)."""
        if not self._relativity.on:
            return 0.0 * SECOND
        oid = self._objects[object_id].id
        value = self._relativity.clock_gravity.get(oid, 0.0) * SECOND
        error = self._relativity.clock_gravity_error.get(oid, 0.0) * SECOND
        return between(value - error, value + error)


    def clock(self, object_id):
        """The body's clock at every recorded step: (times, proper times), plain numbers."""
        return self._relativity.clocks.get(object_id, ((), ()))

    def watch_proper_time(self, object_id, tau):
        """When does the body's own clock read tau (A13.20)?"""
        if not self._relativity.on:  # A13.20: one clock in a Newtonian scene
            raise ValueError("a body's own clock runs in a relativistic scene: set_relativity")
        target = require(tau, SECOND, "a proper time")
        return self._add_watch(Watch("proper time", [object_id], target))

    def set_lifetime(self, object_id, tau):
        """The body's mean life at rest: it stands for a population that decays (A13.20)."""
        require(tau, SECOND, "a mean life")
        if tau.lower <= 0.0:
            raise ValueError(f"a mean life is surely above zero, not {tau}")
        self._relativity.lifetimes[self._objects[object_id].id] = tau

    def survival(self, object_id):
        """The share of the body's population left now, e^(-τ/τ0), τ its own clock."""
        return self._relativity.survival(self._objects[object_id])

    def add_flash(self, name, at, direction, energy, color=None):
        """A flash of light leaving `at` along `direction`, a dimensionless vector of length
        one, carrying `energy`; it moves at c (A13.18)."""
        if not self._relativity.on:  # A13.18: light in a Newtonian scene has no speed of its own
            raise ValueError("a flash of light belongs to a relativistic scene: set_relativity")
        flash = dynamics_light.Flash(at, direction, energy, self._relativity.c)
        self._relativity.on = False  # made as a body without a mass, then given the flash
        try:
            obj = self.add_object(name, at, Vector.zero(self._axes, METRE_PER_SECOND),
                                  Vector.zero(self._axes, METRE_PER_SECOND_SQUARED), color)  # fmt: skip
        finally:
            self._relativity.on = True
        obj.start = (at, flash.v, obj.start[2])
        self._relativity.flashes[obj.id] = (direction, energy)
        self._relativity.adopt(obj, self)
        self._restart(obj)
        return obj

    def add_light_clock(self, name, at, across, velocity):
        """A light clock: two mirrors, the first at `at` and the second at at + across, both
        moving at `velocity`, with a flash between them; each mirror is a body of the scene,
        and the clock ticks once a round trip, every γ 2L/c (A13.1, A13.28)."""
        if not self._relativity.on:  # A13.28: light between the mirrors runs at c
            raise ValueError("a light clock belongs to a relativistic scene: set_relativity")
        if name in self._relativity.light_clocks:
            raise ValueError(f"a light clock named {name!r} exists")
        light_clock.LightClock(at, across, velocity, self._relativity.c)  # A13.28, before any body
        still = Vector.zero(self._axes, METRE_PER_SECOND_SQUARED)
        mirrors = tuple(
            self.add_object(f"{name}: {which} mirror", place, velocity, still).id
            for which, place in (("first", at), ("second", at + across))
        )
        self._relativity.light_clocks[name] = mirrors
        return self.light_clock(name)

    def light_clock(self, name):
        """The light clock its two mirrors make now, built from their starts and the scene's c,
        so a mirror dragged or a speed of light changed is followed; refused (ValueError) when
        a mirror is gone, the two move apart, or either is pushed (A13.28)."""
        mirrors = self._relativity.light_clocks[name]
        if any(i not in self._objects for i in mirrors):  # A13.28: two mirrors
            raise ValueError(f"the light clock {name!r} has lost a mirror (A13.28)")
        first, second = (self._objects[i] for i in mirrors)
        (x1, v1, _), (x2, v2, _) = first.start, second.start
        if not agrees(v1, v2):  # A13.28: the mirrors move together, so L stays L
            raise ValueError(f"the light clock {name!r}: its mirrors move apart (A13.28)")
        for obj in (first, second):
            pushed = (obj.start[2], *(p.a for p in obj.phases))
            if any(a is not None and any(q.value for q in a.components) for a in pushed):
                raise ValueError(  # A13.28: a clock carried at one velocity
                    f"the light clock {name!r}: {obj.name} is pushed; the clock is inertial (A13.28)"
                )
        return light_clock.LightClock(x1, x2 - x1, v1, self._relativity.c)  # A13.28

    def light_clocks(self):
        """Each light clock by name: its two mirrors' ids."""
        return dict(self._relativity.light_clocks)

    def add_event(self, name, t, place):
        """A named point of spacetime, (t, place), read in any frame (A13.21)."""
        require(t, SECOND, "an event's time")
        self._checked(place, METRE, "an event's place")
        self._relativity.events[name] = (t, place)

    def events(self, frame=None):
        """Each named event as the chosen frame sees it: {name: (t', place')} (A13.21)."""
        return {
            name: self._relativity.event(t, place, frame)
            for name, (t, place) in self._relativity.events.items()
        }

    def order(self, first, second):
        """Whether two named events keep their order in every frame, and their interval's
        kind (A13.22)."""
        return self._relativity.order(first, second)

    def inertial_frame(self):
        """The velocity of the inertial frame the scene's events are read in, or None for its
        own (A13.21)."""
        return self._relativity.frame

    def set_inertial_frame(self, velocity):
        """Read the scene's events from an inertial frame moving at `velocity` (None: its
        own); refused at c (A13.21)."""
        if velocity is not None:
            self._checked(velocity, METRE_PER_SECOND, "a frame's velocity")
            lorentz.Boost(velocity, c=self._relativity.c)  # A13.4: a frame below c
        self._relativity.frame = velocity

