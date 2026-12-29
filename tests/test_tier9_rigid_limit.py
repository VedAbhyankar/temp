"""Tier 9: the rigid body as the limit of an elastic one, its error proven for a bar (A9.14).

A 1 m mild steel bar (bar speed 5200 m/s) takes 192.31 us to pass a push; pushed at
1000 m/s^2 it keeps within (2/3) a tau^2 = 24.65 um of the rigid motion. A chain of masses
built as such a bar and pushed at one end keeps its far end still until the push arrives,
and stays inside the band. A body given a material carries its crossing time and the
blow's band in its contacts' records; one with none is rigid by assumption (A7.21).
"""

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.rotation import shapes
from physics.oscillation import rigid_limit
from mathematics.core.units_oscillation import STIFFNESS
from simulation.observables import readings
from simulation.mechanics.rigidity import RIGID, bar_speed
from simulation.scene import Scene


def test_a_metre_of_mild_steel_pushed_at_1000_stays_within_24_65_micrometres():
    tau = rigid_limit.crossing_time(decimal("1", METRE), bar_speed("mild steel"))
    assert abs(tau.value - 1.0 / 5200.0) <= tau.radius
    band = rigid_limit.steady_push_bound(decimal("1000", METRE_PER_SECOND_SQUARED), tau)
    assert abs(band.value - 24.65e-6) < 0.01e-6
    assert rigid_limit.rigid_within_step(tau, decimal("0.001", SECOND))
    assert not rigid_limit.rigid_within_step(tau, decimal("0.0001", SECOND))


def test_a_pushed_bar_of_masses_keeps_its_far_end_still_then_stays_in_the_band():
    count, length, mass = 10, decimal("1", METRE), decimal("1", KILOGRAM)
    speed = decimal("5200", METRE / SECOND)
    spacing = length * (1.0 / (count - 1))
    piece = mass * (1.0 / count)
    stiffness = piece * speed * speed / (spacing * spacing)  # k a = E A, m / a = rho A
    assert stiffness.dimension == STIFFNESS
    scene = Scene()
    scene.set_axes(2)
    scene.set_integrator("velocity verlet")
    scene.set_step_size(spacing / speed * 0.2)  # c dt / a = 0.2
    ids = scene.add_chain("Bar", count, Vector2(0.0 * METRE, 0.0 * METRE),
                          Vector2(length, 0.0 * METRE), piece, stiffness)  # fmt: skip
    scene.set_force(ids[0], "Push", Vector2(decimal("1000", NEWTON), 0.0 * NEWTON))
    far = scene.get_object(ids[-1])
    tau = length / speed
    scene.stop_at_time(tau * 0.5)
    scene.run()
    assert abs(far.particle.x[0].value - 1.0) < 1e-9  # the news has not arrived
    scene.stop_at_time(tau * 3.0)
    scene.run()
    t = scene.time.value
    rigid = 0.5 * 1000.0 * t * t
    band = rigid_limit.steady_push_bound(decimal("1000", METRE_PER_SECOND_SQUARED), tau).value
    for j, object_id in enumerate(ids):
        moved = scene.get_object(object_id).particle.x[0].value - j * spacing.value
        assert abs(moved - rigid) < band * 1.2  # the bar's band; a chain's proven bound is wider


def _ball_on_a_floor(material):
    """A 0.2 m ball 2 cm above a floor, falling at 1 m/s, in the Earth's pull."""
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.0002", SECOND))
    scene.set_planet("earth")
    scene.set_collisions("contact")
    floor = shapes.Box(decimal("4", METRE), decimal("1", METRE))
    scene.add_static_body("Floor", x=Vector2(0.0 * METRE, decimal("-0.5", METRE)), shape=floor)
    ball = scene.add_rigid_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("0.12", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal("-1", METRE_PER_SECOND)),
        mass=decimal("0.5", KILOGRAM),
        shape=shapes.Disc(decimal("0.1", METRE)),
    ).id
    if material is not None:
        scene.set_material(ball, material)
    scene.stop_at_time(decimal("0.03", SECOND))
    scene.run()
    return scene, ball


def test_a_ball_of_steel_records_its_crossing_and_one_with_no_material_is_flagged():
    scene, ball = _ball_on_a_floor(None)
    assert readings.rigidity(scene)[ball]["flag"] == RIGID
    assert scene.contacts()[0].crossings[ball] == RIGID
    scene, ball = _ball_on_a_floor("mild steel")
    crossing = scene.contacts()[0].crossings[ball]
    assert abs(crossing["crossing"].value - 0.2 / 5200.0) <= crossing["crossing"].radius
    assert crossing["rigid_within_step"]
    assert readings.rigidity(scene)[ball]["band"] is not None
