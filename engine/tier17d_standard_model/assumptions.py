"""Tier 17d's engine assumptions, in Tier 0's form: each states where it is enforced and checked.

The enforcing code cites the id on the line of its check, and tests/test_tier17d_widths.py
checks the widths it names.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17d_standard_model"
_WIDTHS = "tests/test_tier17d_widths.py::"

ASSUMPTIONS = (
    Assumption(
        "A17d.1",
        "The Z's partial widths are tree level, with the QCD factor on quarks",
        "A Z decays to a fermion pair through its tree-level couplings g_V = T3 − 2Q sin²θ_W and "
        "g_A = T3, with the width Γ_ff = N_c G_F m_Z³ (g_V² + g_A²)/(6√2 π) of massless final "
        "fermions. A quark pair takes the first-order QCD factor (1 + α_s/π) and no other "
        "correction. The electroweak radiative corrections, the final fermions' masses beyond the "
        "cut at m_Z/2, and the second order of QCD are left out: the total is compared with the "
        "measured Γ_Z, and its gap in σ is what they account for.",
        [
            f"{_PKG}.widths.neutrino_width",
            f"{_PKG}.widths.partial_width",
            f"{_PKG}.widths.partial_widths",
        ],
        [
            f"{_WIDTHS}test_the_neutrino_width_is_g_f_m_z_cubed_over_twelve_root_two_pi",
            f"{_WIDTHS}test_a_quarks_width_carries_its_colours_and_the_qcd_factor",
            f"{_WIDTHS}test_the_total_sums_the_species_lighter_than_half_the_z",
        ],
    ),
)
