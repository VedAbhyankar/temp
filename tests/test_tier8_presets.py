"""Tier 8's presets: each built by the Scene's public calls, each explained.

Each explainer has the question, the calculator's answer, the scene, what to look at
moment by moment, what it shows, what to try, and the code that builds it, which, run,
builds the very same scene. The physics each preset shows is tested where it is derived:
tests/test_tier8_constraints.py, tests/test_tier7_block_on_a_slope.py and
tests/test_tier7_stacking.py.
"""

import ast
import inspect
import re
import sys

import pytest

from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene

TIER8 = [preset for preset in presets.ALL if preset.tier == 8]
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)
HEADINGS = tuple(
    f"### {name}"
    for name in ("The question", "The calculator's answer", "In the scene", "Look",
                 "What it shows", "Try", "Build it yourself")
)  # fmt: skip


def test_the_acceptance_scenarios_come_first():
    keys = [preset.key for preset in TIER8]
    assert keys[:2] == ["BLOCK_HOLDS_ON_A_SLOPE", "BLOCK_SLIDES_DOWN_A_SLOPE"]
    assert len({preset.name for preset in presets.ALL}) == len(presets.ALL)


@pytest.mark.parametrize("preset", TIER8, ids=lambda preset: preset.key)
def test_every_preset_is_built_by_the_scenes_public_calls_alone(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id == "scene":
                assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
        assert not (isinstance(node, ast.Attribute) and node.attr == "particle")


@pytest.mark.parametrize("preset", TIER8, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    sections = SECTIONS if text.startswith("**") else HEADINGS  # the older style, or "### "
    positions = [text.find(section) for section in sections]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    assert re.search(r"^(?:At|From) t = [0-9.]+", text, re.MULTILINE), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {**vars(sys.modules[preset.build.__module__]), "scene": by_hand})
    by_preset = presets.load(preset)
    assert readings.snapshot(by_hand) == readings.snapshot(by_preset)
    assert by_hand.friction_table() == by_preset.friction_table() or [
        (a, b) for a, b, _ in by_hand.friction_table()
    ] == [(a, b) for a, b, _ in by_preset.friction_table()]


def test_the_stack_without_memory_runs_its_steps_and_its_top_box_sinks():
    """STACK_WITHOUT_MEMORY steps (obj4 is Box 3): a contact row carries the range e may
    take (A7.6), which the declared estimate's impulse reads; the top box sinks."""
    scene = presets.load(presets.find_preset("STACK_WITHOUT_MEMORY"))
    start = scene.reading("obj4").x[1].value
    for _ in range(5):
        scene.step()
    assert scene.reading("obj4").x[1].value < start
