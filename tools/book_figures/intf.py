"""Interlude F, curvature: the numbers the text reads by {{eval}}.

A metric is a function of the coordinates returning its components as a list of rows. The Christoffel
symbols are taken from it by central differences of step delta, and the Riemann tensor by central
differences of those; a geodesic and a parallel transport are stepped by the classical Runge-Kutta method
of order four. Every function here is checked against a closed form the text derives (the sphere's
symbols, its curvature 1/R^2, the turn of a vector carried round a circle of latitude), and the gap is
printed beside the step that made it. The survey triangle of Gauss's Article 28 is reduced with the
Earth's ellipsoid from the record EARTH_SHAPE (IERS Conventions 2010, Table 1.1).
"""

import math

from simulation.datasets import earth_shape

ARCSEC = 180.0 * 3600.0 / math.pi  # arcseconds in a radian


def number(value, digits):
    return f"{value:.{digits}f}".replace("-", "−")


def sci(value, digits=2):
    exponent = math.floor(math.log10(abs(value)))
    mantissa = value / 10**exponent
    sup = str(exponent).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{mantissa:.{digits - 1}f} × 10{sup}".replace("-", "−")


# ---------------------------------------------------------------- metrics


def sphere(radius=1.0):
    """ds² = R²(dθ² + sin²θ dφ²), coordinates (θ, φ)."""

    def g(x):
        s = math.sin(x[0])
        return [[radius * radius, 0.0], [0.0, radius * radius * s * s]]

    return g


def schwarzschild_plane(rs=1.0, c=1.0):
    """The equatorial Schwarzschild metric, coordinates (t, r, φ) (eq. 26/schwarzschild-metric)."""

    def g(x):
        f = 1.0 - rs / x[1]
        return [[-f * c * c, 0.0, 0.0], [0.0, 1.0 / f, 0.0], [0.0, 0.0, x[1] * x[1]]]

    return g


