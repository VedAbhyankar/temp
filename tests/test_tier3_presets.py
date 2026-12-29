"""Tier 3's presets: a named scene for every kind of question work, energy and
power answer, each read from a run that energy never drives.

Each is built by the Scene's public calls alone, runs to its stop with every
step checked, and every event it watches is validated where the calculator puts
it. At every stop the work each force did agrees with the kinetic energy its
body gained (the work-energy theorem, read by readings.work_done); where the
weight alone acts, kinetic plus potential energy holds its starting value in
range at every recorded step.

The presets near the ground stand on the Earth's real pull, G M / r^2, 9.82022
m/s^2 at the ground (A5.27); the Euler drift and the zero of potential keep a
uniform field, the condition of their derivations. A 2 kg ball dropped from 20 m
keeps 392.81 J and lands with all of it as kinetic energy. A 1 kg ball falling from 490 m gains 1/2 m g^2 t dt it should
not have under forward Euler: 48.02 J by 10 s at 0.1 s steps, 24.01 J at
0.05 s, 4.802 J at 0.01 s and 0.4802 J at 1 ms, its range always holding the
4802 J it started with. 5 N on 1 kg for 2 s does 50 J, the kinetic energy
gained, at 50 W at the end. A ball thrown up at 14.7 m/s has its 108.045 J all
potential at = the top and all kinetic again when it lands; one launched at 45
degrees keeps 100 J of kinetic energy at the top, 1/2 m v_x^2, where the
weight's power changes sign. Balls thrown from a 30 m cliff at 15 m/s down,
level and up land at 28.513 m/s, at three times. The weight does m g h on a
dropped ball and on one thrown level, the same work by two paths. A 2 N push
across a 10 m/s glide does 50 J, 2 N over the 25 m it moves sideways, not 2 N
over the 55.9 m it moves. A car driven by 2000 N reaches 40 kW and 200 kJ in
10 s. A rocket's thrust does 1520 J, all of which it lands with. 5000 N of
braking takes a car's 200 kJ in 40 m. 5 N for 2 s and 20 N for 0.5 s each do
50 J, at a quarter and four times the power. Skaters pushed apart by equal
forces have 100 J and 50 J of work done on them. Potential energies measured
from one origin stay 392 J apart while the work and the kinetic energies are
the same. A 10 kg ball has five times the energy of a 2 kg one and the same
speed. Three kicks in three directions land at 20 m/s each. A drone's slanted
thrust does 198 J along three axes, which it lands with. The presets between
them cover every kind of scenario Tier 3 can model, computed from the scenes
themselves, and every "Try" line of the explainers is run here too.

Each has an explainer in Tier 1's form, whose code, run, builds the very same
scene.
"""

import ast
import functools
import inspect
import re

import pytest

from simulation.presets.tier0_history import TIER0_HISTORY_PRESETS
from mathematics.core import quantity
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
    decimal,
    quoted,
)
from mathematics.special import angles
from mathematics.geometry import vector
from mathematics.special.angles import degrees, polar, spherical
from mathematics.geometry.vector import Vector, Vector2, Vector3
from mathematics.geometry.vector import agrees as vectors_agree
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.energy import energy as energies
from mathematics.core.units_energy import JOULE, WATT
from simulation import presets, run_cache
from simulation.observables import readings
from simulation.presets.tier3 import TIER3_PRESETS
from simulation.presets.tier3_history import TIER3_HISTORY_PRESETS
from simulation.presets.tier3_thought import TIER3_THOUGHT_PRESETS
from simulation.scene import Scene

TIER3 = list(TIER3_PRESETS)  # the tier's presets; the thought experiments are tested below
THOUGHT = list(TIER3_THOUGHT_PRESETS)
EVERY = TIER3 + THOUGHT
MS = METRE_PER_SECOND


def at(*values):
    """A position given as decimal strings, exact or quoted ("~20.408")."""
    return Vector(
        *(quoted(v[1:], METRE) if v.startswith("~") else decimal(v, METRE) for v in values)
    )


# The calculator's moment for each event, exact or quoted.
EXPECTED_EVENTS = {
    "DROP_ENERGY": [("Ball reaches y = 0 m", quoted("2.01823", SECOND))],
    "EULER_ENERGY_DRIFT": [],
    "BLOCK_WORK": [("Block reaches v_x = 5 m/s", decimal("1", SECOND))],
    "THROWN_UP_ENERGY": [
        ("Ball reaches v_y = 0 m/s", quoted("1.49691", SECOND)),
        ("Ball reaches y = 0 m", quoted("2.99382", SECOND)),
    ],
    "LAUNCH_ENERGY": [
        ("Ball reaches v_y = 0 m/s", quoted("1.44010", SECOND)),
        ("Ball reaches y = 0 m", quoted("2.88021", SECOND)),
    ],
    "SAME_SPEED_ANY_DIRECTION": [
        ("Thrown down reaches y = 0 m", quoted("1.82338", SECOND)),
        ("Thrown level reaches y = 0 m", quoted("2.47182", SECOND)),
        ("Thrown up reaches y = 0 m", quoted("3.35086", SECOND)),
    ],
    "WORK_BY_WEIGHT": [
        ("Dropped ball reaches y = 0 m", quoted("2.01823", SECOND)),
        ("Thrown ball reaches y = 0 m", quoted("2.01823", SECOND)),
    ],
    "SIDEWAYS_WORK": [("Probe reaches v_y = 5 m/s", decimal("4.5", SECOND))],
    "CAR_POWER": [("Car reaches v_x = 10 m/s", decimal("5", SECOND))],
    "ROCKET_WORK": [
        ("Rocket reaches v_y = 0 m/s", quoted("5.09156", SECOND)),
        ("Rocket reaches y = 0 m", quoted("9.05904", SECOND)),
    ],
    "BRAKING_WORK": [("Car reaches v_x = 0 m/s", decimal("4", SECOND))],
    "SAME_WORK_TWO_RATES": [
        ("Slow push reaches x = 5 m", quoted("1.414214", SECOND)),
        ("Fast push reaches x = 5 m", decimal("0.75", SECOND)),
    ],
    "PUSH_APART": [],
    "ZERO_OF_POTENTIAL": [
        ("Ball above the origin reaches y = 0 m", quoted("2.020305", SECOND)),
        ("Ball below the origin reaches y = -20 m", quoted("2.020305", SECOND)),
    ],
    "HEAVY_AND_LIGHT_ENERGY": [
        ("2 kg ball reaches y = 0 m", quoted("2.01823", SECOND)),
        ("10 kg ball reaches y = 0 m", quoted("2.01823", SECOND)),
    ],
    "KICKS_IN_SPACE": [
        ("Low kick reaches y = 0 m", quoted("2.03661", SECOND)),
        ("Kick turned 30 degrees reaches y = 0 m", quoted("2.88021", SECOND)),
        ("High kick turned back 45 degrees reaches y = 0 m", quoted("3.52752", SECOND)),
    ],
    "DRONE_CLIMB": [
        ("Drone reaches v_y = 0 m/s", quoted("3.01419", SECOND)),
        ("Drone reaches y = 0 m", quoted("4.76261", SECOND)),
    ],
}

