"""Tier 17d.2: neutrino oscillations in vacuum, two flavours (A17d.8 to A17d.10).

Two flavours a and b, two mass states 1 and 2, mixed by one angle θ:

    |ν_a⟩ = cos θ |ν_1⟩ + sin θ |ν_2⟩,    |ν_b⟩ = −sin θ |ν_1⟩ + cos θ |ν_2⟩.

The mass states are plane waves of one momentum p; their energies are E_i = sqrt(p²c² + m_i²c⁴) ≈ pc + m_i²c⁴/(2pc),
the ultra-relativistic expansion (m_i c² ≪ E, A17d.8). A flavour state made at the source, after the path L = ct,
is the superposition Σ_i U_ai exp(−i E_i t/ħ) |ν_i⟩, and its overlap with ν_b is the amplitude

    A(a → b) = Σ_i U_ai* U_bi exp(−i E_i L/(ħ c)).

The common phase pL/ħ drops out of |A|², and the mass-dependent phases differ by Δφ = (m_2² − m_1²)c⁴ L/(2ħcE). Writing
Δm² = m_2² − m_1² and expanding |A|² with the two real amplitudes gives

    P(a → b) = sin²2θ sin²Δ,       Δ = Δm² c⁴ L/(4 ħ c E).

The survival probability is 1 − P. In units of eV², km and GeV: L and E enter as L[m] = 10³ L[km], E[eV] = 10⁹ E[GeV],
and ħc = h c/(2π e) in eV·m from the exact SI values (h, c, e). So Δ = K Δm²[eV²] L[km]/E[GeV] with

    K = 10⁻⁶ / (4 ħc[eV·m]) = 1.26693... ,

the constant the literature writes as 1.267 (the rounding of 1.26693 to four figures; the plan's value).

Assumptions. A17d.8: vacuum, plane waves, two mass states, ultra-relativistic (the terms of order (m/E)² are dropped:
for m ~ 0.05 eV and E = 4 MeV that is 1.6 × 10⁻¹⁶). A17d.9: two flavours only, so the solar term of the three-flavour
survival probability is omitted (its size is named in the notes). A17d.10: no matter potential (vacuum); the matter term
is negligible for reactor baselines and not for solar ones.

Every number is a Quantity with its range. The ranges of K are the exact SI values' rounding; those of the phase are
the ranges of its inputs; the angle is passed to Tier 1's sine (A1.8), whose range holds the exact value.
"""

