"""Tier 9's presets: built by the Scene's public calls alone, each explainer with its sections,
its code building the very same scene; and the acceptance scenarios' numbers, read from
short runs.
"""

import ast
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


@pytest.mark.slow  # about five minutes in pure Python, past the two-minute budget (decision 6)
def test_the_chains_periods_read_by_the_watch_fall_short_of_the_strings_by_k_a_squared_over_24():
    import math

    preset = presets.find_preset("CHAIN_BECOMES_STRING")
    scene = presets.load(preset)
    scene.run()
    step = 0.00046875  # the preset's step, dt
    crossings = {}
    for occurrence in scene.occurrences():
        name = scene.get_object(occurrence.watch.object_ids[0]).name.rsplit(" ", 1)[0]
        crossings.setdefault(name, []).append(occurrence.window)
    for count in (4, 8, 16, 32):
        for mode in (1, 2, 3):
            first, _, third = crossings[f"N {count} mode {mode}"][:3]
            period = third.value - first.value  # the rest place crossed twice a period
            omega = 2.0 * math.pi / period
            spacing, mass, stiffness = 1.0 / count, 1.0 / count, 100.0 * count
            ka = mode * math.pi / count  # k a with k = n pi / L, L = 1 m
            string = math.sqrt(stiffness / mass) * spacing * mode * math.pi  # c k
            gap = 1.0 - omega / string
            expected = ka * ka / 24.0
            wave = 2.0 * math.sqrt(stiffness / mass) * math.sin(ka / 2.0)
            integrator = (wave * step) ** 2 / 24.0  # velocity Verlet's frequency shift (A9.6)
            radius = 3.0 * (first.radius + third.radius) / period + ka**4 / 1920.0
            assert abs(gap - (expected - integrator)) <= radius, (count, mode)