# The watched body's position at an event, axis by axis.
EXPECTED_POSITIONS = {
    ("DROP_ENERGY", "Ball reaches y = 0 m"): at("0", "0"),
    ("BLOCK_WORK", "Block reaches v_x = 5 m/s"): at("2.5", "0"),
    ("THROWN_UP_ENERGY", "Ball reaches v_y = 0 m/s"): at("0", "~11.0023"),
    ("THROWN_UP_ENERGY", "Ball reaches y = 0 m"): at("0", "0"),
    ("LAUNCH_ENERGY", "Ball reaches v_y = 0 m/s"): at("~20.3661", "~10.1831"),
    ("LAUNCH_ENERGY", "Ball reaches y = 0 m"): at("~40.732", "0"),
    ("SAME_SPEED_ANY_DIRECTION", "Thrown down reaches y = 0 m"): at("~23.686", "0"),
    ("SAME_SPEED_ANY_DIRECTION", "Thrown level reaches y = 0 m"): at("~37.077", "0"),
    ("SAME_SPEED_ANY_DIRECTION", "Thrown up reaches y = 0 m"): at("~43.529", "0"),
    ("WORK_BY_WEIGHT", "Dropped ball reaches y = 0 m"): at("0", "0"),
    ("WORK_BY_WEIGHT", "Thrown ball reaches y = 0 m"): at("~20.182", "0"),
    ("SIDEWAYS_WORK", "Probe reaches v_y = 5 m/s"): at("45", "6.25"),
    ("CAR_POWER", "Car reaches v_x = 10 m/s"): at("25", "0"),
    ("ROCKET_WORK", "Rocket reaches v_y = 0 m/s"): at("0", "~77.289"),
    ("ROCKET_WORK", "Rocket reaches y = 0 m"): at("0", "0"),
    ("BRAKING_WORK", "Car reaches v_x = 0 m/s"): at("40", "0"),
    ("SAME_WORK_TWO_RATES", "Slow push reaches x = 5 m"): at("5", "0"),
    ("SAME_WORK_TWO_RATES", "Fast push reaches x = 5 m"): at("5", "1"),
    ("ZERO_OF_POTENTIAL", "Ball above the origin reaches y = 0 m"): at("0", "0"),
    ("ZERO_OF_POTENTIAL", "Ball below the origin reaches y = -20 m"): at("5", "-20"),
    ("HEAVY_AND_LIGHT_ENERGY", "2 kg ball reaches y = 0 m"): at("0", "0"),
    ("HEAVY_AND_LIGHT_ENERGY", "10 kg ball reaches y = 0 m"): at("~1.99999", "0"),
    ("KICKS_IN_SPACE", "Low kick reaches y = 0 m"): at("~35.275", "0", "0"),
    ("KICKS_IN_SPACE", "Kick turned 30 degrees reaches y = 0 m"): at("~35.275", "0", "~20.366"),
    ("KICKS_IN_SPACE", "High kick turned back 45 degrees reaches y = 0 m"): at(
        "~24.943", "0", "~-24.943"
    ),
    ("DRONE_CLIMB", "Drone reaches v_y = 0 m/s"): at("~12.085", "~15.010", "~16.114"),
    ("DRONE_CLIMB", "Drone reaches y = 0 m"): at("~22.576", "0", "~30.101"),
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


def run(preset):
    scene = presets.load(preset)
    assert scene.run(), f"{preset.key} never reached its stop"
    return scene


@functools.cache
def ran(key):
    """The preset run to its stop, shared by the tests that only read it."""
    return run_cache.run_preset(presets.find_preset(key))


def load(key):
    return presets.load(presets.find_preset(key))


def step_to(scene, moment):
    """Steps the scene until its clock reaches `moment`, a time in seconds."""
    while scene.time.value < moment - 1e-9:
        scene.step()
    return scene


def joules(fig):
    """A figure read from the scene, as a quantity of joules."""
    assert fig["unit"] == str(JOULE)
    return Quantity(fig["value"], JOULE, fig["radius"])


def energy(scene, body):
    """A body's kinetic, potential (or None) and mechanical energy now."""
    found = readings.energy(scene, body.id)
    return tuple(None if found[k] is None else joules(found[k]) for k in found)


def work(scene, body):
    return readings.work_done(scene, body.id)


def power(scene, body, force):
    """F . v now: the engine's power, of a force on the body at its present velocity."""
    return energies.power(force, scene.reading(body.id).v)


def near(q, value, places):
    """A quantity's nominal value, rounded as the explainer writes it."""
    return round(q.value, places) == value


def components(fig):
    return [component["value"] for component in fig["components"]]


def in_a_field(scene):
    """Whether a field pulls the scene's bodies: a uniform one or a planet's (A5.27)."""
    return scene.gravity is not None or scene.planet is not None


def field_components(scene):
    """The field at the origin, component by component; None without one."""
    if not in_a_field(scene):
        return None
    return components(readings.figure(scene.field_at(Vector.zero(scene.axes, METRE))))


def dot(u, w):
    return sum(a * b for a, b in zip(u, w))


def scenarios(preset):
    """The kinds of scenario a preset's scene is, read from the scene as loaded."""
    scene = presets.load(preset)
    snapshot = readings.snapshot(scene)
    bodies = snapshot["objects"]
    found = {f"{scene.axes} axes", "a field" if in_a_field(scene) else "no field"}
    found |= {f"{watch.kind} watch on axis {watch.axis}" for watch in scene.watches()}
    if scene.stop is not None and not hasattr(scene.stop, "kind"):
        found.add("a stop at a time")
    found |= {"step sizes compared"} if preset.compare else set()
    found |= {"several bodies"} if len(bodies) > 1 else set()
    if len({body["mass"]["value"] for body in bodies}) > 1:
        found.add("different masses")
    if any(w.kind == "position" and w.target.value < 0.0 for w in scene.watches()):
        found.add("a level below the origin")
    field = field_components(scene)
    start_forces = {}
    for body in bodies:
        v = components(body["v"])
        if scene.axes == 3 and all(v):
            found.add("a velocity along all three axes")
        forces = [components(f) for f in body["forces"].values()]
        start_forces[body["id"]] = {n: components(f) for n, f in body["forces"].items()}
        found |= {"a named force from the start"} if forces else set()
        for row in readings.schedule_rows(scene, body["id"]):
            if row["force"] is None:
                found.add("a force that ends")
            else:
                found.add("a force that begins later")
                forces.append(components(row["force"]))
        if field is not None and forces:
            found.add("a named force and the weight together")
        for force in forces:
            if sum(1 for c in force if c != 0.0) >= 2:
                found.add("a force along no axis")
            if not any(v):
                found.add("a force on a body at rest")
            elif dot(force, v) < 0.0:
                found.add("a force against the motion")
            elif dot(force, v) == 0.0:
                found.add("a force square to the motion")
            else:
                found.add("a force along the motion")
        if field is not None:
            if not any(v):
                found.add("let go from rest in the field")
            elif dot(v, field) < 0.0:
                found.add("thrown against the field")
            elif dot(v, field) > 0.0:
                found.add("thrown with the field")
            else:
                found.add("thrown square to the field")
            if any(v) and sum(1 for c in v if c != 0.0) >= 2:
                found.add("a launch at a slant to the field")
    for first, second in ((a, b) for a in start_forces for b in start_forces if a < b):
        for name, force in start_forces[first].items():
            other = start_forces[second].get(name)
            if other is not None and all(p + q == 0.0 for p, q in zip(force, other)):
                found.add("a pair of forces between two bodies")
    return found


def test_every_tier_3_preset_is_the_tiers_presets_or_its_thought_experiments():
    history = set(TIER0_HISTORY_PRESETS)  # the history presets: tests/test_tier0_history_presets.py
    history |= set(TIER3_HISTORY_PRESETS)  # B2's: tests/test_tier3_heat.py
    found = [p.key for p in presets.ALL if p.tier == 3 and p not in history]
    assert sorted(found) == sorted(p.key for p in EVERY)


def test_the_presets_cover_every_kind_of_scenario_tier_3_can_model():
    keys = [preset.key for preset in TIER3]
    assert sorted(keys) == sorted(EXPECTED_EVENTS) and len(keys) == len(set(keys))
    assert len({preset.name for preset in presets.ALL}) == len(presets.ALL)
    covered = set()
    for preset in TIER3:
        scene = presets.load(preset)
        assert scene.axes == {"plane": 2, "solid": 3}[preset.view], preset.key
        assert all(body.mass is not None for body in scene.objects()), preset.key
        assert preset.focus in [body.name for body in scene.objects()], preset.key
        covered |= scenarios(preset)
    assert covered == {
        "2 axes", "3 axes", "a field", "no field",
        "position watch on axis 0", "position watch on axis 1",
        "velocity watch on axis 0", "velocity watch on axis 1",
        "a stop at a time", "step sizes compared", "several bodies", "different masses",
        "a level below the origin", "a velocity along all three axes",
        "a named force from the start", "a force that begins later", "a force that ends",
        "a named force and the weight together", "a force along no axis",
        "a force on a body at rest", "a force against the motion",
        "a force square to the motion",
        "let go from rest in the field", "thrown against the field", "thrown with the field",
        "thrown square to the field", "a launch at a slant to the field",
        "a pair of forces between two bodies",
    }  # fmt: skip


@pytest.mark.parametrize("preset", TIER3, ids=lambda preset: preset.key)
def test_every_preset_runs_to_its_stop_and_every_event_is_validated_where_expected(preset):
    scene = ran(preset.key)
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


@pytest.mark.parametrize("preset", TIER3, ids=lambda preset: preset.key)
def test_at_every_stop_the_work_done_on_each_body_is_the_kinetic_energy_it_gained(preset):
    scene = ran(preset.key)
    for body in scene.objects():
        account = work(scene, body)
        assert account["agrees"] is True, body.name
        assert agrees(joules(account["total"]), joules(account["kinetic_change"]))
        assert (account["by_weight"] is None) == (not in_a_field(scene))


def weight_alone(preset):
    """Whether the scene's weight is the only force on every body, from start to stop."""
    scene = presets.load(preset)
    return (
        in_a_field(scene)
        and not any(scene.forces(body.id) for body in scene.objects())
        and not scene.scheduled_changes()
    )


WEIGHT_ALONE = [preset for preset in TIER3 if weight_alone(preset)]


@pytest.mark.parametrize("preset", WEIGHT_ALONE, ids=lambda preset: preset.key)
def test_where_the_weight_alone_acts_the_energy_holds_its_start_at_every_step(preset):
    scene = ran(preset.key)
    for body in scene.objects():
        history = readings.energy_history(scene, body.id)
        start = joules(history[0]["mechanical"])
        assert all(agrees(joules(row["mechanical"]), start) for row in history), body.name
        assert len(history) == len(scene.trace(body.id).time)


def test_the_presets_where_the_weight_alone_acts_are_the_falls_throws_and_kicks():
    assert sorted(preset.key for preset in WEIGHT_ALONE) == sorted(
        [
            "DROP_ENERGY", "EULER_ENERGY_DRIFT", "THROWN_UP_ENERGY", "LAUNCH_ENERGY",
            "SAME_SPEED_ANY_DIRECTION", "WORK_BY_WEIGHT", "ZERO_OF_POTENTIAL",
            "HEAVY_AND_LIGHT_ENERGY", "KICKS_IN_SPACE",
        ]
    )  # fmt: skip


# Each explainer's figures, read from the scene as the explainer reads them.


def test_the_dropped_ball_keeps_392_81J_lands_with_it_and_euler_drifts_by_half_m_g2_t_dt():
    scene = ran("DROP_ENERGY")
    [ball] = scene.objects()
    [landing] = scene.occurrences()
    start = quoted("392.8077", JOULE)  # m G M (1/R - 1/(R + 20 m)) on the Earth
    _, v_calculator = landing.calculator_states[ball.id]
    _, v_window = landing.state_windows[ball.id]
    assert agrees(energies.kinetic(ball.mass, v_calculator), start)
    assert agrees(energies.kinetic(ball.mass, v_window), start)
    assert v_window[1].lower > -19.8211 and v_window[1].upper < -19.8190
    assert agrees(v_calculator.magnitude(), quoted("19.8193", MS))
    kinetic, potential, mechanical = energy(scene, ball)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(kinetic, 392.8353, 4) and near(potential, -0.0276, 4)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(mechanical, 392.8077, 4) and agrees(mechanical, start)
    history = readings.energy_history(scene, ball.id)
    assert len(history) == 20184  # the start and 20 183 steps
    drift = history[-1]["mechanical"]["value"] - history[0]["mechanical"]["value"]
    assert abs(drift) < 1e-6  # A6.1: Stormer-Verlet keeps E (5e-9 J); Euler drifted 1/2 m g^2 t h = 0.0195 J

    look = load("DROP_ENERGY")
    [ball] = look.objects()
    figures = {}
    for moment in (0.5, 1, 2):
        step_to(look, moment)
        figures[moment] = (energy(look, ball), work(look, ball), look.reading(ball.id))
    (kinetic, potential, mechanical), account, reading = figures[0.5]
    assert (
        # A6.1: the action's step, exact for a force constant over it; Euler lagged
        near(kinetic, 24.1089, 4) and near(potential, 368.6988, 4) and near(mechanical, 392.8077, 4)
    )
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert mechanical.radius < 1e-4 and agrees(mechanical, start)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_weight"]), 24.1089, 4) and near(reading.x[1], 18.7725, 4)
    (kinetic, potential, mechanical), _, reading = figures[1]
    assert (
        # A6.1: the action's step, exact for a force constant over it; Euler lagged
        near(kinetic, 96.4357, 4) and near(potential, 296.372, 4) and near(mechanical, 392.8077, 4)
    )
    (kinetic, potential, mechanical), _, reading = figures[2]
    assert (
        # A6.1: the action's step, exact for a force constant over it; Euler lagged
        near(kinetic, 385.7439, 4) and near(potential, 7.0638, 4) and near(mechanical, 392.8077, 4)
    )
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(reading.x[1], 0.35966, 5)


def test_the_weights_power_on_the_dropped_ball_doubles_as_its_speed_does():
    look = load("DROP_ENERGY")
    [ball] = look.objects()
    for moment, watts in ((0.5, 96.4356), (1, 192.8715)):
        step_to(look, moment)
        assert near(power(look, ball, look.weight(ball.id)), watts, 4)


def test_eulers_drift_is_half_m_g2_t_dt_at_every_step_and_its_range_holds_the_start():
    scene = ran("EULER_ENERGY_DRIFT")
    [ball] = scene.objects()
    history = readings.energy_history(scene, ball.id)
    start = joules(history[0]["mechanical"])
    assert agrees(start, decimal("4802", JOULE))
    for row in history:
        drift = row["mechanical"]["value"] - start.value
        assert abs(drift - 0.5 * 9.8**2 * row["time"] * 0.1) < 1e-9
    kinetic, potential, mechanical = energy(scene, ball)
    assert agrees(kinetic, decimal("4802", JOULE)) and near(potential, 48.02, 9)
    assert near(mechanical, 4850.02, 9) and round(mechanical.radius, 2) == 48.02
    assert agrees(mechanical, start) and mechanical.lower <= start.value
    y = scene.reading(ball.id).x[1]
    assert near(y, 4.9, 9) and round(y.radius, 2) == 4.9
    assert agrees(scene.reading(ball.id).calculator_x[1], 0.0 * METRE)
    by_time = {round(row["time"], 6): row["mechanical"]["value"] for row in history}
    assert round(by_time[0.1], 4) == 4802.4802 and round(by_time[1.0], 3) == 4806.802
    assert round(by_time[5.0], 2) == 4826.01


@pytest.mark.parametrize(
    "step, drift, height",
    [("0.1", 48.02, 4.9), ("0.05", 24.01, 2.45), ("0.01", 4.802, 0.49), ("0.001", 0.4802, 0.049)],
)
def test_the_drift_at_10s_shrinks_in_proportion_to_the_step(step, drift, height):
    scene = load("EULER_ENERGY_DRIFT")
    [compared] = readings.compare_step_sizes(scene, [decimal(step, SECOND)])
    copy = compared["scene"]
    [ball] = copy.objects()
    history = readings.energy_history(copy, ball.id)
    start, end = joules(history[0]["mechanical"]), joules(history[-1]["mechanical"])
    assert compared["stopped"] and agrees(copy.time, decimal("10", SECOND))
    assert abs((end.value - start.value) - drift) < 1e-6 * drift and agrees(end, start)
    assert abs(copy.reading(ball.id).x[1].value - height) < 1e-9


def test_the_euler_drift_presets_compare_runs_its_two_steps():
    preset = presets.find_preset("EULER_ENERGY_DRIFT")
    assert [step.value for step in preset.compare] == [0.1, 0.001]


def test_the_pushed_block_has_50J_done_on_it_gains_50J_and_is_pushed_at_50W():
    scene = ran("BLOCK_WORK")
    [block] = scene.objects()
    account = work(scene, block)
    push = scene.forces(block.id)["push"]
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["push"]), 50.0, 9)
    assert account["by_force"]["push"]["radius"] < 1e-9  # A6.1: Euler's range was 0.025 J
    assert agrees(joules(account["by_force"]["push"]), decimal("50", JOULE))
    assert agrees(joules(account["kinetic_change"]), decimal("50", JOULE))
    assert agrees(power(scene, block, push), decimal("50", WATT))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(scene.reading(block.id).x[0], 10.0, 9)

    look = step_to(load("BLOCK_WORK"), 1)
    [block] = look.objects()
    assert agrees(energy(look, block)[0], decimal("12.5", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(work(look, block)["by_force"]["push"]), 12.5, 9)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(look.reading(block.id).x[0], 2.5, 9)
    assert agrees(power(look, block, push), decimal("25", WATT))


def test_the_ball_thrown_up_has_its_108J_all_potential_at_the_top_and_all_kinetic_back():
    scene = ran("THROWN_UP_ENERGY")
    [ball] = scene.objects()
    top, landing = scene.occurrences()
    x_window, _ = top.state_windows[ball.id]
    assert x_window[1].lower > 11.0023 and x_window[1].upper < 11.0171
    _, v_landing = landing.calculator_states[ball.id]
    assert agrees(energies.kinetic(ball.mass, v_landing), decimal("108.045", JOULE))
    # the stop is one step past the landing (y = -0.0025 m): the weight's work there is T's change, 0.0247 J;
    # Euler's range held 0, the action's (4e-6 J) does not (A6.1)
    assert agrees(joules(work(scene, ball)["by_weight"]), joules(work(scene, ball)["kinetic_change"]))
    assert near(scene.reading(ball.id).x[1], -0.0025, 4)
    # the action's narrow range fires the watch in the crossing step, 2.994 s (A6.1)
    assert agrees(scene.time, decimal("2.994", SECOND))

    look = load("THROWN_UP_ENERGY")
    [ball] = look.objects()
    step_to(look, 0.5)
    kinetic, potential, mechanical = energy(look, ball)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(kinetic, 47.921, 3) and near(potential, 60.124, 3) and near(mechanical, 108.045, 3)
    assert near(power(look, ball, look.weight(ball.id)), -96.139, 3)
    step_to(look, 1.497)
    kinetic, potential, _ = energy(look, ball)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert kinetic.upper < 4e-7 and near(potential, 108.045, 3)
    assert agrees(potential, decimal("108.045", JOULE))
    assert near(power(look, ball, look.weight(ball.id)), 0.0083, 4)  # just past the top
    step_to(look, 2.5)
    assert near(energy(look, ball)[0], 48.516, 3)
    assert near(power(look, ball, look.weight(ball.id)), 96.734, 3)


def test_the_launched_ball_keeps_100J_kinetic_at_the_top_where_the_weights_power_turns():
    scene = ran("LAUNCH_ENERGY")
    [ball] = scene.objects()
    top, landing = scene.occurrences()
    x_top, v_top = top.calculator_states[ball.id]
    assert agrees(energies.kinetic(ball.mass, v_top), decimal("100", JOULE))
    assert agrees(scene.field_potential(ball.id, x_top), quoted("100.000", JOULE))
    _, v_landing = landing.calculator_states[ball.id]
    assert agrees(energies.kinetic(ball.mass, v_landing), decimal("200", JOULE))

    look = load("LAUNCH_ENERGY")
    [ball] = look.objects()
    step_to(look, 0.5)
    kinetic, potential, mechanical = energy(look, ball)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(kinetic, 142.615, 3) and near(potential, 57.385, 3) and near(mechanical, 200.0, 3)
    assert near(power(look, ball, look.weight(ball.id)), -90.661, 3)
    step_to(look, 1.44)
    assert near(power(look, ball, look.weight(ball.id)), -0.0107, 4)
    step_to(look, 1.441)
    assert near(power(look, ball, look.weight(ball.id)), 0.0857, 4)
    kinetic, potential, _ = energy(look, ball)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(kinetic, 99.99972, 5) and near(potential, 100.00, 3)


def test_balls_thrown_from_the_cliff_in_three_directions_land_at_one_speed_28_534():
    scene = ran("SAME_SPEED_ANY_DIRECTION")
    for occurrence in scene.occurrences():
        [body] = occurrence.watch.object_ids
        _, v = occurrence.calculator_states[body]
        assert agrees(v.magnitude(), quoted("28.5343", MS))
        assert agrees(energies.kinetic(decimal("1", KILOGRAM), v), quoted("407.105", JOULE))
    histories = [readings.energy_history(scene, body.id) for body in scene.objects()]
    for rows in zip(*histories):
        values = [row["mechanical"]["value"] for row in rows]
        assert max(values) - min(values) < 1e-5  # one energy for all three, at every step

    look = step_to(load("SAME_SPEED_ANY_DIRECTION"), 1.824)
    _, level, up = look.objects()
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(look.reading(up.id).x[1], 27.3443, 4)
    assert near(look.reading(up.id).v[1], -10.4119, 4)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(look.reading(level.id).x[1], 13.6643, 4)
    for body in look.objects():
        mechanical = energy(look, body)[2]
        # A6.1: the action's step, exact for a force constant over it; Euler lagged
        assert near(mechanical, 407.105, 3) and mechanical.radius < 1e-4


def test_the_weight_does_the_same_392_81J_on_the_dropped_ball_and_the_thrown_one():
    scene = ran("WORK_BY_WEIGHT")
    dropped, thrown = scene.objects()
    by_dropped, by_thrown = (joules(work(scene, b)["by_weight"]) for b in (dropped, thrown))
    # 20 m along, the ground's sphere lies x^2 / 2R = 32 um below the level y = 0
    assert abs(by_dropped.value - by_thrown.value) < 1e-3
    # at the stop, under one step past the landing: the action's range (1e-5 J) no longer holds 392.8077 J (A6.1)
    assert near(by_thrown, 393.107, 3)
    displacement = scene.reading(thrown.id).x - at("0", "20")
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(displacement.magnitude(), 28.43, 2) and near(displacement[0], 20.19, 2)
    for body, landing in zip((dropped, thrown), ("392.806", "492.806")):
        [occurrence] = [o for o in scene.occurrences() if o.watch.object_ids == (body.id,)]
        _, v = occurrence.calculator_states[body.id]
        assert agrees(energies.kinetic(body.mass, v), quoted(landing, JOULE))
    assert near(occurrence.calculator_states[thrown.id][1].magnitude(), 22.1992, 4)

    look = step_to(load("WORK_BY_WEIGHT"), 1)
    dropped, thrown = look.objects()
    by_dropped, by_thrown = (joules(work(look, b)["by_weight"]) for b in (dropped, thrown))
    assert abs(by_dropped.value - by_thrown.value) < 2e-4
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(by_thrown, 96.436, 3)
    assert near(energy(look, thrown)[0], 196.436, 3)


def test_the_sideways_push_does_50J_over_25m_sideways_not_2N_over_the_55_9m_travelled():
    scene = ran("SIDEWAYS_WORK")
    [probe] = scene.objects()
    account = work(scene, probe)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["push"]), 50.0, 9)
    assert agrees(joules(account["by_force"]["push"]), decimal("50", JOULE))
    assert agrees(joules(account["kinetic_change"]), decimal("50", JOULE))
    begun, _ = scene.calculator_state(probe.id, decimal("2", SECOND))
    ended, v_end = scene.calculator_state(probe.id, decimal("7", SECOND))
    travelled = (ended - begun).magnitude()
    assert near(travelled, 55.9, 1) and near(2 * travelled, 111.8, 1)
    push = Vector2(0.0 * NEWTON, decimal("2", NEWTON))
    assert agrees(energies.work(push, ended - begun), decimal("50", JOULE))
    assert agrees(energies.power(push, v_end), decimal("20", WATT))

    look = step_to(load("SIDEWAYS_WORK"), 2.001)
    [probe] = look.objects()
    assert agrees(power(look, probe, look.forces(probe.id)["push"]), decimal("0.004", WATT))
    step_to(look, 4.5)
    assert agrees(energy(look, probe)[0], decimal("62.5", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(work(look, probe)["by_force"]["push"]), 12.5, 9)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(look.reading(probe.id).x[1], 6.25, 9)
    assert agrees(power(look, probe, look.forces(probe.id)["push"]), decimal("10", WATT))


def test_the_cars_power_grows_with_its_speed_to_40kW_and_its_work_is_200kJ():
    scene = load("CAR_POWER")
    [car] = scene.objects()
    drive = scene.forces(car.id)["drive"]
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    for moment, watts, worked in ((1, "4000", 2000.0), (5, "20000", 50000.0), (10, "40000", 200000.0)):
        step_to(scene, moment)
        assert agrees(power(scene, car, drive), decimal(watts, WATT))
        assert near(joules(work(scene, car)["by_force"]["drive"]), worked, 6)
    assert agrees(joules(work(scene, car)["by_force"]["drive"]), decimal("200000", JOULE))
    assert agrees(energy(scene, car)[0], decimal("200000", JOULE))


def test_the_rockets_thrust_does_1517_98J_which_it_stores_at_the_top_and_lands_with():
    scene = ran("ROCKET_WORK")
    [rocket] = scene.objects()
    top, landing = scene.occurrences()
    x_window, _ = top.state_windows[rocket.id]
    assert x_window[1].lower > 77.258 and x_window[1].upper < 77.320
    _, v = landing.calculator_states[rocket.id]
    assert agrees(energies.kinetic(rocket.mass, v), quoted("1517.98", JOULE))
    assert agrees(v.magnitude(), quoted("38.9612", MS))
    account = work(scene, rocket)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["thrust"]), 1517.98, 2)
    assert agrees(joules(account["by_force"]["thrust"]), quoted("1517.98", JOULE))
    # at the stop, under one step past the landing: the thrust's and the weight's work is T's change (A6.1)
    assert agrees(joules(account["total"]), joules(account["kinetic_change"]))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_weight"]), 0.68, 2)

    look = load("ROCKET_WORK")
    [rocket] = look.objects()
    step_to(look, 1)
    assert near(power(look, rocket, look.forces(rocket.id)["thrust"]), 758.989, 3)
    assert near(power(look, rocket, look.weight(rocket.id)), -298.137, 3)
    step_to(look, 2)
    account = work(look, rocket)
    assert agrees(joules(account["by_weight"]), quoted("-596.27", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_weight"]), -596.27, 2)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(energy(look, rocket)[2], 1517.98, 2) and agrees(
        energy(look, rocket)[0], quoted("921.71", JOULE)
    )
    step_to(look, 5.092)
    assert agrees(energy(look, rocket)[1], quoted("1517.98", JOULE))


def test_the_brakes_take_the_cars_200kJ_in_40m():
    scene = ran("BRAKING_WORK")
    [car] = scene.objects()
    account = work(scene, car)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["brakes"]), -200000.0, 6)
    assert agrees(joules(account["by_force"]["brakes"]), decimal("-200000", JOULE))
    [stop] = scene.occurrences()
    assert vectors_agree(stop.calculator_states[car.id][0], at("40", "0"))

    look = load("BRAKING_WORK")
    [car] = look.objects()
    assert agrees(power(look, car, look.forces(car.id)["brakes"]), decimal("-100000", WATT))
    step_to(look, 1)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(work(look, car)["by_force"]["brakes"]), -87500.0, 6)
    assert agrees(power(look, car, look.forces(car.id)["brakes"]), decimal("-75000", WATT))
    step_to(look, 2)
    assert agrees(energy(look, car)[0], decimal("50000", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(look.reading(car.id).x[0], 30.0, 9)


def test_the_slow_and_fast_pushes_do_50J_each_at_a_quarter_and_four_times_the_power():
    scene = load("SAME_WORK_TWO_RATES")
    slow, fast = scene.objects()
    step_to(scene, 0.5)
    push = Vector2(decimal("20", NEWTON), 0.0 * NEWTON)
    assert agrees(energies.power(push, scene.reading(fast.id).v), decimal("200", WATT))
    assert agrees(energy(scene, fast)[0], decimal("50", JOULE))
    assert agrees(energy(scene, slow)[0], decimal("3.125", JOULE))
    assert agrees(power(scene, slow, scene.forces(slow.id)["push"]), decimal("12.5", WATT))
    step_to(scene, 2)
    push = Vector2(decimal("5", NEWTON), 0.0 * NEWTON)
    assert agrees(energies.power(push, scene.reading(slow.id).v), decimal("50", WATT))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    for body, figure in ((slow, 50.0), (fast, 50.0)):
        account = work(scene, body)
        assert near(joules(account["by_force"]["push"]), figure, 9)
        assert agrees(joules(account["by_force"]["push"]), decimal("50", JOULE))
        assert agrees(energy(scene, body)[0], decimal("50", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(scene.reading(fast.id).x[0], 17.5, 9)


def test_equal_and_opposite_pushes_do_100J_and_50J_on_the_skaters():
    scene = load("PUSH_APART")
    light, heavy = scene.objects()
    pair = scene.forces(light.id)["push"] + scene.forces(heavy.id)["push"]
    assert all(component.value == 0.0 for component in pair)
    step_to(scene, 0.5)
    assert agrees(power(scene, light, scene.forces(light.id)["push"]), decimal("100", WATT))
    assert agrees(power(scene, heavy, scene.forces(heavy.id)["push"]), decimal("50", WATT))
    scene.run()
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    for body, joule, figure in ((light, "100", 100.0), (heavy, "50", 50.0)):
        account = work(scene, body)
        assert near(joules(account["by_force"]["push"]), figure, 9)
        assert agrees(joules(account["by_force"]["push"]), decimal(joule, JOULE))
        assert agrees(energy(scene, body)[0], decimal(joule, JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(scene.reading(light.id).x[0], -5.5, 9)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(scene.reading(heavy.id).x[0], 3.0, 9)


def test_potential_energies_from_one_origin_stay_392J_apart_and_their_changes_agree():
    scene = ran("ZERO_OF_POTENTIAL")
    above, below = scene.objects()
    for upper, lower in zip(*(readings.energy_history(scene, b.id) for b in (above, below))):
        assert upper["kinetic"] == lower["kinetic"]  # bit for bit
        gap = joules(upper["potential"]) - joules(lower["potential"])
        assert agrees(gap, decimal("392", JOULE))
    by_above, by_below = (joules(work(scene, b)["by_weight"]) for b in (above, below))
    # the same work within rounding: the two falls round differently at different heights
    assert agrees(by_above, by_below) and abs(by_above.value - by_below.value) < 1e-11  # A6.1: two Verlet bodies
    # at the stop, 14 mm past -20 m: the weight's work is T's change; 392 J lies outside its range (A6.1)
    assert agrees(by_below, joules(work(scene, below)["kinetic_change"]))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(by_below, 392.27, 3) and near(energy(scene, below)[1], -392.27, 3)

    look = step_to(load("ZERO_OF_POTENTIAL"), 1)
    above, below = look.objects()
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(energy(look, above)[1], 295.96, 3) and near(energy(look, below)[1], -96.04, 3)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(energy(look, below)[2], 0.0, 3)


def test_the_heavy_ball_has_five_times_the_energy_and_the_same_speed():
    scene = ran("HEAVY_AND_LIGHT_ENERGY")
    light, heavy = scene.objects()
    for joule, body in (("392.8077", light), ("1964.0385", heavy)):
        [occurrence] = [o for o in scene.occurrences() if o.watch.object_ids == (body.id,)]
        _, v = occurrence.calculator_states[body.id]
        assert agrees(v.magnitude(), quoted("19.8193", MS))
        assert agrees(energies.kinetic(body.mass, v), quoted(joule, JOULE))
        # at the stop, under one step past the landing: the weight's work is T's change there (A6.1)
        assert agrees(joules(work(scene, body)["by_weight"]), joules(work(scene, body)["kinetic_change"]))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(work(scene, heavy)["by_weight"]), 1965.539, 3)
    for one, five in zip(*(readings.energy_history(scene, b.id) for b in (light, heavy))):
        assert abs(five["kinetic"]["value"] - 5 * one["kinetic"]["value"]) < 1e-6

    look = step_to(load("HEAVY_AND_LIGHT_ENERGY"), 1)
    light, heavy = look.objects()
    assert near(energy(look, heavy)[0], 482.178, 3)
    assert near(power(look, heavy, look.weight(heavy.id)), 964.358, 3)


def test_kicks_in_three_directions_each_land_at_20m_per_s_with_their_90J():
    scene = ran("KICKS_IN_SPACE")
    distances = []
    for occurrence in scene.occurrences():
        [body] = occurrence.watch.object_ids
        x, v = occurrence.calculator_states[body]
        assert agrees(v.magnitude(), decimal("20", MS))
        assert agrees(energies.kinetic(decimal("0.45", KILOGRAM), v), decimal("90", JOULE))
        distances.append(round(x.magnitude().value, 3))
    assert distances == [35.275, 40.732, 35.275]
    histories = [readings.energy_history(scene, body.id) for body in scene.objects()]
    for rows in zip(*histories):
        values = [row["mechanical"]["value"] for row in rows]
        assert max(values) - min(values) < 1e-6  # the pull leans along x and z apart

    look = step_to(load("KICKS_IN_SPACE"), 1)
    kinetic = [round(energy(look, body)[0].value, 3) for body in look.objects()]
    assert kinetic == [67.507, 49.203, 35.157]
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(energy(look, look.objects()[0])[2], 90.0, 4)


def test_the_drones_slanted_thrust_does_197_40J_along_three_axes_which_it_lands_with():
    scene = ran("DRONE_CLIMB")
    [drone] = scene.objects()
    top, landing = scene.occurrences()
    x_top, v_top = top.calculator_states[drone.id]
    assert abs(energies.kinetic(drone.mass, v_top).value - 50.0) < 5e-4
    assert agrees(scene.field_potential(drone.id, x_top), quoted("147.40", JOULE))
    _, v = landing.calculator_states[drone.id]
    assert agrees(energies.kinetic(drone.mass, v), quoted("197.40", JOULE))
    assert agrees(v.magnitude(), quoted("19.8696", MS))
    account = work(scene, drone)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["thrust"]), 197.402, 3)
    # 197.40151 J: the action's range (2.4e-6 J) shows the place that 197.401 dropped (A6.1)
    assert agrees(joules(account["by_force"]["thrust"]), quoted("197.4015", JOULE))

    look = load("DRONE_CLIMB")
    [drone] = look.objects()
    step_to(look, 1)
    assert near(power(look, drone, look.forces(drone.id)["thrust"]), 98.701, 3)
    assert near(power(look, drone, look.weight(drone.id)), -48.903, 3)
    step_to(look, 2)
    assert agrees(joules(work(look, drone)["by_weight"]), quoted("-97.805", JOULE))
    assert agrees(energy(look, drone)[0], quoted("99.596", JOULE))


# Each explainer's Try line, run: the preset, changed by the Scene's own calls.


def calculated(scene, label):
    """The event a watch labelled `label` found: (its moment, x, v by the calculator)."""
    [occurrence] = [o for o in scene.occurrences() if readings.watch_label(scene, o.watch) == label]
    assert occurrence.validated, label
    [body] = occurrence.watch.object_ids[:1]
    return (occurrence.calculator, *occurrence.calculator_states[body])


def test_try_dropped_from_45m_the_ball_lands_with_883_81J():
    scene = load("DROP_ENERGY")
    [ball] = scene.objects()
    scene.set_position(ball.id, at("0", "45"))
    assert agrees(energy(scene, ball)[1], quoted("883.814", JOULE))
    scene.run()
    moment, _, v = calculated(scene, "Ball reaches y = 0 m")
    assert agrees(moment, quoted("3.02736", SECOND)) and agrees(
        v.magnitude(), quoted("29.7289", MS)
    )
    assert agrees(energies.kinetic(ball.mass, v), quoted("883.814", JOULE))


def test_try_euler_run_to_20s_drifts_by_96_04J_falling_past_the_ground():
    scene = load("EULER_ENERGY_DRIFT")
    [ball] = scene.objects()
    scene.stop_at_time(decimal("20", SECOND))
    scene.run()
    history = readings.energy_history(scene, ball.id)
    drift = history[-1]["mechanical"]["value"] - history[0]["mechanical"]["value"]
    assert abs(drift - 96.04) < 1e-6 and agrees(
        joules(history[-1]["mechanical"]), joules(history[0]["mechanical"])
    )
    assert near(scene.reading(ball.id).x[1], -1460.2, 9)


def test_try_pushed_with_10N_the_block_has_200J_done_on_it_at_200W():
    scene = load("BLOCK_WORK")
    [block] = scene.objects()
    scene.set_force(block.id, "push", Vector2(decimal("10", NEWTON), 0.0 * NEWTON))
    scene.run()
    account = work(scene, block)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["push"]), 200.0, 9)
    assert account["by_force"]["push"]["radius"] < 1e-9  # A6.1: Euler's range was 0.1 J
    assert agrees(energy(scene, block)[0], decimal("200", JOULE))
    assert agrees(power(scene, block, scene.forces(block.id)["push"]), decimal("200", WATT))
    moment, _, _ = calculated(scene, "Block reaches v_x = 5 m/s")
    assert agrees(moment, decimal("0.5", SECOND))


def test_try_thrown_up_at_29_4m_per_s_the_ball_rises_four_times_as_high():
    scene = load("THROWN_UP_ENERGY")
    [ball] = scene.objects()
    scene.set_velocity(ball.id, Vector2(0.0 * MS, decimal("29.4", MS)))
    assert agrees(energy(scene, ball)[0], decimal("432.18", JOULE))
    scene.run()
    moment, x, _ = calculated(scene, "Ball reaches v_y = 0 m/s")
    assert agrees(moment, quoted("2.99382", SECOND)) and agrees(x[1], quoted("44.0092", METRE))
    moment, _, v = calculated(scene, "Ball reaches y = 0 m")
    assert agrees(moment, quoted("5.98764", SECOND)) and agrees(v[1], decimal("-29.4", MS))


def test_try_launched_at_60_degrees_the_ball_has_50J_kinetic_and_150J_potential_at_the_top():
    scene = load("LAUNCH_ENERGY")
    [ball] = scene.objects()
    scene.set_velocity(ball.id, polar(decimal("20", MS), degrees(decimal("60", DIMENSIONLESS))))
    scene.run()
    moment, x, v = calculated(scene, "Ball reaches v_y = 0 m/s")
    assert agrees(moment, quoted("1.76376", SECOND)) and agrees(x[1], quoted("15.2746", METRE))
    assert agrees(energies.kinetic(ball.mass, v), decimal("50", JOULE))
    assert agrees(scene.field_potential(ball.id, x), decimal("150", JOULE))


def test_try_a_fourth_ball_thrown_straight_up_lands_last_at_28_534m_per_s():
    scene = load("SAME_SPEED_ANY_DIRECTION")
    ball = scene.add_body(
        "Thrown straight up",
        x=at("0", "30"),
        v=Vector2(0.0 * MS, decimal("15", MS)),
        mass=decimal("1", KILOGRAM),
    )
    scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
    scene.run()
    moment, _, v = calculated(scene, "Thrown straight up reaches y = 0 m")
    assert agrees(moment, quoted("4.43317", SECOND))
    assert agrees(v[1], quoted("-28.5343", MS)) and v[0].value == 0.0
    assert max(o.calculator.value for o in scene.occurrences()) == moment.value


def test_try_thrown_45_degrees_up_the_ball_still_has_392_81J_done_on_it_by_the_weight():
    scene = load("WORK_BY_WEIGHT")
    _, thrown = scene.objects()
    scene.set_velocity(thrown.id, polar(decimal("10", MS), degrees(decimal("45", DIMENSIONLESS))))
    scene.run()
    moment, _, v = calculated(scene, "Thrown ball reaches y = 0 m")
    # the action's narrow range fires the watch in the crossing step, 2.863 s (A6.1)
    assert agrees(moment, quoted("2.86289", SECOND)) and agrees(scene.time, quoted("2.863", SECOND))
    by_weight = joules(work(scene, thrown)["by_weight"])
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(by_weight, 392.85, 2) and by_weight.radius < 1e-3
    # at the stop, under one step past y = 0: the weight's work is T's change; 392.8077 J lies outside its range (A6.1)
    assert agrees(by_weight, joules(work(scene, thrown)["kinetic_change"]))
    assert agrees(v.magnitude(), quoted("22.1992", MS))
    assert agrees(energies.kinetic(thrown.mass, v), quoted("492.806", JOULE))


def test_try_pushed_along_instead_the_probe_has_150J_done_on_it():
    scene = load("SIDEWAYS_WORK")
    [probe] = scene.objects()
    [begins] = [c for c in scene.scheduled_changes() if c.force is not None]
    scene.unschedule(begins)
    scene.schedule_force(
        probe.id, decimal("2", SECOND), "push", Vector2(decimal("2", NEWTON), 0.0 * NEWTON)
    )
    scene.run()
    account = work(scene, probe)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["push"]), 150.0, 9)
    assert agrees(joules(account["by_force"]["push"]), decimal("150", JOULE))
    assert agrees(energy(scene, probe)[0], decimal("200", JOULE))
    assert vectors_agree(scene.reading(probe.id).v, Vector2(decimal("20", MS), 0.0 * MS))
    assert scene.occurrences() == []  # v_y never reaches 5 m/s


