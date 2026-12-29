"""Closed intervals of reals as pairs of floats, and the range of a symbolic expression over a box.

An interval [lo, hi] holds every real x with lo <= x <= hi. Each operation below returns an interval that holds the
exact result for every choice of operands in the operand intervals (the inclusion property).

Proofs:

1. IEEE 754 binary64 rounds + - * / and sqrt correctly to the nearest float. The exact result therefore lies within
   half a step of the computed float, and one step down (math.nextafter toward -inf) and one step up enclose it.
2. Monotone parts. x + y is increasing in both; x - y increasing in x, decreasing in y: the ends of the sum are the
   sums of the ends. x y is bilinear: on a box its extremes are at the corners, so the least and greatest of the four
   corner products bound it. 1/y is monotone on an interval that excludes 0. sqrt is increasing on [0, inf).
3. Integer powers. x^n for even n is decreasing on (-inf, 0] and increasing on [0, inf): an interval holding 0 has
   the least value 0. For odd n, x^n is increasing. The ends are rounded outward by n - 1 steps of rule 1 (each
   multiplication one step).
4. sin and cos. The platform's libm is not correctly rounded; its error is below one unit in the last place for
   arguments below 2^20 (Apple libm and glibc document < 1 ulp). The value of a point argument is therefore widened
   by four steps each way; an interval argument of width w adds the bound |f(x) - f(y)| <= |x - y| (|f'| <= 1).
   The run refuses an argument above 2^20 in size (`IntervalError`).

These make `expression_range` correct by structural induction on the expression tree of mathematics.symbolic: each
node's interval holds the node's exact value for every point of the box.
"""

TIER = (15, "b")  # the tier that introduced this module: curvature enclosed at a point of a metric

import math

from mathematics.analysis import symbolic as S

_DOWN, _UP = -math.inf, math.inf
TRIG_LIMIT = 2.0 ** 20  # rule 4: the libm bound holds below this argument
TRIG_STEPS = 4  # rule 4: steps of widening around libm's sin and cos


class IntervalError(ArithmeticError):
    """An operation whose result has no enclosure: a divisor whose range holds 0, a root of a range below 0."""


def _lo(x):
    return math.nextafter(x, _DOWN)


def _hi(x):
    return math.nextafter(x, _UP)


class Interval:
    """[lo, hi] with lo <= hi, both floats."""

    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        hi = lo if hi is None else hi
        if not lo <= hi:
            raise IntervalError(f"an interval needs lo <= hi, got [{lo!r}, {hi!r}]")
        self.lo, self.hi = float(lo), float(hi)

    @staticmethod
    def exact(r):
        """The interval of an exact rational (p, q): the point where the float holds it, else one step each way."""
        p, q = r
        v = p / q
        if v.as_integer_ratio() == (p, q):
            return Interval(v, v)
        return Interval(_lo(v), _hi(v))

    def __repr__(self):
        return f"[{self.lo!r}, {self.hi!r}]"

    @property
    def mid(self):
        return 0.5 * (self.lo + self.hi)

    @property
    def width(self):
        return self.hi - self.lo

    def contains(self, x):
        return self.lo <= x <= self.hi

    def __add__(self, o):
        o = _as(o)
        return Interval(_lo(self.lo + o.lo), _hi(self.hi + o.hi))

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, o):
        o = _as(o)
        return Interval(_lo(self.lo - o.hi), _hi(self.hi - o.lo))

    def __rsub__(self, o):
        return _as(o) - self

    def __mul__(self, o):
        o = _as(o)
        c = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Interval(_lo(min(c)), _hi(max(c)))

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = _as(o)
        if o.lo <= 0.0 <= o.hi:
            raise IntervalError("a divisor whose range holds 0")
        c = (self.lo / o.lo, self.lo / o.hi, self.hi / o.lo, self.hi / o.hi)
        return Interval(_lo(min(c)), _hi(max(c)))

    def __rtruediv__(self, o):
        return _as(o) / self

    def sqrt(self):
        if self.lo < 0.0:
            raise IntervalError("a square root of a range below 0")
        return Interval(max(0.0, _lo(math.sqrt(self.lo))), _hi(math.sqrt(self.hi)))

    def ipow(self, n):
        """self^n for an integer n (rule 3)."""
        if n < 0:
            return Interval(1.0) / self.ipow(-n)
        if n == 0:
            return Interval(1.0)
        out = self
        for _ in range(n - 1):
            out = out * self
        if n % 2 == 0 and self.lo <= 0.0 <= self.hi:
            out = Interval(0.0, out.hi)
        elif n % 2 == 0:
            out = Interval(max(0.0, out.lo), out.hi)
        return out

    def trig(self, name):
        if max(abs(self.lo), abs(self.hi)) > TRIG_LIMIT:
            raise IntervalError(f"{name} of an argument above 2^20: the libm bound of rule 4 does not hold")
        f = getattr(math, name)
        a, b = f(self.lo), f(self.hi)
        lo, hi = min(a, b), max(a, b)
        spread = self.hi - self.lo  # |f(x) - f(y)| <= |x - y|
        mid = f(self.mid)
        lo, hi = min(lo, mid - spread), max(hi, mid + spread)
        for _ in range(TRIG_STEPS):
            lo, hi = _lo(lo), _hi(hi)
        return Interval(max(lo, -1.0), min(hi, 1.0))


def _as(x):
    return x if isinstance(x, Interval) else Interval(float(x))


def expression_range(e, box):
    """An interval holding the value of the symbolic expression e at every point of the box {name: Interval}."""
    total = Interval(0.0)
    for coef, mono in e[1]:
        term = Interval.exact(coef)
        for base, exponent in mono:
            term = term * _power(_base_range(base, box), exponent)
        total = total + term
    return total


def _power(x, exponent):
    p, q = exponent
    if q == 1:
        return x.ipow(p)
    if q == 2:
        return x.sqrt().ipow(p)
    raise IntervalError(f"an exponent {p}/{q}: the range holds integer and half-integer powers")


def _base_range(base, box):
    if base[0] == "var":
        found = box[base[1]]
        return found if isinstance(found, Interval) else Interval(float(found))
    if base[0] == "sum":
        return expression_range(base, box)
    return expression_range(base[2], box).trig(base[1])
