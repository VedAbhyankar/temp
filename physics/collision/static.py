"""A static body: a floor or a wall, which nothing moves (A7.8).

The limit of a body of infinite mass and moment of inertia: 1/m = 1/I = 0, so no impulse
moves it. Its velocity and acceleration are zero for good. Derivation:
docs/notes/tier_notes/tier7.md, "A body that never moves".
"""

TIER = (7, "")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    require,
)
from physics.kinematics.vector_particle import Particle
from physics.kinematics.telemetry import TELEMETRY
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.core.units_rotation import KILOGRAM_METRE_SQUARED, RADIAN_PER_SECOND
from physics.collision.outline import has_outline

ZERO_INVERSE_MASS = 0.0 / KILOGRAM
ZERO_INVERSE_INERTIA = 0.0 / KILOGRAM_METRE_SQUARED


class StaticBody(Particle):
    """A body at rest for good, with a shape, a place and an angle, in a plane (A7.8)."""

    __slots__ = ("_shape", "_theta")

    def __init__(self, x, shape, orientation=None):
        """A static body at x, of `shape`, turned by `orientation` (zero when None)."""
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
        """Its shape: a disc, or a box with a height (A7.1)."""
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
        """Its velocity: zero, for good (A7.8)."""
        return self._v

    @v.setter
    def v(self, value):
        _still(value, METRE_PER_SECOND, "a velocity")
        self._v = value

    @property
    def a(self):
        """Its acceleration: zero, for good (A7.8)."""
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
