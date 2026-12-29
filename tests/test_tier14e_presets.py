"""Tier 14e's presets: two calculators, each built by public calls, run to its stop, with an
explainer in its sections whose code runs, and the readings the explainers quote."""

import math
import re

import pytest

from physics.quantum.nuclei.alpha import half_life_model
from physics.quantum.nuclei.semf import A_MIN, semf_binding_mev
from simulation import presets
from simulation.observables import readings
from simulation.presets.tier14e import TIER14E_PRESETS, binding_per_nucleon, fitted_r0, gamow_rows

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def run(key):
    scene = presets.load(presets.find_preset(key))
    scene.run()
    return scene


@pytest.mark.parametrize("preset", TIER14E_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_runs_to_its_stop_with_one_body_at_rest(preset):
    scene = run(preset.key)
    assert scene.stopped
    (body,) = scene.objects()
    assert body.name == preset.focus


@pytest.mark.parametrize("preset", TIER14E_PRESETS, ids=lambda preset: preset.key)
def test_each_explainer_has_its_sections_in_order_and_its_code_runs(preset):
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    exec(compile(code, preset.key, "exec"), {})


def test_the_binding_peak_among_the_eight_is_nickel_62():
    per_nucleon = {name: value[2] for name, value in binding_per_nucleon().items()}
    assert max(per_nucleon, key=per_nucleon.get) == "Ni-62"


def test_the_formula_has_rows_for_the_five_heavy_nuclei_only():  # A14e.2
    rows = readings.evidence(run("BINDING_ENERGY_CURVE"), presets.find_preset("BINDING_ENERGY_CURVE"))
    assert len(rows) == 5
    # the formula's own scatter, 3.316 MeV / A, beside the AME sigma: 208Pb, doubly magic, in tension
    verdicts = {row["label"].split()[0]: row["verdict"] for row in rows}
    assert verdicts == {"Fe-56": "agrees", "Ni-62": "agrees", "Pb-208": "in tension",
                        "U-235": "agrees", "U-238": "agrees"}, verdicts
    with pytest.raises(ValueError, match="A14e.2"):
        semf_binding_mev(2, A_MIN - 12)


def test_the_gamow_band_of_one_decade_holds_for_fourteen_of_fifteen_emitters():
    r0 = fitted_r0()
    inside = 0
    outside = []
    for name, Z, A, Q, t, sigma in gamow_rows():
        residual = math.log10(half_life_model(Z, A, Q, r0)) - math.log10(t)
        if abs(residual) < 1.0:
            inside += 1
        else:
            outside.append((name, round(residual, 3)))
    assert inside == 14 and outside == [("Po-210", -1.237)], outside


def test_the_gamow_readings_are_fifteen_rows_one_for_each_emitter():
    rows = readings.evidence(run("ALPHA_DECAY_GAMOW"), presets.find_preset("ALPHA_DECAY_GAMOW"))
    assert len(rows) == 15
    # each emitter against the model fitted to the other fourteen (audit D13): 210Po alone disagrees
    off = [(row["label"].split()[0], row["verdict"]) for row in rows if row["verdict"] != "agrees"]
    assert off == [("Po-210", "disagrees")], off
