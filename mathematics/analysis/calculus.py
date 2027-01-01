"""Vector calculus by dual numbers, each derivative exact within its range (A5.18).

The gradient of a scalar field, and the divergence and the curl of a vector field. A
dual number a + b e, with e^2 = 0, carries a value and its slope together. Each operation
on duals applies the rule of its derivative (the sum, product and quotient rules below), so
a function written for quantities gives its slope at a place with no formula of its own.
Its base and its slope may be duals of an earlier seed, so a derivative can be
differentiated again: a gradient of a gradient gives the second derivatives.

Derivation: docs/notes/tier_notes/tier5.md, "The potential, the field and the force".
"""

TIER = (5, "")  # the tier that introduced this module

from mathematics.core import quantity as q
from mathematics.core.quantity import DIMENSIONLESS, IndeterminateError, Quantity, require
from mathematics.special import angles
from mathematics.geometry.vector import Vector

_LAST_TAG = [0]  # A5.18: the last seed's tag; each new seed's is one more
_ONE, _ZERO = Quantity(1.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS)


class Dual(Quantity):
    """A dual number base + slope e: a quantity with its slope along one seeded axis (A5.18).

    Its range is the base's, so a dual is also a quantity and runs through any function that
    takes one.

    tag: the seed's number, larger for a later seed; base and slope may each be a dual of an
    earlier seed.
    """

    __slots__ = ("base", "slope", "tag")

    @staticmethod
    def of(value, slope, tag):
        """The dual with this `value` as its base and this `slope`, of the seed `tag`."""
        dual = _new_dual(Dual)
        _q_set_val(dual, value.value + 0.0)
        _q_set_dim(dual, value.dimension)
        _q_set_lo(dual, value.lower + 0.0)
        _q_set_hi(dual, value.upper + 0.0)
        _set_base(dual, value)
        _set_slope(dual, slope)
        _set_tag(dual, tag)
        return dual

    def _meets(self, other):
        """How `other` enters an operation with this dual (A5.18).

        - "same": a dual of this seed;
        - "later": a dual of a later seed, whose operation is used, this one a constant to it;
        - "constant": anything else, of slope zero along this seed.
        """
        if type(other) is Dual or isinstance(other, Dual):
            if other.tag == self.tag:
                return "same"
            if other.tag > self.tag:
                return "later"
        return "constant"

    def __add__(self, other):
        """(a + a' e) + (b + b' e) = (a + b) + (a' + b') e; a constant adds to the base alone."""
        if type(other) is Dual:
            ot, st = other.tag, self.tag
            if ot == st:
                return Dual.of(self.base + other.base, self.slope + other.slope, st)
            if ot > st:  # Python tries no reflected method between two duals
                return other.__radd__(self)
            return Dual.of(self.base + other, self.slope, st)
        return Dual.of(self.base + other, self.slope, self.tag)

    __radd__ = __add__

    def __neg__(self):
        """-(a + a' e) = -a - a' e"""
        return Dual.of(-self.base, -self.slope, self.tag)

    def __sub__(self, other):
        """The difference, as the sum with the negative of `other`."""
        if other is self:  # A0.20: one number less itself is exactly zero, slope and all
            return Dual.of(self.base - self.base, self.slope - self.slope, self.tag)
        if type(other) is Dual:
            ot, st = other.tag, self.tag
            if ot == st:
                return Dual.of(self.base - other.base, self.slope - other.slope, st)
            if ot > st:
                return (-other).__radd__(self)
            return Dual.of(self.base - other, self.slope, st)
        return Dual.of(self.base - other, self.slope, self.tag)

    def __rsub__(self, other):
        """A constant less this dual."""
        return (-self) + other

    def __mul__(self, other):
        """The product rule: (a + a' e)(b + b' e) = a b + (a' b + a b') e.

        A constant scales the base and the slope alike.
        """
        if type(other) is Dual:
            ot, st = other.tag, self.tag
            if ot == st:  # (a + a'e)(b + b'e) = a b + (a' b + a b') e
                sb, ob = self.base, other.base
                return Dual.of(sb * ob, self.slope * ob + sb * other.slope, st)
            if ot > st:
                return other.__rmul__(self)
            return Dual.of(self.base * other, self.slope * other, st)
        if isinstance(other, Vector):
            return NotImplemented
        return Dual.of(self.base * other, self.slope * other, self.tag)

    __rmul__ = __mul__

    def __truediv__(self, other):
        """The quotient rule: (a / b)' = (a' b - a b') / b^2; a constant divides both."""
        if type(other) is Dual:
            ot, st = other.tag, self.tag
            if ot == st:  # (a / b)' = (a' b - a b') / b^2
                below = other.base
                slope = (self.slope * below - self.base * other.slope) / (below * below)
                return Dual.of(self.base / below, slope, st)
            if ot > st:
                return other.__rtruediv__(self)
            return Dual.of(self.base / other, self.slope / other, st)
        return Dual.of(self.base / other, self.slope / other, self.tag)

    def __rtruediv__(self, other):
        """A constant over this dual."""
        below = self.base  # (c / b)' = -c b' / b^2, c a constant along this seed
        return Dual.of(other / below, -(other * self.slope) / (below * below), self.tag)

    def __abs__(self):
        """|x| as x or -x, by the sign of its range; refused where the range holds zero."""
        if self.lower <= 0.0 <= self.upper:
            raise IndeterminateError(
                f"a size |x| has no slope where x may be zero, and x here is "
                f"{self.value:g} ± {self.radius:.2g} {self.dimension}"
            )
        return self if self.value > 0.0 else -self

    def __repr__(self):
        """The base, the slope and the seed's tag."""
        return f"Dual({self.base!r}, slope={self.slope!r}, tag={self.tag})"


