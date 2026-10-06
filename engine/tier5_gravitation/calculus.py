"""Vector calculus by dual numbers: the gradient of a scalar field, and the
divergence and the curl of a vector field, each exact within its range (A5.18).

A field is a function of a place. A scalar field gives one number at each place:
the potential phi(x), in J/kg. A vector field gives a vector at each place: the
field g(x), in m/s^2. The engine differentiates such a function forward, in its
own interval arithmetic. A dual number a + b e, with e^2 = 0, carries a value a
and its slope b together: (a + b e)(c + d e) = a c + (a d + b c) e, and every
function applied to it applies the chain rule on the way, each rounding counted.
Seeding the place along one axis, x + e u_k (u_k the unit vector of axis k), and
evaluating the function there gives the function and its partial derivative
along x_k in one pass: no difference quotient, no step to choose, no error to
guess. Of a field f:

- the gradient, grad f = (df/dx_1, ..., df/dx_n): a vector field, of dimension
  f's over a length. The field of a potential is g = -grad phi;
- the divergence, div F = dF_1/dx_1 + ... + dF_n/dx_n: a scalar field, what a
  small box at x lets out per unit volume;
- the curl: in two axes the number dF_y/dx - dF_x/dy, in three the vector
  (dF_z/dy - dF_y/dz, dF_x/dz - dF_z/dx, dF_y/dx - dF_x/dy). By Stokes's theorem
  a field's circulation round a small loop, the integral of F . dl, is its curl
  times the loop's area: for a force, the work it does round the loop.

Each seed has a tag, drawn in order, so a later seed's tag is larger. A dual's
value (its base) and its slope may themselves be duals of an earlier seed: so a
field computed by differentiating, as -grad phi is, can be differentiated again,
and its curl and divergence carry second derivatives of phi, exact within their
ranges. Where a dual of an earlier seed meets one of a later seed, the later
treats the earlier as a constant, so derivatives along different seeds never mix
(A5.18).
"""

from engine.tier0_kinematics_scalar import quantity as q
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, IndeterminateError, Quantity
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector

_LAST_TAG = [0]  # A5.18: the last seed's tag; each new seed's is one more
_ONE, _ZERO = Quantity(1.0, DIMENSIONLESS), Quantity(0.0, DIMENSIONLESS)


class Dual(Quantity):
    """A quantity with its slope along one seeded coordinate, d(value)/dx_k: the
    dual number base + slope e (A5.18). Its tag names the seed. Its base and its
    slope are quantities, and either may be a dual of an earlier seed."""

    __slots__ = ("base", "slope", "tag")

    @staticmethod
    def of(value, slope, tag):
        dual = object.__new__(Dual)
        q._set(dual, value.value, value.dimension, value.radius)
        object.__setattr__(dual, "base", value)
        object.__setattr__(dual, "slope", slope)
        object.__setattr__(dual, "tag", tag)
        return dual

    def _meets(self, other):
        """How `other` enters an operation with this dual (A5.18): "same", a dual of
        this seed; "later", a dual of a later seed, to which this one is a constant,
        so the later one's operation is used; or "constant", anything else, whose
        slope along this seed is zero."""
        if isinstance(other, Dual):
            if other.tag == self.tag:
                return "same"
            if other.tag > self.tag:
                return "later"
        return "constant"

    def __add__(self, other):
        meets = self._meets(other)
        if meets == "later":  # Python tries no reflected method between two duals
            return other.__radd__(self)
        if meets == "same":
            return Dual.of(self.base + other.base, self.slope + other.slope, self.tag)
        return Dual.of(self.base + other, self.slope, self.tag)

    __radd__ = __add__

    def __neg__(self):
        return Dual.of(-self.base, -self.slope, self.tag)

    def __sub__(self, other):
        if other is self:  # A0.20: one number less itself is exactly zero, slope and all
            return Dual.of(self.base - self.base, self.slope - self.slope, self.tag)
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        if isinstance(other, Vector):
            return NotImplemented
        meets = self._meets(other)
        if meets == "later":
            return other.__rmul__(self)
        if meets == "same":  # (a + a'e)(b + b'e) = a b + (a' b + a b') e
            slope = self.slope * other.base + self.base * other.slope
            return Dual.of(self.base * other.base, slope, self.tag)
        return Dual.of(self.base * other, self.slope * other, self.tag)

    __rmul__ = __mul__

    def __truediv__(self, other):
        meets = self._meets(other)
        if meets == "later":
            return other.__rtruediv__(self)
        if meets == "same":  # (a / b)' = (a' b - a b') / b^2
            below = other.base
            slope = (self.slope * below - self.base * other.slope) / (below * below)
            return Dual.of(self.base / below, slope, self.tag)
        return Dual.of(self.base / other, self.slope / other, self.tag)

    def __rtruediv__(self, other):
        below = self.base  # (c / b)' = -c b' / b^2, c a constant along this seed
        return Dual.of(other / below, -(other * self.slope) / (below * below), self.tag)

    def __abs__(self):
        if self.lower <= 0.0 <= self.upper:
            raise IndeterminateError(
                f"a size |x| has no slope where x may be zero, and x here is "
                f"{self.value:g} ± {self.radius:.2g} {self.dimension}"
            )
        return self if self.value > 0.0 else -self

    def __repr__(self):
        return f"Dual({self.base!r}, slope={self.slope!r}, tag={self.tag})"