def test_try_a_2000kg_car_reaches_10m_per_s_and_100kJ_at_20kW():
    scene = load("CAR_POWER")
    [car] = scene.objects()
    scene.set_mass(car.id, decimal("2000", KILOGRAM))
    scene.run()
    assert agrees(energy(scene, car)[0], decimal("100000", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(work(scene, car)["by_force"]["drive"]), 100000.0, 6)
    assert agrees(power(scene, car, scene.forces(car.id)["drive"]), decimal("20000", WATT))
    assert scene.occurrences() == []  # 10 m/s comes at the stop itself


def test_try_a_3s_burn_does_3415_4J_which_the_rocket_lands_with():
    scene = load("ROCKET_WORK")
    [rocket] = scene.objects()
    [burnout] = scene.scheduled_changes()
    scene.unschedule(burnout)
    scene.schedule_force(rocket.id, decimal("3", SECOND), "thrust", None)
    scene.run()
    thrust = joules(work(scene, rocket)["by_force"]["thrust"])
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(thrust, 3415.46, 2) and thrust.radius < 1e-3
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert agrees(thrust, quoted("3415.46", JOULE))  # 50 N over the calculator's 68.30915 m
    moment, x, _ = calculated(scene, "Rocket reaches v_y = 0 m/s")
    assert agrees(moment, quoted("7.63740", SECOND)) and agrees(x[1], quoted("173.901", METRE))
    moment, _, v = calculated(scene, "Rocket reaches y = 0 m")
    assert agrees(moment, quoted("13.58868", SECOND)) and agrees(
        v.magnitude(), quoted("58.4416", MS)
    )
    assert agrees(energies.kinetic(rocket.mass, v), quoted("3415.4", JOULE))


def test_try_braking_from_40m_per_s_takes_800kJ_over_160m():
    scene = load("BRAKING_WORK")
    [car] = scene.objects()
    scene.set_velocity(car.id, Vector2(decimal("40", MS), 0.0 * MS))
    assert agrees(energy(scene, car)[0], decimal("800000", JOULE))
    scene.run()
    moment, x, _ = calculated(scene, "Car reaches v_x = 0 m/s")
    assert agrees(moment, decimal("8", SECOND)) and vectors_agree(x, at("160", "0"))
    brakes = joules(work(scene, car)["by_force"]["brakes"])
    # A6.1: Euler's lag gone: -800 kJ, its range under 1 mJ
    assert round(brakes.value / 1000, 1) == -800.0 and brakes.radius < 1e-3
    assert agrees(brakes, decimal("-800000", JOULE))


def test_try_40N_for_0_25s_still_does_50J_at_400W():
    scene = load("SAME_WORK_TWO_RATES")
    _, fast = scene.objects()
    scene.set_force(fast.id, "push", Vector2(decimal("40", NEWTON), 0.0 * NEWTON))
    [ends] = scene.scheduled_changes(fast.id)
    scene.unschedule(ends)
    scene.schedule_force(fast.id, decimal("0.25", SECOND), "push", None)
    step_to(scene, 0.25)
    push = Vector2(decimal("40", NEWTON), 0.0 * NEWTON)
    assert agrees(energies.power(push, scene.reading(fast.id).v), decimal("400", WATT))
    scene.run()
    account = work(scene, fast)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(account["by_force"]["push"]), 50.0, 9)
    assert account["by_force"]["push"]["radius"] < 1e-9  # A6.1: Euler's range was 0.1 J
    assert agrees(joules(account["by_force"]["push"]), decimal("50", JOULE))
    assert agrees(energy(scene, fast)[0], decimal("50", JOULE))
    moment, _, _ = calculated(scene, "Fast push reaches x = 5 m")
    assert agrees(moment, decimal("0.625", SECOND))


