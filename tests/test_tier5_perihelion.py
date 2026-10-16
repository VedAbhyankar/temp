"""Tier 5, P11 and P12 (owner item 102): Mercury's post-Newtonian advance, the model error of Newton's law.

Scenario: Newton's law (A5.3) turns Mercury's perihelion 530.12 arcseconds a century; the first omitted
term of the general-relativistic advance turns it 42.98 more (Einstein, 1915). The term is computed here
from Newtonian quantities and c, with no Tier 15 import.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier5_gravitation import perihelion, units


def test_mercurys_post_newtonian_advance_is_42_98_arcseconds_a_century():
    advance = perihelion.mercury_advance_per_century()
    assert round(advance.value, 2) == 42.98  # Einstein (1915), the first omitted term (A5.3)
    assert advance.radius < 1e-3  # the elements' spread and GM's range, far below the rounding


def test_an_orbit_that_is_not_bound_has_no_perihelion_advance_to_state():
    with pytest.raises(ValueError, match="A5.3"):
        perihelion.advance_per_century(
            units.SUN_GM,
            perihelion.MERCURY_SEMI_MAJOR_AXIS,
            perihelion.Quantity(1.0, DIMENSIONLESS),
            perihelion.SPEED_OF_LIGHT,
        )
