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
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model.constants import FERMI_CONSTANT, Z_REST_ENERGY, GEV
from engine.tier17d_standard_model.widths import neutrino_width
from simulation.data import Measurement, Source, compare

LEP_SLD = Source(
    "ALEPH, DELPHI, L3, OPAL, SLD Collaborations, LEP Electroweak Working Group, SLD Electroweak "
    "and Heavy Flavour Groups, Phys. Rept. 427, 257 (2006), arXiv:hep-ex/0509008",
    "Table 7.1 (Γ_inv) and eq. (7.8) (N_ν); the journal reference is not in the arXiv text",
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
