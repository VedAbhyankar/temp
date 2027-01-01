"""Quantities: numbers that carry their dimension and their error range.

A Quantity is a binary64 value in SI units, its dimension and a radius. The exact
value it stands for lies within value ± radius. The module holds the dimensions, the
arithmetic that counts every rounding, and the ways a number is made: decimal() and
quoted() from text, between() from two others.

Derivation: docs/notes/tier_notes/tier0.md, "Quantities: units and error ranges".
"""

TIER = (0, "")  # the tier that introduced this module

import math

from mathematics.core.enforcement import UNDECIDED, DimensionError, IndeterminateError, decide

__all__ = [
    "DIMENSIONLESS",
    "METRE",
    "SECOND",
    "METRE_PER_SECOND",
    "METRE_PER_SECOND_SQUARED",
    "UNIT_ROUNDOFF",
    "Dimension",
    "Quantity",
    "DimensionError",
    "IndeterminateError",
    "agrees",
    "between",
    "decimal",
    "quoted",
    "require",
    "sqrt",
    "written_range",
    "rounded_up",
    "nominally_below",
]

# --- the arithmetic every bound below is proven for (A0.7) -------------------

UNIT_ROUNDOFF = 2.0**-53  # half the gap between 1.0 and the next binary64 number

def _arithmetic_is_binary64():
    """Whether the arithmetic is IEEE 754 binary64, rounding to nearest, ties to even, with
    gradual underflow (A0.7).

    Proof (A0.7): under gradual underflow 2^-1023 is a subnormal number, representable, so
    2^-1022 * 0.5 is exactly 2^-1023. Flush-to-zero replaces a subnormal result by zero and
    fails the first clause of the underflow checks; denormals-are-zero replaces a subnormal
    operand by zero, so 2^-1023 * 2.0 gives 0 and the second clause fails; math.ulp(0.0), the
    gap above zero, is 2^-1074 only when the subnormals exist. The check runs once, at import:
    a C extension loaded later (Phase R's numpy and its kin) may set the mode bits, so Phase R
    repeats it after its imports.

    The operands are names: CPython folds an operation on literals when it
    compiles the module, possibly in another process, so `2.0**-1022 * 0.5 == 2.0**-1023` would
    compare two stored constants and test nothing at import. The expected subnormals are
    compared by their hexadecimal text, which no mode bit can make equal to a flushed zero."""
    one, two, half, u = 1.0, 2.0, 0.5, UNIT_ROUNDOFF
    big = 2.0**53  # exact, a normal number
    normal = 2.0**-1022  # the least normal number, exact
    subnormal = normal * half  # computed at import: flush-to-zero gives 0
    return (
        one + u == one  # a tie rounds to even, down here
        and (one + two * u) + u == one + 4.0 * u  # and up here
        and big + one == big  # 53 significant bits
        and big * half + one > big * half
        and normal * two - 1.5 * normal == subnormal  # a subnormal difference is kept
        and subnormal.hex() == "0x0.8000000000000p-1022"  # A0.7: a subnormal result is kept
        and subnormal * two == normal  # A0.7: a subnormal operand is read (denormals-are-zero: 0)
        and math.ulp(0.0).hex() == "0x0.0000000000001p-1022"  # A0.7: the gap above zero is 2^-1074
    )


if not _arithmetic_is_binary64():  # A0.7
    raise ArithmeticError(
        "the engine's error bounds need IEEE 754 binary64, rounding to nearest, ties to even, "
        "with gradual underflow (A0.7)"
    )

_GROWTH = 1.0 + 2.0**-50  # the relative rounding of a radius formula of up to seven operations
_SHRINK = 1.0 - 2.0**-50  # the same margin, for a lower bound
_TINY = 2.0**-1072  # the rounding of a radius formula's terms below the normal range
_SMALLEST = math.ulp(0.0)  # 2**-1074, the smallest positive binary64 number
_SPLITTER = 134217729.0  # 2**27 + 1, the splitting constant for 53-bit significands (Dekker 1971, §6)
_SAFE_LOW, _SAFE_HIGH = 2.0**-450, 2.0**450  # operands for which Dekker's product is exact


# --- dimensions -----------------------------------------------------------------


_TEXTS = {}  # exponents -> the written dimension (Dimension.__str__)


