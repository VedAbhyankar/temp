"""The two arithmetics a system is worked in: binary64 floats for the run, the engine's
proven quantities for every reading.

A system's functions (its places, its potential) are written once, with the operators
and with this module's sin, cos, sqrt, exp, log and vector, and run in either. With
floats, a derivative is taken by a Jet, the dual number a + b e of plain floats; with
quantities, by Tier 5's Dual (A5.18). Either way the derivative is the chain rule
applied exactly, with no step to choose (A10.2). A Jet's tag orders its seed as a
Dual's does: a later seed is the outer one, and treats an earlier seed's jet as a
constant. Arrow is the float run's vector, the same operations as Tier 1's Vector.

Derivation: docs/notes/tier_notes/tier10.md, "Two arithmetics, one system".
"""

TIER = (10, "")  # the tier that introduced this module

import math

from mathematics.quantity import DIMENSIONLESS, Quantity
from mathematics.vector import Vector
from mathematics import calculus
from mathematics.calculus import Dual

_FLOAT_TAGS = [0]


class Jet:
    """A float with its slope along one seed: base + slope e, e^2 = 0 (A10.2). The base
    and the slope may be jets of an earlier seed."""

    __slots__ = ("base", "slope", "tag")

    def __init__(self, base, slope, tag):
        self.base, self.slope, self.tag = base, slope, tag

    def __add__(self, other):
        kind = type(other)
        if kind is float or kind is int:
            return Jet(self.base + other, self.slope, self.tag)
        if kind is not Jet:
            return NotImplemented
        if other.tag == self.tag:
            return Jet(self.base + other.base, self.slope + other.slope, self.tag)
        if other.tag > self.tag:
            return Jet(self + other.base, other.slope, other.tag)
        return Jet(self.base + other, self.slope, self.tag)

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.base, -self.slope, self.tag)

    def __sub__(self, other):
        kind = type(other)
        if kind is float or kind is int:
            return Jet(self.base - other, self.slope, self.tag)
        if kind is not Jet:
            return NotImplemented
        return self + (-other)

    def __rsub__(self, other):
        return Jet(other - self.base, -self.slope, self.tag)

    def __mul__(self, other):
        kind = type(other)
        if kind is float or kind is int:
            return Jet(self.base * other, self.slope * other, self.tag)
        if kind is not Jet:
            return NotImplemented
        if other.tag == self.tag:
            slope = self.slope * other.base + self.base * other.slope
            return Jet(self.base * other.base, slope, self.tag)
        if other.tag > self.tag:
            return Jet(self * other.base, self * other.slope, other.tag)
        return Jet(self.base * other, self.slope * other, self.tag)

    __rmul__ = __mul__

    def __truediv__(self, other):
        kind = type(other)
        if kind is float or kind is int:
            return Jet(self.base / other, self.slope / other, self.tag)
        if kind is not Jet:
            return NotImplemented
        if other.tag == self.tag:
            below = other.base
            slope = (self.slope * below - self.base * other.slope) / (below * below)
            return Jet(self.base / below, slope, self.tag)
        if other.tag > self.tag:
            below = other.base
            return Jet(self / below, -(self * other.slope) / (below * below), other.tag)
        return Jet(self.base / other, self.slope / other, self.tag)

    def __rtruediv__(self, other):
        below = self.base
        return Jet(other / below, -(other * self.slope) / (below * below), self.tag)

    def __pow__(self, exponent):
        if not isinstance(exponent, int):
            return NotImplemented
        result = 1.0
        for _ in range(abs(exponent)):
            result = result * self
        return 1.0 / result if exponent < 0 else result

    @property
    def value(self):
        """The float at the bottom of the nest: the jet's value."""
        base = self.base
        while type(base) is Jet:
            base = base.base
        return base

    def __repr__(self):
        return f"Jet({self.base!r}, slope={self.slope!r}, tag={self.tag})"


