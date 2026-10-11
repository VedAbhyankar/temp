"""Tier 5, re-opening 15: a body's pull given by its G M (A5.27).

The Sun's G M is measured to a part in 10^10 (IERS 2010), G to 22 parts per million. A Sun
given as a mass G M / G pulls with G times that mass, and G's range enters twice, once in G
and once in the mass, though only G M acts on the motion. A body given by its G M pulls with
it, and the World seeds that G M, not G and the mass apart.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, G, SUN_GM
from simulation.scene import Scene

AU = decimal("149597870700", METRE)


def _sun_and_earth(scene, by_gm):
    scene.set_axes(2)
    scene.set_step_size(decimal("3600", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
    speed = tides.orbital_speed(SUN_GM + EARTH_GM, AU)
    if by_gm:
        sun = scene.add_body("Sun", x=Vector2(zero, zero), v=Vector2(still, still), gm=SUN_GM)
        earth = scene.add_body("Earth", x=Vector2(AU, zero), v=Vector2(still, speed), gm=EARTH_GM)
    else:
        sun = scene.add_body("Sun", x=Vector2(zero, zero), v=Vector2(still, still), mass=SUN_GM / G)
        earth = scene.add_body(
            "Earth", x=Vector2(AU, zero), v=Vector2(still, speed), mass=EARTH_GM / G
        )
    return sun, earth


def test_a_body_given_by_its_g_m_pulls_with_it_and_the_world_seeds_g_m_not_g():
    scene = Scene()
    _sun_and_earth(scene, by_gm=True)
    seeded = [id(q) for q in scene.world().seeded()]
    assert id(SUN_GM) in seeded and id(EARTH_GM) in seeded
    assert id(G) not in seeded  # A5.27: no pull here is G times a mass


def test_the_range_on_a_day_of_the_earths_orbit_is_g_ms_and_the_steps_not_gs():
    ranges = {}
    for by_gm in (False, True):
        scene = Scene()
        _, earth = _sun_and_earth(scene, by_gm)
        for _ in range(24):
            scene.step()
        ranges[by_gm] = scene.reading(earth.id).x[0].radius  # along the line to the Sun
    # G's 67 parts per million, twice, on the day's fall of 2.2e7 m toward the Sun: 2986 m
    assert ranges[False] > 2.9e3
    # G M's 2.3 parts in 10^10 on the same fall, and Verlet's error at an hour's step: 0.95 m
    assert ranges[True] < 1.0
