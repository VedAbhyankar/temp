"""Operators of complex discs: square matrices whose entries are discs, acting on complex vectors,
with their products, sums, adjoints, commutators, tensor products, the Hermitian test and the
expectation value (M2, sprint four; audit 14a D1, D13; audit 14c D2).

A matrix A = (a_ij) of discs is the set of matrices whose entry (i, j) lies in a_ij. Every operation
returns a matrix or a disc that holds the exact result for every matrix of the set, by the proofs
of complex_disc.py applied entry by entry, and by the sums of their terms (add).

Derivation: docs/notes/tier_notes/tier14a.md, "Operators (M2)".
"""

TIER = (14, "a")  # the tier that introduced this module

from mathematics.core.enforcement import HELD, enforce
from mathematics.geometry.complex_disc import (
    ComplexDisc,
    add,
    conjugate,
    multiply,
    negate,
    subtract,
)
from mathematics.geometry.complex_vector import ComplexVector, inner


class Operator:
    """A square matrix of complex discs. It cannot be changed once made, and it is never compared
    with == (its entries' enclosures are read with the functions of this module)."""

    __slots__ = ("entries", "size")

    def __init__(self, rows):
        table = tuple(tuple(_as_disc(z) for z in row) for row in rows)
        size = len(table)
        if size == 0 or any(len(row) != size for row in table):
            raise ValueError("an operator is a square matrix of at least one row (A14a.9)")
        object.__setattr__(self, "entries", table)
        object.__setattr__(self, "size", size)

    def __setattr__(self, name, value):
        raise AttributeError("an operator cannot be changed once made")

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return Operator, (self.entries,)

    def __getitem__(self, index):
        return self.entries[index]

    def __len__(self):
        return self.size

    def __eq__(self, other):
        raise TypeError("operators are never compared with ==: read their enclosures instead")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("an operator has no truth value; read its enclosure instead")

    def __repr__(self):
        return f"Operator(size={self.size})"


def _as_disc(value):
    """A disc for a disc, or an exact disc for a Python number (A0.10)."""
    if isinstance(value, ComplexDisc):
        return value
    if isinstance(value, complex):
        return ComplexDisc(value.real, value.imag)
    return ComplexDisc(value)


def _same_size(a, b, role):
    """Refuse operators or states of different sizes: they do not act on one space (A14a.9)."""
    enforce(
        "A14a.9",
        a.size == b.size,
        f"{role}: sizes {a.size} and {b.size} do not share a space",
        ValueError,
        lift=HELD,
    )


def apply(operator, state):
    """The state A u, component i the disc sum of a_ij u_j over j.

    Proof: for every matrix in the set and every state in u, component i of the image is the sum
    over j of the entry times the component, and by multiply and add each term and the sum lie in
    the discs computed here (A14a.9 refuses a state of another size)."""
    enforce(
        "A14a.9",
        len(state) == operator.size,
        f"a state of {len(state)} components is acted on by an operator of size {operator.size}",
        ValueError,
        lift=HELD,
    )
    components = []
    for row in operator.entries:
        total = None
        for entry, component in zip(row, state):
            term = multiply(entry, component)
            total = term if total is None else add(total, term)
        components.append(total)
    return ComplexVector(components)


def product(a, b):
    """The matrix product A B, entry (i, j) the disc sum of a_ik b_kj over k.

    Proof: as for apply, entry by entry: every pair of matrices in the sets gives a product whose
    (i, j) entry is the sum of the products of their entries, which the disc sums hold."""
    _same_size(a, b, "a product")
    rows = []
    for i in range(a.size):
        row = []
        for j in range(b.size):
            total = None
            for k in range(a.size):
                term = multiply(a[i][k], b[k][j])
                total = term if total is None else add(total, term)
            row.append(total)
        rows.append(row)
    return Operator(rows)


def add_operators(a, b):
    """The sum A + B, entry by entry (add). Proof: as for add."""
    _same_size(a, b, "a sum")
    return Operator([[add(a[i][j], b[i][j]) for j in range(a.size)] for i in range(a.size)])


def subtract_operators(a, b):
    """The difference A - B, entry by entry (subtract). Proof: as for subtract."""
    _same_size(a, b, "a difference")
    return Operator([[subtract(a[i][j], b[i][j]) for j in range(a.size)] for i in range(a.size)])


def commutator(a, b):
    """[A, B] = A B - B A.

    Proof: the products AB and BA each enclose their exact products (product), and the difference
    of the two enclosures holds the difference of the exact products (subtract)."""
    return subtract_operators(product(a, b), product(b, a))


def adjoint(a):
    """A^dagger, entry (i, j) the conjugate of a_ji. Proof: conjugate is exact (its proof)."""
    return Operator([[conjugate(a[j][i]) for j in range(a.size)] for i in range(a.size)])


def tensor(a, b):
    """The tensor product A (x) B, of size a.size * b.size, entry ((i, k), (j, l)) = a_ij b_kl.

    Proof: each entry is a product of two entries by multiply, and the matrices of the sets give
    the products of their entries (the Kronecker product is entrywise)."""
    n, m = a.size, b.size
    rows = []
    for i in range(n):
        for k in range(m):
            rows.append([multiply(a[i][j], b[k][l]) for j in range(n) for l in range(m)])
    return Operator(rows)


def is_hermitian(a):
    """Whether every entry is a number with no radius, and a_ij = conj(a_ji) exactly.

    A predicate that answers False and raises nothing: an operator whose entries are discs holds a Hermitian matrix only
    where every disc is exact, so the test asks for the stored numbers to be the same."""
    for i in range(a.size):
        for j in range(a.size):
            x, y = a[i][j], a[j][i]
            if x.radius != 0.0 or y.radius != 0.0:
                return False
            if x.re != y.re or x.im != -y.im:
                return False
    return True


def expectation(state, a, dx=1.0):
    """<u, A u> = dx sum conj(u_j) (A u)_j, as a disc (its proof is that of inner and apply).

    For a Hermitian A and exact states the exact value is real, so the imaginary part of the disc
    holds 0 whenever the enclosures are sound."""
    return inner(state, apply(a, state), dx)


def negated(a):
    """-A, entry by entry (negate, exact)."""
    return Operator([[negate(a[i][j]) for j in range(a.size)] for i in range(a.size)])
