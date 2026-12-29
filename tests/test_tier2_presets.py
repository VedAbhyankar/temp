"""Tier 2's presets: a named scene for every kind of question Newton's three
laws answer about bodies moved by known, external forces.

Each is built by the Scene's public calls alone, runs to its stop with every
step checked on every axis, and every event it watches is validated where the
calculator puts it. The same 200 N push for 2 s speeds a 20 kg cart to 20 m/s
and a 1000 kg car to 0.4 m/s. A 1 kg block under 5 N reaches 10 m/s and 10 m
after 2 s, and under 10 N reaches 10 m/s after 1 s. The scenes on the ground
stand on the Earth, its real pull G M / r^2, 9.82022 m/s^2 at the ground. A 10 g
marble, a 2 kg and a 10 kg ball, weighing 0.0982016, 19.6403 and 98.2016 N 20 m
up, all land at 2.01823 s. A 5 kg cannonball pushed with 100 000 N for one 1 ms
step moves, from then on, at the velocity of a ball launched at 20 m/s and 45
degrees, 1 cm behind it: top at 1.44010 s, down 40.718 m away at 2.87971 s. A
puck with no force and a
sled held by two equal ropes keep their velocities exactly. 3 N east and 4 N
north give 1 kg 5 m/s^2; with 5 N back along that line a ring stays put. 520 N
against 500 N moves a crate as 20 N alone does, bit for bit. Skaters of 50 and
100 kg pushed apart by 200 N for 0.5 s move off at -2 and +1 m/s; pulling on
a rope with 30 N from 10 m apart they meet at 4.714045 s, 6.667 m from the
light one's start. On the Moon a 10 kg crate weighs 16.2421 N and 50 N still
gives it 5 m/s^2; from 5 m it lands at 2.48130 s. Launched together, 0.1 kg and
10 kg share one path; a 1 N wind drifts a 0.5 kg ball ten times as far as a
5 kg one as both fall; a 1 N crosswind moves a kicked 0.45 kg ball 9.2173 m to
the side. A 2 kg rocket with 50 N of thrust for 2 s tops out at 77.289 m at
5.09156 s and lands at 9.05904 s. A drone's rotors, set to its weight at 10 m,
hold it there; it climbs on at 5 m/s, a little faster as the pull weakens. A
1000 kg spacecraft fired forward, coasted and fired back comes to rest 150 m on
at 40 s.

Each has an explainer in the earlier tiers' form, whose code, run, builds the
very same scene, and whose every Try is run here.
"""

import ast
import functools
import inspect
import re

import math

import pytest

from simulation.presets.tier0_history import TIER0_HISTORY_PRESETS

from mathematics.core import quantity
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    agrees,
    decimal,
    quoted,
)
from mathematics.special import angles
from mathematics.geometry import vector
from mathematics.special.angles import degrees, polar
from mathematics.geometry.vector import Vector, Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.dynamics.closed_form import RESISTANCE
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene, ScheduledForce

TIER2 = [
    preset
    for preset in presets.ALL
    if (preset.tier == 2 or preset.key == "DIRECTIONAL_INERTIA") and preset not in TIER0_HISTORY_PRESETS
]  # the history presets: tests/test_tier0_history_presets.py; DIRECTIONAL_INERTIA is Tier 2's A2.21 bent, its program on Tier 5 (the integrator)
MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED


def at(*values):
    """A position given as decimal strings, exact or quoted ("~20.401")."""
    return Vector(
        *(quoted(v[1:], METRE) if v.startswith("~") else decimal(v, METRE) for v in values)
    )


def s(text):
    """A moment, exact ("2") or quoted ("~2.0203")."""
    return quoted(text[1:], SECOND) if text.startswith("~") else decimal(text, SECOND)


