"""A spring, a dashpot and drag: forces between two ends, and on one body.

A spring pulls its two ends together along the line between them with Hooke's tension,
k (l - l_0), plus c (l - l_0)^3 where it has a cubic term, equal and opposite on its two
ends (A9.1). It has no mass, and stores 1/2 k (l - l_0)^2 + 1/4 c (l - l_0)^4 (A9.2). A
dashpot resists the rate at which its two ends part, along the same line; drag resists a
body's velocity (A9.3).

Derivation: docs/tier_notes/tier9.md, "Why Hooke's law is everywhere" and "Damping".
"""

from engine.tier0_kinematics_scalar.quantity import METRE, require
from engine.tier9_oscillation.units import CUBIC_STIFFNESS, DAMPING, STIFFNESS


class Spring:
    """Hooke's law between two ends: a stiffness, a rest length, a cubic term (A9.1, A9.2).

    stiffness: k in N/m, surely positive; rest_length: l_0 in m, at least zero;
    cubic: c in N/m^3, or None for none. A spring of zero rest length and no cubic term
    pulls with k times the separation itself, the same law in every direction."""

    __slots__ = ("stiffness", "rest_length", "cubic")

    def __init__(self, stiffness, rest_length, cubic=None):
        require(stiffness, STIFFNESS, "a stiffness")
        require(rest_length, METRE, "a rest length")
        if stiffness.lower <= 0.0:  # A9.1: a spring pulls back toward its rest length
            raise ValueError(f"a spring's stiffness is surely positive, not {stiffness} (A9.1)")
        if rest_length.lower < 0.0:  # A9.1: a length is never negative
            raise ValueError(f"a rest length is at least zero, not {rest_length} (A9.1)")
        if cubic is not None:
            require(cubic, CUBIC_STIFFNESS, "a cubic stiffness")
        self.stiffness, self.rest_length, self.cubic = stiffness, rest_length, cubic

    def tension(self, length):
        """The pull along the spring at a length l: k (l - l_0) + c (l - l_0)^3 (A9.1)."""
        stretch = length - self.rest_length
        found = self.stiffness * stretch
        if self.cubic is not None:
            found = found + self.cubic * stretch * stretch * stretch
        return found

    def pull(self, here, there):
        """The force on the end at `here` from the spring whose other end is at `there`:
        the tension along the unit vector from here to there (A9.1). The other end feels
        its opposite."""
        separation = there - here
        if self._linear():  # A9.1: zero rest length, k times the separation exactly
            return separation * self.stiffness
        length = separation.magnitude()
        return separation * (self.tension(length) / length)

    def energy(self, length):
        """The energy stored at a length l: 1/2 k (l - l_0)^2 + 1/4 c (l - l_0)^4 (A9.2)."""
        stretch = length - self.rest_length
        found = self.stiffness * stretch * stretch * 0.5
        if self.cubic is not None:
            found = found + self.cubic * stretch * stretch * stretch * stretch * 0.25
        return found

    def _linear(self):
        return self.cubic is None and self.rest_length.value == 0.0 == self.rest_length.radius


class Dashpot:
    """A damper between two ends: it resists the rate at which they part, along the line
    between them, with b times that rate (A9.3). b is surely at least zero, unless the
    scene names the outside source that feeds a damping below zero (a wind, walkers)."""

    __slots__ = ("damping", "source")

    def __init__(self, damping, source=None):
        self.damping, self.source = checked_damping(damping, source), source

    def pull(self, here, there, velocity_here, velocity_there):
        """The force on the end at `here`: b ((v_there - v_here) . u) u, u the unit vector
        from here to there (A9.3)."""
        separation = there - here
        length = separation.magnitude()
        rate = (velocity_there - velocity_here).dot(separation) / length
        return separation * (self.damping * rate / length)


def checked_damping(damping, source=None):
    """A damping coefficient in kg/s, surely at least zero unless an outside source feeds it."""
    require(damping, DAMPING, "a damping coefficient")
    if damping.lower < 0.0 and source is None:  # A9.3: energy below zero needs a source
        raise ValueError(
            f"a damping of {damping} takes energy from nowhere: below zero it needs the outside "
            "source that feeds it, a wind or walkers (A9.3)"
        )
    return damping


def drag(damping, velocity):
    """The linear drag on a body: -b v (A9.3)."""
    return velocity * (-damping)
