"""Tier 1's handedness presets run to the numbers their explainers give (A1.27): the wheel's
r × v and ω at 3 s, the helix and its mirror image's triple products, the same wheel bent to a
left-handed world, and the flat cross product at its start and at its landing."""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from physics.kinematics import helix
from simulation.observables import handedness
from simulation import presets
from simulation.scene import Scene


def run(key):
    preset = next(p for p in presets.ALL if p.key == key)
    scene = Scene()
    preset.build(scene)
    scene.run()
    return scene


def values(v):
    return [c.value for c in v.components]


def test_the_right_hand_wheels_axle_points_up_and_its_omega_is_two_radians_a_second():
    scene = run("RIGHT_HAND_WHEEL")
    turning = handedness.turning(scene, "Valve")
    assert values(turning["cross"]) == pytest.approx([0.0, 0.0, 0.5], abs=1e-3)
    assert values(turning["omega"]) == pytest.approx([0.0, 0.0, 2.0], abs=1e-3)
    assert turning["handedness"] == "right"


def test_a_helix_and_its_mirror_image_have_triple_products_of_4_8_and_minus_4_8():
    scene = run("MIRROR_HELIX")
    assert handedness.triad(scene, "Right helix")["triple"].value == pytest.approx(4.8, abs=1e-9)
    assert handedness.triad(scene, "Mirror helix")["triple"].value == pytest.approx(
        -4.8, abs=1e-9
    )
    right = scene.path_state("Right helix").r
    mirror = scene.path_state("Mirror helix").r
    assert values(right)[2] == pytest.approx(-values(mirror)[2], abs=1e-12)


def test_the_wheel_in_a_left_handed_world_turns_the_same_and_reads_minus_two():
    scene = run("LEFT_HANDED_WORLD")
    assert scene.bends() == {"A1.27": "left"}
    turning = handedness.turning(scene, "Valve")
    assert values(turning["omega"]) == pytest.approx([0.0, 0.0, -2.0], abs=1e-3)
    assert handedness.frame(scene)["sign"] == -1


def test_the_flat_cross_product_starts_at_thirty_and_lands_at_minus_seven_point_seven_two():
    preset = next(p for p in presets.ALL if p.key == "FLAT_CROSS_PRODUCT")
    scene = Scene()
    preset.build(scene)
    ball = scene.objects()[0]
    start = scene.reading(ball.id)
    assert scene.cross(start.x, start.v).value == pytest.approx(30.0, abs=1e-9)
    scene.run()
    landing = scene.reading(ball.id)
    assert scene.time.value == pytest.approx(1.604, abs=1e-3)  # the record's pull, 9.820223 m/s^2 (P12)
    assert scene.cross(landing.x, landing.v).value == pytest.approx(-7.72, abs=0.02)


def test_a_helix_climbing_along_z_refuses_the_switch_to_two_axes_and_keeps_its_three():
    scene = run("MIRROR_HELIX")  # A1.14: the helices' climb is a z of 0.6 m/s at the start
    with pytest.raises(ValueError, match="z = "):
        scene.set_axes(2)
    assert scene.axes == 3
    assert scene.prescribed_paths()["Right helix"].path.state(0.0 * SECOND).v.axes == 3


def test_a_helix_that_stays_in_its_plane_turns_to_two_axes_and_reads_two_components():
    scene = Scene()
    scene.set_axes(3)  # a scene of one axis holds no path (A1.25)
    flat = helix.helix(decimal("0.5", METRE), decimal("2", SECOND**-1), 0.0 * METRE_PER_SECOND)
    scene.add_path("Flat wheel", flat)
    scene.set_axes(2)  # every z of the path is exactly zero: the switch is made
    assert scene.axes == 2
    assert scene.path_state("Flat wheel", decimal("0.5", SECOND)).v.axes == 2
