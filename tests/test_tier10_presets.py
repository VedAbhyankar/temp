"""Tier 10's presets: each built by the Scene's public calls alone, each explainer in its
sections with code that builds the same scene, and the race's numbers read from its run.
"""

import ast
import inspect
import math
import re

import pytest

from mathematics.core import quantity
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene

TIER10 = [preset for preset in presets.ALL if preset.tier == 10]
SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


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
    # each section a bold label or, after the emphasis sweep, a "### " heading
    headings = [f"### {section[2:-3]}\n" for section in SECTIONS]
    positions = [max(text.find(bold), text.find(heading))
                 for bold, heading in zip(SECTIONS, headings)]  # fmt: skip
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(\*t|At t) = [0-9.]+", text, re.MULTILINE)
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


def test_the_trojans_lie_in_two_clouds_beyond_60_degrees_and_the_point_l4_disagrees():
    """The TROJANS dataset, read from JPL's catalogue: 6697 ahead of Jupiter and 3936 behind,
    each cloud's mean lead beyond 60 degrees by about 3 degrees, so the point itself, 60, sits
    22 standard errors from the L4 cloud's mean (LAGRANGE_POINTS' first evidence row)."""
    from simulation.epistemic.data import compare
    from simulation.datasets import find

    trojans = find("TROJANS")
    ahead = trojans["The L4 cloud's mean lead over Jupiter, degrees"]
    behind = trojans["The L5 cloud's mean lag behind Jupiter, degrees"]
    assert abs(ahead.value.value - 63.2663) < 1e-9 and abs(ahead.sigma.value - 0.1486) < 1e-9
    assert abs(behind.value.value - 62.1909) < 1e-9
    verdict = compare("L4", quantity.Quantity(60.0), ahead)
    assert verdict.verdict == "disagrees" and 21.9 < verdict.separation < 22.1


def test_the_phase_view_reads_a_system_its_laws_and_its_section_from_the_readings():
    """The sandbox's phase view (viz/views/phase_view.py) reads simulation.readings alone: a run of
    NOETHER_WITH_A_BENT_LAW gives its row, its phase plane, its path in 3D and its laws, the
    eccentricity vector's row naming A5.3."""
    from viz.views import phase_view

    scene = presets.load(presets.find_preset("NOETHER_WITH_A_BENT_LAW"))
    for _ in range(50):
        scene.step()
    shown = phase_view.model(scene)
    assert shown["row"]["name"] == "Orbit" and len(shown["trajectory"]["q"]) == 51
    assert len(shown["phase"]["hamiltonian"]) == 25 and shown["sections"] == []
    laws = {law["symmetry"]: law for law in shown["laws"]}
    assert laws["the inverse square's hidden symmetry"]["bent"] == ["A5.3"]
