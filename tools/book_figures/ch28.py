"""Chapter 28's figures and numbers, "Gravitational waves": the eccentricity factor f(e) of Peters
and Mathews with the Hulse-Taylor pulsar's orbit marked on it, the power a Kepler ellipse radiates
along one orbit, the checks of the quadrupole formula's steps (the third time derivative of the
quadrupole taken by differences of an exact Kepler orbit, the average over the sky of the
transverse-traceless part, the average over one orbit as a sum over equal times), and the pulsar's
period decay against the measurement.

Each drawing function returns one SVG element as text, for {{svg:ch28.NAME}}; the other functions
return the numbers the text reads through {{eval}}. The prediction is the engine's
(physics/relativity/general/inspiral.py); the measurement is the record HULSE_TAYLOR
(simulation/datasets/hulse_taylor.py, Weisberg and Huang 2016).
"""

import math
from functools import lru_cache

from book_figures.ch0_marks import Frame, dots, key, line, number, segment, svg, text, ticks
from book_figures.floats import neumaier_sum
from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.gravitation.units import G, SUN_GM
from physics.relativity.general import inspiral
from simulation.epistemic.data import compare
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
    for its trigonometric degree 4): it equals 8π/5 to the float's rounding. Its sums are
    neumaier_sum's, the same bits on every Python."""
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
            pq = [[neumaier_sum(proj[i][k2] * q[k2][j] for k2 in range(3)) for j in range(3)] for i in range(3)]
            pqp = [[neumaier_sum(pq[i][k2] * proj[k2][j] for k2 in range(3)) for j in range(3)] for i in range(3)]
            trace = neumaier_sum(pq[i][i] for i in range(3))
            tt = neumaier_sum(pqp[i][j] ** 2 for i in range(3) for j in range(3)) - 0.5 * trace * trace
            total += weight * (2.0 * math.pi / points) * tt
    norm = neumaier_sum(q[i][j] ** 2 for i in range(3) for j in range(3))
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


# ---------------------------------------------------------------- Hulse and Taylor's discovery paper

# Hulse and Taylor, ApJ 195, L51 (1975), Table 2, read 2026-10-20 in the ADS scan's text layer: the orbit's period
# and eccentricity as first published, each ± as printed.
HT1975_PERIOD = (27908.0, 7.0)  # s
HT1975_ECCENTRICITY = (0.615, 0.010)


def ht1975_against_today():
    """[(name, 1975 value, 1975 ±, today's value, separation in the 1975 ±)] for P_b and e."""
    rows = []
    for name, (v, s), now in (("P_b", HT1975_PERIOD, PERIOD.value), ("e", HT1975_ECCENTRICITY, ECCENTRICITY.value)):
        rows.append((name, v, s, now, abs(v - now) / s))
    return rows


# ---------------------------------------------------------------- angular momentum and de/dt


def _kepler_state(t, e):
    """(x, y, vx, vy) of the relative orbit at time t from periastron, units G M = a = 1."""
    theta = true_anomaly(t, e)
    p = 1.0 - e * e
    r = p / (1.0 + e * math.cos(theta))
    k = 1.0 / math.sqrt(p)
    return r * math.cos(theta), r * math.sin(theta), -k * math.sin(theta), k * (e + math.cos(theta))


def _second_third(x, y, vx, vy):
    """d²I/dt² and d³I/dt³ (2×2, the plane) for I = x x (μ = G M = 1), from Newton's law and (28.13)."""
    r = math.hypot(x, y)
    rdot = (x * vx + y * vy) / r
    pos, vel = (x, y), (vx, vy)
    second = [[2.0 * vel[i] * vel[j] - 2.0 / r**3 * pos[i] * pos[j] for j in range(2)] for i in range(2)]
    third = [[-2.0 / r**3 * (2.0 * (pos[i] * vel[j] + pos[j] * vel[i]) - 3.0 * rdot / r * pos[i] * pos[j])
              for j in range(2)] for i in range(2)]  # fmt: skip
    return second, third


def angular_momentum_loss(steps, e):
    """The mean over `steps` equal times of (2/5) ε_zjk Q̈_ja Q⃛_ka, the rate of loss, units G = M = μ = a = c = 1. The trace parts of Q
    commute with everything and drop out of the antisymmetric product, so I stands for Q."""
    total = 0.0
    for k in range(steps):
        a2, a3 = _second_third(*_kepler_state(2.0 * math.pi * (k + 0.5) / steps, e))
        total += 0.4 * sum(a2[0][m] * a3[1][m] - a2[1][m] * a3[0][m] for m in range(2))
    return total / steps


def angular_momentum_closed(e):
    """(32/5)(1 + 7e²/8)/(1 − e²)²: the orbit-averaged loss of angular momentum in the same units."""
    return 32.0 / 5.0 * (1.0 + 7.0 / 8.0 * e * e) / (1.0 - e * e) ** 2


def angular_momentum_check(e=None, steps=256):
    e = ECCENTRICITY.value if e is None else e
    return angular_momentum_loss(steps, e) / angular_momentum_closed(e) - 1.0


