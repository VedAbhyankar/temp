"""Tier 14b.5: the spherical harmonics Y_lm(theta, phi), the ladder operators on the m index, and the real orbitals.

The harmonics carry the angular part of hydrogen's wave function, psi_nlm = R_nl(r) Y_lm(theta, phi). With the
Condon-Shortley phase (A14b.8), for 0 <= m <= l,

    Y_lm(theta, phi) = N_lm P_l^m(cos theta) e^{i m phi},   N_lm = sqrt((2l+1)/(4 pi) (l-m)!/(l+m)!),

and Y_{l,-m} = (-1)^m conj(Y_lm). P_l^m is the associated Legendre function
P_l^m(x) = (-1)^m (1-x^2)^{m/2} d^m P_l / dx^m, which the recurrence in x = cos theta gives without
differentiation:

    P_m^m(x)     = (-1)^m (2m-1)!! (1-x^2)^{m/2}      (from P_0 = 1 and the product rule on (x^2-1)^m),
    P_{m+1}^m(x) = (2m+1) x P_m^m(x),
    (l-m) P_l^m(x) = (2l-1) x P_{l-1}^m(x) - (l+m-1) P_{l-2}^m(x)     (Legendre's recurrence, differentiated m times).

On 0 <= theta <= pi, sin theta >= 0, so (1-x^2)^{m/2} = sin^m theta, and the recurrence needs only cos and sin, which
Tier 1's ranges give. The normalisation follows from int_{-1}^{1} [P_l^m]^2 dx = 2 (l+m)! / ((2l+1) (l-m)!) and
int |Y|^2 dOmega = 1 with dOmega = dx dphi; the sum over m of |Y_lm|^2 is (2l+1)/(4 pi) at every point (the addition
theorem), which bounds every |Y_lm| by sqrt((2l+1)/(4 pi)) (proven range, A14b.8).

Every value is a disc of complex_disc.py (M1): the centre is the nominal value and the radius the proven enclosure, by
the proofs of the disc operations used. The plain reading for the quadrature below is the centre.

The ladder operators act on the m index as Tier 14a's Operators (M2), in units of hbar = 1 (atomic units):
L+ |l,m> = sqrt(l(l+1) - m(m+1)) |l,m+1>, L- |l,m> = sqrt(l(l+1) - m(m-1)) |l,m-1>, L_z |l,m> = m |l,m>, and
L^2 = L_z^2 + (L+ L- + L- L+)/2 = l(l+1) times the identity.

The real orbitals are the combinations of +m and -m that are real functions (p_x, p_y, p_z, d_xy, ...), with the sign
(-1)^m of Condon-Shortley removed so that p_x is +x/r.

Derivation: docs/notes/tier_notes/tier14b.md, "Orbitals in three dimensions".
"""

TIER = (14, "b")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, sqrt
from mathematics.special.angles import PI, cos, sin
from mathematics.geometry.complex_disc import (
    ComplexDisc,
    add,
    conjugate,
    divide,
    expi,
    multiply,
    negate,
    subtract,
)
from mathematics.linalg.operators import Operator, add_operators, commutator, product

POLAR_LOW = 0.0  # rad: the polar angle's range, where sin theta >= 0 (A14b.8)
POLAR_HIGH = math.pi  # rad: the same range's upper end, the float pi (A14b.8)


def _check_indices(l, m):
    """Refuse indices that are not integers with 0 <= |m| <= l (A14b.8)."""
    ok = isinstance(l, int) and isinstance(m, int) and not isinstance(l, bool) and not isinstance(m, bool)
    if not ok or l < 0 or abs(m) > l:
        raise ValueError(f"the harmonics need integers l >= 0 and |m| <= l; got l = {l!r}, m = {m!r} (A14b.8)")


def _check_polar(theta):
    """Refuse a polar angle outside [0, pi], where sin theta >= 0 and (1 - x^2)^(m/2) = sin^m theta (A14b.8)."""
    if not POLAR_LOW <= theta <= POLAR_HIGH:
        raise ValueError(f"the polar angle must lie in [0, pi], not {theta!r} (A14b.8)")


def _real_disc(q):
    """The disc of a real Quantity range: centre q.value, radius q.radius, no imaginary part."""
    return ComplexDisc(q.value, 0.0, q.radius)


def _double_factorial(k):
    """k!! for k >= -1, with (-1)!! = 1 (exact integer, as a float for the disc)."""
    out = 1
    while k > 1:
        out *= k
        k -= 2
    return out


