"""Tier 9's presets: built by the Scene's public calls alone, each explainer with its sections,
its code building the very same scene; and the acceptance scenarios' numbers, read from
short runs.
"""

import ast
import math
import inspect
import re

import pytest

from simulation import presets, readings
from simulation.scene import Scene

TIER9 = [preset for preset in presets.ALL if preset.tier == 9]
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


def test_the_presets_begin_with_the_specs_four_acceptance_scenarios():
    keys = [preset.key for preset in TIER9]
    assert keys[:4] == ["SPRING_AND_MASS", "DAMPED_THREE_WAYS", "RESONANCE", "CHAIN_WAVE_SPEED"]


@pytest.mark.parametrize("preset", TIER9, ids=lambda preset: preset.key)
def test_every_preset_is_built_by_the_scenes_public_calls_alone(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == "scene":
                assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
        assert not (isinstance(node, ast.Attribute) and node.attr == "particle")


@pytest.mark.parametrize("preset", TIER9, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^At t = [0-9.]+", text, re.MULTILINE), preset.key
    assert "**" not in text.split("```python")[0], preset.key  # no emphasis markers
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {**vars(inspect.getmodule(preset.build)), "scene": by_hand})
    by_preset = presets.load(preset)
    assert readings.snapshot(by_hand) == readings.snapshot(by_preset)
    assert sorted(by_hand.springs()) == sorted(by_preset.springs())


def test_the_damped_blocks_keep_to_their_closed_forms_and_their_heat_balances_the_account():
    scene = presets.load(presets.find_preset("DAMPED_THREE_WAYS"))
    scene.stop_at_time(scene.step_size * 100)
    scene.run()
    for obj in scene.objects():
        assert scene.agrees_with_calculator(obj.id), obj.name
    assert readings.system(scene)["ledger_kept"] is True


def test_on_the_moon_the_slinkys_bottom_waits_t0_over_root_48_as_on_the_earth():
    preset = presets.find_preset("SLINKY_ON_THE_MOON")
    scene = presets.load(preset)
    scene.run()
    (row,) = readings.event_rows(scene)
    window = row["window"]
    assert abs(window["value"] - 1.77 / 48**0.5) <= window["radius"]  # 0.255477 s
    [(_, predicted, measured)] = preset.evidence(scene)
    assert abs(predicted.value - measured.value.value) < 3.0 * measured.sigma.value  # agrees


def test_a_chain_of_beads_rings_below_the_bars_note_by_at_most_x_squared_over_6():
    import math

    scene = presets.load(presets.find_preset("A_MILLION_BEADS"))
    for count in (6, 24):
        lowest = scene.chain_modes(f"{count} beads")[1][0].value / (2.0 * math.pi)
        x = math.pi / (2 * count)
        assert lowest == pytest.approx(count * 5200.0 / math.pi * math.sin(x), rel=1e-12)
        assert 0.0 < 1.0 - lowest / 2600.0 <= x * x / 6.0


def test_galileos_wide_pendulum_swings_with_the_agms_period_and_falls_behind():
    from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
    from engine.tier1_vectors.angles import cos, degrees
    from engine.tier9_oscillation.elliptic import period_ratio

    scene = presets.load(presets.find_preset("GALILEO_AT_EIGHTY_DEGREES"))
    scene.run()
    crossings = {}
    for row in readings.event_rows(scene):
        crossings.setdefault(row["watch"].split(" reaches")[0], []).append(row["window"])
    g = 9.82022  # the scene's Earth at the bobs, GM / r^2, to six figures
    for name, swing in (("At 80 degrees", "80"), ("At 2 degrees", "2")):
        first, _, third = crossings[name][:3]
        ratio = period_ratio(cos(degrees(decimal(swing, DIMENSIONLESS)) * 0.5))
        exact = 2.0 * 3.141592653589793 * (1.0 / g) ** 0.5 * ratio.value
        # The cord's stretch lengthens the period by at most 0.26 mm / 2 m of itself (0.0003 s).
        reach = first["radius"] + third["radius"] + 0.0003
        assert abs(third["value"] - first["value"] - exact) <= reach, name


def test_the_millennium_bridges_evidence_sets_the_mode_beside_dallards_measured_0_80_hz_and_no_crowd():
    from simulation import data

    preset = presets.find_preset("MILLENNIUM_BRIDGE_CROWD")
    scene = presets.load(preset)
    [(theory, predicted, measured)] = preset.evidence(scene)  # no row for the untraced 165
    assert measured.label == "Millennium Bridge, south span, lateral"
    assert measured.value.value == 0.80 and abs(predicted.value - 0.770001) < 1e-6
    assert data.compare(theory, predicted, measured).verdict == "undecided"


def test_dallards_limiting_number_for_the_measured_south_span_is_8_pi_f_m_zeta_over_k():
    import math

    from simulation.datasets import find
    from simulation.presets.tier9 import dallard_limiting_number

    rows = find("OSCILLATORS").measurements
    frequency = rows["Millennium Bridge, south span, lateral"].value
    mass = rows["Millennium Bridge, south span, modal mass, measured"].value
    walker = rows["Millennium Bridge, damping per walker"].value
    omega = 2 * math.pi * frequency.value
    for end, expected in (("low end", 64.34), ("high end", 85.79)):
        zeta = rows[f"Millennium Bridge, damping ratio measured, {end}"].value
        limit = dallard_limiting_number(frequency, mass, zeta, walker).value
        assert limit == pytest.approx(expected, abs=0.005)
        closed = 8 * math.pi * frequency.value * mass.value * zeta.value / walker.value
        assert limit == pytest.approx(closed, rel=1e-12)
        # at the limit the walkers' negative damping k N / 2 equals the damping 2 zeta M omega
        assert limit * walker.value / 2 == pytest.approx(2 * zeta.value * mass.value * omega, rel=1e-12)


@pytest.mark.slow
def test_the_measured_south_span_keeps_to_its_closed_forms_under_the_empty_deck_and_both_crowds():
    scene = presets.load(presets.find_preset("MILLENNIUM_BRIDGE_AS_MEASURED"))
    assert scene.run()
    for obj in scene.objects():
        assert scene.agrees_with_calculator(obj.id), obj.name


def test_the_below_critical_crowd_of_forty_walkers_lets_the_sway_die_and_stays_out_of_step():
    # Walkers on a deck at 0.6% damping, 40 below N_c = 63.5: the sway goes from 10 mm to 6.49 mm in 60 s, the order r is 0.155.
    preset = presets.find_preset("MILLENNIUM_BRIDGE_BELOW_CRITICAL")
    scene = presets.load(preset)
    assert scene.run()
    assert scene.walker_count("Walkers") == 40
    assert scene.walker_order("Walkers") == pytest.approx(0.155, abs=0.01)
    deck = next(o for o in scene.objects() if o.name == "South span")
    body = scene.get_object(deck.id)
    amplitude = math.hypot(body.particle.x[0].value, body.particle.v[0].value / (2 * math.pi * 0.80))
    assert amplitude == pytest.approx(0.00649, abs=0.0002)


@pytest.mark.slow
def test_the_crowd_that_grows_steps_on_and_its_sway_and_order_grow_together():
    # 5 walkers a second from t = 0: 401 on by t = 80 s, the sway 87.1 mm, the order r = 0.847. The run stops
    # at 80 s, before the reduction's bound (A9.29) is reached near 90 to 100 s.
    preset = presets.find_preset("MILLENNIUM_BRIDGE_CROWD_GROWS")
    scene = presets.load(preset)
    assert scene.run()
    assert scene.walker_count("Walkers") == 401
    assert scene.walker_order("Walkers") == pytest.approx(0.847, abs=0.01)
    deck = next(o for o in scene.objects() if o.name == "South span")
    body = scene.get_object(deck.id)
    amplitude = math.hypot(body.particle.x[0].value, body.particle.v[0].value / (2 * math.pi * 0.80))
    assert amplitude == pytest.approx(0.0871, abs=0.001)
    assert amplitude > 0.01  # the sway has grown from its 1 cm start


@pytest.mark.slow
def test_the_retrofit_keeps_the_same_crowd_from_swaying_the_span():
    # The same crowd as the one that grows, on the span at 20% damping (Dallard et al.'s synopsis): at 80 s,
    # 401 walkers on, the sway is 0.38 mm from its 10 mm start and the order is 0.059, the random level.
    preset = presets.find_preset("MILLENNIUM_BRIDGE_RETROFIT")
    scene = presets.load(preset)
    assert scene.run()
    assert scene.walker_count("Walkers") == 401
    assert scene.walker_order("Walkers") == pytest.approx(0.059, abs=0.005)
    deck = next(o for o in scene.objects() if o.name == "South span")
    body = scene.get_object(deck.id)
    amplitude = math.hypot(body.particle.x[0].value, body.particle.v[0].value / (2 * math.pi * 0.80))
    assert amplitude < 0.001
