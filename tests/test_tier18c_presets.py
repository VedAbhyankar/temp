"""Tier 18c's presets: the recombination base case and its breakdown against Planck's z_*.

Each explainer's code block must build the very scene its preset builds (the same check the Tier 0 presets pass), and
the figures the presets carry are the calculator's own.
"""

import re

import pytest

from mathematics.core import quantity
from simulation import presets
from simulation.observables import readings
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


def test_the_breakdown_gap_in_redshift_dwarfs_the_ranges_and_draws_no_sigma_verdict():
    """The gap of Saha's redshifts above Planck's z_* is the model's breakdown (A18.4): stated in redshift, it exceeds
    the ranges' widths and z_*'s 3 sigma many times over, and the breakdown preset carries no evidence rows (no verdict)."""
    from simulation.datasets.cosmology import PLANCK_Z_STAR

    z_star = PLANCK_Z_STAR.value.value
    star_box = 3 * PLANCK_Z_STAR.sigma.value
    for z, prediction in (saha_half(), saha_tau_one()):
        least_gap = (z - prediction.radius) - (z_star + star_box)
        assert least_gap > 10 * (2 * prediction.radius + 2 * star_box)  # 18 times at tau = 1, 52 at x_e = 1/2
    [breakdown] = [p for p in TIER18C_PRESETS if p.key == "RECOMBINATION_BREAKDOWN"]
    assert breakdown.evidence is None