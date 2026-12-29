"""How the compiler prints a number: the three numbers of a range (K3) and the coherent unit of a value (K4).

K3. A value prints as repr writes it. A range of no width whose decimal is not exact prints `V (exactly)`. Any other
range prints `V (L to U)`: L is the shortest decimal that rounds down to the lower end, U the shortest that rounds up
to the upper end. Read back with directed rounding, L and U give the same two binary64 numbers. The search for L takes,
for k = 1, 2, ..., the least multiple of 10^(e - k + 1) at or above the end (e its decade); the first that lies below
the next binary64 number is the shortest decimal. The arithmetic is exact (Fraction). A zero end prints with its sign.

K4. A value prints in the coherent SI unit of its dimension: N, J, W, C, V or T where one is named, else kg, m, s, A,
K with the positive powers above one slash (`m/s^2`, `kg/(m s^2)`, `1/(m s)`). An angle exponent is the power of rad,
written after the SI units (`m rad/s`).
"""

import math
from fractions import Fraction

from mathematics.core.quantity import Dimension

_MAX_DIGITS = 17  # section 8.2: the shortest decimal in each interval has at most 17 significant digits


def _same(x, y):
    """Bit for bit equality of two finite binary64 numbers (the sign of zero counts)."""
    return x == y and math.copysign(1.0, x) == math.copysign(1.0, y)


def _check_finite(*numbers):
    for x in numbers:
        if not isinstance(x, float) or not math.isfinite(x):
            raise ValueError(f"the printer takes finite binary64 numbers, not {x!r}")


def _decade(a):
    """e with 10^e <= a < 10^(e+1), for a positive rational a, exactly."""
    e = math.floor(math.log10(float(a)))
    while Fraction(10) ** e > a:
        e -= 1
    while Fraction(10) ** (e + 1) <= a:
        e += 1
    return e


def _smallest_from(a, b):
    """The shortest decimal d with a <= d < b (b None: no bound), the one nearest a. As (n, p): d = n 10^p."""
    e = _decade(a)
    for k in range(1, _MAX_DIGITS + 1):
        p = e - k + 1
        unit = Fraction(10) ** p
        n = math.ceil(a / unit)
        if b is None or n * unit < b:
            return _strip(n, p)
    raise RuntimeError("no decimal of 17 digits in the interval: the section 8.2 bound is broken")


def _largest_to(a, b):
    """The shortest decimal d with a < d <= b, the one nearest b. Positive b; a may be zero. As (n, p)."""
    e = _decade(b)
    for k in range(1, _MAX_DIGITS + 1):
        p = e - k + 1
        unit = Fraction(10) ** p
        n = math.floor(b / unit)
        if n * unit > a:
            return _strip(n, p)
    raise RuntimeError("no decimal of 17 digits in the interval: the section 8.2 bound is broken")


def _strip(n, p):
    """n 10^p with the trailing zeros of n moved into p, so the digits are the significant ones."""
    while n % 10 == 0:
        n //= 10
        p += 1
    return n, p


def _render(negative, n, p):
    """n 10^p in the layout of repr: fixed notation for decimal points between 10^-4 and 10^16, else
    scientific with a signed two-digit exponent (repr(1e-05) is '1e-05', repr(1e16) is '1e+16')."""
    digits = str(n)
    decpt = len(digits) + p
    if -4 < decpt <= 16:
        if decpt <= 0:
            body = "0." + "0" * (-decpt) + digits
        elif decpt >= len(digits):
            body = digits + "0" * (decpt - len(digits)) + ".0"
        else:
            body = digits[:decpt] + "." + digits[decpt:]
    else:
        exponent = decpt - 1
        mantissa = digits[0] + ("." + digits[1:] if len(digits) > 1 else "")
        body = f"{mantissa}e{'+' if exponent >= 0 else '-'}{abs(exponent):02d}"
    return ("-" if negative else "") + body


def _lower_end(x):
    """L: the shortest decimal that reads down to the binary64 number x (x nonzero)."""
    if x > 0:
        upper = math.nextafter(x, math.inf)
        b = None if math.isinf(upper) else Fraction(upper)
        return _render(False, *_smallest_from(Fraction(x), b))
    m = -x  # the decimals in [x, next(x)) are -e for e in (previous(m), m]
    return _render(True, *_largest_to(Fraction(math.nextafter(m, 0.0)), Fraction(m)))


def _upper_end(x):
    """U: the shortest decimal that reads up to the binary64 number x (x nonzero)."""
    if x > 0:
        return _render(False, *_largest_to(Fraction(math.nextafter(x, 0.0)), Fraction(x)))
    m = -x  # the decimals in (previous(x), x] are -e for e in [m, next(m))
    upper = math.nextafter(m, math.inf)
    b = None if math.isinf(upper) else Fraction(upper)
    return _render(True, *_smallest_from(Fraction(m), b))


def _end(x, side):
    if x == 0.0:
        return repr(x)  # a signed zero keeps its sign (section 8.2 is silent on it; see the module note)
    return _lower_end(x) if side == "lower" else _upper_end(x)


def print_range(lower, value, upper):
    """The three numbers of a range with no cause, as K3 prints them.

    The value alone and exact prints as repr alone; the value alone and not exact prints `V (exactly)`; any
    other range prints `V (L to U)`."""
    _check_finite(lower, value, upper)
    if not (lower <= value <= upper):
        raise ValueError(f"the range {lower!r} to {upper!r} does not hold the value {value!r} (E424)")
    text = repr(value)
    if _same(lower, value) and _same(upper, value):
        return text if Fraction(text) == Fraction(value) else f"{text} (exactly)"
    return f"{text} ({_end(lower, 'lower')} to {_end(upper, 'upper')})"


_NAMED = {  # (mass, length, time, current, temperature) -> the named unit (K4, D1)
    (1, 1, -2, 0, 0): "N",
    (1, 2, -2, 0, 0): "J",
    (1, 2, -3, 0, 0): "W",
    (0, 0, 1, 1, 0): "C",
    (1, 2, -3, -1, 0): "V",
    (1, 0, -2, -1, 0): "T",
}


def _power(symbol, exponent):
    return symbol if exponent == 1 else f"{symbol}^{exponent}"


def coherent_unit(dimension, *, angle=0):
    """The coherent SI unit of a value with no cause, as K4 prints it (the module note has the rule).

    `angle` is the angle exponent k of S10 (True counts as 1). The radian is written after the SI units in the
    numerator, as types.py writes it (`m rad/s`); a dimensionless angle is `rad`, and an angle of power -1 is `1/rad`."""
    if not isinstance(dimension, Dimension):
        raise TypeError(f"coherent_unit takes a Dimension, not {dimension!r}")
    angle = int(angle)
    key = (dimension.mass, dimension.length, dimension.time, dimension.current, dimension.temperature)
    named = _NAMED.get(key) if angle == 0 else None
    if named is not None:
        return named
    units = (("kg", key[0]), ("m", key[1]), ("s", key[2]), ("A", key[3]), ("K", key[4]), ("rad", angle))
    above = [_power(symbol, e) for symbol, e in units if e > 0]
    below = [_power(symbol, -e) for symbol, e in units if e < 0]
    if not below:
        return " ".join(above)
    if not above:
        return "1/" + below[0] if len(below) == 1 else "1/(" + " ".join(below) + ")"
    if len(below) == 1:
        return " ".join(above) + "/" + below[0]
    return " ".join(above) + "/(" + " ".join(below) + ")"
