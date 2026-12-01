"""Tier 1's presets: a named scene for every kind of question vector kinematics
answers, drawn as a plane (two axes) or a solid (three).

Each is built by the Scene's public calls alone, runs to its stop with every
step checked on every axis, and every event it watches is validated where the
calculator puts it. A ball launched at 20 m/s and 45 degrees tops out at
1.4401 s, 10.183 m up and 20.366 m along, and lands at 2.88021 s, 40.732 m
away. Balls given one upward speed land together whatever their speed along;
so do a ball rolled off a table and one dropped beside it. At 20 m/s, the
angles 15 and 75 degrees land 20.366 m away and 30 and 60 degrees 35.275 m
away, 45 degrees farthest of all. Galileo's semi-parabola from 44.1 m at
10 m/s lands 29.97 m out at 2.997 s. The hunter's dart meets the falling monkey at
1 s, 5.09 m up. A ball thrown from a 30 m cliff at 15 m/s and 30 degrees tops
out at 0.76373 s, 32.864 m up, and lands 43.529 m out at 3.35084 s. A kick
turned 30 degrees round lands at (35.275, 0, 20.366) m, as far from the kicker
as the straight one. The boat crosses 100 m of river in 25 s, 75 m downstream,
moving straight across at 4 m/s as seen from a float; rain falling at 8 m/s,
seen from a car at 6 m/s, comes at 10 m/s. A probe given 2 m/s^2 sideways
from 2 s to 7 s reaches 5 m/s sideways at 4.5 s and ends at (120, 75) m.
Balls let go from the top of a circle 19.6 m tall reach it at 1.998 s down every
chord, each along a straight line. A ball given (-5, -9.8) m/s^2 tops out at
1.497 s, is farthest along, 10 m, at 2 s, and comes back down 7.53 m out at 2.994 s.
A ball thrown at (5, 14.7) m/s reaches a wall 10 m away at 2 s, 9.76 m up and
already falling. Two ships on opposite courses are level along x at 10 s and
still 30 m apart, the closest they come. A boat heading upstream at (-3, 4)
m/s lands straight across in 25 s. A ball thrown straight up from a cart
doing 2 m/s lands back in it at 1.996 s, 3.99 m along, going straight up and down as
the cart sees it. A plane climbing at (0, 3, 40) m/s in a 9 m/s crosswind is
300 m up at 100 s, at (900, 300, 4000) m, moving at (0, 3, 40) m/s as a balloon
drifting with the wind sees it. The presets between them cover every kind of
scenario Tier 1 can model, computed from the scenes themselves, and every
"Try" line of the new explainers is run here too.

Each has an explainer in Tier 0's form, whose code, run, builds the very same
scene.
"""

import ast
import inspect
import re

import pytest

from mathematics import quantity
from mathematics.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    quoted,
)
from mathematics import angles, vector
from physics.kinematics import curvilinear, helix, rate_law
from mathematics.angles import cos, degrees, polar
from mathematics.vector import Vector, Vector2, Vector3
from mathematics.vector import agrees as vectors_agree
from simulation import presets, readings
from simulation.scene import Scene
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error

TIER1 = [preset for preset in presets.ALL if preset.tier == 1]
MS = METRE_PER_SECOND
MS2 = METRE_PER_SECOND_SQUARED


def at(*values):
    """A position given as decimal strings, exact or quoted ("~20.408")."""
    return Vector(
        *(quoted(v[1:], METRE) if v.startswith("~") else decimal(v, METRE) for v in values)
    )


