"""Chapter 28's figures and numbers, "Gravitational waves": the eccentricity factor f(e) of Peters
and Mathews with the Hulse-Taylor pulsar's orbit marked on it, the power a Kepler ellipse radiates
along one orbit, the checks of the quadrupole formula's steps (the third time derivative of the
quadrupole taken by differences of an exact Kepler orbit, the average over the sky of the
transverse-traceless part, the average over one orbit as a sum over equal times), and the pulsar's
period decay against the measurement.

Each drawing function returns one SVG element as text, for {{svg:ch28.NAME}}; the other functions
return the numbers the text reads through {{eval}}. The prediction is the engine's
(engine/tier15d_waves/inspiral.py); the measurement is the record HULSE_TAYLOR
(simulation/datasets/hulse_taylor.py, Weisberg and Huang 2016).
"""

import math
from functools import lru_cache

from book_figures.ch0_marks import Frame, dots, key, line, number, segment, svg, text, ticks
from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier5_gravitation.units import G, SUN_GM
from engine.tier15d_waves import inspiral
from simulation.data import compare
from simulation.datasets.hulse_taylor import (
    ADVANCE,
    ECCENTRICITY,
    EINSTEIN_DELAY,
    HULSE_TAYLOR,
    PERIOD,
    YEAR,
)

C = inspiral.C.value  # m/s, exact (SI 2019)
MEASURED = HULSE_TAYLOR["intrinsic period derivative Ṗ_b^intr"]
OBSERVED = HULSE_TAYLOR["observed period derivative Ṗ_b^obs"]
GALACTIC = HULSE_TAYLOR["Galactic period derivative Ṗ_b^gal"]
RATIO_2016 = HULSE_TAYLOR["observed over predicted Ṗ_b"]

# Weisberg, Nice and Taylor (2010), arXiv:1011.0718v1, read 2026-10-20: eqs. 4 to 6, the prediction,
# the Galactic term and the ratio of observed to predicted decay, each ± one standard uncertainty.
WNT2010_PREDICTED = (-2.402531e-12, 0.000014e-12)
WNT2010_GALACTIC = (-0.027e-12, 0.005e-12)
WNT2010_RATIO = (0.997, 0.002)


# ---------------------------------------------------------------- the pulsar's orbit


def masses():
    """(m_p, m_c) in solar masses, from ω̇ and γ through general relativity's first post-Keplerian
    terms (A15d.2), as the engine computes them."""
    return inspiral.masses_from_timing(ADVANCE.value, EINSTEIN_DELAY.value, PERIOD.value, ECCENTRICITY.value)


def total_gm():
    m_p, m_c = masses()
    return SUN_GM.value * (m_p + m_c)  # m³/s²


def semi_major_axis():
    """a from Kepler's third law, a³ = G M (P_b/2π)², in m."""
    return (total_gm() * (PERIOD.value / (2.0 * math.pi)) ** 2) ** (1.0 / 3.0)


def compactness():
    """G M/(a c²): the size of the weak-field corrections, dimensionless."""
    return total_gm() / (semi_major_axis() * C * C)


def speeds():
    """The relative orbit's speeds at periastron and apastron as fractions of c (vis-viva)."""
    gm, a, e = total_gm(), semi_major_axis(), ECCENTRICITY.value
    peri = math.sqrt(gm / a * (1.0 + e) / (1.0 - e))
    apo = math.sqrt(gm / a * (1.0 - e) / (1.0 + e))
    return peri / C, apo / C


def wavelength_over_size():
    """The wavelength of the strongest harmonic at periastron set beside the orbit there: the
    angular speed at periastron, ω = v_p/r_p, gives a wave of angular frequency 2ω; its reduced
    wavelength c/(2ω) over r_p is c/(2 v_p), the inverse of the slow-motion parameter."""
    return 1.0 / (2.0 * speeds()[0])


# ---------------------------------------------------------------- f(e) and the orbit average


def enhancement(e):
    return inspiral.enhancement(e)


def power_shape(theta, e):
    """P(θ)/P₀ with P₀ = (32/5) G⁴ μ² M³/(c⁵ a⁵): the power of a Kepler ellipse at true anomaly θ,
    (1/12)(1 + e cos θ)⁴ [12(1 + e cos θ)² + e² sin² θ]/(1 − e²)⁵."""
    q = 1.0 + e * math.cos(theta)
    return q**4 * (12.0 * q * q + e * e * math.sin(theta) ** 2) / (12.0 * (1.0 - e * e) ** 5)