def inverse(m):
    """The inverse of a square matrix by Gauss-Jordan elimination with partial pivoting."""
    n = len(m)
    a = [list(row) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if a[pivot][col] == 0.0:
            raise ValueError("the metric is singular here: no inverse")
        a[col], a[pivot] = a[pivot], a[col]
        p = a[col][col]
        a[col] = [v / p for v in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0.0:
                f = a[r][col]
                a[r] = [v - f * w for v, w in zip(a[r], a[col])]
    return [row[n:] for row in a]


def _shift(x, k, h):
    y = list(x)
    y[k] += h
    return y


def metric_derivative(g, x, delta):
    """dg[k][i][j] = ∂_k g_ij by the central difference (g(x + δe_k) − g(x − δe_k))/(2δ)."""
    n = len(x)
    out = []
    for k in range(n):
        plus, minus = g(_shift(x, k, delta)), g(_shift(x, k, -delta))
        out.append([[(plus[i][j] - minus[i][j]) / (2.0 * delta) for j in range(n)] for i in range(n)])
    return out


def christoffel(g, x, delta=1e-5):
    """Γ[m][i][j] = ½ g^mk (∂_i g_kj + ∂_j g_ki − ∂_k g_ij), the derivatives by central differences."""
    n = len(x)
    ginv = inverse(g(x))
    dg = metric_derivative(g, x, delta)
    low = [[[0.5 * (dg[i][k][j] + dg[j][k][i] - dg[k][i][j]) for j in range(n)] for i in range(n)]
           for k in range(n)]  # fmt: skip
    return [[[sum(ginv[m][k] * low[k][i][j] for k in range(n)) for j in range(n)] for i in range(n)]
            for m in range(n)]  # fmt: skip


def riemann(g, x, delta=1e-3, inner=1e-5):
    """R[m][j][k][l] = ∂_k Γ^m_lj − ∂_l Γ^m_kj + Γ^m_kn Γ^n_lj − Γ^m_ln Γ^n_kj, the outer derivatives by
    central differences of step delta, the symbols themselves by differences of step inner."""
    n = len(x)
    gam = christoffel(g, x, inner)
    dgam = []
    for k in range(n):
        p, q = christoffel(g, _shift(x, k, delta), inner), christoffel(g, _shift(x, k, -delta), inner)
        dgam.append([[[(p[m][i][j] - q[m][i][j]) / (2.0 * delta) for j in range(n)] for i in range(n)]
                     for m in range(n)])  # fmt: skip
    r = [[[[0.0] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for m in range(n):
        for j in range(n):
            for k in range(n):
                for l in range(n):
                    value = dgam[k][m][l][j] - dgam[l][m][k][j]
                    value += sum(gam[m][k][s] * gam[s][l][j] - gam[m][l][s] * gam[s][k][j] for s in range(n))
                    r[m][j][k][l] = value
    return r


# ---------------------------------------------------------------- the sphere's closed forms


def sphere_symbols_check(theta=1.0, delta=1e-5):
    """(Γ^θ_φφ, −sinθ cosθ, Γ^φ_θφ, cot θ) on the unit sphere: the differenced and the exact."""
    gam = christoffel(sphere(), [theta, 0.3], delta)
    return gam[0][1][1], -math.sin(theta) * math.cos(theta), gam[1][0][1], math.cos(theta) / math.sin(theta)


def sphere_curvature(theta=1.0, delta=1e-3, inner=1e-5, radius=1.0):
    """K = R_θφθφ/det g, with R_θφθφ = g_θθ R^θ_φθφ, from differences; 1/R² exactly."""
    g = sphere(radius)
    x = [theta, 0.3]
    r = riemann(g, x, delta, inner)
    m = g(x)
    return m[0][0] * r[0][1][0][1] / (m[0][0] * m[1][1] - m[0][1] * m[1][0])


def curvature_table(theta=1.0):
    """[(δ, K − 1)] on the unit sphere for outer steps δ, inner step δ/100 (at least 1e-7)."""
    rows = []
    for delta in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
        rows.append((delta, sphere_curvature(theta, delta, max(delta / 100.0, 1e-7)) - 1.0))
    return rows


# ---------------------------------------------------------------- stepping


def _rk4(f, y, h):
    k1 = f(y)
    k2 = f([a + 0.5 * h * b for a, b in zip(y, k1)])
    k3 = f([a + 0.5 * h * b for a, b in zip(y, k2)])
    k4 = f([a + h * b for a, b in zip(y, k3)])
    return [a + h / 6.0 * (b + 2.0 * c + 2.0 * d + e) for a, b, c, d, e in zip(y, k1, k2, k3, k4)]


def geodesic(g, x0, v0, span, steps, delta=1e-5):
    """Step ẍ^m = −Γ^m_ij ẋ^i ẋ^j by RK4 over the parameter span in equal steps; returns (x, v)."""
    n = len(x0)

    def f(y):
        x, v = y[:n], y[n:]
        gam = christoffel(g, x, delta)
        acc = [-sum(gam[m][i][j] * v[i] * v[j] for i in range(n) for j in range(n)) for m in range(n)]
        return v + acc

    y = list(x0) + list(v0)
    h = span / steps
    for _ in range(steps):
        y = _rk4(f, y, h)
    return y[:n], y[n:]


def _unit(theta, phi):
    return (math.sin(theta) * math.cos(phi), math.sin(theta) * math.sin(phi), math.cos(theta))


def great_circle_closure(steps, delta=1e-5, tilt=math.pi / 4):
    """The unit sphere's geodesic from the equator at φ = 0, at the angle tilt to it, unit speed, stepped
    over the parameter 2π: the arc between where it ends and where it began (zero exactly)."""
    x0 = [math.pi / 2, 0.0]
    v0 = [-math.sin(tilt), math.cos(tilt)]
    x, _ = geodesic(sphere(), x0, v0, 2.0 * math.pi, steps, delta)
    a, b = _unit(*x0), _unit(*x)
    dot = sum(p * q for p, q in zip(a, b))
    cross = math.sqrt(sum(v * v for v in (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
                                          a[0] * b[1] - a[1] * b[0])))  # fmt: skip
    return math.atan2(cross, dot)


def closure_table():
    """[(steps, the closing arc)] at δ = 1e-5; the ratio of successive arcs tends to 2⁴ = 16."""
    return [(n, great_circle_closure(n)) for n in (16, 32, 64, 128)]


def transport_round_latitude(theta0, steps=400, delta=1e-5):
    """Carry the unit vector ∂_θ round the circle of latitude θ0 of the unit sphere by
    dV^m/dφ = −Γ^m_φj V^j (stepped by RK4); returns the angle it has turned from where it began,
    in (−π, π], and the cap's area 2π(1 − cos θ0), the turn the text derives (modulo 2π)."""
    g = sphere()

    def f(y):
        gam = christoffel(g, [theta0, y[2]], delta)
        v = y[:2]
        return [-sum(gam[m][1][j] * v[j] for j in range(2)) for m in range(2)] + [1.0]

    y = [1.0, 0.0, 0.0]
    h = 2.0 * math.pi / steps
    for _ in range(steps):
        y = _rk4(f, y, h)
    a, b = y[0], math.sin(theta0) * y[1]  # orthonormal components along ∂_θ and ∂_φ/sinθ
    turn = math.atan2(b, a)
    cap = 2.0 * math.pi * (1.0 - math.cos(theta0))
    expected = math.atan2(math.sin(cap), math.cos(cap))
    return turn, expected


def schwarzschild_symbol_check(r=4.0, delta=1e-5):
    """(Γ^t_tr differenced, rₛ/(2r²(1 − rₛ/r)) exact) with rₛ = 1."""
    gam = christoffel(schwarzschild_plane(), [0.0, r, 0.0], delta)
    return gam[0][0][1], 1.0 / (2.0 * r * r * (1.0 - 1.0 / r))


# ---------------------------------------------------------------- Gauss's triangle


SIDES_KM = (107.0, 85.0, 69.0)  # Hohehagen-Brocken, Inselberg-Hohehagen, Brocken-Inselberg, "about" (Wangerin)
SIDE_HALF_WIDTH_KM = 0.5  # an estimate: half the last printed digit of "about 107, 85, 69 kilometers"
GAUSS_EXCESS_ARCSEC = 14.85348  # Gauss 1827, Art. 28 (tr. 1902, p. 43)
GAUSS_REDUCTIONS_ARCSEC = (4.95113, 4.95104, 4.95131)  # the same, Hohehagen, Brocken, Inselberg


def heron(a, b, c):
    s = 0.5 * (a + b + c)
    return math.sqrt(s * (s - a) * (s - b) * (s - c))


def _acute(a, b, c):
    return all(p * p < q * q + r * r for p, q, r in ((a, b, c), (b, c, a), (c, a, b)))


def triangle_area_range():
    """(least, greatest) area in km² over sides within ± SIDE_HALF_WIDTH_KM. Heron's area grows with each
    side while the angle opposite it is acute (∂A/∂a = a(b² + c² − a²)/(8A)), which is checked at every
    corner of the box, so the corners bound it."""
    w = SIDE_HALF_WIDTH_KM
    corners = [(a, b, c) for a in (SIDES_KM[0] - w, SIDES_KM[0] + w) for b in (SIDES_KM[1] - w, SIDES_KM[1] + w)
               for c in (SIDES_KM[2] - w, SIDES_KM[2] + w)]  # fmt: skip
    if not all(_acute(*t) for t in corners):
        raise ValueError("an obtuse corner: Heron's area is not monotone in the box")
    lo = [s - w for s in SIDES_KM]
    hi = [s + w for s in SIDES_KM]
    return heron(*lo), heron(*hi)


def earth_curvature_range():
    """(least, greatest) Gaussian curvature of the IERS ellipsoid, in 1/km²: (1 − e²)/a² at the poles
    to 1/(a²(1 − e²)) at the equator, with e² = f(2 − f); a and 1/f from EARTH_SHAPE's record."""
    a = float(earth_shape.EQUATORIAL_RADIUS[0]) / 1000.0
    f = 1.0 / float(earth_shape.INVERSE_FLATTENING[0])
    e2 = f * (2.0 - f)
    return (1.0 - e2) / (a * a), 1.0 / (a * a * (1.0 - e2))


def plane_to_geodesic_allowance():
    """A relative allowance for the geodesic triangle's area against the plane one of the same sides:
    K (a² + b² + c²) at the greatest K, an estimate of the order of the omitted term, labelled so."""
    return earth_curvature_range()[1] * sum(s * s for s in SIDES_KM)


def triangle_excess_range():
    """(least, greatest) excess in arcseconds: area × K, both at their extremes, widened by the allowance."""
    (alo, ahi), (klo, khi) = triangle_area_range(), earth_curvature_range()
    w = plane_to_geodesic_allowance()
    return alo * klo * (1.0 - w) * ARCSEC, ahi * khi * (1.0 + w) * ARCSEC


def triangle_excess_mid():
    """The excess from the printed sides and the mean of the curvature's two extremes, arcseconds."""
    klo, khi = earth_curvature_range()
    return heron(*SIDES_KM) * 0.5 * (klo + khi) * ARCSEC


def reductions_sum():
    return sum(GAUSS_REDUCTIONS_ARCSEC)


def reductions_spread():
    return max(GAUSS_REDUCTIONS_ARCSEC) - min(GAUSS_REDUCTIONS_ARCSEC)
