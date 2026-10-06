"""Tier 1's presets: a named scene for every kind of question vector kinematics
answers, drawn as a plane (two axes) or a solid (three).

Each is built by the Scene's public calls alone, runs to its stop with every
step checked on every axis, and every event it watches is validated where the
calculator puts it. A ball launched at 20 m/s and 45 degrees tops out at
1.443075 s, 10.204 m up and 20.408 m along, and lands at 2.886150 s, 40.816 m
away. Balls given one upward speed land together whatever their speed along;
so do a ball rolled off a table and one dropped beside it. At 20 m/s, the
angles 15 and 75 degrees land 20.408 m away and 30 and 60 degrees 35.348 m
away, 45 degrees farthest of all. Galileo's semi-parabola from 44.1 m at
10 m/s lands 30 m out at 3 s. The hunter's dart meets the falling monkey at
1 s, 5.1 m up. A ball thrown from a 30 m cliff at 15 m/s and 30 degrees tops
out at 0.76531 s, 32.870 m up, and lands 43.587 m out at 3.35531 s. A kick
turned 30 degrees round lands at (35.348, 0, 20.408) m, as far from the kicker
as the straight one. The boat crosses 100 m of river in 25 s, 75 m downstream,
moving straight across at 4 m/s as seen from a float; rain falling at 8 m/s,
seen from a car at 6 m/s, comes at 10 m/s. A probe given 2 m/s^2 sideways
from 2 s to 7 s reaches 5 m/s sideways at 4.5 s and ends at (120, 75) m.

Each has an explainer in Tier 0's form, whose code, run, builds the very same
scene.
"""

import ast
import inspect
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    agrees,
    decimal,
    quoted,
)
from engine.tier1_vectors import angles, vector
from engine.tier1_vectors.vector import Vector
from engine.tier1_vectors.vector import agrees as vectors_agree
from simulation import presets, readings
from simulation.scene import Scene

TIER1 = [preset for preset in presets.ALL if preset.tier == 1]
MS = METRE_PER_SECOND


def at(*values):
    """A position given as decimal strings, exact or quoted ("~20.408")."""
    return Vector(
        *(quoted(v[1:], METRE) if v.startswith("~") else decimal(v, METRE) for v in values)
    )


# The calculator's moment for each event, exact or quoted.
EXPECTED_EVENTS = {
    "LAUNCH_45": [
        ("Ball reaches v_y = 0 m/s", quoted("1.443075", SECOND)),
        ("Ball reaches y = 0 m", quoted("2.886150", SECOND)),
    ],
    "SAME_UPWARD_SPEED": [
        ("Slow ball reaches y = 0 m", decimal("3", SECOND)),
        ("Fast ball reaches y = 0 m", decimal("3", SECOND)),
    ],
    "COMPLEMENTARY_ANGLES": [
        ("15 degrees reaches y = 0 m", quoted("1.0564", SECOND)),
        ("30 degrees reaches y = 0 m", quoted("2.0408", SECOND)),
        ("45 degrees reaches y = 0 m", quoted("2.886150", SECOND)),
        ("60 degrees reaches y = 0 m", quoted("3.5348", SECOND)),
        ("75 degrees reaches y = 0 m", quoted("3.9426", SECOND)),
    ],
    "ROLLED_OFF_A_TABLE": [
        ("Rolled ball reaches y = 0 m", decimal("0.5", SECOND)),
        ("Dropped ball reaches y = 0 m", decimal("0.5", SECOND)),
    ],
    "SEMI_PARABOLA": [("Ball reaches y = 0 m", decimal("3", SECOND))],
    "MONKEY_AND_HUNTER": [("Dart meets Monkey along x", decimal("1", SECOND))],
    "CLIFF_LAUNCH": [
        ("Ball reaches v_y = 0 m/s", quoted("0.76531", SECOND)),
        ("Ball reaches y = 0 m", quoted("3.35531", SECOND)),
    ],
    "KICK_TO_THE_SIDE": [
        ("Straight kick reaches y = 0 m", quoted("2.886150", SECOND)),
        ("Kick turned 30 degrees reaches y = 0 m", quoted("2.886150", SECOND)),
    ],
    "RIVER_CROSSING": [("Boat reaches y = 100 m", decimal("25", SECOND))],
    "RAIN_AND_CAR": [("Raindrop reaches y = 0 m", decimal("6.25", SECOND))],
    "SIDEWAYS_BURN": [("Probe reaches v_y = 5 m/s", decimal("4.5", SECOND))],
}

