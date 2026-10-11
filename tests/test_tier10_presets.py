"""Tier 10's presets: each built by the Scene's public calls alone, each explainer in its
sections with code that builds the same scene, and the race's numbers read from its run.
"""

import ast
import inspect
import math
import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from simulation import presets, readings
from simulation.scene import Scene

TIER10 = [preset for preset in presets.ALL if preset.tier == 10]
SECTIONS = ("**The question.**", "**The calculator's answer.**", "**In the scene.**", "**Look.**",
            "**What it shows.**", "**Try.**", "**Build it yourself.**", "**Sources.**")  # fmt: skip


@pytest.mark.parametrize("preset", TIER10, ids=lambda preset: preset.key)
def test_every_preset_is_built_by_the_scenes_public_calls_alone(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == "scene":
                assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"


@pytest.mark.parametrize("preset", TIER10, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^\*t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, "math": math,
                **{name: getattr(quantity, name) for name in quantity.__all__}})  # fmt: skip
    by_preset = presets.load(preset)
    for a, b in zip(readings.lagrangian_systems(by_hand), readings.lagrangian_systems(by_preset), strict=True):
        assert (a["name"], a["kind"], a["method"]) == (b["name"], b["kind"], b["method"])
        assert a["coordinates"] == b["coordinates"] and a["hamiltonian"] == b["hamiltonian"]
    for a, b in ((by_hand.stop, by_preset.stop), (by_hand.step_size, by_preset.step_size)):
        assert (a.value, a.radius) == (b.value, b.radius)


def test_the_cycloids_beads_pass_the_bottom_together_and_the_wire_lags():
    scene = presets.load(presets.find_preset("BRACHISTOCHRONE_RACE"))
    for _ in range(709):
        scene.step()
    rows = {row["name"]: row for row in readings.lagrangian_systems(scene)}
    crossings = []
    for name in ("Cycloid", "Low on the cycloid"):
        [c] = rows[name]["coordinates"]
        crossings.append(rows[name]["time"] - c["q"] / c["q_dot"])
    expected = math.pi * math.sqrt(0.5 * 6371008.8**2 / 3.986004418e14)
    assert all(abs(t - expected) < 1e-5 for t in crossings)
    [s] = rows["Wire"]["coordinates"]
    assert s["q"] < math.hypot(1.0, math.pi / 2.0) - 0.5