TIER = (17, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, decimal, sqrt
from physics.kinematics.records import Source
from mathematics.special import angles

# The exact SI values (2019): Planck's constant, the speed of light and the elementary charge.
PLANCK_H = 6.62607015e-34  # J s, exact
SPEED_OF_LIGHT = 299792458.0  # m/s, exact
ELEMENTARY_CHARGE = 1.602176634e-19  # C, exact
HBAR_C_EV_M = PLANCK_H * SPEED_OF_LIGHT / (2.0 * math.pi * ELEMENTARY_CHARGE)  # ħc in eV·m, from the exact values
# The float chain's rounding (a few operations on exact decimals): a relative radius of 4e-16 (labelled, A17d.8's numerics).
HBAR_C = Quantity(HBAR_C_EV_M, DIMENSIONLESS, radius=4.0e-16 * HBAR_C_EV_M)
PHASE_CONSTANT = decimal("1e-6", DIMENSIONLESS) / (decimal("4", DIMENSIONLESS) * HBAR_C)  # K = 10⁻⁶/(4ħc), in (eV² km/GeV)⁻¹


def phase_constant():
    """K = 10⁻⁶/(4ħc[eV·m]), the constant of Δ = K Δm²[eV²] L[km]/E[GeV] (A17d.8): 1.26693 with its proven range."""
    return PHASE_CONSTANT


def mixing_phase(dm2_ev2, length_km, energy_gev):
    """Δ = K Δm² L/E, dimensionless: the half-phase of the two-flavour probability (A17d.8).

    dm2_ev2 is Δm² = m_2² − m_1² in eV² (a Quantity or a decimal), length_km the path in km, energy_gev the neutrino's
    energy in GeV. Every argument must be above zero; a zero Δm² is the massless limit and gives Δ = 0 (the trigger test)."""
    if not energy_gev.value > 0.0:
        raise ValueError(f"A17d.8: the neutrino's energy is above zero, not {energy_gev}")
    if not length_km.value > 0.0:
        raise ValueError(f"A17d.8: the path is above zero, not {length_km}")
    return phase_constant() * dm2_ev2 * length_km / energy_gev


def two_flavour_probability(sin2_2theta, dm2_ev2, length_km, energy_gev):
    """P(a → b) = sin²2θ sin²Δ in vacuum, two flavours (A17d.8 to A17d.10): the probability that a flavour made at the
    source is found as the other flavour at L."""
    delta = mixing_phase(dm2_ev2, length_km, energy_gev)
    s = angles.sin(delta)
    return sin2_2theta * s * s


def survival_probability(sin2_2theta, dm2_ev2, length_km, energy_gev):
    """P(a → a) = 1 − P(a → b): the probability the flavour is unchanged (A17d.9: two flavours)."""
    return decimal("1", DIMENSIONLESS) - two_flavour_probability(sin2_2theta, dm2_ev2, length_km, energy_gev)


def daya_bay_far_hall_survival(dm2_ev2):
    """The two-flavour survival at the Daya Bay far hall, with its three ranges: sin²2θ₁₃ (the abstract's σ), the baseline
    1.65 ± 0.05 km and the energy 4 ± 1 MeV (labelled estimates). The survival is evaluated at the point (L, E); averaging
    over the reactor spectrum and the three-flavour solar term are the model error (A17d.9)."""
    return survival_probability(DAYA_BAY_SIN2_2THETA13_RANGE, dm2_ev2, FAR_HALL_L_KM, FAR_HALL_E_GEV)


# The Daya Bay 2012 figure (PRL 108, 171803; arXiv:1203.1669, abstract read): sin²2θ₁₃ = 0.092 ± 0.016 (stat) ± 0.005 (syst),
# a rate-only fit in a three-neutrino framework. The two uncertainties combine in quadrature (A0.40).
DAYA_BAY_SIN2_2THETA13 = decimal("0.092", DIMENSIONLESS)
DAYA_BAY_SIN2_2THETA13_SIGMA = sqrt(decimal("0.016", DIMENSIONLESS) ** 2 + decimal("0.005", DIMENSIONLESS) ** 2)
# The far-hall ratio, observed to expected, R = 0.940 ± 0.011 (stat) ± 0.004 (syst), the same abstract (read).
DAYA_BAY_FAR_HALL_RATIO = decimal("0.940", DIMENSIONLESS)
DAYA_BAY_FAR_HALL_RATIO_SIGMA = sqrt(decimal("0.011", DIMENSIONLESS) ** 2 + decimal("0.004", DIMENSIONLESS) ** 2)
# Three standard uncertainties either side, the records' convention (A0.40): the proven ranges the far-hall figure uses.
DAYA_BAY_SIN2_2THETA13_RANGE = DAYA_BAY_SIN2_2THETA13.widened_by(3 * DAYA_BAY_SIN2_2THETA13_SIGMA)
# The far hall's baseline and the reactor's energy are illustrative values, quoted as "about" 1.65 km and 4 MeV in this
# sprint's brief; their widths below are labelled estimates, to read against the paper (the flux-weighted baseline and the spectrum's spread).
FAR_HALL_L_KM = decimal("1.65", DIMENSIONLESS).widened_by(decimal("0.05", DIMENSIONLESS))  # labelled estimate
FAR_HALL_E_GEV = decimal("0.004", DIMENSIONLESS).widened_by(decimal("0.001", DIMENSIONLESS))  # labelled estimate
DAYA_BAY_SOURCE = Source(
    "F. P. An et al. (Daya Bay Collaboration), Observation of electron-antineutrino disappearance at Daya Bay, "
    "Phys. Rev. Lett. 108, 171803 (2012), arXiv:1203.1669",
    "abstract: sin²2θ₁₃ = 0.092 ± 0.016 (stat) ± 0.005 (syst); R = 0.940 ± 0.011 (stat) ± 0.004 (syst)",
    "https://arxiv.org/abs/1203.1669",
)
