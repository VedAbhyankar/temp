"""Tier 1's handedness presets (A1.27): a wheel's turning down its axle, a right-handed helix
beside its mirror image, the same wheel in a left-handed world, and a flat motion whose
r × v is a scalar and, drawn out of the plane, a vector. Each build function calls the Scene's
public methods and nothing else, written out in full so its explainer can show the very same
code.
"""

from mathematics.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from physics.kinematics import helix
from mathematics.vector import Y_HAT2, Vector, Vector2, Vector3
from simulation.presets.preset import Preset
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error

ZERO = 0.0 * METRE


def right_hand_wheel(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    hub = Vector3(ZERO, ZERO, ZERO)
    valve = helix.helix(decimal("0.5", METRE), decimal("2", SECOND**-1), 0.0 * METRE_PER_SECOND)
    scene.add_path("Valve", valve, pole=hub)
    scene.stop_at_time(decimal("3", SECOND))


def mirror_helix(scene):
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    radius, rate = decimal("0.5", METRE), decimal("2", SECOND**-1)
    right = helix.helix(radius, rate, decimal("0.6", METRE_PER_SECOND))
    mirror = helix.helix(radius, rate, decimal("-0.6", METRE_PER_SECOND))
    scene.add_path("Right helix", right, pole=Vector3(ZERO, ZERO, ZERO))
    scene.add_path("Mirror helix", mirror, pole=Vector3(ZERO, ZERO, ZERO))
    scene.stop_at_time(decimal("3", SECOND))


def left_handed_world(scene):
    scene.bend("A1.27", "left")  # A1.27: every cross product reversed, before the run
    scene.set_axes(3)
    scene.set_step_size(decimal("0.001", SECOND))
    hub = Vector3(ZERO, ZERO, ZERO)
    valve = helix.helix(decimal("0.5", METRE), decimal("2", SECOND**-1), 0.0 * METRE_PER_SECOND)
    scene.add_path("Valve", valve, pole=hub)
    scene.stop_at_time(decimal("3", SECOND))


def flat_cross_product(scene):
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", SECOND))
    pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds (the top of the flight, its reach), rounded up (A0.14)
    scene.carry_model_error(
        "the uniform field over the flight",
        uniform_field_model_error(decimal("4.84", METRE), "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        "the field's turning over the flight",
        turning_model_error(decimal("3.21", METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
    ball = scene.add_object(
        "Ball",
        x=Vector2(decimal("4", METRE), decimal("3", METRE)),
        v=Vector2(decimal("-2", METRE_PER_SECOND), decimal("6", METRE_PER_SECOND)),
        a=pull * Y_HAT2,
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))


def _preset(key, name, description, build, *, focus, view, strobe, shows, no_evidence=None):
    return Preset(key, name, description, build, focus=focus, view=view,
                  strobe=decimal(strobe, SECOND), tier=1, shows=shows,
                  no_evidence=no_evidence)  # fmt: skip


TIER1_HANDEDNESS_PRESETS = [
    _preset("RIGHT_HAND_WHEEL", "The right-hand rule on a wheel",
            "A valve on a 0.5 m wheel turning at 2 rad/s counterclockwise seen from +z: its "
            "r × v is 0.5 m²/s along the axle, and ω = r × v / r² is 2 rad/s along +z.",
            right_hand_wheel, focus="Valve", view="solid", strobe="0.25",
            shows=("position", "velocity", "handedness"), no_evidence="a method case of vector algebra on the scenario's own numbers: no measured motion is modelled"),
    _preset("MIRROR_HELIX", "A helix and its mirror image",
            "A right-handed helix of radius 0.5 m climbing at 0.6 m/s, and its mirror image "
            "climbing down: the triple product of each triad is +4.8 m³/s⁶ and −4.8 m³/s⁶.",
            mirror_helix, focus="Right helix", view="solid", strobe="0.25",
            shows=("position", "velocity", "handedness"), no_evidence="a method case of vector algebra on the scenario's own numbers: no measured motion is modelled"),
    _preset("LEFT_HANDED_WORLD", "The same wheel in a left-handed world",
            "The wheel of the right-hand rule with A1.27 bent to a left-handed world: the same "
            "motion, its r × v and ω of −0.5 m²/s and −2 rad/s along the axle.",
            left_handed_world, focus="Valve", view="solid", strobe="0.25",
            shows=("position", "velocity", "handedness"), no_evidence="a method case of vector algebra on the scenario's own numbers: no measured motion is modelled"),
    _preset("FLAT_CROSS_PRODUCT", "The cross product in a plane",
            "A ball at (4, 3) m with v = (−2, 6) m/s: r × v = x v_y − y v_x = 30 m²/s, a "
            "scalar in the plane, and the vector (0, 0, 30) drawn out of it.",
            flat_cross_product, focus="Ball", view="plane", strobe="0.1",
            shows=("position", "velocity", "handedness"), no_evidence="a method case of vector algebra on the scenario's own numbers: no measured motion is modelled"),
]
