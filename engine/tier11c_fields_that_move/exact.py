"""Exact rational numbers, a ratio of two integers, for a state that must not round (A11.82).

The closed box holds its carriers' velocity exactly, so that the one rounding of each step is
the float kick the grid takes, and the rounding's bound can be proven from that float alone.
Every float is a ratio of integers (float.as_integer_ratio), and Python's integers are exact,
so sums, products and quotients of such ratios are exact; the ratio's float is the nearest
float, int / int being correctly rounded.
"""

import math


class Exact:
    """n / d with integers n and d > 0 in lowest terms."""

    __slots__ = ("num", "den")

    def __init__(self, num, den=1):
        if den == 0:
            raise ZeroDivisionError("an exact ratio needs a denominator other than zero")
        if den < 0:
            num, den = -num, -den
        common = math.gcd(num, den)
        self.num, self.den = num // common, den // common

    @classmethod
    def of(cls, x):
        """x as an exact ratio: an Exact, an int, or a finite float, exactly."""
        if isinstance(x, Exact):
            return x
        if isinstance(x, int):
            return cls(x)
        if isinstance(x, float) and math.isfinite(x):
            return cls(*x.as_integer_ratio())
        raise TypeError(f"an exact ratio is made from an int or a finite float, not {x!r}")

    def __add__(self, other):
        other = Exact.of(other)
        return Exact(self.num * other.den + other.num * self.den, self.den * other.den)

    __radd__ = __add__

    def __neg__(self):
        return Exact(-self.num, self.den)

    def __sub__(self, other):
        return self + (-Exact.of(other))

    def __rsub__(self, other):
        return Exact.of(other) - self

    def __mul__(self, other):
        other = Exact.of(other)
        return Exact(self.num * other.num, self.den * other.den)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = Exact.of(other)
        return Exact(self.num * other.den, self.den * other.num)

    def __rtruediv__(self, other):
        return Exact.of(other) / self

    def __pow__(self, power):
        if not (isinstance(power, int) and power >= 0):
            raise ValueError(f"an exact ratio is raised to a whole power, not {power!r}")
        return Exact(self.num**power, self.den**power)

    def __abs__(self):
        return Exact(abs(self.num), self.den)

    def _compare(self, other):
        other = Exact.of(other)
        return self.num * other.den - other.num * self.den

    def __lt__(self, other):
        return self._compare(other) < 0

    def __le__(self, other):
        return self._compare(other) <= 0

    def __gt__(self, other):
        return self._compare(other) > 0

    def __ge__(self, other):
        return self._compare(other) >= 0

    def __eq__(self, other):
        return isinstance(other, (Exact, int, float)) and self._compare(other) == 0

    def __hash__(self):
        return hash((self.num, self.den))

    def __float__(self):
        return self.num / self.den  # the nearest float: int / int is correctly rounded

    def __repr__(self):
        return f"Exact({self.num}, {self.den})"
