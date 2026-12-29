"""Tier 4's thought experiments: momentum tested, bent and set against a measurement.

A 1 kg ball falls 10 m onto an Earth that is a body of the scene and gains 14.02 kg m/s
downward while the Earth gains as much upward at 2.348e-24 m/s; in a pull fixed in space
the same fall keeps no momentum. Two balls into a flat cradle send two balls out at the
speed they came. A ping-pong ball on a basketball leaves at 13.2 m/s from a 1 m drop. A
100 kg astronaut throws a 2 kg wrench at 10 m/s and drifts 20 m home in 100.1 s. Baron
Munchhausen heaves his horse up and their centre of mass falls as the stone beside them.
Newton's three pendulum cases keep momentum, and Descartes's rules miss Newton's
measurement by 83.1 and 55.4 standard uncertainties. Each explainer's code builds the very
same scene, and its Try lines are run here.
"""

import ast
import functools
import inspect
import re

import pytest

from mathematics.core import quantity
from mathematics.core.quantity import DIMENSIONLESS, decimal
from mathematics.geometry import vector
from mathematics.geometry.vector import Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.rotation import shapes
from simulation import presets, run_cache
from simulation.observables import readings
from simulation.presets.tier4_thought import TIER4_THOUGHT_PRESETS
from simulation.scene import Scene

from range_checks import assert_zero_within

THOUGHT = list(TIER4_THOUGHT_PRESETS)
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def run(scene):
    assert scene.run(), "the scene never reached its stop"
    return scene


@functools.cache
def ran(key):
    """The preset run to its stop, shared by the tests that only read it."""
    return run_cache.run_preset(presets.find_preset(key))


def named(scene):
    return {body.name: body for body in scene.objects()}


def velocity(scene, name, axis):
    return scene.reading(named(scene)[name].id).v[axis]


def place(scene, name, axis):
    return scene.reading(named(scene)[name].id).x[axis]


def law(scene, which):
    [row] = [row for row in readings.laws(scene) if row["law"] == which]
    return row


def test_the_earth_recoils_with_the_momentum_the_ball_gains():
    scene = ran("THE_EARTH_RECOILS")
    ball, earth = velocity(scene, "Ball", 1), velocity(scene, "Earth", 1)
    assert abs(ball.value + 14.0233) < 1e-3 and ball.radius < 1e-3
    assert abs(earth.value - 2.3481e-24) < 1e-28
    momentum = readings.system(scene)["momentum"]["components"][1]
    assert abs(momentum["value"]) <= momentum["radius"] < 0.002
    assert law(scene, "momentum")["verdict"] == "kept"


def test_try_in_a_pull_fixed_in_space_the_falling_ball_keeps_no_momentum():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(decimal("0.001", quantity.SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_planet("earth")
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * quantity.METRE, decimal("10", quantity.METRE)),
        v=Vector2(0.0 * quantity.METRE_PER_SECOND, 0.0 * quantity.METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * quantity.METRE, axis=1))
    run(scene)
    assert abs(velocity(scene, "Ball", 1).value + 14.02) < 0.01
    momentum = law(scene, "momentum")
    assert momentum["verdict"] == "changes, as the environment allows"
    assert momentum["reason"] == "the planet's pull pulls from outside the bodies"


def test_two_balls_in_send_two_balls_out_at_the_speed_they_came():
    scene = ran("CRADLE_TWO_IN_TWO_OUT")
    for name, speed in (("Ball 1", 0), ("Ball 2", 0), ("Ball 3", 0), ("Ball 4", 1), ("Ball 5", 1)):
        v = velocity(scene, name, 0)
        assert abs(v.value - speed) < 1e-10 and v.radius < 1e-10, name
    assert all(row["validated"] for row in readings.event_rows(scene))


def test_try_one_ball_in_sends_one_ball_out():
    scene = presets.load(presets.find_preset("CRADLE_TWO_IN_TWO_OUT"))
    second = named(scene)["Ball 2"]
    scene.set_velocity(second.id, Vector2(0.0 * quantity.METRE_PER_SECOND, 0.0 * quantity.METRE_PER_SECOND))
    run(scene)
    assert abs(velocity(scene, "Ball 5", 0).value - 1) < 1e-10
    for name in ("Ball 1", "Ball 2", "Ball 3", "Ball 4"):
        # the ball that goes out leaves at 1 m/s, the speed the problem sets
        assert_zero_within(velocity(scene, name, 0).value, 1e-10, 1.0, 1e-6)


@pytest.mark.slow  # the 0.1 ms run takes about 70 s, so the run is not one of the fast tests
def test_the_ping_pong_ball_leaves_at_nearly_three_times_the_speed_of_the_fall():
    scene = ran("STACKED_BALL_DROP")
    rows = readings.collision_rows(scene)
    [second] = [row for row in rows if row["bodies"] == ["Basketball", "Ping-pong ball"]]
    leaving = second["velocities_after"][1]["components"][1]
    # audit section 4.4 and item 108: the floor bounce is covered, its moment bracketed by the
    # basketball's 0.22 mm place range to a window W = 2 (0.22 mm)/(4.43 m/s) = 0.1001 ms about
    # the nominal moment; the floor's error 2 g (W/2) = 9.8e-4 m/s reaches the ping-pong ball
    # through the impulse once, times 1.99104: 1.957e-3 m/s, the audit's 3.91e-3 (a moment
    # anywhere in [0, dt] before the step's end) times W/(2 dt). The midpoint moved from 13.2181 (the contact
    # resolved at the step's end, V + g τ) by -1.4e-3 m/s, inside both ranges.
    [floor] = [row for row in rows if row["bodies"] == ["Heavy body", "Basketball"]][:1]
    bounce = floor["velocities_after"][1]["components"][1]["radius"]
    # A6.1: the bodies step by the action; the basketball's place range is 1e-10 m, not Euler's 0.22 mm, so the
    # floor bounce's window and the error it carries shrink (1.5e-7 m/s); 13.21574 m/s is the closed form's
    # 4.43164 (3 m1 - m2)/(m1 + m2) with the first bounce's 4.43164 m/s; Euler's 13.21671 lagged by 1e-3 m/s
    assert bounce < 1e-6
    assert abs(leaving["value"] - 13.21574) < 1e-5
    assert leaving["radius"] < 1e-6
    assert abs(place(scene, "Ping-pong ball", 1).value - 9.15282) < 1e-4  # A6.1: Euler's 9.15548 lagged
    assert all(row["validated"] for row in readings.event_rows(scene))


