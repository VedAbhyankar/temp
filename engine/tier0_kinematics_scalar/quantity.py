"""Quantities: numbers that carry their dimension and their error range.

Every physical number in the engine is a Quantity: a nominal value in SI units
(metres, seconds), its dimension, and a radius. The radius is a proven bound:
the exact value the number stands for lies within [value - radius,
value + radius].

Dimensions. Tier 0 names two base dimensions, length and time, and nothing
else. Quantities of different dimensions cannot be added, subtracted or
compared: 20 m + 2 s raises DimensionError. Multiplying and dividing combine
dimensions, so 100 m / 10 s is a speed in m/s. The SI unit of each base
dimension stands for it in the algebra: 9.8 * METRE / SECOND**2 is an
acceleration.

Error ranges. The arithmetic is IEEE 754 binary64, rounding to nearest, ties to
even; this module checks that on import. Each operation's own rounding error is
found exactly by an error-free transformation (TwoSum, Dekker's TwoProduct)
where one applies, or bounded by half a unit in the last place where none does.
That error, plus the spread of the operands' own radii, becomes the result's
radius, and every radius is rounded upward, so no rounding anywhere can make a
range narrower than the truth. An operation that loses nothing yields radius 0.

A divisor whose range contains zero, or a square root of something whose range
reaches below zero, raises IndeterminateError: the engine does not guess.
Physical quantities are never compared with ==; agrees() asks whether two error
ranges overlap, and a phenomenon is validated when they do.
"""

import math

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
]

# --- the arithmetic every bound below is proven for (A0.7) -------------------

UNIT_ROUNDOFF = 2.0**-53  # half the gap between 1.0 and the next binary64 number

if not (
    1.0 + UNIT_ROUNDOFF == 1.0  # a tie rounds to even, down here
    and (1.0 + 2.0 * UNIT_ROUNDOFF) + UNIT_ROUNDOFF == 1.0 + 4.0 * UNIT_ROUNDOFF  # and up here
    and 2.0**53 + 1.0 == 2.0**53  # 53 significant bits
    and 2.0**52 + 1.0 > 2.0**52
):
    raise ArithmeticError(
        "the engine's error bounds need IEEE 754 binary64, rounding to nearest, ties to even"
    )

# _GROWTH covers the relative rounding of a radius formula of up to seven operations;
# _TINY, the absolute rounding of one whose terms fall below the normal range.
_GROWTH = 1.0 + 2.0**-50
_SHRINK = 1.0 - 2.0**-50
_TINY = 2.0**-1072
_SMALLEST = math.ulp(0.0)  # 2**-1074, the smallest positive binary64 number
_SPLITTER = 134217729.0  # 2**27 + 1, Veltkamp's splitting constant for 53-bit significands
_SAFE_LOW, _SAFE_HIGH = 2.0**-450, 2.0**450  # operands for which Dekker's product is exact


class DimensionError(TypeError):
    """Quantities of different dimensions were added, subtracted or compared,
    or a dimension was asked of something that has none."""


class IndeterminateError(ArithmeticError):
    """A result's error range is too wide to decide something the operation
    needs: whether a divisor is zero, whether a square root is real."""


# --- dimensions -----------------------------------------------------------------


