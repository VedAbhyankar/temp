"""The trigger to leave 15a's Scene, in 15a's vocabulary (audit 15a, D7 and D9).

Two clocks held in a relativistic scene on the Earth, one at the surface and one 22.5 m above, must tick at the
weak-field rates of Tier 15a, a shift of (Φ_top - Φ_bottom)/c^2 per unit time; the Scene's clocks were Tier 13b's,
exactly 1 s after 1 s. A massive body in the same relativistic scene, dropped from rest 10 m above the surface,
must fall with the planet's pull, not hang or fall at a rate fixed by its speed alone, and its calculator must agree
with the Scene's step within the ranges the Scene declares.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier15a_clocks_in_gravity import clocks, metric
from simulation.scene import Scene

HARVARD_TOWER = decimal("22.5", METRE)
AT_REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
NO_ACCELERATION = Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED)


def _id(scene, name):
    return next(o.id for o in scene.objects() if o.name == name)


def _relativistic_earth(step=decimal("0.1", SECOND)):
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(step)
    scene.set_relativity(True)
    scene.set_planet("earth")
    return scene


def test_held_clocks_in_a_relativistic_scene_differ_by_the_weak_field_shift():
    """A15a.1, A15a.3, A15a.5: the scene's clocks tick at Tier 15a's rates, so after 1 s the top clock has counted
    the weak field's shift (Φ_top - Φ_bottom)/c^2 more than the bottom one, within the rate's first-order bound."""
    scene = _relativistic_earth()
    scene.add_object("Bottom clock", Vector2(0.0 * METRE, 0.0 * METRE), AT_REST, NO_ACCELERATION)
    scene.add_object("Top clock", Vector2(0.0 * METRE, HARVARD_TOWER), AT_REST, NO_ACCELERATION)
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    bottom, top = _id(scene, "Bottom clock"), _id(scene, "Top clock")
    phi_bottom = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    phi_top = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS + HARVARD_TOWER)
    expected = clocks.clock_rate_shift(phi_bottom, phi_top).value  # per second, times the 1 s run
    counted = scene.gravity_proper_time(top).value - scene.gravity_proper_time(bottom).value
    assert abs(counted - expected) < 1e-18  # the Scene's clocks, read as their difference, within 1e-18 s


def test_a_massive_body_falls_with_the_planets_pull_in_a_relativistic_scene():
    """A5.27, A13.16 as 15a re-opens it: a body with a mass, dropped 10 m above the surface, is pulled by the
    Earth's G M / r^2; after 1 s its speed is g, to within the pull's variation over the run, and the scene's
    validation of its calculator passes (the run completes)."""
    scene = _relativistic_earth()
    scene.add_body("Ball", Vector2(0.0 * METRE, decimal("10", METRE)), AT_REST, mass=decimal("1", KILOGRAM))
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()  # raises ValidationError if the calculator and the step disagree beyond their ranges
    g_mean = (EARTH_GM / (EARTH_RADIUS + decimal("10", METRE)) ** 2).value
    ball = scene.get_object(_id(scene, "Ball"))
    assert abs(-ball.particle.v[1].value - g_mean) < 1e-3  # m/s, after 1 s
