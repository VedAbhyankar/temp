"""Tier 17d's engine assumptions, in Tier 0's form: each states where it is enforced and checked.

The enforcing code cites the id on the line of its check, and tests/test_tier17d_widths.py and
tests/test_tier17d_wmass.py check the functions it names.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17d_standard_model"
_WIDTHS = "tests/test_tier17d_widths.py::"
_WMASS = "tests/test_tier17d_wmass.py::"

ASSUMPTIONS = (
    Assumption(
        "A17d.1",
        "The Z's widths and the W mass are tree level, with the QCD factor on quarks",
        "A Z decays to a fermion pair through its tree-level couplings g_V = T3 − 2Q sin²θ_W and "
        "g_A = T3, with the width N_c G_F m_Z³ (g_V² + g_A²)/(6√2 π) times the phase space and "
        "helicity factor √(1 − 4x)[(1 + 2x) g_V² + (1 − 4x) g_A²]/(g_V² + g_A²), x = m²/m_Z², of the "
        "final fermion. A quark pair takes the first-order QCD factor (1 + α_s/π) and no other "
        "correction. The W mass is the tree relation m_W²(1 − m_W²/m_Z²) = πα/(√2 G_F), α at m_Z. "
        "The electroweak radiative corrections (Δr) and the second order of QCD are left out: the "
        "total and the W mass are compared with measurement, and each gap in σ is what they "
        "account for.",
        [
            f"{_PKG}.widths.neutrino_width",
            f"{_PKG}.widths.partial_width",
            f"{_PKG}.widths.partial_widths",
            f"{_PKG}.widths.neutrino_lepton_ratio",
            f"{_PKG}.wmass.tree_w_mass",
        ],
        [
            f"{_WIDTHS}test_the_neutrino_width_is_g_f_m_z_cubed_over_twelve_root_two_pi",
            f"{_WIDTHS}test_a_quarks_width_carries_its_colours_and_the_qcd_factor",
            f"{_WIDTHS}test_the_bottom_quarks_width_takes_the_phase_space_factor",
            f"{_WIDTHS}test_the_total_sums_the_species_lighter_than_half_the_z",
            "tests/test_tier17d_neutrinos.py::test_the_ratio_to_a_charged_lepton_counts_three_kinds",
            f"{_WMASS}test_the_tree_w_mass_solves_the_tree_relation",
        ],
    ),
)

TIER = "17d"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