def circular_ratio():
    """⟨P⟩/⟨L̇⟩ for a circular orbit in units G M = a = 1: the orbit's angular speed, 1."""
    return 32.0 / 5.0 / angular_momentum_loss(64, 0.0)


def edot_from_fluxes(e):
    """de/dt from Ė = −⟨P⟩ and L̇ through e² = 1 + 2 E L²/(G²M²μ³), units G = M = μ = a = c = 1."""
    energy, ang = -0.5, math.sqrt(1.0 - e * e)
    e_dot_energy = -32.0 / 5.0 * enhancement(e)
    l_dot = -angular_momentum_closed(e)
    return (e_dot_energy * ang * ang + 2.0 * energy * ang * l_dot) / e  # d(e²)/dt = 2e ė, with the factor 2 of 2E L²


def edot_closed(e):
    """−(304/15) e (1 + 121e²/304)/(1 − e²)^(5/2), same units."""
    return -304.0 / 15.0 * e * (1.0 + 121.0 / 304.0 * e * e) / (1.0 - e * e) ** 2.5


def pulsar_edot_per_year():
    """de/dt for the pulsar, a year⁻¹: (304/15)(G³ μ M²/(c⁵ a⁴)) e (1 + 121e²/304)/(1 − e²)^(5/2)."""
    m_p, m_c = masses()
    eta = m_p * m_c / (m_p + m_c) ** 2
    gm, a = total_gm(), semi_major_axis()
    scale = gm**3 * eta / (C**5 * a**4)  # G³ μ M²/(c⁵ a⁴), 1/s
    return edot_closed(ECCENTRICITY.value) * scale * YEAR


def a_of_e_shape(e):
    """a(e)/c₀ = e^(12/19) (1 + 121e²/304)^(870/2299)/(1 − e²): the orbit's size along its decay."""
    return e ** (12.0 / 19.0) * (1.0 + 121.0 / 304.0 * e * e) ** (870.0 / 2299.0) / (1.0 - e * e)


def a_of_e_check(e_end=0.1, steps=400):
    """Integrate da/de = ȧ/ė = (12/19) a ... by Runge-Kutta of order four from the pulsar's e to e_end and set the
    result beside a(e) from a_of_e_shape: their relative difference."""
    def slope(e, a):
        return (-64.0 / 5.0 * enhancement(e) / a**3) / (edot_closed(e) / a**4)  # da/de, the a-scalings combined
    e0 = ECCENTRICITY.value
    a = 1.0
    h = (e_end - e0) / steps
    e = e0
    for _ in range(steps):
        k1 = slope(e, a)
        k2 = slope(e + h / 2, a + h / 2 * k1)
        k3 = slope(e + h / 2, a + h / 2 * k2)
        k4 = slope(e + h, a + h * k3)
        a += h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        e += h
    return a / (a_of_e_shape(e_end) / a_of_e_shape(e0)) - 1.0


