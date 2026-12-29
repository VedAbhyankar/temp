"""The two arithmetics a gas runs in: proven ranges, and binary64 past the horizon of proof.

RANGES carries every number as a Tier 0 Quantity and every vector as a Tier 1 Vector:
each decision (do two discs meet, which comes first) is taken only where the ranges
decide it, and is "undecided" otherwise (A12.4). BINARY64 carries plain binary64 numbers
in SI units and vectors of them (Floats): each decision is taken on the nominal values,
at some fifty times the speed, and nothing is proven of a disc's place (A12.27).
The gas's code is written once, in vector notation, for both.

Derivation: docs/notes/tier_notes/tier12.md, "Two arithmetics, and where proof ends".
"""

TIER = (12, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import SECOND, Quantity
from mathematics.core.quantity import sqrt as quantity_sqrt
from mathematics.geometry.vector import Vector


class Floats(tuple):
    """A vector of binary64 numbers in SI units: the gas's state past its horizon (A12.27).

    It adds, subtracts and scales axis by axis and takes dot products, as Tier 1's Vector
    does, with no dimension and no range carried."""

    __slots__ = ()

    def __new__(cls, components):
        return tuple.__new__(cls, components)

    @property
    def components(self):
        return tuple(self)

    def __add__(self, other):
        return tuple.__new__(Floats, [a + b for a, b in zip(self, other)])

    def __sub__(self, other):
        return tuple.__new__(Floats, [a - b for a, b in zip(self, other)])

    def __neg__(self):
        return tuple.__new__(Floats, [-a for a in self])

    def __mul__(self, scale):
        return tuple.__new__(Floats, [a * scale for a in self])

    __rmul__ = __mul__

    def dot(self, other):
        """Σ a_i b_i."""
        total = 0.0
        for a, b in zip(self, other):
            total += a * b
        return total

    @property
    def axes(self):
        return len(self)

    def __repr__(self):
        return f"Floats{tuple(self)}"


class Ranges:
    """Proven arithmetic: Tier 0's Quantity and Tier 1's Vector (A12.4)."""

    name = "ranges"
    proven = True

    @staticmethod
    def negative(q):
        """True if q is surely below zero, False if surely at or above it, None if undecided."""
        if q.upper < 0.0:
            return True
        return False if q.lower >= 0.0 else None

    @staticmethod
    def positive(q):
        """True if q is surely above zero, False if surely at or below it, None if undecided."""
        if q.lower > 0.0:
            return True
        return False if q.upper <= 0.0 else None

    sqrt = staticmethod(quantity_sqrt)

    @staticmethod
    def value(q):
        """The nominal value, a plain number."""
        return q.value

    @staticmethod
    def vector(v):
        """A Tier 1 Vector of quantities, as given."""
        return v

    @staticmethod
    def number(q):
        """A quantity, as given."""
        return q

    @staticmethod
    def time(seconds):
        """A moment given as a plain number of seconds, exact."""
        return Quantity(seconds, SECOND)

    @staticmethod
    def radius(v):
        """The largest radius of a vector's components."""
        return max(c.radius for c in v.components)

    @staticmethod
    def nominal(v):
        """The vector of its nominal values, its ranges dropped."""
        return v.nominal()


class Binary64:
    """Binary64 arithmetic on nominal values, every decision taken nominally (A12.27)."""

    name = "binary64"
    proven = False

    @staticmethod
    def negative(x):
        return x < 0.0

    @staticmethod
    def positive(x):
        return x > 0.0

    sqrt = staticmethod(math.sqrt)

    @staticmethod
    def value(x):
        return x

    @staticmethod
    def vector(v):
        """Floats of a Tier 1 Vector's nominal values, or a Floats as given."""
        if isinstance(v, Vector):
            return Floats([c.value for c in v.components])
        return v

    @staticmethod
    def number(q):
        """The nominal value of a quantity, or a plain number as given."""
        return q.value if isinstance(q, Quantity) else q

    @staticmethod
    def time(seconds):
        return seconds

    @staticmethod
    def radius(v):
        return 0.0

    @staticmethod
    def nominal(v):
        return v


RANGES = Ranges()
BINARY64 = Binary64()
ARITHMETICS = {"ranges": RANGES, "binary64": BINARY64}
