"""Tier 11b's presets: each built by the Scene's public calls, each explainer whole and its code
the preset's, and the quick ones run to their numbers (docs/plans/tier11b.md, commit 15)."""

import ast
import inspect
import re

import pytest

from simulation import presets
from simulation.presets import tier11b

SECTIONS = (
    "**The question.**",
    "**The calculator's answer.**",
    "**In the scene.**",
    "**Look.**",
    "**What it shows.**",
    "**Try.**",
    "**Build it yourself.**",
    "**Sources.**",
)


@pytest.mark.parametrize("preset", tier11b.TIER11B_PRESETS, ids=lambda p: p.key)
def test_each_preset_uses_the_scenes_public_calls_and_its_explainer_shows_its_code(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and getattr(node.value, "id", None) == "scene":
            assert not node.attr.startswith("_"), f"{preset.key} reaches into scene.{node.attr}"
    text = preset.explainer
    places = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in places) and places == sorted(places), preset.key
    assert re.search(r"^\*t = [0-9.]+", text, re.MULTILINE)
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    body = inspect.getsource(preset.build).split(":\n", 1)[1]
    assert code.split() == body.split()


def test_faradays_ring_runs_to_its_two_pulses():
    scene = presets.load(presets.find_preset("FARADAYS_RING"))
    rings = scene.induction().rings
    readings = []
    for stop in (0.0001, 0.0021):
        while scene.time.value < stop - 1e-12:
            scene.step()
        readings.append(rings["Galvanometer's coil"].ring.current.value)
    assert abs(readings[0] + 18.28e-3) < 0.01e-3 and abs(readings[1] - 18.34e-3) < 0.01e-3


def test_the_rlc_circuit_at_resonance_runs_to_one_tenth_of_an_ampere_per_volt():
    scene = presets.load(presets.find_preset("RLC_RESONANCE"))
    scene.run()
    record = scene.induction().rings["Circuit"]
    assert abs(record.ring.current.value / record.emf.value - 0.1) < 1e-3
    assert scene.induction().ledger()["kept"]


def test_the_lc_circuit_passes_its_energy_to_the_coil_and_back_with_its_account_kept():
    scene = presets.load(presets.find_preset("LC_SLOSH"))
    assert scene.induction().ledger()["kept"]  # A11.31: before any step the account is empty
    record = scene.induction().rings["Circuit"]
    while scene.time.value < 0.00005 - 1e-12:  # a quarter period, to the step's grid
        scene.step()
    coil = 0.5 * 0.001 * record.ring.current.value**2
    assert abs(coil - 0.5e-6) < 1e-10 and abs(record.charge.value) < 0.011e-6
    scene.run()
    assert abs(record.charge.value - 0.996593e-6) < 1e-11
    assert scene.induction().ledger()["kept"]  # A11.31: the field's own energy sets the share
