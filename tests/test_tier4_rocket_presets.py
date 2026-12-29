"""Tier 4's rockets as presets: Tsiolkovsky's 1903 speeds inside each run's bracket, two stages
779.8 m/s ahead of one, a gravity loss of 683.66 m/s against g t = 687.42, and Goddard's
1926 record flown by 117 N turning over, out of reach of 40 N. Each explainer's code builds
the very same scene.
"""

import ast
import functools
import inspect
import math
import re

import pytest

from mathematics.core import quantity
from mathematics.geometry import vector
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from simulation import presets
from simulation.observables import readings
from simulation.mixins import rockets
from simulation.presets.tier4_rockets import TIER4_ROCKET_PRESETS
from simulation.scene import Scene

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


@functools.cache
def ran(key):
    scene = presets.load(presets.find_preset(key))
    assert scene.run(), f"{key} never reached its stop"
    return scene


def gains(scene):
    return {row["name"]: row for row in rockets.rows(scene)}


@pytest.mark.parametrize("preset", TIER4_ROCKET_PRESETS, ids=lambda p: p.key)
def test_every_rocket_preset_is_built_by_public_calls_and_its_explainer_builds_the_same(preset):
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
    namespace = {
        "scene": by_hand,
        **{name: getattr(quantity, name) for name in quantity.__all__},
        **{name: getattr(vector, name) for name in ("Vector", "Vector2", "Vector3")},
        "KILOGRAM": KILOGRAM,
        "NEWTON": NEWTON,
    }
    exec(code, namespace)
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_tsiolkovskys_speeds_lie_inside_each_runs_bracket():
    found = gains(ran("TSIOLKOVSKY_1903"))
    for ratio in (1, 2, 5, 10):
        row = found[f"M1/M = {ratio}"]
        lower, upper = row["gain bracket"]
        assert lower <= 5700 * math.log(1 + ratio) <= upper  # A4.13
        assert row["gain continuous"] == pytest.approx(5700 * math.log(1 + ratio), abs=1e-6)


def test_two_stages_beat_one_by_the_derived_gain():
    found = gains(ran("TWO_STAGES"))
    one, two = found["One stage"], found["Two stages"]
    assert two["gain continuous"] - one["gain continuous"] == pytest.approx(
        3000 * math.log(1900 * 2980 / (3700 * 1180)), abs=1e-6
    )
    assert [m for _, m in two["drops"]] == [720.0, 180.0]
    assert "momentum" not in ran("TWO_STAGES").law_breaks()  # A4.13, A4.14


def test_the_climbing_rocket_loses_a_little_less_than_g_t_of_its_engines_gain():
    scene = ran("GRAVITY_LOSS")
    named = {o.name: o for o in scene.objects()}
    free = named["In free space"].particle.v.components[1].value
    climbing = named["Against the Earth's pull"].particle.v.components[1].value
    loss = free - climbing
    assert 680.0 < loss < 9.82022 * 70  # g(y) <= g0: the loss is below g0 t_b
    assert loss == pytest.approx(683.66, abs=0.01)


def test_goddards_record_is_flown_by_117_n_turning_over_and_missed_by_40_n():
    scene = ran("GODDARD_1926")
    named = {o.name: o for o in scene.objects()}
    record = named["117 N, the record"]
    x = record.particle.x
    assert x.components[0].value == pytest.approx(56.08, rel=0.01)
    assert abs(x.components[1].value) < 0.2
    assert max(scene.trace(record.id).column("x", 1)) == pytest.approx(12.50, rel=0.01)
    estimate = named["40 N, the estimate"].particle.x
    assert estimate.components[0].value - (-10.0) < 0.5 * 40 / 3.823 * 2.5**2  # a t^2 / 2


def test_goddards_figures_are_statements_and_the_run_sits_beside_them_undecided():
    from simulation.datasets import find

    diary = find("GODDARD_1926")
    assert diary["Goddard 1926: the height it rose, 41 ft"].value.value == pytest.approx(12.4968)
    assert diary["Goddard 1926: the distance it went, 184 ft"].value.value == pytest.approx(56.0832)
    assert "41 feet & went 184 feet in 2.5 secs." in diary.source.where
    preset = presets.find_preset("GODDARD_1926")
    rows = readings.evidence(ran("GODDARD_1926"), preset)
    assert {row["verdict"] for row in rows} == {"undecided"}  # A0.40: no printed sigma
    found = {row["theory"]: row["prediction"]["value"] for row in rows}
    assert found["117 N, the record: its highest point"] == pytest.approx(12.39, abs=0.01)
    assert found["117 N, the record: its distance at 2.5 s"] == pytest.approx(55.82, abs=0.01)
