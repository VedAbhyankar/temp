"""Tier 19: Eddington's luminosity, L_Edd = 4 pi G M c / kappa, for electron scattering alone (A19.2)."""

import math

import pytest

from engine.tier19_stars.eddington import eddington_luminosity, electron_scattering_opacity
from engine.tier5_gravitation.units import G
from engine.tier19_stars.eddington import OPACITY_FORM_SHARE
from engine.tier19_stars.units import SOLAR_INITIAL_HYDROGEN, SOLAR_LUMINOSITY, SOLAR_MASS

SOLAR_HYDROGEN_FRACTION = SOLAR_INITIAL_HYDROGEN  # X_init = 0.7077, the standard model's zero-age Sun


def test_the_opacity_of_pure_helium_is_0_2_cm2_per_g_or_0_02_m2_per_kg():
    assert math.isclose(electron_scattering_opacity(0.0), 0.02, rel_tol=1e-12)


def test_the_suns_eddington_luminosity_is_about_3_8e4_solar_luminosities_at_x_0_7():
    ratio = eddington_luminosity(SOLAR_MASS, SOLAR_HYDROGEN_FRACTION).value / SOLAR_LUMINOSITY
    assert 3.7e4 < ratio < 3.9e4


def test_pure_hydrogen_gives_the_lowest_eddington_luminosity_of_about_3_3e4_solar():
    ratio = eddington_luminosity(SOLAR_MASS, 1.0).value / SOLAR_LUMINOSITY
    assert 3.2e4 < ratio < 3.3e4


def test_eddington_luminosity_is_proportional_to_the_mass():
    assert math.isclose(
        eddington_luminosity(2 * SOLAR_MASS, 0.7).value,
        2 * eddington_luminosity(SOLAR_MASS, 0.7).value,
        rel_tol=1e-12,
    )


def test_a19_2_refuses_a_hydrogen_fraction_outside_zero_one():
    with pytest.raises(ValueError, match="A19.2"):
        electron_scattering_opacity(1.2)
    with pytest.raises(ValueError, match="A19.2"):
        eddington_luminosity(SOLAR_MASS, -0.1)


def test_the_opacity_form_is_within_its_bound_of_the_full_electron_count():
    # sigma_T / m_u = 0.040062 m^2/kg (CODATA 2018 sigma_T = 6.6524587e-29 m^2); electrons per m_u with atomic masses.
    sigma_over_mu = 6.6524587321e-29 / 1.66053906660e-27
    for x, y, z in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.7077, 0.2735, 0.0188), (0.0, 0.95, 0.05)):
        electrons = x / 1.00794 + 2.0 * y / 4.002602 + z * 26.0 / 55.845  # metals as iron, the lowest Z/A
        exact = sigma_over_mu * electrons
        assert abs(electron_scattering_opacity(x) / exact - 1.0) < OPACITY_FORM_SHARE


def test_the_eddington_range_carries_g_and_the_opacity_form():
    luminosity = eddington_luminosity(SOLAR_MASS, SOLAR_HYDROGEN_FRACTION)
    share = luminosity.radius / luminosity.value
    assert math.isclose(share, G.radius / G.value + OPACITY_FORM_SHARE, rel_tol=1e-12)