# The watched body's position at an event, axis by axis.
EXPECTED_POSITIONS = {
    ("LAUNCH_45", "Ball reaches v_y = 0 m/s"): at("~20.408", "~10.204"),
    ("LAUNCH_45", "Ball reaches y = 0 m"): at("~40.816", "0"),
    ("SAME_UPWARD_SPEED", "Slow ball reaches y = 0 m"): at("15", "0"),
    ("SAME_UPWARD_SPEED", "Fast ball reaches y = 0 m"): at("75", "0"),
    ("COMPLEMENTARY_ANGLES", "15 degrees reaches y = 0 m"): at("~20.408", "0"),
    ("COMPLEMENTARY_ANGLES", "30 degrees reaches y = 0 m"): at("~35.348", "0"),
    ("COMPLEMENTARY_ANGLES", "45 degrees reaches y = 0 m"): at("~40.816", "0"),
    ("COMPLEMENTARY_ANGLES", "60 degrees reaches y = 0 m"): at("~35.348", "0"),
    ("COMPLEMENTARY_ANGLES", "75 degrees reaches y = 0 m"): at("~20.408", "0"),
    ("ROLLED_OFF_A_TABLE", "Rolled ball reaches y = 0 m"): at("1.5", "0"),
    ("ROLLED_OFF_A_TABLE", "Dropped ball reaches y = 0 m"): at("0", "0"),
    ("SEMI_PARABOLA", "Ball reaches y = 0 m"): at("30", "0"),
    ("MONKEY_AND_HUNTER", "Dart meets Monkey along x"): at("20", "5.1"),
    ("CLIFF_LAUNCH", "Ball reaches v_y = 0 m/s"): at("~9.9416", "~32.870"),
    ("CLIFF_LAUNCH", "Ball reaches y = 0 m"): at("~43.587", "0"),
    ("KICK_TO_THE_SIDE", "Straight kick reaches y = 0 m"): at("~40.816", "0", "0"),
    ("KICK_TO_THE_SIDE", "Kick turned 30 degrees reaches y = 0 m"): at("~35.348", "0", "~20.408"),
    ("RIVER_CROSSING", "Boat reaches y = 100 m"): at("75", "100"),
    ("RAIN_AND_CAR", "Raindrop reaches y = 0 m"): at("37.5", "0"),
    ("SIDEWAYS_BURN", "Probe reaches v_y = 5 m/s"): at("45", "6.25"),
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


def test_the_presets_cover_every_kind_of_question_tier_1_answers():
    keys = [preset.key for preset in TIER1]
    assert sorted(keys) == sorted(EXPECTED_EVENTS) and len(keys) == len(set(keys))
    assert len({preset.name for preset in presets.ALL}) == len(presets.ALL)
    kinds = set()
    for preset in TIER1:
        scene = presets.load(preset)
        assert scene.axes == {"plane": 2, "solid": 3}[preset.view], preset.key
        kinds |= {watch.kind for watch in scene.watches()}
        kinds |= {"scheduled change"} if scene.scheduled_changes() else set()
        kinds |= {"several bodies"} if len(scene.objects()) > 1 else set()
        kinds |= {f"{scene.axes} axes"}
        kinds |= (
            {"stop at a time"}
            if scene.stop is not None and not hasattr(scene.stop, "kind")
            else set()
        )
    assert kinds == {
        "position", "velocity", "meeting", "scheduled change", "several bodies",
        "stop at a time", "2 axes", "3 axes",
    }  # fmt: skip


@pytest.mark.parametrize("preset", TIER1, ids=lambda preset: preset.key)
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
        body = occurrence.watch.object_ids[0]
        x_window, _ = occurrence.state_windows[body]
        assert vectors_agree(x_window, EXPECTED_POSITIONS[preset.key, event["watch"]])
        x_calculator, _ = occurrence.calculator_states[body]
        assert vectors_agree(x_calculator, EXPECTED_POSITIONS[preset.key, event["watch"]])


def test_balls_given_one_upward_speed_are_at_one_height_bit_for_bit_at_every_step():
    scene = run(presets.find_preset("SAME_UPWARD_SPEED"))
    slow, fast = (scene.trace(obj.id) for obj in scene.objects())

    assert slow.column("x", 1) == fast.column("x", 1) and slow.radii("x", 1) == fast.radii("x", 1)
    assert slow.column("x", 0) != fast.column("x", 0)  # only along do they differ


def test_the_boat_seen_from_the_float_moves_straight_across_at_4m_per_s():
    scene = run(presets.find_preset("RIVER_CROSSING"))
    float_, boat = scene.objects()
    seen = readings.relative(scene, of=boat.id, seen_from=float_.id)

    assert [c["value"] for c in seen["velocity"]["components"]] == [0.0, 4.0]
    for component, exact in zip(seen["position"]["components"], (0.0, 100.0)):
        assert abs(component["value"] - exact) <= component["radius"]


def test_rain_falling_at_8m_per_s_comes_at_10m_per_s_to_a_car_doing_6():
    scene = presets.load(presets.find_preset("RAIN_AND_CAR"))
    car, drop = scene.objects()
    seen = readings.relative(scene, of=drop.id, seen_from=car.id)

    assert [c["value"] for c in seen["velocity"]["components"]] == [-6.0, -8.0]
    speed = seen["speed"]
    assert abs(speed["value"] - 10.0) <= speed["radius"] and speed["radius"] < 1e-14


def test_seen_from_the_monkey_the_dart_moves_at_its_launch_velocity_all_the_way():
    scene = presets.load(presets.find_preset("MONKEY_AND_HUNTER"))
    dart, monkey = scene.objects()
    launch = Vector(decimal("20", MS), decimal("10", MS))
    while not scene.stopped:
        seen = readings.relative(scene, of=dart.id, seen_from=monkey.id)["velocity"]
        components = seen["components"]
        assert all(
            abs(c["value"] - l.value) <= c["radius"] + 1e-12 for c, l in zip(components, launch)
        )
        scene.step()


def test_the_kick_turned_round_lands_as_far_from_the_kicker_as_the_straight_one():
    scene = run(presets.find_preset("KICK_TO_THE_SIDE"))
    straight, turned = (scene.reading(obj.id).x for obj in scene.objects())

    assert straight[2].value == 0.0 and turned[2].value > 20.0
    assert agrees(straight.magnitude(), turned.magnitude())


def test_the_probe_ends_at_120_75_moving_at_10_10_after_its_sideways_burn():
    scene = run(presets.find_preset("SIDEWAYS_BURN"))
    [probe] = scene.objects()
    reading = scene.reading(probe.id)

    assert agrees(scene.time, decimal("12", SECOND))
    assert vectors_agree(reading.x, at("120", "75"))
    assert vectors_agree(reading.v, Vector(decimal("10", MS), decimal("10", MS)))
    assert vectors_agree(reading.x, reading.calculator_x)


@pytest.mark.parametrize("preset", TIER1, ids=lambda preset: preset.key)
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


@pytest.mark.parametrize("preset", TIER1, ids=lambda preset: preset.key)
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
        **{name: getattr(vector, name) for name in ("Vector", "Vector2", "Vector3")},
        **{name: getattr(angles, name) for name in ("degrees", "polar", "spherical")},
    }
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)
    assert [readings.watch_label(built_by_hand, w) for w in built_by_hand.watches()] == [
        readings.watch_label(built_by_preset, w) for w in built_by_preset.watches()
    ]
    assert [
        (c.time.value, [a.value for a in c.acceleration]) for c in built_by_hand.scheduled_changes()
    ] == [
        (c.time.value, [a.value for a in c.acceleration])
        for c in built_by_preset.scheduled_changes()
    ]
