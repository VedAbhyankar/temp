"""Matrix: a rectangle of quantities of one dimension, acting on vectors (A1.29).

A matrix M has rows and columns, and every entry is a quantity of one dimension, so that M v
is again a vector of one dimension. M acts on a vector of its number of columns as the
columns scaled by the components and summed,

    M v = Σ_j v_j c_j,    (a ⊗ b) v = (b · v) a,

and two matrices add entry by entry and scale by a number or a quantity. A matrix never
changes once made, as a vector does not (A1.11). The reflection of Tier 1's handedness is
I - 2 n ⊗ n. Entries are Tier 0 quantities, so every product and sum carries its proven range
(A0.8). Only the operations the audit's sprints need are here: composition, transpose and the
determinant wait for their sprints (docs/rigor/tier1_vectors_audit.md, section 6).

Derivation: docs/tier_notes/tier1.md, re-opening 21; docs/rigor/tier1_vectors_audit.md, section 5.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, DimensionError, Quantity
from engine.tier1_vectors.vector import AxisCountError, Vector


class Matrix:
    """A rectangle of quantities, every entry of one dimension (A1.29)."""

    __slots__ = ("rows", "dimension")

    def __init__(self, rows):
        rows = tuple(tuple(row) for row in rows)
        if not rows or not rows[0]:
            raise ValueError("a matrix has at least one row and one column (A1.29)")
        width = len(rows[0])
        for row in rows:
            if len(row) != width:  # A1.29: a rectangle
                raise ValueError(
                    f"a matrix's rows have one length, and these do not: "
                    f"{[len(r) for r in rows]} (A1.29)"
                )
            for entry in row:
                if not isinstance(entry, Quantity):  # A1.29: entries are quantities
                    raise TypeError(f"a matrix's entries are quantities, not {entry!r} (A1.29)")
        dimension = rows[0][0].dimension
        for row in rows:
            for entry in row:
                if entry.dimension != dimension:  # A1.29: one dimension, so M v is a vector
                    raise DimensionError(
                        f"a matrix's entries share one dimension: {dimension} and "
                        f"{entry.dimension} (A1.29)"
                    )
        object.__setattr__(self, "rows", rows)
        object.__setattr__(self, "dimension", dimension)

    def __setattr__(self, name, value):
        raise AttributeError("a Matrix cannot be changed once made (A1.11)")

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return type(self), (self.rows,)

    @property
    def shape(self):
        """The number of rows and of columns."""
        return len(self.rows), len(self.rows[0])

    @classmethod
    def identity(cls, axes, dimension=DIMENSIONLESS):
        """The identity matrix of `axes` axes: 1 on the diagonal, 0 elsewhere, each exact (A1.29).

            I v = v
        """
        return cls([[Quantity(1.0 if i == j else 0.0, dimension) for j in range(axes)]
                    for i in range(axes)])  # fmt: skip

    @classmethod
    def outer(cls, a, b):
        """The outer product a ⊗ b: the matrix of the entries a_i b_j (A1.29).

            (a ⊗ b)_ij = a_i b_j,    (a ⊗ b) v = (b · v) a

        Each entry is a quantity product, whose range is the corner rule's (A0.8). Its dimension
        is a's times b's, since a's components share one dimension and b's another.
        """
        if not isinstance(a, Vector) or not isinstance(b, Vector):
            raise TypeError(f"an outer product needs two vectors, not {a!r} and {b!r} (A1.29)")
        return cls([[ai * bj for bj in b] for ai in a])

    def apply(self, v):
        """M v = Σ_j v_j c_j: the columns c_j scaled by the components of v and summed (A1.29).

            M v = Σ_j v_j c_j,   c_j = (M_1j, ..., M_nj)

        Each column is a vector, since a column's entries share the matrix's dimension; each
        scaling and each sum counts its rounding (A0.8). The vector's axes are the matrix's
        columns (A1.29), and the result is a plain vector of the product of the two dimensions.
        """
        if not isinstance(v, Vector):
            raise TypeError(f"a matrix acts on a vector, not {v!r} (A1.29)")
        columns = self.shape[1]
        if v.axes != columns:  # A1.29: a matrix of n columns acts on an n-axis vector
            raise AxisCountError(
                f"a matrix of {columns} columns acts on a {columns}-axis vector; this vector "
                f"has {v.axes} axes (A1.29)"
            )
        total = None
        for j, component in enumerate(v):
            column = Vector(*(row[j] for row in self.rows))
            term = column * component  # a scalar times a vector
            total = term if total is None else total + term
        return total

    def transpose(self):
        """The transpose: the rows and the columns exchanged, each entry kept (A1.29).

            (Mᵀ)_ij = M_ji,    (M v) · w = v · (Mᵀ w)

        The entries are the same quantities, so their ranges are unchanged; no arithmetic rounds.
        """
        return Matrix(zip(*self.rows))

    def compose(self, other):
        """The product M N of an r-by-n matrix and an n-by-c matrix (A1.29).

            (MN)_ij = Σ_k M_ik N_kj

        Each term M_ik N_kj is a quantity product, its range the corner rule's (A0.8), and each
        sum over k is outward (A0.8). The exact entry is the sum of the exact products, so it lies
        in the range the sum returns. The product's dimension is the two matrices' dimensions
        multiplied. Its action is the composition: (MN) v = M (N v).
        """
        if not isinstance(other, Matrix):
            raise TypeError(f"a matrix multiplies a matrix, not {other!r} (A1.29)")
        if self.shape[1] != other.shape[0]:  # A1.29: the inner dimensions agree
            raise ValueError(
                f"cannot multiply a {self.shape} matrix by a {other.shape} one (A1.29)"
            )
        columns = list(zip(*other.rows))
        out = []
        for row in self.rows:
            entries = []
            for column in columns:
                total = None
                for m, n in zip(row, column):
                    term = m * n
                    total = term if total is None else total + term
                entries.append(total)
            out.append(entries)
        return Matrix(out)

    def determinant(self):
        """The determinant of a square matrix, by the expansion along its first row (A1.30).

            det M = Σ_j (-1)^j M_0j det(M without row 0 and column j)

        The expansion is the Leibniz sum of the signed products of one entry from each row and
        column, so it is exact in the theory. Each product of n entries is a quantity product,
        whose range is the corner rule's (A0.8), and each sum is outward (A0.8). Every term has
        the dimension of the n-th power of the entries. A 1-by-1 matrix's determinant is its entry.
        Over the box of the entries' ranges the determinant is linear in each entry, so its
        extremes lie at the box's corners (the test on every corner of the box).
        """
        rows, cols = self.shape
        if rows != cols:  # A1.30: a determinant is of a square matrix
            raise ValueError(f"a determinant is of a square matrix, not {rows} by {cols} (A1.30)")
        if rows == 1:
            return self.rows[0][0]
        total = None
        for j, entry in enumerate(self.rows[0]):
            minor = Matrix([row[:j] + row[j + 1:] for row in self.rows[1:]])
            term = entry * minor.determinant()
            if j % 2:  # the sign (-1)^j of the cofactor
                term = -term
            total = term if total is None else total + term
        return total

    def _zip(self, other, op, verb):
        """The entries of two matrices of one shape and one dimension, combined by op (A1.29)."""
        if not isinstance(other, Matrix):
            raise TypeError(f"cannot {verb} a matrix and {other!r} (A1.29)")
        if other.shape != self.shape:  # A1.29: the same rectangle
            raise ValueError(f"cannot {verb} a {self.shape} matrix and a {other.shape} one (A1.29)")
        if other.dimension != self.dimension:  # A1.29: one dimension
            raise DimensionError(
                f"cannot {verb} matrices of {self.dimension} and {other.dimension} (A1.29)"
            )
        return Matrix([[op(a, b) for a, b in zip(r, s)]
                       for r, s in zip(self.rows, other.rows)])  # fmt: skip

    def __add__(self, other):
        """The sum, entry by entry, each sum counting its rounding (A0.8) (A1.29)."""
        return self._zip(other, lambda a, b: a + b, "add")

    def __sub__(self, other):
        """The difference, entry by entry (A1.29)."""
        return self._zip(other, lambda a, b: a - b, "subtract")

    def __mul__(self, scale):
        """The matrix scaled by a number or a quantity, entry by entry (A1.29).

        Two matrices do not multiply here, and a vector is not a scale of one.
        """
        if isinstance(scale, (Matrix, Vector)):  # A1.29: no product of matrices is built yet
            raise TypeError(f"a matrix scales by a number or a quantity, not {scale!r} (A1.29)")
        return Matrix([[entry * scale for entry in row] for row in self.rows])

    __rmul__ = __mul__

    def __eq__(self, other):  # A1.11
        raise TypeError("matrices are never compared with ==: compare their entries")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a matrix has no truth value")

    def __repr__(self):
        return f"Matrix({self.rows!r})"