_new_dual = object.__new__
_q_set_val = q._set_val
_q_set_dim = q._set_dim
_q_set_lo = q._set_lo
_q_set_hi = q._set_hi
_set_base = Dual.base.__set__
_set_slope = Dual.slope.__set__
_set_tag = Dual.tag.__set__


def sqrt(x):
    """The square root of a quantity or a dual, at every level of a nested dual (A5.18).

    d sqrt(u) = du / (2 sqrt(u))
    """
    if isinstance(x, Dual):
        root = sqrt(x.base)
        if _nil(x.base) and _nil(x.slope):  # rule 6.3.9: a least value of 0, its slopes 0
            return Dual.of(root, x.slope / Quantity(1.0, x.base.dimension.root()), x.tag)
        return Dual.of(root, x.slope / (2.0 * root), x.tag)
    return q.sqrt(x)


def _nil(x):
    """Whether a quantity, or the value at the bottom of a dual, is exactly 0."""
    while isinstance(x, Dual):
        x = x.base
    return x.lower == 0.0 and x.upper == 0.0


def sin(x):
    """The sine of an angle or a dual, at every level of a nested dual (A5.18, A1.9).

    d sin u = cos u du
    """
    if isinstance(x, Dual):
        return Dual.of(sin(x.base), cos(x.base) * x.slope, x.tag)
    return _series(x, "sin")


def cos(x):
    """The cosine of an angle or a dual, at every level of a nested dual (A5.18, A1.9).

    d cos u = -sin u du
    """
    if isinstance(x, Dual):
        return Dual.of(cos(x.base), -(sin(x.base) * x.slope), x.tag)
    return _series(x, "cos")


# (function, value, radius) -> its range: a nested dual asks for each many times
_SERIES = {}
_TURN = 2.0 * angles.PI


def _series(angle, name):
    """Tier 1's series for sin or cos of the angle less its whole turns (A1.8, A1.9).

    The turns are taken with pi's own range, so the reduced range holds the exact remainder.
    """
    require(angle, DIMENSIONLESS, "an angle")  # A1.9
    outward = q._OUTWARD[0]
    key = (name, angle.lower, angle.upper, outward)
    if key not in _SERIES:
        if len(_SERIES) > 4096:
            _SERIES.clear()
        turns = round(angle.value / _TURN.value)
        reduced = angle - turns * _TURN if turns else angle
        _SERIES[key] = (angles.sin if name == "sin" else angles.cos)(reduced)
    return _SERIES[key]