def test_try_a_25kg_skater_gets_200J_and_the_heavy_one_still_50J():
    scene = load("PUSH_APART")
    light, heavy = scene.objects()
    scene.set_mass(light.id, decimal("25", KILOGRAM))
    scene.run()
    assert vectors_agree(scene.reading(light.id).v, Vector2(decimal("-4", MS), 0.0 * MS))
    assert agrees(energy(scene, light)[0], decimal("200", JOULE))
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(joules(work(scene, light)["by_force"]["push"]), 200.0, 9)
    assert agrees(energy(scene, heavy)[0], decimal("50", JOULE))


def test_try_falling_from_50m_to_30m_loses_the_same_392J_of_potential_energy():
    scene = load("ZERO_OF_POTENTIAL")
    _, below = scene.objects()
    for watch in scene.watches():
        if watch.object_ids == (below.id,):
            scene.unwatch(watch)
    scene.set_position(below.id, at("5", "50"))
    scene.stop_when(scene.watch_position(below.id, decimal("30", METRE), axis=1))
    assert agrees(energy(scene, below)[1], decimal("980", JOULE))
    scene.run()
    potential = energy(scene, below)[1]
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(potential, 587.73, 2) and potential.radius < 1e-6
    # at the stop, 14 mm past 30 m: within one step's travel (20 m/s x 1 ms) of 588 J, outside the action's range (A6.1)
    assert abs(potential.value - 588.0) < 2.0 * 9.8 * 0.02
    moment, _, v = calculated(scene, "Ball below the origin reaches y = 30 m")
    assert agrees(moment, quoted("2.020305", SECOND)) and agrees(
        v.magnitude(), quoted("19.799", MS)
    )


