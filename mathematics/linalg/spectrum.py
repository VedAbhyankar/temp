"""The spectrum of a Hermitian operator of discs, with proven enclosures of its eigenvalues, and the
evolution exp(-i t H / scale) of a Hermitian operator with its proven error (M2, sprint five;
audit 14a D1, D2; mathematics_advanced.md 2.2).

Two operations, each named and proved here:

- eigenvalue_enclosures(a): for a Hermitian operator a, the k-th eigenvalue in ascending order,
  enclosed in a Quantity range of a's dimension. The eigenvalue of the centre matrix is found by
  bisection on the count of eigenvalues below a shift (Sylvester's law of inertia), each count
  taken from the pivots of an LDL^† factorisation in disc arithmetic; the disc entries' radii
  are then carried by Weyl's perturbation theorem (Hermitian Bauer-Fike with condition number 1).
- evolution(a, time, scale): exp(-i time a / scale) as an Operator of discs, scaling and squaring
  with a Taylor series whose remainder is bounded; its error in the operator 2-norm is at most
  the Frobenius norm of the entries' radii, returned as a Quantity range.

Derivation: docs/notes/tier_notes/tier14a.md, "Spectrum and evolution (M2)".
"""

TIER = (14, "a")  # the tier that introduced this module

import math

from mathematics.core.enforcement import HELD, IndeterminateError, enforce
from mathematics.core.quantity import DIMENSIONLESS, DimensionError, Quantity, sqrt
from mathematics.geometry.complex_disc import (
    ComplexDisc,
    add,
    modulus,
    multiply,
    reciprocal,
    subtract,
)
from mathematics.linalg.operators import Operator, is_hermitian, product

BISECTION_TOLERANCE = 2.0**-50  # relative width of an eigenvalue's enclosure before Weyl's radii (A0.40)
TAYLOR_TOLERANCE = 2.0**-60  # the Taylor remainder's bound, per unit of the exponential's norm (A0.40)
MAX_BISECTIONS = 2200  # a guard on the loop: bisection of binary64 numbers ends well before this
SHIFT_FRACTIONS = (0.5, 0.381966011250105, 0.618033988749895, 0.27, 0.73)  # the shifts tried in turn


class ZeroPivot(IndeterminateError):
    """A pivot of a - x I is exactly zero: the shift x is one of the finitely many where a leading
    minor vanishes, and the count is taken at another shift (A14a.10)."""


def _centre_operator(a):
    """The operator of exact discs at the centres of a's entries (their radii dropped)."""
    return Operator([[ComplexDisc(z.re, z.im) for z in row] for row in a.entries])


def _radius_frobenius(a):
    """An upper bound for the Frobenius norm of the entries' radii, as a Quantity range's upper end.

    Proof: the radii are nonnegative and the square root is increasing, so sqrt of the sum of the
    squares of the radii (each rounded up by Quantity) bounds the Frobenius norm of the matrix of
    radii, which bounds every entrywise perturbation's 2-norm (||E||_2 <= ||E||_F, A0.8)."""
    total = Quantity(0.0)
    for row in a.entries:
        for z in row:
            total = total + Quantity(z.radius) * Quantity(z.radius)
    return sqrt(total).upper


def _check_hermitian_centre(a):
    """Refuse an operator whose centre is not Hermitian: its spectrum is not real (A14a.10)."""
    centre = _centre_operator(a)
    enforce(
        "A14a.10",
        is_hermitian(centre),
        "the spectrum of an operator is taken for a Hermitian operator: its centre matrix must "
        "satisfy a_ij = conj(a_ji) exactly",
        ValueError,
        lift=HELD,
    )
    return centre


def _rational(value):
    """A binary64 number as the exact rational (numerator, denominator), denominator positive."""
    return float(value).as_integer_ratio()


