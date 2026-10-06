"""Particle: a point in a space of two or three axes, described by kinematics alone."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    require,
)
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import AxisCountError, Vector


def _vector(value, dimension, role):
    if not isinstance(value, Vector):
        raise TypeError(f"{role} must be a vector in {dimension}, not {value!r}")
    if value.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {value.dimension}: {value}")
    return value


class Particle:
    """A point moving in a space of two or three axes.

    x: position, a vector of lengths; v: velocity, in m/s; a: acceleration, in
    m/s^2, held constant through each step. All three have one number of axes,
    the scene's choice (A1.2), checked whenever one is set. Like Tier 0's
    Particle1D it has no size, no mass and no clock of its own.
    """

    __slots__ = ("_x", "_v", "_a")

    def __init__(self, x, v, a):
        self._x = _vector(x, METRE, "a position x")
        self._v = _vector(v, METRE_PER_SECOND, "a velocity v")
        self._a = _vector(a, METRE_PER_SECOND_SQUARED, "an acceleration a")
        if not x.axes == v.axes == a.axes:  # A1.2
            raise AxisCountError(f"x, v and a must have one number of axes: {x}, {v}, {a}")

    @property
    def axes(self):
        return self._x.axes

    @property
    def x(self):
        return self._x

    @x.setter
    def x(self, value):
        self._x = self._same_axes(_vector(value, METRE, "a position x"))

    @property
    def v(self):
        return self._v

    @v.setter
    def v(self, value):
        self._v = self._same_axes(_vector(value, METRE_PER_SECOND, "a velocity v"))

    @property
    def a(self):
        return self._a

    @a.setter
    def a(self, value):
        self._a = self._same_axes(_vector(value, METRE_PER_SECOND_SQUARED, "an acceleration a"))

    def _same_axes(self, value):
        if value.axes != self.axes:  # A1.2
            raise AxisCountError(f"this particle has {self.axes} axes, not {value.axes}: {value}")
        return value

    def step(self, dt):
        """Advance dt by forward Euler, axis by axis: each component moves as
        Tier 0's Particle1D moves, with nothing passing between axes (A1.5), and
        each declares Euler's truncation, 0.5*|a_i|*dt**2, in its own range (A1.7)."""
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        truncation = 0.5 * self._a.axis_sizes() * dt * dt  # 1/2 |a_i| dt^2 on each axis (A1.7)
        self._x = (self._x + self._v * dt).widened_by(truncation)
        self._v = self._v + self._a * dt

    def telemetry(self):
        """Every quantity the implemented tiers compute about this particle (A1.12)."""
        return TELEMETRY.read(self)


TELEMETRY.register("position", 1, Particle, "where the particle is", lambda p: p.x)
TELEMETRY.register("velocity", 1, Particle, "how fast, and which way, it moves", lambda p: p.v)
TELEMETRY.register("acceleration", 1, Particle, "how its velocity changes", lambda p: p.a)
TELEMETRY.register("speed", 1, Particle, "the size of its velocity", lambda p: p.v.magnitude())
