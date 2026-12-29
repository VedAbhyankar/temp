"""Tier 12: Maxwell's demon as Szilard's engine, and the price of wiping its memory.

On a slow stroke the one-molecule engine gives k T ln 2 a turn and the erasure costs as much,
so the books balance; the engine runs whole turns on the Scene's clock and repeats from its
seed; every explainer's code builds its preset's scene.
"""

import re

import pytest

from mathematics.core import quantity
from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, decimal
from physics.thermodynamics.units import KELVIN
from simulation import presets
from simulation.observables import readings, system_readings
from simulation.presets.tier12_demon import TIER12_DEMON_PRESETS
from simulation.scene import Scene


def demon_scene(turns, erase=True, seed=3):
    scene = Scene()
    scene.set_step_size(decimal("2e-6", SECOND))
    scene.add_szilard_engine("Demon", decimal("300", KELVIN), decimal("1e-6", METRE),
                             decimal("0.5", METRE_PER_SECOND), erase=erase, seed=seed)  # fmt: skip
    for _ in range(turns):
        scene.step()
    return scene


def test_szilards_work_and_landauers_cost_are_each_kt_ln_2_when_slow():
    row = system_readings.szilard(demon_scene(400), "Demon")
    verdicts = {p["label"]: p["verdict"] for p in row["predictions"]}
    # One seeded draw of 400 turns. With the dalton of CODATA 2022 the work and the net sit 3.0 and
    # 3.6 standard errors from their predictions: "in tension", not "agrees" (tier12_audit.md).
    assert verdicts == {"work": "in tension", "erasure": "agrees", "net": "in tension"}
    work, error = row["averages"]["work"]
    assert abs(work - 1.0) < 0.03 and error < 0.01


def test_a_demon_runs_whole_turns_and_repeats_from_its_seed():
    scene = demon_scene(30)
    first = [turn["work"] for turn in scene.system("Demon").turns]
    assert len(first) == 30
    scene.reset()
    for _ in range(30):
        scene.step()
    assert [turn["work"] for turn in scene.system("Demon").turns] == first
    unpaid = demon_scene(30, erase=False)
    assert len(unpaid.system("Demon").turns) == 60  # a turn is one stroke without erasing
    with pytest.raises(ValueError, match="above zero"):
        unpaid.add_szilard_engine("Bad", decimal("0", KELVIN), decimal("1e-6", METRE),
                                  decimal("1", METRE_PER_SECOND))  # fmt: skip


SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


@pytest.mark.parametrize("preset", TIER12_DEMON_PRESETS, ids=lambda p: p.key)
def test_each_demon_explainer_has_its_sections_and_its_code_builds_the_same_scene(preset):
    text = preset.explainer
    positions = [text.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    by_hand = Scene()
    exec(code, {"scene": by_hand, "KELVIN": KELVIN,
                **{name: getattr(quantity, name) for name in quantity.__all__}})  # fmt: skip
    built = presets.load(preset)

    def settings(scene):
        return [(s.name, s.temperature.value, s.length.value, s.piston_speed.value, s.erase,
                 s.seed) for s in scene.systems()]  # fmt: skip

    assert settings(built) == settings(by_hand)
    assert readings.stop_label(built) == readings.stop_label(by_hand)


def test_a_demon_paid_nothing_draws_work_from_one_bath():
    scene = Scene()
    scene.bend("A12.83", False)  # Landauer's price off
    scene.set_step_size(decimal("1e-6", SECOND))
    scene.add_szilard_engine("Free", decimal("300", KELVIN), decimal("1e-6", METRE),
                             decimal("0.5", METRE_PER_SECOND), erase=True, seed=3)  # fmt: skip
    for _ in range(200):
        scene.step()
    system = scene.system("Free")
    assert len(system.turns) == 200 and all(t["erasure"] == 0.0 for t in system.turns)
    row = system_readings.szilard(scene, "Free")
    verdicts = {p["label"]: p["verdict"] for p in row["predictions"]}
    assert verdicts["work"] == "agrees" and verdicts["net"] == "disagrees"
    scene.reset()
    scene.unbend("A12.83")
    assert system.price and system.turn_time == 2.0 * system.stroke