def test_try_a_50kg_ball_has_9820J_done_on_it_and_lands_with_the_light_one():
    scene = load("HEAVY_AND_LIGHT_ENERGY")
    _, heavy = scene.objects()
    scene.set_mass(heavy.id, decimal("50", KILOGRAM))
    scene.run()
    by_weight = joules(work(scene, heavy)["by_weight"])
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(by_weight, 9827.7, 2) and by_weight.radius < 1e-3
    # at the stop, under one step past y = 0: the weight's work is T's change; 9820.19 J lies outside its range (A6.1)
    assert agrees(by_weight, joules(work(scene, heavy)["kinetic_change"]))
    for label in ("2 kg ball reaches y = 0 m", "10 kg ball reaches y = 0 m"):
        moment, _, v = calculated(scene, label)
        assert agrees(moment, quoted("2.01823", SECOND))
        assert agrees(v.magnitude(), quoted("19.8193", MS))


def test_try_the_low_kick_turned_90_degrees_lands_along_z_at_20m_per_s():
    scene = load("KICKS_IN_SPACE")
    low = scene.objects()[0]
    scene.set_velocity(
        low.id,
        spherical(
            decimal("20", MS),
            degrees(decimal("30", DIMENSIONLESS)),
            degrees(decimal("90", DIMENSIONLESS)),
        ),
    )
    scene.run()
    moment, x, v = calculated(scene, "Low kick reaches y = 0 m")
    assert agrees(moment, quoted("2.03661", SECOND))
    assert vectors_agree(x, at("0", "0", "~35.275"))
    assert vectors_agree(v, Vector3(0.0 * MS, decimal("-10", MS), quoted("17.3205", MS)))
    assert agrees(v.magnitude(), decimal("20", MS))


