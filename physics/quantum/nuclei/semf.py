"""The Bethe–Weizsäcker semi-empirical binding energy, its coefficients fitted (A14e.2).

    B(A, Z) = a_V A − a_S A^(2/3) − a_C Z(Z − 1)/A^(1/3) − a_A (A − 2Z)^2/A + δ(A, Z)

with the pairing term δ = +a_P/√A for even Z and even N, −a_P/√A for odd Z and odd N, and 0
for odd A. Every term is linear in the five coefficients, so the least-squares fit is the
solution of the normal equations, solved here in pure Python (Gauss elimination with partial
pivoting). The fit is unweighted: the formula's residuals are of order a megaelectronvolt,
far above every measured uncertainty, so weights would only favour the few most precisely
measured nuclides.

A14e.2: the formula is a fit, and it is used for A ≥ A_MIN = 16 only, the range its
coefficients were fitted on; a nucleus below that range is refused.
"""

TIER = (14, "e")  # the tier that introduced this module

from math import sqrt

A_MIN = 16  # A14e.2: the fitted range; below it the formula is refused

# The fitted coefficients, MeV: a_V, a_S, a_C, a_A, a_P. Fitted by fit_coefficients to the
# 2484 AME 2020 nuclides with measured mass excesses and A >= 16 (the test refits them). The
# formula's residual RMS on those rows is 3.313 MeV; its B/A peak is at A = 58 (Z = 26).
FITTED = (15.41375, 16.86018, 0.69524, 22.49747, 12.02782)


def pairing_sign(Z, A):
    """+1 for even-even, −1 for odd-odd, 0 for odd A (the pairing term's sign)."""
    if A % 2:
        return 0.0
    return 1.0 if Z % 2 == 0 else -1.0


def terms(Z, A):
    """The five terms of B(A, Z), each multiplied by its coefficient in the formula."""
    return (
        float(A),
        -(A ** (2.0 / 3.0)),
        -Z * (Z - 1) / (A ** (1.0 / 3.0)),
        -((A - 2 * Z) ** 2) / A,
        pairing_sign(Z, A) / sqrt(A),
    )


def semf_binding_mev(Z, A, coefficients=None):
    """The formula's binding energy B(A, Z), in MeV (A14e.2 refuses A below A_MIN)."""
    if A < A_MIN:  # A14e.2
        raise ValueError(f"A14e.2: the formula is fitted for A >= {A_MIN}; A = {A} is outside")
    coefficients = FITTED if coefficients is None else coefficients
    return sum(c * t for c, t in zip(coefficients, terms(Z, A)))


def fit_coefficients(rows):
    """The least-squares coefficients for rows (Z, A, B in MeV), A ≥ A_MIN (A14e.2)."""
    for _, A, _ in rows:
        if A < A_MIN:  # A14e.2
            raise ValueError(f"A14e.2: the fit is over A >= {A_MIN}; A = {A} is outside")
    size = 5
    normal = [[0.0] * size for _ in range(size)]
    rhs = [0.0] * size
    for Z, A, B in rows:
        x = terms(Z, A)
        for i in range(size):
            rhs[i] += x[i] * B
            for j in range(size):
                normal[i][j] += x[i] * x[j]
    return tuple(_solve(normal, rhs))


def _solve(matrix, vector):
    """Solve matrix · x = vector by Gauss elimination with partial pivoting."""
    n = len(vector)
    rows = [list(matrix[i]) + [vector[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(col + 1, n):
            factor = rows[r][col] / rows[col][col]
            for c in range(col, n + 1):
                rows[r][c] -= factor * rows[col][c]
    solution = [0.0] * n
    for r in range(n - 1, -1, -1):
        total = rows[r][n] - sum(rows[r][c] * solution[c] for c in range(r + 1, n))
        solution[r] = total / rows[r][r]
    return solution


def residual_rms(rows, coefficients=None):
    """The root-mean-square of B − formula over rows (Z, A, B in MeV), in MeV."""
    squares = [(B - semf_binding_mev(Z, A, coefficients)) ** 2 for Z, A, B in rows]
    return sqrt(sum(squares) / len(squares))


def peak(coefficients=None, a_min=20, a_max=250):
    """The mass number where B/A peaks, with its Z (the most bound isobar) and B/A in MeV.

    For each A, Z is the integer that maximises B(A, Z); the peak is the A maximising B/A.
    """
    best = None
    for A in range(a_min, a_max + 1):
        Z_best = max(range(1, A), key=lambda Z: semf_binding_mev(Z, A, coefficients))
        per_nucleon = semf_binding_mev(Z_best, A, coefficients) / A
        if best is None or per_nucleon > best[2]:
            best = (A, Z_best, per_nucleon)
    return best
