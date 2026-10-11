"""Tier 0's presets: a named scene for every kind of question the tier answers.

Each preset is built by the calls the sandbox makes, one at a time, and by
nothing else: a plain function of a Scene, calling only its public methods.
Each runs to its stop with every step checked against the calculator and every
event validated, and each event the calculator answers lands where the preset
says: the dropped ball at 2.0203 s; Galileo's balls from 4.9 m, 19.6 m and
44.1 m at 1, 2 and 3 s; the ball thrown up at its top at 1.5 s and back at
3 s; the ledge throw down at 2 s; the braking car stopped at 5 s and 75 m;
the cruising bike at 100 m at 20 s; the police car level with the speeder at
20 s and 600 m; the trains meeting at 10 s and 200 m; the dropped and thrown
balls meeting at 1 s, 15.1 m up; the rocket at its top at 30.408 s and down at
55.3195 s; the trip stopped at 35 s and 550 m. The car from rest reads 20 m/s
and 100 m at 10 s, and Galileo's falling ball covers 4.9, 14.7, 24.5 and
34.3 m in its first four seconds, as 1 : 3 : 5 : 7.

Each preset has an explainer: the question, the calculator's answer, the
scene, what to look at moment by moment, what it shows, what to try, and the
code that builds it, which, run, builds the very same scene.
"""

import ast
import inspect
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    quoted,
)
from simulation import presets, readings
from simulation.scene import Scene

TIER0 = [preset for preset in presets.ALL if preset.tier == 0]

# The calculator's moment for each event, as an exact decimal or a quoted figure.
EXPECTED_EVENTS = {
    "BALL_DROP": [("Ball reaches x = 0 m", quoted("2.0203", SECOND))],
    "HALVING_THE_STEP": [("Ball reaches x = 0 m", quoted("2.0203", SECOND))],
    "EULER_ERROR_GROWS": [("Car reaches x = 25 m", decimal("5", SECOND))],
    "TIMES_SQUARED": [
        ("Ball from 4.9 m reaches x = 0 m", decimal("1", SECOND)),
        ("Ball from 19.6 m reaches x = 0 m", decimal("2", SECOND)),
        ("Ball from 44.1 m reaches x = 0 m", decimal("3", SECOND)),
    ],
    "THROWN_UP": [
        ("Ball reaches v = 0 m/s", decimal("1.5", SECOND)),
        ("Ball reaches x = 0 m", decimal("3", SECOND)),
    ],
    "LEDGE_THROW": [
        ("Ball reaches v = 0 m/s", decimal("0.5", SECOND)),
        ("Ball reaches x = 0 m", decimal("2", SECOND)),
    ],
    "BRAKING_CAR": [("Car reaches v = 0 m/s", decimal("5", SECOND))],
    "CRUISING": [("Bike reaches x = 100 m", decimal("20", SECOND))],
    "CHASE": [("Police car meets Speeder", decimal("20", SECOND))],
    "HEAD_ON": [("Eastbound train meets Westbound train", decimal("10", SECOND))],
    "DROPPED_AND_THROWN": [("Dropped ball meets Thrown ball", decimal("1", SECOND))],
    "ROCKET": [
        ("Rocket reaches v = 0 m/s", quoted("30.408", SECOND)),
        ("Rocket reaches x = 0 m", quoted("55.3195", SECOND)),
    ],
    "TRIP": [("Car reaches v = 0 m/s", decimal("35", SECOND))],
    "CAR_FROM_REST": [],
    "ODD_NUMBERS": [],
}

# A body's position at an event, where the scenario states one.
EXPECTED_POSITIONS = {
    ("THROWN_UP", "Ball reaches v = 0 m/s"): decimal("11.025", METRE),
    ("EULER_ERROR_GROWS", "Car reaches x = 25 m"): decimal("25", METRE),
    ("LEDGE_THROW", "Ball reaches v = 0 m/s"): decimal("11.025", METRE),
    ("BRAKING_CAR", "Car reaches v = 0 m/s"): decimal("75", METRE),
    ("CHASE", "Police car meets Speeder"): decimal("600", METRE),
    ("HEAD_ON", "Eastbound train meets Westbound train"): decimal("200", METRE),
    ("DROPPED_AND_THROWN", "Dropped ball meets Thrown ball"): decimal("15.1", METRE),
    ("ROCKET", "Rocket reaches v = 0 m/s"): quoted("3040.8", METRE),
    ("TRIP", "Car reaches v = 0 m/s"): decimal("550", METRE),
}

SECTIONS = (
    "**The question.**",
    "**The calculator's answer.**",
    "**In the scene.**",
    "**Look.**",
    "**What it shows.**",
    "**Try.**",
    "**Build it yourself.**",
)


def run(preset):
    scene = presets.load(preset)
    assert scene.run(), f"{preset.key} never reached its stop"
    return scene


def test_the_presets_cover_every_kind_of_question_tier_0_answers():
    keys = [preset.key for preset in TIER0]
    assert sorted(keys) == sorted(EXPECTED_EVENTS) and len(keys) == len(set(keys))
    assert len({preset.name for preset in TIER0}) == len(keys)
    kinds = set()
    for preset in TIER0:
        scene = presets.load(preset)
        kinds |= {watch.kind for watch in scene.watches()}
        kinds |= {"scheduled change"} if scene.scheduled_changes() else set()
        kinds |= {"several bodies"} if len(scene.objects()) > 1 else set()
        kinds |= (
            {"stop at a time"}
            if scene.stop is not None and not hasattr(scene.stop, "kind")
            else set()
        )
    assert kinds == {
        "position", "velocity", "meeting", "scheduled change", "several bodies", "stop at a time",
    }  # fmt: skip


