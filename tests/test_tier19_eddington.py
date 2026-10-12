"""Tier 19: Eddington's luminosity, L_Edd = 4 pi G M c / kappa, for electron scattering alone (A19.2)."""

import math

import pytest

from engine.tier19_stars.eddington import eddington_luminosity, electron_scattering_opacity
from engine.tier19_stars.units import SOLAR_LUMINOSITY, SOLAR_MASS

SOLAR_HYDROGEN_FRACTION = 0.70  # X for the Sun: a round value, the stated input; its source is not read in this tier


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
