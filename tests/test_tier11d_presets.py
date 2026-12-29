"""Tier 11d's presets: each builds by the Scene's public calls, runs to its stop, keeps the
sections of an explainer whose code builds the same tables, and reads its numbers."""

import ast
import inspect
import re

import pytest

from mathematics.core import quantity
from simulation import presets
from simulation.observables import readings, system_readings
from simulation.presets.tier11d import TIER11D_PRESETS
from simulation.presets.tier11d_bench import TIER11D_BENCH_PRESETS
from simulation.scene import Scene

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### Look", "### What it shows", "### Try", "### Build it yourself")  # fmt: skip


def run(preset):
    scene = presets.load(preset)
    while not scene.stopped:
        scene.step()
    return scene


@pytest.mark.parametrize("preset", TIER11D_PRESETS + TIER11D_BENCH_PRESETS, ids=lambda p: p.key)
def test_each_preset_runs_to_its_stop_and_its_explainer_builds_the_same_tables(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and getattr(node.value, "id", None) == "scene":
            assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, **{n: getattr(quantity, n) for n in quantity.__all__}})
    built = run(preset)
    while not by_hand.stopped:
        by_hand.step()
    assert system_readings.report_lines(by_hand) == system_readings.report_lines(built)
    assert readings.stop_label(by_hand) == readings.stop_label(built)


def lines(key):
    return "\n".join(system_readings.report_lines(run(presets.find_preset(key))))


def test_newtons_prism_spreads_400_to_700_nm_over_1_82_degrees_at_least_deviation():
    text = lines("NEWTONS_PRISM")
    assert "least deviation, 400.0 nm: 44.38764°" in text
    assert "least deviation, 700.0 nm: 42.56335°" in text


def test_the_rainbows_bows_and_their_colours_and_the_colourless_what_if():
    text = lines("RAINBOW_FROM_A_DROP")
    assert "primary bow, 589.3 nm: 42.08014°" in text
    assert "secondary bow, 589.3 nm: 50.8871°" in text
    assert "primary bow, 700.0 nm: 42.49309°" in text
    assert "primary bow, 400.0 nm: 40.61958°" in text
    flat = lines("COLOURLESS_RAINBOW")
    assert "primary bow, 400.0 nm: 42.08014°" in flat and "what ifs: colourless" in flat


def test_ptolemys_table_agrees_with_snell_to_70_degrees_and_disagrees_at_80():
    preset = presets.find_preset("PTOLEMY_AGAINST_SNELL")
    rows = readings.evidence(run(preset), preset)
    assert [r["verdict"] for r in rows] == ["agrees"] * 7 + ["disagrees"]


def test_brewsters_water_agrees_and_michelsons_ether_is_excluded():
    for key, verdict in (
        ("BREWSTERS_ANGLE", "agrees"),
        ("MICHELSON_ON_A_MOVING_EARTH", "excluded"),
    ):
        preset = presets.find_preset(key)
        [row] = readings.evidence(run(preset), preset)
        assert row["verdict"] == verdict


def test_the_mirage_turns_rays_shallower_than_0_3276_degrees_and_grounds_the_rest():
    text = lines("MIRAGE_ON_A_HOT_ROAD")
    assert "steepest ray turned back, acos(n_road / n_top): 0.3276°" in text
    assert text.count(": run; power 1") == 2 and text.count(": ground; power 1") == 2


def test_the_negative_slab_images_every_ray_1_m_beyond_it():
    text = lines("NEGATIVE_INDEX_UNIVERSE")
    assert text.count("crosses the axis at x = 2 m") == 3


def test_foucaults_water_delays_light_by_3_333_ns():
    text = lines("LIGHT_SLOWER_IN_WATER")
    assert "16.338 ns" in text and "13.005 ns" in text


def test_the_water_tube_has_no_evidence_row_until_a_measured_water_ratio_is_read():
    preset = presets.find_preset("LIGHT_SLOWER_IN_WATER")
    assert readings.evidence(run(preset), preset) == []


def test_foucaults_1862_speed_is_set_beside_the_exact_c_in_vacuum_and_disagrees():
    preset = presets.find_preset("FOUCAULT_SPEED_OF_LIGHT_1862")
    [row] = readings.evidence(run(preset), preset)
    assert row["verdict"] == "disagrees" and abs(row["separation"] - 6.21) < 0.01
