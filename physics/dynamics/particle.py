"""Particle: Tier 1's particle given a mass, moved by the forces applied to it.

Derivation: docs/notes/tier_notes/tier2.md, "Accumulate, then integrate".
"""

TIER = (2, "")  # the tier that introduced this module

from mathematics.core.enforcement import enforce
from mathematics.core.quantity import METRE, METRE_PER_SECOND_SQUARED
from physics.kinematics.vector_particle import Particle as KinematicParticle
from physics.kinematics.telemetry import TELEMETRY
from mathematics.geometry.vector import AxisCountError, Vector
from physics.dynamics import closed_form
from mathematics.core.units_dynamics import NEWTON


class Particle(KinematicParticle):
    """A point with a mass, in a space of two or three axes, moved by forces.

    apply_force(f) adds a vector of newtons to the forces of the next step (A2.4).
    They act on that step alone and are then cleared (A2.5). The mass is a surely
    positive number of kilograms (A2.2) that never changes (A2.1): a body that sheds mass is
    a new particle at the same place and velocity (Tier 4's rocket.lightened). Only the forces set
    its acceleration (A2.8).
    """

    __slots__ = ("_mass", "_net_force", "_acting", "_signs", "_field")

    def __init__(self, x, v, mass, signs=closed_form.POSITIVE):
        enforce("A1.2", isinstance(x, Vector),  # a particle's place is a vector: a type
                f"a position x must be a vector in {METRE}, not {x!r}", TypeError)  # fmt: skip
        none = Vector.zero(x.axes, METRE_PER_SECOND_SQUARED)
        super().__init__(x, v, none)
        self._signs = closed_form.checked_signs(signs)  # A2.2, as the universe has it
        self._mass = closed_form.checked_mass(mass, signs)  # A2.2
        self._net_force = self._acting = Vector.zero(x.axes, NEWTON)
        self._field = None  # the field's g for the next step, kept apart from the forces (A2.7)

    @property
    def mass(self):
        """Its inertia, in kilograms; this particle's never changes (A2.1, re-opened at A4.13)."""
        return self._mass

    @property
    def signs(self):
        """The signs its mass may take, as its universe has A2.2: "positive" in ours."""
        return self._signs

    @property
    def a(self):
        """The acceleration of the last step, the net force then over the mass (A2.8)."""
        return self._a

    @a.setter
    def a(self, value):
        # A2.8: the class holds no acceleration to set; a law that sets one is a bend of its own
        enforce("A2.8", False, "a body with a mass is accelerated by forces: apply_force", AttributeError)

    @property
    def net_force(self):
        """The forces applied so far for the next step, added (A2.4)."""
        return self._net_force if self._field is None else self._net_force + self._field * self._mass

    @property
    def net_force_acting(self):
        """The net force of the last step taken."""
        return self._acting

    def apply_force(self, force):
        """Add a force, a vector of newtons, to those acting on the next step (A2.4).

        The force is given from outside. No other body's place or motion sets it (A2.9).
        """
        closed_form.checked_vector(force, NEWTON, "a force", "A2.4")
        enforce("A2.4", force.axes == self.axes,  # the vector's shape (A1.2)
                f"this particle has {self.axes} axes, not {force.axes}: {force}", AxisCountError)  # fmt: skip
        self._net_force = self._net_force + force  # A2.4

    def apply_field(self, g):
        """Set the field's g, in m/s^2, for the next step (A2.7).

        The mass that feels a field is the mass that resists it, so the weight m g over m is g:
        the field's acceleration is added as g, and m is not divided out of m g (a ranged mass
        would otherwise widen a fall that does not depend on it).
        """
        closed_form.checked_vector(g, METRE_PER_SECOND_SQUARED, "a field")
        self._field = g if self._field is None else self._field + g  # A2.7

    def step(self, dt, coupling=None):
        """Advance by dt with Tier 1's forward Euler, then clear the forces (A2.5).

            a = F * (1/m)  (A2.3)

        With no force, a is zero and the velocity unchanged (A2.6). The frame is
        inertial, so no fictitious force is added (A2.10). Where A1.5 is bent to a coupling k,
        the first axis is pulled by -k v_y, an acceleration of the space and not a force, so
        the mass does not divide it (as m g / m = g, A2.7).
        """
        self._a = closed_form.acceleration(self._net_force, self._mass, self._signs)  # A2.2
        if self._field is not None:
            self._a = self._a + self._field  # A2.7: m g / m = g
        super().step(dt, coupling)  # A1.5 bent: the coupling acts on the step of Tier 1
        self._acting = self.net_force
        self._field = None
        self._net_force = Vector.zero(self.axes, NEWTON)


TELEMETRY.register(
    "mass", 2, Particle, "how much it resists a change of velocity", lambda p: p.mass
)
TELEMETRY.register(
    "net force",
    2,
    Particle,
    "the sum of the forces on it in its last step",
    lambda p: p.net_force_acting,
)