def _legendre(l, m, x, s):
    """P_l^m(x) for 0 <= m <= l, as a disc, from the disc x = cos theta and s = sin theta (the recurrence of the
    module's docstring, A14b.8). Each step is one disc operation, so its enclosure is that of complex_disc."""
    sign = -1.0 if m % 2 else 1.0
    p_mm = ComplexDisc(sign * _double_factorial(2 * m - 1))  # (-1)^m (2m-1)!!
    for _ in range(m):
        p_mm = multiply(p_mm, s)  # times sin^m theta
    if l == m:
        return p_mm
    p_prev = p_mm
    p_cur = multiply(multiply(x, ComplexDisc(2.0 * m + 1.0)), p_mm)  # P_{m+1}^m
    for k in range(m + 2, l + 1):
        # (k-m) P_k^m = (2k-1) x P_{k-1}^m - (k+m-1) P_{k-2}^m
        upper = multiply(ComplexDisc(2.0 * k - 1.0), multiply(x, p_cur))
        lower = multiply(ComplexDisc(float(k + m - 1)), p_prev)
        p_next = divide(subtract(upper, lower), ComplexDisc(float(k - m)))
        p_prev, p_cur = p_cur, p_next
    return p_cur


def _normalisation(l, m):
    """N_lm = sqrt((2l+1)/(4 pi) (l-m)!/(l+m)!) as a range: the square root of a ratio of exact integers over 4 pi."""
    numerator = Quantity(float((2 * l + 1) * math.factorial(l - m)))
    denominator = Quantity(float(math.factorial(l + m))) * 4.0 * PI
    return sqrt(numerator / denominator)


def spherical_harmonic(l, m, theta, phi):
    """Y_lm(theta, phi) as a complex disc, with the Condon-Shortley phase (A14b.8).

    The angles are binary64 numbers, exact as given (their ranges hold the exact trigonometric values). The disc
    holds the value Y_lm for the exact angles: the disc operations of _legendre, the normalisation range and the
    phase e^{i m phi} (expi, A1.8) each enclose their exact value, and the products of discs hold the exact products
    (complex_disc.multiply). For m < 0 the disc is (-1)^m conj(Y_l,|m|). Refused outside integers |m| <= l and
    polar angles outside [0, pi] (A14b.8).
    """
    _check_indices(l, m)
    _check_polar(theta)
    a = abs(m)
    cos_theta = cos(Quantity(theta))
    sin_theta = sin(Quantity(theta))
    x = _real_disc(cos_theta)
    s = _real_disc(sin_theta)
    legendre = _legendre(l, a, x, s)
    norm = _real_disc(_normalisation(l, a))
    phase = expi(Quantity(phi) * float(a))  # e^{i |m| phi}, its range holds the exact phase (A1.8)
    value = multiply(multiply(norm, legendre), phase)
    if m >= 0:
        return value
    # Y_{l,-a} = (-1)^a conj(Y_la)
    conj = conjugate(value)
    return negate(conj) if a % 2 else conj


def harmonic_value(l, m, theta, phi):
    """The centre of spherical_harmonic as a Python complex number: the plain reading for quadratures and plots."""
    z = spherical_harmonic(l, m, theta, phi)
    return complex(z.re, z.im)


def _holds_real(z, value):
    """Whether the disc z holds the real number value, decided by a range (A0.8): the difference of the centre's
    real part and the value, with its outward range, lies within the radius at both ends."""
    gap = Quantity(value) - Quantity(z.re)
    return abs(z.im) <= z.radius and max(abs(gap.lower), abs(gap.upper)) <= z.radius


def gauss_legendre(n):
    """The n Gauss-Legendre nodes x_i in (-1, 1) and weights w_i, by Newton's method on P_n (floats).

    Exact for every polynomial of degree at most 2n - 1 on [-1, 1] (Gauss's theorem). The nodes are roots of P_n found
    to the binary64 spacing; their rounding moves each weighted sum by a few 2^-53, the estimate used in the
    quadrature's error (A14b.9).
    """
    if not isinstance(n, int) or n < 1:
        raise ValueError(f"a Gauss rule needs n a positive integer, not {n!r} (A14b.9)")
    nodes, weights = [], []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(200):
            p_prev, p_cur = 1.0, x
            for k in range(2, n + 1):
                p_prev, p_cur = p_cur, ((2 * k - 1) * x * p_cur - (k - 1) * p_prev) / k
            derivative = n * (x * p_cur - p_prev) / (x * x - 1.0)
            step = p_cur / derivative
            x -= step
            if abs(step) < 1e-17:
                break
        p_prev, p_cur = 1.0, x
        for k in range(2, n + 1):
            p_prev, p_cur = p_cur, ((2 * k - 1) * x * p_cur - (k - 1) * p_prev) / k
        derivative = n * (x * p_cur - p_prev) / (x * x - 1.0)
        nodes.append(x)
        weights.append(2.0 / ((1.0 - x * x) * derivative * derivative))
    return nodes, weights