def true_anomaly(mean_anomaly, e):
    """θ at mean anomaly M (time from periastron times 2π/P) by Newton's method on Kepler's
    equation E − e sin E = M, to the float's resolution."""
    big_e = mean_anomaly if e < 0.8 else math.pi
    for _ in range(60):
        step = (big_e - e * math.sin(big_e) - mean_anomaly) / (1.0 - e * math.cos(big_e))
        big_e -= step
        if abs(step) < 1e-16:
            break
    return 2.0 * math.atan2(math.sqrt(1.0 + e) * math.sin(big_e / 2.0), math.sqrt(1.0 - e) * math.cos(big_e / 2.0))


def time_average(steps, e):
    """⟨P⟩/P₀ as the mean over `steps` equal intervals of time, the power read at the middle of
    each: the sum that tends to the orbit's integral (1/T)∫P dt as the steps shrink."""
    total = 0.0
    for k in range(steps):
        total += power_shape(true_anomaly(2.0 * math.pi * (k + 0.5) / steps, e), e)
    return total / steps


def average_table(e=None):
    """[(steps, the sum, its relative difference from f(e))] for 4, 8, 16, 32 and 64 steps."""
    e = ECCENTRICITY.value if e is None else e
    exact = enhancement(e)
    return [(n, time_average(n, e), time_average(n, e) / exact - 1.0) for n in (4, 8, 16, 32, 64)]


def peak_over_mean(e=None):
    """The power at periastron over its average along the orbit, for the pulsar's e."""
    e = ECCENTRICITY.value if e is None else e
    return power_shape(0.0, e) / enhancement(e)


def apastron_over_mean(e=None):
    e = ECCENTRICITY.value if e is None else e
    return power_shape(math.pi, e) / enhancement(e)


# ---------------------------------------------------------------- the formula's steps, checked


def _kepler_place(t, e):
    """The relative orbit's place (x, y) at time t from periastron, in units with G M = 1, a = 1
    (period 2π)."""
    theta = true_anomaly(t, e)
    r = (1.0 - e * e) / (1.0 + e * math.cos(theta))
    return r * math.cos(theta), r * math.sin(theta), theta


def third_derivative_check(e=None, h=1.0e-2, samples=12):
    """The largest relative difference, over `samples` times of one orbit, between (1/5) Q⃛ᵢⱼQ⃛ᵢⱼ
    with Q⃛ taken by the central difference [f(t+2h) − 2f(t+h) + 2f(t−h) − f(t−2h)]/(2h³) of
    Iᵢⱼ = xᵢxⱼ along the exact Kepler orbit, and the closed form (8/15)(12v² − 11ṙ²)/r⁴ (units
    G = M = μ = a = c = 1). The difference's truncation is of order h²."""
    e = ECCENTRICITY.value if e is None else e
    worst = 0.0
    for k in range(samples):
        t = 2.0 * math.pi * k / samples
        third = []
        for i, j in ((0, 0), (0, 1), (1, 1)):
            vals = []
            for s in (2, 1, -1, -2):
                x, y, _ = _kepler_place(t + s * h, e)
                p = (x, y)
                vals.append(p[i] * p[j])
            third.append((vals[0] - 2.0 * vals[1] + 2.0 * vals[2] - vals[3]) / (2.0 * h**3))
        ixx, ixy, iyy = third
        trace = ixx + iyy  # I_zz = 0 in the plane of the orbit
        q_sq = ixx**2 + 2.0 * ixy**2 + iyy**2 - trace**2 / 3.0  # Q⃛ᵢⱼQ⃛ᵢⱼ = I⃛ᵢⱼI⃛ᵢⱼ − (I⃛ₖₖ)²/3
        x, y, theta = _kepler_place(t, e)
        r = math.hypot(x, y)
        p = 1.0 - e * e
        v_sq = (1.0 + 2.0 * e * math.cos(theta) + e * e) / p
        r_dot = e * math.sin(theta) / math.sqrt(p)
        closed = (8.0 / 15.0) * (12.0 * v_sq - 11.0 * r_dot**2) / r**4
        worst = max(worst, abs(q_sq / 5.0 / closed - 1.0))
    return worst


