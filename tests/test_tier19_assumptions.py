"""Tier 19's assumption A19.1, checked on its line in engine/tier19_stars/structure.py.

A19.1: a self-gravitating ideal gas in hydrostatic equilibrium, polytropic with an index in [0, 3], whose radiation
pressure at the centre is below 1e-2 of the gas pressure there.
"""

import pytest

from engine.tier19_stars.structure import RADIATION_LIMIT, ball, uniform_ball
from engine.tier19_stars.units import SOLAR_MASS, SOLAR_RADIUS

MU = 0.6135  # the zero-age Sun's mean molecular weight (tests/test_tier19_stars.py)


def test_an_index_above_3_is_refused_by_a19_1():
    with pytest.raises(ValueError, match="A19.1"):
        ball(3.5, SOLAR_MASS, SOLAR_RADIUS, MU)
    with pytest.raises(ValueError, match="A19.1"):
        ball(-0.1, SOLAR_MASS, SOLAR_RADIUS, MU)


def test_a_radiation_share_above_the_bound_is_refused_by_a19_1():
    # The radiation share at the centre grows as M^2 for a uniform ball (T ~ M/R, P_c ~ M^2/R^4): a thousand Suns
    # are radiation-dominated at their centres, and the check refuses them.
    assert RADIATION_LIMIT == 1e-2
    with pytest.raises(ValueError, match="A19.1.*radiation"):
        uniform_ball(1e3 * SOLAR_MASS, SOLAR_RADIUS, MU)


def test_a19_1_admits_the_standard_model_and_the_polytropes():
    for n in (0.0, 1.0, 1.5, 3.0):
        model = ball(n, SOLAR_MASS, SOLAR_RADIUS, MU)
        assert 0.0 < model.radiation_fraction < RADIATION_LIMIT
    assert ball(3.0, SOLAR_MASS, SOLAR_RADIUS, MU).radiation_fraction < 1e-3