def sphere_quadrature(n_theta, n_phi):
    """The product rule on the sphere: Gauss-Legendre in x = cos theta with n_theta points, and n_phi equal steps in
    phi with weight 2 pi / n_phi. Returns a list of (theta_i, phi_j, weight_ij) (A14b.9)."""
    xs, ws = gauss_legendre(n_theta)
    points = []
    for x, w in zip(xs, ws):
        theta = math.acos(x)
        for j in range(n_phi):
            points.append((theta, 2.0 * math.pi * j / n_phi, w * 2.0 * math.pi / n_phi))
    return points


def sphere_gram(lmax, n_theta=4, n_phi=8):
    """The Gram matrix of the harmonics up to lmax by the product rule, with its error bound (A14b.9).

    Returns (basis, gram, bound): basis the list of (l, m); gram[a][b] the sum of w conj(Y_a) Y_b over the rule's
    points, as a complex number; bound[a][b] a bound on its distance from the exact integral, the sum of the weights
    times the enclosures' radii of each product (|conj(x) y - conj(c) d| <= |d| |c| + |x - c| |d| ... with the discs'
    radii), plus the float summation's estimate. Exact in exact arithmetic for lmax <= 3 with n_theta = 4, n_phi = 8:
    the integrand has degree at most 2 lmax in x and a trigonometric degree below n_phi (A14b.9).
    """
    basis = [(l, m) for l in range(lmax + 1) for m in range(-l, l + 1)]
    points = sphere_quadrature(n_theta, n_phi)
    samples = [[spherical_harmonic(l, m, theta, phi) for (l, m) in basis] for (theta, phi, _) in points]
    size = len(basis)
    gram = [[0j] * size for _ in range(size)]
    bound = [[0.0] * size for _ in range(size)]
    for p, (_, _, w) in enumerate(points):
        for a in range(size):
            za = samples[p][a]
            ca, ra = complex(za.re, za.im), za.radius
            for b in range(size):
                zb = samples[p][b]
                cb, rb = complex(zb.re, zb.im), zb.radius
                gram[a][b] += w * ca.conjugate() * cb
                bound[a][b] += w * (abs(ca) * rb + abs(cb) * ra + ra * rb)
    # the float summation's own rounding, a few binary64 spacings of each term's size (labelled estimate, A14b.9)
    for a in range(size):
        for b in range(size):
            bound[a][b] += 4.0 * 2.0 ** -52 * sum(
                abs(w * samples[p][a].re * samples[p][b].re) + abs(w * samples[p][a].im * samples[p][b].im)
                for p, (_, _, w) in enumerate(points)
            )
    return basis, gram, bound


def _lowering_entries(l):
    """The matrix elements sqrt(l(l+1) - m(m+1)) of L+ on the m index, for m = -l .. l - 1, as discs (M2, Tier 0 ranges)."""
    entries = {}
    for m in range(-l, l):
        entries[m] = sqrt(Quantity(float(l * (l + 1) - m * (m + 1))))
    return entries


def ladder(l):
    """The operators L+, L-, L_z and L^2 on the 2l + 1 states |l, m> (index i = m + l), in units of hbar = 1.

    L+ and L- are Operators of M2 whose entries are the ranges of sqrt(l(l+1) - m(m+1)) (Tier 0's sqrt holds the
    exact root); L_z is diagonal with entries m; L^2 is built from the products of M2 (product, add_operators) and the
    exact factor 1/2. Refused for an integer l below 0 (A14b.8).
    """
    if not isinstance(l, int) or isinstance(l, bool) or l < 0:
        raise ValueError(f"the ladder operators need an integer l >= 0, not {l!r} (A14b.8)")
    size = 2 * l + 1
    plus = [[ComplexDisc(0.0) for _ in range(size)] for _ in range(size)]
    minus = [[ComplexDisc(0.0) for _ in range(size)] for _ in range(size)]
    for m, root in _lowering_entries(l).items():
        plus[m + 1 + l][m + l] = _real_disc(root)  # L+ |m> -> sqrt(l(l+1) - m(m+1)) |m+1>
        minus[m + l][m + 1 + l] = _real_disc(root)  # L- |m+1> -> the same element, the adjoint of L+
    l_plus = Operator(plus)
    l_minus = Operator(minus)
    l_z = Operator([[ComplexDisc(float(i - l) if i == j else 0.0) for j in range(size)] for i in range(size)])
    half = ComplexDisc(0.5)  # exact
    up_down = product(l_plus, l_minus)
    down_up = product(l_minus, l_plus)
    sum_of_products = Operator(
        [[multiply(half, add(up_down[i][j], down_up[i][j])) for j in range(size)] for i in range(size)]
    )
    squared = add_operators(product(l_z, l_z), sum_of_products)  # L^2 = L_z^2 + (L+ L- + L- L+)/2
    return l_plus, l_minus, l_z, squared


