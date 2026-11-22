"""Alpha decay by tunnelling: Gamow's model with the WKB probability (A14e.3).

The alpha particle (charge 2e, mass m_α) is held in a square well of radius R = r0 A^(1/3),
A the parent's mass number; outside R it feels the Coulomb potential of the daughter's charge,
V(r) = 2 Z_d k / r, with k = e²/(4πε0) and Z_d = Z − 2 (point charges, A14e.3). The alpha leaves
the nucleus with the Q-value Q, so it tunnels from R to the outer turning point r_t = 2 Z_d k / Q.

The WKB probability is P = exp(−2G), with the Gamow factor

    G = ∫_R^{r_t} sqrt(2μ(V(r) − Q)) dr / ħ,

μ the alpha–daughter reduced mass. With V − Q = Q (r_t − r)/r, the substitution r = r_t − (r_t − R)s²
(s from 0 to 1) makes the integrand smooth, 2(r_t − R)^(3/2) sqrt(2μc²Q/r(s)) s² / ħc, and G is
integrated by Simpson's rule on N and 2N intervals. Richardson extrapolation gives G, and the
difference of the two Simpson sums over 15 is the stated error of that quadrature.

Every value returned is a binary64 estimate with no range and no model error carried (audit D1, D3, D5): the
electrons' screening of Q (35 to 44 keV, up to 0.36 decades) and the WKB's prefactor are omitted.

The half-life is t½ = ln2 / (ν P). The assault frequency ν is a labelled estimate:
ν = v/(2R), with v = c sqrt(2Q/m_α c²) the alpha's speed in the well and 2R its diameter.
The one free parameter of the model is r0; fit_r0 finds it by least squares on log10 t½.
"""

TIER = (14, "e")  # the tier that introduced this module

from math import asin, exp, log, log10, pi, sqrt

HBAR_C_MEV_FM = 197.3269804  # ħc, MeV fm (CODATA 2018)
COULOMB_MEV_FM = 1.439964548  # k = e²/(4πε0), MeV fm (CODATA 2018)
ALPHA_MASS_MEV = 3727.379378  # m_α c², MeV: CODATA 2014's figure (2018 prints 3727.3794066), audit D9
NUCLEON_MEV = 931.49410242  # the unified mass unit u c², MeV (CODATA 2018)
LIGHT_FM_PER_S = 2.99792458e23  # c, fm/s
SIMPSON_INTERVALS = 64  # N; the quadrature uses N and 2N intervals


def q_value_mev(parent_excess_kev, daughter_excess_kev, helium_excess_kev):
    """The alpha decay's Q-value, Q = M(parent) − M(daughter) − M(⁴He), from atomic mass excesses.

    Atomic masses count the electrons on both sides, the neglect of A14e.1.
    """
    return (parent_excess_kev - daughter_excess_kev - helium_excess_kev) / 1000.0


def reduced_mass_mev(A_daughter):
    """The alpha–daughter reduced mass μc², MeV, with the daughter's mass number A_d · u c²."""
    M = A_daughter * NUCLEON_MEV
    return ALPHA_MASS_MEV * M / (ALPHA_MASS_MEV + M)


def turning_point_fm(Z_daughter, Q):
    """The outer turning point r_t = 2 Z_d k / Q, in fm."""
    return 2.0 * Z_daughter * COULOMB_MEV_FM / Q


def _barrier(Z_daughter, Q, radius_fm):
    """The turning point, after the check of A14e.3: a barrier outside R, and a decay."""
    if Q <= 0.0:  # A14e.3: a preformed alpha needs a positive Q to leave the nucleus
        raise ValueError(f"A14e.3: the Q-value {Q} MeV is not positive; no alpha escapes")
    r_t = turning_point_fm(Z_daughter, Q)
    if radius_fm >= r_t:  # A14e.3: point charges outside R, a barrier the alpha tunnels through
        raise ValueError(
            f"A14e.3: the well's radius {radius_fm} fm is not inside the barrier, r_t = {r_t} fm"
        )
    return r_t


def closed_form_gamow_integral(Z_daughter, Q, radius_fm, reduced_mass):
    """The Gamow factor G in closed form (for checking the quadrature only), dimensionless."""
    r_t = _barrier(Z_daughter, Q, radius_fm)
    x = radius_fm / r_t
    bracket = pi / 2.0 - asin(sqrt(x)) - sqrt(x * (1.0 - x))
    return sqrt(2.0 * reduced_mass * Q) / HBAR_C_MEV_FM * r_t * bracket


