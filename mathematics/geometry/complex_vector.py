"""Complex vectors of discs: a state of the grid as a tuple of complex discs, with its sums, its
scaling, its inner product dx sum conj(u_j) v_j and its norm, each enclosed (M2, audit 14a D1, D3).

A ComplexVector u = (u_1, ..., u_n) with u_j discs is the set of states x with x_j in u_j for every
j. Every operation returns a vector or a disc whose set holds the exact value of the operation on
every state of the set. The arithmetic is that of complex_disc.py, so each proof there applies to
the component, and the sums over the components are Quantity ranges (A0.8).

The dimension is the common dimension of the components. A 1D wave function has the dimension
m^(-1/2), a half power that Dimension cannot hold, so the grid's states are dimensionless here and
the caller carries the factor (docs/notes/tier_notes/tier14a.md, "Complex vectors").

Derivation: docs/notes/tier_notes/tier14a.md, "Complex vectors".
"""

TIER = (14, "a")  # the tier that introduced this module

from mathematics.core.enforcement import HELD, enforce
from mathematics.core.quantity import DIMENSIONLESS, DimensionError
from mathematics.geometry.complex_disc import (
    ComplexDisc,
    add,
    conjugate,
    multiply,
    nonnegative_root,
    norm_squared,
)


class ComplexVector:
    """A tuple of complex discs, all of one dimension. It cannot be changed once made, and it
    is never compared with == (its enclosures are read with the functions of this module)."""

    __slots__ = ("components", "dimension")

    def __init__(self, components):
        parts = tuple(components)
        if not parts:
            raise ValueError("a state has at least one component (A14a.8)")
        if not all(isinstance(z, ComplexDisc) for z in parts):
            raise TypeError("a state's components are complex discs")
        dimension = parts[0].dimension
        if any(z.dimension != dimension for z in parts):
            raise DimensionError("a state's components have one dimension (A0.5)")
        object.__setattr__(self, "components", parts)
        object.__setattr__(self, "dimension", dimension)

    def __setattr__(self, name, value):
        raise AttributeError("a complex vector cannot be changed once made")

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return ComplexVector, (self.components,)

    def __len__(self):
        return len(self.components)

    def __getitem__(self, index):
        return self.components[index]

    def __iter__(self):
        return iter(self.components)

    def __eq__(self, other):
        raise TypeError("complex vectors are never compared with ==: read their enclosures instead")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a complex vector has no truth value; read its enclosure instead")

    def __repr__(self):
        return f"ComplexVector(length={len(self)}, dimension={self.dimension})"


def _same_length(u, v):
    """Refuse two states of different lengths: they live in different spaces (A14a.8)."""
    enforce(
        "A14a.8",
        len(u) == len(v),
        f"states of lengths {len(u)} and {len(v)} do not share a space",
        ValueError,
        lift=HELD,
    )


def add_vectors(u, v):
    """The sum u + v: each component the disc sum of the components (complex_disc.add).

    Proof: for states x in u and y in v, the component x_j + y_j lies in add(u_j, v_j) by the
    proof of add, so x + y lies in the vector of the sums. Lengths and dimensions must agree."""
    _same_length(u, v)
    return ComplexVector(add(a, b) for a, b in zip(u, v))


def scale_vector(factor, u):
    """The state factor * u, factor a Python number or a complex disc.

    Proof: each component is the product of the factor's disc and the component's disc, by the
    proof of complex_disc.multiply, so every x in u gives factor * x in the scaled vector."""
    if isinstance(factor, ComplexDisc):
        scalar = factor
    else:
        scalar = ComplexDisc(factor.real, factor.imag) if isinstance(factor, complex) else ComplexDisc(factor)
    return ComplexVector(multiply(scalar, z) for z in u)


def inner(u, v, dx):
    """<u, v> = dx sum_j conj(u_j) v_j, as a complex disc (A14a.8).

    Proof: conj(x_j) y_j lies in multiply(conjugate(u_j), v_j) by the proofs of conjugate and of
    multiply; the disc sum of these terms (add) holds their sum, and the product with dx (a disc
    of radius 0) holds dx times it. The dx is a binary64 number of dimensionless value.
    """
    _same_length(u, v)
    total = None
    for a, b in zip(u, v):
        term = multiply(conjugate(a), b)
        total = term if total is None else add(total, term)
    return multiply(total, ComplexDisc(dx))


def norm_range(u, dx):
    """The norm sqrt(dx sum_j |u_j|^2) of the state, as a Quantity range (A14a.8).

    Proof: the sum dx sum |x_j|^2 over the states x of u is a Quantity range by norm_squared
    (proof there); every end is nonnegative, since each |x_j|^2 range starts at zero or above, so
    sqrt holds the root of each value of that range (A0.8, Quantity's sqrt)."""
    squares = norm_squared(list(u), dx, DIMENSIONLESS)
    return nonnegative_root(squares)