def e_after_shrink(factor):
    """The eccentricity on the curve a(e) when a has fallen by `factor` from the pulsar's, by bisection."""
    target = a_of_e_shape(ECCENTRICITY.value) / factor
    lo, hi = 0.0, ECCENTRICITY.value
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if a_of_e_shape(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def merger_time(steps=4000):
    """The time from the pulsar's a and e to coalescence, in years: ∫ de/|ė| from 0 to e₀ along a(e), by the
    midpoint rule in u = e^(19/29)... taken plainly in e with `steps` midpoints (the integrand vanishes at e = 0)."""
    m_p, m_c = masses()
    eta = m_p * m_c / (m_p + m_c) ** 2
    gm, a0, e0 = total_gm(), semi_major_axis(), ECCENTRICITY.value
    c0 = a0 / a_of_e_shape(e0)
    total = 0.0
    h = e0 / steps
    for k in range(steps):
        e = (k + 0.5) * h
        a = c0 * a_of_e_shape(e)
        rate = abs(edot_closed(e)) * gm**3 * eta / (C**5 * a**4)
        total += h / rate
    return total / YEAR


def merger_time_circular():
    """(5/256) c⁵ a⁴/(G³ μ M²) for a circular orbit of the pulsar's a, in years: the comparison."""
    m_p, m_c = masses()
    eta = m_p * m_c / (m_p + m_c) ** 2
    return 5.0 / 256.0 * C**5 * semi_major_axis() ** 4 / (total_gm() ** 3 * eta) / YEAR


# ---------------------------------------------------------------- the chirp and GW150914


def gw_masses():
    from simulation.datasets.gw150914 import detector_masses

    return detector_masses()


def gw_record():
    from simulation.datasets import gw150914

    return gw150914


def gw_detector_chirp():
    """𝓜 in the detector frame with its range (three σ), as the record computes it."""
    return gw_record().detector_chirp_mass()


def gw_source_chirp():
    """𝓜 in the source frame from Table I's medians, in solar masses."""
    g = gw_record()
    return inspiral.chirp_mass(g.PRIMARY.value.value, g.SECONDARY.value.value)


def gw_limits():
    """The frequencies, Hz, up to which the leading, 1PN and 1.5PN orders hold (A15d.4)."""
    from physics.relativity.general import waveform

    m1, m2 = gw_masses()
    return [waveform.order_limit_frequency(m1, m2, order) for order in (0, 1, 1.5)]


def gw_terms(f=35.0):
    """(x, v/c, the 1PN term of ḟ, the 1.5PN tail of ḟ) at f, as fractions of the leading sweep."""
    from physics.relativity.general import waveform

    m1, m2 = gw_masses()
    x = waveform.x_of_frequency(m1, m2, f)
    one, tail = waveform.pn_terms(m1, m2, f)
    return x, math.sqrt(x), one, tail


def gw_tau_partial_sums(f=35.0):
    """τ from f to coalescence: leading, with 1PN, with the 1.5PN tail, in s."""
    from physics.relativity.general import waveform
    from physics.relativity.general.chirp import T_SUN

    m1, m2 = gw_masses()
    mc = inspiral.chirp_mass(m1, m2)
    lead = 5.0 / 256.0 * (T_SUN * mc) ** (-5.0 / 3.0) * (math.pi * f) ** (-8.0 / 3.0)
    one, tail = waveform.tau_series_coefficients(waveform.symmetric_mass_ratio(m1, m2))
    x = waveform.x_of_frequency(m1, m2, f)
    return lead, lead * (1.0 + one * x), lead * (1.0 + one * x + tail * x**1.5)


def gw_tau_coefficients():
    from physics.relativity.general import waveform

    m1, m2 = gw_masses()
    return waveform.tau_series_coefficients(waveform.symmetric_mass_ratio(m1, m2))


def gw_eta():
    from physics.relativity.general import waveform

    return waveform.symmetric_mass_ratio(*gw_masses())


def gw_hd(f=35.0):
    """h D, in m, at f: the leading-order amplitude times the distance."""
    from physics.relativity.general import waveform

    return waveform.amplitude_times_distance(*gw_masses(), f)


def gw_tau_range():
    """The leading order's τ(35 Hz) as the preset's evidence row gives it: (value, range) in s."""
    from simulation.presets import tier15d

    tau = tier15d.gw150914_evidence(None)[0][1]
    return tau.value, tau.radius


def gw_orbit_size(f=35.0):
    """The circular orbit's separation at gravitational-wave frequency f, in km (Kepler, ω = π f)."""
    m1, m2 = gw_masses()
    omega = math.pi * f
    return (SUN_GM.value * (m1 + m2) / omega**2) ** (1.0 / 3.0) / 1e3


# Abbott et al. 2016 (arXiv:1602.03837v1, the journal's typesetting), read 2026-10-21: the peak strain
# 1.0 × 10⁻²¹ (abstract, printed without an interval) and the arm length L = 4 km (§III, p. 061102-3).
GW_PEAK_STRAIN = 1.0e-21
LIGO_ARM_M = 4.0e3


def gw_arm_change():
    """ΔL = h L at the printed peak strain, in m (§III: ΔL = δL_x − δL_y = h L)."""
    return GW_PEAK_STRAIN * LIGO_ARM_M


def gw_cycles(f1=35.0, f2=150.0):
    """The leading order's count of wave cycles from f1 to f2, N = ∫ f dt = ∫ f/(df/dt) df.

    With df/dt = (96/5) π^{8/3} T^{5/3} f^{11/3}, T = G𝓜/c³ (eq:chirp), the integral of f^{-8/3}
    is (3/5)(f1^{-5/3} − f2^{-5/3}), so N = (1/(32 π^{8/3})) T^{-5/3} (f1^{-5/3} − f2^{-5/3}).
    The leading order is refused across this band for GW150914 (A15d.4); the count is a scale.
    """
    from physics.relativity.general.chirp import T_SUN

    if not 0.0 < f1 < f2:
        raise ValueError("gw_cycles needs 0 < f1 < f2")
    mc = inspiral.chirp_mass(*gw_masses())
    t = T_SUN * mc
    return t ** (-5.0 / 3.0) * (f1 ** (-5.0 / 3.0) - f2 ** (-5.0 / 3.0)) / (32.0 * math.pi ** (8.0 / 3.0))


def gw_cycles_numeric(f1=35.0, f2=150.0, steps=4000):
    """The same count by a midpoint sum of f/(df/dt) in f, a check on gw_cycles."""
    from physics.relativity.general.chirp import T_SUN

    t = T_SUN * inspiral.chirp_mass(*gw_masses())
    rate = 96.0 / 5.0 * math.pi ** (8.0 / 3.0) * t ** (5.0 / 3.0)
    h = (f2 - f1) / steps
    return sum(
        (f1 + (k + 0.5) * h) / (rate * (f1 + (k + 0.5) * h) ** (11.0 / 3.0)) * h for k in range(steps)
    )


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