# Each event in the order the scene lists them: what the watch asks, the
# calculator's moment, and the watched body's position then, axis by axis.
EXPECTED_EVENTS = {
    "CART_AND_CAR": [
        ("Cart reaches v_x = 10 m/s", s("1"), at("5", "0")),
        ("Car reaches v_x = 0.2 m/s", s("1"), at("0.1", "4")),
    ],
    "BLOCK_PUSHED": [
        ("Block pushed twice as hard reaches v_x = 10 m/s", s("1"), at("5", "2")),
        ("Block reaches v_x = 10 m/s", s("2"), at("10", "0")),
    ],
    "MASSES_FALL_TOGETHER": [  # 1 and 2 m along, the pull leans back toward the centre
        ("10 g marble reaches y = 0 m", s("~2.01823"), at("0", "0")),
        ("2 kg ball reaches y = 0 m", s("~2.01823"), at("~1.00000", "0")),
        ("10 kg ball reaches y = 0 m", s("~2.01823"), at("~1.99999", "0")),
    ],
    "CANNON_PUSH": [
        ("Cannonball reaches v_y = 0 m/s", s("~1.44010"), at("~20.359", "~10.176")),
        ("Cannonball reaches y = 0 m", s("~2.87971"), at("~40.718", "0")),
        ("Launched ball reaches y = 0 m", s("~2.88021"), at("~40.732", "0")),
    ],
    "FIRST_LAW": [("Sled reaches v_x = 4 m/s", s("6"), at("13", "2"))],
    "FORCES_ADD": [
        ("Box reaches x = 6 m", s("2"), at("6", "8")),
        ("Box reaches y = 8 m", s("2"), at("6", "8")),
    ],
    "TUG_OF_WAR": [
        ("Crate pulled both ways reaches v_x = 1 m/s", s("5"), at("2.5", "0")),
        ("Crate pulled both ways reaches x = 10 m", s("10"), at("10", "0")),
    ],
    "SKATERS_PUSH_APART": [
        ("Light skater reaches v_x = -1 m/s", s("0.25"), at("-0.125", "0")),
        ("Heavy skater reaches v_x = 0.5 m/s", s("0.25"), at("1.0625", "0")),
    ],
    "SKATERS_WITHOUT_THE_THIRD_LAW": [
        ("Heavy skater reaches v_x = 0.5 m/s", s("0.25"), at("1.0625", "0")),
    ],
    "PAIR_PUSHES_ITSELF": [
        ("Rear cart reaches v_x = 2 m/s", s("1"), at("1", "0")),
        ("Front cart reaches x = 2 m", s("1"), at("2", "0")),
    ],
    "APPLE_IN_A_FALLING_ELEVATOR": [],
    "PULLED_TOGETHER": [
        ("Light skater meets Heavy skater along x", s("~4.714045"), at("~6.6667", "0")),
    ],
    "CRATE_ON_THE_MOON": [
        ("Pushed crate reaches v_x = 5 m/s", s("1"), at("2.5", "~4.1879")),
        ("Pushed crate reaches y = 0 m", s("~2.48130"), at("~15.392", "0")),
        ("Dropped crate reaches y = 0 m", s("~2.48130"), at("0", "0")),
    ],
    "MASSES_ON_ONE_PATH": [
        ("0.1 kg ball reaches y = 0 m", s("~2.88021"), at("~40.732", "0")),
        ("10 kg ball reaches y = 0 m", s("~2.88021"), at("~40.732", "0")),
    ],
    "WIND_ON_LIGHT_AND_HEAVY": [
        ("0.5 kg ball reaches y = 0 m", s("~2.01823"), at("~4.07325", "0")),
        ("5 kg ball reaches y = 0 m", s("~2.01823"), at("~0.407325", "0")),
    ],
    "CROSSWIND_KICK": [
        ("Kick in still air reaches y = 0 m", s("~2.88021"), at("~40.732", "0", "0")),
        ("Kick in a crosswind reaches y = 0 m", s("~2.88021"), at("~40.732", "0", "~9.2173")),
    ],
    "MODEL_ROCKET": [
        ("Rocket reaches y = 30.36 m", s("~2.00001"), at("0", "30.36")),
        ("Rocket reaches y = 30.36 m", s("~8.18311"), at("0", "30.36")),
        ("Rocket reaches v_y = 0 m/s", s("~5.09156"), at("0", "~77.289")),
        ("Rocket reaches y = 0 m", s("~9.05904"), at("0", "0")),
    ],
    "DOCKING": [
        ("Spacecraft reaches x = 100 m", s("25"), at("100", "0")),
        ("Spacecraft reaches v_x = 2.5 m/s", s("5"), at("6.25", "0")),
        ("Spacecraft reaches v_x = 2.5 m/s", s("35"), at("143.75", "0")),
    ],
    "HOVER": [("Drone reaches v_y = 2.5 m/s", s("3"), at("0", "11.25"))],
    "THIRD_LAW_SWITCHED_OFF": [],
    "WEIGHED_WITHOUT_WEIGHT": [],
    "HAMMER_AND_FEATHER": [
        ("Hammer reaches y = 0 m", s("~1.40363"), at("0", "0")),
        ("Feather reaches y = 0 m", s("~1.40363"), at("~0.3", "0")),
        ("Elephant reaches y = 0 m", s("~1.40363"), at("~3", "0")),
    ],
    "FALLING_ELEVATOR": [],
    "ARISTOTLES_WORLD": [],
    "DIRECTIONAL_INERTIA": [],
}

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Sources",
)


@functools.cache
def ran(key):
    """The preset's scene, run to its stop (shared: tests only read it)."""
    scene = presets.load(presets.find_preset(key))
    assert scene.run(), f"{key} never reached its stop"
    return scene


def loaded(key):
    return presets.load(presets.find_preset(key))


def bodies(scene):
    return {obj.name: obj for obj in scene.objects()}


def stepped_to(scene, seconds):
    """Steps the scene until its clock reads `seconds` (a decimal string)."""
    moment = decimal(seconds, SECOND)
    while scene.time.value < moment.value - 1e-9:
        scene.step()
    return scene


def column(scene, name, role, axis):
    trace = scene.trace(bodies(scene)[name].id)
    return list(trace.column(role, axis)), list(trace.radii(role, axis))


def force_pairs(scene):
    """Names under which two bodies carry equal and opposite forces."""
    found = set()
    massive = [obj for obj in scene.objects() if obj.mass is not None]
    for i, first in enumerate(massive):
        for second in massive[i + 1 :]:
            mine, theirs = scene.forces(first.id), scene.forces(second.id)
            for name in set(mine) & set(theirs):
                if vectors_agree(mine[name] + theirs[name], mine[name] * 0.0):
                    found.add(name)
    return found


# --- coverage and the events --------------------------------------------------------------


def test_the_presets_cover_every_kind_of_scene_tier_2_builds():
    keys = [preset.key for preset in TIER2]
    assert keys == list(EXPECTED_EVENTS) and len(keys) == len(set(keys))
    assert len({preset.name for preset in presets.ALL}) == len(presets.ALL)
    kinds = set()
    for preset in TIER2:
        scene = presets.load(preset)
        assert scene.axes == {"plane": 2, "solid": 3}[preset.view], preset.key
        masses = [obj.mass for obj in scene.objects()]
        assert any(mass is not None for mass in masses), f"{preset.key} has no body with a mass"
        kinds |= {watch.kind for watch in scene.watches()}
        kinds |= {f"{scene.axes} axes", "several bodies" if len(masses) > 1 else "one body"}
        field = scene.gravity is not None or scene.planet is not None
        kinds |= {"a field" if field else "no field"}
        kinds |= {"a stop at a watch" if hasattr(scene.stop, "kind") else "a stop at a time"}
        if any(mass is None for mass in masses):
            kinds.add("a body without a mass beside bodies with one")
        for change in scene.scheduled_changes():
            assert isinstance(change, ScheduledForce), preset.key  # never an acceleration
            kinds.add("a force ended" if change.force is None else "a force changed")
        if force_pairs(scene):
            kinds.add("a pair of forces")
        if any(len(scene.forces(obj.id)) > 1 for obj in scene.objects() if obj.mass is not None):
            kinds.add("several named forces on one body")
        for obj in scene.objects():
            if obj.mass is not None and field and scene.forces(obj.id):
                net = scene.net_force(obj.id)
                if all(c.lower <= 0.0 <= c.upper for c in net):
                    kinds.add("forces balancing a weight")
    assert kinds == {
        "position", "velocity", "meeting", "2 axes", "3 axes", "several bodies", "one body",
        "a field", "no field", "a stop at a watch", "a stop at a time",
        "a body without a mass beside bodies with one", "a force ended", "a force changed",
        "a pair of forces", "several named forces on one body", "forces balancing a weight",
    }  # fmt: skip


