"""Tier 17d.3: the running of the strong coupling α_s, one loop with quark thresholds, and its model error (A17d.13).

The renormalisation-group equation (PDG 2024, QCD review, eq. 9.3), with a = α_s/(4π) and t = ln(μ²):

    da/dt = −β0 a² − β1 a³ − …,        β0 = 11 − (2/3) n_f,     β1 = 102 − (38/3) n_f.

Equivalently, with the PDG's coefficients b0 = (33 − 2 n_f)/(12π) and b1 = (153 − 19 n_f)/(24π²) (read, eq. 9.3), the
convention of the review, α_s(μ²) of the one-loop solution is α_s(m_Z²)/(1 + (b0 α_s(m_Z²)/(4π)) ln(Q²/m_Z²)) with
b0 = 11 − (2/3)n_f in the brief's form, which is the same expression written with β0 = 4π b0_PDG.

One loop: 1/α(Q²) = 1/α(μ²) + (β0/(4π)) ln(Q²/μ²) on each segment of constant n_f. Quark thresholds at the MS-bar masses
m_c(m_c) and m_b(m_b) (PDG 2024, quark summary: m_c = 1.2730 ± 0.0046 GeV, m_b = 4.183 ± 0.007 GeV) and the top quark's
direct mass 172.57 ± 0.29 GeV: n_f = 3 below m_c, 4 from m_c to m_b, 5 from m_b to m_t, 6 above m_t. The coupling is
continuous at each threshold (leading-order matching; the O(α_s) matching term is the first omitted correction, and
it is not carried).

Two loops (the model error): the same segments integrated with the two-loop β1 term by a fourth-order Runge–Kutta step
in t, with the step's error below 10⁻¹² on α_s. The model error of the one-loop value is the difference from the two-loop
value at the same point: the first omitted term, carried beside the value (A17d.13).

Inputs: α_s(m_Z²) = 0.1180 ± 0.0009 (PDG 2024 QCD review, section 9.4.8, printed; read);
m_Z = 91.1876 ± 0.0021 GeV (the record of constants.py, PDG 2026 eq. 10.28 as the module records it).
"""

