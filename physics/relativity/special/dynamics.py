"""A body at any speed below light's, and a flash of light.

The body's state is its place and its proper velocity u = γ v (A13.6). A force changes its
momentum, F = dp/dt with p = m u (A13.7); held through a step, it moves the body along the
exact hyperbola of closed_form.ConstantForce, so the step adds rounding alone. A body
without a mass is moved by a given proper acceleration, what an accelerometer it carries
reads (A13.27).

Derivation: docs/notes/tier_notes/tier13b.md, "Momentum and energy" and "A constant force".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    require,
    sqrt,
)
from mathematics.geometry.vector import AxisCountError, Vector
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_energy import JOULE
from physics.relativity.special import closed_form, lorentz
from mathematics.geometry.spacetime import C, FourVector

ONE = decimal("1", DIMENSIONLESS)  # the length of a direction


def _vector(value, dimension, role):
    if not isinstance(value, Vector) or value.dimension != dimension:
        raise TypeError(f"{role} is a vector of {dimension}, not {value!r}")
    return value


def checked_rest_mass(mass):
    """A rest mass: kilograms, its range surely above zero (A13.8)."""
    require(mass, KILOGRAM, "a rest mass")
    if mass.lower <= 0.0:  # A13.8: a body with a mass has a rest mass above zero
        raise ValueError(f"a rest mass is surely above zero, not {mass}")
    return mass


class RelativisticParticle:
    """A point at x with proper velocity u, of rest mass `mass`, or None for a body without
    a mass, moved by its given proper acceleration `a` (A13.27).

    apply_force(F) adds a force for the next step (A13.7); step(dt) moves the body exactly
    as the force held through the step moves it, and advances its proper time (A13.10)."""

    __slots__ = ("x", "u", "_mass", "_given", "_force", "_acting", "proper_time", "c")

    def __init__(self, x, v=None, mass=None, *, u=None, a=None, c=C):
        self.x = _vector(x, METRE, "a place")
        self.c = c
        if (v is None) == (u is None):
            raise TypeError("a body starts with its velocity v or its proper velocity u")
        u = (
            lorentz.proper_velocity(_vector(v, METRE_PER_SECOND, "a velocity"), c)
            if u is None
            else u
        )
        self.u = _vector(u, METRE_PER_SECOND, "a proper velocity")  # A13.4: below c
        self._mass = None if mass is None else checked_rest_mass(mass)
        zero = Vector.zero(x.axes, METRE_PER_SECOND_SQUARED)
        self._given = zero if a is None else _vector(a, METRE_PER_SECOND_SQUARED, "a")
        self._force = self._acting = Vector.zero(x.axes, NEWTON)
        self.proper_time = 0.0 * SECOND

    @property
    def axes(self):
        return self.x.axes

    @property
    def mass(self):
        """Its rest mass, the same in every frame (A13.8); None for a body without a mass."""
        return self._mass

    def set_rest_mass(self, mass):
        """A new rest mass: heat or light taken in or given out changes it (A13.8)."""
        self._mass = checked_rest_mass(mass)

    @property
    def v(self):
        """Its velocity, (1/γ) u."""
        return lorentz.velocity(self.u, self.c)

    @v.setter
    def v(self, velocity):
        self.u = lorentz.proper_velocity(velocity, self.c)  # A13.4: refused at c

    @property
    def a(self):
        """Its proper acceleration: given, for a body without a mass; F/m of the last step."""
        if self._mass is None:
            return self._given
        return (1.0 / self._mass) * self._acting

    @a.setter
    def a(self, value):
        if self._mass is not None:  # A13.7: a body with a mass is moved by forces
            raise AttributeError("a body with a mass is accelerated by forces: apply_force")
        self._given = _vector(value, METRE_PER_SECOND_SQUARED, "a proper acceleration")

    @property
    def gamma(self):
        return lorentz.gamma(self.u, self.c)

    @property
    def momentum(self):
        """p = m u (A13.6)."""
        return self._mass * self.u

    @property
    def rest_energy(self):
        return self._mass * self.c * self.c

    @property
    def energy(self):
        """E = γ m c^2 (A13.6)."""
        return self.gamma * self.rest_energy

    @property
    def kinetic_energy(self):
        """K = (γ - 1) m c^2, from γ - 1 with no cancellation (A13.5)."""
        return lorentz.gamma_minus_one(self.u, self.c) * self.rest_energy

    @property
    def four_momentum(self):
        """(E/c, p), whose Minkowski square is -(m c)^2 in every frame."""
        return FourVector.of(self.energy / self.c, self.momentum)

    @property
    def net_force(self):
        return self._force

    @property
    def net_force_acting(self):
        return self._acting

    def apply_force(self, force):
        """Add a force, a vector of newtons, to those acting on the next step (A13.7)."""
        _vector(force, NEWTON, "a force")
        if force.axes != self.axes:
            raise AxisCountError(f"this body has {self.axes} axes, not {force.axes}: {force}")
        if self._mass is None:  # A13.27: a body without a mass is moved by its given a
            raise ValueError("a body without a mass is moved by its proper acceleration")
        self._force = self._force + force

    def motion(self):
        """The closed form of the step ahead: the forces applied, held constant."""
        alpha = self._given if self._mass is None else (1.0 / self._mass) * self._force
        return closed_form.ConstantForce(self.x, self.u, alpha, self.c)

    def step(self, dt):
        """Move by dt along the exact motion of the forces held through the step (A13.7),
        advance the proper time (A13.10), then clear the forces."""
        require(dt, SECOND, "a step")
        x, u, tau = self.motion().state(dt)
        self.x, self.u, self.proper_time = x, u, self.proper_time + tau
        self._acting, self._force = self._force, Vector.zero(self.axes, NEWTON)

    def __repr__(self):
        return f"RelativisticParticle(x={self.x}, u={self.u}, mass={self._mass})"


def proper_velocity_of_kinetic_energy(kinetic_energy, mass, direction, c=C):
    """The proper velocity of a body of rest mass m with kinetic energy K along `direction`,
    a dimensionless vector of length one:

        γ = 1 + K/(m c^2),  |u| = c √(γ^2 - 1) = c √((γ - 1)(γ + 1))"""
    require(kinetic_energy, JOULE, "a kinetic energy")
    share = kinetic_energy / (checked_rest_mass(mass) * c * c)
    length = direction.magnitude()
    if not agrees(length, ONE):
        raise ValueError(f"a direction has length one, not {length}")
    return (c * sqrt(share * (share + 2.0))) * direction


class Flash:
    """A pulse of light of energy E leaving `place` along `direction`, a dimensionless vector
    of length one: it moves at c, its 4-momentum (E/c, (E/c) n) lightlike (A13.18)."""

    __slots__ = ("x", "direction", "energy", "c", "proper_time")

    def __init__(self, place, direction, energy, c=C):
        self.x = _vector(place, METRE, "a flash's place")
        if direction.dimension != DIMENSIONLESS:
            raise TypeError("a flash's direction is a dimensionless vector of length one")
        if not agrees(direction.magnitude(), ONE):  # A13.18: light moves at c
            raise ValueError(f"a flash's direction has length one, not {direction.magnitude()}")
        self.direction, self.energy, self.c = direction, require(energy, JOULE, "energy"), c
        self.proper_time = 0.0 * SECOND  # light's clock never advances

    @property
    def axes(self):
        return self.x.axes

    @property
    def mass(self):
        return None

    @property
    def v(self):
        return self.c * self.direction

    @property
    def a(self):
        return Vector.zero(self.axes, METRE_PER_SECOND_SQUARED)

    @property
    def momentum(self):
        return (self.energy / self.c) * self.direction

    @property
    def four_momentum(self):
        return FourVector.of(self.energy / self.c, self.momentum)

    def step(self, dt):
        """Move by c dt along its direction (A13.18)."""
        self.x = self.x + dt * self.v
