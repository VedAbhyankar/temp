"""The handedness of the frames is a scene choice (A1.27): our frames are right-handed, a bend
makes them left-handed, and every cross product the scene reads changes sign with it. A wheel's
turning points down its axle, a helix and its mirror image have opposite triple products, and an
orbit's angular momentum flips while its eccentricity does not. A bend is refused where the
engine itself takes the right-handed product.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    decimal,
)
from engine.tier1_vectors import helix
from engine.tier1_vectors.handedness import reflect
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier11a_charge.units import AMPERE_METRE_SQUARED, COULOMB
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier6_rotation import shapes
from simulation import handedness, readings
from simulation.scene import Scene


def values(v):
    return [c.value for c in v.components]


def unit(axis):
    parts = [Quantity(0.0), Quantity(0.0), Quantity(0.0)]
    parts[axis] = Quantity(1.0)
    return Vector3(*parts)


X, Y, Z = unit(0), unit(1), unit(2)
MOMENT = decimal("1", AMPERE_METRE_SQUARED)  # a magnet of 1 A m²


def wheel(hand=None, climb="0"):
    """A valve on a 0.5 m wheel about the origin, turning at 2 rad/s counterclockwise seen from
    +z, climbing at `climb` m/s: a circle in the plane z = 0 when climb is zero (A1.20)."""
    scene = Scene(axes=3)
    if hand is not None:
        scene.bend("A1.27", hand)
    path = helix.helix(
        decimal("0.5", METRE), Quantity(2.0, SECOND**-1), decimal(climb, METRE_PER_SECOND)
    )
    scene.add_path("Valve", path, pole=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE))
    return scene


def test_the_frame_is_right_handed_and_a_bend_makes_it_left_handed():
    scene = Scene(axes=3)
    assert scene.handedness == 1 and scene.frame_handedness()["handedness"] == "right"
    assert scene.frame_handedness()["triple"].value == 1.0
    assert values(scene.cross(X, Y)) == [0.0, 0.0, 1.0]
    scene.bend("A1.27", "left")
    assert scene.bends() == {"A1.27": "left"}
    assert scene.frame_handedness()["handedness"] == "left"
    assert scene.frame_handedness()["triple"].value == -1.0
    assert values(scene.cross(X, Y)) == [0.0, 0.0, -1.0]
    scene.unbend("A1.27")
    assert "A1.27" not in scene.bends() and scene.handedness == 1
    with pytest.raises(ValueError, match="A1.27"):
        scene.bend("A1.27", "clockwise")


def test_a_wheels_turning_points_down_its_axle_and_a_bend_flips_it():
    right = handedness.turning(wheel(), "Valve")
    assert values(right["r"]) == pytest.approx([0.5, 0.0, 0.0])
    assert values(right["v"]) == pytest.approx([0.0, 1.0, 0.0])
    assert values(right["cross"]) == pytest.approx([0.0, 0.0, 0.5], abs=1e-9)
    assert values(right["omega"]) == pytest.approx([0.0, 0.0, 2.0], abs=1e-9)
    assert right["handedness"] == "right"
    left = handedness.turning(wheel("left"), "Valve")
    assert values(left["omega"]) == pytest.approx([0.0, 0.0, -2.0], abs=1e-9)
    assert left["handedness"] == "left"


def test_a_helix_and_its_mirror_image_have_opposite_triads():
    right = wheel(climb="0.6")
    mirror = wheel(climb="-0.6")
    assert handedness.triad(right, "Valve")["triple"].value == pytest.approx(4.8, abs=1e-9)
    assert handedness.triad(mirror, "Valve")["triple"].value == pytest.approx(-4.8, abs=1e-9)
    # a right-handed helix bent to a left-handed world reads as its mirror image does
    bent = wheel("left", climb="0.6")
    assert handedness.triad(bent, "Valve")["triple"].value == pytest.approx(-4.8, abs=1e-9)
    # the mirror image is the helix reflected through the plane z = 0 (A1.27)
    for seconds in ("0.4", "1.3"):
        t = decimal(seconds, SECOND)
        assert values(reflect(right.path_state("Valve", t).r, Z)) == pytest.approx(
            values(mirror.path_state("Valve", t).r), abs=1e-12
        )


def test_an_orbits_eccentricity_holds_and_its_angular_momentum_flips():
    def orbit(hand=None):
        scene = Scene(axes=2)
        if hand is not None:
            scene.bend("A1.27", hand)
        scene.set_gravitation(True)
        scene.add_body(
            "Heavy", x=Vector2(0.0 * METRE, 0.0 * METRE),
            v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
            mass=decimal("1e10", KILOGRAM),
        )  # fmt: skip
        walker = scene.add_body(
            "Walker", x=Vector2(decimal("1", METRE), 0.0 * METRE),
            v=Vector2(decimal("0.6", METRE_PER_SECOND), decimal("0.8", METRE_PER_SECOND)),
            mass=decimal("1", KILOGRAM),
        )  # fmt: skip
        return readings.orbit(scene, walker.id)

    ours, bent = orbit(), orbit("left")
    e_ours = [c["value"] for c in ours["e_vector"]["components"]]
    e_bent = [c["value"] for c in bent["e_vector"]["components"]]
    assert e_ours == pytest.approx(e_bent, rel=1e-12)
    assert ours["e"]["value"] == pytest.approx(bent["e"]["value"], rel=1e-12)
    assert bent["h"]["value"] == pytest.approx(-ours["h"]["value"], rel=1e-12)
    assert ours["h"]["value"] != 0.0


def test_a_bend_is_refused_where_the_engine_takes_the_right_handed_product():
    scene = Scene(axes=2)
    scene.add_static_body(
        "Floor", x=Vector2(0.0 * METRE, decimal("-5", METRE)),
        shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    )  # fmt: skip
    with pytest.raises(ValueError, match="A1.27"):
        scene.bend("A1.27", "left")
    assert "A1.27" not in scene.bends()
    charged = Scene(axes=2)
    body = charged.add_body(
        "Ion", x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )  # fmt: skip
    charged.set_charge(body.id, decimal("1e-6", COULOMB))
    with pytest.raises(ValueError, match="A1.27"):
        charged.bend("A1.27", "left")


def test_a_wheels_omega_is_in_inverse_seconds_its_r_squared_taken_out_of_the_cross_product():
    from simulation import presets

    preset = next(p for p in presets.ALL if p.key == "RIGHT_HAND_WHEEL")
    scene = Scene()
    preset.build(scene)
    scene.run()
    turning = handedness.turning(scene, "Valve")
    assert values(turning["omega"])[2] == pytest.approx(2.0, abs=1e-3)  # 0.5 m²/s over 0.25 m²
    assert str(turning["omega"].dimension) == "1/s"  # not m²/s: the cross product over r²
    assert str(turning["cross"].dimension) == "m^2/s"


def test_reading_the_grids_of_an_empty_scene_does_not_refuse_the_bend():
    # the sandbox's Fields page reads the grids on every refresh, which makes an empty FieldSpace
    scene = Scene()
    scene.set_axes(3)
    readings.grid_names(scene)
    scene.bend("A1.27", "left")
    assert scene.handedness == -1


def test_a_bent_scene_refuses_the_parts_the_bend_does_not_reach():
    scene = Scene(axes=2)
    scene.bend("A1.27", "left")
    with pytest.raises(ValueError, match="A1.27"):
        scene.add_static_body(
            "Floor", x=Vector2(0.0 * METRE, decimal("-5", METRE)),
            shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
        )  # fmt: skip
    body = scene.add_body(
        "Ion", x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )  # fmt: skip
    with pytest.raises(ValueError, match="A1.27"):
        scene.set_charge(body.id, decimal("1e-6", COULOMB))
    with pytest.raises(ValueError, match="A1.27"):
        scene.add_magnet("Magnet", Vector2(decimal("1", METRE), 0.0 * METRE), MOMENT)
    assert scene.charges() == {} and not scene._charges.magnetic


def test_a_magnet_refuses_the_bend():
    scene = Scene(axes=2)
    scene.add_magnet("Magnet", Vector2(decimal("1", METRE), 0.0 * METRE), MOMENT)
    with pytest.raises(ValueError, match="Magnet"):
        scene.bend("A1.27", "left")


def test_the_systems_angular_momentum_flips_in_a_left_handed_plane():
    def ball(hand=None):
        scene = Scene(axes=2)
        if hand is not None:
            scene.bend("A1.27", hand)
        scene.add_body(
            "Ball", x=Vector2(decimal("4", METRE), decimal("3", METRE)),
            v=Vector2(decimal("-2", METRE_PER_SECOND), decimal("6", METRE_PER_SECOND)),
            mass=decimal("1", KILOGRAM),
        )  # fmt: skip
        return readings.system(scene)["angular_momentum"]["value"]

    assert ball() == pytest.approx(30.0, rel=1e-12)  # 4 × 6 − 3 × (−2), in kg m²/s
    assert ball("left") == pytest.approx(-30.0, rel=1e-12)


def test_a_wheel_in_a_plane_draws_its_omega_along_z():
    from engine.tier1_vectors import curvilinear

    scene = Scene(axes=2)
    centre = Vector2(0.0 * METRE, 0.0 * METRE)
    rate = Quantity(2.0, SECOND**-1)
    stone = curvilinear.circle(centre, decimal("0.5", METRE), Quantity(0.0), rate)
    scene.add_path("Stone", stone, pole=centre)
    found = handedness.snapshot(scene, readings.figure)["vectors"][0]["vector"]
    assert [c["value"] for c in found["components"]] == pytest.approx([0.0, 0.0, 2.0])



def test_a_four_axis_scene_with_bodies_has_no_frame_or_cross_product_to_read():
    # A1.27: a cross product exists in three axes; in four the bivector stands in for it and no
    # bivector is read here yet, so the snapshot leaves r × v out (the regression of 25adbd92).
    from engine.tier1_vectors.vector import Vector

    scene = Scene(axes=2)
    scene.bend("A1.14", 4)
    scene.set_axes(4)
    m, s = decimal("0", METRE), decimal("0", METRE_PER_SECOND)
    scene.add_body(
        "Ball", x=Vector(decimal("1", METRE), m, m, m), v=Vector(s, decimal("0.5", METRE_PER_SECOND), s, s),
        mass=decimal("1", KILOGRAM),
    )  # fmt: skip
    assert handedness.snapshot(scene, readings.figure) is None
    assert readings.snapshot(scene)["handedness"] is None