def test_try_thrust_straight_up_does_147_40J_and_the_drone_lands_straight_down():
    scene = load("DRONE_CLIMB")
    [drone] = scene.objects()
    scene.set_force(
        drone.id, "thrust", Vector3(0.0 * NEWTON, decimal("14.8", NEWTON), 0.0 * NEWTON)
    )
    scene.run()
    thrust = joules(work(scene, drone)["by_force"]["thrust"])
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert near(thrust, 147.402, 3) and thrust.radius < 1e-3
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert agrees(thrust, quoted("147.4015", JOULE))
    moment, x, _ = calculated(scene, "Drone reaches v_y = 0 m/s")
    assert agrees(moment, quoted("3.01419", SECOND)) and agrees(x[1], quoted("15.0100", METRE))
    moment, x, v = calculated(scene, "Drone reaches y = 0 m")
    assert agrees(moment, quoted("4.76261", SECOND)) and agrees(v[1], quoted("-17.1698", MS))
    assert v[0].value == 0.0 and v[2].value == 0.0 and x[0].value == 0.0
    assert agrees(energies.kinetic(drone.mass, v), quoted("147.401", JOULE))


# --- the thought experiments ---------------------------------------------------------------


def named(scene):
    return {body.name: body for body in scene.objects()}


def law_verdicts(scene):
    return {row["law"]: row["verdict"] for row in readings.laws(scene)}


