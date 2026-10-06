"""Vector: one quantity per axis, all of one dimension.

The first thing in the engine with a direction. A Vector states its number of
axes (A1.2): two for a flat scene, three for a solid one, and vectors with
different numbers of axes never combine (AxisCountError). Its components are
quantities of one dimension (A1.4): a position's are all lengths. Vectors add,
subtract and scale axis by axis, and every result is again a vector (A1.1). A
vector's length is the square root of the sum of its squared components,
Pythagoras, the Euclidean metric (A1.3).

Two vectors multiply by the dot product, added when Tier 3's work needed it,
and two flat vectors by the cross product, added when Tier 6's torque needed it
(each a logged re-opening of Tier 1). Nothing more exists yet (A1.6): no cross
product of vectors in space, no normalize, no angle between two vectors. The
zero vector, and a vector's nominal values, its radii and its components' sizes,
each read as a vector, were added so that the later tiers' integrators write
their error bounds as vector algebra (a logged re-opening). Like a Quantity, a
Vector never changes once made and is never compared with ==; agrees() asks
whether two vectors' error boxes overlap, axis by axis (A1.11).
"""

from engine.tier0_kinematics_scalar.quantity import (
    DimensionError,
    Quantity,
    agrees as quantities_agree,
    sqrt,
)


class AxisCountError(ValueError):
    """Vectors with different numbers of axes were combined (A1.2)."""


class Vector:
    """One quantity per axis, every one of one dimension (A1.4). Immutable
    (A1.11); of products of two vectors, the dot product, and in a plane the
    cross product (A1.6)."""

    __slots__ = ("components",)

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
        return Vector, self.components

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
        """A1.2: only vectors with as many axes combine; A1.4: of one dimension."""
        if not isinstance(other, Vector):
            raise TypeError(f"cannot {verb} a vector and {other!r}")
        if other.axes != self.axes:
            raise AxisCountError(
                f"cannot {verb} a {self.axes}-axis vector and a {other.axes}-axis one"
            )
        if other.dimension != self.dimension:
            raise DimensionError(
                f"cannot {verb} {self} and {other}: {self.dimension} is not {other.dimension}"
            )

    def __add__(self, other):
        """A1.1: the sum of two vectors of a kind is a vector of that kind."""
        self._match(other, "add")
        return Vector(*(a + b for a, b in zip(self.components, other.components)))

    def __sub__(self, other):
        self._match(other, "subtract")
        return Vector(*(a - b for a, b in zip(self.components, other.components)))

    def __neg__(self):
        return Vector(*(-a for a in self.components))

    def __mul__(self, scale):
        """A1.1: a vector times a number or a quantity, axis by axis. Two vectors
        multiply by dot() and, in a plane, cross() (A1.6)."""
        if isinstance(scale, Vector):
            raise TypeError("two vectors multiply by dot() or cross() (A1.6)")
        return Vector(*(a * scale for a in self.components))

    __rmul__ = __mul__

    def dot(self, other):
        """The dot product, Σ a_i b_i, its dimension the product of the two: a
        force dotted with a displacement is a work. Each product and sum counts
        its rounding (A0.8). Re-opened at Tier 3, whose work needs it (A1.6, A3.1)."""
        if not isinstance(other, Vector):
            raise TypeError(f"a dot product needs two vectors, not {other!r}")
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
        """The cross product of two flat vectors, a_x b_y - a_y b_x: one number,
        the signed area of the parallelogram they span, positive when `other`
        lies counterclockwise of this one; its dimension the product of the two.
        A position crossed with a force is a torque. Each product and the
        difference count their rounding (A0.8). Of two vectors in space the cross
        product is a vector, and waits for rotation in three axes. Re-opened at
        Tier 6, whose torque needs it (A1.6, A6.2)."""
        if not isinstance(other, Vector):
            raise TypeError(f"a cross product needs two vectors, not {other!r}")
        if other.axes != self.axes:  # A1.2
            raise AxisCountError(
                f"cannot cross a {self.axes}-axis vector and a {other.axes}-axis one"
            )
        if self.axes != 2:
            raise ValueError(
                "the cross product of two vectors in space is a vector, and enters with "
                "rotation in three axes; Tier 6 turns bodies in a plane"
            )
        return self[0] * other[1] - self[1] * other[0]

    def magnitude(self):
        """The vector's length, √(Σ component²), Pythagoras: the Euclidean metric
        (A1.3). The sum of squares is never negative, so where rounding lets its
        range reach below zero the range is cut at zero."""
        total = self.components[0] * self.components[0]
        for component in self.components[1:]:
            total = total + component * component
        if total.lower >= 0.0:
            return sqrt(total)
        # [0, U] as midpoint U/2 and radius U/2: both halvings are exact, so the range's
        # lower end is exactly zero and its upper end exactly U.
        reach = sqrt(Quantity(total.upper, total.dimension)).upper
        return Quantity(0.5 * reach, total.dimension.root(), 0.5 * reach)

    def widened_by(self, bounds):
        """The same vector with each component's range grown by the matching
        component of `bounds`: how a method declares its error axis by axis."""
        self._match(bounds, "widen")
        return Vector(*(a.widened_by(b) for a, b in zip(self.components, bounds.components)))

    @classmethod
    def zero(cls, axes, dimension):
        """The zero vector of `axes` axes in `dimension`, every component exactly
        zero: the sum of no forces, the origin of a scene (A1.1)."""
        return cls(*(Quantity(0.0, dimension) for _ in range(axes)))

    def nominal(self):
        """The vector of its components' nominal values, each without its range:
        the place an integrator's own run takes a body to be at."""
        return Vector(*(Quantity(c.value, c.dimension) for c in self.components))

    def radii(self):
        """The vector's range axis by axis: each component's radius, as an exact
        quantity of the vector's dimension."""
        return Vector(*(Quantity(c.radius, c.dimension) for c in self.components))

    def axis_sizes(self):
        """Each component's size, |c_i|, its range kept: the vector a bound worked
        out axis by axis is built from, as forward Euler's truncation, 1/2 |a_i| dt^2
        on each axis, is 0.5 * a.axis_sizes() * dt * dt (A1.7). The vector's own
        length is magnitude()."""
        return Vector(*(abs(c) for c in self.components))

    def __eq__(self, other):  # A1.11
        raise TypeError("vectors are never compared with ==: use agrees(), axis by axis")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a vector has no truth value")

    def __repr__(self):
        return f"Vector({', '.join(repr(c) for c in self.components)})"

    def __str__(self):
        return self.__format__("")

    def __format__(self, spec):
        parts = ", ".join(format(c.value, spec or "g") for c in self.components)
        widest = max(c.radius for c in self.components)
        spread = f" ± {widest:.2g}" if widest else ""
        return f"({parts}){spread} {self.dimension}"


def Vector2(x, y):
    """A two-axis vector: x along, y up."""
    return Vector(x, y)


def Vector3(x, y, z):
    """A three-axis vector: x along, y up, z across."""
    return Vector(x, y, z)


def agrees(a, b):
    """Whether two quantities' ranges overlap, or two vectors' boxes do: every
    axis's range overlapping (A1.11)."""
    if isinstance(a, Vector) or isinstance(b, Vector):
        a._match(b, "compare") if isinstance(a, Vector) else b._match(a, "compare")
        return all(quantities_agree(p, q) for p, q in zip(a.components, b.components))
    return quantities_agree(a, b)
