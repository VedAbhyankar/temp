"""Tier 15c: the preset SHAPIRO_DELAY_CASSINI (simulation/presets/tier15c.py), in the pattern of SUN_BENDS_LIGHT.

The Scene holds the Sun and the ray; its evidence sets the metric's γ − 1 = 0 beside Cassini's measured value,
and the run's numbers (physics/relativity/general/shapiro.py) are the explainer's.
"""

import math

from physics.relativity.general import shapiro
from simulation import presets
from simulation.datasets.shapiro_delay import CASSINI_GAMMA, SHAPIRO_DELAY_DATA


def test_the_preset_is_found_and_builds_the_sun_and_the_ray_at_cassini_geometry():
    preset = presets.find_preset("SHAPIRO_DELAY_CASSINI")
    assert preset.tier == "15c"
    scene = presets.load(preset)
    assert len(scene.objects()) == 2


def test_the_evidence_sets_the_metrics_gamma_minus_one_beside_cassini_within_one_sigma():
    preset = presets.find_preset("SHAPIRO_DELAY_CASSINI")
    [(theory, prediction, measurement)] = preset.evidence(presets.load(preset))
    assert theory.startswith("Tier 15c")
    assert prediction.value == 0
    assert measurement is SHAPIRO_DELAY_DATA[CASSINI_GAMMA]
    assert math.isclose(shapiro.cassini_evidence()["sigma_vs_cassini"], -2.1 / 2.3)  # 0.91σ below, A0.40


def test_the_run_numbers_the_explainer_quotes_are_the_engine_values():
    evidence = shapiro.cassini_evidence()
    assert abs(evidence["delay_seconds"] * 1e6 - 255.735969) < 1e-6  # the run, 255.735969 μs
    assert abs(evidence["closed_form_first_order_seconds"] * 1e6 - 255.724037) < 1e-6
    assert abs(evidence["second_order_seconds"] * 1e6 - 0.012043) < 1e-6
    assert abs(evidence["areal_delay_seconds"] * 1e6 - 275.426324) < 1e-6
    assert abs(evidence["metric_gamma_at_r_sun"] - 1.0000016) < 1e-7
