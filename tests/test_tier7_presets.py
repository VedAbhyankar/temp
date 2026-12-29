"""Tier 7's presets: the spec's four acceptance scenarios, each read from a run.

A 0.5 kg ball dropped from 1 m onto a floor on the Earth comes back to 1 m at
e = 1, and at e = 0.5 rises to 0.25, 0.0625 and 0.015625 m: h_(n+1) = e^2 h_n,
derived from the energy in the Earth's 1/r potential, which gives
e^2 h / (1 + (1 - e^2) h / R), and the two agree to 0.03 micrometres, far inside
the run's ranges of millimetres. A box tilted 30 degrees lands on its lowest
corner and starts to turn clockwise at 14.4 rad/s, j (r x n) / I; one falling flat
does not turn. Two discs meeting off centre at e = 1 keep momentum, angular
momentum and energy, and their spins. Three stacked boxes sink and tilt, measured
as Tier 8's trigger: the top box 0.506 mm and 1.21 mrad in 200 steps of 1 ms,
and the step refuses at step 246.

Each preset is built by the Scene's public calls alone; each explainer has its
sections, and its code, run, builds the very same scene. Every "Try" line of the
explainers is run here too.
"""

import ast
import inspect
import re
import sys

import pytest

from mathematics.special import angles
from mathematics.core.quantity import DIMENSIONLESS, METRE, SECOND, agrees, decimal
from mathematics.geometry.vector import agrees as vectors_agree
from physics.gravitation.units import EARTH_RADIUS
from mathematics.core.units_rotation import RADIAN_PER_SECOND
from simulation import presets, run_cache
from simulation.observables import readings
from simulation.presets import tier7, tier7_billiards, tier7_ice
from simulation.presets.universes import UNIVERSE_PRESETS
from simulation.scene import Scene, ValidationError

TIER7 = [preset for preset in presets.ALL if preset.tier == 7]
# The alternate universes of Tier 7 write their explainers with ### headings and no emphasis
# markers; tests/test_universes_presets.py checks their sections and their code.
OWN = [preset for preset in TIER7 if preset not in UNIVERSE_PRESETS]
ACCEPTANCE = (
    "BALL_BOUNCES_BACK",
    "BALL_BOUNCES_LOWER",
    "BOX_LANDS_ON_A_CORNER",
    "DISCS_MEET_OFF_CENTRE",
    "THREE_BOX_STACK",
)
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
RADIUS = 0.1  # the ball's, m: its centre is 0.1 m above its lowest point


def load(key):
    return presets.load(presets.find_preset(key))


def body(scene, name):
    [found] = [obj for obj in scene.objects() if obj.name == name]
    return found


def tops(scene, ball):
    """The height of the ball's lowest point at each top, as the event's window has it."""
    return [
        occurrence.state_windows[ball.id][0][1] - decimal("0.1", METRE)
        for occurrence in scene.occurrences()
    ]


def rise_in_the_potential(h, e):
    """The rise after a bounce in the 1/r potential, by energy: a fall through h from
    r = R + h to R gives u^2 = 2 G M h / (R (R + h)); rising at e u to h' gives
    h' / (R + h') = e^2 h / (R + h), so h' = e^2 h / (1 + (1 - e^2) h / R).
    R: the ball's centre's distance from the Earth's centre at the contact."""
    big_r = EARTH_RADIUS.value + RADIUS
    return e * e * h / (1.0 + (1.0 - e * e) * h / big_r)


@pytest.fixture(scope="module")
def runs():
    found = {}

    def run(key):
        if key not in found:
            found[key] = run_cache.run_preset(presets.find_preset(key))
        return found[key]

    return run


def test_the_presets_are_the_specs_four_acceptance_scenarios_first():
    keys = [preset.key for preset in TIER7]
    # the acceptance scenarios keep their order (a preset of Tier 4 that states tier 7 may stand before them)
    assert [key for key in keys if key in ACCEPTANCE] == list(ACCEPTANCE)
    assert len({preset.name for preset in presets.ALL}) == len(presets.ALL)


