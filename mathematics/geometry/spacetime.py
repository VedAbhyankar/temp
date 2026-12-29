"""Events and 4-vectors, measured by the Minkowski product.

An event is (ct, x): its time scaled by the speed of light, then its place, every
component in metres, so one dimension holds the whole vector (A1.4). A 4-momentum is
(E/c, p), in kg m/s. Spacetime has one axis more than the scene: two on a line, three in a
plane, four in space. The product that every inertial frame agrees on is Minkowski's,
signature (-, +, +, +); a 4-vector's Euclidean length and dot product differ from frame to
frame, and are refused (A13.2).

Derivation: docs/notes/tier_notes/tier13b.md, "The interval every frame agrees on".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import METRE_PER_SECOND, SECOND, decimal, require, sqrt
from mathematics.geometry.vector import Vector

C = decimal(
    "299792458", METRE_PER_SECOND
)  # exact by the metre's definition, in every frame (A13.1)
KINDS = ("timelike", "lightlike", "spacelike", "undecided")


class FourVector(Vector):
    """A vector of spacetime: its time part first, then its space part, one dimension.

    It adds, subtracts and scales as every vector does, and stays a FourVector (A1.1).
    Its Euclidean magnitude() and dot() are refused: minkowski() measures it (A13.2)."""

    __slots__ = ()

    @classmethod
    def of(cls, time_part, space):
        """The 4-vector with time part `time_part` and space part `space` (a Vector, or one
        quantity on a line)."""
        if isinstance(space, Vector):
            return cls(time_part, *space.components)
        return cls(time_part, space)

    @property
    def time_part(self):
        """Its first component: ct for an event, E/c for a 4-momentum."""
        return self.components[0]

    @property
    def space_part(self):
        """Its other components, a Vector of space (of one axis on a line)."""
        return Vector(*self.components[1:])

    def magnitude(self):
        raise TypeError(  # A13.2
            "a 4-vector's Euclidean length differs from frame to frame: measure it by "
            "minkowski() (A13.2)"
        )

    def dot(self, other):
        raise TypeError(  # A13.2
            "a 4-vector's Euclidean dot product differs from frame to frame: use minkowski() "
            "(A13.2)"
        )


def event(t, place, c=C):
    """The event at time t and place `place`, as the 4-vector (ct, x).

    c: the speed of light, C unless a "what if" universe sets another (A13.25)."""
    require(t, SECOND, "an event's time")
    return FourVector.of(c * t, place)


def time_of(e, c=C):
    """An event's time t = (ct)/c."""
    return e.time_part / c


def minkowski(a, b):
    """The Minkowski product of two 4-vectors, the same in every inertial frame (A13.2).

    a · b = -a0 b0 + Σ ai bi"""
    if not (isinstance(a, FourVector) and isinstance(b, FourVector)):  # A13.2
        raise TypeError("the Minkowski product is taken of two 4-vectors (A13.2)")
    a._match(b, "take the Minkowski product of")
    total = -(a.components[0] * b.components[0])
    for p, q in zip(a.components[1:], b.components[1:]):
        total = total + p * q
    return total


def interval(a, b):
    """The interval between two events, s^2 = -(c Δt)^2 + |Δx|^2: below zero timelike,
    zero lightlike, above zero spacelike."""
    separation = b - a
    return minkowski(separation, separation)


def separation_kind(a, b, lightlike=False):
    """ "timelike", "spacelike", "lightlike" or "undecided": the kind of the separation of two
    events, decided on its interval's range (A13.3).

    lightlike: the scene states the pair joined by a flash, as light's own path is; a range
    holding zero is then lightlike (A13.1). Otherwise such a range is undecided."""
    s2 = interval(a, b)
    if s2.upper < 0.0:  # A13.3: surely below zero
        return "timelike"
    if s2.lower > 0.0:  # A13.3: surely above zero
        return "spacelike"
    return "lightlike" if lightlike else "undecided"  # A13.3, A13.1


def proper_time_between(a, b, c=C):
    """The proper time a clock moving steadily from event a to event b counts, √(-s^2)/c."""
    s2 = interval(a, b)
    if s2.upper >= 0.0:
        raise ValueError("no clock joins two events whose separation may be spacelike or light")
    return sqrt(-s2) / c
