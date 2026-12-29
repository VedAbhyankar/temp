"""Tier 17d.3: the baryon octet's Gell-Mann–Okubo relation and its residual (A17d.12).

The octet's relation, from SU(3) flavour symmetry broken to first order by the strange quark's mass (Gell-Mann 1962;
Okubo 1962), is 2(m_N + m_Ξ) = 3 m_Λ + m_Σ. Each isospin multiplet enters as its isospin average (independent
measurements, σ of the mean from the members' σ in quadrature over their number).

The masses are read from the PDG 2024 baryon summary table (rpp2024-sum-baryons, Navas et al. 2024, Phys. Rev. D 110,
030001) and the quark summary table (rpp2024-sum-quarks), read from the printed PDFs of the same edition:

    m_p = 938.27208816 ± 0.00000029 MeV     m_n = 939.5654205 ± 0.0000005 MeV
    m_Λ = 1115.683 ± 0.006 MeV
    m_Σ⁺ = 1189.37 ± 0.07 MeV    m_Σ⁰ = 1192.642 ± 0.024 MeV    m_Σ⁻ = 1197.449 ± 0.029 MeV
    m_Ξ⁰ = 1314.86 ± 0.20 MeV    m_Ξ⁻ = 1321.71 ± 0.07 MeV
    m̂ = (m_u + m_d)/2 = 3.49 ± 0.07 MeV (MS-bar at 2 GeV), m_s = 93.5 ± 0.8 MeV (MS-bar at 2 GeV)

The residual R = 2(m_N + m_Ξ) − (3 m_Λ + m_Σ) is a measured number with its σ. Its model error is the second order of
the SU(3) breaking, labelled: the strange quark's breaking parameter is ε = m_s/Λ_χ, and the octet's masses carry
ε² of the mass scale, so the model error is ε² times the average octet mass. Λ_χ = 1.2 GeV is a labelled order-of-
magnitude estimate of the chiral scale (4πf_π, to read against the chiral review); it carries no σ.
"""

TIER = (17, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.kinematics.records import Source

BARYON_SOURCE = Source(
    "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), baryon and quark summary tables",
    "printed masses of the N, Λ, Σ and Ξ multiplets and of the light quarks, as read from the PDF",
    "https://pdg.lbl.gov/2024/tables/rpp2024-sum-baryons.pdf",
)

# (value, σ) in MeV, read from the table of BARYON_SOURCE.
MASSES_MEV = {
    "p": (938.27208816, 0.00000029),
    "n": (939.5654205, 0.0000005),
    "Lambda": (1115.683, 0.006),
    "Sigma+": (1189.37, 0.07),
    "Sigma0": (1192.642, 0.024),
    "Sigma-": (1197.449, 0.029),
    "Xi0": (1314.86, 0.20),
    "Xi-": (1321.71, 0.07),
}
M_UD_MEV = (3.49, 0.07)  # (m_u + m_d)/2, MS-bar at 2 GeV
M_S_MEV = (93.5, 0.8)  # MS-bar at 2 GeV
# The chiral scale of the breaking, a labelled order-of-magnitude estimate (A17d.12), with no σ.
LAMBDA_CHI_MEV = 1200.0


def isospin_average(names):
    """The mean of a multiplet's masses and the σ of the mean, quadrature over the members (A17d.12)."""
    values = [MASSES_MEV[name] for name in names]
    n = len(values)
    if n == 0:
        raise ValueError("A17d.12: an isospin average needs at least one member of the multiplet")
    mean = sum(v for v, _ in values) / n
    sigma = math.sqrt(sum(s * s for _, s in values)) / n
    return mean, sigma


def gmo_residual():
    """R = 2(m_N + m_Ξ) − (3 m_Λ + m_Σ) in the half-form (m_N + m_Ξ) − (3 m_Λ + m_Σ)/2, in MeV, as a Quantity whose
    radius is the measured σ and whose model_error is the labelled second-order SU(3) breaking (A17d.12).

    The half-form's sign: a negative residual means 2(m_N + m_Ξ) is below the right-hand side."""
    m_n, s_n = isospin_average(("p", "n"))
    m_xi, s_xi = isospin_average(("Xi0", "Xi-"))
    m_l, s_l = MASSES_MEV["Lambda"]
    m_s, s_s = isospin_average(("Sigma+", "Sigma0", "Sigma-"))
    half_lhs = m_n + m_xi
    half_rhs = (3.0 * m_l + m_s) / 2.0
    sigma = math.sqrt(s_n**2 + s_xi**2 + (1.5 * s_l) ** 2 + (0.5 * s_s) ** 2)
    average_octet_mass = (half_lhs + half_rhs) / 2.0
    epsilon = M_S_MEV[0] / LAMBDA_CHI_MEV
    model_error = epsilon * epsilon * average_octet_mass
    return GMOResult(half_lhs - half_rhs, sigma, model_error)


class GMOResult:
    """The residual's value, its measured σ, and its labelled model error, in MeV (A17d.12)."""

    __slots__ = ("value", "sigma", "model_error")

    def __init__(self, value, sigma, model_error):
        self.value, self.sigma, self.model_error = value, sigma, model_error

    def __repr__(self):
        return f"GMOResult({self.value:.2f} ± {self.sigma:.3f} MeV, model error {self.model_error:.2f} MeV)"