@pytest.mark.parametrize("preset", TIER2, ids=lambda preset: preset.key)
def test_every_preset_runs_to_its_stop_and_every_event_is_validated_where_expected(preset):
    scene = ran(preset.key)
    events = readings.event_rows(scene)

    assert [event["watch"] for event in events] == [
        label for label, _, _ in EXPECTED_EVENTS[preset.key]
    ]
    for event, occurrence, (_, moment, position) in zip(
        events, scene.occurrences(), EXPECTED_EVENTS[preset.key]
    ):
        assert event["validated"] is True, f"{event['watch']}: {event['reason']}"
        assert agrees(occurrence.calculator, moment)
        assert agrees(occurrence.window, moment)
        body = occurrence.watch.object_ids[0]
        x_window, _ = occurrence.state_windows[body]
        assert vectors_agree(x_window, position), event["watch"]
        x_calculator, _ = occurrence.calculator_states[body]
        assert vectors_agree(x_calculator, position), event["watch"]
    for obj in scene.objects():
        verdict = scene.agrees_with_calculator(obj.id)
        if scene.rule("A2.3").value != 0.0:  # A2.3 bent: the calculator's F = m a is withheld
            assert verdict is None
        else:
            assert verdict


# --- the explainers' claims ---------------------------------------------------------------


def test_one_push_gives_the_cart_fifty_times_the_cars_acceleration_and_each_keeps_its_speed():
    scene = loaded("CART_AND_CAR")
    cart, car = (scene.reading(obj.id) for obj in scene.objects())
    assert vectors_agree(cart.a, Vector2(decimal("10", MS2), 0.0 * MS2))
    assert vectors_agree(car.a, Vector2(decimal("0.2", MS2), 0.0 * MS2))
    assert agrees(cart.a[0] * cart.mass, car.a[0] * car.mass)  # 200 N on each

    scene = ran("CART_AND_CAR")
    cart, car = (scene.reading(obj.id) for obj in scene.objects())
    assert agrees(scene.time, decimal("3", SECOND))
    assert agrees(cart.v[0], decimal("20", MS)) and agrees(car.v[0], decimal("0.4", MS))
    assert agrees(cart.calculator_x[0], decimal("40", METRE))
    assert agrees(car.calculator_x[0], decimal("0.8", METRE))
    for obj in scene.objects():
        assert scene.forces(obj.id) == {} and scene.reading(obj.id).a[0].value == 0.0


def test_a_1kg_block_under_5N_reaches_10m_per_s_and_10m_after_2s_twice_the_push_twice_as_fast():
    scene = ran("BLOCK_PUSHED")
    block, harder = (scene.reading(obj.id) for obj in scene.objects())

    assert agrees(scene.time, decimal("2", SECOND))
    assert agrees(block.v[0], decimal("10", MS))
    assert agrees(block.calculator_x[0], decimal("10", METRE))
    assert agrees(block.x[0], decimal("10", METRE))  # 9.995 +- 0.005: Euler's lag, declared
    assert agrees(harder.v[0], decimal("20", MS))
    assert agrees(harder.calculator_x[0], decimal("20", METRE))


def test_a_marble_and_two_balls_weigh_in_proportion_to_their_mass_and_fall_as_one():
    scene = loaded("MASSES_FALL_TOGETHER")
    weights = [scene.weight(obj.id)[1] for obj in scene.objects()]  # m g, 20 m up
    for weight, figure in zip(weights, ("-0.0982016", "-19.6403", "-98.2016")):
        assert agrees(weight, quoted(figure, NEWTON))
    scene = ran("MASSES_FALL_TOGETHER")
    names = list(bodies(scene))
    for role in ("x", "v", "a"):
        values = [column(scene, name, role, 1)[0] for name in names]
        for other in values[1:]:  # 1 and 2 m along the pull leans toward the centre
            assert max(abs(p - q) for p, q in zip(values[0], other)) < 1e-11, role
    noticed = [o.noticed.value for o in scene.occurrences()]
    assert noticed[0] == noticed[1] == noticed[2] == pytest.approx(2.019)

    preset = presets.find_preset("MASSES_FALL_TOGETHER")
    coarse, fine = readings.compare_step_sizes(loaded(preset.key), preset.compare)
    for event in coarse["events"]:
        # the landing, 2.019 s, lies in the step ending at 2.02 s; the action's narrow range fires there (A10.9)
        assert event["noticed"]["value"] == pytest.approx(2.02) and event["validated"]
    assert all(event["validated"] for event in fine["events"])


def test_the_cannonball_pushed_for_one_step_moves_as_the_launched_ball_does_1cm_behind_it():
    scene = loaded("CANNON_PUSH")
    launched, ball = scene.objects()
    weight = scene.weight(ball.id)
    cannon = scene.forces(ball.id)["cannon"]
    assert vectors_agree(scene.net_force(ball.id), cannon + weight)
    assert launched.mass is None and ball.mass is not None

    scene.step()  # the push's one step
    assert scene.forces(ball.id) == {}  # the push is over: only the weight is left, where the ball now is
    assert vectors_agree(scene.net_force(ball.id), scene.weight(ball.id))
    pushed, given = scene.reading(ball.id), scene.reading(launched.id)
    # the launched ball's velocity at 1 ms, but for the planet's pull toward its centre over the cm the pushed ball
    # moved in the step: g x / R h and 2 g y / R h, about 1e-11 m/s
    assert all(abs(p.value - g.value) < 3e-11 for p, g in zip(pushed.v, given.v))
    # Stormer-Verlet moves it 1/2 a h^2 in the push's step (A10.9), as the calculator does (Euler moved it none)
    assert agrees(pushed.x[1], pushed.calculator_x[1])
    # The calculator: 1 cm up the barrel, at half the launched ball's average speed.
    assert agrees(pushed.calculator_x[0], given.calculator_x[0] * 0.5)
    assert agrees(pushed.calculator_x.magnitude(), quoted("0.0100", METRE))

    scene = ran("CANNON_PUSH")
    launched, ball = (scene.reading(obj.id) for obj in scene.objects())
    for given, pulled in zip(launched.v, ball.v):  # the ground's pull given, the real one felt
        assert abs(given.value - pulled.value) < 1e-4