def _r_make(numerator, denominator):
    """The rational numerator / denominator in lowest terms, its denominator positive."""
    if denominator < 0:
        numerator, denominator = -numerator, -denominator
    g = math.gcd(numerator, denominator)
    return (numerator // g, denominator // g)


def _r_add(a, b):
    """a + b, exact."""
    return _r_make(a[0] * b[1] + b[0] * a[1], a[1] * b[1])


def _r_sub(a, b):
    """a - b, exact."""
    return _r_make(a[0] * b[1] - b[0] * a[1], a[1] * b[1])


def _r_mul(a, b):
    """a b, exact."""
    return _r_make(a[0] * b[0], a[1] * b[1])


def _r_div(a, b):
    """a / b, exact, for b nonzero."""
    return _r_make(a[0] * b[1], a[1] * b[0])


def _r_float(a):
    """The rational a as the nearest binary64 number, for a message only."""
    return a[0] / a[1]


def _negative_pivots(centre, x):
    """The number of eigenvalues of the centre matrix below the shift x, by exact rational
    arithmetic: the negative pivots of the LDL^† factorisation of C - x I (Sylvester, A14a.10).

    Proof. For Hermitian C and real x with C - x I nonsingular, Gauss elimination on the
    Hermitian matrix gives C - x I = L D L^† with L unit lower triangular and D diagonal and real
    (the Schur complement of a Hermitian matrix is Hermitian, so each pivot is real). Sylvester's
    law of inertia: the negative entries of D are as many as the negative eigenvalues of C - x I,
    that is, the eigenvalues of C below x. Every entry of C and the shift x are binary64 numbers,
    hence exact rationals (integer pairs, _rational), and every operation below is exact, so the sign of each pivot
    is exact and the count is an integer with no rounding. The imaginary part of a pivot is exactly
    zero, since the diagonal of a Hermitian matrix is real. A pivot that is exactly zero stops the
    count at this shift (ZeroPivot), and the caller takes another shift.
    """
    n = centre.size
    x = _rational(x)
    s = [[(_rational(centre[i][j].re), _rational(centre[i][j].im)) for j in range(n)] for i in range(n)]
    for i in range(n):
        s[i][i] = (_r_sub(s[i][i][0], x), s[i][i][1])
    negative = 0
    for k in range(n):
        pivot = s[k][k][0]
        if pivot[0] == 0:
            raise ZeroPivot(f"the pivot {k} of C - {_r_float(x)!r} I is exactly 0")
        if pivot[0] < 0:  # the denominator is positive, so the numerator carries the sign
            negative += 1
        for i in range(k + 1, n):
            aik = s[i][k]
            if aik[0][0] == 0 and aik[1][0] == 0:
                continue
            fr, fi = _r_div(aik[0], pivot), _r_div(aik[1], pivot)  # the multiplier a_ik / d_k
            for j in range(k + 1, n):
                br, bi = s[j][k]  # f conj(a_jk)
                if br[0] == 0 and bi[0] == 0:
                    continue
                re = _r_add(_r_mul(fr, br), _r_mul(fi, bi))
                im = _r_sub(_r_mul(fi, br), _r_mul(fr, bi))
                s[i][j] = (_r_sub(s[i][j][0], re), _r_sub(s[i][j][1], im))
    return negative


def _count(centre, lo, hi, fractions=SHIFT_FRACTIONS):
    """(N(x), x) for the first shift x = lo + f (hi - lo), among fractions, whose count is decided.

    The fractions are only a choice of the shift: any float x gives an exact count when every
    pivot is nonzero, and the first shift with no exact zero pivot is used. A pivot whose range
    straddles 0 is not retried: it is undecided and raises (A0.11)."""
    for f in fractions:
        x = lo + f * (hi - lo) if f != 0.5 else 0.5 * (lo + hi)
        if not lo < x < hi:
            continue
        try:
            return _negative_pivots(centre, x), x
        except ZeroPivot:
            continue
    raise IndeterminateError("every shift of the bisection has a zero pivot (A14a.10)")


def _gershgorin(centre):
    """A pair of floats (low, high) with every eigenvalue of the centre matrix between them.

    Proof (Gershgorin's theorem): each eigenvalue lies in a disc of centre a_ii and radius the sum
    over j != i of |a_ij|. The row sums are Quantity ranges (A0.8), so the ends are rounded
    outward, and the ends taken over the rows are the smallest lower and the largest upper end."""
    low = high = None
    for i in range(centre.size):
        reach = Quantity(0.0)
        for j in range(centre.size):
            if j != i:
                reach = reach + modulus(centre[i][j])
        diagonal = Quantity(centre[i][i].re)
        left = (diagonal - Quantity(reach.upper)).lower
        right = (diagonal + Quantity(reach.upper)).upper
        low = left if low is None else min(low, left)
        high = right if high is None else max(high, right)
    pad = 2.0**-40 * (1.0 + max(abs(low), abs(high)))  # the ends lie strictly outside the spectrum
    return low - pad, high + pad


def eigenvalue_enclosures(a, dimension=DIMENSIONLESS):
    """The eigenvalues of a Hermitian operator a in ascending order, each a Quantity range.

    Returns the list of ranges [lambda_1, ..., lambda_n], lambda_k the k-th smallest eigenvalue of
    the set of matrices a encloses; each range holds it, with its ends rounded outward (A0.8).

    Proof. For the centre matrix C (Hermitian, A14a.10) the counts N(x) of eigenvalues below x
    are exact integers by _negative_pivots. Bisection keeps lo and hi with N(lo) <= k - 1 and
    N(hi) >= k, so lambda_k(C) lies in [lo, hi): N(hi) >= k says at least k eigenvalues are below
    hi, and N(lo) <= k - 1 says fewer than k are below lo. Each midpoint is a binary64 number, and
    the loop ends when the interval is narrower than BISECTION_TOLERANCE times its scale. The
    starting ends are the Gershgorin bounds, which hold every eigenvalue, so N(low) = 0 and
    N(high) = n. For the entries' radii, Weyl's theorem for Hermitian matrices gives
    |lambda_k(A) - lambda_k(C)| <= ||A - C||_2 <= ||A - C||_F, and the Frobenius norm of the radii
    bounds it (_radius_frobenius). The range is [lo - e, hi + e] with e that bound, rounded up.

    Weyl's theorem: by Courant-Fischer, lambda_k(A) = min over subspaces of dimension n-k+1 of
    the max of the Rayleigh quotient, and |x* E x| <= ||E||_2 |x|^2 gives the shift of each lambda_k.
    """
    centre = _check_hermitian_centre(a)
    n = centre.size
    low, high = _gershgorin(centre)
    if _negative_pivots(centre, low) != 0 or _negative_pivots(centre, high) != n:  # the padded ends
        raise IndeterminateError("the Gershgorin ends do not bracket the spectrum (A14a.10)")
    radius = _radius_frobenius(a)
    enclosures = []
    for k in range(1, n + 1):
        lo, hi = low, high
        for _ in range(MAX_BISECTIONS):
            scale = max(abs(lo), abs(hi))
            if hi - lo <= BISECTION_TOLERANCE * scale:
                break
            if not lo < 0.5 * (lo + hi) < hi:
                break
            count, mid = _count(centre, lo, hi)
            if count >= k:
                hi = mid
            else:
                lo = mid
        else:
            raise IndeterminateError(f"bisection for eigenvalue {k} did not end (A0.40)")
        reach = Quantity(radius)
        enclosures.append(
            Quantity.from_ends(
                0.5 * (lo + hi),
                (Quantity(lo) - reach).lower,
                (Quantity(hi) + reach).upper,
                dimension,
            )
        )
    return enclosures


def _scalar_operator(factor, a):
    """factor * a, entrywise, as an operator (multiply, A0.8)."""
    return Operator([[multiply(factor, z) for z in row] for row in a.entries])


def _identity(n):
    """The identity matrix of discs, exact."""
    return Operator([[ComplexDisc(1.0 if i == j else 0.0) for j in range(n)] for i in range(n)])


def _operator_norm_bound(a):
    """An upper bound for the 2-norm of every matrix a encloses: the Frobenius norm of the moduli
    of the entries' ranges, sqrt(sum (|c_ij| + r_ij)^2), as a float rounded up (A0.8).

    Proof: each entry of a matrix in the set has modulus at most the upper end of modulus(z_ij)
    (the triangle inequality), and ||M||_2 <= ||M||_F."""
    total = Quantity(0.0)
    for row in a.entries:
        for z in row:
            top = Quantity(modulus(z).upper)
            total = total + top * top
    return sqrt(total).upper


def _taylor(c, bound):
    """The Taylor sum T = sum_{k <= K} c^k / k! of the disc matrix c, and the bound rho on the
    remainder's 2-norm, for every matrix c encloses with 2-norm at most bound <= 1/2.

    Proof. For ||M||_2 <= b, ||exp(M) - sum_{k<=K} M^k/k!||_2 <= sum_{k>K} b^k/k! <=
    (b^(K+1)/(K+1)!) / (1 - b/(K+2)), since (K+1+j)! >= (K+1)! (K+2)^j. K is the least integer
    with this bound at most TAYLOR_TOLERANCE. The terms are products of the disc matrices (product,
    proof there), and the sum of the terms holds the sum of the exact terms (add)."""
    n = c.size
    b = Quantity(bound)
    tail = b  # b^(K+1) / (K+1)! at K = 0
    order = 0
    while True:
        rho = tail / (Quantity(1.0) - b / Quantity(float(order + 2)))
        if rho.upper <= TAYLOR_TOLERANCE:
            break
        order += 1
        if order > 200:
            raise IndeterminateError("the Taylor series did not reach its tolerance (A0.40)")
        tail = tail * b / Quantity(float(order + 1))
    rho_bound = rho.upper
    k = order
    total = _identity(n)
    term = _identity(n)
    for j in range(1, k + 1):
        term = product(term, c)
        term = _scalar_operator(reciprocal(ComplexDisc(float(j))), term)
        total = _sum(total, term)
    return total, rho_bound


def _sum(a, b):
    """The entrywise disc sum of two operators of one size (add, A14a.9)."""
    return Operator([[add(a[i][j], b[i][j]) for j in range(a.size)] for i in range(a.size)])


def _widened(a, bound):
    """The operator with every entry's radius raised by the float bound: each entry of a matrix
    within 2-norm bound of a's centre lies within bound of it (|M_ij| <= ||M||_2 for every entry)."""
    rows = []
    for row in a.entries:
        out = []
        for z in row:
            reach = (Quantity(z.radius) + Quantity(bound)).upper
            out.append(ComplexDisc(z.re, z.im, reach, z.dimension))
        rows.append(out)
    return Operator(rows)


def evolution(a, time, scale=1.0):
    """exp(-i time a / scale) as an operator of discs, with the Frobenius norm of its entries'
    radii as the error bound in the 2-norm, and that bound as a Quantity range (M2, A14a.11).

    a: a Hermitian operator (its centre is checked, A14a.10) whose dimension, divided by scale's
    and multiplied by time's, is dimensionless; time and scale are Quantities or plain numbers
    (plain numbers are dimensionless). Returns (U, error), U an Operator, error a Quantity.

    Proof. Let c = -i time a / scale, a disc matrix, and b an upper bound for ||c||_2 (the
    Frobenius bound of _operator_norm_bound, scaled). Choose s with b / 2^s <= 1/2 and set
    d = c / 2^s, scaling by an exact power of two. For each matrix M that d encloses, the
    exponential exp(M) lies in the Taylor sum of _taylor plus a remainder of 2-norm at most rho,
    so each entry of exp(M) lies within rho of the entry of the Taylor sum (|x_ij| <= ||x||_2).
    Let Z_0 be the Taylor sum with its radii raised by rho: it encloses exp(d) entrywise.
    Squaring s times, Z_{m+1} = Z_m Z_m, encloses exp(2^m d) entrywise by the proof of product,
    since each entry of a product of matrices in the sets is the sum of products of their entries,
    which the disc sums hold. After s squarings Z encloses exp(c) = exp(-i time a / scale).
    The entrywise enclosure gives ||U - exp(c)||_2 <= ||U - exp(c)||_F <= the Frobenius norm of
    the radii, which is returned, rounded up (A0.8). No unitarity of the exact step is used, so
    the bound holds for every Hermitian a in the set.
    """
    n = a.size
    factor = _time_factor(time, scale, a)
    c = _scalar_operator(factor, a)
    bound = _operator_norm_bound(c)
    s = 0
    while bound / (2.0**s) > 0.5:
        s += 1
    d = _scalar_operator(ComplexDisc(1.0 / (2.0**s)), c)
    taylor, rho = _taylor(d, bound / (2.0**s))
    z = _widened(taylor, rho)
    for _ in range(s):
        z = product(z, z)
    total = Quantity(0.0)
    for row in z.entries:
        for w in row:
            total = total + Quantity(w.radius) * Quantity(w.radius)
    error = sqrt(total)
    return z, error


def _time_factor(time, scale, a):
    """-i time / scale as a disc, with the dimension of time over scale; the product with a's
    entries must be dimensionless (A14a.11), else the exponent is refused."""
    t = time if isinstance(time, Quantity) else Quantity(float(time))
    s = scale if isinstance(scale, Quantity) else Quantity(float(scale))
    ratio = t / s
    enforce(
        "A14a.11",
        a.entries[0][0].dimension * ratio.dimension == DIMENSIONLESS,
        f"the exponent -i time a / scale is dimensionless: a's dimension times {ratio.dimension} is not",
        DimensionError,
        lift=HELD,
    )
    return ComplexDisc(0.0, -ratio.value, ratio.radius, ratio.dimension)
