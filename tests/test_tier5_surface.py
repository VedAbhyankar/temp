"""Tier 5 - where the uniform field comes from: Newton's potential near a planet's
surface, to first order in the height.

phi(R + h) = -G M / (R + h) = -G M / R + g h - g h^2 / R + g h^3 / R^2 - ..., with
g = G M / R^2. For the Earth, 5.972e24 kg and 6371 km, g = 9.819973 m/s^2: the
9.8 the presets type is the standard 9.80665 rounded, which folds in the Earth's
spin and its flattening. A 1 kg ball 490 m up has m (phi(R + h) - phi(R)) =
4811.4169 J and m g h = 4811.7870 J: 0.3701 J apart, the series' remainder
-g h^2 / (R + h). Each carries G's 22 parts per million, 0.108 J, and the two
disagree; the remainder's bound, g h^2 / R = 0.37008 J, declared in m g h's range,
makes them agree. A uniform field built for the heights from 0 to 490 m has g's
range widened to hold G M / (R + h)^2 at every one of them, 9.819218 ± 0.000976
m/s^2, and its closed form holds the Newtonian ball: sqrt(2 H / g) gives a landing
at 9.990209 ± 0.000993 s, and Newton's ball lands at 9.990465 s.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    sqrt,
)
from engine.tier1_vectors.metric import EUCLIDEAN
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier3_energy.units import JOULE
from engine.tier5_gravitation import fields, gravity
from engine.tier5_gravitation.units import EARTH_GM, G
from registry_checks import missing_tests, uncited_enforcers

MS2 = METRE_PER_SECOND_SQUARED
EARTH_MASS, EARTH_RADIUS = decimal("5.972e24", KILOGRAM), decimal("6371000", METRE)
HEIGHT, BALL = decimal("490", METRE), decimal("1", KILOGRAM)


def test_g_at_the_earths_surface_is_g_m_over_r_squared_9_820_above_the_standard_9_80665():
    g = gravity.surface_gravity(EARTH_MASS, EARTH_RADIUS)
    assert (
        g.dimension == MS2 and abs(g.value - 9.819973) < 1e-6 and g.radius < 6.7e-4
    )  # G's 3 sigma
    # the standard value is a convention near the fall measured at sea level at 45 degrees,
    # less than G M / R^2 by the Earth's spin and flattening; the presets type it rounded
    assert not agrees(g, decimal("9.80665", MS2)) and not agrees(g, decimal("9.8", MS2))


def test_the_uniform_potential_is_newtons_to_first_order_its_remainder_at_most_g_h2_over_r():
    newton = BALL * gravity.potential_rise(EARTH_MASS, EARTH_RADIUS, EARTH_RADIUS + HEIGHT)
    g = gravity.surface_gravity(EARTH_MASS, EARTH_RADIUS)
    bare = BALL * g * HEIGHT  # m g h, the first-order term alone
    assert newton.dimension == JOULE and abs(newton.value - 4811.41693) < 1e-4
    assert abs(bare.value - 4811.78698) < 1e-4 and abs((bare - newton).value - 0.37005) < 1e-4
    # each carries G's 3 sigma, 67 ppm, 0.324 J, counted twice: G x M cannot resolve 0.370 J
    assert 0.3 < newton.radius < 0.33 and 0.3 < bare.radius < 0.33 and agrees(bare, newton)
    # the Earth's G M, measured from satellites' orbits to 6 parts in a billion at 3 sigma, can
    r, top = EARTH_RADIUS, EARTH_RADIUS + HEIGHT
    newton_gm = BALL * EARTH_GM * HEIGHT / (r * top)  # G M h / (R (R + h)), written once
    bare_gm = BALL * (EARTH_GM / (r * r)) * HEIGHT
    assert newton_gm.radius < 1e-4 and bare_gm.radius < 1e-4 and not agrees(bare_gm, newton_gm)
    assert abs((bare_gm - newton_gm).value - 0.37005) < 1e-3
    bound = gravity.surface_truncation(EARTH_MASS, EARTH_RADIUS, HEIGHT)
    assert abs(bound.value - 0.370079) < 1e-6  # g h^2 / R, in J/kg
    assert agrees(bare.widened_by(BALL * bound), newton)
    # the remainder itself is -g h^2 / (R + h), within [-g h^2 / R, 0]
    remainder = newton - bare
    assert agrees(remainder, -(BALL * g * HEIGHT * HEIGHT) / (EARTH_RADIUS + HEIGHT))
    # two potentials worked apart each carry G's share of 6.26e7 J/kg: their difference
    # cannot resolve a joule, which is why the rise is written with G once
    earth = fields.Gravitation()
    centre = Vector2(0.0 * METRE, 0.0 * METRE)

    def phi(height):
        place = Vector2(0.0 * METRE, EARTH_RADIUS + height)
        return earth.potential_at(place, [EARTH_MASS], [centre], EUCLIDEAN)

    apart = BALL * (phi(HEIGHT) - phi(0.0 * METRE))
    assert agrees(apart, newton) and apart.radius > 2000.0


def test_a_uniform_field_built_from_the_earth_holds_newtons_pull_and_fall_up_to_its_height():
    g = gravity.surface_field(EARTH_MASS, EARTH_RADIUS, HEIGHT)
    assert abs(g.value - 9.819218) < 1e-6 and abs(g.radius - 0.001417) < 1e-6  # G's 3 sigma
    for h in ("0", "100", "245", "490"):
        r = EARTH_RADIUS + decimal(h, METRE)
        pull = G * EARTH_MASS / (r * r)
        assert g.lower <= pull.lower and pull.upper <= g.upper
    newton = BALL * gravity.potential_rise(EARTH_MASS, EARTH_RADIUS, EARTH_RADIUS + HEIGHT)
    assert agrees(BALL * g * HEIGHT, newton)
    # the closed form's landing, sqrt(2 H / g), holds the radial fall's: from r0 = R + H,
    # t = sqrt(r0^3 / 2 G M) [sqrt(x (1 - x)) + arcsin sqrt(1 - x)], x = R / r0
    landing = sqrt(2.0 * HEIGHT / g)
    assert landing.dimension == SECOND
    # the radius is the sqrt's proven end from the stored ends (db97b569, F12): 7.21e-4 s, half the old 1.442e-3 s,
    # and the radial fall 9.990465 s lies inside it
    assert abs(landing.value - 9.990209) < 1e-6 and abs(landing.radius - 0.000721) < 1e-6
    gm, r0 = G.value * EARTH_MASS.value, 6371490.0
    x, rest = 6371000.0 / r0, 490.0 / r0
    radial = math.sqrt(r0**3 / (2.0 * gm)) * (math.sqrt(x * rest) + math.asin(math.sqrt(rest)))
    assert abs(radial - 9.990465) < 1e-6 and landing.lower + 1e-6 < radial < landing.upper - 1e-6
    for wrong in ("-1", "6371000"):  # the series holds from the surface up to below R
        with pytest.raises(ValueError):
            gravity.surface_field(EARTH_MASS, EARTH_RADIUS, decimal(wrong, METRE))


def test_every_surface_assumption_names_code_that_cites_it():
    from engine.tier5_gravitation.assumptions import ASSUMPTIONS

    [entry] = [a for a in ASSUMPTIONS if a.id == "A5.21"]
    assert uncited_enforcers([entry]) == [] and missing_tests([entry]) == []
