"""Tier 17b's trigger for the running of alpha, Mott scattering and Bhabha scattering, in Tier 17b's vocabulary.

17b's anomaly series fixes alpha at its low-energy value, 1/137.036. Two questions are left: what alpha is at the Z mass,
where the record of Tier 17d reads 1/127.930 (MS-bar, five flavours, PDG 2024), and what the electron's scattering does
when the electron has spin (Mott) or meets its antiparticle (Bhabha). The trigger is that the leptons' one-loop vacuum
polarisation, with the constant -5/3 that the asymptotic form needs, is set against that record, and that the two
cross sections meet Rutherford's in their limits.
"""

import math

import pytest

from physics.fields.qed.constants import ALPHA
from physics.fields.qed.running import (
    asymptotic_error,
    h_asymptotic,
    h_exact,
    inverse_alpha_asymptotic,
    inverse_alpha_exact,
    inverse_alpha_leading,
)
from physics.fields.qed.scattering import (
    bhabha_compact,
    bhabha_massless,
    bhabha_model_error,
    mott_model_error,
    mott_over_p2,
    mott_spin_factor,
    rutherford_over_p2,
)
from simulation.datasets.electroweak import ELECTROWEAK
from simulation.datasets.leptons_pdg2024 import LEPTON_MASSES

KG_PER_MEV = 1.782661921627898e-30  # 1 MeV/c^2 in kg, from the exact e and c
J_PER_MEV = 1.602176634e-13  # exact (SI 2019)
MZ_MEV = ELECTROWEAK["Z mass"].value.value / J_PER_MEV  # the record's m_Z c^2 in J, to MeV
RECORD_INVERSE_ALPHA_MZ = ELECTROWEAK["inverse alpha at m_Z"].value.value
ELECTRON_MEV = LEPTON_MASSES["electron mass (PDG 2024)"].value.value / KG_PER_MEV
MUON_MEV = LEPTON_MASSES["muon mass (PDG 2024)"].value.value / KG_PER_MEV
TAU_MEV = LEPTON_MASSES["tau mass (PDG 2024)"].value.value / KG_PER_MEV
LEPTONS = [ELECTRON_MEV, MUON_MEV, TAU_MEV]


def test_the_records_give_the_z_mass_the_electron_mass_and_the_tau_mass_as_printed():
    assert MZ_MEV == pytest.approx(91187.6, rel=1e-6)
    assert ELECTRON_MEV == pytest.approx(0.51099895, rel=1e-8)
    assert MUON_MEV == pytest.approx(105.6583755, rel=1e-8)
    assert TAU_MEV == pytest.approx(1776.93, rel=1e-7)


def test_the_constant_minus_five_thirds_is_the_difference_between_the_two_leading_forms():
    leading = inverse_alpha_leading(MZ_MEV, LEPTONS)
    asymptotic = inverse_alpha_asymptotic(MZ_MEV, LEPTONS)
    # the constant's share: three leptons times (5/3) over 3 pi, i.e. 5 / (3 pi) = 0.5305 in 1/alpha
    assert asymptotic - leading == pytest.approx(3 * (5.0 / 3.0) / (3.0 * math.pi), rel=1e-12)


def test_the_leptons_at_the_z_mass_give_the_one_loop_inverse_alpha_with_the_constant():
    # 1/alpha = 137.035999 ; minus (1/3pi) sum [ln(MZ^2/m^2) - 5/3] over e, mu, tau
    assert inverse_alpha_asymptotic(MZ_MEV, LEPTONS) == pytest.approx(132.73, abs=0.02)
    assert inverse_alpha_leading(MZ_MEV, LEPTONS) == pytest.approx(132.20, abs=0.02)


def test_the_exact_one_loop_integral_agrees_with_the_asymptotic_form_at_the_z_mass():
    model, simpson = asymptotic_error(MZ_MEV, TAU_MEV)
    assert model < 1e-3  # the O(m^2/Q^2 ln) term of the tau at the Z mass, in h
    assert simpson < 1e-8  # the quadrature's own error, 2e-9 at 2000 panels (Richardson, by halving)
    assert inverse_alpha_exact(MZ_MEV, LEPTONS) == pytest.approx(inverse_alpha_asymptotic(MZ_MEV, LEPTONS), abs=2e-3)


