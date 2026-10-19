"""Tier 18d: the linear growth of structure on Tier 18a's expansion, and the Jeans length (A18.7 to A18.10).

Trigger, in Tier 18a's vocabulary: 18a's H(z) is the smooth expansion and says nothing about a small overdensity. In an
Einstein-de Sitter universe (Omega_m = 1) the overdensity must grow as a, exactly, and in the flat LambdaCDM of 18a it
must grow by the rate f = d ln D / d ln a, which is near Omega_m(a)^0.55 (Linder 2005, to read)."""

import math

import pytest

from engine.tier0_kinematics_scalar.records import CODATA_2022
from engine.tier18a_cosmology import friedmann
from engine.tier18c_recombination.optical_depth import OMEGA_M, OMEGA_M_SIGMA, OMEGA_R
from engine.tier18d_growth import growth, jeans


def test_an_einstein_de_sitter_overdensity_grows_exactly_as_the_scale_factor():
    # D(a) = a exactly for Omega_m = 1 with D(1) = 1; the integrator's error alone is left
    for a in (0.1, 0.25, 0.5, 0.9):
        value, err = growth.growth_factor_with_error(a, 1.0, Or=0.0)
        assert value == pytest.approx(a, abs=10 * err + 1e-9)


def test_the_growth_factor_is_normalised_to_one_today():
    value, _ = growth.growth_factor_with_error(1.0, OMEGA_M, Or=OMEGA_R)
    assert value == pytest.approx(1.0, abs=1e-14)


def test_the_growth_rate_in_einstein_de_sitter_is_one():
    rate, err = growth.growth_rate_with_error(0.5, 1.0, Or=0.0)
    assert rate == pytest.approx(1.0, abs=10 * err + 1e-9)


def test_the_growth_equation_uses_the_expansion_of_tier_eighteen_a():
    # the E(a) the growth equation takes is 18a's H(z)/H0 at the same redshift
    for a in (0.2, 0.5, 1.0):
        z = 1.0 / a - 1.0
        e_18a = friedmann.hubble(z, 1.0, OMEGA_M, Or=OMEGA_R)
        assert growth.expansion_rate(a, OMEGA_M, Or=OMEGA_R) == pytest.approx(e_18a, rel=1e-14)


def test_the_rk4_error_falls_as_the_fourth_power_of_the_step():
    # A10.x: classical Runge-Kutta of order 4; in EdS the exact solution is a, so the error is the integrator's alone
    coarse = growth.solve_error_against_exact(1.0, steps=200)
    fine = growth.solve_error_against_exact(1.0, steps=400)
    assert 12.0 < coarse / fine < 20.0  # 2^4 = 16 with the error's own rounding


def test_the_linder_approximation_is_a_model_with_a_carried_residual():
    f, err = growth.growth_rate_with_error(1.0, OMEGA_M, Or=OMEGA_R)
    approx = growth.linder_rate(1.0, OMEGA_M)
    residual = growth.growth_rate_model_error(1.0, OMEGA_M, Or=OMEGA_R)
    assert residual == pytest.approx(abs(f - approx), abs=err + 1e-12)
    assert residual < 0.01  # the approximation is good to about a percent in LambdaCDM (Linder 2005, to read)


def test_the_growth_rate_today_is_below_omega_m_to_the_five_fifths():
    f, err = growth.growth_rate_with_error(1.0, OMEGA_M, Or=OMEGA_R)
    assert 0.50 < f < 0.54
    assert f == pytest.approx(growth.linder_rate(1.0, OMEGA_M), abs=0.01)


def test_the_planck_box_ranges_contain_the_centre_values():
    lo, centre, hi = growth.growth_factor_range(0.5, OMEGA_M, OMEGA_M_SIGMA, Or=OMEGA_R)
    assert lo <= centre <= hi
    assert hi - lo > 0.0


def test_the_jeans_length_is_the_sound_speed_times_the_free_fall_time_over_pi_root_two():
    # lambda_J = c_s sqrt(pi / (G rho)): the named function, at a checked value
    rho = 1.0e-21  # kg/m^3
    g = CODATA_2022["gravitational constant"].value.value
    expected = 500.0 * math.sqrt(math.pi / (g * rho))
    assert jeans.jeans_length(500.0, rho) == pytest.approx(expected, rel=1e-14)


def test_the_sound_speed_before_recombination_is_c_over_root_three_times_the_baryon_load():
    # c_s^2 = c^2 / (3 (1 + R)), R = 3 rho_b / (4 rho_gamma): at z = 1100 the load is about 0.6
    speed = jeans.sound_speed_before_recombination(1100.0)
    c = 299792458.0
    assert 0.5 < speed / (c / math.sqrt(3.0)) < 1.0
    assert jeans.baryon_load(1100.0) == pytest.approx(0.6, abs=0.1)


def test_the_sound_speed_after_recombination_is_the_adiabatic_gas_of_the_baryons():
    speed = jeans.sound_speed_after_recombination(100.0)
    assert 300.0 < speed < 800.0  # m/s: about half a kilometre per second at z = 100 (A18.9, labelled)


def test_a_fluid_is_refused_where_its_jeans_length_is_below_the_particle_spacing():
    # A18.9: the continuum fails where lambda_J is not above the mean particle spacing n^(-1/3)
    with pytest.raises(ValueError, match="A18.9"):
        jeans.check_continuum(1.0e-6, 1.0e10)


def test_every_tier_18d_assumption_names_code_that_cites_it_and_tests_that_exist():
    from registry_checks import missing_tests, uncited_enforcers

    from engine.tier18d_growth.assumptions import ASSUMPTIONS

    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    assert [a.id for a in ASSUMPTIONS] == ["A18.7", "A18.8", "A18.9", "A18.10"]


def test_the_after_decoupling_sound_speed_is_bounded_by_saha_s_mu_and_the_ionised_gas_s():
    from engine.tier18d_growth import jeans

    ionised, saha = jeans.molecular_weight_bounds(jeans.Z_STAR[0])
    assert ionised == pytest.approx(1.0 / (2.0 * jeans.X_HYDROGEN + jeans.Y_HELIUM / 4.0), rel=1e-15)
    assert ionised < saha < jeans.neutral_molecular_weight()
    low, high = jeans.sound_speed_after_bounds(jeans.Z_STAR[0])
    assert low == pytest.approx(jeans.decoupling_scales()["c_s_after"], rel=1e-15)
    assert high == pytest.approx(low * (saha / ionised) ** 0.5, rel=1e-15)
    assert (round(low, 1), round(high, 1)) == (5788.6, 8017.4)
