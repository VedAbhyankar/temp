"""A planet's pull, the planet the scene's fixed background (A5.27): Newton's
G M / r^2 toward its centre, straight below the origin at depth R. There is no
uniform field in nature: the Earth's pull is 9.82022 m/s^2 at the ground and
falls as 1 / r^2, 2 h / R of itself for each height h, tilting toward the centre
by x / R a distance x along. Its variation over a region bounds what a closed
form with the pull at one place leaves out (A5.28)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, agrees, between, decimal
from engine.tier1_vectors.metric import EUCLIDEAN
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier1_vectors.vector import agrees as vectors_agree
from engine.tier5_gravitation.fields import PlanetField
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS

MS2 = METRE / (SECOND * SECOND)


def at(x, y):
    return Vector2(decimal(x, METRE), decimal(y, METRE))


def test_the_earths_pull_is_g_m_over_r_squared_toward_its_centre_and_falls_with_height():
    earth = PlanetField("earth", 2)
    ground = earth.field_at(at("0", "0"))
    # G M / R^2 = 3.986004418e14 / 6371008.8^2 = 9.820224 m/s^2, known to two parts in a billion
    assert abs(ground[1].value + 9.820224) < 1e-6 and ground[1].radius < 1.5e-7  # GM's 3 sigma
    assert ground[0].value == 0.0
    # 490 m up: G M / (R + h)^2, smaller by about 2 h / R = 1.5e-4 of itself
    up = earth.field_at(at("0", "490"))
    expected = EARTH_GM / ((EARTH_RADIUS + decimal("490", METRE)) ** 2)
    assert agrees(-up[1], expected) and abs(up[1].value + 9.818713) < 1e-6
    # 1 km along the ground it tilts toward the centre: g_x = -g x / R = -1.541392e-3 m/s^2
    along = earth.field_at(at("1000", "0"))
    assert abs(along[0].value + 1.541392e-3) < 1e-9
    # its potential, zero at the ground, is G M (r - R) / (r R): m g h to first order, 4811.5 J/kg
    assert abs(earth.potential_at(at("0", "490")).value - 4811.544) < 1e-2
    # the force law and -grad phi are one field in Euclidean space, and in three axes too
    law = PlanetField("earth", 2, "force").field_at(at("300", "40"))
    assert vectors_agree(law, earth.field_at(at("300", "40")))
    solid = PlanetField("earth", 3).field_at(Vector3(*(decimal(c, METRE) for c in ("0", "0", "0"))))
    assert abs(solid[1].value + 9.820224) < 1e-6 and solid[2].value == 0.0
    with pytest.raises(ValueError):
        PlanetField("pluto", 2)


def test_the_pulls_variation_over_a_region_bounds_how_far_it_strays_from_one_place():
    earth = PlanetField("earth", 2)
    # over 20 m of height the pull changes by 2 g h / R = 6.17e-5 m/s^2: the bound holds it
    region = Vector2(between(decimal("0", METRE), decimal("0", METRE)),
                     between(decimal("0", METRE), decimal("20", METRE)))  # fmt: skip
    varied = earth.variation(region, at("0", "20"), EUCLIDEAN)
    true = earth.field_at(at("0", "0"))[1] - earth.field_at(at("0", "20"))[1]
    assert varied[1].upper >= abs(true.value) and varied[1].upper < 5 * abs(true.value)
    # a step's few millimetres: a variation hundreds of times smaller
    step = Vector2(between(decimal("0", METRE), decimal("0.003", METRE)),
                   between(decimal("19.99", METRE), decimal("20", METRE)))  # fmt: skip
    assert earth.variation(step, at("0", "20"), EUCLIDEAN)[1].upper < 2e-7
