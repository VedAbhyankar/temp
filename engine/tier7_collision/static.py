"""A static body: a floor or a wall, which nothing moves (A7.8).

The acceptance scenarios drop bodies on a floor, and a floor that a falling box
pushed down would be one more body to follow. A static body is the limit of a
body of infinite mass and infinite moment of inertia: its inverse mass 1/m and
its inverse moment of inertia 1/I are zero, so every impulse leaves its velocity
and its spin at zero. It is Tier 1's body without a mass, at rest: its velocity
and acceleration are zero and stay zero, and its step leaves it where it is. It
has a shape with an outline, a place and an angle, and nothing else.
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    require,
)
from engine.tier1_vectors.particle import Particle
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation.units import KILOGRAM_METRE_SQUARED, RADIAN_PER_SECOND
from engine.tier7_collision.outline import has_outline

ZERO_INVERSE_MASS = 0.0 / KILOGRAM
ZERO_INVERSE_INERTIA = 0.0 / KILOGRAM_METRE_SQUARED


class StaticBody(Particle):
    """A body at rest for good, with a shape, a place and an angle, in a plane (A7.8)."""

    __slots__ = ("_shape", "_theta")

    def __init__(self, x, shape, orientation=None):
        if not isinstance(x, Vector) or x.axes != 2:  # A7.8, as a rigid body (A6.5)
            raise ValueError("a static body lies in a plane: its scene has two axes (A7.8)")
        if not has_outline(shape):  # A7.1
            raise ValueError(
                f"a static body is there to be touched: {shape!r} has no outline (A7.1, A7.8)"
            )
        super().__init__(
            x, Vector.zero(2, METRE_PER_SECOND), Vector.zero(2, METRE_PER_SECOND_SQUARED)
        )
        self._shape = shape
        self._theta = 0.0 * DIMENSIONLESS if orientation is None else orientation
        require(self._theta, DIMENSIONLESS, "an orientation")

    @property
    def shape(self):
        return self._shape

    @property
    def orientation(self):
        """Its angle, counterclockwise from the scene's x axis, in radians."""
        return self._theta

    @orientation.setter
    def orientation(self, value):
        require(value, DIMENSIONLESS, "an orientation")
        self._theta = value

    @property
    def omega(self):
        """Its spin: zero, for good (A7.8)."""
        return 0.0 * RADIAN_PER_SECOND

    @property
    def v(self):
        return self._v

    @v.setter
    def v(self, value):
        _still(value, METRE_PER_SECOND, "a velocity")
        self._v = value

    @property
    def a(self):
        return self._a

    @a.setter
    def a(self, value):
        _still(value, METRE_PER_SECOND_SQUARED, "an acceleration")
        self._a = value

    @property
    def inverse_mass(self):
        """1/m = 0: no impulse changes its velocity (A7.8)."""
        return ZERO_INVERSE_MASS

    @property
    def inverse_inertia(self):
        """1/I = 0: no impulse changes its spin (A7.8)."""
        return ZERO_INVERSE_INERTIA


def _still(value, dimension, role):
    """A7.8: a static body's velocity and acceleration are exactly zero."""
    if not isinstance(value, Vector) or value.dimension != dimension:
        raise TypeError(f"{role} is a vector in {dimension}, not {value!r}")
    if any(c.value != 0.0 or c.radius != 0.0 for c in value):  # A7.8
        raise ValueError(f"a static body never moves: its {role.split()[-1]} stays zero (A7.8)")


TELEMETRY.register(
    "orientation", 7, StaticBody, "which way it faces, for good", lambda b: b.orientation
)