# The calculator's moment for each event, exact or quoted.
EXPECTED_EVENTS = {
    # Stop 1, build t1a: the calculator's moments, and the watches' windows around them.
    "VERTICAL_THROW_APEX": [],
    "AIR_PREVIEW": [
        ("Ball reaches v_y = 0 m/s", quoted("1.33416", SECOND)),
        ("Ball reaches y = 0 m", quoted("2.71738", SECOND)),
    ],
    "GALILEOS_CANNON_ON_THE_TOWER": [
        ("Shot 1000 braccia reaches y = 0 m", quoted("3.19109", SECOND)),
        ("Shot 4000 braccia reaches y = 0 m", quoted("3.19109", SECOND)),
        ("Shot 6000 braccia reaches y = 0 m", quoted("3.19109", SECOND)),
        ("Shot 10000 braccia reaches y = 0 m", quoted("3.19109", SECOND)),
    ],
    "LONG_SHOT": [
        ("Shot to 1 km reaches y = 0 m", quoted("14.2710", SECOND)),
        ("Shot to 10 km reaches y = 0 m", quoted("45.1289", SECOND)),
        ("Shot to 100 km reaches y = 0 m", quoted("142.710", SECOND)),
    ],
    "YBC_7289_DIAGONAL": [],
    "NORMS_AROUND_THE_CIRCLE": [],
    "LAUNCH_45": [
        ("Ball reaches v_y = 0 m/s", quoted("1.4401", SECOND)),
        ("Ball reaches y = 0 m", quoted("2.88021", SECOND)),
    ],
    "PROJECTILE_IN_COMPONENTS": [
        ("Ball reaches v_y = 0 m/s", quoted("2.03661", SECOND)),
        ("Ball reaches y = 0 m", quoted("4.07323", SECOND)),
    ],
    "SAME_UPWARD_SPEED": [
        ("Slow ball reaches y = 0 m", quoted("2.99382", SECOND)),
        ("Fast ball reaches y = 0 m", quoted("2.99382", SECOND)),
    ],
    "COMPLEMENTARY_ANGLES": [
        ("15 degrees reaches y = 0 m", quoted("1.05423", SECOND)),
        ("30 degrees reaches y = 0 m", quoted("2.03661", SECOND)),
        ("45 degrees reaches y = 0 m", quoted("2.88021", SECOND)),
        ("60 degrees reaches y = 0 m", quoted("3.52752", SECOND)),
        ("75 degrees reaches y = 0 m", quoted("3.93444", SECOND)),
    ],
    "ROLLED_OFF_A_TABLE": [
        ("Rolled ball reaches y = 0 m", quoted("0.499485", SECOND)),
        ("Dropped ball reaches y = 0 m", quoted("0.499485", SECOND)),
    ],
    "SEMI_PARABOLA": [("Ball reaches y = 0 m", quoted("2.99691", SECOND))],
    "RIGHT_HAND_WHEEL": [],
    "MIRROR_HELIX": [],
    "LEFT_HANDED_WORLD": [],
    "FLAT_CROSS_PRODUCT": [("Ball reaches y = 0 m", quoted("1.603096", SECOND))],
    "MONKEY_AND_HUNTER": [("Dart meets Monkey along x", decimal("1", SECOND))],
    "CLIFF_LAUNCH": [
        ("Ball reaches v_y = 0 m/s", quoted("0.76373", SECOND)),
        ("Ball reaches y = 0 m", quoted("3.35084", SECOND)),
    ],
    "KICK_TO_THE_SIDE": [
        ("Straight kick reaches y = 0 m", quoted("2.88021", SECOND)),
        ("Kick turned 30 degrees reaches y = 0 m", quoted("2.88021", SECOND)),
    ],
    "RIVER_CROSSING": [("Boat reaches y = 100 m", decimal("25", SECOND))],
    "RAIN_AND_CAR": [("Raindrop reaches y = 0 m", decimal("6.25", SECOND))],
    "SIDEWAYS_BURN": [("Probe reaches v_y = 5 m/s", decimal("4.5", SECOND))],
    "GALILEOS_CHORDS": [
        ("Down the diameter reaches y = 0 m", quoted("1.99794", SECOND)),
        ("Chord 30 degrees from the vertical reaches y = 4.9 m", quoted("1.99794", SECOND)),
        ("Chord 60 degrees from the vertical reaches y = 14.7 m", quoted("1.99794", SECOND)),
    ],
    "SLANTED_ACCELERATION": [
        ("Ball reaches v_y = 0 m/s", quoted("1.49691", SECOND)),
        ("Ball reaches v_x = 0 m/s", decimal("2", SECOND)),
        ("Ball reaches y = 0 m", quoted("2.99382", SECOND)),
    ],
    "THROWN_AT_A_WALL": [
        ("Ball reaches v_y = 0 m/s", quoted("1.49691", SECOND)),
        ("Ball reaches x = 10 m", decimal("2", SECOND)),
    ],
    "PASSING_SHIPS": [("Ship A meets Ship B along x", decimal("10", SECOND))],
    "CROSSING_STRAIGHT_OVER": [("Boat reaches y = 100 m", decimal("25", SECOND))],
    "BALL_FROM_A_MOVING_CART": [
        ("Ball reaches v_y = 0 m/s", quoted("0.997941", SECOND)),
        ("Ball reaches y = 0 m", quoted("1.99588", SECOND)),
    ],
    "CLIMB_IN_A_CROSSWIND": [
        ("Plane reaches z = 2000 m", decimal("50", SECOND)),
        ("Plane reaches y = 300 m", decimal("100", SECOND)),
    ],
    "CATCH_ON_A_TRAIN": [
        ("Ball on the platform meets Catcher on the platform along x", decimal("1", SECOND)),
        ("Ball on the train meets Catcher on the train along x", decimal("1", SECOND)),
    ],
    "FIRED_BACKWARDS_FROM_A_TRAIN": [
        ("Ball fired backwards reaches y = 0 m", decimal("2", SECOND)),
        ("Ball fired forwards reaches y = 0 m", decimal("2", SECOND)),
    ],
    "ONE_BALL_TWO_TRAINS": [("Ball reaches y = 0 m", decimal("1", SECOND))],
    # Re-opening 9: prescribed paths, read at the scene's clock, ask no watch of their own.
    "UNIFORM_CIRCLE": [],
    "WHEEL_SPUN_UP": [],
    # Stop 1: a bent A1.13 shows in a relative reading, and the scene asks no watch.
    "SPEEDS_THAT_DO_NOT_ADD": [],
    # Stop 1: A1.5 bent, the 45-degree ball lands in the vertical motion's flight time, 2.88021 s.
    "A_WORLD_WHERE_THE_AXES_TALK": [("Ball reaches y = 0 m", quoted("2.88021", SECOND))],
    "TWO_NORMS_AT_ONCE": [
        ("A reaches x = 30 m", quoted("5", SECOND)),
        ("B reaches y = 0 m", quoted("5", SECOND)),
    ],  # Stop 1: A1.26 bent to the taxicab norm; both meet at (30, 0) m at 5 s
    "TAXICAB_CIRCLE": [],  # Stop 1: A1.3 and A1.26 bent; a polygon of kicks, no watch
    "HUYGENS_THEOREMS_ON_CIRCLES": [
        # Closed form: from rest at a = 18 m/s^2, v_y = -18 t and y = -9 t^2, so both
        # v_y = -6 m/s and y = -1 m both hold at t = 1/3 s exactly. Each watch's window
        # (0.3335 +- 0.00051 s and 0.334 +- 0.0011 s) is a bracket that contains 1/3 s.
        # 2**-54 is the binary64 rounding gap at 1/3, the calculator's own radius.
        ("Faller reaches v_y = -6 m/s", quantity.Quantity(1.0 / 3.0, SECOND, 2.0**-54)),
        ("Faller reaches y = -1 m", quantity.Quantity(1.0 / 3.0, SECOND, 2.0**-54)),
    ],  # Stop 1: Huygens's fall through half the radius; the speed of the ball at 2 m, 3 rad/s
    "ACCELERATION_OFF_CENTRE": [],  # Stop 1: a wheel spun up; the acceleration off the centre line
    "CYCLOID_EVOLUTE": [],  # Stop 1: the cycloid's radius of curvature, the cusp and the top
    "HANDEDNESS_SWEEP": [],  # Stop 1: four valves turning both ways, in three axes
    "CAR_THROUGH_A_BEND": [],
    "PROJECTILE_DECOMPOSED": [],
    "CYCLOID_CUSP": [],
    "MOON_CENTRIPETAL": [],
    "MOON_CENTRIPETAL_AS_NEWTON": [],
    "NEWTONS_POLYGON": [],
    "GALILEOS_FOLIO_116V_FLIGHTS": [
        ("Slides from 1000 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Slides from 828 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Slides from 800 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Slides from 600 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Slides from 300 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Rolls from 1000 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Rolls from 828 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Rolls from 800 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Rolls from 600 reaches y = 0 m", quoted("0.398138", SECOND)),
        ("Rolls from 300 reaches y = 0 m", quoted("0.398138", SECOND)),
    ],
    "STONE_FROM_THE_MAST": [
        ("Stone from the masthead reaches y = 0 m", quoted("2.01823", SECOND)),
    ],
    "HUYGENS_CENTRIFUGA": [("Stone let fall reaches y = 0 m", quoted("0.319438", SECOND))],
    "S_BEND": [],
}