class Dimension:
    """A product of powers of the base dimensions length, time, mass, temperature and current.

    It prints as its SI unit: m, s, kg, m/s, kg m/s^2, kg m^2/s^2 K, s A, 1. Mass joined
    when Tier 2 opened, temperature, in kelvins, when Tier 12 did, and current, in
    amperes, when Tier 11 did: each a re-opening of Tier 0 (A0.41, A0.42). A value is held
    in the SI unit of its dimension and in no other unit (A0.6)."""

    __slots__ = ("length", "time", "mass", "temperature", "current", "_exps", "_hash", "_mul", "_div")

    def __new__(cls, length=0, time=0, *, mass=0, temperature=0, current=0):
        key = (length, time, mass, temperature, current)
        found = _DIMENSIONS.get(key)
        if found is not None and cls is Dimension:
            return found
        for exponent in key:
            if type(exponent) is not int:
                raise TypeError(f"dimension exponents are whole numbers, not {exponent!r}")
        self = object.__new__(cls)
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "time", time)
        object.__setattr__(self, "mass", mass)
        object.__setattr__(self, "temperature", temperature)  # A0.42: kelvins, a base dimension
        object.__setattr__(self, "current", current)  # A0.41: amperes, a base dimension
        object.__setattr__(self, "_exps", key)
        object.__setattr__(self, "_hash", hash(key))
        object.__setattr__(self, "_mul", {})
        object.__setattr__(self, "_div", {})
        if cls is Dimension:
            _DIMENSIONS[key] = self
        return self

    def __init__(self, length=0, time=0, *, mass=0, temperature=0, current=0):
        # A0.41: amperes, A0.42: kelvins — interned and validated in Dimension.__new__.
        pass

    def __setattr__(self, name, value):
        raise AttributeError("a Dimension cannot be changed once made")

    def __copy__(self):
        return self  # it never changes, so a copy is itself

    def __deepcopy__(self, memo):
        return self

    def _exponents(self):
        """(length, time, mass, temperature, current): the powers of the base dimensions."""
        return self._exps

    def __reduce__(self):
        return _dimension, self._exps

    def __mul__(self, other):
        if type(other) is Dimension:
            found = self._mul.get(other)
            if found is None:
                a, b = self._exps, other._exps
                found = self._mul[other] = _dimension(
                    a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3], a[4] + b[4]
                )
            return found
        return Quantity(other, self) if _is_number(other) else NotImplemented

    def __rmul__(self, other):
        return Quantity(other, self) if _is_number(other) else NotImplemented

    def __truediv__(self, other):
        if type(other) is Dimension:
            found = self._div.get(other)
            if found is None:
                a, b = self._exps, other._exps
                found = self._div[other] = _dimension(
                    a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3], a[4] - b[4]
                )
            return found
        if isinstance(other, Quantity):
            return (1 / other) * self  # A0.5: a unit over a quantity is the unit times its reciprocal
        return NotImplemented

    def __rtruediv__(self, other):
        return (
            Quantity(other, _dimension(*(-a for a in self._exps)))
            if _is_number(other)
            else NotImplemented
        )

    def __pow__(self, exponent):
        if isinstance(exponent, bool) or not isinstance(exponent, int):
            return NotImplemented
        a = self._exps
        return _dimension(
            a[0] * exponent, a[1] * exponent, a[2] * exponent, a[3] * exponent, a[4] * exponent
        )

    def raised(self, p, q):
        """This dimension to the power p/q, q > 0 (DimensionError where an exponent is not whole)."""
        exponents = [a * p for a in self._exps]
        if any(a % q for a in exponents):
            raise DimensionError(f"a quantity in {self} to the power {p}/{q} has no unit")
        return _dimension(*(a // q for a in exponents))

    def root(self):
        """The dimension whose square this is (DimensionError where none is)."""
        if any(a % 2 for a in self._exps):
            raise DimensionError(f"{self} has no square root among dimensions")
        return _dimension(*(a // 2 for a in self._exps))

    def __eq__(self, other):
        if self is other:
            return True
        if type(other) is Dimension:
            return self._exps == other._exps
        return False

    def __hash__(self):
        return self._hash

    def __str__(self):
        exponents = self._exps
        text = _TEXTS.get(exponents)  # a Dimension never changes: its text is made once
        if text is None:
            text = _TEXTS[exponents] = self._text()
        return text

    def _text(self):
        units = (
            ("kg", self.mass),
            ("m", self.length),
            ("s", self.time),
            ("A", self.current),
            ("K", self.temperature),
        )
        above = [_power(symbol, exponent) for symbol, exponent in units]
        below = [_power(symbol, -exponent) for symbol, exponent in units]
        top = " ".join(p for p in above if p) or "1"
        bottom = " ".join(p for p in below if p)
        return f"{top}/{bottom}" if bottom else top

    def __repr__(self):
        more = f", mass={self.mass}" if self.mass else ""
        more += f", temperature={self.temperature}" if self.temperature else ""
        more += f", current={self.current}" if self.current else ""
        return f"Dimension(length={self.length}, time={self.time}{more})"


def _power(symbol, exponent):
    """A unit raised to a positive power, "m^2"; the empty string for any other power."""
    if exponent <= 0:
        return ""
    return symbol if exponent == 1 else f"{symbol}^{exponent}"


_DIMENSIONS = {}  # (length, time, mass, temperature, current) -> the one Dimension made


def _dimension(length, time, mass=0, temperature=0, current=0):
    """The one Dimension with these exponents, made once and shared by every product."""
    key = (length, time, mass, temperature, current)
    found = _DIMENSIONS.get(key)
    if found is None:
        found = _DIMENSIONS[key] = Dimension(
            length, time, mass=mass, temperature=temperature, current=current
        )
    return found


DIMENSIONLESS = _dimension(0, 0)
METRE = _dimension(1, 0)  # the SI unit of length, and the dimension it measures
SECOND = _dimension(0, 1)  # the SI unit of time, and the dimension it measures
METRE_PER_SECOND = METRE / SECOND  # velocity
METRE_PER_SECOND_SQUARED = METRE / SECOND**2  # acceleration


# --- exact rounding errors and upward-rounded radii --------------------------------


def _two_sum(a, b):
    """s = fl(a + b) and the exact error e, with s + e == a + b (Knuth)."""
    s = a + b
    t = s - a
    return s, (a - (s - t)) + (b - t)


def _two_product(a, b):
    """p = fl(a * b) and its exact error e, with p + e == a * b (Dekker).

    e is None for an operand outside 2**-450 to 2**450, where the split may overflow or
    the error underflow."""
    p = a * b
    if a == 0.0 or b == 0.0:
        return p, 0.0
    if not (_SAFE_LOW < abs(a) < _SAFE_HIGH and _SAFE_LOW < abs(b) < _SAFE_HIGH):
        return p, None
    c = _SPLITTER * a
    a_high = c - (c - a)
    a_low = a - a_high
    c = _SPLITTER * b
    b_high = c - (c - b)
    b_low = b - b_high
    return p, ((a_high * b_high - p) + a_high * b_low + a_low * b_high) + a_low * b_low


def _half_ulp(x):
    """A bound on the rounding error of a result x rounded to nearest.

        max(ulp(x) / 2, 2**-1074)

    The floor holds where x is subnormal and half an ulp would round to zero (A0.8)."""
    if not _OUTWARD[0]:  # A0.8 bent: the rounding error is not counted
        return 0.0
    return max(0.5 * math.ulp(x), _SMALLEST)


_OUTWARD = [True]  # A0.8: every end is rounded outward; a universe that bends A0.8 turns it off


def _out(x, toward):
    """The float next to x toward `toward`, outward rounding's one step (A0.8); x itself where a universe
    has bent A0.8 so that its ranges are not rounded outward."""
    return math.nextafter(x, toward) if _OUTWARD[0] else x


class outward_rounding:
    """Run with A0.8 as the universe has it: `on` rounds every range's ends outward, as ours does; off
    leaves each end where the arithmetic put it, so a range may miss the exact value."""

    def __init__(self, on):
        self.on = bool(on)

    def __enter__(self):
        self.previous = _OUTWARD[0]
        _OUTWARD[0] = self.on

    def __exit__(self, *exc):
        _OUTWARD[0] = self.previous
        return False


def _up(radius):
    """An upper bound on a nonnegative radius formula's exact value, from its rounded result.

    Zero stays zero: a radius formula gives zero only when every term is zero (A0.8)."""
    if radius == 0.0 or not _OUTWARD[0]:  # A0.8 bent: the radius is not grown to hold the rounding
        return radius
    return _out(radius * _GROWTH + _TINY, math.inf)


def _down(positive):
    """A lower bound on the exact value of a positive result rounded once or twice."""
    if not _OUTWARD[0]:  # A0.8 bent
        return positive
    return _out(positive * _SHRINK, 0.0)


def _float_up(n):
    """The least float at or above the nonnegative integer n (A0.10, A0.8).

    int to float rounds to nearest: when the float lies below n, n lies between it and the next
    float up, and the next float up holds n. An integer beyond binary64 is refused (A0.2)."""
    try:
        rounded = float(n)
    except OverflowError:
        raise OverflowError(f"{n} is beyond binary64's largest number (A0.2)") from None
    return _out(rounded, math.inf) if int(rounded) < n else rounded


def _sum_up(a, b):
    """A float at or above the exact sum of the nonnegative floats a and b (A0.8): TwoSum gives
    s + e = a + b exactly, and s is the sum when e <= 0, the float above s otherwise."""
    s, e = _two_sum(a, b)
    return _out(s, math.inf) if e > 0.0 else s


def _corner_low(p, e):
    """A lower bound on the exact product a*b, whose float product is p and exact error e (A0.8).

    p + e = a*b exactly, so p is a lower bound when e ≥ 0; otherwise, or where e is unavailable
    (outside 2**-450 to 2**450), the float below p is (the error of rounding to nearest is under
    one step)."""
    if e is None or e < 0.0:
        return _out(p, -math.inf)
    return p


def _corner_high(p, e):
    """An upper bound on the exact product a*b, the mirror of _corner_low (A0.8)."""
    if e is None or e > 0.0:
        return _out(p, math.inf)
    return p


def _is_number(value):
    """Whether value is a plain int or float; a bool counts as neither."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# --- quantities ---------------------------------------------------------------------


class Quantity:
    """A value in SI units, its dimension, and a proven range.

    The exact value lies within [lower, upper], and the nominal value is stored
    as well. A Quantity cannot be changed, compared with == or used as a truth value.
    A plain number joins its arithmetic as itself, exact and dimensionless.
    """

    __slots__ = ("value", "dimension", "lower", "upper")

    def __init__(self, value, dimension=DIMENSIONLESS, radius=0.0):
        if type(value) is float and radius == 0.0 and type(dimension) is Dimension:
            if value - value != 0.0:
                raise ValueError(
                    f"a quantity's value and radius must be finite, not {value!r} ± {radius!r} (A0.2)"
                )
            v = value + 0.0
            _set_val(self, v)
            _set_dim(self, dimension)
            _set_lo(self, v)
            _set_hi(self, v)
            return
        if not _is_number(value):
            raise TypeError(f"a quantity's value is a real number, not {value!r}")
        below = above = 0.0  # an integer binary64 cannot hold: how far the exact integer may lie
        if isinstance(value, int):
            # A0.10, A0.8: an integer binary64 holds exactly, 2**60 among them, is taken as it is;
            # one it does not, 2**53 + 1 among them, is a range holding it: the nominal value is
            # the nearest float f, and the integer lies on one side of f by the exact integer
            # difference, rounded up to a float, so the range reaches that far on that side only
            try:
                nearest = float(value)
            except OverflowError:
                raise OverflowError(f"{value} is beyond binary64's largest number (A0.2)") from None
            gap = int(nearest) - value
            if gap != 0:
                reach = _float_up(abs(gap))
                below, above = (reach, 0.0) if gap > 0 else (0.0, reach)
            value = nearest
        if not _is_number(radius):
            raise TypeError(f"a radius is a real number, not {radius!r}")
        if isinstance(radius, int):
            # A0.10, A0.8: an integer radius is rounded to the float at or above it, since int to
            # float rounds to nearest: when the float lies below the integer, the integer lies
            # between that float and the next one up, and the next one up holds it
            radius = _float_up(radius)
        if not isinstance(dimension, Dimension):
            raise TypeError(f"a quantity's dimension is a Dimension, not {dimension!r}")
        if not (math.isfinite(value) and math.isfinite(radius)):
            raise ValueError(
                "space and time hold no infinite or undefined values (assumption A0.2)"
            )
        if radius < 0.0:
            raise ValueError(f"a radius cannot be negative: {radius!r}")
        value = float(value)
        radius = float(radius)
        # A0.8: the ends value ∓ radius, rounded outward by the sign of TwoSum's exact error; the
        # radius grows on the side an inexact integer lies, by its gap to the float, rounded up
        reach_below, reach_above = _sum_up(radius, below), _sum_up(radius, above)
        s_lower, e_lower = _two_sum(value, -reach_below)
        lower = _out(s_lower, -math.inf) if e_lower < 0.0 else s_lower
        s_upper, e_upper = _two_sum(value, reach_above)
        upper = _out(s_upper, math.inf) if e_upper > 0.0 else s_upper
        if not (math.isfinite(lower) and math.isfinite(upper)):  # A0.2: an end past binary64
            raise OverflowError(
                f"the range {value!r} ± {radius!r} reaches beyond binary64: space and time hold "
                "no infinite values (A0.2)"
            )
        _set(self, value, dimension, lower, upper)

    @classmethod
    def from_ends(cls, value, lower, upper, dimension=DIMENSIONLESS):
        """A quantity from its nominal value and proven bounds.

        Checks that lower ≤ value ≤ upper (A0.8)."""
        if not _is_number(value):
            raise TypeError(f"a quantity's value is a real number, not {value!r}")
        if not _is_number(lower):
            raise TypeError(f"a lower bound is a real number, not {lower!r}")
        if not _is_number(upper):
            raise TypeError(f"an upper bound is a real number, not {upper!r}")
        if not isinstance(dimension, Dimension):
            raise TypeError(f"a quantity's dimension is a Dimension, not {dimension!r}")
        if not (math.isfinite(value) and math.isfinite(lower) and math.isfinite(upper)):
            raise ValueError(
                "space and time hold no infinite or undefined values (assumption A0.2)"
            )
        value, lower, upper = float(value), float(lower), float(upper)
        if not (lower <= value <= upper):  # A0.8
            raise ValueError(
                f"the nominal value {value} must lie in its range [{lower}, {upper}] (A0.8)"
            )
        quantity = object.__new__(cls)
        _set(quantity, value, dimension, lower, upper)
        return quantity

    def __setattr__(self, name, value):
        raise AttributeError("a Quantity cannot be changed once made")  # A0.12

    def __copy__(self):
        return self  # it never changes, so a copy is itself (A0.12)

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        # rebuilt from its value and both ends, bit for bit (A0.4)
        return (
            Quantity.from_ends,
            (self.value, self.lower, self.upper, self.dimension)
        )

    # bounds and radius

    @property
    def radius(self):
        """A number at or above max(value - lower, upper - value): the range's half-width (A0.8).

        Each difference is rounded up by its exact TwoSum error, so a difference that is
        exact, as every one below the normal range is, stays as it is. TwoSum is written out
        in place, since every product and quotient reads the radius twice."""
        value, lower, upper = self.value, self.lower, self.upper
        below = value - lower  # TwoSum(value, -lower), as in _two_sum
        t = below - value
        if (value - (below - t)) - (lower + t) > 0.0:  # A0.8: rounded down; one step up holds it
            below = _out(below, math.inf)
        above = upper - value  # TwoSum(upper, -value)
        t = above - upper
        if (upper - (above - t)) - (value + t) > 0.0:  # A0.8
            above = _out(above, math.inf)
        return below if below > above else above

    def widened_by(self, bound):
        """The same value with each end moved outward by `bound`: how a method declares its own error.

        bound: a quantity of the same dimension, such as Euler's 0.5*|a|*dt**2.
        The ends move by the bound's upper end, since a bound's range may reach below
        zero when forces balance within rounding. One surely below zero is refused (A0.16).

        Proof (A0.8): every exact x in [lower, upper] and every error e in [0, bound.upper]
        have x - e >= lower - bound.upper and x + e <= upper + bound.upper. TwoSum gives
        s + err = lower - bound.upper exactly; s is a lower bound when err >= 0, and the float
        below s otherwise (the error of rounding to nearest is under one step). The upper end
        is the mirror. The nominal value is unchanged, so it stays in the wider range."""
        _quantity_argument(bound, "widened_by")  # A0.10
        _same_dimension(self, bound, "widen")
        if bound.upper < 0.0:
            raise ValueError(f"an error bound cannot be negative (A0.16): {bound!r}")
        lower, e_lower = _two_sum(self.lower, -bound.upper)
        if e_lower < 0.0:  # A0.8: rounded up; one step down holds the exact difference
            lower = _out(lower, -math.inf)
        upper, e_upper = _two_sum(self.upper, bound.upper)
        if e_upper > 0.0:  # A0.8: rounded down; one step up holds the exact sum
            upper = _out(upper, math.inf)
        return _make_from_ends(self.value, self.dimension, lower, upper)

    # arithmetic

    def __add__(self, other, _nextafter=math.nextafter, _inf=math.inf, _ninf=-math.inf, _outward=_OUTWARD):
        if type(other) is not Quantity:
            other = _coerce(other)
            if other is None:
                return NotImplemented
        dim = self.dimension
        if dim is not other.dimension and dim != other.dimension:
            raise DimensionError(f"cannot add {self} and {other}: {dim} is not {other.dimension}")
        # A0.8: x + y lies in [la + lb, ua + ub]. Each end sum is rounded to nearest, s, with
        # TwoSum's exact error e (written out in place, as in _two_sum); |e| is at most half the
        # gap beside s, so s itself holds when e has the outward sign or is zero, and the next
        # number outward holds otherwise. The nominal value is the sum rounded once (A0.4).
        a = self.lower
        b = other.lower
        lower = a + b
        t = lower - a
        if (a - (lower - t)) + (b - t) < 0.0 and _outward[0]:
            lower = _nextafter(lower, _ninf)
        a = self.upper
        b = other.upper
        upper = a + b
        t = upper - a
        if (a - (upper - t)) + (b - t) > 0.0 and _outward[0]:
            upper = _nextafter(upper, _inf)
        val = self.value + other.value
        if val - val != 0.0 or lower - lower != 0.0 or upper - upper != 0.0:
            raise OverflowError(
                "a result left the range of binary64: space and time hold no infinite values (A0.2)"
            )
        q = _new_q(Quantity)
        _set_val(q, val + 0.0)
        _set_dim(q, dim)
        _set_lo(q, lower + 0.0)
        _set_hi(q, upper + 0.0)
        return q

    __radd__ = __add__

    def __sub__(self, other, _nextafter=math.nextafter, _inf=math.inf, _ninf=-math.inf, _outward=_OUTWARD):
        if other is self:  # A0.20: one number, less itself, is exactly zero
            q = _new_q(Quantity)
            _set_val(q, 0.0)
            _set_dim(q, self.dimension)
            _set_lo(q, 0.0)
            _set_hi(q, 0.0)
            return q
        if type(other) is not Quantity:
            other = _coerce(other)
            if other is None:
                return NotImplemented
        dim = self.dimension
        if dim is not other.dimension and dim != other.dimension:
            raise DimensionError(f"cannot add {self} and {-other}: {dim} is not {other.dimension}")
        a = self.lower
        b = -other.upper + 0.0
        lower = a + b
        t = lower - a
        if (a - (lower - t)) + (b - t) < 0.0 and _outward[0]:
            lower = _nextafter(lower, _ninf)
        a = self.upper
        b = -other.lower + 0.0
        upper = a + b
        t = upper - a
        if (a - (upper - t)) + (b - t) > 0.0 and _outward[0]:
            upper = _nextafter(upper, _inf)
        val = self.value + (-other.value + 0.0)
        if val - val != 0.0 or lower - lower != 0.0 or upper - upper != 0.0:
            raise OverflowError(
                "a result left the range of binary64: space and time hold no infinite values (A0.2)"
            )
        q = _new_q(Quantity)
        _set_val(q, val + 0.0)
        _set_dim(q, dim)
        _set_lo(q, lower + 0.0)
        _set_hi(q, upper + 0.0)
        return q

    def __rsub__(self, other):
        other = _coerce(other)
        if other is None:
            return NotImplemented
        return other.__sub__(self)

    def __pos__(self):
        return self  # a quantity is immutable, and +x is x

    def __neg__(self):
        # A0.8: -x lies in [-upper, -lower], exactly, since negation never rounds
        q = _new_q(Quantity)
        _set_val(q, -self.value + 0.0)
        _set_dim(q, self.dimension)
        _set_lo(q, -self.upper + 0.0)
        _set_hi(q, -self.lower + 0.0)
        return q

    def __abs__(self):
        # A0.8: |x| for x in [lower, upper] lies in [0, max(|lower|, |upper|)] when the range holds
        # zero, and between the ends' magnitudes, in order, otherwise; abs never rounds
        abs_lower = abs(self.lower)
        abs_upper = abs(self.upper)
        if self.lower <= 0.0 <= self.upper:
            # Range spans zero
            new_lower = 0.0
            new_upper = max(abs_lower, abs_upper)
        elif self.lower >= 0.0:
            # Range is entirely positive
            new_lower = abs_lower
            new_upper = abs_upper
        else:
            # Range is entirely negative
            new_lower = abs_upper
            new_upper = abs_lower
        return _make_from_ends(abs(self.value), self.dimension, new_lower, new_upper)

    def __mul__(
        self,
        other,
        _nextafter=math.nextafter,
        _inf=math.inf,
        _ninf=-math.inf,
        _outward=_OUTWARD,
        _splitter=_SPLITTER,
        _safe_lo=_SAFE_LOW,
        _safe_hi=_SAFE_HIGH,
    ):
        if type(other) is not Quantity:
            if type(other) is Dimension:  # A0.8: a unit changes no number; the ends are kept
                return _make_from_ends(self.value, self.dimension * other, self.lower, self.upper)
            other = _coerce(other)
            if other is None:
                return NotImplemented
        # A0.8: x·y is bilinear, so on the box [la, ua] × [lb, ub] (every x and y of the ranges)
        # it is monotone in each operand and its extremes lie at the four corners. Each corner
        # product p + e = a·b is rounded outward by the sign of its exact error e (the lower end
        # p when e ≥ 0, else the float below; the upper end the mirror), and by one step where e
        # is unavailable (outside 2**-450 to 2**450, where the error is under one step). The lower
        # end is the least corner and the upper end the greatest. The nominal value is the float
        # product of the nominal values (A0.4), which lies in the box and so in [lower, upper].
        la, ua = self.lower, self.upper
        lb, ub = other.lower, other.upper
        out = _outward[0]
        if la == ua and lb == ub:
            p = la * lb
            if la == 0.0 or lb == 0.0:
                lower = upper = p
            elif _safe_lo < (la if la >= 0.0 else -la) < _safe_hi and _safe_lo < (lb if lb >= 0.0 else -lb) < _safe_hi:
                c = _splitter * la
                ah = c - (c - la)
                al = la - ah
                c = _splitter * lb
                bh = c - (c - lb)
                bl = lb - bh
                e = ((ah * bh - p) + ah * bl + al * bh) + al * bl
                lower = _nextafter(p, _ninf) if (e < 0.0 and out) else p
                upper = _nextafter(p, _inf) if (e > 0.0 and out) else p
            else:
                lower = _nextafter(p, _ninf) if out else p
                upper = _nextafter(p, _inf) if out else p
        else:
            if la == ua:
                pairs = ((la, lb), (la, ub))
            elif lb == ub:
                pairs = ((la, lb), (ua, lb))
            else:
                pairs = ((la, lb), (la, ub), (ua, lb), (ua, ub))
            lower = upper = None
            for a, b in pairs:
                p = a * b
                if a == 0.0 or b == 0.0:
                    low = high = p
                elif _safe_lo < (a if a >= 0.0 else -a) < _safe_hi and _safe_lo < (b if b >= 0.0 else -b) < _safe_hi:
                    c = _splitter * a
                    ah = c - (c - a)
                    al = a - ah
                    c = _splitter * b
                    bh = c - (c - b)
                    bl = b - bh
                    e = ((ah * bh - p) + ah * bl + al * bh) + al * bl
                    low = _nextafter(p, _ninf) if (e < 0.0 and out) else p
                    high = _nextafter(p, _inf) if (e > 0.0 and out) else p
                else:
                    low = _nextafter(p, _ninf) if out else p
                    high = _nextafter(p, _inf) if out else p
                if lower is None:
                    lower = low
                    upper = high
                else:
                    if low < lower:
                        lower = low
                    if high > upper:
                        upper = high
        val = self.value * other.value
        if val - val != 0.0 or lower - lower != 0.0 or upper - upper != 0.0:
            raise OverflowError(
                "a result left the range of binary64: space and time hold no infinite values (A0.2)"
            )
        sd, od = self.dimension, other.dimension
        dim = sd._mul.get(od)
        if dim is None:
            dim = sd * od
        q = _new_q(Quantity)
        _set_val(q, val + 0.0)
        _set_dim(q, dim)
        _set_lo(q, lower + 0.0)
        _set_hi(q, upper + 0.0)
        return q

    __rmul__ = __mul__

    def __truediv__(
        self,
        other,
        _nextafter=math.nextafter,
        _inf=math.inf,
        _ninf=-math.inf,
        _outward=_OUTWARD,
    ):
        if type(other) is not Quantity:
            if type(other) is Dimension:  # A0.8: a unit changes no number; the ends are kept
                return _make_from_ends(self.value, self.dimension / other, self.lower, self.upper)
            other = _coerce(other)
            if other is None:
                return NotImplemented
        lb, ub = other.lower, other.upper
        if lb == ub == 0.0:
            raise ZeroDivisionError(f"{self} divided by exactly zero")
        if lb <= 0.0 <= ub:  # A0.11
            raise IndeterminateError(
                f"the divisor {other!r} may be zero within its error range (A0.11)"
            )
        # A0.8: on the box [la, ua] x [lb, ub] with 0 outside [lb, ub], x / y is monotone in each
        # operand (in y on each side of zero, in x for fixed y), so its extremes lie at the four
        # corners. A corner's quotient q = fl(x/y) is off by under one step (half an ulp, or
        # 2**-1075 where subnormal), so the float one step below q is below x/y and the one step
        # above is above it; the corner is q itself where q*y == x exactly (TwoProduct: the error is
        # zero and the product is x). The lower end is the least corner and the upper end the
        # greatest. The nominal value is the float quotient (A0.4), which lies in the box and so in
        # [lower, upper].
        la, ua = self.lower, self.upper
        if la == ua and lb == ub:
            pairs = ((la, lb),)
        elif la == ua:
            pairs = ((la, lb), (la, ub))
        elif lb == ub:
            pairs = ((la, lb), (ua, lb))
        else:
            pairs = ((la, lb), (la, ub), (ua, lb), (ua, ub))
        out = _outward[0]
        lower = upper = None
        for a, b in pairs:
            q = a / b
            p, e = _two_product(q, b)
            exact = e is not None and p == a and e == 0.0
            low = q if (exact or not out) else _nextafter(q, _ninf)
            high = q if (exact or not out) else _nextafter(q, _inf)
            if lower is None:
                lower = low
                upper = high
            else:
                if low < lower:
                    lower = low
                if high > upper:
                    upper = high
        val = self.value / other.value
        if val - val != 0.0 or lower - lower != 0.0 or upper - upper != 0.0:
            raise OverflowError(
                "a result left the range of binary64: space and time hold no infinite values (A0.2)"
            )
        sd, od = self.dimension, other.dimension
        dim = sd._div.get(od)
        if dim is None:
            dim = sd / od
        res = _new_q(Quantity)
        _set_val(res, val + 0.0)
        _set_dim(res, dim)
        _set_lo(res, lower + 0.0)
        _set_hi(res, upper + 0.0)
        return res

    def __rtruediv__(self, other):
        other = _coerce(other)
        if other is None:
            return NotImplemented
        return other / self

    def __pow__(self, exponent):
        if isinstance(exponent, bool) or not isinstance(exponent, int):
            return NotImplemented
        if exponent < 0:
            return 1.0 / (self**-exponent)
        if exponent == 0:
            return Quantity(1.0)
        if exponent == 1:
            return self
        if exponent % 2 == 0 and self.lower < 0.0 < self.upper:
            # Even power of an interval crossing zero is nonnegative: [0, max(|lo|, |hi|)^n].
            edge = max(abs(self.lower), abs(self.upper))
            hi_q = Quantity(edge) ** exponent
            mid_val = self.value**exponent
            return Quantity.from_ends(mid_val, 0.0, hi_q.upper, self.dimension**exponent)
        result = Quantity(1.0)
        base = self
        exp = exponent
        while exp:
            if exp & 1:
                result = result * base
            exp >>= 1
            if exp:
                base = base * base
        return result

    # comparison

    def __lt__(self, other):
        return self._decide(other, "<")

    def __le__(self, other):
        return self._decide(other, "<=")

    def __gt__(self, other):
        return self._decide(other, ">")

    def __ge__(self, other):
        return self._decide(other, ">=")

    def _decide(self, other, relation):
        """Whether every member of this range stands in `relation` to every member of other's,
        False when none does, and a refusal naming A0.11 when the ranges cannot decide
        (owner's item 76).

        Proof (A0.8, A0.11): every member lies in [lower, upper]. For a < b: if a.upper < b.lower,
        then any a' <= a.upper < b.lower <= b' has a' < b'; if a.lower >= b.upper, then any
        a' >= a.lower >= b.upper >= b' has a' < b' false. Otherwise the ends themselves are
        members (up to the outward rounding of the ends) lying on both sides, so the range
        cannot decide. <= is the same with the strict and weak inequalities exchanged; > and >=
        are < and <= with the operands swapped. The ends are compared as they are stored: a
        comparison of floats rounds nothing."""
        original = other
        other = _coerce(other)
        if other is None:
            raise TypeError(f"cannot compare a Quantity with {original!r} (A0.10)")
        _same_dimension(self, other, "compare")
        answer = decide(self, relation, other)  # the one decision by the ranges, built on the ends
        if answer is UNDECIDED:
            raise IndeterminateError(  # A0.11: members stand on both sides of the relation
                f"{self} {relation} {other} cannot be decided: the ranges overlap (A0.11); "
                "nominally_below(a, b) compares the nominal values as a labelled estimate (A0.27)"
            )
        return answer

    def __eq__(self, other):  # A0.9
        raise TypeError(
            "physical quantities are never compared with ==: "
            "use agrees(), which counts their error ranges"
        )

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a quantity has no truth value; compare it with another quantity")

    def __float__(self):
        if self.dimension != DIMENSIONLESS:
            raise DimensionError(
                f"{self} is a quantity of dimension {self.dimension}; a plain number has none"
            )
        # A0.48: a quantity of radius 0 has its value as the exact value (A0.8), so the float is
        # the number itself; with a radius above 0 the exact value is any member of an interval
        # of positive width, and a single float would state one of them without proof
        if self.lower != self.upper:
            raise TypeError(
                f"{self} is a range: no single number stands for it; read .value as the "
                "nominal midpoint, or .lower and .upper as the proven ends (A0.48)"
            )
        return self.value

    # text

    def __repr__(self):
        return f"Quantity({self.value!r}, {self.dimension}, radius={self.radius!r})"

    def __str__(self):
        return self.__format__("")

    def __format__(self, spec):
        unit = "" if self.dimension == DIMENSIONLESS else f" {self.dimension}"
        return f"{written_range(self.value, self.radius, spec, self.lower, self.upper)}{unit}"


def written_range(value, radius, spec="", lower=None, upper=None):
    """A midpoint and its half-width without a unit: 'v ± r', or 'v' where r is zero.

    Where the range holds zero and its half-width exceeds the midpoint's size, the
    midpoint is not written: the number is written as |x| ≤ B, with B the larger of
    |lower| and |upper| (owner note 42), so a loose range cannot pass as a zero.

    lower, upper: the range's stored ends. Without them the range is value ∓ radius.
    The written text holds [lower, upper] in exact rationals (A0.8, the written range
    holds the computed one), and no more than a two-digit half-width must. A range of one point
    is written as its value in the spec's digits, as since F2, and that text stands for a
    nearby decimal in place of the binary64 number: 1/3 is written 0.333333 (open, review of F12d).

    Proof (A0.8): the text "m′ ± r′" stands for the rationals in [m′ − r′, m′ + r′], with m′
    the midpoint as printed, read back exactly. For every x in [lower, upper],
    x − m′ ≤ upper − m′ and m′ − x ≤ m′ − lower, so |x − m′| ≤ max(upper − m′, m′ − lower),
    and r′ is the least decimal of two digits at or above that maximum. For the |x| ≤ B form,
    |x| ≤ max(|lower|, |upper|) by convexity of |·|, and B is at or above it. Both maxima
    are taken in integer ratios, with no rounding anywhere.
    """
    v = value.as_integer_ratio()
    if lower is None:  # the range is value ∓ radius, exactly
        r = float(radius).as_integer_ratio()
        low = (v[0] * r[1] - r[0] * v[1], v[1] * r[1])
        high = (v[0] * r[1] + r[0] * v[1], v[1] * r[1])
    else:
        low, high = lower.as_integer_ratio(), upper.as_integer_ratio()
    if radius > abs(value):
        # the larger of |low| and |high|, compared by cross products of positive denominators
        a, b = (abs(low[0]), low[1]), (abs(high[0]), high[1])
        bound = a if a[0] * b[1] >= b[0] * a[1] else b
        return f"|x| ≤ {_written_at_least(bound)}"
    text = format(value, spec or "g")
    if low[0] * high[1] == high[0] * low[1]:  # a range of one point
        return text
    m = _decimal_ratio(text)  # the written midpoint m′ read back exactly
    below = (m[0] * low[1] - low[0] * m[1], m[1] * low[1])  # m′ − lower
    above = (high[0] * m[1] - m[0] * high[1], high[1] * m[1])  # upper − m′
    needed = below if below[0] * above[1] >= above[0] * below[1] else above  # A0.8
    return f"{text} ± {_written_at_least(needed)}"


def _written_at_least(ratio):
    """Two significant digits whose decimal, read back, is at least the rational ratio = (n, d).
    Below 2⁻¹⁰²² a float of two digits can print as a lower decimal, so the text itself is checked."""
    width = _float_at_least(ratio)
    while True:
        written = f"{rounded_up(width):.2g}"
        if written == "inf":
            return written
        m = _decimal_ratio(written)
        if m[0] * ratio[1] >= ratio[0] * m[1]:  # A0.8: the written decimal holds the rational
            return written
        width = _out(rounded_up(width), math.inf)


def _decimal_ratio(text):
    """The rational a decimal numeral such as '-1.23457' or '1.2e-05' stands for, exactly,
    as (numerator, denominator) with a positive denominator."""
    mantissa, _, exponent = text.strip().lower().partition("e")
    whole, _, fraction = mantissa.partition(".")
    numerator, power = int(whole + fraction), int(exponent or "0") - len(fraction)
    return (numerator * 10**power, 1) if power >= 0 else (numerator, 10**-power)


def _float_at_least(ratio):
    """The least binary64 number at or above the rational ratio = (n, d), d > 0, and infinity
    above the largest. Integer division rounds n / d to the nearest binary64 number."""
    n, d = ratio
    try:
        f = n / d
    except OverflowError:
        return math.inf
    fn, fd = f.as_integer_ratio()
    return _out(f, math.inf) if fn * d < n * fd else f  # A0.8: never below the rational


def rounded_up(width, digits=2):
    """A half-width or a bound written to `digits` significant digits, rounded up: the
    returned float is the value of a decimal of `digits` digits, and that decimal read back
    is at least `width` in exact rationals, so the written figure never stands for less than
    the true one."""
    if width <= 0.0 or not math.isfinite(width):
        return width
    exponent = math.floor(math.log10(width)) - digits + 1
    n, d = float(width).as_integer_ratio()
    scale_up, scale_down = 10 ** max(exponent, 0), 10 ** max(-exponent, 0)
    steps = (n * scale_down) // (d * scale_up)  # the floor of width / 10^exponent, in integers
    while steps * scale_up * d < n * scale_down:  # A0.8: the decimal read back holds width, exactly
        steps += 1
    return float(f"{steps}e{exponent}")


_new_q = object.__new__
_set_val = Quantity.value.__set__
_set_dim = Quantity.dimension.__set__
_set_lo = Quantity.lower.__set__
_set_hi = Quantity.upper.__set__


def _set(quantity, value, dimension, lower, upper):
    """Fill a new quantity's slots, past the guard in Quantity.__setattr__.

    A zero is +0.0 in the value and in both ends (A0.20, owner's item 109): -0.0 + 0.0 is +0.0
    and x + 0.0 is x for every other float, so a nonzero number is stored bit for bit, and the
    real number 0 has one binary64 value in a reading and in a written range. IEEE arithmetic
    inside an operation is untouched; only what a quantity stores is normalised."""
    _set_val(quantity, value + 0.0)
    _set_dim(quantity, dimension)
    _set_lo(quantity, lower + 0.0)
    _set_hi(quantity, upper + 0.0)


def _make(value, dimension, radius):
    """A result of arithmetic: checked for overflow, otherwise trusted.

    Takes a nominal value and radius, and computes the proven bounds (A0.8)."""
    # The ends: value ∓ radius rounded outward by the sign of TwoSum's exact error (A0.8),
    # written out in place as in _two_sum, since every product and quotient comes through here
    lower = value - radius
    t = lower - value
    if (value - (lower - t)) - (radius + t) < 0.0:
        lower = _out(lower, -math.inf)
    upper = value + radius
    t = upper - value
    if (value - (upper - t)) + (radius - t) > 0.0:
        upper = _out(upper, math.inf)
    # A0.2: an infinite or undefined value or radius, or an end past binary64, leaves an end
    # infinite or undefined, so checking the two ends checks all four
    if not (math.isfinite(lower) and math.isfinite(upper)):
        raise OverflowError(
            "a result left the range of binary64: space and time hold no infinite values (A0.2)"
        )
    quantity = _new_q(Quantity)
    _set_val(quantity, value + 0.0)
    _set_dim(quantity, dimension)
    _set_lo(quantity, lower + 0.0)
    _set_hi(quantity, upper + 0.0)
    return quantity


def _make_from_ends(value, dimension, lower, upper):
    """A result of arithmetic with proven bounds: checked for overflow, otherwise trusted.

    Takes the nominal value and the proven lower and upper ends directly (A0.8)."""
    if value - value != 0.0 or lower - lower != 0.0 or upper - upper != 0.0:
        raise OverflowError(
            "a result left the range of binary64: space and time hold no infinite values (A0.2)"
        )
    quantity = _new_q(Quantity)
    _set_val(quantity, value + 0.0)
    _set_dim(quantity, dimension)
    _set_lo(quantity, lower + 0.0)
    _set_hi(quantity, upper + 0.0)
    return quantity


def _coerce(other):
    """A plain number joins the arithmetic as itself, exact and dimensionless (A0.10)."""
    t = type(other)
    if t is Quantity:
        return other
    if t is float:
        if other - other != 0.0:
            raise ValueError(f"a quantity's value is finite, not {other!r} (A0.2)")
        q = _new_q(Quantity)
        v = other + 0.0
        _set_val(q, v)
        _set_dim(q, DIMENSIONLESS)
        _set_lo(q, v)
        _set_hi(q, v)
        return q
    if t is int:
        return Quantity(other)
    if isinstance(other, Quantity):
        return other
    if _is_number(other):
        return Quantity(other)
    return None


def _same_dimension(a, b, verb):
    """Only quantities of one dimension add, subtract or compare (A0.5)."""
    if a.dimension != b.dimension:
        raise DimensionError(f"cannot {verb} {a} and {b}: {a.dimension} is not {b.dimension}")


def _quantity_argument(argument, function):
    """`argument`, checked to be a Quantity before `function` reads its ends (A0.10).

    A plain number is not a Quantity here: it would read as exact and dimensionless, and
    `sqrt(4.0)` would answer a question about no unit (A0.5, A0.10)."""
    if not isinstance(argument, Quantity):
        raise TypeError(
            f"{function} takes a quantity, not {argument!r}: a bare value has no dimension "
            "and no range (A0.10)"
        )
    return argument


def require(quantity, dimension, role):
    """`quantity`, checked to be a Quantity of `dimension`.

    role: the physical role it enters, named in a refusal, such as "a position x" (A0.5)."""
    if not isinstance(quantity, Quantity):
        raise TypeError(f"{role} must be a quantity in {dimension}, not {quantity!r}")
    if quantity.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {quantity.dimension}: {quantity}")
    return quantity


# --- functions of quantities ---------------------------------------------------------


def _root_low(x):
    """A lower bound on the exact square root of x >= 0: math.sqrt(x), or the float below it (A0.8).

    math.sqrt is correctly rounded in IEEE 754, so it is within half a step of the exact root
    and one step down is a lower bound. It is the root itself where s*s == x exactly, which
    TwoProduct decides; where TwoProduct's error is unavailable the step is taken."""
    if x == 0.0:
        return 0.0
    s = math.sqrt(x)
    p, e = _two_product(s, s)
    if e is not None and p == x and e == 0.0:
        return s
    return _out(s, -math.inf)


def _root_high(x):
    """An upper bound on the exact square root of x >= 0, the mirror of _root_low (A0.8)."""
    if x == 0.0:
        return 0.0
    s = math.sqrt(x)
    p, e = _two_product(s, s)
    if e is not None and p == x and e == 0.0:
        return s
    return _out(s, math.inf)


def sqrt(quantity):
    """The square root, its range holding the root of every value the argument allows (A0.8).

    An argument that may be negative is refused (A0.11).

    Proof (A0.8): the root is increasing on [0, inf), so for x in [lower, upper] with lower >= 0,
    sqrt(lower) <= sqrt(x) <= sqrt(upper); _root_low and _root_high round those two roots
    outward. The nominal value is math.sqrt(value), the correctly rounded root of the nominal
    value (A0.4); rounding is monotone and value lies in [lower, upper], so it lies in the
    outward-rounded range."""
    _quantity_argument(quantity, "sqrt")  # A0.10
    dimension = quantity.dimension.root()
    if quantity.upper < 0.0:
        raise ValueError(f"{quantity!r} has no real square root")
    if quantity.lower < 0.0:  # A0.11: the argument may be negative, so the root may not exist
        raise IndeterminateError(
            f"{quantity!r} may be negative within its error range (A0.11)"
        )
    return _make_from_ends(
        math.sqrt(quantity.value), dimension, _root_low(quantity.lower), _root_high(quantity.upper)
    )


def nominally_below(a, b):
    """Whether a's nominal value is below b's: a labelled estimate that proves nothing (A0.27).

    The simulation detects an event by the nominal values it steps (A0.27), and the claim it
    makes is the one the ranges cannot support: a < b decides by the ranges and refuses where
    they overlap (A0.11), and this does not. Call it where an event is detected, with the reason beside the call."""
    _quantity_argument(a, "nominally_below")  # A0.10
    _quantity_argument(b, "nominally_below")
    _same_dimension(a, b, "compare")
    return a.value < b.value


def agrees(a, b):
    """Whether the ranges of a and b overlap, the one test of equality for quantities (A0.9)."""
    _quantity_argument(a, "agrees")  # A0.10
    _quantity_argument(b, "agrees")
    _same_dimension(a, b, "compare")
    difference = a - b
    return difference.lower <= 0.0 <= difference.upper


def between(a, b):
    """The range from a to b, either way round, their own ranges included.

    It is an event's window: by continuity, the event lies between a moment surely
    before it and one surely after (A0.21).

    Proof (A0.8): a window holding both ranges has the lesser lower end and the greater upper
    end, neither rounded. The nominal value is the midpoint of the two ends, held to the
    window (halving is exact except below the normal range, where the clamp holds it)."""
    _quantity_argument(a, "between")  # A0.10
    _quantity_argument(b, "between")
    _same_dimension(a, b, "span")
    low, high = min(a.lower, b.lower), max(a.upper, b.upper)
    middle = min(max(0.5 * low + 0.5 * high, low), high)
    return _make_from_ends(middle, a.dimension, low, high)


_DECIMALS = {}  # (significand, place, dimension) -> the one quantity for that decimal


def decimal(text, dimension):
    """The decimal as written, "14.7", taken as exact, in units of `dimension`.

    Its radius is the gap to the nearest binary64 value, zero for 20 or 0.5 (A0.10).
    One decimal gives one quantity however it is written, "-9.8" or "-9.80", so two
    bodies given it fall at one rate (A0.20)."""
    significand, place = _parse_decimal(text)
    while significand and significand % 10 == 0:
        significand, place = significand // 10, place + 1
    key = (significand, place if significand else 0, dimension)
    if key not in _DECIMALS:
        value = _finite_float(text)
        if significand == 0:
            value = 0.0  # A0.20: "-0" and "0" denote the real number 0, and +0.0 is exact for it
        _DECIMALS[key] = Quantity(value, dimension, _representation_gap(value, significand, place))
    return _DECIMALS[key]


def quoted(text, dimension):
    """A measured figure as written, "2.02", standing for 2.015 to 2.025 (A0.10).

    Its range holds every value within half a unit of its last digit, in units of `dimension`.
    """
    significand, place = _parse_decimal(text)
    value = _finite_float(text)
    if significand == 0:
        value = 0.0  # A0.20: the real number 0 has one binary64 value, +0.0
    half_unit = _out(0.5 * _power_of_ten(place), math.inf)
    return Quantity(
        value, dimension, _up(half_unit + _representation_gap(value, significand, place))
    )


def _finite_float(text):
    """float(text) of a decimal figure already parsed, refused when it leaves binary64 (A0.2).

    Python's float() rounds correctly, so an infinite result proves the figure lies beyond
    binary64's largest number (about 1.8e308), where space and time hold no values."""
    value = float(text)
    if not math.isfinite(value):
        raise OverflowError(
            f"{text!r} is beyond binary64's largest number: space and time hold no infinite "
            "values (A0.2)"
        )
    return value


def _power_of_ten(place):
    """10**place in binary64, correctly rounded, the same on every machine (A0.10).

    It is converted from the exact integer 10**place, or from the exact ratio
    1 / 10**-place, each in one correct rounding. The platform's pow() need not
    round correctly: on Linux's C library 10.0**23 lands one ulp above the
    nearest number. Within half an ulp, 0.5 * 10**place rounded up a step holds
    half a unit of the last digit: the step is at least the rounding."""
    if place > 400:  # A0.10: far beyond binary64's largest number
        raise OverflowError(f"10**{place} is beyond binary64's largest number")
    if place < -400:
        return 0.0  # below half the least subnormal: rounds to zero
    try:
        return float(10**place) if place >= 0 else 1 / 10**-place
    except OverflowError as error:
        raise OverflowError(f"10**{place} is beyond binary64's largest number") from error


_DIGITS = frozenset("0123456789")


def _is_digits(text, empty_allowed=False):
    """Whether text is ASCII digits only (or empty, where allowed)."""
    return set(text) <= _DIGITS and (empty_allowed or text != "")


def _parse_decimal(text):
    """(significand, place) of a decimal figure: "-2.25e2" gives (-225, 0).

    place: the power of ten of the last digit.
    Text that is no decimal figure, "1e" or "+-1", is refused, even where its
    number was seen before (A0.10)."""
    mantissa, marker, exponent = text.strip().lower().partition("e")
    sign = -1 if mantissa[:1] == "-" else 1
    if mantissa[:1] in ("+", "-"):
        mantissa = mantissa[1:]
    whole, _, decimals = mantissa.partition(".")
    if exponent[:1] in ("+", "-"):
        exponent_digits = exponent[1:]
    else:
        exponent_digits = exponent
    if not (
        _is_digits(whole, empty_allowed=True)
        and _is_digits(decimals, empty_allowed=True)
        and (whole or decimals)
        and (not marker or _is_digits(exponent_digits))
    ):
        raise ValueError(f"{text!r} is not a decimal figure")
    return sign * int(whole + decimals), (int(exponent) if marker else 0) - len(decimals)


def _representation_gap(value, significand, place):
    """The gap between binary64 `value` and the decimal significand * 10**place.

    It is 0 where the two are equal, else half an ulp, the bound for a correctly rounded parse.

    Proof (A0.10): a nonzero decimal s * 10^p is a nonzero real, and binary 0 equals it only when
    s = 0. Python's float() rounds correctly, so a parse to 0.0 proves |s * 10^p| <= 2^-1075,
    and the gap is at most 2^-1074, which is _half_ulp(0.0); no power of ten is computed, so a
    decimal such as 1e-999999999 costs nothing. A zero significand is the real 0 at any place, and
    binary 0 holds it exactly, so "0e-999999999" costs nothing either (review of F8)."""
    if value == 0.0:
        return 0.0 if significand == 0 else _half_ulp(0.0)  # A0.10
    numerator, denominator = value.as_integer_ratio()
    if place >= 0:
        exact = denominator == 1 and numerator == significand * 10**place
    else:
        exact = numerator * 10**-place == significand * denominator
    return 0.0 if exact else _half_ulp(value)