def test_no_net_force_leaves_the_puck_and_the_sled_at_their_velocities_exactly():
    scene = stepped_to(loaded("FIRST_LAW"), "5")
    for name, speed in (("Puck", 3.0), ("Sled", 2.0)):
        velocity, radius = column(scene, name, "v", 0)
        assert set(velocity) == {speed} and set(radius) == {0.0}, name

    scene = ran("FIRST_LAW")
    puck, sled = (scene.reading(obj.id) for obj in scene.objects())
    assert puck.v[0].value == 3.0 and puck.v[0].radius == 0.0
    assert agrees(puck.x[0], decimal("24", METRE))
    assert agrees(sled.v[0], decimal("8", MS))
    assert agrees(sled.calculator_x[0], decimal("25", METRE))


def test_3N_east_and_4N_north_give_5m_per_s2_and_a_closed_triangle_of_forces_none():
    scene = loaded("FORCES_ADD")
    box, ring = scene.objects()
    acceleration = scene.reading(box.id).a
    assert vectors_agree(acceleration, Vector2(decimal("3", MS2), decimal("4", MS2)))
    assert agrees(acceleration.magnitude(), decimal("5", MS2))
    assert all(c.value == 0.0 and c.radius == 0.0 for c in scene.net_force(ring.id))

    scene = ran("FORCES_ADD")
    for axis, place in ((0, 6.0), (1, 0.0)):
        values, radii = column(scene, "Ring", "x", axis)
        assert set(values) == {place} and set(radii) == {0.0}  # it never moved


def test_520N_against_500N_moves_a_crate_as_20N_alone_does_bit_for_bit():
    scene = ran("TUG_OF_WAR")
    assert column(scene, "Crate pulled both ways", "x", 0) == column(
        scene, "Crate pulled by 20 N", "x", 0
    )
    crate = scene.objects()[0]
    assert vectors_agree(scene.net_force(crate.id), Vector2(decimal("20", NEWTON), 0.0 * NEWTON))


def test_skaters_pushed_apart_feel_one_push_and_move_off_at_minus_2_and_plus_1():
    scene = loaded("SKATERS_PUSH_APART")
    light, heavy = scene.objects()
    assert force_pairs(scene) == {"push"}
    assert len(scene.scheduled_changes()) == 2  # the pair ends together

    scene = ran("SKATERS_PUSH_APART")
    light, heavy = (scene.reading(obj.id) for obj in scene.objects())
    assert agrees(light.v[0], decimal("-2", MS)) and agrees(heavy.v[0], decimal("1", MS))
    assert agrees(light.v[0] * light.mass, -(heavy.v[0] * heavy.mass))  # 100 kg m/s each way
    assert agrees(light.calculator_x[0], decimal("-3.5", METRE))
    assert agrees(heavy.calculator_x[0], decimal("2.75", METRE))


def test_with_the_third_law_off_a_push_has_one_end_and_the_pair_gains_momentum():
    scene = ran("SKATERS_WITHOUT_THE_THIRD_LAW")
    light, heavy = (scene.reading(obj.id) for obj in scene.objects())
    assert agrees(light.x[0], decimal("0", METRE)) and agrees(light.v[0], decimal("0", MS))
    assert agrees(heavy.v[0], decimal("1", MS))  # 200 N for 0.5 s on 100 kg
    assert agrees(heavy.calculator_x[0], decimal("2.75", METRE))
    momentum = readings.system(scene)["momentum"]["components"][0]["value"]
    assert momentum == pytest.approx(100.0)  # the push's impulse, 200 N x 0.5 s
    assert scene.laws()["momentum"][0] is False

    scene = ran("PAIR_PUSHES_ITSELF")
    for obj in scene.objects():  # each cart 100 N forward on 50 kg, for 2 s
        assert agrees(scene.reading(obj.id).v[0], decimal("4", MS))
    momentum = readings.system(scene)["momentum"]["components"][0]["value"]
    assert momentum == pytest.approx(400.0)  # 200 kg m/s every second, from nothing


def test_skaters_pulling_on_a_rope_meet_two_thirds_of_the_way_from_the_light_one():
    scene = ran("PULLED_TOGETHER")
    [meeting] = scene.occurrences()
    light, heavy = (meeting.calculator_states[obj.id] for obj in scene.objects())
    assert agrees(light[0][0], quoted("6.6667", METRE)) and agrees(heavy[0][0], light[0][0])
    assert agrees(light[1][0], quoted("2.8284", MS)) and agrees(heavy[1][0], quoted("-1.4142", MS))


def test_a_crate_on_the_moon_weighs_16_2N_and_a_50N_push_still_gives_it_5m_per_s2():
    scene = loaded("CRATE_ON_THE_MOON")
    pushed, dropped = scene.objects()
    assert agrees(scene.weight(pushed.id)[1], quoted("-16.2421", NEWTON))
    assert agrees(scene.reading(pushed.id).a[0], decimal("5", MS2))
    scene.set_planet("earth")  # the same crate on the Earth
    assert agrees(scene.weight(pushed.id)[1], quoted("-98.2021", NEWTON))
    assert agrees(scene.reading(pushed.id).a[0], decimal("5", MS2))  # mass is not weight

    scene = ran("CRATE_ON_THE_MOON")
    pushed, dropped = (column(scene, name, "x", 1)[0] for name in ("Pushed crate", "Dropped crate"))
    assert max(abs(p - q) for p, q in zip(pushed, dropped)) < 1e-10  # the Moon's pull leans


def test_launched_masses_share_one_path_to_the_rounding_of_m_g_over_m():
    scene = ran("MASSES_ON_ONE_PATH")
    assert column(scene, "0.1 kg ball", "x", 0)[0] == column(scene, "10 kg ball", "x", 0)[0]
    light, heavy = (column(scene, name, "x", 1)[0] for name in ("0.1 kg ball", "10 kg ball"))
    # m g / m rounds once per step in each mass: the paths part by at most a few ulps of the highest height
    top = max(abs(height) for height in light + heavy)
    assert max(abs(p - q) for p, q in zip(light, heavy)) <= 4 * math.ulp(top)


def test_one_wind_drifts_the_light_ball_ten_times_as_far_and_does_not_touch_the_fall():
    scene = ran("WIND_ON_LIGHT_AND_HEAVY")
    light, heavy = (column(scene, name, "x", 1)[0] for name in ("0.5 kg ball", "5 kg ball"))
    assert max(abs(p - q) for p, q in zip(light, heavy)) < 1e-11  # farther along, more lean
    light, heavy = (o.calculator_states[o.watch.object_ids[0]][0][0] for o in scene.occurrences())
    assert agrees(light, heavy * 10.0)


