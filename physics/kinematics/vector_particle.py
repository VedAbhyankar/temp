"""Particle: a point in a space of two or three axes, described by kinematics alone.

Derivation: docs/notes/tier_notes/tier1.md, "Motion in vectors, axis by axis".
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    require,
)
from physics.kinematics.telemetry import TELEMETRY
from mathematics.geometry.vector import AxisCountError, Vector, Vector2


def _vector(value, dimension, role):
    """`value`, checked to be a Vector of `dimension`; `role` names it in a refusal."""
    if not isinstance(value, Vector):
        raise TypeError(f"{role} must be a vector in {dimension}, not {value!r}")
    if value.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {value.dimension}: {value}")
    return value


class Particle:
    """A point moving in a space of two or three axes.

    Enforces A1.2. Proof: tier1.md, "Methods and proofs", `vector_particle.py`, Particle."""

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
        """`value`, checked to have this particle's number of axes."""
        if value.axes != self.axes:  # A1.2
            raise AxisCountError(f"this particle has {self.axes} axes, not {value.axes}: {value}")
        return value

    def step(self, dt, coupling=None):
        """Advance by dt with forward Euler, each axis as Tier 0's Particle1D would (A1.5), or, where A1.5
        is bent to a coupling k, with the first axis pulled by -k times the second's velocity.

        x += v*dt, each component's range widened by 0.5*|a_i|*dt**2 (A1.7)
        v += a*dt
        """
        require(dt, SECOND, "a time step dt")
        if dt.lower <= 0.0:
            raise ValueError(f"time only steps forward: dt must be surely positive, not {dt!r}")
        if coupling is not None:  # A1.5 bent: a_x = a_x - k v_y, and the jerk -k a_y is the step's own error
            if self.axes != 2:
                raise ValueError(f"a coupling joins two axes, not {self.axes} (A1.5 bent)")
            pulled = self._a + Vector2(-coupling * self._v[1], 0.0 * METRE_PER_SECOND_SQUARED)
            jerk = abs(coupling * self._a[1])  # A1.5 bent: a changes by -k a_y each second
            truncation = 0.5 * pulled.axis_sizes() * dt * dt + Vector2(jerk * dt * dt * dt / 6.0, 0.0 * METRE)
            self._x = (self._x + self._v * dt).widened_by(truncation)
            self._v = (self._v + pulled * dt).widened_by(
                Vector2(jerk * dt * dt * 0.5, 0.0 * METRE_PER_SECOND))  # the velocity's own error: jerk dt^2 / 2
            return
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