def sky_average(points=48):
    """∮ Q^TT_ij Q^TT_ij dΩ over Q_ij Q_ij for a traceless symmetric Q, by Gauss-Legendre nodes in
    cos ϑ (exact for the degree-4 polynomial the integrand is) and `points` equal steps in φ (exact
    for its trigonometric degree 4): it equals 8π/5 to the float's rounding."""
    q = ((0.7, 0.3, -0.2), (0.3, -0.1, 0.5), (-0.2, 0.5, -0.6))  # traceless, symmetric: any will do
    nodes = (  # five-point Gauss-Legendre on [-1, 1]: exact to degree 9
        (0.0, 128.0 / 225.0),
        (math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 + 13.0 * math.sqrt(70.0)) / 900.0),
        (-math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 + 13.0 * math.sqrt(70.0)) / 900.0),
        (math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 - 13.0 * math.sqrt(70.0)) / 900.0),
        (-math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 - 13.0 * math.sqrt(70.0)) / 900.0),
    )
    total = 0.0
    for mu, weight in nodes:
        for k in range(points):
            phi = 2.0 * math.pi * k / points
            s = math.sqrt(1.0 - mu * mu)
            n = (s * math.cos(phi), s * math.sin(phi), mu)
            proj = [[(1.0 if i == j else 0.0) - n[i] * n[j] for j in range(3)] for i in range(3)]
            pq = [[sum(proj[i][k2] * q[k2][j] for k2 in range(3)) for j in range(3)] for i in range(3)]
            pqp = [[sum(pq[i][k2] * proj[k2][j] for k2 in range(3)) for j in range(3)] for i in range(3)]
            trace = sum(pq[i][i] for i in range(3))
            tt = sum(pqp[i][j] ** 2 for i in range(3) for j in range(3)) - 0.5 * trace * trace
            total += weight * (2.0 * math.pi / points) * tt
    norm = sum(q[i][j] ** 2 for i in range(3) for j in range(3))
    return total / norm


# ---------------------------------------------------------------- the decay


def prediction():
    """Ṗ_b from ω̇, γ, P_b and e as the engine propagates it: a Quantity whose radius is three
    standard uncertainties (A0.40)."""
    return inspiral.timing_period_derivative(ADVANCE, EINSTEIN_DELAY, PERIOD, ECCENTRICITY)


def verdict_kepler():
    return compare("Kepler", Quantity(0.0, DIMENSIONLESS), MEASURED)


def verdict_quadrupole():
    return compare("quadrupole", prediction(), MEASURED)


def ratio():
    """Measured over predicted, with σ from both in quadrature (relative)."""
    pred = prediction()
    p_sigma = pred.radius / 3.0
    m, s = MEASURED.value.value, MEASURED.sigma.value
    r = m / pred.value
    return r, abs(r) * math.hypot(s / m, p_sigma / pred.value)


def luminosity():
    """⟨P⟩ in W: (32/5)(c⁵/G) η² (G M/(a c²))⁵ f(e), with η = m_p m_c/M². G enters alone here
    (CODATA's relative 2.2 × 10⁻⁵, left out beside the masses' 10⁻³)."""
    m_p, m_c = masses()
    eta = m_p * m_c / (m_p + m_c) ** 2
    return 32.0 / 5.0 * C**5 / G.value * eta**2 * compactness() ** 5 * enhancement(ECCENTRICITY.value)


def shrink_per_year():
    """ȧ = (2/3) a Ṗ_b/P_b from Kepler's third law, in m a year (negative: the orbit shrinks)."""
    return 2.0 / 3.0 * semi_major_axis() * prediction().value / PERIOD.value * YEAR


def period_loss_per_year():
    """Ṗ_b times a Julian year, in μs: how much shorter the orbit is each year."""
    return prediction().value * YEAR * 1.0e6


@lru_cache(maxsize=None)
def preset_evidence():
    """The preset's own two rows, as the sandbox prints them: [(label, separation in σ, verdict)]."""
    from simulation.presets import tier15d

    rows = []
    for label, pred, meas in tier15d._decay_evidence(None):
        v = compare(label, pred, meas)
        rows.append((label, v.separation, v.verdict))
    return rows