def test_a_crosswind_moves_the_kick_sideways_and_nowhere_else():
    scene = ran("CROSSWIND_KICK")
    still, windy = (column(scene, name, "x", 0)[0] for name in ("Kick in still air",
                                                                 "Kick in a crosswind"))  # fmt: skip
    assert still == windy
    still, windy = (column(scene, name, "x", 1)[0] for name in ("Kick in still air",
                                                                 "Kick in a crosswind"))  # fmt: skip
    assert max(abs(p - q) for p, q in zip(still, windy)) < 1e-10  # across, the pull leans
    still, windy = (scene := loaded("CROSSWIND_KICK")).objects()  # side by side, at the kick
    assert vectors_agree(
        scene.net_force(windy.id) - scene.net_force(still.id),
        vector.Vector3(0.0 * NEWTON, 0.0 * NEWTON, decimal("1", NEWTON)),
    )


def test_the_model_rocket_burns_out_30_36m_up_at_30_36m_per_s_and_tops_out_at_77_289m():
    scene = loaded("MODEL_ROCKET")
    [rocket] = scene.objects()
    assert vectors_agree(scene.reading(rocket.id).a, Vector2(0.0 * MS2, quoted("15.1798", MS2)))
    reading = stepped_to(scene, "2").reading(rocket.id)
    assert agrees(reading.calculator_x[1], quoted("30.3596", METRE))
    assert agrees(reading.calculator_v[1], quoted("30.3596", MS))
    assert scene.forces(rocket.id) == {}  # burnt out: the weight alone
    assert vectors_agree(reading.a, Vector2(0.0 * MS2, quoted("-9.82013", MS2)))


def test_the_spacecraft_fired_forward_coasted_and_fired_back_rests_150m_on_at_40s():
    scene = ran("DOCKING")
    [craft] = scene.objects()
    changes = [
        (c.time.value, None if c.force is None else c.force[0].value)
        for c in scene.scheduled_changes()
    ]
    assert changes == [(10.0, None), (30.0, -500.0), (40.0, None)]
    reading = scene.reading(craft.id)
    assert agrees(scene.time, decimal("40", SECOND))
    assert agrees(reading.calculator_x[0], decimal("150", METRE))
    assert agrees(reading.x[0], decimal("150", METRE))
    assert agrees(reading.v[0], 0.0 * MS) and scene.forces(craft.id) == {}


def test_the_drone_hovers_at_10m_then_climbs_on_at_5m_per_s_a_little_faster_as_the_pull_weakens():
    scene = loaded("HOVER")
    [drone] = scene.objects()
    stepped_to(scene, "1")
    hovering = scene.reading(drone.id)
    assert agrees(hovering.x[1], decimal("10", METRE)) and hovering.x[1].radius < 1.3e-7
    net = scene.net_force(drone.id)[1]
    assert net.lower < 0.0 < net.upper  # its weight turned round: zero within G M's range
    scene.run()
    reading = scene.reading(drone.id)
    # 7.7e-5 m past 25 m: the pull weakens as it climbs (Stormer-Verlet's range, 2.9e-6 m, no longer holds 25 m)
    assert abs(reading.x[1].value - 25.000077) < 1e-6 and agrees(
        reading.v[1], quoted("5.00007", MS)
    )
    assert agrees(reading.calculator_x[1], decimal("25", METRE))
    assert scene.net_force(drone.id)[1].lower > 0.0  # 25 m up, the rotors outweigh its weight


# --- every Try ----------------------------------------------------------------------------


def unscheduled(scene, obj):
    for change in scene.scheduled_changes(obj.id):
        scene.unschedule(change)


def try_cart_and_car(scene):
    car = bodies(scene)["Car"]
    scene.set_force(car.id, "push", Vector2(decimal("10000", NEWTON), 0.0 * NEWTON))
    scene.run()
    assert agrees(scene.reading(car.id).v[0], decimal("20", MS))
    assert agrees(scene.reading(car.id).calculator_x[0], decimal("40", METRE))
    assert agrees(scene.occurrences()[1].calculator, decimal("0.02", SECOND))


def try_block_pushed(scene):
    harder = bodies(scene)["Block pushed twice as hard"]
    scene.set_mass(harder.id, decimal("2", KILOGRAM))
    scene.run()
    assert [o.noticed.value for o in scene.occurrences()] == pytest.approx([2.0, 2.0])
    assert agrees(scene.occurrences()[0].calculator, decimal("2", SECOND))


def try_masses_fall_together(scene):
    heavy = bodies(scene)["10 kg ball"]
    scene.set_mass(heavy.id, decimal("1000", KILOGRAM))
    scene.run()
    assert all(o.noticed.value == pytest.approx(2.019) for o in scene.occurrences())


def try_cannon_push(scene):
    ball = bodies(scene)["Cannonball"]
    scene.set_force(
        ball.id, "cannon", polar(decimal("10000", NEWTON), degrees(decimal("45", DIMENSIONLESS)))
    )
    unscheduled(scene, ball)
    scene.schedule_force(ball.id, decimal("0.01", SECOND), "cannon", None)
    scene.run()
    top, landing, _ = scene.occurrences()
    assert agrees(top.calculator, quoted("1.44010", SECOND))
    assert vectors_agree(top.calculator_states[ball.id][0], at("~20.295", "~10.112"))
    assert agrees(landing.calculator, quoted("2.87520", SECOND))
    assert agrees(landing.calculator_states[ball.id][0][0], quoted("40.591", METRE))


def try_first_law(scene):
    sled = bodies(scene)["Sled"]
    scene.schedule_force(sled.id, decimal("5", SECOND), "rope ahead", None)
    scene.run()
    assert scene.occurrences() == []
    assert agrees(scene.reading(sled.id).x[0], decimal("16", METRE))
    assert agrees(scene.reading(sled.id).v[0], decimal("2", MS))


def try_forces_add(scene):
    ring = bodies(scene)["Ring"]
    scene.set_force(ring.id, "back", None)
    scene.run()
    box = bodies(scene)["Box"]
    shift = at("6", "0")
    assert vectors_agree(scene.reading(ring.id).x, scene.reading(box.id).x + shift)
    assert vectors_agree(scene.calculator_state(ring.id, decimal("2", SECOND))[0], at("12", "8"))