def test_the_pull_switched_on_at_10m_sends_the_ball_back_98_2J_richer():
    scene = ran("PULL_SWITCHED_ON_MID_FLIGHT")
    [ball] = scene.objects()
    moment, x, _ = calculated(scene, "Ball reaches v_y = 0 m/s")
    assert agrees(moment, quoted("2.018310", SECOND)) and agrees(x[1], quoted("15.0915", METRE))
    moment, _, v = calculated(scene, "Ball reaches y = 0 m")
    assert agrees(moment, quoted("3.771471", SECOND)) and agrees(v[1], quoted("-17.2164", MS))
    assert agrees(energies.kinetic(ball.mass, v), quoted("148.202", JOULE))
    account = work(scene, ball)
    # A6.1: the action's step, exact for a force constant over it; Euler lagged
    assert account["agrees"] and near(joules(account["by_weight"]), 98.2911, 4)
    system = readings.system(scene)
    assert system["since"]["value"] == 1.0 and system["since_reason"] == "the environment changed"
    assert law_verdicts(scene)["energy"] == "kept"
    history = readings.energy_history(scene, ball.id)
    assert joules(history[0]["mechanical"]).value == 50.0
    at_one = joules(history[1000]["mechanical"])
    assert agrees(at_one, quoted("148.202", JOULE)) and at_one.radius < 1e-5