# ---------------------------------------------------------------- figures


def enhancement_curve():
    """f(e) on a logarithmic axis from e = 0 to 0.9, with the pulsar's e marked."""
    frame = Frame(80, 30, 480, 250, (0.0, 0.9), (0.0, 3.0))
    body = [frame.axes(ticks(0.0, 0.9, 0.1, digits=1), ticks(0.0, 3.0, 1.0, digits=0), xlabel="eccentricity e",
                       ylabel="log₁₀ f(e)")]  # fmt: skip
    es = [k * 0.005 for k in range(181)]
    body.append(line(frame, [(e, math.log10(enhancement(e))) for e in es], "#1d5fc8", 2.0))
    e0 = ECCENTRICITY.value
    f0 = enhancement(e0)
    body.append(dots(frame, [(e0, math.log10(f0))], "#b06d00", 4.5))
    body.append(text(frame.x(e0) - 8, frame.y(math.log10(f0)) - 10, f"PSR B1913+16: e = {e0:.4f}, f = {f0:.2f}",
                     "end", "#b06d00", 11))  # fmt: skip
    return svg(600, 320, "Peters and Mathews's eccentricity factor f(e) against e, with the pulsar's orbit "
               "marked", "".join(body))


def power_along_orbit():
    """P/⟨P⟩ against the time from periastron over one orbit of the pulsar, with the fraction of the
    period in which half the energy leaves."""
    e = ECCENTRICITY.value
    f = enhancement(e)
    top = math.ceil(peak_over_mean(e))
    frame = Frame(80, 30, 480, 250, (0.0, 1.0), (0.0, float(top)))
    body = [frame.axes(ticks(0.0, 1.0, 0.25, digits=2), ticks(0.0, float(top), 1.0, digits=0),
                       xlabel="time from periastron / P_b", ylabel="P / ⟨P⟩")]  # fmt: skip
    pts = [(k / 400.0, power_shape(true_anomaly(2.0 * math.pi * k / 400.0, e), e) / f) for k in range(401)]
    body.append(line(frame, pts, "#1d5fc8", 2.0))
    body.append(segment(frame.left, frame.y(1.0), frame.left + frame.width, frame.y(1.0), "ink-3", 1, "3 3"))
    body.append(text(frame.x(0.5), frame.y(1.0) - 6, "the orbit's average", "middle", "ink-3", 10))
    body.append(key(590, 60, [("#1d5fc8", f"e = {e:.4f}")]))
    return svg(700, 320, "The power radiated by the pulsar's orbit, over its average, through one period",
               "".join(body))


def half_energy_fraction(e=None, steps=20000):
    """The fraction of the period, centred on periastron, in which half the orbit's energy leaves."""
    e = ECCENTRICITY.value if e is None else e
    values = sorted((power_shape(true_anomaly(2.0 * math.pi * (k + 0.5) / steps, e), e) for k in range(steps)),
                    reverse=True)  # fmt: skip
    total, run = sum(values), 0.0
    for k, v in enumerate(values):
        run += v
        if run >= total / 2.0:
            return (k + 1) / steps
    return 1.0


_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(value, digits=2):
    """value written as m × 10ⁿ with `digits` significant figures, the exponent in superscripts."""
    mantissa, exponent = f"{value:.{digits - 1}e}".split("e")
    return f"{mantissa.replace('-', '−')} × 10{str(int(exponent)).translate(_SUPERSCRIPT)}"


def fixed(value, places):
    """value with `places` decimals and a true minus sign."""
    return f"{value:.{places}f}".replace("-", "−")


def c5_over_g():
    """c⁵/G in W: the unit of power of the quadrupole formula."""
    return C**5 / G.value


def orbit_change_per_period():
    """|ȧ| P_b/a = (2/3)|Ṗ_b|: the fractional change of a in one orbit."""
    return 2.0 / 3.0 * abs(prediction().value)


def shift_after(years):
    """The periastron's early arrival after `years` Julian years, ½ |Ṗ_b| t²/P_b, in s."""
    t = years * YEAR
    return 0.5 * abs(prediction().value) * t * t / PERIOD.value


__all__ = ["number"]