def try_tug_of_war(scene):
    crate = bodies(scene)["Crate pulled both ways"]
    scene.set_force(crate.id, "east team", Vector2(decimal("1520", NEWTON), 0.0 * NEWTON))
    scene.set_force(crate.id, "west team", Vector2(decimal("-1500", NEWTON), 0.0 * NEWTON))
    scene.run()
    assert column(scene, "Crate pulled both ways", "x", 0) == column(
        scene, "Crate pulled by 20 N", "x", 0
    )


def try_skaters_push_apart(scene):
    for change in scene.scheduled_changes():
        scene.unschedule(change)
    light, heavy = scene.objects()
    scene.schedule_force_pair(heavy.id, light.id, decimal("1", SECOND), "push", None)
    scene.run()
    assert agrees(scene.reading(light.id).v[0], decimal("-4", MS))
    assert agrees(scene.reading(heavy.id).v[0], decimal("2", MS))
    assert agrees(scene.reading(light.id).calculator_x[0], decimal("-6", METRE))
    assert agrees(scene.reading(heavy.id).calculator_x[0], decimal("4", METRE))


def try_skaters_without_the_third_law(scene):
    scene.set_third_law(True)  # the box ticked again: the light skater is pushed back
    light, heavy = scene.objects()
    scene.run()
    assert agrees(scene.reading(light.id).v[0], decimal("-2", MS))
    assert agrees(scene.reading(heavy.id).v[0], decimal("1", MS))


def try_pair_pushes_itself(scene):
    scene.set_third_law(True)  # each cart's push and the other's reaction: zero on each
    scene.run()
    for obj in scene.objects():
        assert agrees(scene.reading(obj.id).v[0], decimal("0", MS))
    assert scene.occurrences() == []


def try_apple_in_a_falling_elevator(scene):
    scene.set_fictitious_forces(False)  # uncounted: the laws fail by the elevator's -A
    for row in scene.frame_view():
        assert not row["holds"] and row["unexplained"][1].value == pytest.approx(9.8199, abs=1e-4)
    scene.set_fictitious_forces(True)
    elevator, apple = scene.objects()
    scene.set_force(elevator.id, "cable", Vector(0.0 * NEWTON, decimal("11780", NEWTON)))
    for _ in range(3):
        scene.step()
    lift, fruit = scene.frame_view()
    assert lift["holds"] and fruit["holds"]
    assert fruit["a"][1].value == pytest.approx(-11.78, abs=0.01)  # g and the cable's 1.96 m/s^2


def try_pulled_together(scene):
    for obj in scene.objects():
        scene.set_mass(obj.id, decimal("75", KILOGRAM))
    scene.run()
    [meeting] = scene.occurrences()
    assert agrees(meeting.calculator, decimal("5", SECOND))
    for x, v in meeting.calculator_states.values():
        assert agrees(x[0], decimal("5", METRE)) and agrees(abs(v[0]), decimal("2", MS))


def try_crate_on_the_moon(scene):
    scene.set_planet("earth")
    pushed = bodies(scene)["Pushed crate"]
    assert agrees(scene.weight(pushed.id)[1], quoted("-98.2021", NEWTON))
    scene.run()
    five, landing, _ = scene.occurrences()
    assert agrees(five.calculator, decimal("1", SECOND)) and five.validated
    assert agrees(landing.calculator, quoted("1.00911", SECOND))
    assert agrees(landing.calculator_states[pushed.id][0][0], quoted("2.546", METRE))


def try_masses_on_one_path(scene):
    for obj in scene.objects():
        scene.set_velocity(obj.id, polar(decimal("20", MS), degrees(decimal("60", DIMENSIONLESS))))
    scene.run()
    for occurrence in scene.occurrences():
        assert agrees(occurrence.calculator, quoted("3.52752", SECOND))
        x, _ = occurrence.calculator_states[occurrence.watch.object_ids[0]]
        assert agrees(x[0], quoted("35.275", METRE))


def try_wind_on_light_and_heavy(scene):
    heavy = bodies(scene)["5 kg ball"]
    scene.set_force(heavy.id, "wind", Vector2(decimal("10", NEWTON), 0.0 * NEWTON))
    scene.run()
    for occurrence in scene.occurrences():
        x, _ = occurrence.calculator_states[occurrence.watch.object_ids[0]]
        assert agrees(x[0], quoted("4.0733", METRE))


def try_crosswind_kick(scene):
    windy = bodies(scene)["Kick in a crosswind"]
    scene.set_mass(windy.id, decimal("0.9", KILOGRAM))
    scene.run()
    x, _ = scene.occurrences()[1].calculator_states[windy.id]
    assert agrees(x[2], quoted("4.6087", METRE))


def try_model_rocket(scene):
    rocket = bodies(scene)["Rocket"]
    scene.set_mass(rocket.id, decimal("4", KILOGRAM))
    scene.run()
    top, landing = scene.occurrences()  # 30.36 m is never reached
    assert agrees(top.calculator, quoted("2.54577", SECOND))
    assert agrees(top.calculator_states[rocket.id][0][1], quoted("6.822", METRE))
    assert agrees(landing.calculator, quoted("3.72450", SECOND))


def try_docking(scene):
    craft = bodies(scene)["Spacecraft"]
    for change in scene.scheduled_changes(craft.id)[1:]:
        scene.unschedule(change)
    backward = Vector2(decimal("-500", NEWTON), 0.0 * NEWTON)
    scene.schedule_force(craft.id, decimal("50", SECOND), "thruster", backward)
    scene.schedule_force(craft.id, decimal("60", SECOND), "thruster", None)
    scene.stop_at_time(decimal("60", SECOND))
    scene.run()
    assert agrees(scene.occurrences()[2].calculator, decimal("55", SECOND))
    assert agrees(scene.reading(craft.id).calculator_x[0], decimal("250", METRE))
    assert agrees(scene.reading(craft.id).v[0], 0.0 * MS)


def try_hover(scene):
    drone = bodies(scene)["Drone"]
    burst = scene.scheduled_changes(drone.id)[0]
    scene.unschedule(burst)
    sink = -scene.weight(drone.id) - Vector2(0.0 * NEWTON, decimal("5", NEWTON))
    scene.schedule_force(drone.id, decimal("2", SECOND), "rotors", sink)
    scene.run()
    reading = scene.reading(drone.id)
    assert scene.occurrences() == []  # the 2.5 m/s watch is never answered
    assert agrees(reading.calculator_x[1], decimal("-5", METRE))
    # 7.7e-5 m past -5 m, as the climb's: Stormer-Verlet's range (2.9e-6 m) no longer holds -5 m
    assert abs(reading.x[1].value + 5.000077) < 1e-6
    assert agrees(reading.v[1], quoted("-5.00007", MS))  # its weight at 10 m held, deeper down


