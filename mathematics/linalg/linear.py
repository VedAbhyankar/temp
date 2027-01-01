"""Small linear systems in either arithmetic: the mass matrix's factors and solves.

M q_ddot = f is solved by Cholesky's factorization in its square-root-free form,
M = L D L^T, L unit lower triangular and D diagonal. Each pivot D_k is a range in the
proven arithmetic, and a pivot whose range reaches zero refuses the state (A10.3):
there the coordinates fail, as a spherical pendulum's azimuth does at its pole.

Derivation: docs/notes/tier_notes/tier10.md, "The mass matrix and its pivots".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import Quantity


class SingularMassError(ValueError):
    """A mass matrix whose pivot may be zero or below: the coordinates fail here (A10.3)."""


def _lowest(pivot):
    """The least value a pivot's range allows: its lower end, or a float's own value."""
    if isinstance(pivot, Quantity):
        return pivot.lower
    return getattr(pivot, "value", pivot)


def cholesky(matrix):
    """(L, D) with matrix = L D L^T, L unit lower triangular, D the pivots (A10.3).

    A pivot whose range reaches zero refuses the matrix: SingularMassError."""
    n = len(matrix)
    lower = [[None] * n for _ in range(n)]
    pivots = []
    for j in range(n):
        d = matrix[j][j]
        for k in range(j):
            d = d - lower[j][k] * lower[j][k] * pivots[k]
        if _lowest(d) <= 0.0:  # A10.3: the mass matrix must be surely positive definite
            raise SingularMassError(
                f"the mass matrix's pivot {j + 1} may be zero or below, {d}: the coordinates "
                "fail here (A10.3)"
            )
        pivots.append(d)
        for i in range(j + 1, n):
            s = matrix[i][j]
            for k in range(j):
                s = s - lower[i][k] * lower[j][k] * pivots[k]
            lower[i][j] = s / d
    return lower, pivots


def solve(matrix, right):
    """x with matrix x = right, by the factors L D L^T (A10.3)."""
    lower, pivots = cholesky(matrix)
    return solve_factored(lower, pivots, right)


def solve_factored(lower, pivots, right):
    """x with L D L^T x = right: forward, diagonal, then backward substitution."""
    n = len(right)
    y = list(right)
    for i in range(n):
        for k in range(i):
            y[i] = y[i] - lower[i][k] * y[k]
    x = [y[i] / pivots[i] for i in range(n)]
    for i in reversed(range(n)):
        for k in range(i + 1, n):
            x[i] = x[i] - lower[k][i] * x[k]
    return x


def determinant(matrix):
    """det M, the product of the pivots of M = L D L^T (A10.3)."""
    _, pivots = cholesky(matrix)
    total = pivots[0]
    for d in pivots[1:]:
        total = total * d
    return total


def general_solve(matrix, right):
    """x with matrix x = right for any square matrix with nonzero pivots, by Gaussian
    elimination with the largest pivot in each column chosen by its middle."""
    n = len(right)
    a = [list(row) + [right[i]] for i, row in enumerate(matrix)]
    for j in range(n):
        best = max(range(j, n), key=lambda i: abs(_middle(a[i][j])))
        a[j], a[best] = a[best], a[j]
        for i in range(j + 1, n):
            factor = a[i][j] / a[j][j]
            a[i] = [a[i][k] - factor * a[j][k] for k in range(n + 1)]
    x = [None] * n
    for i in reversed(range(n)):
        s = a[i][n]
        for k in range(i + 1, n):
            s = s - a[i][k] * x[k]
        x[i] = s / a[i][i]
    return x


def inverse(matrix):
    """The inverse of a square matrix via one O(n^3) LU factorization and n back-substitutions."""
    n = len(matrix)
    zero, one = _unit_entries(matrix)
    # Augmented [matrix | I] eliminated in a single pass.
    a = [list(matrix[i]) + [one if i == j else zero for j in range(n)] for i in range(n)]
    for j in range(n):
        best = max(range(j, n), key=lambda i: abs(_middle(a[i][j])))
        if best != j:
            a[j], a[best] = a[best], a[j]
        pivot = a[j][j]
        for i in range(j + 1, n):
            factor = a[i][j] / pivot
            row_i, row_j = a[i], a[j]
            for k in range(j + 1, 2 * n):
                row_i[k] = row_i[k] - factor * row_j[k]
    inv = [[None] * n for _ in range(n)]
    for i in reversed(range(n)):
        pivot = a[i][i]
        row_i = a[i]
        for col in range(n):
            s = row_i[n + col]
            for k in range(i + 1, n):
                s = s - row_i[k] * inv[k][col]
            inv[i][col] = s / pivot
    return inv


def multiply(a, b):
    """The matrix product a b."""
    return [[_sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))]
            for i in range(len(a))]  # fmt: skip


def transpose(a):
    """The transpose A^T of a rectangular matrix `a`, returned as a list of row lists."""
    return [list(row) for row in zip(*a)]


def identity(n, like=0.0):
    """The n by n identity, its entries plain numbers of `like`'s kind."""
    zero, one = (Quantity(0.0), Quantity(1.0)) if isinstance(like, Quantity) else (0.0, 1.0)
    return [[one if i == j else zero for j in range(n)] for i in range(n)]


def _unit_entries(matrix):
    if isinstance(matrix[0][0], Quantity):
        return Quantity(0.0), Quantity(1.0)
    return 0.0, 1.0


def _middle(value):
    return value.value if hasattr(value, "value") else value


def _sum(terms):
    total = None
    for term in terms:
        total = term if total is None else total + term
    return total
