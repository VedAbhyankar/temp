"""Tier 17d's tree-level W mass (A17d.1), from G_F, α(m_Z) and m_Z, set against measurement.

The tree relation m_W²(1 − m_W²/m_Z²) = πα/(√2 G_F) has the root m_W = 79.83 GeV with α(m_Z) =
1/127.930 (PDG 2025, MS-bar). With α(0) = 1/137.035999084 (CODATA 2018) the same relation gives
80.94 GeV, the familiar tree value. The measured world average, PDG eq. (10.33), is
80.3625 ± 0.0077 GeV, without the CDF value 80.4335 ± 0.0094 GeV (Science 376, 170 (2022)). The
residual of the tree value is labelled as the loop correction Δr; it is a residual, and no tree-level result.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model.constants import (
    ALPHA_MZ,
    ALPHA_ZERO,
    FERMI_CONSTANT,
    GEV,
    Z_REST_ENERGY,
)
from engine.tier17d_standard_model.wmass import tree_w_mass
from simulation.data import Measurement, Source, compare

PDG_2026 = Source(
    "Particle Data Group, Review of Particle Physics (rev. May 2026), Electroweak model, "
    "eq. (10.33), the world average without the CDF measurement",
    "eq. (10.33): m_W = 80.3625 ± 0.0077 GeV",
    "https://pdg.lbl.gov/",
)
CDF_2022 = Source(
    "CDF Collaboration, High-precision measurement of the W boson mass with the CDF II detector, "
    "Science 376, 170 (2022), doi:10.1126/science.abk1781",
    "abstract: m_W = 80.4335 ± 0.0094 GeV",
    "https://doi.org/10.1126/science.abk1781",
)


def _gev(quantity):
    return (quantity / GEV).value


def test_the_tree_w_mass_solves_the_tree_relation():
    w = tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_MZ)
    w_squared = w.value**2
    z_squared = Z_REST_ENERGY.value**2
    right = math.pi * ALPHA_MZ.value / (math.sqrt(2.0) * FERMI_CONSTANT.value)
    assert abs(w_squared * (1.0 - w_squared / z_squared) / right - 1.0) < 1e-12


def test_the_tree_w_mass_with_alpha_at_m_z_is_about_79_83_gev():
    assert abs(_gev(tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_MZ)) - 79.829) < 0.001


def test_the_tree_w_mass_with_alpha_at_zero_is_the_familiar_80_94_gev():
    assert abs(_gev(tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_ZERO)) - 80.939) < 0.001


def test_the_tree_residual_against_the_world_average_is_the_radiative_gap():
    world = Measurement(
        "W boson mass, world average",
        decimal("80.3625", DIMENSIONLESS) * GEV,
        decimal("0.0077", DIMENSIONLESS) * GEV,
        PDG_2026,
    )
    tree = tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_MZ)
    residual = _gev(tree) - _gev(world.value)  # GeV: the labelled residual Δr
    assert abs(residual + 0.534) < 0.002
    assert compare("tree level, alpha at m_Z", tree, world).verdict == "disagrees"


def test_the_cdf_value_sits_apart_from_the_world_average():
    # the separation with both standard uncertainties in quadrature: the two are independent
    cdf_value, cdf_sigma = 80.4335, 0.0094
    world_value, world_sigma = 80.3625, 0.0077
    separation = (cdf_value - world_value) / math.hypot(cdf_sigma, world_sigma)
    assert 5.0 < separation < 6.5
    assert CDF_2022.citation.startswith("CDF Collaboration")
