"""Tier 17d's trigger: how many kinds of light neutrino are there?

In the vocabulary of Tier 13b, a Z boson at rest has the rest energy m_Z c^2 (A13.6), and each
kind of light neutrino pair it can decay into takes a share of its width. Tier 12's counting of
states: the invisible width is the width per species times the number of species, so the
number of species is the invisible width over one species' width.

The measured figures come from the LEP and SLD combination, Phys. Rept. 427, 257 (2006),
arXiv:hep-ex/0509008 (v3, 27 Feb 2006): Table 7.1's invisible width, Γ_inv = 499.0 ± 1.5 MeV, and
eq. (7.8), N_ν = 2.9840 ± 0.0082. The tree-level width of one neutrino pair is computed from the
PDG's G_F = 1.1663785(6) × 10⁻⁵ GeV⁻² and m_Z = 91.1876 ± 0.0021 GeV (PDG 2026, eqs. 10.24 and
10.28). The Z's mass uncertainty moves the width by about 0.01 MeV, far below the 1.5 MeV of Γ_inv,
so the test's σ is the invisible width's alone.

The direct quotient is biased: the tree-level Γ_νν lacks the loops' common factor ρ, and the
Standard Model's Γ_νν = 501.7/3 = 167.2 MeV (Table 7.1's text) is 0.8% larger, which turns 3.008
into 2.984. LEP's own count divides R_inv = Γ_inv/Γ_ℓℓ = 5.943 ± 0.016 (eq. 7.7) by Γ_νν/Γ_ℓℓ, in
which the common factor cancels. The ratio at tree level, (1/2)/(g_V² + g_A²) with the effective
angle 0.23153 ± 0.00016 (eq. 7.11), is 1.98915, against the Standard Model's 1.99125 ± 0.00083.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model.constants import FERMI_CONSTANT, Z_REST_ENERGY, GEV
from engine.tier17d_standard_model.constants import SIN2_THETA_W
from engine.tier17d_standard_model.widths import neutrino_lepton_ratio, neutrino_width
from simulation.data import Measurement, Source, compare

LEP_SLD = Source(
    "ALEPH, DELPHI, L3, OPAL, SLD Collaborations, LEP Electroweak Working Group, SLD Electroweak "
    "and Heavy Flavour Groups, Phys. Rept. 427, 257 (2006), arXiv:hep-ex/0509008",
    "Table 7.1 (Γ_inv), eqs. (7.7) (R_inv), (7.8) (N_ν) and (7.11) (sin²θ_eff); the journal reference is not in the arXiv text",
    "https://arxiv.org/abs/hep-ex/0509008",
)
PDG_2026 = Source(
    "Particle Data Group, Review of Particle Physics, Electroweak model (rev. May 2026)",
    "eq. (10.24) for G_F, eq. (10.28) for m_Z",
    "https://pdg.lbl.gov/",
)


def test_the_tree_level_width_of_one_neutrino_pair_is_about_166_mev():
    width_mev = neutrino_width(Z_REST_ENERGY, FERMI_CONSTANT) / GEV * decimal("1000", DIMENSIONLESS)
    assert abs(width_mev.value - 165.9) < 0.1


def test_the_invisible_width_counts_three_kinds_of_light_neutrino():
    invisible_width = decimal("0.4990", DIMENSIONLESS) * GEV
    width_sigma = decimal("0.0015", DIMENSIONLESS) * GEV  # Γ_inv = 499.0 ± 1.5 MeV
    per_species = neutrino_width(Z_REST_ENERGY, FERMI_CONSTANT)
    species = Measurement(
        "number of light neutrino species",
        invisible_width / per_species,
        width_sigma / per_species,  # the tree-level Γ_νν's own uncertainty is negligible here
        LEP_SLD,
        note="N_ν = Γ_inv / Γ_νν with Γ_νν at tree level; the LEP value is 2.9840 ± 0.0082",
        basis="stated",
    )
    three = compare("three kinds", decimal("3", DIMENSIONLESS), species)
    two = compare("two kinds", decimal("2", DIMENSIONLESS), species)
    four = compare("four kinds", decimal("4", DIMENSIONLESS), species)

    assert three.verdict == "agrees" and three.separation < 3.0
    assert two.verdict == "disagrees" and two.least > 5.0
    assert four.verdict == "disagrees" and four.least > 5.0


def test_the_ratio_to_a_charged_lepton_counts_three_kinds():
    ratio = neutrino_lepton_ratio(SIN2_THETA_W)
    assert abs(ratio.value - 1.98915) < 0.00002
    # the angle's ±0.00016 moves the ratio by 1.17 × 0.00016 = 0.00019; R_inv's ±0.016 dominates
    r_inv, r_sigma = 5.943, 0.016
    count = r_inv / ratio.value
    sigma = ((r_sigma / ratio.value) ** 2 + (count * 0.00019 / ratio.value) ** 2) ** 0.5
    species = Measurement(
        "number of light neutrino species, by the ratio",
        decimal(repr(count), DIMENSIONLESS),
        decimal(repr(sigma), DIMENSIONLESS),
        LEP_SLD,
        note="N_ν = R_inv / (Γ_νν/Γ_ℓℓ), the ratio at tree level; LEP's, with the loops, is 2.9840 ± 0.0082",
        basis="stated",
    )
    assert abs(count - 2.9877) < 0.0005 and abs(sigma - 0.0081) < 0.0002
    assert abs(count - 2.9840) < 0.5 * 0.0082  # within half of LEP's σ of LEP's own count
    three = compare("three kinds", decimal("3", DIMENSIONLESS), species)
    two = compare("two kinds", decimal("2", DIMENSIONLESS), species)
    four = compare("four kinds", decimal("4", DIMENSIONLESS), species)
    assert three.verdict == "agrees" and three.separation < 3.0
    assert two.verdict == "disagrees" and two.least > 5.0
    assert four.verdict == "disagrees" and four.least > 5.0
