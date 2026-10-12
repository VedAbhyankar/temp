"""Tier 19: stars, begun with a self-gravitating ball of ideal gas in hydrostatic equilibrium.

Trigger, in Tier 5's and Tier 12's vocabulary. A ball of mass M and radius R holds itself up against its own
gravity by its pressure: at each shell the pressure gradient balances the weight of the shell inside it,
dP/dr = -rho G M(r) / r^2 (Tier 5's G, A5.3). Tier 12's ideal gas, P = rho k T / (mu m_u), turns that pressure into
a temperature. A uniform-density Sun has central pressure 3 G M^2 / (8 pi R^4) and, at mean molecular weight
the zero-age composition of the standard solar model (mu = 0.6135), a central temperature of 7.04 x 10^6 K: less than half the standard solar model's 1.5696 x 10^7 K
(Bahcall, Pinsonneault and Basu 2001, Table 5). The polytrope of index n = 3, Eddington's standard model, has
rho_c / rho_bar = 54.18 from Tier 14d's Lane-Emden solution, and a central temperature of 1.20 x 10^7 K,
within a factor of 1.5 of the standard model.
"""

import math

from engine.tier5_gravitation.units import G
from engine.tier12_thermodynamics.units import BOLTZMANN, DALTON
from engine.tier19_stars.structure import ball, mean_molecular_weight, uniform_ball
from engine.tier19_stars.units import (
    SOLAR_CENTRAL_HELIUM,
    SOLAR_CENTRAL_HYDROGEN,
    SOLAR_CENTRAL_METALS,
    SOLAR_INITIAL_HELIUM,
    SOLAR_INITIAL_HYDROGEN,
    SOLAR_INITIAL_METALS,
    SOLAR_MASS,
    SOLAR_RADIUS,
)
from engine.tier14d_statistics.lane_emden import solve_lane_emden
from simulation.datasets import find

MU = mean_molecular_weight(SOLAR_INITIAL_HYDROGEN, SOLAR_INITIAL_HELIUM, SOLAR_INITIAL_METALS)  # the zero-age Sun's
MU_CENTRE = mean_molecular_weight(SOLAR_CENTRAL_HYDROGEN, SOLAR_CENTRAL_HELIUM, SOLAR_CENTRAL_METALS)  # today's centre
STANDARD_MODEL = find("SUN")  # Bahcall, Pinsonneault and Basu (2001), Table 5: the standard model
STANDARD_T_C = STANDARD_MODEL["central temperature"].value.value  # K


def test_the_uniform_sun_central_pressure_is_three_g_m_squared_over_eight_pi_r_to_the_fourth():
    uniform = uniform_ball(SOLAR_MASS, SOLAR_RADIUS, MU)
    expected = 3 * G.value * SOLAR_MASS**2 / (8 * math.pi * SOLAR_RADIUS**4)
    assert math.isclose(uniform.central_pressure.value, expected, rel_tol=1e-12)
    assert math.isclose(expected, 1.3448e14, rel_tol=1e-3)  # Pa


def test_the_zero_age_and_central_mean_molecular_weights_follow_from_the_standard_model_composition():
    assert math.isclose(MU, 0.6135, abs_tol=5e-5)  # X = 0.7077, Y = 0.2735, Z = 0.0188
    assert math.isclose(MU_CENTRE, 0.8549, abs_tol=5e-5)  # X = 0.3397, Y = 0.6405, Z = 0.0198


def test_the_standard_model_centre_is_an_ideal_gas_at_its_own_composition_within_one_per_cent():
    # This settles the units of BP2001's Table 5: T_c in 10^6 K and rho_c in g cm^-3; the caption's powers of ten are misprints.
    centre = STANDARD_MODEL
    pressure = (
        centre["central density"].value.value * BOLTZMANN.value * STANDARD_T_C / (MU_CENTRE * DALTON.value)
    )
    assert math.isclose(pressure, centre["central pressure"].value.value, rel_tol=1e-2)


def test_the_uniform_sun_central_temperature_is_7_04_million_kelvin():
    uniform = uniform_ball(SOLAR_MASS, SOLAR_RADIUS, MU)
    assert math.isclose(uniform.central_temperature.value, 7.04e6, rel_tol=1e-3)  # K


def test_the_uniform_sun_is_below_the_standard_model_centre_by_more_than_a_factor_of_two():
    uniform = uniform_ball(SOLAR_MASS, SOLAR_RADIUS, MU)
    assert uniform.central_temperature.value < STANDARD_T_C / 2


def test_the_n_equals_3_polytrope_central_density_ratio_is_54_18_from_lane_emden():
    xi_1, omega, _ = solve_lane_emden(3)
    theta_prime = -omega / xi_1**2  # theta'(xi_1), from omega = -xi_1^2 theta'(xi_1)
    assert math.isclose(-xi_1 / (3 * theta_prime), 54.18, abs_tol=0.005)
    model = ball(3, SOLAR_MASS, SOLAR_RADIUS, MU)
    assert math.isclose(model.density_ratio.value, 54.18, abs_tol=0.005)


def test_the_n_equals_3_central_temperature_is_within_a_factor_of_1_5_of_the_standard_model():
    model = ball(3, SOLAR_MASS, SOLAR_RADIUS, MU)
    assert STANDARD_T_C / 1.5 < model.central_temperature.value < 1.5 * STANDARD_T_C
    assert math.isclose(model.central_temperature.value, 1.2026e7, rel_tol=1e-3)  # K


def test_the_n_equals_3_central_temperature_is_closer_to_the_standard_model_than_the_uniform_sun():
    model = ball(3, SOLAR_MASS, SOLAR_RADIUS, MU)
    uniform = uniform_ball(SOLAR_MASS, SOLAR_RADIUS, MU)
    assert abs(model.central_temperature.value - STANDARD_T_C) < abs(
        uniform.central_temperature.value - STANDARD_T_C
    )