# --- the thought experiments --------------------------------------------------------------


def pair_centre(scene, heavy, light):
    """The centre of mass of two bodies along x, from their readings."""
    first, second = scene.reading(heavy.id), scene.reading(light.id)
    return (first.x[0] * first.mass + second.x[0] * second.mass) / (first.mass + second.mass)


def law_rows(scene):
    return {row["law"]: row for row in readings.laws(scene)}


def test_a_one_sided_push_drives_its_pair_while_the_honest_pair_keeps_its_centre():
    scene = ran("THIRD_LAW_SWITCHED_OFF")
    named = bodies(scene)
    honest = (named["Heavy puck, honest pair"], named["Light puck, honest pair"])
    one_sided = (named["Heavy puck, one-sided pair"], named["Light puck, one-sided pair"])
    momenta = {
        obj.id: scene.reading(obj.id).v * scene.reading(obj.id).mass for obj in named.values()
    }
    nothing = Vector2(0.0 * (KILOGRAM * MS), 0.0 * (KILOGRAM * MS))
    assert vectors_agree(momenta[honest[0].id] + momenta[honest[1].id], nothing)
    total = momenta[one_sided[0].id] + momenta[one_sided[1].id]
    assert agrees(total[0] / KILOGRAM, decimal("6", MS))
    third = decimal("1", METRE) / decimal("3", DIMENSIONLESS)
    assert agrees(pair_centre(scene, *honest), third)
    assert abs(pair_centre(scene, *honest).value - third.value) < 1e-12  # Euler's lags cancel
    centre = pair_centre(scene, *one_sided)
    assert agrees(centre, decimal("16", METRE) / decimal("3", DIMENSIONLESS))
    # Stormer-Verlet steps a force constant over the step exactly (A10.9): 16/3 m, not Euler's lagged 5.32333 m
    assert abs(centre.value - 16.0 / 3.0) < 1e-12 and centre.radius < 1e-9
    momentum = law_rows(scene)["momentum"]
    assert momentum["verdict"] == "changes, as the environment allows" and not momentum["expected"]
    assert abs(momentum["broken_at"]["value"] - 0.01) < 1e-12


def test_the_mass_ratio_is_the_inverse_ratio_of_the_velocities_whatever_the_spring():
    scene = ran("WEIGHED_WITHOUT_WEIGHT")
    named = bodies(scene)

    def ratio(first, second):
        return -scene.reading(named[first].id).v[0] / scene.reading(named[second].id).v[0]

    for spring in ("A", "B"):
        found = ratio(f"Standard kilogram, spring {spring}", f"Unknown body, spring {spring}")
        assert agrees(found, decimal("3.7", DIMENSIONLESS)) and found.radius < 1e-13, spring
    assert agrees(
        ratio("Unknown body, spring C", "Second unknown, spring C"), decimal("2", DIMENSIONLESS)
    )
    assert agrees(
        ratio("Standard kilogram, spring D", "Second unknown, spring D"),
        decimal("7.4", DIMENSIONLESS),
    )
    for name, speed in (
        ("Standard kilogram, spring A", "5"),
        ("Standard kilogram, spring B", "10"),
    ):
        assert agrees(scene.reading(named[name].id).v[0], decimal(speed, MS)), name
    standard = scene.reading(named["Standard kilogram, spring A"].id)
    # Stormer-Verlet steps a force constant over the step exactly (A10.9): 9.25 m, not Euler's 9.225 +- 0.025 m
    assert abs(standard.x[0].value - 9.25) < 1e-9 and standard.x[0].radius < 1e-9
    assert agrees(standard.calculator_x[0], decimal("9.25", METRE))
    assert "spring" in force_pairs(loaded("WEIGHED_WITHOUT_WEIGHT"))


def test_newtons_eotvos_ratio_for_the_hammer_and_the_feather_meets_both_tests():
    preset = presets.find_preset("HAMMER_AND_FEATHER")
    scene = loaded(preset.key)
    for name, newtons in (("Hammer", "2.14396"), ("Feather", "0.0487265"), ("Elephant", "9745.3")):
        assert agrees(-scene.weight(bodies(scene)[name].id)[1], quoted(newtons, NEWTON)), name
    pendulums, row = readings.evidence(scene, preset)
    assert pendulums["label"] == "Newton's pendulums, eta" and pendulums["verdict"] == "allowed"
    assert pendulums["sigma"] is None and pendulums["basis"] == "upper limit"
    assert pendulums["measured"]["value"] == 1e-3 and pendulums["separation"] < 1e-12
    assert row["verdict"] == "agrees" and row["statistical"]
    # The prediction's radius is the proven outward end (F12b): 1.2304e-15 measured.
    assert abs(row["prediction"]["value"]) <= row["prediction"]["radius"] < 1.3e-15
    assert abs(row["sigma"]["value"] - 2.7459e-15) < 1e-19 and 0.59 < row["separation"] < 0.6
    scene = ran(preset.key)
    assert len({o.noticed.value for o in scene.occurrences()}) == 1  # one step lands all three


def test_the_apple_floats_beside_the_passenger_but_for_the_tides():
    scene = ran("FALLING_ELEVATOR")
    named = bodies(scene)
    seen = readings.relative(scene, of=named["Apple"].id, seen_from=named["Passenger"].id)
    position = [c["value"] for c in seen["position"]["components"]]
    velocity = seen["velocity"]["components"]
    assert abs(position[0] - 0.79999014) < 1e-8 and abs(position[1] - 1.00002466) < 1e-8
    assert abs(velocity[0]["value"] + 4.93226e-6) < 1e-11
    assert velocity[1]["value"] - velocity[1]["radius"] > 0.0  # drifting up, clear of zero
    assert agrees(scene.reading(named["Cab"].id).calculator_x[1], quoted("21.4407", METRE))