class Arrow:
    """A vector of floats or jets, the float run's stand-in for Tier 1's Vector: added,
    scaled, dotted and crossed by the same rules (A1.1, A1.6)."""

    __slots__ = ("components",)

    def __init__(self, *components):
        self.components = components

    @property
    def axes(self):
        return len(self.components)

    def __len__(self):
        return len(self.components)

    def __getitem__(self, axis):
        return self.components[axis]

    def __iter__(self):
        return iter(self.components)

    def __add__(self, other):
        return Arrow(*[a + b for a, b in zip(self.components, other.components)])

    def __sub__(self, other):
        return Arrow(*[a - b for a, b in zip(self.components, other.components)])

    def __neg__(self):
        return Arrow(*(-a for a in self.components))

    def __mul__(self, scale):
        if isinstance(scale, Arrow):
            return NotImplemented
        return Arrow(*[a * scale for a in self.components])

    __rmul__ = __mul__

    def __truediv__(self, scale):
        return Arrow(*(a / scale for a in self.components))

    def dot(self, other):
        total = 0.0
        for a, b in zip(self.components, other.components):
            total = total + a * b
        return total

    def cross(self, other):
        """In a plane the number a_x b_y - a_y b_x; in space the vector (A1.6)."""
        a, b = self.components, other.components
        if len(a) == 2:
            return a[0] * b[1] - a[1] * b[0]
        return Arrow(
            a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
        )

    def magnitude(self):
        return sqrt(self.dot(self))

    def __repr__(self):
        return f"Arrow{self.components!r}"


def vector(*components):
    """A vector of these components: Tier 1's Vector for quantities, an Arrow for floats."""
    kind = type(components[0])
    if kind is float or kind is Jet or not isinstance(components[0], Quantity):
        return Arrow(*components)
    return Vector(*components)


def length(v):
    """|v| = sqrt(v . v) in either arithmetic, its slope carried: Tier 1's magnitude takes
    the root of a quantity and drops a dual's slope (A10.2)."""
    return sqrt(v.dot(v))


def sin(x):
    """sin x, d sin u = cos u du, in either arithmetic (A10.2)."""
    if type(x) is Jet:
        return Jet(sin(x.base), cos(x.base) * x.slope, x.tag)
    if type(x) is float:
        return math.sin(x)
    if isinstance(x, Quantity):
        return calculus.sin(x)
    return math.sin(x)


def cos(x):
    """cos x, d cos u = -sin u du, in either arithmetic (A10.2)."""
    if type(x) is Jet:
        return Jet(cos(x.base), -(sin(x.base) * x.slope), x.tag)
    if type(x) is float:
        return math.cos(x)
    if isinstance(x, Quantity):
        return calculus.cos(x)
    return math.cos(x)


def sqrt(x):
    """The square root, d sqrt u = du / (2 sqrt u), in either arithmetic (A10.2)."""
    if type(x) is Jet:
        root = sqrt(x.base)
        return Jet(root, x.slope / (2.0 * root), x.tag)
    if type(x) is float:
        return math.sqrt(x)
    if isinstance(x, Quantity):
        return calculus.sqrt(x)
    return math.sqrt(x)


def exp(x):
    """e^x, d e^u = e^u du (A10.2). Quantities use Tier 9's proven exp (A9.5)."""
    if type(x) is Jet:
        value = exp(x.base)
        return Jet(value, value * x.slope, x.tag)
    if isinstance(x, Quantity):
        return _proven("exp", x)
    return math.exp(x)


def log(x):
    """ln x, d ln u = du / u (A10.2). Quantities use Tier 9's proven log (A9.5)."""
    if type(x) is Jet:
        return Jet(log(x.base), x.slope / x.base, x.tag)
    if isinstance(x, Quantity):
        return _proven("log", x)
    return math.log(x)


def absolute(x):
    """|x|, d|u| = sign(u) du, in either arithmetic: a kink at zero, so a range that may hold
    zero has no slope and is refused (A1.3 bent: the distances of another metric)."""
    if type(x) is Jet:
        return x if _value(x) >= 0.0 else -x
    if isinstance(x, Quantity):
        if x.value - x.radius > 0.0:
            return x
        if x.value + x.radius < 0.0:
            return -x
        raise ValueError(f"|u| has no slope where u may be zero, as {x!r} may (A1.3)")
    return abs(x)


def larger(a, b):
    """The larger of a and b, the slope of the one taken: refused where the ranges overlap,
    since the slope jumps there (A1.3 bent)."""
    if isinstance(a, Quantity) or isinstance(b, Quantity):
        if a.value - a.radius > b.value + b.radius:
            return a
        if b.value - b.radius > a.value + a.radius:
            return b
        raise ValueError(f"the larger of {a!r} and {b!r} is not decided by their ranges (A1.3)")
    return a if _value(a) >= _value(b) else b


def _value(x):
    return x.value if type(x) is Jet else x


