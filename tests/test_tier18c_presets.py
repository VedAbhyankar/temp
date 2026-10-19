"""Tier 18c's presets: the recombination base case and its breakdown against Planck's z_*.

Each explainer's code block must build the very scene its preset builds (the same check the Tier 0 presets pass), and
the figures the presets carry are the calculator's own.
"""

import re

import pytest

from engine.tier0_kinematics_scalar import quantity
from simulation import presets, readings
from simulation.presets.tier18c import TIER18C_PRESETS, saha_half, saha_tau_one
from simulation.scene import Scene


@pytest.mark.parametrize("preset", TIER18C_PRESETS, ids=lambda preset: preset.key)
def test_every_explainer_code_builds_the_same_scene_as_its_preset(preset):
    [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
    built_by_hand = Scene()
    namespace = {"scene": built_by_hand, **{name: getattr(quantity, name) for name in quantity.__all__}}
    exec(code, namespace)
    built_by_preset = presets.load(preset)
    assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset)


@pytest.mark.parametrize("preset", TIER18C_PRESETS, ids=lambda preset: preset.key)
def test_every_explainer_has_a_moment_by_moment_paragraph(preset):
    assert re.search(r"^At t = [0-9.]+", preset.explainer, re.MULTILINE), preset.key


def test_saha_half_ionisation_is_the_calculators_value_with_its_range():
    z, prediction = saha_half()
    assert abs(z - 1369.0551137892944) < 1e-9
    assert prediction.radius > 1.0


def test_the_breakdown_separates_saha_from_planck_z_star_by_more_than_five_sigma():
    from simulation.data import compare
    from simulation.datasets.cosmology import PLANCK_Z_STAR

    _, half = saha_half()
    _, tau = saha_tau_one()
    assert compare("Saha", half, PLANCK_Z_STAR).verdict == "disagrees"
    assert compare("Saha", tau, PLANCK_Z_STAR).verdict == "disagrees"
