"""Tier 11a's presets: each explainer's sections and code, and the runs its numbers come from."""

import re

import pytest

import simulation.presets.tier11a as module
from mathematics.core import quantity
from mathematics.core.quantity import METRE, Quantity, agrees
from simulation import presets
from simulation.observables import readings
from simulation.presets.tier11a import TIER11A_PRESETS
from simulation.scene import Scene
from tests.test_simulation_presets import SECTIONS


@pytest.mark.parametrize("preset", TIER11A_PRESETS, ids=lambda preset: preset.key)
def test_every_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    names = {n: getattr(quantity, n) for n in quantity.__all__}
    exec(code, {"scene": by_hand, **vars(module), **names})
    built = presets.load(preset)
    assert readings.snapshot(by_hand) == readings.snapshot(built)
    assert by_hand.what_ifs() == built.what_ifs()


def test_the_cyclotron_returns_to_its_start_and_the_tube_goes_straight():
    scene = presets.load(presets.find_preset("CYCLOTRON_ORBIT"))
    scene.run()
    x = scene.objects()[0].particle.x
    assert abs(x[0].value - 7.06913e-5) < 1e-9  # a hundredth of a step past one turn
    tube = presets.load(presets.find_preset("THOMSONS_TUBE"))
    tube.run()
    place = tube.objects()[0].particle.x
    assert agrees(place[1], Quantity(0.0, METRE))
    assert agrees(place[0], Quantity(0.05, METRE, 1e-12))


def test_the_bent_shell_pushes_inward_and_its_universe_is_excluded():
    preset = presets.find_preset("COULOMB_EXPONENT_BENT")
    scene = presets.load(preset)
    push, _, _ = scene.charge_forces(scene.objects()[0].id)
    assert agrees(push[0], Quantity(-3.72295e-6, push[0].dimension, 1e-11))
    rows = readings.evidence(scene, preset)
    assert [row["verdict"] for row in rows] == ["allowed", "excluded", "excluded"]
