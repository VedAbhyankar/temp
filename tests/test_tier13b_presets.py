"""Tier 13b's presets: each is built by the Scene's public calls, runs to its stop with every
event validated, and has an explainer with its sections; the numbers the explainers quote."""

import ast
import inspect

import pytest

from engine.tier13b_relativity.spacetime import C
from simulation import presets, readings
from simulation.presets.tier13b import TIER13B_PRESETS

SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**",
            "**Look.**", "**What it shows.**", "**Try.**", "**Build it yourself.**",
            "**Sources.**")  # fmt: skip


def run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


@pytest.mark.parametrize("preset", TIER13B_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_is_built_by_public_calls_and_explained_in_its_sections(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            assert not (node.value.id == "scene" and node.attr.startswith("_")), preset.key
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key


@pytest.mark.parametrize("preset", TIER13B_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_runs_to_its_stop_with_every_event_validated(preset):
    scene = run(preset.key)
    assert scene.stopped
    assert all(o.validated for o in scene.occurrences()), preset.key
    readings.evidence(scene, preset)


def test_the_muons_clock_reaches_its_mean_life_at_64_point_44_microseconds():
    scene = run("MUONS_AT_GAMMA_29")
    (watch,) = scene.watches()
    assert abs(scene.calculator_moments(watch)[0][0].value - 64.4374e-6) < 1e-10
    rows = readings.evidence(scene, presets.find_preset("MUONS_AT_GAMMA_29"))
    assert [r["verdict"] for r in rows] == ["agrees", "agrees", "disagrees"]


def test_galileos_ether_is_excluded_by_michelson_and_morley_and_lorentz_allowed():
    preset = presets.find_preset("GALILEOS_UNIVERSE")
    rows = readings.evidence(run("GALILEOS_UNIVERSE"), preset)
    assert abs(rows[0]["prediction"]["value"] - 0.4) < 1e-6
    assert [r["verdict"] for r in rows] == ["excluded", "allowed"]


def test_the_stuck_pair_weighs_two_and_a_half_kilograms_and_keeps_its_energy():
    scene = run("HEAVIER_WHEN_STUCK")
    assert abs(readings.relativity(scene)["system"]["rest_mass"].value - 2.5) < 1e-12
    assert readings.system(scene)["energy_kept"]


def test_a_gps_clock_falls_seven_microseconds_a_day_behind():
    scene = run("GPS_CLOCK")
    lag = readings.relativity(scene)["bodies"][0]["lag"]
    assert lag.lower <= 7.2131e-6 <= lag.upper


def test_a_year_at_one_g_ends_at_point_seven_two_c():
    scene = run("ONE_G_FOR_A_YEAR")
    ship = scene.objects()[0]
    assert abs((ship.particle.v[0] / C).value - 0.718733) < 1e-6
