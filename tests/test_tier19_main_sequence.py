"""Tier 19.2: the main sequence's scaling, and a simple solar model with the pp chain as its source (slice 6).

Trigger, in Tier 19's vocabulary: the polytrope of Tier 19 holds no source of energy. It cannot say how long the Sun
shines on its hydrogen, nor why a star of more mass is far brighter than one of less. The pp chain (Tier 14e.3) gives
the energy per kilogram of hydrogen burnt; the Eddington limit (Tier 19.1, A19.2) gives the luminosity's mass scaling.
"""

import pytest

from engine.tier19_stars.main_sequence import (
    beta_from_luminosity,
    homology_exponent,
    main_sequence_lifetime_s,
)
from engine.tier19_stars.units import SOLAR_INITIAL_HYDROGEN, SOLAR_LUMINOSITY, SOLAR_MASS

GYR = 3.15576e16  # s: the Julian year (exact by definition) times 1e9


def test_the_suns_hydrogen_lasts_about_ten_billion_years_from_the_pp_chain():  # A19.4
    years = main_sequence_lifetime_s(SOLAR_MASS, 0.10) / GYR
    assert 7.0 < years < 13.0


def test_a_star_of_twice_the_mass_lives_a_quarter_as_long_when_it_is_eight_times_as_bright():  # A19.5
    lifetime_sun = main_sequence_lifetime_s(SOLAR_MASS, 0.10)
    lifetime_double = main_sequence_lifetime_s(2.0 * SOLAR_MASS, 0.10, luminosity=8.0 * SOLAR_LUMINOSITY)
    assert lifetime_double / lifetime_sun == pytest.approx(0.25, rel=1e-2)


def test_the_solar_eddington_fraction_gives_a_mass_luminosity_exponent_of_three():  # A19.5
    beta = beta_from_luminosity(SOLAR_MASS, SOLAR_LUMINOSITY, SOLAR_INITIAL_HYDROGEN)
    assert beta == pytest.approx(1.0, abs=1e-4)
    assert homology_exponent(beta) == pytest.approx(3.0, abs=1e-3)


def test_the_exponent_runs_from_one_in_the_radiation_limit_to_three_in_the_gas_limit():  # A19.5
    assert homology_exponent(0.0) == pytest.approx(1.0, abs=1e-12)
    assert homology_exponent(1.0) == pytest.approx(3.0, abs=1e-12)
    assert homology_exponent(0.5) == pytest.approx(1.4, abs=1e-12)


def test_a_luminosity_above_the_eddington_limit_is_refused():  # A19.5
    with pytest.raises(ValueError, match="A19.5"):
        beta_from_luminosity(SOLAR_MASS, 1.0e32, SOLAR_INITIAL_HYDROGEN)  # the Sun's L_Edd is about 1.4e31 W


def test_a_burnt_fraction_outside_its_range_is_refused():  # A19.4
    with pytest.raises(ValueError, match="A19.4"):
        main_sequence_lifetime_s(SOLAR_MASS, 1.5)
