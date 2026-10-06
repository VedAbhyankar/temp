"""The simulation at Tier 6: rigid bodies that turn, by torques, checked.

A wheel of 4 kg and radius 0.5 m, I = 0.5 kg m^2, driven by a 5 N m motor for 2 s
turns at 20 rad/s, through 20 rad: under forward Euler its angle carries the
declared 0.1 rad it may lag by; under velocity Verlet it is exact. Every step is
checked against the turning's own calculator, and a reset brings back the start.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from engine.tier6_rotation.units import NEWTON_METRE
from registry_checks import missing_tests, uncited_enforcers
from simulation import readings
from simulation.assumptions import TIER6_ASSUMPTIONS
from simulation.scene import Scene


def wheel_scene(method=None):
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    if method:
        scene.set_integrator(method)
    zero = Vector2(0.0 * METRE, 0.0 * METRE)
    wheel = scene.add_rigid_body("Wheel", zero, Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                                 decimal("4", KILOGRAM), shapes.Disc(decimal("0.5", METRE)))  # fmt: skip
    scene.set_torque(wheel.id, "motor", decimal("5", NEWTON_METRE))
    scene.stop_at_time(decimal("2", SECOND))
    return scene, wheel


def test_a_wheel_turned_by_a_motor_is_checked_every_step_and_reset_to_its_start():
    scene, wheel = wheel_scene()
    assert scene.run()  # every step checked against the turning calculator
    now = scene.turning_of(wheel.id)
    assert abs(now["omega"].value - 20.0) < 1e-9 and abs(now["orientation"].value - 19.9) < 1e-9
    assert abs(now["orientation"].radius - 0.1) < 1e-9  # 1/2 alpha t dt, declared
    scene.reset()
    assert scene.turning_of(wheel.id)["omega"].value == 0.0
    assert list(scene.torques(wheel.id)) == ["motor"]


def test_under_velocity_verlet_the_turning_is_exact_under_a_constant_torque():
    scene, wheel = wheel_scene("velocity verlet")
    assert scene.run()
    angle = scene.turning_of(wheel.id)["orientation"]
    assert abs(angle.value - 20.0) < 1e-9 and angle.radius < 1e-9


def test_a_snapshot_reads_a_rigid_bodys_turning():
    scene, wheel = wheel_scene()
    scene.run()
    body = readings.snapshot(scene)["objects"][0]
    turning = body["turning"]
    assert turning["shape"] == "a disc of radius 0.5 m"
    assert turning["inertia"]["value"] == 0.5 and turning["agrees"] is True
    assert abs(turning["angular_momentum"]["value"] - 10.0) < 1e-9


def test_every_tier_6_simulation_assumption_names_code_that_cites_it_and_a_test_that_exists():
    assert [a.id for a in TIER6_ASSUMPTIONS] == ["A6.9", "A6.10", "A6.11", "A6.12"]
    assert uncited_enforcers(TIER6_ASSUMPTIONS) == []
    assert missing_tests(TIER6_ASSUMPTIONS) == []
