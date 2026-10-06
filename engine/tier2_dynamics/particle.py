"""Particle: Tier 1's particle given a mass, moved by the forces applied to it."""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND_SQUARED
from engine.tier1_vectors.particle import Particle as KinematicParticle
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import AxisCountError, Vector
from engine.tier2_dynamics import closed_form
from engine.tier2_dynamics.units import NEWTON


class Particle(KinematicParticle):
    """A point with a mass, in a space of two or three axes.

    Forces are applied to it, apply_force(f), each a vector of newtons; they
    add as vectors (T2.3) and act on the next step alone, then are cleared
    (T2.4). The step is Tier 1's, axis by axis, on the acceleration they give,
    a = F / m (T2.2); with none, the velocity is unchanged (T2.5). The mass,
    its inertia, is a surely positive number of kilograms (T2.1) that never
    changes (A9), and the acceleration is never set, only caused (T2.7).
    """

    __slots__ = ("_mass", "_net_force", "_acting")

    def __init__(self, x, v, mass):
        if not isinstance(x, Vector):
            raise TypeError(f"a position x must be a vector in {METRE}, not {x!r}")
        none = Vector(*(0.0 * METRE_PER_SECOND_SQUARED for _ in range(x.axes)))
        super().__init__(x, v, none)
        self._mass = closed_form.checked_mass(mass)  # T2.1
        self._net_force = self._acting = Vector(*(0.0 * NEWTON for _ in range(x.axes)))

    @property
    def mass(self):
        """Its inertia, in kilograms; it never changes (A9)."""
        return self._mass

    @property
    def a(self):
        """The acceleration of the last step: the net force then over the mass,
        caused by forces (T2.7)."""
        return self._a

    @a.setter
    def a(self, value):
        raise AttributeError("a body with a mass is accelerated by forces: apply_force")  # T2.7

    @property
    def net_force(self):
        """The forces applied so far for the next step, added (T2.3)."""
        return self._net_force

    @property
    def net_force_acting(self):
        """The net force of the last step taken."""
        return self._acting

    def apply_force(self, force):
        """Add a force, a vector of newtons, to those acting on the next step: a
        force given from outside, with no other body's motion working it out (T2.8)."""
        closed_form.checked_vector(force, NEWTON, "a force")
        if force.axes != self.axes:
            raise AxisCountError(f"this particle has {self.axes} axes, not {force.axes}: {force}")
        self._net_force = self._net_force + force  # T2.3

    def step(self, dt):
        """One step of Tier 1's forward Euler under a = F / m (T2.2), the forces
        then cleared (T2.4). With none, a is zero and the velocity unchanged (T2.5).
        The frame is inertial: no fictitious force is ever added (T2.9)."""
        self._a = closed_form.acceleration(self._net_force, self._mass)
        super().step(dt)
        self._acting = self._net_force
        self._net_force = Vector(*(0.0 * NEWTON for _ in range(self.axes)))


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