@pytest.mark.parametrize("preset", TIER7, ids=lambda preset: preset.key)
def test_every_preset_is_built_by_the_scenes_public_calls_alone(preset):
    if preset.program is not None:
        # a program states the scene in the language: no name of the Scene's private state can be written in it
        text = preset.program.read_text()
        assert "scene._" not in text and ".particle" not in text, preset.key
        return
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == "scene":
                assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
        assert not (isinstance(node, ast.Attribute) and node.attr == "particle")


@pytest.mark.parametrize("preset", OWN, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    # a preset built from its program has no module of its own: the names its explainer's code takes are the tier's
    own_mod = (
        sys.modules[preset.build.__module__]
        if preset.program is None
        else tier7_ice
        if preset in tier7_ice.TIER7_ICE_PRESETS
        else tier7_billiards
        if preset in tier7_billiards.TIER7_BILLIARDS_PRESETS
        else tier7
    )
    namespace = {
        **vars(tier7),
        **vars(own_mod),
        "angles": angles,
        "RADIAN_PER_SECOND": RADIAN_PER_SECOND,
        "scene": by_hand,
    }
    exec(code, namespace)
    by_preset = presets.load(preset)
    assert readings.snapshot(by_hand) == readings.snapshot(by_preset)
    assert [readings.watch_label(by_hand, w) for w in by_hand.watches()] == [
        readings.watch_label(by_preset, w) for w in by_preset.watches()
    ]


def test_the_ball_at_e_1_comes_back_to_its_height_of_1_m_after_every_bounce(runs):
    scene = runs("BALL_BOUNCES_BACK")
    ball = body(scene, "Ball")
    events = readings.event_rows(scene)
    assert len(events) == 2 and all(event["validated"] for event in events)
    for height in tops(scene, ball):  # e = 1: h' = h exactly, in the 1/r potential too
        assert agrees(height, decimal("1", METRE)) and height.radius < 0.013
    strikes = readings.contact_rows(scene)
    assert len(strikes) == 3
    for strike in strikes:
        assert strike["expected"]["energy"] and strike["kept"]["energy"]
        assert not strike["expected"]["momentum"]  # the floor stands outside the system
        before = strike["velocities_before"]["Ball"]["v"]["components"][1]["value"]
        after = strike["velocities_after"]["Ball"]["v"]["components"][1]["value"]
        assert abs(after + before) < 1e-9  # u' = -u
    first = scene.contacts()[0]
    assert (
        abs(first.time.value - 0.4514) < 1e-9
        and abs(first.points[0].impulse.value - 4.43285) < 1e-5
    )


def test_the_ball_at_e_half_rises_to_e_squared_of_each_height_in_the_earths_potential(runs):
    scene = runs("BALL_BOUNCES_LOWER")
    ball = body(scene, "Ball")
    assert all(event["validated"] for event in readings.event_rows(scene))
    heights, h = tops(scene, ball), 1.0
    assert len(heights) == 3
    for height in heights:
        h_potential = rise_in_the_potential(h, 0.5)
        h_uniform = 0.25 * h
        assert abs(h_potential - h_uniform) < 1e-7 * h  # (1 - e^2) h / R = 1.2e-7 of it
        assert abs(h_potential - h_uniform) < height.radius / 1e4  # far inside the ranges
        assert height.lower <= h_potential <= height.upper
        assert height.radius < 0.007
        h = h_potential
    for strike in scene.contacts():
        [point] = strike.points
        if point.impulse.value == 0.0:
            continue  # the ball still overlapping, already leaving: no push (A7.6)
        (v0, _), (v1, _) = strike.velocities_before[ball.id], strike.velocities_after[ball.id]
        assert abs(v1[1].value + 0.5 * v0[1].value) < 1e-9  # u' = -e u
        assert not strike.expected["energy"] and not strike.kept["energy"]
    expected, reason = scene.laws()["energy"]
    assert not expected and "e = 0.5" in reason


def test_the_box_landing_on_its_corner_starts_to_turn_clockwise_by_j_r_cross_n_over_i(runs):
    scene = runs("BOX_LANDS_ON_A_CORNER")
    box = body(scene, "Box")
    [strike] = scene.contacts()
    [point] = strike.points  # the lowest corner, 0.1232 m left of the centre
    assert abs(point.position[0].value + 0.123205) < 1e-6
    (v0, w0), (v1, w1) = strike.velocities_before[box.id], strike.velocities_after[box.id]
    assert w0.value == 0.0 and w1.upper < 0.0  # surely turning, clockwise
    j, inertia = point.impulse.value, 2.0 * (0.4**2 + 0.2**2) / 12.0
    lever = point.position[0].value - 0.0  # r x n with n = (0, 1): r_x
    assert abs(w1.value - j * lever / inertia) < 1e-6  # the spin j (r x n) / I
    assert abs(v1[1].value - (v0[1].value + j / 2.0)) < 1e-9  # the push j / m
    assert abs(w1.value + 14.4066) < 1e-4 and abs(j - 3.89773) < 1e-5
    assert box.particle.omega.upper < 0.0


def test_a_box_falling_flat_lands_on_two_corners_and_does_not_turn():
    scene = load("BOX_LANDS_ON_A_CORNER")  # Try: its angle set to 0 before the run
    box = body(scene, "Box")
    scene.set_orientation(box.id, 0.0 * DIMENSIONLESS)
    assert scene.run()
    [strike] = scene.contacts()
    first, second = strike.points
    assert abs(strike.time.value - 0.2856) < 1e-9
    assert abs(first.impulse.value - 4.20698) < 1e-5 and abs(second.impulse.value - 4.20698) < 1e-5
    spin = box.particle.omega
    assert spin.lower <= 0.0 <= spin.upper and spin.radius < 1e-6


def test_the_box_run_on_past_its_stop_refuses_when_its_ranges_outgrow_it():
    scene = load("BOX_LANDS_ON_A_CORNER")  # Try: run past 0.3 s
    scene.stop_at_time(decimal("2", SECOND))
    with pytest.raises(ValidationError, match="too wide to place its outline") as refusal:
        scene.run()
    assert readings.assumptions_behind(refusal.value) == ["A7.19"]
    assert abs(scene.time.value - 0.6258) < 1e-9 and len(scene.contacts()) == 9


def test_two_discs_meeting_off_centre_keep_momentum_angular_momentum_energy_and_spins(runs):
    scene = runs("DISCS_MEET_OFF_CENTRE")
    spinning, resting = body(scene, "Spinning disc"), body(scene, "Disc at rest")
    [strike] = scene.contacts()
    assert strike.proven
    assert (
        strike.expected
        == strike.kept
        == {
            "momentum": True,
            "angular momentum": True,
            "energy": True,
        }
    )
    assert vectors_agree(strike.before["momentum"], strike.after["momentum"])
    for law, value in (("angular momentum", -0.075), ("energy", 2.0625)):
        assert agrees(strike.before[law], strike.after[law])
        assert abs(strike.after[law].value - value) < 1e-9
    assert agrees(spinning.particle.omega, decimal("5", RADIAN_PER_SECOND))
    assert agrees(resting.particle.omega, 0.0 * RADIAN_PER_SECOND)
    v_a, v_b = spinning.particle.v, resting.particle.v
    assert abs(v_b.magnitude().value - 3**0.5) < 1e-4 and abs(v_a.magnitude().value - 1) < 1e-4
    assert abs(v_a.dot(v_b).value) < 1e-4  # equal masses, one at rest: right angles
    laws = {row["law"]: row["verdict"] for row in readings.snapshot(scene)["laws"]}
    assert all(laws[law] == "kept" for law in ("energy", "momentum", "angular momentum"))


def test_try_a_spin_on_the_resting_disc_is_kept_and_e_half_loses_0_5625_j():
    scene = load("DISCS_MEET_OFF_CENTRE")
    resting = body(scene, "Disc at rest")
    scene.set_omega(resting.id, decimal("-3", RADIAN_PER_SECOND))
    assert scene.run()
    assert agrees(resting.particle.omega, decimal("-3", RADIAN_PER_SECOND))
    total = scene.contacts()[0].after["angular momentum"]
    assert abs(total.value + 0.09) < 1e-9
    scene = load("DISCS_MEET_OFF_CENTRE")
    scene.set_restitution(decimal("0.5", DIMENSIONLESS))
    assert scene.run()
    [strike] = scene.contacts()
    assert strike.kept["momentum"] and strike.kept["angular momentum"]
    lost = strike.before["energy"].value - strike.after["energy"].value
    assert abs(lost - 0.5625) < 1e-4 and strike.after["energy"].radius < 0.02


def test_three_stacked_boxes_sink_and_tilt_and_the_step_refuses_at_step_246():
    # Tier 8's trigger, measured: tests/test_tier7_stacking.py asks for the rest.
    scene = load("THREE_BOX_STACK")
    boxes = {name: body(scene, name) for name in ("Box 1", "Box 2", "Box 3")}
    scene.step()
    [first] = readings.contact_rows(scene)
    assert len(first["points"]) == 6 and not first["proven"]
    assert "several points, solved one after another" in first["reasons"]
    for _ in range(199):
        scene.step()
    sinks = {name: (0.1, 0.3, 0.5)[k] - boxes[name].particle.x[1].value for k, name in
             enumerate(boxes)}  # fmt: skip
    assert 0.24e-3 < sinks["Box 1"] < 0.25e-3 and 0.43e-3 < sinks["Box 2"] < 0.44e-3
    assert 0.50e-3 < sinks["Box 3"] < 0.51e-3  # the top box sinks 0.506 mm in 200 steps
    top = boxes["Box 3"].particle
    assert 1.38e-3 < top.orientation.value < 1.39e-3  # and tilts 1.388 mrad
    assert top.x[1].lower <= 0.5 <= top.x[1].upper  # the resting stack within the ranges
    assert len(scene.contacts()) == 200  # one island a step, each solved afresh
    with pytest.raises(ValidationError, match="Box 2's ranges have grown too wide") as refusal:
        for _ in range(400):
            scene.step()
    assert readings.assumptions_behind(refusal.value) == ["A7.19"]
    assert abs(scene.time.value - 0.523) < 1e-9


def test_try_the_stack_at_half_the_step_sinks_half_as_far_and_refuses_later():
    scene = load("THREE_BOX_STACK")
    scene.set_step_size(decimal("0.0005", SECOND))
    top = body(scene, "Box 3").particle
    for _ in range(400):
        scene.step()
    assert 0.25e-3 < 0.5 - top.x[1].value < 0.26e-3
    with pytest.raises(ValidationError, match="too wide"):
        for _ in range(1000):
            scene.step()
    assert abs(scene.time.value - 0.477) < 1e-9


def test_try_the_bounce_at_e_0_8_tops_at_0_81_s_and_0_64_m():
    scene = load("BALL_BOUNCES_LOWER")
    scene.set_restitution(decimal("0.8", DIMENSIONLESS))
    assert scene.run()
    ball = body(scene, "Ball")
    first = scene.occurrences()[0]
    assert abs(first.window.value - 0.8125) < 1e-9
    height = tops(scene, ball)[0]
    assert height.lower <= rise_in_the_potential(1.0, 0.8) <= height.upper


def test_try_the_bounce_at_half_the_step_creeps_half_as_far():
    scene = load("BALL_BOUNCES_BACK")
    scene.set_step_size(decimal("0.0001", SECOND))
    assert scene.run()
    first = tops(scene, body(scene, "Ball"))[0]
    assert abs(first.value - 1.00044) < 1e-5 and first.radius < 0.0023
    assert first.lower <= 1.0 <= first.upper


def test_the_cradle_passes_the_blow_down_the_row_and_one_disc_leaves_at_1_m_per_s(runs):
    scene = runs("NEWTONS_CRADLE")
    strikes = scene.contacts()
    assert [round(strike.time.value, 4) for strike in strikes] == [0.1001, 0.1021, 0.1042, 0.1063]
    for strike in strikes:
        assert (
            strike.kept
            == strike.expected
            == {
                "momentum": True,
                "angular momentum": True,
                "energy": True,
            }
        )
        assert abs(strike.points[0].impulse.value - 1.0) < 1e-9
    for k in range(1, 5):
        v = body(scene, f"Disc {k}").particle.v
        assert abs(v[0].value) < 1e-9 and v[0].lower <= 0.0 <= v[0].upper
    last = body(scene, "Disc 5").particle
    assert abs(last.v[0].value - 1.0) < 1e-9 and abs(last.x[0].value - 0.9997) < 1e-4


def test_in_the_closed_box_walls_change_v_x_floors_v_y_and_the_energy_is_kept(runs):
    scene = runs("SUPERBALL_IN_A_BOX")
    ball = body(scene, "Superball")
    assert len(scene.contacts()) == 9
    for strike in scene.contacts():
        [point] = strike.points
        (v0, _), (v1, _) = strike.velocities_before[ball.id], strike.velocities_after[ball.id]
        level = abs(point.normal[0].value) > 0.5  # a wall's normal
        changed, kept = (0, 1) if level else (1, 0)
        assert abs(v1[changed].value + v0[changed].value) < 1e-9  # reversed: e = 1
        assert abs(v1[kept].value - v0[kept].value) < 1e-9  # untouched
    system = readings.snapshot(scene)["system"]
    assert system["energy_kept"] and abs(system["mechanical_start"]["value"] - 2.09101) < 1e-5


def test_dominoes_on_ice_skate_upright_and_the_last_leaves_at_1_m_per_s(runs):
    scene = runs("DOMINOES_ON_ICE")
    strikes = [s for s in scene.contacts() if len(s.moving_ids) > 1]
    assert [round(s.time.value, 4) for s in strikes] == [0.05, 0.1, 0.15]
    for strike in strikes:
        assert strike.kept["momentum"] and strike.kept["energy"]
    last = body(scene, "Domino 4").particle
    assert abs(last.v[0].value - 1.0) < 1e-5 and abs(last.x[0].value - 0.55) < 1e-5
    for k in range(1, 5):
        domino = body(scene, f"Domino {k}").particle
        assert abs(domino.orientation.value) < 1e-4  # upright: nothing turned it over
        assert domino.orientation.lower <= 0.0 <= domino.orientation.upper


def test_the_moons_bounce_tops_at_the_same_heights_2_459_times_as_late(runs):
    moon, earth = runs("BALL_BOUNCES_ON_THE_MOON"), runs("BALL_BOUNCES_LOWER")
    g_moon = 4.9028001e12 / 1737400.0**2
    ratio = (9.82022 / g_moon) ** 0.5
    assert abs(ratio - 2.4589) < 1e-4
    for on_moon, on_earth in zip(moon.occurrences(), earth.occurrences()):
        assert on_moon.window.lower <= on_earth.window.value * ratio + 1e-3
        assert on_earth.window.value * ratio - 1e-3 <= on_moon.window.upper
    for height, h in zip(tops(moon, body(moon, "Ball")), (0.25, 0.0625, 0.015625)):
        assert height.lower <= h <= height.upper


def test_a_block_on_a_frictionless_slope_slides_at_g_sin_30_and_refuses_when_run_on():
    # Tier 8's second trigger, measured: tests/test_tier7_block_on_a_slope.py asks for friction.
    scene = load("BLOCK_ON_A_FRICTIONLESS_SLOPE")
    block = body(scene, "Block")
    scene.step()
    [first] = scene.contacts()
    assert [round(p.impulse.value, 8) for p in first.points] == [0.00425228, 0.00425228]
    assert scene.run()
    speed = block.particle.v.nominal().magnitude().value
    assert abs(speed - 0.982022) < 1e-6  # g sin 30 x 0.2 s, g = 9.82022 m/s^2
    scene.stop_at_time(decimal("1", SECOND))  # Try: run on
    with pytest.raises(ValidationError, match="too wide to place its outline") as refusal:
        scene.run()
    assert readings.assumptions_behind(refusal.value) == ["A7.19"]
    assert abs(scene.time.value - 0.597) < 1e-9
