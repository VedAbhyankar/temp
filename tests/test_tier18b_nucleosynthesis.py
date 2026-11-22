"""Tier 18b: Big Bang nucleosynthesis, the classic estimate before the network (slice 8, sprints 1 and 2).

Trigger, in Tier 18a's vocabulary: the expansion H(T) of the radiation era, with Tier 14e's binding energies, cannot say
how much helium the first minutes leave. The neutron-to-proton ratio freezes out where the weak rate meets H(T), the
free neutrons decay until deuterium survives the photons, and then Y_p = 2 (n/p)/(1 + n/p).

The weak rate is not fitted: its prefactor is derived from Fermi's theory with the neutron decay's matrix element, and
the same matrix element is checked against the neutron's lifetime (A18b.2).
"""

import math

import pytest

from physics.cosmology.nucleosynthesis.nucleosynthesis import (
    DEUTERON_BINDING_MEV,
    G_A,
    NEUTRON_LIFETIME_S,
    NEUTRON_PROTON_MASS_DIFFERENCE_MEV,
    V_UD,
    ZETA_3,
    baryon_to_photon_eta,
    deuterium_temperature_mev,
    expansion_rate_per_s,
    hubble_through_annihilation,
    freeze_out_temperature_mev,
    helium_mass_fraction_from_freeze_out,
    neutron_decay_rate_per_s,
    neutron_phase_space_factor,
    neutron_proton_ratio_at_freeze_out,
    thermal_destruction_mev5,
    weak_rate_per_s,
)
from physics.cosmology.nucleosynthesis.nucleosynthesis import (
    AGE_RELATIVE,
    GF_PER_GEV_SQUARED,
    RATE_PANELS,
    RATE_RELATIVE,
    RATE_STEPS,
    age_s,
    energy_degrees,
    entropy_degrees,
    entropy_slope,
    neutrino_temperature_ratio,
    neutron_fraction_history,
    pair_moments,
    time_s,
)

ETA_BBN = baryon_to_photon_eta(0.02237)  # the PDG BBN review's Planck baryon density (A18b.3)


def test_the_radiation_era_expansion_rate_at_one_mev_is_about_0_68_per_second():  # A18b.1
    assert expansion_rate_per_s(1.0) == pytest.approx(0.677, rel=5e-3)


def test_the_neutron_proton_mass_difference_is_the_codata_value():  # A18b.2
    assert NEUTRON_PROTON_MASS_DIFFERENCE_MEV == pytest.approx(1.2933325, rel=1e-6)


def test_the_phase_space_factor_of_neutron_decay_is_the_standard_1_6887():  # A18b.2
    # The point-charge Fermi function gives 1.6917. The 1.6887 quoted as standard and the attribution of the 0.2 per cent to
    # the finite nuclear size are to read (Wilkinson 1982, Nucl. Phys. A 377, 474; Czarnecki, Marciano and Sirlin 2018).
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
    assert weak_rate_per_s(t_f) / hubble_through_annihilation(t_f) == pytest.approx(1.0, rel=1e-9)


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


def test_the_sudden_estimate_with_the_age_through_the_annihilation_lies_well_below_the_network():  # A18b.5
    y_p = helium_mass_fraction_from_freeze_out(freeze_out_temperature_mev(), ETA_BBN)
    network = 0.2470  # Aver, Olive and Skillman 2015: the BBN result from the Planck baryon density (abstract read)
    assert y_p == pytest.approx(0.2146, abs=1e-4)
    assert network - y_p > 0.03  # the sudden freeze-out's model error, carried beside it


def test_the_pairs_degrees_of_freedom_run_from_ten_and_three_quarters_to_three_point_three_six():  # A18b.1
    assert energy_degrees(10.0) == pytest.approx(10.75, rel=1e-3)
    assert entropy_degrees(10.0) == pytest.approx(5.5, rel=1e-3)
    assert energy_degrees(0.01) == pytest.approx(2.0 + 5.25 * (4.0 / 11.0) ** (4.0 / 3.0), rel=1e-9)
    assert neutrino_temperature_ratio(0.01) == pytest.approx((4.0 / 11.0) ** (1.0 / 3.0), rel=1e-9)
    assert entropy_slope(10.0) < 1e-3 and entropy_slope(0.01) < 1e-12


def test_the_massless_pair_moments_are_seven_eighths_of_the_photons_per_degree():  # A18b.1
    # Simpson's rule on 400 panels of [0, 60] leaves about 1.5e-6 relative here, inside the age's margin (AGE_RELATIVE)
    rho, sigma, sigma_prime = pair_moments(1.0, electron_mev=1e-9)
    assert rho == pytest.approx(7.0 * math.pi**2 / 60.0, rel=1e-5)  # (7/8) 4 (pi^2/30)
    assert sigma == pytest.approx(7.0 * math.pi**2 / 45.0, rel=1e-5)  # (4/3) rho
    assert sigma_prime == pytest.approx(3.0 * sigma, rel=1e-5)  # s proportional to T^3