def ladder_checks(l):
    """The ladder's identities as enclosures: [L+, L-] = 2 L_z, [L_z, L+] = L+, and L^2 = l(l+1) (A14b.8). Returns
    a dict of the names to whether each holds, decided by ranges (_holds_real on every entry)."""
    l_plus, l_minus, l_z, squared = ladder(l)
    size = 2 * l + 1
    commutator_pm = commutator(l_plus, l_minus)
    commutator_zp = commutator(l_z, l_plus)
    results = {}
    results["[L+, L-] = 2 L_z"] = all(
        _holds_real(commutator_pm[i][j], 2.0 * (i - l) if i == j else 0.0) for i in range(size) for j in range(size)
    )
    results["[L_z, L+] = L+"] = all(
        _overlaps(commutator_zp[i][j], l_plus[i][j]) for i in range(size) for j in range(size)
    )
    results["L^2 = l(l+1)"] = all(
        _holds_real(squared[i][j], float(l * (l + 1)) if i == j else 0.0) for i in range(size) for j in range(size)
    )
    return results


def _overlaps(z, w):
    """Whether the discs z and w share a point, decided by their radii: |c_z - c_w| <= r_z + r_w (A0.9, validated by
    overlapping ranges). Two enclosures of one exact value always overlap, so a failure is a defect in one of them."""
    gap = math.hypot(z.re - w.re, z.im - w.im)
    return gap <= z.radius + w.radius


def real_harmonic(l, m, kind, theta, phi):
    """The real orbital of the pair +-m at (theta, phi), as a real complex disc (A14b.8).

    For m > 0, 'cos' gives (-1)^m sqrt2 Re Y_lm and 'sin' gives (-1)^m sqrt2 Im Y_lm; the sign (-1)^m removes the
    Condon-Shortley phase, so that p_x = +sqrt(3/4pi) sin theta cos phi. For m = 0 the real harmonic is Y_l0 (kind
    'cos'). The real part of a disc holds the real part of each of its points, so the result's enclosure is that
    of the part taken (complex_disc.multiply by the exact sign and the range of sqrt2).
    """
    if kind not in ("cos", "sin"):
        raise ValueError(f"a real harmonic is 'cos' or 'sin', not {kind!r} (A14b.8)")
    if m < 0:
        raise ValueError(f"a real harmonic takes m >= 0, not {m!r} (A14b.8)")
    z = spherical_harmonic(l, m, theta, phi)
    if m == 0:
        if kind == "sin":
            raise ValueError("the m = 0 real harmonic is Y_l0; it has no sine form (A14b.8)")
        return ComplexDisc(z.re, 0.0, z.radius)
    sign = -1.0 if m % 2 else 1.0
    part = ComplexDisc(z.re if kind == "cos" else z.im, 0.0, z.radius)
    return multiply(multiply(_real_disc(sqrt(Quantity(2.0))), ComplexDisc(sign)), part)


REAL_ORBITALS = {
    "s": (0, 0, "cos"),
    "p_z": (1, 0, "cos"),
    "p_x": (1, 1, "cos"),
    "p_y": (1, 1, "sin"),
    "d_z2": (2, 0, "cos"),
    "d_xz": (2, 1, "cos"),
    "d_yz": (2, 1, "sin"),
    "d_x2_y2": (2, 2, "cos"),
    "d_xy": (2, 2, "sin"),
}  # name -> (l, m, kind): the real orbitals of the table, each a combination of +m and -m (A14b.8)


def real_orbital(name, theta, phi):
    """The real orbital called name (a key of REAL_ORBITALS) at (theta, phi), as a real complex disc (A14b.8)."""
    if name not in REAL_ORBITALS:
        raise ValueError(f"no real orbital called {name!r}; the table has {sorted(REAL_ORBITALS)} (A14b.8)")
    l, m, kind = REAL_ORBITALS[name]
    return real_harmonic(l, m, kind, theta, phi)