def try_third_law_switched_off(scene):
    named = bodies(scene)
    for name in ("Heavy puck, one-sided pair", "Light puck, one-sided pair"):
        scene.remove_object(named[name].id)
    scene.run()
    rows = law_rows(scene)
    assert [rows[law]["verdict"] for law in ("energy", "momentum", "angular momentum")] == [
        "changes, as the environment allows", "kept", "kept",
    ]  # fmt: skip
    assert agrees(scene_energy(scene), decimal("27", NEWTON * METRE))
    scene = loaded("THIRD_LAW_SWITCHED_OFF")
    pushed = bodies(scene)["Light puck, one-sided pair"]
    unscheduled(scene, pushed)
    scene.schedule_force(pushed.id, decimal("0.5", SECOND), "spring", None)
    scene.run()
    assert agrees(scene.reading(pushed.id).v[0], decimal("3", MS))
    momentum = readings.system(scene)["momentum"]["components"][0]
    assert abs(momentum["value"] - 3.0) <= momentum["radius"] + 1e-12


def scene_energy(scene):
    found = readings.system(scene)["mechanical"]
    return quantity.Quantity(found["value"], NEWTON * METRE, found["radius"])


def try_weighed_without_weight(scene):
    named = bodies(scene)
    standard, unknown = named["Standard kilogram, spring A"], named["Unknown body, spring A"]
    scene.set_force_pair(
        standard.id, unknown.id, "spring", Vector2(decimal("25", NEWTON), 0.0 * NEWTON)
    )
    scene.run()
    assert agrees(scene.reading(standard.id).v[0], decimal("12.5", MS))
    assert abs(scene.reading(unknown.id).v[0].value + 3.378378378) < 1e-9
    scene = loaded("WEIGHED_WITHOUT_WEIGHT")
    named = bodies(scene)
    standard, unknown = named["Standard kilogram, spring A"], named["Unknown body, spring A"]
    scene.set_mass(unknown.id, decimal("3.71", KILOGRAM))
    scene.run()
    assert abs(scene.reading(unknown.id).v[0].value + 1.347708895) < 1e-9
    found = -scene.reading(standard.id).v[0] / scene.reading(unknown.id).v[0]
    assert agrees(found, decimal("3.71", DIMENSIONLESS))


def try_hammer_and_feather(scene):
    feather = bodies(scene)["Feather"]
    scene.set_force(feather.id, "extra pull", Vector2(0.0 * NEWTON, decimal("-0.000487", NEWTON)))
    scene.run()
    hammer, early, _ = scene.occurrences()
    assert agrees(early.calculator, quoted("1.39667", SECOND))
    # the step ending at 1.397 s holds the calculator's 1.39667 s; the action's narrow range fires there
    assert early.noticed.value == pytest.approx(1.397) and hammer.noticed.value == pytest.approx(
        1.404
    )
    scene = loaded("HAMMER_AND_FEATHER")
    scene.set_planet("earth")
    scene.run()
    for occurrence in scene.occurrences():
        assert occurrence.validated and agrees(occurrence.calculator, quoted("0.57084", SECOND))


def try_falling_elevator(scene):
    named = bodies(scene)
    scene.set_force(
        named["Apple"].id, "extra pull", Vector2(0.0 * NEWTON, decimal("-0.01964", NEWTON))
    )
    scene.run()
    seen = readings.relative(scene, of=named["Apple"].id, seen_from=named["Passenger"].id)
    # 1.00002466 m less 1/2 (0.0982 m/s^2) (4 s)^2: exact under Stormer-Verlet (Euler lagged to 0.21481 m)
    assert abs(seen["position"]["components"][1]["value"] - 0.21442) < 1e-5
    assert abs(seen["velocity"]["components"][1]["value"] + 0.39279) < 1e-5
    scene = loaded("FALLING_ELEVATOR")
    named = bodies(scene)
    scene.schedule_field("planet", decimal("2", SECOND), False)
    scene.run()
    for obj in named.values():
        assert agrees(scene.reading(obj.id).v[1], quoted("-19.6399", MS))
    seen = readings.relative(scene, of=named["Apple"].id, seen_from=named["Passenger"].id)
    assert abs(seen["position"]["components"][1]["value"] - 1.0000185) < 1e-6
    assert all(row["verdict"] == "kept" for row in readings.laws(scene))


def try_aristotles_world(scene):
    scene.run()
    named = bodies(scene)
    for name, height, speed in (
        ("Light stone", "6.07192", "-0.98202"),
        ("Heavy stone", "2.14384", "-1.96404"),
    ):
        reading = scene.reading(named[name].id)
        assert agrees(reading.x[1], quoted(height, METRE))
        assert agrees(reading.v[1], quoted(speed, MS))
        # the throw is gone; the pull's lean of 1 m / 6371 km leaves 0.3 μm/s across at x = 1 m
        assert abs(reading.v[0].value) < 4e-7


def try_directional_inertia(scene):
    scene.run()
    place = scene.reading(bodies(scene)["At 45 degrees"].id).x
    assert vectors_agree(place, Vector2(quoted("1.41421", METRE), quoted("-1.05719", METRE)))


TRIES = {
    name[len("try_") :].upper(): function
    for name, function in list(globals().items())
    if name.startswith("try_")
}


@pytest.mark.parametrize("preset", TIER2, ids=lambda preset: preset.key)
def test_every_try_does_what_its_explainer_says(preset):
    scene = presets.load(preset)
    TRIES[preset.key](scene)
    assert all(o.validated for o in scene.occurrences())


# --- how the presets are made -------------------------------------------------------------


@pytest.mark.parametrize("preset", TIER2, ids=lambda preset: preset.key)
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


def scheduled(scene):
    return [
        (c.time.value, c.object_id, c.name, None if c.force is None else [f.value for f in c.force])
        for c in scene.scheduled_changes()
    ]


@pytest.mark.parametrize("preset", TIER2, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_the_guide_shows_its_program(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(
        r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE
    ), f"{preset.key} has no moment-by-moment paragraph"
    from tests.explainer_format import shows_its_program

    assert shows_its_program(preset), f"{preset.key}: the Guide shows no program in place of the recipe"


def test_tier_2s_explainers_cite_only_the_verified_sources():
    allowed = (
        "MIT 8.01 Fall 1999 (Lewin)",
        "*Principia* (1687)",
        "*The Nature of Code*",
        "NASA NSSDC",
        "The spec's",
    )
    for preset in TIER2:
        sources = preset.explainer.split("### Sources", 1)[1]
        assert any(name in sources for name in allowed), preset.key
        for lecture in re.findall(r"Lecture (\d+)", sources):
            assert lecture in ("4", "6", "7"), (preset.key, lecture)