def sqrt(x):
    """The square root of a quantity or of a dual number, d sqrt(u) = du / (2 sqrt(u)),
    at every level of a nested dual (A5.18)."""
    if isinstance(x, Dual):
        root = sqrt(x.base)
        return Dual.of(root, x.slope / (2.0 * root), x.tag)
    return q.sqrt(x)


def sin(x):
    """The sine of an angle or of a dual number, d sin u = cos u du, at every level of a
    nested dual (A5.18). An angle is first reduced by whole turns (A1.9)."""
    if isinstance(x, Dual):
        return Dual.of(sin(x.base), cos(x.base) * x.slope, x.tag)
    return _series(x, "sin")


def cos(x):
    """The cosine of an angle or of a dual number, d cos u = -sin u du, at every level of
    a nested dual (A5.18). An angle is first reduced by whole turns (A1.9)."""
    if isinstance(x, Dual):
        return Dual.of(cos(x.base), -(sin(x.base) * x.slope), x.tag)
    return _series(x, "cos")


_SERIES = {}  # (function, value, radius) -> its range: a nested dual asks for each many times
_TURN = 2.0 * angles.PI


def _series(angle, name):
    """Tier 1's series for sin or cos (A1.8), of the angle less its whole turns: the turns
    are taken with pi's own range, so the reduced range holds the exact remainder (A1.9)."""
    key = (name, angle.value, angle.radius)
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
    """The place x + e u_axis: each component a dual of the seed `tag`, its slope
    one along `axis` and zero along every other (A5.18)."""
    return Vector(
        *(Dual.of(c, _ONE if k == axis else _ZERO, tag) for k, c in enumerate(x.components))
    )


def _slope(value, tag, x):
    """A function's slope along the seed `tag`, read from its value: zero, of the
    value's dimension over x's, where the value does not depend on the seed."""
    if isinstance(value, Dual) and value.tag == tag:
        return value.slope
    return 0.0 * (value.dimension / x.dimension)


def partial(f, x, axis):
    """df/dx_axis at the place x, exact within its range (A5.18): of a scalar field
    a quantity, of a vector field the vector of its components' partials, each of
    dimension f's over x's. One evaluation of f, at x seeded along the axis."""
    if not isinstance(x, Vector):
        raise TypeError(f"a field is differentiated at a place, a vector, not {x!r}")
    tag = _new_tag()
    value = f(_seeded(x, axis, tag))
    if isinstance(value, Vector):
        return Vector(*(_slope(c, tag, x) for c in value.components))
    return _slope(value, tag, x)


def gradient(f, x):
    """grad f at the place x, (df/dx_1, ..., df/dx_n), of a scalar field f: a vector
    of dimension f's over x's (A5.18). The field of a potential is -grad phi, and a
    force from a potential energy is -grad U."""
    if not isinstance(x, Vector):
        raise TypeError(f"a gradient is taken at a place, a vector, not {x!r}")
    return Vector(*(partial(f, x, axis) for axis in range(x.axes)))


def divergence(F, x):
    """div F at the place x, dF_1/dx_1 + ... + dF_n/dx_n, of a vector field F: a
    quantity of dimension F's over x's (A5.18)."""
    if not isinstance(x, Vector):
        raise TypeError(f"a divergence is taken at a place, a vector, not {x!r}")
    total = None
    for axis in range(x.axes):
        term = partial(F, x, axis)[axis]
        total = term if total is None else total + term
    return total


def curl(F, x):
    """curl F at the place x, of a vector field F, of dimension F's over x's (A5.18):
    in two axes the number dF_y/dx - dF_x/dy, in three the vector (dF_z/dy - dF_y/dz,
    dF_x/dz - dF_z/dx, dF_y/dx - dF_x/dy). A field that is -grad phi has none where
    phi is twice continuously differentiable (A5.19)."""
    if not isinstance(x, Vector):
        raise TypeError(f"a curl is taken at a place, a vector, not {x!r}")
    if x.axes not in (2, 3):
        raise ValueError(f"a curl is taken in two axes or three, not {x.axes}")
    by_axis = [partial(F, x, axis) for axis in range(x.axes)]  # by_axis[j][i] = dF_i/dx_j
    if x.axes == 2:
        return by_axis[0][1] - by_axis[1][0]
    return Vector(
        by_axis[1][2] - by_axis[2][1],
        by_axis[2][0] - by_axis[0][2],
        by_axis[0][1] - by_axis[1][0],
    )
