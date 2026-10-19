"""Tier 18b: Big Bang nucleosynthesis, the classic estimate before the network (slice 8, sprints 1 and 2).

Trigger, in Tier 18a's vocabulary: the expansion H(T) of the radiation era, with Tier 14e's binding energies, cannot say
how much helium the first minutes leave. The neutron-to-proton ratio freezes out where the weak rate meets H(T), the
free neutrons decay until deuterium survives the photons, and then Y_p = 2 (n/p)/(1 + n/p).

The weak rate is not fitted: its prefactor is derived from Fermi's theory with the neutron decay's matrix element, and
the same matrix element is checked against the neutron's lifetime (A18b.2).
"""

import math

import pytest

from engine.tier18b_nucleosynthesis.nucleosynthesis import (
    DEUTERON_BINDING_MEV,
    G_A,
    NEUTRON_LIFETIME_S,
    NEUTRON_PROTON_MASS_DIFFERENCE_MEV,
    V_UD,
    ZETA_3,
    baryon_to_photon_eta,
    deuterium_temperature_mev,
    expansion_rate_per_s,
    freeze_out_temperature_mev,
    helium_mass_fraction_from_freeze_out,
    neutron_decay_rate_per_s,
    neutron_phase_space_factor,
    neutron_proton_ratio_at_freeze_out,
    thermal_destruction_mev5,
    weak_rate_per_s,
)

ETA_BBN = baryon_to_photon_eta(0.02237)  # the PDG BBN review's Planck baryon density (A18b.3)


def test_the_radiation_era_expansion_rate_at_one_mev_is_about_0_68_per_second():  # A18b.1
    assert expansion_rate_per_s(1.0) == pytest.approx(0.677, rel=5e-3)


def test_the_neutron_proton_mass_difference_is_the_codata_value():  # A18b.2
    assert NEUTRON_PROTON_MASS_DIFFERENCE_MEV == pytest.approx(1.2933325, rel=1e-6)


def test_the_phase_space_factor_of_neutron_decay_is_the_standard_1_6887():  # A18b.2
    # The point-charge Fermi function gives 1.6917; the standard 1.6887 adds the finite nuclear size, a 0.2 per cent change.
    assert neutron_phase_space_factor() == pytest.approx(1.6887, rel=3e-3)


def test_the_neutron_lifetime_from_the_same_matrix_element_is_about_four_per_cent_long():  # A18b.2
    # The bare Fermi prediction; the omitted radiative correction (a labelled model error, about +3.9 per cent) makes
    # the measured lifetime shorter. The ratio is asserted in the band that the correction spans.
    tau_bare = 1.0 / neutron_decay_rate_per_s()
    assert 1.0 < tau_bare / NEUTRON_LIFETIME_S < 1.06


def test_the_single_channel_at_zero_q_is_seven_pi_over_sixty_times_the_couplings():  # A18b.2
    gf = 1.1663785e-5  # GeV^-2 (Tier 17d)
    hbar_gev_s = 6.582119569e-25
    single_channel = (7.0 * math.pi / 60.0) * (1.0 + 3.0 * G_A**2) * gf**2 * V_UD**2 * (1.0e-3) ** 5 / hbar_gev_s
    assert thermal_destruction_mev5(1.0, 0.0, 1e-9) == pytest.approx(2.0 * 7.0 * math.pi**4 / 30.0, rel=1e-6)
    total_at_zero_q = weak_rate_per_s(1.0, q_mev=0.0, electron_mev=1e-9)  # the massless limit
    assert total_at_zero_q == pytest.approx(4.0 * single_channel, rel=1e-6)  # four processes, each (7 pi / 60)


def test_the_freeze_out_temperature_is_where_the_weak_rate_equals_the_expansion():  # A18b.2
    t_f = freeze_out_temperature_mev()
    assert weak_rate_per_s(t_f) / expansion_rate_per_s(t_f) == pytest.approx(1.0, rel=1e-9)


def test_the_freeze_out_temperature_is_near_seven_tenths_of_an_mev():  # A18b.2
    assert 0.65 < freeze_out_temperature_mev() < 0.85


def test_the_neutron_proton_ratio_at_freeze_out_follows_the_boltzmann_factor():  # A18b.2
    t_f = freeze_out_temperature_mev()
    assert neutron_proton_ratio_at_freeze_out(t_f) == pytest.approx(
        math.exp(-NEUTRON_PROTON_MASS_DIFFERENCE_MEV / t_f), rel=1e-12
    )


def test_the_deuterium_temperature_is_where_the_photons_above_its_binding_equal_the_baryons():  # A18b.4
    t_d = deuterium_temperature_mev(ETA_BBN)
    x = DEUTERON_BINDING_MEV / t_d
    assert math.exp(-x) * (x * x + 2.0 * x + 2.0) == pytest.approx(2.0 * ZETA_3 * ETA_BBN, rel=1e-6)


def test_the_helium_fraction_of_the_classic_estimate_lies_below_the_network_by_the_model_error():  # A18b.5
    y_p = helium_mass_fraction_from_freeze_out(freeze_out_temperature_mev(), ETA_BBN)
    network = 0.2470  # Aver, Olive and Skillman 2015: the BBN result from the Planck baryon density (abstract read)
    assert 0.225 < y_p < 0.245
    assert abs(y_p - network) == pytest.approx(0.012, abs=1e-3)  # the model error carried beside the estimate