def test_the_astronaut_drifts_home_in_100_1_s():
    scene = ran("ASTRONAUT_THROWS_A_WRENCH")
    assert abs(velocity(scene, "Wrench", 0).value - 10) < 1e-12
    assert abs(velocity(scene, "Astronaut", 0).value + 0.2) < 1e-12
    [event] = readings.event_rows(scene)
    assert event["validated"] and abs(event["calculator"]["value"] - 100.1) < 1e-9


def test_try_a_throw_of_200N_brings_her_home_at_50_1_s():
    scene = presets.load(presets.find_preset("ASTRONAUT_THROWS_A_WRENCH"))
    bodies = named(scene)
    throw = Vector2(decimal("200", NEWTON), 0.0 * NEWTON)
    scene.set_force_pair(bodies["Wrench"].id, bodies["Astronaut"].id, "throw", throw)
    run(scene)
    assert abs(velocity(scene, "Wrench", 0).value - 20) < 1e-12
    [event] = readings.event_rows(scene)
    assert event["validated"] and abs(event["calculator"]["value"] - 50.1) < 1e-9


def centre(scene):
    bodies = named(scene)
    horse, baron = bodies["Horse"], bodies["Baron"]
    total = horse.mass + baron.mass
    return (horse.mass * place(scene, "Horse", 1) + baron.mass * place(scene, "Baron", 1)) / total


def test_the_centre_of_mass_of_horse_and_baron_falls_as_the_stone():
    scene = ran("MUNCHHAUSEN")
    assert abs(centre(scene).value - place(scene, "Stone", 1).value) < 1e-9
    # A6.1: the action's step is exact under a constant pull; Euler's 1.03531 lagged by 1/2 g h t = 2.95 mm
    assert abs(centre(scene).value - 1.03236) < 1e-5


def test_try_a_heave_of_12000N_still_leaves_the_centre_with_the_stone():
    scene = presets.load(presets.find_preset("MUNCHHAUSEN"))
    bodies = named(scene)
    heave = Vector2(0.0 * NEWTON, decimal("12000", NEWTON))
    scene.set_force_pair(bodies["Horse"].id, bodies["Baron"].id, "heave", heave)
    run(scene)
    assert abs(centre(scene).value - 1.03236) < 1e-5  # A6.1: Euler's 1.03531 lagged by 1/2 g h t


def test_newton_agrees_with_his_pendulums_and_descartes_misses_them():
    preset = presets.find_preset("NEWTONS_PENDULUM_COLLISIONS")
    rows = readings.evidence(presets.load(preset), preset)
    verdicts = [(row["theory"].split(":")[0], row["verdict"], round(row["separation"], 1)) for row in rows]
    assert verdicts == [
        ("Newton, case 1", "agrees", 0.0),
        ("Descartes, case 1", "disagrees", 83.1),
        ("Newton, case 2", "agrees", 0.0),
        ("Descartes, case 2", "disagrees", 55.4),
        ("Newton, case 3", "agrees", 0.0),
        ("Descartes, case 3", "agrees", 0.0),
    ]


def test_newtons_cases_leave_with_his_parts_of_motion():
    scene = ran("NEWTONS_PENDULUM_COLLISIONS")
    for case, a, b in (("1", 0.2, 0.7), ("2", -0.2, 0.8), ("3", 0.5, 1.4)):
        for name, expected in ((f"A, case {case}", a), (f"B, case {case}", b)):
            v = velocity(scene, name, 0)
            assert abs(v.value - expected) <= v.radius < 0.012, name


def test_try_case_1_made_elastic_is_the_stop_shot_and_descartes_still_misses():
    scene = presets.load(presets.find_preset("NEWTONS_PENDULUM_COLLISIONS"))
    bodies = named(scene)
    scene.set_pair_restitution(bodies["A, case 1"].id, bodies["B, case 1"].id, decimal("1", DIMENSIONLESS))
    run(scene)
    assert abs(velocity(scene, "A, case 1", 0).value) < 0.003
    assert abs(velocity(scene, "B, case 1", 0).value - 0.9) < 0.003
    rows = readings.evidence(scene, presets.find_preset("NEWTONS_PENDULUM_COLLISIONS"))
    assert rows[1]["prediction"]["value"] == -1.5


@pytest.mark.parametrize("preset", THOUGHT, ids=lambda preset: preset.key)
def test_every_preset_is_built_by_the_scenes_public_calls_alone(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "scene":
            assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"


@pytest.mark.parametrize("preset", THOUGHT, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        **{name: getattr(vector, name) for name in ("Vector", "Vector2", "Vector3")},
        "KILOGRAM": KILOGRAM,
        "NEWTON": NEWTON,
        "shapes": shapes,
    }
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)
    assert [readings.watch_label(built_by_hand, w) for w in built_by_hand.watches()] == [
        readings.watch_label(built_by_preset, w) for w in built_by_preset.watches()
    ]
    assert readings.stop_label(built_by_hand) == readings.stop_label(built_by_preset)