def gamow_integral(Z_daughter, Q, radius_fm, reduced_mass):
    """The Gamow factor G, and the stated error of its quadrature (both dimensionless).

    Simpson's rule on the smooth form of the integrand, with N and 2N intervals, Richardson
    extrapolated; the error is |S_2N − S_N| / 15.
    """
    r_t = _barrier(Z_daughter, Q, radius_fm)
    gap = r_t - radius_fm
    prefactor = 2.0 * gap ** 1.5 * sqrt(2.0 * reduced_mass * Q) / HBAR_C_MEV_FM

    def integrand(s):
        r = r_t - gap * s * s
        return prefactor * s * s / sqrt(r)

    def simpson(n):
        h = 1.0 / n
        total = integrand(0.0) + integrand(1.0)
        for i in range(1, n):
            total += (4.0 if i % 2 else 2.0) * integrand(i * h)
        return total * h / 3.0

    coarse = simpson(SIMPSON_INTERVALS)
    fine = simpson(2 * SIMPSON_INTERVALS)
    error = abs(fine - coarse) / 15.0
    return fine + (fine - coarse) / 15.0, error


def half_life_model(Z, A, Q, r0, l=0):
    """The alpha half-life t½ = ln2 / (ν P), in seconds, of a parent (Z, A) with Q in MeV.

    A14e.3: the alpha is preformed and carries no orbital angular momentum, so only l = 0 is
    modelled; any other l is refused.
    """
    if l != 0:  # A14e.3: l = 0, the alpha leaves the centre of the well
        raise ValueError(f"A14e.3: only l = 0 is modelled; l = {l} is outside it")
    Z_daughter, A_daughter = Z - 2, A - 4
    radius = r0 * A ** (1.0 / 3.0)
    G, _ = gamow_integral(Z_daughter, Q, radius, reduced_mass_mev(A_daughter))
    P = exp(-2.0 * G)
    speed = LIGHT_FM_PER_S * sqrt(2.0 * Q / ALPHA_MASS_MEV)  # fm/s, labelled estimate below
    nu = speed / (2.0 * radius)  # the assault frequency, s^-1: a labelled estimate
    return log(2.0) / (nu * P)


def fit_r0(rows, low=0.5, high=2.5):
    """The r0 (fm) minimising Σ (log10 t½ model − log10 t½ measured)², by golden-section search.

    rows: (name, Z, A, Q in MeV, measured t½ in s, its sigma in s).
    """
    def misfit(r0):
        return sum(
            (log10(half_life_model(Z, A, Q, r0)) - log10(t)) ** 2
            for _, Z, A, Q, t, _ in rows
        )

    ratio = (sqrt(5.0) - 1.0) / 2.0
    a, b = low, high
    c, d = b - ratio * (b - a), a + ratio * (b - a)
    fc, fd = misfit(c), misfit(d)
    for _ in range(80):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - ratio * (b - a)
            fc = misfit(c)
        else:
            a, c, fc = c, d, fd
            d = a + ratio * (b - a)
            fd = misfit(d)
    return (a + b) / 2.0


def leading_order_slope(A_daughter=208):
    """The Geiger–Nuttall slope d(log10 t½)/d(Z_d/√Q) at leading order in the Gamow factor.

    G ≈ π Z_d k sqrt(2μc²) / (ħc √Q), so log10 t½ rises by 2 log10(e) π k sqrt(2μc²) / ħc
    per unit of Z_d/√Q (the reduced mass at the daughter's A, here 208).
    """
    mu = reduced_mass_mev(A_daughter)
    return 2.0 * log10(exp(1.0)) * pi * COULOMB_MEV_FM * sqrt(2.0 * mu) / HBAR_C_MEV_FM


def geiger_nuttall_fit(points):
    """The least-squares line log10 t½ = slope · (Z_d/√Q) + intercept, and its residual RMS.

    points: (Z_d, Q in MeV, log10 t½ in s).
    """
    xs = [Z / sqrt(Q) for Z, Q, _ in points]
    ys = [y for _, _, y in points]
    n = len(xs)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    rms = sqrt(sum((y - slope * x - intercept) ** 2 for x, y in zip(xs, ys)) / n)
    return {"slope": slope, "intercept": intercept, "rms": rms}