class Dimension:
    """A product of powers of the base dimensions: length and time, Tier 0's
    two, and mass, which the units algebra gained when Tier 2 opened (a logged
    re-opening of Tier 0). Printed as its SI unit: m, s, kg, m/s, m/s^2,
    kg m/s^2, 1. A value is always held in the SI unit of its dimension; no
    other unit exists (A0.6)."""

    __slots__ = ("length", "time", "mass")

    def __init__(self, length=0, time=0, *, mass=0):
        for exponent in (length, time, mass):
            if isinstance(exponent, bool) or not isinstance(exponent, int):
                raise TypeError(f"dimension exponents are whole numbers, not {exponent!r}")
        object.__setattr__(self, "length", length)
        object.__setattr__(self, "time", time)
        object.__setattr__(self, "mass", mass)

    def __setattr__(self, name, value):
        raise AttributeError("a Dimension cannot be changed once made")

    def __copy__(self):
        return self  # it never changes, so a copy is itself

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return _dimension, (self.length, self.time, self.mass)

    def __mul__(self, other):
        if isinstance(other, Dimension):
            return _dimension(
                self.length + other.length, self.time + other.time, self.mass + other.mass
            )
        return Quantity(other, self) if _is_number(other) else NotImplemented

    def __rmul__(self, other):
        return Quantity(other, self) if _is_number(other) else NotImplemented

    def __truediv__(self, other):
        if isinstance(other, Dimension):
            return _dimension(
                self.length - other.length, self.time - other.time, self.mass - other.mass
            )
        return NotImplemented

    def __rtruediv__(self, other):
        return (
            Quantity(other, _dimension(-self.length, -self.time, -self.mass))
            if _is_number(other)
            else NotImplemented
        )

    def __pow__(self, exponent):
        if isinstance(exponent, bool) or not isinstance(exponent, int):
            return NotImplemented
        return _dimension(self.length * exponent, self.time * exponent, self.mass * exponent)

    def root(self):
        """The dimension whose square this is; DimensionError if none is."""
        if self.length % 2 or self.time % 2 or self.mass % 2:
            raise DimensionError(f"{self} has no square root among dimensions")
        return _dimension(self.length // 2, self.time // 2, self.mass // 2)

    def __eq__(self, other):
        if not isinstance(other, Dimension):
            return False
        return self.length == other.length and self.time == other.time and self.mass == other.mass

    def __hash__(self):
        return hash((self.length, self.time, self.mass))

    def __str__(self):
        units = (("kg", self.mass), ("m", self.length), ("s", self.time))
        above = [_power(symbol, exponent) for symbol, exponent in units]
        below = [_power(symbol, -exponent) for symbol, exponent in units]
        top = " ".join(p for p in above if p) or "1"
        bottom = " ".join(p for p in below if p)
        return f"{top}/{bottom}" if bottom else top

    def __repr__(self):
        more = f", mass={self.mass}" if self.mass else ""
        return f"Dimension(length={self.length}, time={self.time}{more})"


def _power(symbol, exponent):
    if exponent <= 0:
        return ""
    return symbol if exponent == 1 else f"{symbol}^{exponent}"


_DIMENSIONS = {}  # (length, time, mass) -> the one Dimension a product or quotient gives


def _dimension(length, time, mass=0):
    """The Dimension with these exponents, made once: every product and quotient
    of quantities asks for one, and a Dimension never changes."""
    key = (length, time, mass)
    if key not in _DIMENSIONS:
        _DIMENSIONS[key] = Dimension(length, time, mass=mass)
    return _DIMENSIONS[key]


DIMENSIONLESS = Dimension()
METRE = Dimension(length=1)  # the SI unit of length, and the dimension it measures
SECOND = Dimension(time=1)  # the SI unit of time, and the dimension it measures
METRE_PER_SECOND = METRE / SECOND  # velocity
METRE_PER_SECOND_SQUARED = METRE / SECOND**2  # acceleration


# --- exact rounding errors and upward-rounded radii --------------------------------


def _two_sum(a, b):
    """s = fl(a + b) and the exact error e, with s + e == a + b (Knuth)."""
    s = a + b
    t = s - a
    return s, (a - (s - t)) + (b - t)


def _two_product(a, b):
    """p = fl(a * b) and its exact error e, with p + e == a * b (Dekker), or
    e = None where the operands' size puts exactness out of reach."""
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


def _rounding_of_product(p, e):
    return abs(e) if e is not None else _half_ulp(p)


def _half_ulp(x):
    """A bound on the rounding error of a result x rounded to nearest: half an
    ulp of x, or, where x is subnormal or zero and half an ulp would itself
    round to zero, the smallest positive number, 2**-1074 (A0.8)."""
    return max(0.5 * math.ulp(x), _SMALLEST)


def _up(radius):
    """An upper bound on a nonnegative radius formula's exact value, given its
    rounded-to-nearest result; zero stays zero, since zero is only reached when
    every term was exactly zero. No range is ever narrower than the truth (A0.8)."""
    if radius == 0.0:
        return 0.0
    return math.nextafter(radius * _GROWTH + _TINY, math.inf)


def _down(positive):
    """A lower bound on a positive quantity's exact value, given its rounded
    result (one or two roundings)."""
    return math.nextafter(positive * _SHRINK, 0.0)


def _product_up(first, second):
    """first * second, both nonnegative; a product of two nonzero numbers that
    underflows to zero is lifted to the smallest positive float."""
    p = first * second
    return math.ulp(0.0) if p == 0.0 and first != 0.0 and second != 0.0 else p


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# --- quantities ---------------------------------------------------------------------


class Quantity:
    """A nominal value in SI units, its dimension, and a radius bounding its
    distance from the exact value it stands for.

    A plain number entering the arithmetic is exact and dimensionless: the
    binary64 value it is, nothing rounded. Quantities cannot be changed once
    made, cannot be compared with ==, and have no truth value.
    """

    __slots__ = ("value", "dimension", "radius")

    def __init__(self, value, dimension=DIMENSIONLESS, radius=0.0):
        if not _is_number(value):
            raise TypeError(f"a quantity's value is a real number, not {value!r}")
        if isinstance(value, int) and abs(value) > 2**53:
            raise ValueError(f"{value} has no exact binary64 value")
        if not _is_number(radius):
            raise TypeError(f"a radius is a real number, not {radius!r}")
        if not isinstance(dimension, Dimension):
            raise TypeError(f"a quantity's dimension is a Dimension, not {dimension!r}")
        if not (math.isfinite(value) and math.isfinite(radius)):
            raise ValueError(
                "space and time hold no infinite or undefined values (assumption A0.2)"
            )
        if radius < 0.0:
            raise ValueError(f"a radius cannot be negative: {radius!r}")
        _set(self, float(value), dimension, float(radius))

    def __setattr__(self, name, value):
        raise AttributeError("a Quantity cannot be changed once made")  # A0.12

    def __copy__(self):
        return self  # it never changes, so a copy is itself (A0.12)

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return Quantity, (self.value, self.dimension, self.radius)

    # bounds

    @property
    def lower(self):
        """A number at or below every value the range allows."""
        s, e = _two_sum(self.value, -self.radius)
        return math.nextafter(s, -math.inf) if e < 0.0 else s

    @property
    def upper(self):
        """A number at or above every value the range allows."""
        s, e = _two_sum(self.value, self.radius)
        return math.nextafter(s, math.inf) if e > 0.0 else s

    def widened_by(self, bound):
        """The same nominal value with its radius grown by a nonnegative
        `bound` of the same dimension: how a method declares an error of its
        own, such as an integrator's truncation. The radius grows by the bound's
        upper end, at or above every value its range allows. A bound worked out
        from a size, 0.5*|a|*dt**2, is never negative, though its range may
        reach below zero when |a|'s does (forces that balance within rounding);
        only a bound surely below zero is refused (A0.16)."""
        _same_dimension(self, bound, "widen")
        if bound.upper < 0.0:
            raise ValueError(f"an error bound cannot be negative: {bound!r}")
        return _make(self.value, self.dimension, _up(self.radius + bound.upper))

    # arithmetic

    def __add__(self, other):
        other = _coerce(other)
        if other is None:
            return NotImplemented
        _same_dimension(self, other, "add")
        s, e = _two_sum(self.value, other.value)
        # A0.8: the exact rounding error of the sum, plus both ranges.
        return _make(s, self.dimension, _up(abs(e) + self.radius + other.radius))

    __radd__ = __add__

    def __sub__(self, other):
        if other is self:  # A0.20: one number, less itself, is exactly zero
            return _make(0.0, self.dimension, 0.0)
        other = _coerce(other)
        if other is None:
            return NotImplemented
        return self + (-other)

    def __rsub__(self, other):
        other = _coerce(other)
        if other is None:
            return NotImplemented
        return other + (-self)

    def __neg__(self):
        return _make(-self.value, self.dimension, self.radius)

    def __abs__(self):
        return _make(abs(self.value), self.dimension, self.radius)

    def __mul__(self, other):
        if isinstance(other, Dimension):
            return _make(self.value, self.dimension * other, self.radius)
        other = _coerce(other)
        if other is None:
            return NotImplemented
        a, b = self.value, other.value
        p, e = _two_product(a, b)
        # A0.8: the product's rounding error, plus |(a + da)(b + db) - ab| at its widest.
        radius = (
            _rounding_of_product(p, e)
            + _product_up(abs(a), other.radius)
            + _product_up(abs(b), self.radius)
            + _product_up(self.radius, other.radius)
        )
        return _make(p, self.dimension * other.dimension, _up(radius))

    __rmul__ = __mul__

    def __truediv__(self, other):
        if isinstance(other, Dimension):
            return _make(self.value, self.dimension / other, self.radius)
        other = _coerce(other)
        if other is None:
            return NotImplemented
        a, b = self.value, other.value
        if b == 0.0 and other.radius == 0.0:
            raise ZeroDivisionError(f"{self} divided by exactly zero")
        if abs(b) <= other.radius:  # A0.11
            raise IndeterminateError(f"the divisor {other!r} may be zero within its error range")
        q = a / b  # A0.8: exact when q * b gives a back exactly, else within half an ulp
        p, e = _two_product(q, b)
        exact = e is not None and p == a and e == 0.0
        radius = 0.0 if exact else _half_ulp(q)
        if self.radius or other.radius:
            # |(a + da)/(b + db) - a/b| <= (|b| ra + |a| rb) / (|b| (|b| - rb))
            spread = _product_up(abs(b), self.radius) + _product_up(abs(a), other.radius)
            radius += spread / _down(abs(b) * _down(abs(b) - other.radius))
        return _make(q, self.dimension / other.dimension, _up(radius))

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
        result = Quantity(1.0)
        for _ in range(exponent):
            result = result * self
        return result

    # comparison

    def __lt__(self, other):
        return self._compare(other, "compare") < 0

    def __le__(self, other):
        return self._compare(other, "compare") <= 0

    def __gt__(self, other):
        return self._compare(other, "compare") > 0

    def __ge__(self, other):
        return self._compare(other, "compare") >= 0

    def _compare(self, other, verb):
        """The sign of the nominal difference: what a simulation sees. Whether a
        difference is real is agrees()'s question, which counts the radii."""
        other = _coerce(other)
        if other is None:
            raise TypeError(f"cannot compare a Quantity with {other!r}")
        _same_dimension(self, other, verb)
        return (self.value > other.value) - (self.value < other.value)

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
        return self.value

    # text

    def __repr__(self):
        return f"Quantity({self.value!r}, {self.dimension}, radius={self.radius!r})"

    def __str__(self):
        return self.__format__("")

    def __format__(self, spec):
        value = format(self.value, spec or "g")
        unit = "" if self.dimension == DIMENSIONLESS else f" {self.dimension}"
        return f"{value} ± {self.radius:.2g}{unit}" if self.radius else f"{value}{unit}"


def _set(quantity, value, dimension, radius):
    object.__setattr__(quantity, "value", value)
    object.__setattr__(quantity, "dimension", dimension)
    object.__setattr__(quantity, "radius", radius)


def _make(value, dimension, radius):
    """A result of arithmetic: checked for overflow, otherwise trusted."""
    if not (math.isfinite(value) and math.isfinite(radius)):
        raise OverflowError(
            "a result left the range of binary64: space and time hold no infinite values (A0.2)"
        )
    quantity = object.__new__(Quantity)
    _set(quantity, value, dimension, radius)
    return quantity


def _coerce(other):
    """A plain number joins the arithmetic as itself, exact and dimensionless (A0.10)."""
    if isinstance(other, Quantity):
        return other
    if _is_number(other):
        return Quantity(other)
    return None


def _same_dimension(a, b, verb):
    """Only quantities of one dimension add, subtract or compare (A0.5)."""
    if a.dimension != b.dimension:
        raise DimensionError(f"cannot {verb} {a} and {b}: {a.dimension} is not {b.dimension}")


def require(quantity, dimension, role):
    """`quantity`, once it is checked to be a Quantity of `dimension`: the gate
    every value passes on its way into a physical role ("a position x") (A0.5)."""
    if not isinstance(quantity, Quantity):
        raise TypeError(f"{role} must be a quantity in {dimension}, not {quantity!r}")
    if quantity.dimension != dimension:
        raise DimensionError(f"{role} must be in {dimension}, not {quantity.dimension}: {quantity}")
    return quantity


# --- functions of quantities ---------------------------------------------------------


def sqrt(quantity):
    """The square root, of dimension quantity.dimension.root(): its range holds
    the exact root of every value the argument's range allows (A0.8), and an
    argument that may be negative is refused (A0.11)."""
    dimension = quantity.dimension.root()
    if quantity.upper < 0.0:
        raise ValueError(f"{quantity!r} has no real square root")
    if quantity.lower < 0.0:
        raise IndeterminateError(f"{quantity!r} may be negative within its error range")
    v, r = quantity.value, quantity.radius
    s = math.sqrt(v)
    p, e = _two_product(s, s)
    radius = 0.0 if (e is not None and p == v and e == 0.0) else _half_ulp(s)
    if r:
        # |sqrt(v') - sqrt(v)| = |v' - v| / (sqrt(v') + sqrt(v)) <= r / sqrt(v)
        radius += r / _down(s) if s > 0.0 else math.nextafter(math.sqrt(r), math.inf)
    return _make(s, dimension, _up(radius))


def agrees(a, b):
    """Whether the error ranges of a and b overlap: the test a reproduced
    phenomenon passes, and the only way quantities are found equal (A0.9)."""
    _same_dimension(a, b, "compare")
    difference = a - b
    return difference.lower <= 0.0 <= difference.upper


def between(a, b):
    """A quantity known only to lie somewhere from a to b, either way round,
    their own ranges included: a moment bracketed by two steps. Continuity puts
    an event between a moment surely before it and one surely after (A0.21)."""
    _same_dimension(a, b, "span")
    low, high = min(a.lower, b.lower), max(a.upper, b.upper)
    middle = 0.5 * low + 0.5 * high
    return _make(middle, a.dimension, _up(max(high - middle, middle - low)))


_DECIMALS = {}  # (significand, place, dimension) -> the one quantity for that decimal


def decimal(text, dimension):
    """The decimal number as written, "14.7", taken as exact: the binary64
    value nearest it, with a radius covering the gap between the two. The gap
    is zero when binary64 holds the decimal exactly, as it holds 20 or 0.5 (A0.10).

    The same decimal is the same number however often it is written, "-9.8"
    or "-9.80": it returns one quantity for it, so that two bodies given it
    fall at one rate, their difference exactly zero (A0.20)."""
    significand, place = _parse_decimal(text)
    while significand and significand % 10 == 0:
        significand, place = significand // 10, place + 1
    key = (significand, place if significand else 0, dimension)
    if key not in _DECIMALS:
        value = float(text)
        _DECIMALS[key] = Quantity(value, dimension, _representation_gap(value, significand, place))
    return _DECIMALS[key]


def quoted(text, dimension):
    """A figure as written, "2.02", standing for every value within half a unit
    of its last digit (2.015 to 2.025), in units of `dimension` (A0.10)."""
    significand, place = _parse_decimal(text)
    value = float(text)
    half_unit = math.nextafter(0.5 * _power_of_ten(place), math.inf)
    return Quantity(
        value, dimension, _up(half_unit + _representation_gap(value, significand, place))
    )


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
    """'-2.25e2' -> (-225, 0): an integer significand and the power of ten of
    its last digit. Text that is no decimal figure, "1e", "+-1", is refused,
    whether or not its number has been seen before (A0.10)."""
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
    """0 if binary64 `value` equals significand * 10**place exactly, else half
    an ulp of `value`, which bounds the gap for a correctly rounded parse."""
    numerator, denominator = value.as_integer_ratio()
    if place >= 0:
        exact = denominator == 1 and numerator == significand * 10**place
    else:
        exact = numerator * 10**-place == significand * denominator
    return 0.0 if exact else _half_ulp(value)