def power(x, exponent):
    """x^a for x > 0 and a real exponent: whole a by products, any other by exp(a ln x) (A10.2).

    A whole exponent n, a plain number or a dimensionless Quantity (not a Dual) of radius
    zero, is n products x x ... x (1 / x^-n for n < 0), each holding x'y' for every pair by
    interval multiplication's inclusion, so the result holds x'^n for every x' in x's range,
    of dimension dim(x)^n.
    Any other exponent: x^a = e^(a ln x) for x > 0. log returns a range holding ln x' for every x'
    in x's range (A9.5); the product a ln x holds a' ln x' for every pair (interval multiplication's
    inclusion); exp holds e^v for every v in it (A9.5). The composition holds x'^a' for every pair.
    log refuses x not surely positive and x with a dimension; exp refuses a dimensioned exponent.
    """
    if isinstance(exponent, Quantity):
        exact = type(exponent) is Quantity and exponent.radius == 0.0
        whole = exact and exponent.value.is_integer()
        if whole and exponent.dimension == DIMENSIONLESS:  # A10.2: an exact whole exponent
            return x ** int(exponent.value)
        return exp(exponent * log(x))  # A9.5: log and exp refuse x <= 0, dim x, dim a
    if float(exponent).is_integer():
        return x ** int(exponent)
    return exp(exponent * log(x))