# The watched body's position at an event, axis by axis.
EXPECTED_POSITIONS = {
    # Stop 1, build t1a: the calculator's places at the watches' moments.
    ("AIR_PREVIEW", "Ball reaches v_y = 0 m/s"): at("~17.732", "~9.227"),
    ("AIR_PREVIEW", "Ball reaches y = 0 m"): at("~34.088", "0"),
    ("GALILEOS_CANNON_ON_THE_TOWER", "Shot 1000 braccia reaches y = 0 m"): at("~567.1", "0"),
    ("GALILEOS_CANNON_ON_THE_TOWER", "Shot 4000 braccia reaches y = 0 m"): at("~2268.4", "0"),
    ("GALILEOS_CANNON_ON_THE_TOWER", "Shot 6000 braccia reaches y = 0 m"): at("~3402.6", "0"),
    ("GALILEOS_CANNON_ON_THE_TOWER", "Shot 10000 braccia reaches y = 0 m"): at("~5671.0", "0"),
    ("LONG_SHOT", "Shot to 1 km reaches y = 0 m"): at("~1000", "0"),
    ("LONG_SHOT", "Shot to 10 km reaches y = 0 m"): at("~10000", "0"),
    ("LONG_SHOT", "Shot to 100 km reaches y = 0 m"): at("~100000", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Slides from 1000 reaches y = 0 m"): at("~1.710697", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Slides from 828 reaches y = 0 m"): at("~1.656640", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Slides from 800 reaches y = 0 m"): at("~1.730094", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Slides from 600 reaches y = 0 m"): at("~1.625100", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Slides from 300 reaches y = 0 m"): at("~1.336987", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Rolls from 1000 reaches y = 0 m"): at("~1.945803", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Rolls from 828 reaches y = 0 m"): at("~1.915601", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Rolls from 800 reaches y = 0 m"): at("~1.993165", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Rolls from 600 reaches y = 0 m"): at("~1.919914", "0"),
    ("GALILEOS_FOLIO_116V_FLIGHTS", "Rolls from 300 reaches y = 0 m"): at("~1.691899", "0"),
    ("STONE_FROM_THE_MAST", "Stone from the masthead reaches y = 0 m"): at("~10.09115", "0"),
    ("LAUNCH_45", "Ball reaches v_y = 0 m/s"): at("~20.366", "~10.183"),
    ("LAUNCH_45", "Ball reaches y = 0 m"): at("~40.732", "0"),
    ("A_WORLD_WHERE_THE_AXES_TALK", "Ball reaches y = 0 m"): at("~38.777", "0"),  # A1.5 bent, k = 0.1 per second
    ("TWO_NORMS_AT_ONCE", "A reaches x = 30 m"): at("30", "0"),
    ("TWO_NORMS_AT_ONCE", "B reaches y = 0 m"): at("30", "0"),
    ("HUYGENS_THEOREMS_ON_CIRCLES", "Faller reaches v_y = -6 m/s"): at("5", "~-1"),
    ("HUYGENS_THEOREMS_ON_CIRCLES", "Faller reaches y = -1 m"): at("5", "~-1"),
    ("PROJECTILE_IN_COMPONENTS", "Ball reaches v_y = 0 m/s"): at("~30.549", "~20.366"),
    ("PROJECTILE_IN_COMPONENTS", "Ball reaches y = 0 m"): at("~61.098", "0"),
    ("SAME_UPWARD_SPEED", "Slow ball reaches y = 0 m"): at("~14.969", "0"),
    ("SAME_UPWARD_SPEED", "Fast ball reaches y = 0 m"): at("~74.846", "0"),
    ("COMPLEMENTARY_ANGLES", "15 degrees reaches y = 0 m"): at("~20.366", "0"),
    ("COMPLEMENTARY_ANGLES", "30 degrees reaches y = 0 m"): at("~35.275", "0"),
    ("COMPLEMENTARY_ANGLES", "45 degrees reaches y = 0 m"): at("~40.732", "0"),
    ("COMPLEMENTARY_ANGLES", "60 degrees reaches y = 0 m"): at("~35.275", "0"),
    ("COMPLEMENTARY_ANGLES", "75 degrees reaches y = 0 m"): at("~20.366", "0"),
    ("ROLLED_OFF_A_TABLE", "Rolled ball reaches y = 0 m"): at("~1.4985", "0"),
    ("ROLLED_OFF_A_TABLE", "Dropped ball reaches y = 0 m"): at("0", "0"),
    ("SEMI_PARABOLA", "Ball reaches y = 0 m"): at("~29.969", "0"),
    ("FLAT_CROSS_PRODUCT", "Ball reaches y = 0 m"): at("~0.7938085", "0"),
    ("MONKEY_AND_HUNTER", "Dart meets Monkey along x"): at("20", "~5.08989"),
    ("CLIFF_LAUNCH", "Ball reaches v_y = 0 m/s"): at("~9.9211", "~32.864"),
    ("CLIFF_LAUNCH", "Ball reaches y = 0 m"): at("~43.529", "0"),
    ("KICK_TO_THE_SIDE", "Straight kick reaches y = 0 m"): at("~40.732", "0", "0"),
    ("KICK_TO_THE_SIDE", "Kick turned 30 degrees reaches y = 0 m"): at("~35.275", "0", "~20.366"),
    ("RIVER_CROSSING", "Boat reaches y = 100 m"): at("75", "100"),
    ("RAIN_AND_CAR", "Raindrop reaches y = 0 m"): at("37.5", "0"),
    ("SIDEWAYS_BURN", "Probe reaches v_y = 5 m/s"): at("45", "6.25"),
    ("GALILEOS_CHORDS", "Down the diameter reaches y = 0 m"): at("0", "0"),
    ("GALILEOS_CHORDS", "Chord 30 degrees from the vertical reaches y = 4.9 m"): at(
        "~8.487", "4.9"
    ),
    ("GALILEOS_CHORDS", "Chord 60 degrees from the vertical reaches y = 14.7 m"): at(
        "~8.487", "14.7"
    ),
    ("SLANTED_ACCELERATION", "Ball reaches v_y = 0 m/s"): at("~9.367", "~11.0023"),
    ("SLANTED_ACCELERATION", "Ball reaches v_x = 0 m/s"): at("10", "~9.75955"),
    ("SLANTED_ACCELERATION", "Ball reaches y = 0 m"): at("~7.531", "0"),
    ("THROWN_AT_A_WALL", "Ball reaches v_y = 0 m/s"): at("~7.485", "~11.0023"),
    ("THROWN_AT_A_WALL", "Ball reaches x = 10 m"): at("10", "~9.75955"),
    ("PASSING_SHIPS", "Ship A meets Ship B along x"): at("60", "0"),
    ("CROSSING_STRAIGHT_OVER", "Boat reaches y = 100 m"): at("0", "100"),
    ("BALL_FROM_A_MOVING_CART", "Ball reaches v_y = 0 m/s"): at("~1.9959", "~4.88991"),
    ("BALL_FROM_A_MOVING_CART", "Ball reaches y = 0 m"): at("~3.9918", "0"),
    ("CLIMB_IN_A_CROSSWIND", "Plane reaches z = 2000 m"): at("450", "150", "2000"),
    ("CLIMB_IN_A_CROSSWIND", "Plane reaches y = 300 m"): at("900", "300", "4000"),
    ("CATCH_ON_A_TRAIN", "Ball on the platform meets Catcher on the platform along x"): at(
        "4", "0"
    ),
    ("CATCH_ON_A_TRAIN", "Ball on the train meets Catcher on the train along x"): at("34", "0"),
    ("FIRED_BACKWARDS_FROM_A_TRAIN", "Ball fired backwards reaches y = 0 m"): at("0", "0"),
    ("FIRED_BACKWARDS_FROM_A_TRAIN", "Ball fired forwards reaches y = 0 m"): at("100", "0"),
    ("ONE_BALL_TWO_TRAINS", "Ball reaches y = 0 m"): at("10", "0"),
    ("HUYGENS_CENTRIFUGA", "Stone let fall reaches y = 0 m"): at("2", "0"),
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
    scene = presets.load(preset)
    assert scene.run(), f"{preset.key} never reached its stop"
    return scene


def components(figure):
    """A vector read from a snapshot, as plain numbers, one per axis."""
    return [component["value"] for component in figure["components"]]


def in_proportion(u, w):
    """Whether two vectors of plain numbers point along one line (either may be zero)."""
    return all(u[i] * w[j] == u[j] * w[i] for i in range(len(u)) for j in range(i + 1, len(u)))


def scenarios(preset):
    """The kinds of scenario a preset's scene is, read from the scene as loaded."""
    scene = presets.load(preset)
    bodies = readings.snapshot(scene)["objects"]
    found = {f"{scene.axes} axes"}
    found |= {f"{watch.kind} watch on axis {watch.axis}" for watch in scene.watches()}
    found |= {"several bodies"} if len(bodies) > 1 else set()
    if len({tuple(components(body["v"])) for body in bodies}) > 1:
        found.add(f"a relative velocity in {scene.axes} axes")
    found |= {"a scheduled change"} if scene.scheduled_changes() else set()
    if scene.stop is not None and not hasattr(scene.stop, "kind"):
        found.add("a stop at a time")
    found |= {"step sizes compared"} if preset.compare else set()
    accelerations = [components(body["a"]) for body in bodies]
    if not scene.scheduled_changes() and not any(any(a) for a in accelerations):
        found.add(f"constant velocity in {scene.axes} axes")
    for body, a in zip(bodies, accelerations):
        v = components(body["v"])
        if sum(1 for c in a if c != 0.0) >= 2:  # an acceleration along no axis
            found |= {"from rest, accelerated along a slant"} if not any(v) else set()
            if not in_proportion(v, a):
                found.add("an acceleration along no axis, across the velocity")
    return found


def test_the_presets_cover_every_kind_of_scenario_tier_1_can_model():
    keys = [preset.key for preset in TIER1]
    assert sorted(keys) == sorted(EXPECTED_EVENTS) and len(keys) == len(set(keys))
    assert len({preset.name for preset in presets.ALL}) == len(presets.ALL)
    covered = set()
    for preset in TIER1:
        assert presets.load(preset).axes == {"plane": 2, "solid": 3}[preset.view], preset.key
        covered |= scenarios(preset)
    assert covered == {
        "2 axes", "3 axes",
        "position watch on axis 0", "position watch on axis 1", "position watch on axis 2",
        "velocity watch on axis 0", "velocity watch on axis 1", "meeting watch on axis 0",
        "several bodies", "a relative velocity in 2 axes", "a relative velocity in 3 axes",
        "a scheduled change", "a stop at a time", "step sizes compared",
        "constant velocity in 2 axes", "constant velocity in 3 axes",
        "from rest, accelerated along a slant",
        "an acceleration along no axis, across the velocity",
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


def run_for(scene, steps):
    for _ in range(steps):
        scene.step()
    return scene


def distances(scene, first, second):
    """The distance between two bodies at every recorded step, as plain numbers."""
    one, two = scene.trace(first.id), scene.trace(second.id)
    return [
        sum((one.column("x", axis)[i] - two.column("x", axis)[i]) ** 2 for axis in (0, 1)) ** 0.5
        for i in range(len(one.time))
    ]


def test_every_chord_from_the_top_of_the_circle_takes_2s_along_a_straight_line():
    scene = run(presets.find_preset("GALILEOS_CHORDS"))

    assert len({occurrence.noticed.value for occurrence in scene.occurrences()}) == 1
    for body in scene.objects():
        trace = scene.trace(body.id)
        (x0, y0), (ax, ay) = ((trace.column(r, 0)[0], trace.column(r, 1)[0]) for r in "xa")
        for x, y in zip(trace.column("x", 0), trace.column("x", 1)):
            assert abs((x - x0) * ay - (y - y0) * ax) <= 1e-11  # on the line from the top along a


def test_the_chords_balls_lie_on_one_circle_through_the_top_half_g_t_squared_across():
    scene = presets.load(presets.find_preset("GALILEOS_CHORDS"))
    for moment, radius in (("0.5", "0.61376"), ("1", "2.45506"), ("1.5", "5.52388"), ("2", "9.82022")):
        centre = Vector(0.0 * METRE, decimal("19.6", METRE) - quoted(radius, METRE))
        for body in scene.objects():
            x, _ = scene.calculator_state(body.id, decimal(moment, SECOND))
            assert agrees((x - centre).magnitude(), quoted(radius, METRE)), (moment, body.name)


def test_the_slanted_acceleration_brings_the_ball_back_to_land_short_of_its_farthest():
    scene = run(presets.find_preset("SLANTED_ACCELERATION"))
    [ball] = scene.objects()
    top, farthest, landing = scene.occurrences()
    (x_farthest, _), (x_landing, v_landing) = (
        occurrence.state_windows[ball.id] for occurrence in (farthest, landing)
    )

    assert top.window.upper <= farthest.window.lower  # it tops out before its farthest along
    assert x_landing[0].upper < x_farthest[0].lower - 2.4  # and lands surely 2.4 m back
    assert v_landing[0].upper < 0.0  # moving back


def test_the_ball_reaches_the_wall_9_8m_up_already_falling_and_nothing_stops_it_there():
    scene = run(presets.find_preset("THROWN_AT_A_WALL"))
    [ball] = scene.objects()
    top, wall = scene.occurrences()
    _, v_at_wall = wall.state_windows[ball.id]

    assert top.window.upper <= wall.window.lower and v_at_wall[1].upper < 0.0
    scene.step()
    assert scene.reading(ball.id).x[0].lower > 10.0  # on through the wall: no collisions


def test_the_ships_are_level_along_x_at_10s_still_30m_apart_the_closest_they_come():
    scene = run_for(presets.load(presets.find_preset("PASSING_SHIPS")), 1000)
    ship_a, ship_b = scene.objects()
    seen = readings.relative(scene, of=ship_b.id, seen_from=ship_a.id)

    assert agrees(scene.time, decimal("10", SECOND))
    assert abs(seen["distance"]["value"] - 30.0) <= seen["distance"]["radius"]
    assert [c["value"] for c in seen["velocity"]["components"]] == [-12.0, 0.0]
    scene.run()
    gaps = distances(scene, ship_a, ship_b)
    assert min(gaps) == gaps[1000] == 30.0  # never nearer than when level
    assert set(scene.trace(ship_a.id).column("x", 1)) == {0.0}
    assert set(scene.trace(ship_b.id).column("x", 1)) == {30.0}
    assert vectors_agree(scene.reading(ship_a.id).x, at("120", "0"))
    assert vectors_agree(scene.reading(ship_b.id).x, at("0", "30"))


def test_heading_upstream_the_boat_lands_straight_across_moving_at_5m_per_s_from_the_float():
    scene = run(presets.find_preset("CROSSING_STRAIGHT_OVER"))
    float_, boat = scene.objects()
    seen = readings.relative(scene, of=boat.id, seen_from=float_.id)

    assert [c["value"] for c in seen["velocity"]["components"]] == [-3.0, 4.0]
    assert seen["speed"]["value"] == 5.0
    assert set(scene.trace(boat.id).column("x", 0)) == {0.0}  # never carried downstream


def test_the_ball_thrown_up_from_the_cart_lands_in_it_going_straight_up_and_down_from_it():
    scene = presets.load(presets.find_preset("BALL_FROM_A_MOVING_CART"))
    cart, ball = scene.objects()
    while not scene.stopped:
        seen = readings.relative(scene, of=ball.id, seen_from=cart.id)
        assert seen["velocity"]["components"][0]["value"] == 0.0
        assert seen["position"]["components"][0]["value"] == 0.0
        scene.step()

    carts, balls = scene.trace(cart.id), scene.trace(ball.id)
    assert carts.column("x", 0) == balls.column("x", 0) and carts.radii("x", 0) == balls.radii(
        "x", 0
    )
    _, landing = scene.occurrences()
    assert vectors_agree(landing.calculator_states[ball.id][0], at("~3.99176", "0"))
    assert agrees(scene.calculator_state(cart.id, landing.calculator)[0][0], quoted("3.99176", METRE))

    level = presets.load(presets.find_preset("BALL_FROM_A_MOVING_CART"))
    meeting = level.watch_meeting(ball.id, cart.id, axis=0)
    level.run()
    assert level.occurrences(meeting) == [] and level.calculator_moments(meeting) == []  # A0.19


def test_seen_from_the_balloon_the_plane_climbs_at_0_3_40_with_no_drift():
    scene = run(presets.find_preset("CLIMB_IN_A_CROSSWIND"))
    balloon, plane = scene.objects()
    seen = readings.relative(scene, of=plane.id, seen_from=balloon.id)

    assert [c["value"] for c in seen["velocity"]["components"]] == [0.0, 3.0, 40.0]
    assert abs(seen["speed"]["value"] - 40.112) < 0.0005
    assert agrees(scene.reading(plane.id).v.magnitude(), quoted("41.110", MS))
    across = seen["position"]["components"][0]
    assert abs(across["value"]) <= across["radius"]  # level with the balloon along x
    # The radii are the proven outward ends (F12b): the largest is the plane's along z at
    # 100 s, 4000 m, at 5.998e-10 m (the balloon's along x, 900 m, at 1.412e-10 m).
    for body in (balloon, plane):
        assert max(max(scene.trace(body.id).radii("x", axis)) for axis in range(3)) < 6e-10


# Each new explainer's Try line, run: the preset, changed by the Scene's own calls.


def test_try_a_chord_45_degrees_from_the_vertical_and_a_circle_four_times_as_tall():
    scene = presets.load(presets.find_preset("GALILEOS_CHORDS"))
    ball = scene.add_object(
        "Chord 45 degrees from the vertical",
        x=at("0", "19.6"),
        v=Vector2(0.0 * MS, 0.0 * MS),
        a=polar(
            decimal("9.820223", MS2) * cos(degrees(decimal("45", DIMENSIONLESS))),
            degrees(decimal("-45", DIMENSIONLESS)),
        ),
    )
    widest = scene.watch_position(ball.id, decimal("9.8", METRE), axis=1)
    scene.run()
    [occurrence] = scene.occurrences(widest)
    assert occurrence.validated and agrees(occurrence.window, quoted("1.99794", SECOND))
    assert vectors_agree(occurrence.calculator_states[ball.id][0], at("9.8", "9.8"))

    taller = presets.load(presets.find_preset("GALILEOS_CHORDS"))
    for watch in taller.watches():
        taller.unwatch(watch)
    for body, end in zip(taller.objects(), ("0", "19.6", "58.8")):
        taller.set_position(body.id, at("0", "78.4"))
        last = taller.watch_position(body.id, decimal(end, METRE), axis=1)
    taller.stop_when(last)
    taller.run()
    assert len(taller.occurrences()) == 3
    for occurrence in taller.occurrences():
        assert occurrence.validated and agrees(occurrence.calculator, quoted("3.99588", SECOND))


def test_try_the_slanted_ball_given_minus_10_along_lands_15m_behind_its_start():
    scene = presets.load(presets.find_preset("SLANTED_ACCELERATION"))
    [ball] = scene.objects()
    scene.set_acceleration(ball.id, Vector2(decimal("-10", MS2), decimal("-9.820223", MS2)))
    scene.run()
    expected = (("1.496911", at("~3.7654", "~11.0023")), ("1", at("5", "~9.78989")), ("2.993822", at("~-14.8766", "0")))
    for occurrence, (moment, place) in zip(scene.occurrences(), expected, strict=True):
        assert occurrence.validated and agrees(occurrence.calculator, quoted(moment, SECOND))
        assert vectors_agree(occurrence.calculator_states[ball.id][0], place)


def test_try_thrown_twice_as_fast_along_the_ball_reaches_the_wall_at_1s_still_rising():
    scene = presets.load(presets.find_preset("THROWN_AT_A_WALL"))
    [ball] = scene.objects()
    scene.set_velocity(ball.id, Vector2(decimal("10", MS), decimal("14.7", MS)))
    scene.run()
    [wall] = scene.occurrences()  # the top would come after the stop: no answer
    assert wall.validated and agrees(wall.calculator, decimal("1", SECOND))
    assert vectors_agree(wall.calculator_states[ball.id][0], at("10", "~9.78989"))
    assert wall.state_windows[ball.id][1][1].lower > 0.0  # surely still rising


def test_try_ship_b_turned_in_is_level_20m_away_but_closest_at_10_14s_19_931m():
    scene = presets.load(presets.find_preset("PASSING_SHIPS"))
    ship_a, ship_b = scene.objects()
    scene.set_velocity(ship_b.id, Vector2(decimal("-6", MS), decimal("-1", MS)))
    scene.run()
    [level] = scene.occurrences()
    assert level.validated and agrees(level.calculator, decimal("10", SECOND))
    gaps = distances(scene, ship_a, ship_b)
    closest = gaps.index(min(gaps))
    assert abs(gaps[1000] - 20.0) < 1e-9
    assert scene.trace(ship_a.id).time[closest] == pytest.approx(10.14)
    assert round(gaps[closest], 3) == 19.931


def test_try_heading_upstream_less_the_boat_lands_25m_downstream():
    scene = presets.load(presets.find_preset("CROSSING_STRAIGHT_OVER"))
    float_, boat = scene.objects()
    through_the_water = Vector2(decimal("-2", MS), decimal("4", MS))
    scene.set_velocity(boat.id, through_the_water + Vector2(decimal("3", MS), 0.0 * MS))
    scene.run()
    [bank] = scene.occurrences()
    assert bank.validated and agrees(bank.calculator, decimal("25", SECOND))
    assert vectors_agree(bank.calculator_states[boat.id][0], at("25", "100"))
    seen = readings.relative(scene, of=boat.id, seen_from=float_.id)
    assert [c["value"] for c in seen["velocity"]["components"]] == [-2.0, 4.0]


def test_try_the_braking_cart_stops_at_2m_and_the_ball_lands_2m_ahead_of_it():
    scene = presets.load(presets.find_preset("BALL_FROM_A_MOVING_CART"))
    cart, ball = scene.objects()
    scene.set_acceleration(cart.id, Vector2(decimal("-1", MS2), 0.0 * MS2))
    scene.run()
    _, landing = scene.occurrences()
    assert landing.validated and agrees(landing.calculator, quoted("1.99588", SECOND))
    ball_x, ball_v = landing.calculator_states[ball.id]
    cart_x, cart_v = scene.calculator_state(cart.id, landing.calculator)
    assert vectors_agree(ball_x, at("~3.99176", "0")) and vectors_agree(cart_x, at("~1.999992", "0"))
    assert vectors_agree(cart_v, Vector2(quoted("0.00412", MS), 0.0 * MS))
    assert vectors_agree(ball_v - cart_v, Vector2(quoted("1.99588", MS), decimal("-9.8", MS)))


def test_try_in_twice_the_wind_the_plane_is_300m_up_at_100s_1800m_downwind():
    scene = presets.load(presets.find_preset("CLIMB_IN_A_CROSSWIND"))
    balloon, plane = scene.objects()
    wind = Vector3(decimal("18", MS), 0.0 * MS, 0.0 * MS)
    scene.set_velocity(balloon.id, wind)
    scene.set_velocity(plane.id, Vector3(0.0 * MS, decimal("3", MS), decimal("40", MS)) + wind)
    scene.run()
    _, up = scene.occurrences()
    assert up.validated and agrees(up.calculator, decimal("100", SECOND))
    assert vectors_agree(up.calculator_states[plane.id][0], at("1800", "300", "4000"))
    seen = readings.relative(scene, of=plane.id, seen_from=balloon.id)
    assert [c["value"] for c in seen["velocity"]["components"]] == [0.0, 3.0, 40.0]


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
    positions = [text.find(section) for section in SECTIONS]  # the "### " headings, in order
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(
        r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE
    ), f"{preset.key} has no moment-by-moment paragraph"
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)

    built_by_hand = Scene()
    namespace = {
        "scene": built_by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        **{name: getattr(vector, name) for name in ("Vector", "Vector2", "Vector3")},
        **{name: getattr(angles, name) for name in ("degrees", "polar", "spherical", "cos", "sin")},
        "PI": angles.PI,
        "surface_pull": surface_pull,  # the planet's pull, as the language writes it
        "uniform_field_model_error": uniform_field_model_error,  # Stop 1: the field's own errors
        "turning_model_error": turning_model_error,
        "PER_SECOND": rate_law.PER_SECOND,  # A1.5 bent: a coupling is a rate
        "curvilinear": curvilinear,
        "helix": helix,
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


# --- the thought experiments ---------------------------------------------------------------


def relative_at(scene, of, seen_from):
    found = readings.relative(scene, of=of.id, seen_from=seen_from.id)
    return components(found["position"]), components(found["velocity"])


def stepped(scene, seconds):
    while scene.time.value < seconds - 1e-9:
        scene.step()
    return scene


def test_the_catch_on_the_train_seen_from_its_thrower_is_the_catch_on_the_platform():
    scene = presets.load(presets.find_preset("CATCH_ON_A_TRAIN"))
    named = {obj.name: obj for obj in scene.objects()}
    for _ in range(1000):
        scene.step()
        on_train = relative_at(scene, named["Ball on the train"], named["Thrower on the train"])
        on_platform = relative_at(
            scene, named["Ball on the platform"], named["Thrower on the platform"]
        )
        for train, platform in zip(on_train, on_platform):
            assert all(abs(t - p) < 1e-9 for t, p in zip(train, platform))
    assert [round(c, 9) for c in on_train[1]] == [4.0, -4.91]


def test_try_an_aircraft_cabin_catches_at_1s_and_a_braking_train_overshoots_its_catcher():
    scene = presets.load(presets.find_preset("CATCH_ON_A_TRAIN"))
    named = {obj.name: obj for obj in scene.objects()}
    cabin = Vector2(decimal("300", MS), 0.0 * MS)
    for name in ("Thrower on the train", "Catcher on the train"):
        scene.set_velocity(named[name].id, cabin)
    scene.set_velocity(
        named["Ball on the train"].id, cabin + Vector2(decimal("4", MS), decimal("4.91", MS))
    )
    scene.run()
    caught = next(
        o for o in scene.occurrences() if named["Ball on the train"].id in o.watch.object_ids
    )
    assert caught.validated and agrees(caught.calculator, decimal("1", SECOND))
    assert vectors_agree(caught.calculator_states[named["Ball on the train"].id][0], at("304", "0"))
    scene = presets.load(presets.find_preset("CATCH_ON_A_TRAIN"))
    named = {obj.name: obj for obj in scene.objects()}
    braking = Vector2(decimal("-3", MS2), 0.0 * MS2)
    for name in ("Thrower on the train", "Catcher on the train"):
        scene.set_acceleration(named[name].id, braking)
    scene.run()
    passed = next(
        o for o in scene.occurrences() if named["Ball on the train"].id in o.watch.object_ids
    )
    assert passed.validated and agrees(passed.calculator, quoted("0.7749", SECOND))
    height = passed.calculator_states[named["Ball on the train"].id][0][1]
    assert agrees(height, quoted("0.86", METRE))


def test_the_ball_fired_backwards_at_the_trains_speed_goes_straight_up_and_down():
    scene = run(presets.find_preset("FIRED_BACKWARDS_FROM_A_TRAIN"))
    cannon, back, ahead = scene.objects()
    trace = scene.trace(back.id)
    assert set(trace.column("x", 0)) == {0.0} and set(trace.column("v", 0)) == {0.0}
    stepped_back = scene.calculator_state(back.id, decimal("2", SECOND))[0]
    assert vectors_agree(stepped_back, at("0", "0"))
    assert vectors_agree(scene.calculator_state(cannon.id, decimal("2", SECOND))[0], at("50", "0"))
    assert vectors_agree(scene.calculator_state(ahead.id, decimal("2", SECOND))[0], at("100", "0"))


def test_try_fired_back_at_30m_per_s_it_lands_10m_behind():
    scene = presets.load(presets.find_preset("FIRED_BACKWARDS_FROM_A_TRAIN"))
    _, back, _ = scene.objects()
    scene.set_velocity(back.id, Vector2(decimal("-5", MS), decimal("9.82", MS)))
    scene.run()
    landing = scene.occurrences()[0]
    assert landing.validated and vectors_agree(
        landing.calculator_states[back.id][0], at("-10", "0")
    )


def test_one_ball_lands_in_the_steady_hand_and_1m_behind_the_speeding_one():
    scene = run(presets.find_preset("ONE_BALL_TWO_TRAINS"))
    steady, speeding, ball = scene.objects()
    [landing] = scene.occurrences()
    moment = landing.calculator
    assert agrees(moment, decimal("1", SECOND))
    ball_x = landing.calculator_states[ball.id][0]
    assert vectors_agree(ball_x - scene.calculator_state(steady.id, moment)[0], at("0", "0"))
    assert vectors_agree(ball_x - scene.calculator_state(speeding.id, moment)[0], at("-1", "0"))
    position, velocity = relative_at(scene, ball, speeding)
    assert abs(position[0] + 1.001) < 1e-9 and abs(velocity[0] + 2.002) < 1e-9


def test_try_a_braking_second_train_leaves_the_ball_1m_ahead():
    scene = presets.load(presets.find_preset("ONE_BALL_TWO_TRAINS"))
    _, speeding, ball = scene.objects()
    scene.set_acceleration(speeding.id, Vector2(decimal("-2", MS2), 0.0 * MS2))
    scene.run()
    [landing] = scene.occurrences()
    gap = (
        landing.calculator_states[ball.id][0]
        - scene.calculator_state(speeding.id, landing.calculator)[0]
    )
    assert vectors_agree(gap, at("1", "0"))


def test_coupled_by_hand_a_fast_ball_falling_at_8m_per_s2_lands_after_its_partner():
    scene = presets.load(presets.find_preset("SAME_UPWARD_SPEED"))
    slow, fast = scene.objects()
    scene.set_acceleration(fast.id, Vector2(0.0 * MS2, decimal("-8", MS2)))
    scene.clear_stop()
    scene.stop_at_time(decimal("4", SECOND))
    scene.run()
    landings = {o.watch.object_ids[0]: o for o in scene.occurrences()}
    assert agrees(landings[slow.id].calculator, quoted("2.99382", SECOND))
    assert agrees(landings[fast.id].calculator, decimal("3.675", SECOND))
    assert vectors_agree(landings[fast.id].calculator_states[fast.id][0], at("91.875", "0"))