def _new_tag():
    """A tag for a new seed, larger than every tag before it (A5.18)."""
    _LAST_TAG[0] += 1
    return _LAST_TAG[0]


def _seeded(x, axis, tag):
    """The place x + e u_axis, each component a dual of the seed `tag` (A5.18).

    Component `axis` has slope 1 and the others slope 0, so the slope of f at this place is
    df/dx_axis.
    """
    return Vector(
        *(Dual.of(c, _ONE if k == axis else _ZERO, tag) for k, c in enumerate(x.components))
    )


def _slope(value, tag, x):
    """A function's slope along the seed `tag`, read from its value.

    A value that is no dual of this seed does not depend on the seed's axis, so its slope is
    zero, in the units of value per unit of length.
    """
    if isinstance(value, Dual) and value.tag == tag:
        return value.slope
    return 0.0 * (value.dimension / x.dimension)


def partial(f, x, axis):
    """df/dx_axis at the place x, from one evaluation of f (A5.18).

    Of a scalar field a quantity; of a vector field a vector of its components' partials.
    """
    if not isinstance(x, Vector):
        raise TypeError(f"a field is differentiated at a place, a vector, not {x!r}")
    tag = _new_tag()
    value = f(_seeded(x, axis, tag))
    if isinstance(value, Vector):
        return Vector(*(_slope(c, tag, x) for c in value.components))
    return _slope(value, tag, x)


def gradient(f, x):
    """The gradient of a scalar field f at the place x (A5.18).

    grad f = (df/dx_1, ..., df/dx_n)
    """
    if not isinstance(x, Vector):
        raise TypeError(f"a gradient is taken at a place, a vector, not {x!r}")
    return Vector(*(partial(f, x, axis) for axis in range(x.axes)))


def divergence(F, x):
    """The divergence of a vector field F at the place x (A5.18).

    div F = dF_1/dx_1 + ... + dF_n/dx_n
    """
    if not isinstance(x, Vector):
        raise TypeError(f"a divergence is taken at a place, a vector, not {x!r}")
    total = None
    for axis in range(x.axes):
        term = partial(F, x, axis)[axis]
        total = term if total is None else total + term
    return total


def curl(F, x):
    """The curl of a vector field F at the place x, in two axes or three (A5.18, A5.19).

    2 axes: dF_y/dx - dF_x/dy
    3 axes: (dF_z/dy - dF_y/dz, dF_x/dz - dF_z/dx, dF_y/dx - dF_x/dy)
    d axes above 3, where a universe bends A1.14: the d(d - 1)/2 parts dF_j/dx_i - dF_i/dx_j,
    i < j, of the exterior derivative of F, of which the curl in three axes is the dual; all
    zero where F is a gradient, since second partial derivatives commute.
    """
    if not isinstance(x, Vector):
        raise TypeError(f"a curl is taken at a place, a vector, not {x!r}")
    if x.axes < 2:  # A1.14: a curl needs two axes at least
        raise ValueError(f"a curl is taken in two axes or more, not {x.axes}")
    by_axis = [partial(F, x, axis) for axis in range(x.axes)]  # by_axis[j][i] = dF_i/dx_j
    if x.axes > 3:  # A1.14 bent: the exterior derivative's parts, one per pair of axes
        pairs = [(i, j) for i in range(x.axes) for j in range(i + 1, x.axes)]
        return Vector(*(by_axis[i][j] - by_axis[j][i] for i, j in pairs))
    if x.axes == 2:
        return by_axis[0][1] - by_axis[1][0]
    return Vector(
        by_axis[1][2] - by_axis[2][1],
        by_axis[2][0] - by_axis[0][2],
        by_axis[0][1] - by_axis[1][0],
    )