TIER = (17, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.kinematics.records import Source
from physics.fields.standard_model.constants import ALPHA_S_Z, ALPHA_S_Z_SIGMA

QCD_SOURCE = Source(
    "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), QCD review, revised August 2023 by "
    "J. Huston, K. Rabbertz and G. Zanderighi",
    "α_s(m_Z²) = 0.1180 ± 0.0009 (world average, section 9.4.8, as printed); eq. 9.3 for the β-function",
    "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf",
)

ALPHA_S_MZ = (ALPHA_S_Z.value, ALPHA_S_Z_SIGMA.value)  # α_s(m_Z²) and its σ: the one record in constants.py
M_Z_GEV = 91.1876
M_C_GEV = 1.2730  # m_c(m_c), MS-bar, PDG 2024 quark summary (read)
M_B_GEV = 4.183  # m_b(m_b), MS-bar, PDG 2024 quark summary (read)
M_T_GEV = 172.57  # top quark, direct measurement, PDG 2024 quark summary (read)
M_TAU_GEV = 1.77693  # the record of fermions.py (PDG 2024 lepton summary, as that module records it; not re-read here)


def n_f(q_gev):
    """The number of active quark flavours at scale Q (GeV): the thresholds above (A17d.13)."""
    if q_gev < M_C_GEV:
        return 3
    if q_gev < M_B_GEV:
        return 4
    if q_gev < M_T_GEV:
        return 5
    return 6


def beta0(nf):
    """β0 = 11 − (2/3) n_f: the one-loop coefficient in the brief's convention (A17d.13)."""
    return 11.0 - (2.0 / 3.0) * nf


def beta1(nf):
    """β1 = 102 − (38/3) n_f: the two-loop coefficient in the same convention, from eq. 9.3's (153 − 19 n_f)/(24π²)."""
    return 102.0 - (38.0 / 3.0) * nf


def _breakpoints(q_from, q_to):
    """The thresholds strictly between the two scales, in the order of travel (A17d.13)."""
    thresholds = [M_C_GEV, M_B_GEV, M_T_GEV]
    lo, hi = min(q_from, q_to), max(q_from, q_to)
    inside = [m for m in thresholds if lo < m < hi]
    return sorted(inside, reverse=(q_to < q_from))


def _segments(q_from, q_to):
    """The (start, end, n_f) segments from q_from to q_to, the active n_f on each (A17d.13)."""
    points = [q_from] + _breakpoints(q_from, q_to) + [q_to]
    segments = []
    for a, b in zip(points, points[1:]):
        mid = math.sqrt(a * b)  # a point inside the segment, for the flavour count
        segments.append((a, b, n_f(mid)))
    return segments


def alpha_one_loop(alpha_from, q_from, q_to):
    """α_s at q_to from α_s at q_from, one loop, through the thresholds (A17d.13).

    On each segment, 1/α(Q²) = 1/α(μ²) + (β0/(4π)) ln(Q²/μ²), with the segment's n_f. A scale q_from or q_to that
    is not above zero is refused: a logarithm of a scale takes positive arguments."""
    if not (q_from > 0.0 and q_to > 0.0):
        raise ValueError(f"A17d.13: a scale of running is above zero, not {q_from!r}, {q_to!r}")
    alpha = alpha_from
    for a, b, nf in _segments(q_from, q_to):
        inv = 1.0 / alpha + (beta0(nf) / (4.0 * math.pi)) * math.log((b * b) / (a * a))
        alpha = 1.0 / inv
    return alpha


def _rhs(alpha, nf, two_loop):
    """dα/dt with t = ln μ² (A17d.13): −β0 α²/(4π) − β1 α³/(16π²) at two loops."""
    rhs = -beta0(nf) * alpha * alpha / (4.0 * math.pi)
    if two_loop:
        rhs -= beta1(nf) * alpha**3 / (16.0 * math.pi * math.pi)
    return rhs


def alpha_two_loop(alpha_from, q_from, q_to, steps_per_unit=4000):
    """α_s at q_to from α_s at q_from, two loops, through the thresholds, by fourth-order Runge–Kutta in t = ln μ²
    (A17d.13). The step is fixed per segment; the error of the scheme is far below the one-loop difference."""
    alpha = alpha_from
    for a, b, nf in _segments(q_from, q_to):
        span = math.log((b * b) / (a * a))
        n = max(1, int(math.ceil(abs(span) * steps_per_unit)))
        h = span / n
        for _ in range(n):
            k1 = _rhs(alpha, nf, True)
            k2 = _rhs(alpha + 0.5 * h * k1, nf, True)
            k3 = _rhs(alpha + 0.5 * h * k2, nf, True)
            k4 = _rhs(alpha + h * k3, nf, True)
            alpha = alpha + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return alpha


class AlphaResult:
    """α_s at a scale: the one-loop value, its σ from α_s(m_Z) (linear, labelled), and the two-loop model error (A17d.13)."""

    __slots__ = ("value", "sigma", "model_error", "two_loop", "q_gev")

    def __init__(self, value, sigma, model_error, two_loop, q_gev):
        self.value, self.sigma, self.model_error = value, sigma, model_error
        self.two_loop, self.q_gev = two_loop, q_gev

    def quantity(self):
        """The value as a dimensionless Quantity with its σ as the radius (the model error is carried beside it)."""
        return Quantity(self.value, DIMENSIONLESS, radius=self.sigma)

    def __repr__(self):
        return (
            f"AlphaResult(Q={self.q_gev} GeV: {self.value:.4f} ± {self.sigma:.4f} (1-loop), "
            f"model error {self.model_error:.4f} (2-loop minus 1-loop))"
        )


def alpha_s(q_gev, order=1):
    """α_s(Q) from α_s(m_Z) = 0.1180 ± 0.0009 (A17d.13). order=1 gives the one-loop value; the result always carries the
    two-loop model error. The σ is the linear propagation of α_s(m_Z)'s σ through the one-loop running."""
    central = alpha_one_loop(ALPHA_S_MZ[0], M_Z_GEV, q_gev)
    up = alpha_one_loop(ALPHA_S_MZ[0] + ALPHA_S_MZ[1], M_Z_GEV, q_gev)
    down = alpha_one_loop(ALPHA_S_MZ[0] - ALPHA_S_MZ[1], M_Z_GEV, q_gev)
    sigma = 0.5 * (up - down)
    two = alpha_two_loop(ALPHA_S_MZ[0], M_Z_GEV, q_gev)
    model_error = abs(two - central)
    value = central if order == 1 else two
    return AlphaResult(value, sigma, model_error, two, q_gev)
