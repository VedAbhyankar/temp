"""Tier 12 - the gas's presets: each built by the Scene's public calls alone, each explainer
with its sections, its moments and code that builds the very same gases, and Boyle's
evidence set beside hard discs."""

import ast
import inspect
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN
from simulation import presets
from simulation.data import compare
from simulation.presets.tier12_gas import TIER12_GAS_PRESETS
from simulation.scene import Scene

SECTIONS = (
    "**The question.**", "**The calculator's answer.**", "**In the scene.**", "**Look.**",
    "**What it shows.**", "**Try.**", "**Build it yourself.**", "**Sources.**",
)  # fmt: skip


def settings(scene):
    return [
        (g.name, g.count, g.low, g.size, g.temperature.value, g.mass.value, g.diameter.value,
         g.seed, g.start, g.walls_kind, g.settle, g.snapshot_spacing)
        for g in scene.gases()
    ] + [scene.step_size.value, scene.stop.value]  # fmt: skip


@pytest.mark.parametrize("preset", TIER12_GAS_PRESETS, ids=lambda preset: preset.key)
def test_each_gas_preset_is_built_by_public_calls_and_its_explainer_builds_the_same(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and getattr(node.value, "id", None) == "scene":
            assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^\*t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    names = {name: getattr(quantity, name) for name in quantity.__all__}
    exec(
        code, {"scene": by_hand, "Vector": Vector, "KILOGRAM": KILOGRAM, "KELVIN": KELVIN, **names}
    )
    assert settings(by_hand) == settings(presets.load(preset))


def test_boyles_rows_agree_with_hard_discs_at_the_runs_packing():
    scene = presets.load(presets.find_preset("BOYLES_J_TUBE"))
    rows = presets.find_preset("BOYLES_J_TUBE").evidence(scene)
    verdicts = [
        compare(theory, prediction, measured).verdict for theory, prediction, measured in rows
    ]
    assert len(rows) == 5 and verdicts.count("agrees") >= 4, verdicts
