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

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.geometry.vector import Vector
from mathematics.analysis import calculus
from mathematics.analysis.calculus import Dual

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
        a = self.components
        b = other.components
        n = len(a)
        if n == 2:
            return Arrow(a[0] + b[0], a[1] + b[1])
        if n == 3:
            return Arrow(a[0] + b[0], a[1] + b[1], a[2] + b[2])
        return Arrow(*[x + y for x, y in zip(a, b)])

    def __sub__(self, other):
        a = self.components
        b = other.components
        n = len(a)
        if n == 2:
            return Arrow(a[0] - b[0], a[1] - b[1])
        if n == 3:
            return Arrow(a[0] - b[0], a[1] - b[1], a[2] - b[2])
        return Arrow(*[x - y for x, y in zip(a, b)])

    def __neg__(self):
        a = self.components
        n = len(a)
        if n == 2:
            return Arrow(-a[0], -a[1])
        if n == 3:
            return Arrow(-a[0], -a[1], -a[2])
        return Arrow(*(-x for x in a))

    def __mul__(self, scale):
        if type(scale) is Arrow:
            return NotImplemented
        a = self.components
        n = len(a)
        if n == 2:
            return Arrow(a[0] * scale, a[1] * scale)
        if n == 3:
            return Arrow(a[0] * scale, a[1] * scale, a[2] * scale)
        return Arrow(*[x * scale for x in a])

    __rmul__ = __mul__

    def __truediv__(self, scale):
        a = self.components
        n = len(a)
        if n == 2:
            return Arrow(a[0] / scale, a[1] / scale)
        if n == 3:
            return Arrow(a[0] / scale, a[1] / scale, a[2] / scale)
        return Arrow(*(x / scale for x in a))

    def dot(self, other):
        a = self.components
        b = other.components
        n = len(a)
        if n == 2:
            return a[0] * b[0] + a[1] * b[1]
        if n == 3:
            return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
        total = 0.0
        for x, y in zip(a, b):
            total = total + x * y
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
    the root of a quantity and drops a dual's slope (A10.2).

    At v = 0, |v| has a corner: its subgradients are the vectors of length at most 1, and the
    least of them, 0, is taken, with no further slope (specification rule 6.3.9). Where a
    proven range of v may hold 0, the slope n . dv, |n| <= 1, lies in [-|dv|, |dv|]."""
    squared = v.dot(v)
    at = _primal(squared)
    if isinstance(at, Quantity):
        if at.upper == 0.0:  # rule 6.3.9: at rest exactly
            return calculus.sqrt(at)
        if at.lower <= 0.0 and isinstance(squared, Dual):
            return _cone(v, squared)
    elif at == 0.0:  # rule 6.3.9
        return 0.0
    return sqrt(squared)


def _primal(x):
    """The value at the bottom of a nest of jets or duals: what every slope is taken of."""
    while type(x) is Jet or isinstance(x, Dual):
        x = x.base
    return x


def _cone(v, squared):
    """|v| where the range of v may hold 0 (rule 6.3.9): the value's range, and the slope n . dv for every unit or
    shorter n, so within |dv| of zero. A second slope has no bound there and is refused."""
    total = None
    for c in v.components:
        if isinstance(c, Dual) and c.tag == squared.tag:
            if isinstance(c.base, Dual) or isinstance(c.slope, Dual):
                raise ValueError("|v| has no bounded second slope where v may be 0 (rule 6.3.9)")
            part = c.slope * c.slope
            total = part if total is None else total + part
    u = squared.base  # v . v >= 0: its range's foot below 0 is the rounding of the products
    u = Quantity.from_ends(max(u.value, 0.0), max(u.lower, 0.0), max(u.upper, 0.0), u.dimension)
    root = calculus.sqrt(u)
    reach = calculus.sqrt(total).upper
    slope = Quantity.from_ends(0.0, -reach, reach, total.dimension.root())
    return Dual.of(root, slope, squared.tag)


def rational_power(x, p, q=1):
    """x^(p/q), p/q in lowest terms with q > 0, in either arithmetic (rule 5.3); d u^r = r u^(r-1) du (A10.2).

    At u = 0 with du = 0 (a least value of u) every slope is 0; with du != 0 and r >= 1 the rule
    r u^(r-1) du holds, and with r < 1 the slope is unbounded and refused (rule 6.3.9)."""
    if q == 1 and (type(x) is not Jet and not isinstance(x, Dual)):
        return x**p
    if type(x) is Jet or isinstance(x, Dual):
        base = x.base
        value = rational_power(base, p, q)
        low = _primal(base)
        zero = low == 0.0 if not isinstance(low, Quantity) else low.upper == 0.0 and low.lower == 0.0
        if zero:
            flat = _primal(x.slope)
            flat = flat == 0.0 if not isinstance(flat, Quantity) else flat.upper == 0.0 and flat.lower == 0.0
            if flat:
                slope = x.slope * 0.0
            elif 0 < p < q:
                raise ValueError(f"u^({p}/{q}) has an unbounded slope at u = 0 (rule 6.3.9)")
            else:
                slope = rational_power(base, p - q, q) * x.slope * float(p) / float(q)
        else:
            slope = value / base * x.slope * float(p) / float(q)
        return Jet(value, slope, x.tag) if type(x) is Jet else Dual.of(value, slope, x.tag)
    if isinstance(x, Quantity):
        from mathematics.special import functions  # Tier 9's proven exp and log
        return functions.rational_power(x, p, q)
    if q == 2:
        return math.sqrt(x) ** p
    return math.pow(x, p / q)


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
        if _primal(x.base) == 0.0 and _primal(x.slope) == 0.0:  # A10.2: a least value of 0 (rule 6.3.9)
            return Jet(root, x.slope * 0.0, x.tag)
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
        if x.lower > 0.0:
            return x
        if x.upper < 0.0:
            return -x
        raise ValueError(f"|u| has no slope where u may be zero, as {x!r} may (A1.3)")
    return abs(x)


def larger(a, b):
    """The larger of a and b, the slope of the one taken: refused where the ranges overlap,
    since the slope jumps there (A1.3 bent)."""
    if isinstance(a, Quantity) or isinstance(b, Quantity):
        qa = a if isinstance(a, Quantity) else Quantity(float(a))
        qb = b if isinstance(b, Quantity) else Quantity(float(b))
        if qa.lower > qb.upper:
            return a
        if qb.lower > qa.upper:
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


def _proven(name, x):
    """exp or log of a quantity, by Tier 9's proven functions when they are present."""
    if isinstance(x, Dual):
        inner = _proven(name, x.base)
        slope = inner * x.slope if name == "exp" else x.slope / x.base
        return Dual.of(inner, slope, x.tag)
    try:
        from mathematics.special import functions  # Tier 9's proven exp and log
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
    kind = type(value)
    if kind is float or kind is Jet or kind is int:
        return Jet(value, slope, tag)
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