def test_the_age_is_the_radiation_era_form_above_the_annihilation_and_longer_below_it():  # A18b.1
    assert age_s(3.0) == pytest.approx(time_s(3.0), rel=2e-3)
    t_d = deuterium_temperature_mev(ETA_BBN)
    assert age_s(t_d) == pytest.approx(185.994, abs=1e-3)
    assert age_s(t_d) - time_s(t_d) > 75.0  # the radiation era's g_* = 10.75 makes it 108.8 s
    assert abs(age_s(t_d, panels=800) - age_s(t_d)) / age_s(t_d) < AGE_RELATIVE / 5.0


def test_the_rate_equation_follows_the_neutrons_through_the_freeze_out_to_the_bottleneck():  # A18b.7
    t_f = freeze_out_temperature_mev()
    x_f, x_d = neutron_fraction_history(ETA_BBN, t_mark_mev=t_f)
    equilibrium_f = 1.0 / (1.0 + math.exp(NEUTRON_PROTON_MASS_DIFFERENCE_MEV / t_f))
    assert x_f > equilibrium_f  # the neutrons lag behind equilibrium as the rates fall
    assert x_d == pytest.approx(0.13228, abs=1e-5)
    _, x_d_fine = neutron_fraction_history(ETA_BBN, panels=2 * RATE_PANELS)
    _, x_d_steps = neutron_fraction_history(ETA_BBN, steps=2 * RATE_STEPS)
    assert abs(x_d_fine - x_d) / x_d < RATE_RELATIVE / 4.0  # the panels' change, a quarter of the margin
    assert abs(x_d_steps - x_d) / x_d < 1e-6


def test_the_rate_equation_s_neutron_fraction_falls_as_the_coupling_rises():  # A18b.6, A18b.7
    values = [neutron_fraction_history(ETA_BBN, g_f=GF_PER_GEV_SQUARED * s, steps=150, panels=200)[1]
              for s in (0.995, 1.0, 1.005)]
    assert values[0] > values[1] > values[2]


def test_the_helium_fraction_beside_aver_2015_and_the_network_with_the_model_error():  # A18b.5, A18b.7
    """The rate equation's Y_p = 2 X_n(T_D) against the measurement, 0.2449 +- 0.0040, with the model error the gap to
    the network's 0.2470 (both from Aver, Olive and Skillman 2015, abstract read) in quadrature."""
    y_rate = 2.0 * neutron_fraction_history(ETA_BBN)[1]
    network, measured, sigma = 0.2470, 0.2449, 0.0040
    model_error = abs(y_rate - network)
    combined = math.sqrt(model_error**2 + sigma**2)
    assert y_rate == pytest.approx(0.2646, abs=1e-4)
    assert abs(y_rate - measured) / combined == pytest.approx(1.09, abs=0.01)
    assert abs(y_rate - measured) / combined < 3.0  # agrees, under the 3 sigma convention (A0.40)


def test_the_radiative_correction_s_effect_estimated_from_the_measured_lifetime():  # A18b.2, A18b.7
    """K scaled so that the lifetime is the measured 879.4 s (the omitted radiative correction, a sourced estimate of its
    effect) lowers the rate equation's Y_p by about 0.0066."""
    g_f = GF_PER_GEV_SQUARED * math.sqrt(1.0 / (neutron_decay_rate_per_s() * NEUTRON_LIFETIME_S))
    assert 1.0 / neutron_decay_rate_per_s(g_f=g_f) == pytest.approx(NEUTRON_LIFETIME_S, rel=1e-12)
    shift = 2.0 * (neutron_fraction_history(ETA_BBN, g_f=g_f)[1] - neutron_fraction_history(ETA_BBN)[1])
    assert shift == pytest.approx(-0.0066, abs=2e-4)


def test_a18b_7_refuses_a_start_out_of_equilibrium():  # A18b.7
    with pytest.raises(ValueError, match="A18b.7"):
        neutron_fraction_history(ETA_BBN, g_f=0.3 * GF_PER_GEV_SQUARED, steps=10, panels=50)


def test_a18b_1_refuses_an_age_above_the_start_of_its_integral():  # A18b.1
    with pytest.raises(ValueError, match="A18b.1"):
        age_s(20.0)


def test_a18b_3_refuses_a_baryon_density_that_is_not_above_zero():  # A18b.3
    with pytest.raises(ValueError, match="A18b.3"):
        baryon_to_photon_eta(0.0)
