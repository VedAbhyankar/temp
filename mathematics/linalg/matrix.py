"""Matrix: a rectangle of quantities of one dimension, acting on vectors (A1.29).

A matrix M has rows and columns, and every entry is a quantity of one dimension, so that M v
is again a vector of one dimension. M acts on a vector of its number of columns as the
columns scaled by the components and summed,

    M v = Σ_j v_j c_j,    (a ⊗ b) v = (b · v) a,

and two matrices add entry by entry and scale by a number or a quantity. A matrix never
changes once made, as a vector does not (A1.11). The reflection of Tier 1's handedness is
I - 2 n ⊗ n. Entries are Tier 0 quantities, so every product and sum carries its proven range
(A0.8). Only the operations the audit's sprints need are here: the action, the outer product,
sums and scaling, the determinant, the transpose, the product and the shifted Cholesky factor
(docs/notes/rigor/archive/tier1_vectors_audit.md, section 6).

Derivation: docs/notes/tier_notes/tier1.md, re-openings 21 to 24; docs/notes/rigor/archive/tier1_vectors_audit.md, section 5.
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, DimensionError, Quantity, require, sqrt
from mathematics.geometry.vector import AxisCountError, Vector


def _agreed(a, b):
    """The range both quantities enclose, of the one exact number they both enclose (A1.31).

    The lower end is the larger lower end and the upper end the smaller upper end; the nominal
    value is a's, clipped into that range. Two ranges that do not meet are refused: they cannot
    enclose one number of a symmetric matrix.
    """
    low, high = max(a.lower, b.lower), min(a.upper, b.upper)
    if low > high:  # A1.31: a symmetric matrix's pair of entries is one number
        raise ValueError(f"the entries {a} and {b} do not agree, so the matrix is not "
                         "symmetric (A1.31)")
    return Quantity.from_ends(min(max(a.value, low), high), low, high, a.dimension)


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
        if rows <= 3:
            total = None
            for j, entry in enumerate(self.rows[0]):
                minor = Matrix([row[:j] + row[j + 1 :] for row in self.rows[1:]])
                term = entry * minor.determinant()
                if j % 2:  # the sign (-1)^j of the cofactor
                    term = -term
                total = term if total is None else total + term
            return total
        # O(n^3) Gaussian elimination with partial pivoting for n >= 4 (preserving Quantity intervals).
        a = [list(row) for row in self.rows]
        sign = 1
        det = None
        for j in range(rows):
            best = max(
                range(j, rows),
                key=lambda i: abs(a[i][j].value if hasattr(a[i][j], "value") else a[i][j]),
            )
            if best != j:
                a[j], a[best] = a[best], a[j]
                sign = -sign
            pivot = a[j][j]
            det = pivot if det is None else det * pivot
            for i in range(j + 1, rows):
                factor = a[i][j] / pivot
                for k in range(j + 1, rows):
                    a[i][k] = a[i][k] - factor * a[j][k]
        return det if sign > 0 else -det

    def cholesky_shifted(self, sigma):
        """The interval Cholesky factor L of A - σI = L Lᵀ, every pivot surely positive (A1.31).

        The matrix must be square and symmetric: each pair of entries M_ij and M_ji is taken as
        their intersection, which holds the one exact value both enclose (refused, A1.31, where
        they do not meet). Then, for j = 0, 1, ...:

            d_j = B_jj − Σ_{k<j} L_jk²,    L_jj = √d_j,    L_ij = (B_ij − Σ_{k<j} L_ik L_jk) / L_jj

        where B = A − σI. Each formula is evaluated on the ranges, so the pivot d_j's range holds
        the exact pivot of every symmetric matrix in the box of the entries' and σ's ranges. A
        pivot whose lower end is not above zero is refused (A1.31): no proof of positivity.

        Proof of the bound (least_eigenvalue_bound): if every pivot is surely positive, each
        symmetric B' in the box has a Cholesky factor with a positive diagonal, so B' = L'L'ᵀ is
        positive definite. The exact A − σI lies in the box for every σ in σ's range, so A's least
        eigenvalue exceeds σ's upper end (Sylvester's criterion for positive definiteness;
        Golub and Van Loan, Matrix Computations, the Cholesky factorisation: section reference unverified).
        """
        rows, cols = self.shape
        if rows != cols:  # A1.31: a factorisation is of a square matrix
            raise ValueError(f"a Cholesky factor is of a square matrix, not {rows} by {cols} (A1.31)")
        require(sigma, self.dimension, "a shift σ")  # A1.31: σ is a quantity of the matrix's kind
        n = rows
        root = self.dimension.root()
        b = [[None] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    b[i][j] = self.rows[i][i] - sigma
                elif i < j:  # A1.31: each pair of entries is one number of a symmetric matrix
                    b[i][j] = _agreed(self.rows[i][j], self.rows[j][i])
                else:
                    b[i][j] = b[j][i]
        lower = [[Quantity(0.0, root) for _ in range(n)] for _ in range(n)]
        for j in range(n):
            pivot = b[j][j]
            for k in range(j):
                pivot = pivot - lower[j][k] * lower[j][k]
            if pivot.lower <= 0.0:  # A1.31: a pivot must be surely positive
                raise ValueError(f"the pivot {pivot} of A - σI may not be positive: no proof "
                                 "of positive definiteness (A1.31)")
            lower[j][j] = sqrt(pivot)
            for i in range(j + 1, n):
                entry = b[i][j]
                for k in range(j):
                    entry = entry - lower[i][k] * lower[j][k]
                lower[i][j] = entry / lower[j][j]
        return Matrix(lower)

    def ldl_shifted(self, sigma):
        """The root-free factorisation B = L D Lᵀ of B = A - σI, with L unit lower triangular and
        D = diag(d_0, ..., d_{n-1}) whose pivots are surely positive (A1.31).

            d_j = B_jj - Σ_{k<j} L_jk² d_k,    L_ij = (B_ij - Σ_{k<j} L_ik L_jk d_k) / d_j

        L is dimensionless and each pivot has the matrix's dimension, so no square root is taken:
        a dimensioned matrix such as J M⁻¹ Jᵀ, in 1/kg, factors where cholesky_shifted cannot. The
        pivots' ranges are the rules of cholesky_shifted (A1.31): each pair of entries agrees on a
        common range, and a pivot whose lower end is not above zero is refused. Returns (L, pivots),
        the pivots a Vector.

        Proof of the bound (least_eigenvalue_bound): B' = L' D' L'ᵀ for every symmetric B' in the box,
        with L' unit lower triangular and D' positive diagonal, is positive definite, since
        x · B' x = Σ d'_j (L'ᵀx)_j² > 0 for x ≠ 0 (the congruence of Sylvester's law of inertia;
        Horn and Johnson, Matrix Analysis, 2nd ed., section 4.5: section unverified).
        """
        rows, cols = self.shape
        if rows != cols:  # A1.31: a factorisation is of a square matrix
            raise ValueError(f"an LDL factor is of a square matrix, not {rows} by {cols} (A1.31)")
        require(sigma, self.dimension, "a shift σ")  # A1.31: σ is a quantity of the matrix's kind
        n = rows
        b = [[None] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    b[i][j] = self.rows[i][i] - sigma
                elif i < j:  # A1.31: each pair of entries is one number of a symmetric matrix
                    b[i][j] = _agreed(self.rows[i][j], self.rows[j][i])
                else:
                    b[i][j] = b[j][i]
        unit = Quantity(1.0, DIMENSIONLESS)
        zero = Quantity(0.0, DIMENSIONLESS)
        lower = [[unit if i == j else zero for j in range(n)] for i in range(n)]
        pivots = []
        for j in range(n):
            pivot = b[j][j]
            for k in range(j):
                pivot = pivot - lower[j][k] * lower[j][k] * pivots[k]
            if pivot.lower <= 0.0:  # A1.31: a pivot must be surely positive
                raise ValueError(f"the pivot {pivot} of A - σI may not be positive: no proof "
                                 "of positive definiteness (A1.31)")
            pivots.append(pivot)
            for i in range(j + 1, n):
                entry = b[i][j]
                for k in range(j):
                    entry = entry - lower[i][k] * lower[j][k] * pivots[k]
                lower[i][j] = entry / pivot
        return Matrix(lower), Vector(*pivots)

    def least_eigenvalue_bound(self, sigma):
        """A proven lower bound on the least eigenvalue of a symmetric matrix, root-free (A1.31).

        The shift σ is accepted when its LDLᵀ factorisation of A - σI has surely positive pivots
        (ldl_shifted). Then the least eigenvalue of A exceeds σ's upper end, which is returned as a
        quantity of the matrix's dimension: λ_min(A) > σ.upper, so the returned value is a proven
        bound, with no estimate in it.
        """
        self.ldl_shifted(sigma)
        return Quantity(sigma.upper, self.dimension)

    def determinant_hull(self):
        """The determinant of a 3-by-3 matrix over the box of its entries' ranges, its range the
        exact hull up to rounding (A1.30).

        The determinant is linear in each entry, so over the box its least and greatest values lie
        at corners: each entry at its lower or its upper end. Each corner is the determinant of a
        matrix of exact entries, evaluated by determinant() with the corner rule (A0.8); the least
        of the corners' lower ends is at most the exact least corner, and the greatest of the upper
        ends at least the exact greatest. Both that hull and the expansion enclose every value the
        determinant takes on the box, so their intersection does too, and it is never wider than
        the expansion. The corners number 2**(entries with a range), so this is the 3-by-3 case;
        a larger matrix's determinant is the expansion, as determinant() gives it.
        """
        rows, cols = self.shape
        if rows != cols or rows > 3:  # A1.30: the corner hull is taken for a 1-, 2- or 3-by-3 matrix
            return self.determinant()
        flat = [entry for row in self.rows for entry in row]
        ranged = [k for k, entry in enumerate(flat) if entry.lower != entry.upper]
        low = high = None
        for mask in range(1 << len(ranged)):  # every corner: bit b picks an end of range b
            picks = [(mask >> b) & 1 for b in range(len(ranged))]
            cell = [entry.lower if entry.lower == entry.upper else entry.upper
                    for entry in flat]  # the degenerate entries stay at their value
            for pick, k in zip(picks, ranged):
                cell[k] = flat[k].lower if pick == 0 else flat[k].upper
            corner = Matrix([[Quantity(cell[i * cols + j], self.dimension)
                              for j in range(cols)] for i in range(rows)])
            value = corner.determinant()
            low = value.lower if low is None else min(low, value.lower)
            high = value.upper if high is None else max(high, value.upper)
        expansion = self.determinant()
        lower, upper = max(low, expansion.lower), min(high, expansion.upper)
        if lower > upper:  # A1.30: two enclosures of one number cannot miss each other
            raise ValueError("the corner hull and the expansion of a determinant miss each other (A1.30)")
        value = min(max(expansion.value, lower), upper)
        return Quantity.from_ends(value, lower, upper, expansion.dimension)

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