@pytest.mark.parametrize("preset", TIER0, ids=lambda preset: preset.key)
def test_every_preset_runs_to_its_stop_and_every_event_is_validated_where_expected(preset):
    scene = run(preset)
    events = readings.event_rows(scene)

    assert [event["watch"] for event in events] == [
        label for label, _ in EXPECTED_EVENTS[preset.key]
    ]
    for event, occurrence, (_, moment) in zip(
        events, scene.occurrences(), EXPECTED_EVENTS[preset.key]
    ):
        assert event["validated"] is True, f"{event['watch']}: {event['reason']}"
        assert agrees(occurrence.calculator, moment)
        assert agrees(occurrence.window, moment)
        expected_x = EXPECTED_POSITIONS.get((preset.key, event["watch"]))
        if expected_x is not None:
            assert agrees(occurrence.state_windows[occurrence.watch.object_ids[0]][0], expected_x)


def test_the_car_from_rest_reads_20m_per_s_and_100m_at_10s():
    scene = run(presets.find_preset("CAR_FROM_REST"))
    [car] = scene.objects()
    reading = scene.reading(car.id)

    assert agrees(scene.time, decimal("10", SECOND))
    assert agrees(reading.v, decimal("20", METRE_PER_SECOND))
    assert agrees(reading.x, decimal("100", METRE))
    assert agrees(reading.x, reading.calculator_x)


def test_galileos_falling_ball_covers_distances_as_1_3_5_7_in_successive_seconds():
    scene = run(presets.find_preset("ODD_NUMBERS"))
    [ball] = scene.objects()
    trace = scene.trace(ball.id)
    heights = [trace.x[round(k / scene.step_size.value)] for k in range(5)]
    fallen = [heights[k] - heights[k + 1] for k in range(4)]

    for k, distance in enumerate(fallen):
        exact = decimal(("4.9", "14.7", "24.5", "34.3")[k], METRE)
        # The simulation's distance per second, within twice its height's range, holds the
        # calculator's; Euler lags by 0.5*g*dt each second, the same every second.
        allowance = 2 * trace.x_radius[round((k + 1) / scene.step_size.value)]
        assert agrees(quantity.Quantity(distance, METRE, allowance), exact)
        assert abs(distance / fallen[0] - (2 * k + 1)) < 0.01


def test_halving_the_step_moves_the_landing_from_2_10s_to_2_05s():
    preset = presets.find_preset("HALVING_THE_STEP")
    scene = presets.load(preset)
    coarse, fine = readings.compare_step_sizes(scene, preset.compare)

    assert abs(coarse["events"][0]["noticed"]["value"] - 2.10) < 1e-9
    assert abs(fine["events"][0]["noticed"]["value"] - 2.05) < 1e-9
    assert coarse["events"][0]["validated"] and fine["events"][0]["validated"]


@pytest.mark.parametrize("preset", TIER0, ids=lambda preset: preset.key)
def test_every_preset_is_built_by_the_scenes_public_calls_alone(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "scene"
        ):
            assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
        assert not (isinstance(node, ast.Attribute) and node.attr == "particle")


@pytest.mark.parametrize("preset", TIER0, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(
        r"^\*t = [0-9.]+", text, re.MULTILINE
    ), f"{preset.key} has no moment-by-moment paragraph"
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)

    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
    }
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)
    assert [readings.watch_label(built_by_hand, w) for w in built_by_hand.watches()] == [
        readings.watch_label(built_by_preset, w) for w in built_by_preset.watches()
    ]
    assert [(c.time.value, c.acceleration.value) for c in built_by_hand.scheduled_changes()] == [
        (c.time.value, c.acceleration.value) for c in built_by_preset.scheduled_changes()
    ]


def test_a_preset_is_found_by_its_key():
    assert presets.find_preset("BALL_DROP").name == "Ball dropped from 20 m"
    with pytest.raises(KeyError):
        presets.find_preset("NO_SUCH_PRESET")


def test_eulers_error_grows_as_half_a_t_dt_a_hundredth_as_large_at_a_hundredth_of_the_step():
    preset = presets.find_preset("EULER_ERROR_GROWS")
    scene = run(preset)
    [car] = scene.objects()
    for row in readings.error_history(scene, car.id):
        [error] = row["x_error"]
        assert abs(error["value"] + 0.5 * 2.0 * row["time"] * 0.1) < 1e-9  # -1/2 a t dt
        assert abs(error["value"]) <= error["radius"]  # declared, and so held
    ends = {}
    for compared in readings.compare_step_sizes(presets.load(preset), preset.compare):
        copy = compared["scene"]
        [error] = readings.error_history(copy, copy.objects()[0].id)[-1]["x_error"]
        ends[compared["step_size"]["value"]] = error["value"]
        assert compared["events"][0]["validated"]
    assert [round(ends[dt], 9) for dt in (0.1, 0.05, 0.01, 0.001)] == [-1.0, -0.5, -0.1, -0.01]
