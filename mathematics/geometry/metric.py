"""The metric of space: how far apart two places are, chosen per scene (A1.3).

- euclidean: |d| = sqrt(d . d), Pythagoras; the default, and unchanged by a rotation.
- manhattan (taxicab): |d| = the sum of the |d_i|, a walk along a grid.
- chebyshev: |d| = the largest |d_i|, a king's moves on a chessboard.

The dot product stays Euclidean, so a scene with another metric breaks laws, and
Tier 5's scene flags which. A metric measures space within one frame, at one moment of
that frame (A1.3); the interval between two events, the same in every frame, is Tier 13b's
Minkowski product, whose square may be negative or zero and so is no norm.

Derivation: docs/notes/tier_notes/tier1.md, re-opening 3, and docs/notes/tier_notes/tier5.md.
"""

TIER = (1, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import IndeterminateError, Quantity, _make, _up, sqrt
from mathematics.geometry.vector import Vector, _nonnegative, _square


def largest(values):
    """The largest of several quantities.

    One surely the largest, its range wholly above every other's, is returned as it is,
    slope and all. Where the largest is undecided, plain quantities give the range that
    holds every candidate's top, and quantities carrying a slope are refused (A1.3).
    """
    values = list(values)
    for candidate in values:
        if all(candidate is other or candidate.lower > other.upper for other in values):
            return candidate
    if any(hasattr(value, "slope") for value in values):
        raise IndeterminateError(
            "the largest component is undecided, and the metric has no slope there"
        )
    low, high = max(v.lower for v in values), max(v.upper for v in values)
    middle = 0.5 * low + 0.5 * high
    return _make(middle, values[0].dimension, _up(max(high - middle, middle - low)))


def _cut(length):
    """A plain quantity's length cut at zero (A1.3); one carrying a slope passes unchanged."""
    return _nonnegative(length) if type(length) is Quantity else length


def _within_unit(q):
    """A component of a unit vector, its range cut to [-1, 1] (A1.3).

    For each of the three norms |u_i| <= |u| = 1 (audit section 4.4): Euclid's, since
    u_i^2 <= sum u_j^2; the Manhattan, since |u_i| <= sum |u_j|; the Chebyshev, since
    |u_i| <= max |u_j|. The intersection of an enclosure with [-1, 1] is an enclosure, so
    it holds the exact component; one that misses [-1, 1] altogether cannot, and is a bug.
    A quantity carrying a slope passes unchanged.
    """
    if type(q) is not Quantity:
        return q
    low, high = max(q.lower, -1.0), min(q.upper, 1.0)
    if low > high:  # A1.3: the enclosure of a unit vector's part cannot miss [-1, 1]
        raise ValueError(f"{q!r} misses [-1, 1], where a unit vector's component lies (A1.3)")
    return Quantity.from_ends(min(max(q.value, low), high), low, high, q.dimension)


def _corner(v, s, dimension):
    """f(v, s) = v / sqrt(v^2 + s) from the exact floats v and s: an enclosure (A0.8, A1.28).

    The square, the sum, the root and the quotient are each a quantity's outward-rounded
    operation, so the result holds the exact value.
    """
    x = Quantity(v, dimension)
    return x / sqrt(x * x + Quantity(s, dimension * dimension))


def _euclidean_direction(v):
    """The Euclidean unit vector's components, each at its exact hull (A1.3, audit section 4.4).

    Write u_i = f(v_i, s) = v_i / sqrt(v_i^2 + s), s = sum over j != i of v_j^2 >= 0. Then
    df/dv_i = s / (v_i^2 + s)^(3/2) >= 0 and df/ds = -v_i / (2 (v_i^2 + s)^(3/2)), which has
    the sign of -v_i. Over the box v_i in [p, q], s in [s0, s1] the least value is f(p, s1) for
    p >= 0 and f(p, s0) for p < 0; the largest is f(q, s0) for q >= 0 and f(q, s1) for q < 0.
    Each corner is an enclosure, and its lower (least) or upper (largest) end bounds the hull.
    """
    parts = []
    for i, c in enumerate(v.components):
        others = None
        for j, other in enumerate(v.components):
            if j != i:
                square = _square(other)
                others = square if others is None else others + square
        if others is None:  # one axis: s = 0 exactly
            others = Quantity(0.0, c.dimension * c.dimension)
        s0, s1 = max(others.lower, 0.0), others.upper
        p, q = c.lower, c.upper
        if p <= 0.0 <= q and s0 == 0.0:  # A1.28: the box holds the zero vector
            raise IndeterminateError(
                "a direction needs a vector surely away from zero, and the range of "
                f"{v!r} holds it (A1.28)"
            )
        low = _corner(p, s1 if p >= 0.0 else s0, c.dimension).lower
        high = _corner(q, s0 if q >= 0.0 else s1, c.dimension).upper
        nominal = c.value / math.sqrt(sum(x.value * x.value for x in v.components))
        parts.append(
            _within_unit(Quantity.from_ends(min(max(nominal, low), high), low, high))
        )
    return type(v)(*parts)


class Metric:
    """A norm of displacements: a vector's length, and the distance between two places (A1.3)."""

    __slots__ = ("name", "description")

    def __init__(self, name, description):
        self.name, self.description = name, description

    def length(self, v, root=None):
        """The vector's length by this metric (A1.3).

        root: the square root to use for a Euclidean length whose slope Tier 5 carries
        through it, as a force from a potential does; sqrt when it is None.
        """
        if not isinstance(v, Vector):
            raise TypeError(f"a length is measured of a vector, not {v!r}")
        if self.name == "euclidean":
            return v.magnitude() if root is None else root(v.dot(v))
        if self.name == "manhattan":
            total = abs(v[0])
            for component in v.components[1:]:
                total = total + abs(component)
            return _cut(total)
        if self.name == "chebyshev":
            return _cut(largest(abs(component) for component in v))
        raise ValueError(f"no metric {self.name!r}")

    def distance(self, a, b, root=None):
        """How far apart the places a and b are: the length of a - b."""
        return self.length(a - b, root)

    def direction(self, v, root=None):
        """v scaled to length one by this metric.

        It is the direction a force given as a cause points along (Tier 5's force formulation).
        """
        if (
            self.name == "euclidean"
            and root is None
            and all(type(c) is Quantity for c in v.components)
        ):
            return _euclidean_direction(v)  # A1.28: refused where the range holds zero
        return (v * (1.0 / self.length(v, root))).map(_within_unit)

    def __repr__(self):
        return f"Metric({self.name!r})"


EUCLIDEAN = Metric("euclidean", "Pythagoras: the square root of the sum of the squares")
MANHATTAN = Metric("manhattan", "taxicab: the sum of the components' sizes")
CHEBYSHEV = Metric("chebyshev", "the largest component's size")
METRICS = {metric.name: metric for metric in (EUCLIDEAN, MANHATTAN, CHEBYSHEV)}

__all__ = ["Metric", "METRICS", "EUCLIDEAN", "MANHATTAN", "CHEBYSHEV", "largest", "sqrt"]