def rational_power(x, p, q):
    """x^(p/q) for whole p and q > 0, x at or above zero, in either arithmetic (A10.2): the power of a rational
    exponent that a program writes as `^(p/q)`.

    The slope is d u^a = a u^(a - 1) du with a = p/q, carried as a power of the same kind, so u^(3/2) has the slope
    (3/2) u^(1/2), which is zero at u = 0: |v|^3 written (v . v)^(3/2) keeps its first derivative where the body is at
    rest, which sqrt(v . v)^3 loses (the slope of the root is infinite there). A slope that would need u^(a - 1) at
    u = 0 with a < 1 is refused there, as the root's is.
    A quantity's dimension must take the power: each base exponent times p is a multiple of q (m^2/s^2 to the 3/2
    is m^3/s^3), else DimensionError. Its range: for x surely above zero, x^a = e^(a ln x) by Tier 9's proven exp and
    log (A9.5), holding x'^a for every x' in the range; for a range that reaches down to zero and a > 0, the power is
    monotone on it, so it lies between 0 and the upper end's power. A range that may hold a value below zero is
    refused: the power of a negative number is not real for every p/q.
    Where du is exactly zero (every part of the slope zero) and a > 1/2, the slope is zero and u^(a - 1) is not formed.
    The case is u at a double zero (u = v . v at rest: u ~ |v|^2 along every direction, so u^a ~ |v|^(2a), whose slope
    at zero is zero for 2a > 1) or u not depending on the seed at all; it is the second slope of |v|^3 = (v . v)^(3/2)
    at rest, zero as the Hessian 3 (|v| I + v v^T / |v|) is there, which the chain rule would form as 0 times
    u^(-1/2) at u = 0. For a <= 1/2 (sqrt of v . v, which is |v|) the slope at a double zero does not exist and the
    power is refused there."""
    if q <= 0 or int(p) != p or int(q) != q:
        raise ValueError(f"a rational exponent is p/q with whole p and q > 0, not {p}/{q} (A10.2)")
    if p == 0:  # u^0 = 1, its slope zero, at every u (zero included)
        if type(x) is Jet:
            return Jet(rational_power(x.base, 0, q), 0.0 * x.slope, x.tag)
        if isinstance(x, Dual):
            return Dual.of(rational_power(x.base, 0, q), x.slope * 0.0, x.tag)
        return Quantity(1.0) if isinstance(x, Quantity) else 1.0
    if q == 1:
        return x ** int(p)
    a = p / q
    if type(x) is Jet:
        inner = rational_power(x.base, p, q)
        if a > 0.5 and _zero(x.slope):  # du = 0 exactly: the slope is zero, a u^(a - 1) is not needed
            return Jet(inner, x.slope, x.tag)
        return Jet(inner, a * rational_power(x.base, p - q, q) * x.slope, x.tag)
    if isinstance(x, Dual):
        inner = rational_power(x.base, p, q)
        if a > 0.5 and _zero(x.slope):
            return Dual.of(inner, x.slope, x.tag)
        return Dual.of(inner, x.slope * rational_power(x.base, p - q, q) * p / q, x.tag)
    if isinstance(x, Quantity):
        from mathematics.quantity import Dimension, DimensionError
        exponents = (x.dimension.length, x.dimension.time, x.dimension.mass, x.dimension.temperature,
                     x.dimension.current)
        if any((e * p) % q for e in exponents):
            raise DimensionError(f"{x.dimension} to the power {p}/{q} is no dimension (A10.2)")
        length, time, mass, temperature, current = (e * p // q for e in exponents)
        unit = Quantity(1.0, Dimension(length, time, mass=mass, temperature=temperature, current=current))
        magnitude = Quantity.from_ends(x.value, x.lower, x.upper, DIMENSIONLESS)
        if magnitude.lower > 0.0:
            return _proven("exp", _proven("log", magnitude) * p / q) * unit
        if magnitude.lower == 0.0 and a > 0:
            top = _proven("exp", _proven("log", Quantity(magnitude.upper)) * p / q) if magnitude.upper > 0 else None
            upper = top.upper if top is not None else 0.0
            value = math.pow(magnitude.value, a) if magnitude.value > 0 else 0.0
            return Quantity.from_ends(min(max(value, 0.0), upper), 0.0, upper, DIMENSIONLESS) * unit
        raise ValueError(f"{x!r} to the power {p}/{q}: the range may hold a value below zero, or zero to a power "
                         f"below one (A10.2)")
    x = float(x)
    if x < 0.0 or (x == 0.0 and a < 0):
        raise ValueError(f"{x!r} to the power {p}/{q} is not a real number at this point (A10.2)")
    return 0.0 if x == 0.0 else math.pow(x, a)


def _zero(x):
    """Whether x, a float, a jet or a quantity (a Dual's slope among them), is exactly zero in every part."""
    if type(x) is Jet:
        return _zero(x.base) and _zero(x.slope)
    if isinstance(x, Dual):
        return _zero(x.base) and _zero(x.slope)
    if isinstance(x, Quantity):
        return x.value == 0.0 and x.lower == 0.0 and x.upper == 0.0
    if hasattr(x, "components"):
        return all(_zero(c) for c in x.components)
    return x == 0.0


def _proven(name, x):
    """exp or log of a quantity, by Tier 9's proven functions when they are present."""
    if isinstance(x, Dual):
        inner = _proven(name, x.base)
        slope = inner * x.slope if name == "exp" else x.slope / x.base
        return Dual.of(inner, slope, x.tag)
    try:
        from mathematics import functions  # Tier 9's proven exp and log
    except ImportError as missing:
        raise NotImplementedError(
            f"{name} of a quantity needs Tier 9's proven {name}, which is still to be built"
        ) from missing
    return getattr(functions, name)(x)


def new_tag(proven):
    """A tag for a new seed, larger than every one before it in its arithmetic (A5.18)."""
    if proven:
        return calculus._new_tag()
    _FLOAT_TAGS[0] += 1
    return _FLOAT_TAGS[0]


def seeded(value, slope, tag):
    """value + slope e along the seed `tag`: a Dual for a quantity, a Jet for a float."""
    if isinstance(value, Quantity):
        if not isinstance(slope, Quantity):
            slope = Quantity(float(slope), DIMENSIONLESS)
        return Dual.of(value, slope, tag)
    return Jet(value, slope, tag)


def slope(value, tag, per=None):
    """The slope of `value` along the seed `tag`: zero where it does not depend on it, of
    the value's dimension over `per`'s (a dimension) in the proven arithmetic."""
    kind = type(value)
    if kind is Jet:
        return value.slope if value.tag == tag else 0.0
    if kind is float:
        return 0.0
    if kind is Arrow:
        return Arrow(*(slope(c, tag) for c in value.components))
    if isinstance(value, Dual) and value.tag == tag:
        return value.slope
    if isinstance(value, Quantity):
        return 0.0 * (value.dimension / (per or DIMENSIONLESS))
    if isinstance(value, (Vector, Arrow)):
        return vector(*(slope(c, tag, per) for c in value))
    return 0.0


def is_proven(value):
    """Whether `value`, a number or a list of them, belongs to the proven arithmetic."""
    while isinstance(value, (list, tuple)):
        value = value[0]
    return isinstance(value, (Quantity, Vector))


class Parameters:
    """A system's named parameters in one arithmetic: p.length, p.mass. Quantities in the
    proven arithmetic; their middles, as floats, in the run's (A10.10)."""

    def __init__(self, values, proven):
        for name, value in values.items():
            if not proven:
                value = _middle(value)
            object.__setattr__(self, name, value)
        object.__setattr__(self, "proven", proven)

    def __setattr__(self, name, value):
        raise AttributeError("a system's parameters are set when it is built")


def _middle(value):
    """A quantity's middle as a float, a vector's as an Arrow; a plain number as itself."""
    if isinstance(value, Quantity):
        return value.value
    if isinstance(value, Vector):
        return Arrow(*(c.value for c in value))
    return value
