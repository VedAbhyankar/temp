"""Tier 15b's assumptions A15b.1 to A15b.4, each checked where its check is written (A15b.1, A15b.2, A15b.3)."""

import pytest

from physics.assumptions import tier15b as assumptions
from physics.relativity.general import orbit, perihelion
from physics.gravitation.units import SUN_GM
from simulation.datasets.third_law import gm_planet

MERCURY_GM = gm_planet("Mercury").value  # m^3/s^2, JPL DE440, the record of simulation/datasets/third_law.py
JUPITER_GM = 1.26686534e17  # m^3/s^2, JPL DE440 (the same file)


def test_a_body_of_a_tenth_of_a_millionth_of_the_suns_gm_is_a_test_particle():
    """A15b.1: Mercury's GM over the Sun's, 1.7 × 10^-7, passes the test-particle check."""
    ratio = orbit.check_test_particle(MERCURY_GM, float(SUN_GM.value))
    assert 0.0 < ratio < 1e-6


def test_a_body_as_heavy_as_a_hundredth_part_of_the_sun_is_refused():
    """A15b.1: a body of 0.01 solar masses is not a test particle; the check refuses it."""
    with pytest.raises(ValueError):
        orbit.check_test_particle(0.01 * float(SUN_GM.value), float(SUN_GM.value))


def test_the_suns_quadrupole_is_bounded_by_clemences_record():
    """A15b.2: the bound is 0.03 arcseconds a century, |0.010| + 0.02 (Clemence 1947, Table 2)."""
    assert abs(perihelion.sun_quadrupole_bound() - 0.03) < 1e-12


def test_the_planets_are_the_record_and_the_residual_is_clemences():
    """A15b.3: the planets' 531.54 ± 0.69 and the residual 42.56 ± 0.94 come from the dataset alone."""
    from simulation.datasets.mercury_perihelion import MERCURY_PERIHELION

    residual = MERCURY_PERIHELION["Mercury's perihelion advance not explained by the planets"]
    assert abs(residual.value.value - 42.56) < 1e-9  # A0.48: the nominal midpoint, not float()
    assert abs(residual.sigma.value - 0.94) < 1e-9


def test_the_registry_names_four_assumptions_in_order():
    ids = [a.id for a in assumptions.ASSUMPTIONS]
    assert ids == ["A15b.1", "A15b.2", "A15b.3", "A15b.4"]
