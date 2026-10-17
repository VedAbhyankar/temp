"""Tier 17d's tree-level Z widths (A17d.1), set against the measured Z width.

Each partial width is N_c G_F m_Z³ (g_V² + g_A²)/(6√2 π) for a massless pair, a quark pair with
the first-order QCD factor (1 + α_s/π). The total is the sum over the species lighter than m_Z/2.
The measured Γ_Z = 2.4952 ± 0.0023 GeV is from the LEP and SLD combination (arXiv:hep-ex/0509008,
abstract); the gap between the two is the radiative corrections the
tree level leaves out, stated as such in A17d.1.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier17d_standard_model.constants import (
    ALPHA_S_Z,
    FERMI_CONSTANT,
    GEV,
    SIN2_THETA_W,
    Z_REST_ENERGY,
)
from engine.tier17d_standard_model.fermions import FERMIONS, NEUTRINO
from engine.tier17d_standard_model.widths import (
    neutrino_width,
    partial_width,
    partial_widths,
    total_width,
)
from simulation.data import Measurement, Source, compare

LEP_SLD = Source(
    "ALEPH, DELPHI, L3, OPAL, SLD Collaborations et al., Phys. Rept. 427, 257 (2006), "
    "arXiv:hep-ex/0509008",
    "abstract: Γ_Z = 2.4952 ± 0.0023 GeV",
    "https://arxiv.org/abs/hep-ex/0509008",
)


def _mev(quantity):
    return (quantity / GEV).value * 1000.0


def _fermion(name):
    return next(f for f in FERMIONS if f.name == name)


def test_the_neutrino_width_is_g_f_m_z_cubed_over_twelve_root_two_pi():
    width = neutrino_width(Z_REST_ENERGY, FERMI_CONSTANT)
    assert abs(_mev(width) - 165.88) < 0.01
    # the general formula at g_V = g_A = 1/2 and N_c = 1 is the same width
    assert abs(_mev(partial_width(NEUTRINO, Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W)) - _mev(width)) < 1e-9


def test_a_quarks_width_carries_its_colours_and_the_qcd_factor():
    up = _fermion("up")
    sin2 = SIN2_THETA_W.value
    g_v, g_a = 0.5 - (4.0 / 3.0) * sin2, 0.5
    base = 3 * FERMI_CONSTANT.value * Z_REST_ENERGY.value**3 * (g_v * g_v + g_a * g_a)
    base /= 6.0 * math.sqrt(2.0) * math.pi
    with_qcd = partial_width(up, Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W, ALPHA_S_Z)
    without = partial_width(up, Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W)
    # the up quark's mass ratio, (2.16 MeV / m_Z)², moves the width by about 1e-9
    assert abs(with_qcd.value / base - (1.0 + ALPHA_S_Z.value / math.pi)) < 1e-8
    assert abs(without.value / base - 1.0) < 1e-8


def test_the_bottom_quarks_width_takes_the_phase_space_factor():
    bottom = _fermion("bottom")
    sin2 = SIN2_THETA_W.value
    m = bottom.mass.value / GEV.value  # GeV
    x = (m / 91.1876) ** 2
    g_v, g_a = -0.5 + (2.0 / 3.0) * sin2, -0.5
    factor = math.sqrt(1 - 4 * x) * ((1 + 2 * x) * g_v * g_v + (1 - 4 * x) * g_a * g_a)
    factor /= g_v * g_v + g_a * g_a
    massless = 3 * FERMI_CONSTANT.value * Z_REST_ENERGY.value**3 * (g_v * g_v + g_a * g_a)
    massless /= 6.0 * math.sqrt(2.0) * math.pi
    width = partial_width(bottom, Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W)
    assert abs(width.value / massless - factor) < 1e-9
    assert 0.99 < factor < 0.995  # the b quark's 4.183 GeV costs about 0.85% of Γ_bb


def test_the_total_sums_the_species_lighter_than_half_the_z():
    open_species = partial_widths(Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W, ALPHA_S_Z)
    names = [fermion.name for fermion, _ in open_species]
    assert "top" not in names
    assert sum(1 for name in names if "neutrino" in name) == 3
    assert len(names) == 11  # three charged leptons, three neutrinos, five quarks
    summed = sum(_mev(width) for _, width in open_species)
    assert abs(summed - _mev(total_width(Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W, ALPHA_S_Z))) < 1e-9


def test_the_total_falls_short_of_the_measured_z_width_by_the_radiative_gap():
    measured = Measurement(
        "Z boson total width",
        decimal("2.4952", DIMENSIONLESS) * GEV,
        decimal("0.0023", DIMENSIONLESS) * GEV,
        LEP_SLD,
    )
    tree = total_width(Z_REST_ENERGY, FERMI_CONSTANT, SIN2_THETA_W, ALPHA_S_Z)
    comparison = compare("tree-level total width", tree, measured)
    assert 0.005 < 1.0 - tree.value / measured.value.value < 0.0065  # about 0.59% short
    assert 5.0 < comparison.separation < 7.0  # the gap in σ: radiative corrections, with masses
