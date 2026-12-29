"""Tier 11a's historical presets: each explainer's sections and code, and the numbers of the
record they reproduce."""

import re

import pytest

import simulation.presets.tier11a_history as history
from mathematics.core import quantity
from mathematics.core.quantity import SECOND, decimal
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene
from tests.test_simulation_presets import SECTIONS


@pytest.mark.parametrize("preset", history.TIER11A_HISTORY_PRESETS, ids=lambda p: p.key)
def test_every_historical_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    names = {n: getattr(quantity, n) for n in quantity.__all__}
    exec(code, {"scene": by_hand, **vars(history), **names})
    assert readings.snapshot(by_hand) == readings.snapshot(presets.load(preset))


def test_coulombs_balls_push_with_the_twists_the_inverse_square_requires():
    scene = presets.load(presets.find_preset("COULOMBS_BALANCE"))
    pushes = [scene.charge_forces(o.id)[0][1].value for o in scene.objects() if "Needle" in o.name]
    twists = [36.0 * p / pushes[0] for p in pushes]
    assert abs(twists[1] - 145.887) < 1e-3 and abs(twists[2] - 656.340) < 1e-3  # A11.3
    assert abs(pushes[0] - 1.53412e-7) < 1e-12  # 1/3400 grain weight, p. 573


def test_millikans_drop_falls_at_the_speed_his_radius_and_viscosity_give():
    scene = presets.load(presets.find_preset("MILLIKANS_DROP_FALLING_AND_RISING"))
    scene.stop_at_time(decimal("1", SECOND))
    scene.run()
    [falling] = [o for o in scene.objects() if o.name == "Drop 6, field off"]
    v = falling.particle.v[1]
    assert abs(v.value + 0.01021 / 11.842035877) < v.radius + 1e-9  # 10.21 mm in 11.842 s