def test_the_running_at_the_z_mass_is_the_record_s_scale_once_the_hadrons_are_added():
    lepton_only = inverse_alpha_asymptotic(MZ_MEV, LEPTONS)
    hadronic_share = lepton_only - RECORD_INVERSE_ALPHA_MZ  # what the record's hadrons and scheme take off
    assert 4.0 < hadronic_share < 5.5  # 132.73 - 127.930 = 4.80, labelled: the schemes differ (A17b.3)
    # a disagreement of ~600 sigma with the record, explained by the hadrons: the leptons-only value is not a test
    assert hadronic_share / 0.008 > 500.0


def test_the_running_is_refused_below_a_lepton_mass():
    with pytest.raises(ValueError, match="A17b.3"):
        h_asymptotic(0.4, ELECTRON_MEV)


def test_mott_at_low_speed_is_rutherford_in_the_textbook_form():
    # dsigma/dOmega = (Z alpha)^2 / (4 m^2 v^4 sin^4(theta/2)) for p = m v; in units of (hbar c / pc)^2 times p^2
    # a slow electron is not refused (A17b.4): Rutherford is the exact nonrelativistic Coulomb cross section
    z_alpha, theta, beta = 1e-6, 0.7, 1e-3
    mass, speed = 1.0, beta
    textbook = z_alpha**2 / (4.0 * mass**2 * speed**4 * math.sin(theta / 2.0) ** 4)
    mott = mott_over_p2(z_alpha, beta, theta) / (mass * speed) ** 2
    assert mott == pytest.approx(textbook, rel=1e-5)


def test_mott_at_full_speed_is_rutherford_times_cos_squared_half_the_angle():
    theta = 1.0
    ratio = mott_spin_factor(1.0 - 1e-15, theta)
    assert ratio == pytest.approx(math.cos(theta / 2.0) ** 2, rel=1e-12)


def test_mott_is_refused_beyond_the_born_bound():
    with pytest.raises(ValueError, match="A17b.4"):
        mott_over_p2(1.2, 0.9, 1.0)  # Z alpha = 1.2: the expansion in Z alpha has broken down
    assert mott_over_p2(0.5, 0.9, 1.0) > 0.0  # Z alpha = 0.5 is kept, with its model error 0.5 carried


def test_bhabha_s_two_forms_agree_under_u_equals_minus_s_minus_t():
    for s, t in [(1.0, -0.5), (1.0, -0.1), (2.0, -1.3)]:
        assert bhabha_massless(ALPHA, s, t) == pytest.approx(bhabha_compact(ALPHA, s, t), rel=1e-12)


def test_bhabha_at_small_angles_is_the_rutherford_limit_for_massless_electrons():
    # t-channel dominance: t = -s sin^2(theta/2), s = 4 E^2, and the Mott spin factor is 1 at beta = 1, small angle
    energy_mev, theta = 1000.0, 1e-3
    s = 4.0 * energy_mev * energy_mev
    t = -s * math.sin(theta / 2.0) ** 2
    rutherford = ALPHA**2 / (s * math.sin(theta / 2.0) ** 4)  # (Z alpha)^2 / (4 E^2 sin^4), E = sqrt(s)/2
    assert bhabha_massless(ALPHA, s, t) / rutherford == pytest.approx(1.0, abs=1e-5)


def test_bhabha_is_refused_outside_the_massless_region():
    with pytest.raises(ValueError, match="A17b.4"):
        bhabha_massless(ALPHA, 1.0, -0.5, lepton_mass=0.9)


def test_the_model_errors_of_mott_and_bhabha_are_their_expansion_ratios():
    assert mott_model_error(0.0072973525643) == pytest.approx(0.0072973525643, rel=1e-15)  # Z = 1: Z alpha
    assert bhabha_model_error(1.0, -0.5, 0.1) == pytest.approx(0.01 / 0.5, rel=1e-15)  # m^2 / min(s, |t|, |u|)
    with pytest.raises(ValueError, match="A17b.4"):
        mott_model_error(1.0)
