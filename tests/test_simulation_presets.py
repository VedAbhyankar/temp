"""Tier 0's presets: a named scene for every kind of question the tier answers.

Each preset is built by the calls the sandbox makes, one at a time, and by
nothing else: a plain function of a Scene, calling only its public methods.
Each runs to its stop with every step checked against the calculator and every
event validated, and each event the calculator answers lands where the preset
says: the dropped ball at 2.0182 s; Galileo's balls from 4.9 m, 19.6 m and
44.1 m at 1, 2 and 3 s; the ball thrown up at its top at 1.5 s and back at
3 s; the ledge throw down at 2 s; the braking car stopped at 5 s and 75 m;
the cruising bike at 100 m at 20 s; the police car level with the speeder at
20 s and 600 m; the trains meeting at 10 s and 200 m; the dropped and thrown
balls meeting at 1 s, 15.1 m up; the rocket at its top at 30.366 s and down at
55.235 s; the trip stopped at 35 s and 550 m. The car from rest reads 20 m/s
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

from simulation.presets.tier0_history import TIER0_HISTORY_PRESETS

from mathematics import quantity
from mathematics.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    quoted,
)
from simulation import presets, readings, run_cache
from simulation.scene import Scene

TIER0 = [
    preset for preset in presets.ALL if preset.tier == 0 and preset not in TIER0_HISTORY_PRESETS
]  # the history presets: tests/test_tier0_history_presets.py

# The calculator's moment for each event, as an exact decimal or a quoted figure.
EXPECTED_EVENTS = {
    "BALL_DROP": [("Ball reaches y = 0 m", quoted("2.01823", SECOND))],  # the engine's closed form for the planet's pull
    "HALVING_THE_STEP": [("Ball reaches x = 0 m", quoted("2.01822", SECOND))],
    # Stop 1: the Third Day plank (cubit a range, so each window is wide) and Drake's plane of folio 107v (punto a range)
    "GALILEOS_INCLINED_PLANE": [
        ("Ball, plank lifted 1 cubit reaches x = 1.7013 m", decimal("2.0395", SECOND)),
        ("Ball, plank lifted 1 cubit reaches x = 3.4026 m", decimal("2.884", SECOND)),
        ("Ball, plank lifted 1 cubit reaches x = 4.5368 m", decimal("3.33", SECOND)),
        ("Ball, plank lifted 1 cubit reaches x = 5.1039 m", decimal("3.532", SECOND)),
        ("Ball, plank lifted 1 cubit reaches x = 6.8052 m", decimal("4.0785", SECOND)),
        ("Ball, plank lifted 2 cubits reaches x = 1.7013 m", decimal("1.442", SECOND)),
        ("Ball, plank lifted 2 cubits reaches x = 3.4026 m", decimal("2.0395", SECOND)),
        ("Ball, plank lifted 2 cubits reaches x = 4.5368 m", decimal("2.355", SECOND)),
        ("Ball, plank lifted 2 cubits reaches x = 5.1039 m", decimal("2.4975", SECOND)),
        ("Ball, plank lifted 2 cubits reaches x = 6.8052 m", decimal("2.884", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 0.0305067 m", decimal("0.467", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 0.123933 m", decimal("0.9405", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 0.284093 m", decimal("1.4235", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 0.501453 m", decimal("1.891", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 0.785547 m", decimal("2.3665", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 1.13637 m", decimal("2.8465", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 1.5444 m", decimal("3.3185", SECOND)),
        ("Ball, folio 107v's plane (60 in 2100 punti) reaches x = 2.00581 m", decimal("3.7815", SECOND)),
    ],
    "EULER_ERROR_GROWS": [("Car reaches x = 25 m", decimal("5", SECOND))],
    "TIMES_SQUARED": [
        ("Ball from 4.9 m reaches x = 0 m", quoted("0.99897", SECOND)),
        ("Ball from 19.6 m reaches x = 0 m", quoted("1.99794", SECOND)),
        ("Ball from 44.1 m reaches x = 0 m", quoted("2.99691", SECOND)),
    ],
    "THROWN_UP": [
        ("Ball reaches v = 0 m/s", quoted("1.49691", SECOND)),
        ("Ball reaches x = 0 m", quoted("2.99382", SECOND)),
    ],
    "LEDGE_THROW": [
        ("Ball reaches v = 0 m/s", quoted("0.49897", SECOND)),
        ("Ball reaches x = 0 m", quoted("1.99725", SECOND)),
    ],
    "BRAKING_CAR": [("Car reaches v = 0 m/s", decimal("5", SECOND))],
    "CRUISING": [("Bike reaches x = 100 m", decimal("20", SECOND))],
    "CHASE": [("Police car meets Speeder", decimal("20", SECOND))],
    "HEAD_ON": [("Eastbound train meets Westbound train", decimal("10", SECOND))],
    "DROPPED_AND_THROWN": [("Dropped ball meets Thrown ball", decimal("1", SECOND))],
    "ROCKET": [
        ("Rocket reaches v = 0 m/s", quoted("30.3661", SECOND)),
        ("Rocket reaches x = 0 m", quoted("55.2346", SECOND)),
    ],
    "TRIP": [("Car reaches v = 0 m/s", decimal("35", SECOND))],
    "ADDED_ACCELERATION": [("Ball reaches x = 0 m", quoted("4.7057", SECOND))],
    "CAR_FROM_REST": [],
    "ODD_NUMBERS": [],
    "ACHILLES_AND_THE_TORTOISE": [
        ("Achilles reaches x = 100 m", decimal("10", SECOND)),
        ("Achilles reaches x = 110 m", decimal("11", SECOND)),
        ("Achilles reaches x = 111 m", decimal("11.1", SECOND)),
        ("Achilles reaches x = 111.1 m", decimal("11.11", SECOND)),
        ("Achilles meets Tortoise", quoted("11.1111", SECOND)),
    ],
    "CHASE_ON_A_MOVING_DECK": [
        ("Cat on deck meets Mouse on deck", decimal("4", SECOND)),
        ("Cat on the quay meets Mouse on the quay", decimal("4", SECOND)),
    ],
    "ONE_MEETING_ON_THREE_WORLDS": [
        ("Dropped on Earth meets Thrown on Earth", decimal("1", SECOND)),
        ("Dropped on Moon meets Thrown on Moon", decimal("1", SECOND)),
        ("Dropped on Jupiter meets Thrown on Jupiter", decimal("1", SECOND)),
    ],
    # Stop 1: the ten built presets of T0-01 to T0-18 (the specs, section 3; each moment from its run)
    "CRUISING_SWEEP": [
        ("Cart 2 m/s reaches x = 100 m", decimal("50", SECOND)),
        ("Cart 5 m/s reaches x = 100 m", decimal("20", SECOND)),
        ("Cart 10 m/s reaches x = 100 m", decimal("10", SECOND)),
        ("Cart 20 m/s reaches x = 100 m", decimal("5", SECOND)),
        ("Cart 40 m/s reaches x = 100 m", decimal("2.5", SECOND)),
    ],
    "TWO_CARS_THAT_MAY_HAVE_MET": [],  # the ranges cannot decide; the watch refuses
    "MEETING_OF_RANGES": [("Achilles meets Tortoise", quoted("11.1111", SECOND))],
    "CHASE_AT_EQUAL_SPEEDS": [],  # no meeting: the watch has no moment
    "RANGE_IN_MOTION": [],
    "GALILEOS_TRUNCATED_ROOTS": [],
    "RANGE_BY_ITS_INPUT": [],
    "GALILEOS_SHIP_CABIN": [],
    "DECK_SPEED_SWEEP": [],
    "SHIP_THAT_FLUTTERS": [],
    # Stop 1: the three specs corrected at T0-05, T0-06 and T0-09 and built (their hand values in the specs)
    "ZENO_SPEED_RATIOS": [
        ("Achilles meets Tortoise r=0.5", decimal("20", SECOND)),
        ("Achilles meets Tortoise r=0.2", decimal("12.5", SECOND)),
        ("Achilles meets Tortoise r=0.1", quoted("11.1111", SECOND)),
        ("Achilles meets Tortoise r=0.01", quoted("10.1010", SECOND)),
    ],
    "TORTOISE_SPEEDS_UP": [
        ("Achilles meets Tortoise", quoted("11.8975", SECOND)),
        ("Achilles meets Tortoise", quoted("168.1025", SECOND)),
    ],
    "TIMED_FINISH": [
        ("A reaches x = 100 m", quoted("10.000", SECOND)),
        ("B reaches x = 100 m", quoted("9.9701", SECOND)),
    ],
    # Stop 1: the bends (T0-02, T0-08, T0-10, T0-11, T0-19); the moments from their runs
    "CRUISING_ON_A_LATTICE": [
        ("Fast reaches x = 100 m", decimal("10", SECOND)),
        ("Slow reaches x = 100 m", decimal("100", SECOND)),
    ],
    "ZENO_ON_A_LATTICE": [
        ("Achilles meets Tortoise", quoted("11.1111", SECOND)),  # bracketed in the tick 11.111 to 11.112 s
    ],
    "TIME_RUN_BACKWARDS": [],  # no watch: the run stops at t = -2 s
    "CLOCK_THAT_ROUNDS": [],  # no watch: the run stops at 100 h and reads the lag
    "CLOCK_WITHOUT_A_LEAST_COUNT": [],  # no watch: the run stops at 100 h and reads the lag
    "RANGES_THAT_MISS": [],  # no watch: the run stops at t = 1.3 s
}

# A body's position at an event, where the scenario states one.
EXPECTED_POSITIONS = {
    ("THROWN_UP", "Ball reaches v = 0 m/s"): quoted("11.0023", METRE),
    ("EULER_ERROR_GROWS", "Car reaches x = 25 m"): decimal("25", METRE),
    ("LEDGE_THROW", "Ball reaches v = 0 m/s"): quoted("11.0225", METRE),
    ("BRAKING_CAR", "Car reaches v = 0 m/s"): decimal("75", METRE),
    ("CHASE", "Police car meets Speeder"): decimal("600", METRE),
    ("HEAD_ON", "Eastbound train meets Westbound train"): decimal("200", METRE),
    ("DROPPED_AND_THROWN", "Dropped ball meets Thrown ball"): quoted("15.09", METRE),
    ("ROCKET", "Rocket reaches v = 0 m/s"): quoted("3036.61", METRE),
    ("TRIP", "Car reaches v = 0 m/s"): decimal("550", METRE),
    ("ACHILLES_AND_THE_TORTOISE", "Achilles meets Tortoise"): quoted("111.111", METRE),
    ("CHASE_ON_A_MOVING_DECK", "Cat on the quay meets Mouse on the quay"): decimal("8", METRE),
    ("CHASE_ON_A_MOVING_DECK", "Cat on deck meets Mouse on deck"): decimal("28", METRE),
    ("ONE_MEETING_ON_THREE_WORLDS", "Dropped on Earth meets Thrown on Earth"): decimal(
        "15.09", METRE
    ),
    ("ONE_MEETING_ON_THREE_WORLDS", "Dropped on Moon meets Thrown on Moon"): decimal(
        "19.19", METRE
    ),
    ("ONE_MEETING_ON_THREE_WORLDS", "Dropped on Jupiter meets Thrown on Jupiter"): decimal(
        "7.605", METRE
    ),
}

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)


def run(preset):
    return run_cache.run_preset(preset)  # simulation/run_cache.py: stored by code hash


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
        exact = quoted(("4.91", "14.73", "24.55", "34.37")[k], METRE)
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
        r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE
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


# --- the thought experiments ---------------------------------------------------------------


def stepped_to(scene, seconds):
    while scene.time.value < seconds - 1e-9:
        scene.step()
    return scene


def test_zenos_steps_shrink_tenfold_and_their_times_sum_to_the_meeting_at_100_9_s():
    scene = run(presets.find_preset("ACHILLES_AND_THE_TORTOISE"))
    moments = [occurrence.calculator.value for occurrence in scene.occurrences()]
    steps = [later - earlier for earlier, later in zip([0.0] + moments[:3], moments[:4])]
    assert [round(step, 9) for step in steps] == [10.0, 1.0, 0.1, 0.01]
    assert abs(moments[4] - 100.0 / 9.0) < 1e-12
    assert abs(10.0 / (1.0 - 0.1) - moments[4]) < 1e-12  # the geometric series' sum


def test_try_a_tortoise_at_5m_per_s_is_caught_at_20s_and_one_at_10m_per_s_never():
    for speed, caught in (("5", decimal("20", SECOND)), ("10", None)):
        scene = presets.load(presets.find_preset("ACHILLES_AND_THE_TORTOISE"))
        _, tortoise = scene.objects()
        scene.set_velocity(tortoise.id, decimal(speed, METRE_PER_SECOND))
        scene.stop_at_time(decimal("25", SECOND))
        scene.run()
        meetings = [o for o in scene.occurrences() if o.watch.kind == "meeting"]
        if caught is None:
            assert meetings == []
        else:
            [meeting] = meetings
            assert meeting.validated and agrees(meeting.calculator, caught)


def test_the_deck_chase_less_the_mast_is_the_quay_chase_at_every_step():
    scene = run(presets.find_preset("CHASE_ON_A_MOVING_DECK"))
    mast, deck_cat, deck_mouse, quay_cat, quay_mouse = scene.objects()
    for deck, quay in ((deck_cat, quay_cat), (deck_mouse, quay_mouse)):
        on_deck = [x - m for x, m in zip(scene.trace(deck.id).x, scene.trace(mast.id).x)]
        assert all(abs(d - q) < 1e-12 for d, q in zip(on_deck, scene.trace(quay.id).x))


def test_try_the_deck_chase_meets_at_4s_faster_ship_or_both_animals_speeding_up():
    scene = presets.load(presets.find_preset("CHASE_ON_A_MOVING_DECK"))
    mast, cat, mouse, _, _ = scene.objects()
    for body, speed in ((mast, "25"), (cat, "25"), (mouse, "27")):
        scene.set_velocity(body.id, decimal(speed, METRE_PER_SECOND))
    scene.run()
    deck = next(o for o in scene.occurrences() if cat.id in o.watch.object_ids)
    assert agrees(deck.calculator, decimal("4", SECOND))
    assert agrees(deck.calculator_states[cat.id][0], decimal("108", METRE))
    scene = presets.load(presets.find_preset("CHASE_ON_A_MOVING_DECK"))
    _, cat, mouse, _, _ = scene.objects()
    scene.set_acceleration(cat.id, decimal("2", METRE_PER_SECOND_SQUARED))
    scene.set_acceleration(mouse.id, decimal("1", METRE_PER_SECOND_SQUARED))
    scene.run()
    deck = next(o for o in scene.occurrences() if cat.id in o.watch.object_ids)
    assert deck.validated and agrees(deck.calculator, decimal("4", SECOND))


def test_each_worlds_pair_is_10m_apart_at_half_a_second_whatever_its_pull():
    scene = stepped_to(presets.load(presets.find_preset("ONE_MEETING_ON_THREE_WORLDS")), 0.5)
    bodies = scene.objects()
    for dropped, thrown in zip(bodies[0::2], bodies[1::2]):
        gap = scene.reading(dropped.id).x - scene.reading(thrown.id).x
        assert agrees(gap, decimal("10", METRE)) and abs(gap.value - 10.0) < 1e-9


def test_try_on_jupiter_at_10m_per_s_and_on_the_moon_with_the_earths_pull():
    scene = presets.load(presets.find_preset("ONE_MEETING_ON_THREE_WORLDS"))
    thrown_on_jupiter = scene.objects()[5]
    scene.set_velocity(thrown_on_jupiter.id, decimal("10", METRE_PER_SECOND))
    scene.stop_at_time(decimal("2.5", SECOND))
    scene.run()
    jupiter = [o for o in scene.occurrences() if thrown_on_jupiter.id in o.watch.object_ids]
    assert agrees(jupiter[0].calculator, decimal("2", SECOND))
    assert agrees(jupiter[0].calculator_states[thrown_on_jupiter.id][0], decimal("-29.58", METRE))
    scene = presets.load(presets.find_preset("ONE_MEETING_ON_THREE_WORLDS"))
    dropped_on_the_moon = scene.objects()[2]
    scene.set_acceleration(dropped_on_the_moon.id, decimal("-9.82", METRE_PER_SECOND_SQUARED))
    scene.run()
    moon = [o for o in scene.occurrences() if dropped_on_the_moon.id in o.watch.object_ids]
    assert moon[0].validated and agrees(moon[0].calculator, quoted("0.85146", SECOND))
