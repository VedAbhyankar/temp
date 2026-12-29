"""Vector: one quantity per axis, all of one dimension.

A vector states its number of axes, two or three, and vectors with different numbers
never combine (A1.2). Vectors add, subtract and scale axis by axis (A1.1). Two of them
multiply by dot() and cross() (A1.6). A Vector never changes, and agrees()
compares two of them axis by axis (A1.11).

Derivation: docs/notes/tier_notes/tier1.md, "Vectors", and its re-openings 1, 2, 4 and 5.
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.core.quantity import (
    DimensionError,
    Quantity,
    agrees as quantities_agree,
    sqrt,
    written_range,
)


class AxisCountError(ValueError):
    """Vectors with different numbers of axes were combined (A1.2)."""


def _square(c):
    """The square of a ranged component, its range the squares of the range's ends (A1.3).

    For x in [l, u], t -> t^2 falls on t <= 0 and rises on t >= 0, so x^2 lies in [l^2, u^2]
    when l >= 0, in [u^2, l^2] when u <= 0, and in [0, max(l^2, u^2)] when l < 0 < u
    (docs/notes/rigor/archive/tier1_vectors_audit.md, section 4.5). Each end is an exact float, and its
    square is a quantity's outward-rounded product of two exact quantities, so the product's
    lower end is at most the exact square and its upper end at least it. The ends are read
    as stored (Tier 0, F12b): a range lopsided about its nominal value keeps its own ends.
    The nominal value is v * v, held inside the ends.
    """
    d = c.dimension
    first, last = Quantity(c.lower, d), Quantity(c.upper, d)
    if c.lower >= 0.0:  # t^2 rises on [l, u]
        low, high = (first * first).lower, (last * last).upper
    elif c.upper <= 0.0:  # t^2 falls on [l, u]
        low, high = (last * last).lower, (first * first).upper
    else:  # the least square is 0, at t = 0 inside the range
        low, high = 0.0, max((first * first).upper, (last * last).upper)
    low = max(low, 0.0)  # a square is never negative: the product's rounding may reach below
    value = min(max(c.value * c.value, low), high)
    return Quantity.from_ends(value, low, high, d * d)


def _nonnegative(q):
    """The quantity with its range cut at zero, for a size that is never negative (A1.3).

    A sum of sizes, a largest size and a sum of squares are at least zero, and the
    intersection of an enclosure with [0, oo) is an enclosure. A range already at or above
    zero is returned as it is, bit for bit; one that rounding took below zero becomes [0, U],
    its nominal value kept (cut at zero), and one wholly below zero is a bug in the
    enclosure and is refused.
    """
    if q.lower >= 0.0:
        return q
    if q.upper < 0.0:  # A1.3: a size cannot be surely below zero
        raise ValueError(f"{q!r} is surely below zero, and a size is not (A1.3)")
    return Quantity.from_ends(max(q.value, 0.0), 0.0, q.upper, q.dimension)


class Vector:
    """One quantity per axis, every one of one dimension (A1.4).

    It never changes once made (A1.11). Of products of two vectors it has dot() and
    cross() (A1.6).
    """

    __slots__ = ("components", "_length")  # _length: the magnitude, once worked

    def __init__(self, *components):
        if not components:
            raise ValueError("a vector has at least one axis")
        for component in components:
            if not isinstance(component, Quantity):
                raise TypeError(f"a vector's components are quantities, not {component!r}")
        dimension = components[0].dimension
        for component in components[1:]:
            if component.dimension != dimension:  # A1.4
                raise DimensionError(f"a vector's components share one dimension: {components}")
        object.__setattr__(self, "components", tuple(components))

    def __setattr__(self, name, value):
        raise AttributeError("a Vector cannot be changed once made")  # A1.11

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return type(self), self.components

    @property
    def axes(self):
        """How many axes the vector has: the dimension N of its space (A1.2)."""
        return len(self.components)

    @property
    def dimension(self):
        return self.components[0].dimension

    def __len__(self):
        return len(self.components)

    def __getitem__(self, axis):
        return self.components[axis]

    def __iter__(self):
        return iter(self.components)

    def _match(self, other, verb):
        """Refuse a vector of another kind (A1.1), another number of axes (A1.2) or another
        dimension (A1.4)."""
        if not isinstance(other, Vector):
            raise TypeError(f"cannot {verb} a vector and {other!r}")
        if type(other) is not type(self):  # A1.1: each kind of vector is a space of its own
            raise TypeError(
                f"cannot {verb} a {type(self).__name__} and a {type(other).__name__}: "
                "two kinds of vector never combine"
            )
        if other.axes != self.axes:
            raise AxisCountError(
                f"cannot {verb} a {self.axes}-axis vector and a {other.axes}-axis one"
            )
        if other.dimension != self.dimension:
            raise DimensionError(
                f"cannot {verb} {self} and {other}: {self.dimension} is not {other.dimension}"
            )

    def __add__(self, other):
        """The sum, axis by axis: again a vector of the same kind (A1.1).

        Every operation that returns a vector returns one of its operands' kind, so a
        kind of vector a later tier defines stays that kind (Tier 1's re-opening 5)."""
        self._match(other, "add")
        sc, oc = self.components, other.components
        n = len(sc)
        if n == 2:
            return _fast_vector(type(self), (sc[0] + oc[0], sc[1] + oc[1]))
        if n == 3:
            return _fast_vector(type(self), (sc[0] + oc[0], sc[1] + oc[1], sc[2] + oc[2]))
        return _fast_vector(type(self), tuple(a + b for a, b in zip(sc, oc)))

    def __sub__(self, other):
        self._match(other, "subtract")
        sc, oc = self.components, other.components
        n = len(sc)
        if n == 2:
            return _fast_vector(type(self), (sc[0] - oc[0], sc[1] - oc[1]))
        if n == 3:
            return _fast_vector(type(self), (sc[0] - oc[0], sc[1] - oc[1], sc[2] - oc[2]))
        return _fast_vector(type(self), tuple(a - b for a, b in zip(sc, oc)))

    def __neg__(self):
        sc = self.components
        n = len(sc)
        if n == 2:
            return _fast_vector(type(self), (-sc[0], -sc[1]))
        if n == 3:
            return _fast_vector(type(self), (-sc[0], -sc[1], -sc[2]))
        return _fast_vector(type(self), tuple(-a for a in sc))

    def __mul__(self, scale):
        """The vector scaled by a number or a quantity, axis by axis (A1.1).

        Two vectors multiply by dot() and cross() (A1.6).
        """
        if isinstance(scale, Vector):
            raise TypeError("two vectors multiply by dot() or cross() (A1.6)")
        sc = self.components
        n = len(sc)
        if n == 2:
            return _fast_vector(type(self), (sc[0] * scale, sc[1] * scale))
        if n == 3:
            return _fast_vector(type(self), (sc[0] * scale, sc[1] * scale, sc[2] * scale))
        return _fast_vector(type(self), tuple(a * scale for a in sc))

    __rmul__ = __mul__

    def dot(self, other):
        """The dot product, its dimension the product of the two: force · displacement is work.

            a · b = Σ a_i b_i

        Each product and sum counts its rounding (A0.8).
        Re-opened at Tier 3, whose work needs it (A1.6, A3.1).
        """
        if not isinstance(other, Vector):
            raise TypeError(f"a dot product needs two vectors, not {other!r}")
        if type(other) is not type(self):  # A1.1: each kind of vector is a space of its own
            raise TypeError(
                f"cannot dot a {type(self).__name__} and a {type(other).__name__}: "
                "two kinds of vector never combine"
            )
        if other.axes != self.axes:  # A1.2
            raise AxisCountError(
                f"cannot dot a {self.axes}-axis vector and a {other.axes}-axis one"
            )
        pairs = zip(self.components, other.components)
        first, second = next(pairs)
        total = first * second
        for first, second in pairs:
            total = total + first * second
        return total

    def cross(self, other):
        """The cross product: in a plane the signed area of the parallelogram two vectors
        span, a number; in space the vector at right angles to both, of that area.

            flat:  a × b = a_x b_y - a_y b_x
            space: a × b = (a_y b_z - a_z b_y, a_z b_x - a_x b_z, a_x b_y - a_y b_x)

        It is positive (or points along +z) when `other` lies counterclockwise of this
        vector seen from +z. Position × force is a torque; velocity × field the Lorentz
        force's turn. Each product and difference counts its rounding (A0.8). Re-opened
        at Tier 6, whose torque needs the flat one, and at Tier 11a, whose Lorentz force
        needs the one in space (A1.6, A6.2).
        """
        if not isinstance(other, Vector):
            raise TypeError(f"a cross product needs two vectors, not {other!r}")
        if type(other) is not type(self):  # A1.1: each kind of vector is a space of its own
            raise TypeError(
                f"cannot cross a {type(self).__name__} and a {type(other).__name__}: "
                "two kinds of vector never combine"
            )
        if other.axes != self.axes:  # A1.2
            raise AxisCountError(
                f"cannot cross a {self.axes}-axis vector and a {other.axes}-axis one"
            )
        if self.axes == 2:
            return self[0] * other[1] - self[1] * other[0]
        if self.axes != 3:  # A1.6: a cross product is of two vectors in a plane or in space
            raise ValueError(f"a cross product is taken in two axes or three, not {self.axes}")
        (ax, ay, az), (bx, by, bz) = self.components, other.components
        return type(self)(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)

    def magnitude(self):
        """The vector's Euclidean length, by Pythagoras (A1.3).

            |v| = √(Σ v_i²)

        Each component is squared by _square, whose range is that of the square of a value
        within its range (A1.3, audit D1). A sum of squares is never negative: where rounding
        takes its range below zero, the range is cut at zero.
        """
        try:  # a Vector never changes (A1.11), so its length is worked once
            return self._length
        except AttributeError:
            pass
        length = self._work_magnitude()
        object.__setattr__(self, "_length", length)
        return length

    def _work_magnitude(self):
        total = _square(self.components[0])
        for component in self.components[1:]:
            total = total + _square(component)
        # t -> sqrt(t) rises on t >= 0, so the root of the range [lo, hi] lies in
        # [sqrt(lo), sqrt(hi)]: the ends, each rounded outward by the root of an exact quantity, hold it. Tier 0's sqrt
        # of the whole range is a first-order radius, loose on a wide one; the two are both
        # proven, so their intersection is too.
        total = _nonnegative(total)
        d = total.dimension
        whole = sqrt(total)
        low_end = max(sqrt(Quantity(total.lower, d)).lower, whole.lower)
        high_end = min(sqrt(Quantity(total.upper, d)).upper, whole.upper)
        value = min(max(whole.value, low_end), high_end)
        return Quantity.from_ends(value, low_end, high_end, d.root())

    def widened_by(self, bounds):
        """The same vector, each component's range grown by that component of `bounds`.

        It is how a method declares its error axis by axis.
        """
        self._match(bounds, "widen")
        sc, bc = self.components, bounds.components
        n = len(sc)
        if n == 2:
            return _fast_vector(type(self), (sc[0].widened_by(bc[0]), sc[1].widened_by(bc[1])))
        if n == 3:
            return _fast_vector(
                type(self),
                (sc[0].widened_by(bc[0]), sc[1].widened_by(bc[1]), sc[2].widened_by(bc[2])),
            )
        return _fast_vector(type(self), tuple(a.widened_by(b) for a, b in zip(sc, bc)))

    @classmethod
    def zero(cls, axes, dimension):
        """The zero vector: `axes` components, each exactly zero in `dimension` (A1.1)."""
        z = Quantity(0.0, dimension)
        if cls is Vector and axes in (1, 2, 3, 4):
            return _fast_vector(cls, (z,) * axes)
        return cls(*(z for _ in range(axes)))

    def nominal(self):
        """The vector of its components' nominal values, each without its range.

        It is the place an integrator's own run takes a body to be at.
        """
        return _fast_vector(type(self), tuple(Quantity(c.value, c.dimension) for c in self.components))

    def radii(self):
        """Each component's radius, as an exact quantity of the vector's dimension."""
        return _fast_vector(type(self), tuple(Quantity(c.radius, c.dimension) for c in self.components))

    def axis_sizes(self):
        """Each component's size |c_i|, its range kept; magnitude() is the vector's length.

        A bound worked out axis by axis is built from it, as Euler's truncation is (A1.7):

            0.5 * a.axis_sizes() * dt * dt
        """
        sc = self.components
        n = len(sc)
        if n == 2:
            return _fast_vector(type(self), (abs(sc[0]), abs(sc[1])))
        if n == 3:
            return _fast_vector(type(self), (abs(sc[0]), abs(sc[1]), abs(sc[2])))
        return _fast_vector(type(self), tuple(abs(c) for c in sc))

    def map(self, function):
        """The vector with each component replaced by function(component), axis by axis (A1.1).

        The results must be quantities of one dimension, as a vector's components are. A law's
        stand-ins for its given components are put in place this way (re-opening 11).
        """
        return type(self)(*(function(component) for component in self.components))

    def __eq__(self, other):  # A1.11
        raise TypeError("vectors are never compared with ==: use agrees(), axis by axis")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a vector has no truth value")

    def __repr__(self):
        return f"{type(self).__name__}({', '.join(repr(c) for c in self.components)})"

    def __str__(self):
        return self.__format__("")

    def __format__(self, spec):
        if any(c.radius > abs(c.value) for c in self.components):  # owner note 42
            # a component whose range holds zero and outweighs it is written as its bound, so
            # every component carries its own range, as the quantity's own text does
            parts = ", ".join(written_range(c.value, c.radius, spec, c.lower, c.upper) for c in self.components)
            return f"({parts}) {self.dimension}"
        parts = ", ".join(format(c.value, spec or "g") for c in self.components)
        widest = max(c.radius for c in self.components)
        spread = f" ± {widest:.2g}" if widest else ""
        return f"({parts}){spread} {self.dimension}"


_new_vec = object.__new__
_set_components = Vector.components.__set__


def _fast_vector(cls, components):
    """Build a Vector (or subclass sharing Vector's slots) from already-validated uniform-dimension quantities."""
    if cls is Vector:
        vec = _new_vec(Vector)
        _set_components(vec, components)
        return vec
    return cls(*components)


def Vector2(x, y):
    """A two-axis vector: x along, y up."""
    return Vector(x, y)


def Vector3(x, y, z):
    """A three-axis vector: x along, y up, z across."""
    return Vector(x, y, z)


def agrees(a, b):
    """Whether two quantities' ranges overlap, or two vectors' ranges do on every axis (A1.11)."""
    if isinstance(a, Vector) or isinstance(b, Vector):
        a._match(b, "compare") if isinstance(a, Vector) else b._match(a, "compare")
        return all(quantities_agree(p, q) for p, q in zip(a.components, b.components))
    return quantities_agree(a, b)


def basis(axis, axes):
    """The unit vector along `axis` of a space of `axes` axes: one in that component, zero in the others (A1.10).

    Two and three axes are the spaces Tier 1 holds (A1.2); `axis` counts from zero.
    """
    if axes not in (2, 3):  # A1.2: two or three axes
        raise AxisCountError(f"a basis vector is taken in two axes or three, not {axes}")
    if not 0 <= axis < axes:
        raise ValueError(f"axis {axis} is not one of the {axes} axes")
    return Vector(*(Quantity(1.0 if i == axis else 0.0) for i in range(axes)))


X_HAT2, Y_HAT2 = basis(0, 2), basis(1, 2)  # the plane: x along, y up (A1.10)
X_HAT3, Y_HAT3, Z_HAT3 = basis(0, 3), basis(1, 3), basis(2, 3)  # space: x, y, z (A1.10)