def test_one_push_does_100J_on_the_platform_ball_700J_on_the_trains_and_the_train_pays_600J():
    scene = ran("WORK_SEEN_FROM_A_TRAIN")
    bodies = named(scene)
    for name, done in (
        ("Ball thrown on the platform", "100"),
        ("Ball thrown on the train", "700"),
        ("Train", "-599.995"),
    ):
        account = work(scene, bodies[name])
        assert account["agrees"], name
        assert agrees(joules(account["kinetic_change"]), decimal(done, JOULE)), name
        assert agrees(joules(account["total"]), decimal(done, JOULE)), name
    seen = readings.relative(
        scene, of=bodies["Ball thrown on the train"].id, seen_from=bodies["Train"].id
    )
    assert abs(seen["velocity"]["components"][0]["value"] - 10.0005) < 1e-9
    assert all(verdict.startswith("changes") for verdict in law_verdicts(scene).values())


def test_twice_the_speed_takes_four_times_the_height_in_the_earths_real_pull():
    loaded = load("CRASH_AS_A_FALL")
    slow, fast = loaded.objects()
    assert near(energy(loaded, slow)[1], 578751.29, 2)
    assert near(energy(loaded, fast)[1], 2314815.13, 2)
    scene = ran("CRASH_AS_A_FALL")
    moment, _, v = calculated(scene, "Car at 100 km/h reaches y = 0 m")
    assert agrees(moment, quoted("2.828772", SECOND)) and abs(v[1].value + 27.779) < 0.001
    moment, _, v = calculated(scene, "Car at 200 km/h reaches y = 0 m")
    assert agrees(moment, quoted("5.657469", SECOND)) and abs(v[1].value + 55.555) < 0.001
    for label in (
        "Car at 100 km/h reaches v_y = -27.7778 m/s",
        "Car at 200 km/h reaches v_y = -55.5556 m/s",
    ):
        calculated(scene, label)


def test_try_the_pull_on_from_the_start_on_at_half_a_second_and_off_again_at_2s():
    scene = load("PULL_SWITCHED_ON_MID_FLIGHT")
    scene.set_field_on("planet", True)
    scene.run()
    moment, x, _ = calculated(scene, "Ball reaches v_y = 0 m/s")
    assert agrees(moment, quoted("1.018307", SECOND)) and agrees(x[1], quoted("5.0915", METRE))
    moment, _, v = calculated(scene, "Ball reaches y = 0 m")
    assert agrees(moment, quoted("2.036614", SECOND)) and agrees(v[1], quoted("-10.000", MS))
    scene = load("PULL_SWITCHED_ON_MID_FLIGHT")
    scene.schedule_field("planet", decimal("0.5", SECOND), True)
    scene.run()
    moment, _, v = calculated(scene, "Ball reaches y = 0 m")
    assert agrees(moment, quoted("2.951928", SECOND)) and agrees(v[1], quoted("-14.0784", MS))
    scene = load("PULL_SWITCHED_ON_MID_FLIGHT")
    [ball] = scene.objects()
    scene.schedule_field("planet", decimal("2", SECOND), False)
    scene.stop_at_time(decimal("4", SECOND))
    scene.run()
    assert abs(scene.reading(ball.id).v[1].value - 0.179818) < 1e-6
    assert near(energy(scene, ball)[2], 0.016, 3)


def test_try_on_a_train_at_rest_the_push_does_100J_and_on_one_running_back_minus_500J():
    for speed, ball_work, train_work in (("0", "100", "0.005"), ("-30", "-500", "600.005")):
        scene = load("WORK_SEEN_FROM_A_TRAIN")
        bodies = named(scene)
        for name in ("Ball thrown on the train", "Train"):
            scene.set_velocity(bodies[name].id, Vector2(decimal(speed, MS), 0.0 * MS))
        scene.run()
        ball = work(scene, bodies["Ball thrown on the train"])
        train = work(scene, bodies["Train"])
        assert agrees(joules(ball["kinetic_change"]), decimal(ball_work, JOULE)), speed
        assert agrees(joules(train["kinetic_change"]), decimal(train_work, JOULE)), speed


def test_try_a_third_car_from_9_82m_lands_at_50km_per_h_and_a_lighter_car_with_half_the_energy():
    scene = load("CRASH_AS_A_FALL")
    third = scene.add_body(
        "Car at 50 km/h",
        x=at("-8", "9.82"),
        v=Vector2(0.0 * MS, 0.0 * MS),
        mass=decimal("1500", KILOGRAM),
    )
    scene.watch_position(third.id, 0.0 * METRE, axis=1)
    scene.run()
    _, _, v = calculated(scene, "Car at 50 km/h reaches y = 0 m")
    assert abs(-v[1].value * 3.6 - 50.0) < 0.01
    scene = load("CRASH_AS_A_FALL")
    slow = scene.objects()[0]
    scene.set_mass(slow.id, decimal("750", KILOGRAM))
    assert near(energy(scene, slow)[1], 289375.65, 2)


@pytest.mark.parametrize("preset", EVERY, ids=lambda preset: preset.key)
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


def schedule(scene):
    """The scheduled changes as plain rows, without the handles."""
    return [
        {k: v for k, v in row.items() if k != "change"} for row in readings.schedule_rows(scene)
    ]


@pytest.mark.parametrize("preset", EVERY, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_the_guide_shows_its_program(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(
        r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE
    ), f"{preset.key} has no moment-by-moment paragraph"
    from tests.explainer_format import shows_its_program

    assert shows_its_program(preset), f"{preset.key}: the Guide shows no program in place of the recipe"
