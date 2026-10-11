"""The metric of space: how far apart two places are, chosen per scene (A1.3).

Distance is a property of space itself, and a scene chooses it. Three metrics
are offered, each a norm of the displacement d between two places:

- euclidean: |d| = sqrt(d . d), Pythagoras. The default, and the only one in
  which a rotation keeps every distance, so the only one in which the laws of
  motion look the same in every direction.
- manhattan (taxicab): |d| = sum of |d_i|, the distance walked along a grid.
- chebyshev: |d| = the largest |d_i|, a king's moves on a chessboard.

Everything else stays as it is when the metric changes: vectors still add and
scale axis by axis, and the dot product, from which kinetic energy and work are
made, is still the Euclidean one. A metric that is not Euclidean has no dot
product of its own, so a scene that chooses one runs physics whose parts no
longer fit together, and the conservation laws that depend on the fit fail.
That failure is what a scene with another metric shows: the simulation flags
which laws break (see Tier 5's laws).

Each length is worked in the engine's arithmetic, every rounding counted. A
length that a dual number's slope must pass through (a force from a potential)
uses the root and the largest component the caller hands it, so the same metric
serves plain quantities and the slopes Tier 5 differentiates.
"""

from engine.tier0_kinematics_scalar.quantity import IndeterminateError, _make, _up, sqrt
from engine.tier1_vectors.vector import Vector


def largest(values):
    """The largest of several quantities. One that is surely the largest (its
    range lies wholly above every other's) is returned as it is, slope and all.
    Where the ranges leave the largest undecided, plain quantities give the range
    that holds every candidate's top; a quantity carrying a slope has none to give
    there, and that is refused (A1.3)."""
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


class Metric:
    """A norm of displacements: the length of a vector, and the distance between
    two places (A1.3)."""

    __slots__ = ("name", "description")

    def __init__(self, name, description):
        self.name, self.description = name, description

    def length(self, v, root=None):
        """The vector's length by this metric (A1.3). `root` is the square root to
        use, for a Euclidean length whose slope must be carried; plain sqrt otherwise."""
        if not isinstance(v, Vector):
            raise TypeError(f"a length is measured of a vector, not {v!r}")
        if self.name == "euclidean":
            return v.magnitude() if root is None else root(v.dot(v))
        if self.name == "manhattan":
            total = abs(v[0])
            for component in v.components[1:]:
                total = total + abs(component)
            return total
        if self.name == "chebyshev":
            return largest(abs(component) for component in v)
        raise ValueError(f"no metric {self.name!r}")

    def distance(self, a, b, root=None):
        """How far apart the places a and b are: the length of a - b."""
        return self.length(a - b, root)

    def direction(self, v, root=None):
        """v scaled to length one by this metric: the unit of direction a force
        given as a cause points along (Tier 5's force formulation)."""
        return v * (1.0 / self.length(v, root))

    def __repr__(self):
        return f"Metric({self.name!r})"


EUCLIDEAN = Metric("euclidean", "Pythagoras: the square root of the sum of the squares")
MANHATTAN = Metric("manhattan", "taxicab: the sum of the components' sizes")
CHEBYSHEV = Metric("chebyshev", "the largest component's size")
METRICS = {metric.name: metric for metric in (EUCLIDEAN, MANHATTAN, CHEBYSHEV)}

__all__ = ["Metric", "METRICS", "EUCLIDEAN", "MANHATTAN", "CHEBYSHEV", "largest", "sqrt"]
