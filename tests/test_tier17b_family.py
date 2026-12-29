"""Tier 17b's preset family: ELECTRON_ANOMALY, KUSCH_FOLEY_1948, KLEIN_NISHINA_SWEEP, THOMSON_BREAKDOWN and ALPHA_TEN_TIMES. All
five are calculator presets: the scene holds one body at rest, and each explainer's numbers are the engine's, checked here by
recomputing them.
"""

import math

from simulation import presets
from simulation.presets import tier17b

KEYS = ("ELECTRON_ANOMALY", "KUSCH_FOLEY_1948", "KLEIN_NISHINA_SWEEP", "THOMSON_BREAKDOWN", "ALPHA_TEN_TIMES")
SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### What it shows",
            "### Build it yourself")  # fmt: skip


def test_all_five_are_registered_and_hold_one_body_at_rest():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier17b.TIER17B_PRESETS
        assert preset.tier == "17b"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0
        for section in SECTIONS:
            assert section in preset.explainer


def test_the_series_residuals_are_minus_the_omitted_terms():
    for order in tier17b.ORDERS:
        residual = tier17b.series(tier17b.ALPHA, order) - tier17b.MEASURED_ANOMALY.value.value
        omitted = tier17b.NEXT_COEFFICIENT[order] * (tier17b.ALPHA / math.pi) ** (order + 1)
        assert residual * omitted < 0.0  # the residual opposes the omitted term's sign
        assert abs(residual + omitted) < 0.5 * abs(omitted)  # and is close to minus it


def test_every_order_agrees_with_fan_s_measurement_within_its_model_error():
    from simulation.epistemic.data import compare
    for theory, prediction, measurement, model in tier17b.anomaly_evidence(None):
        assert compare(theory, prediction, measurement, model).verdict == "agrees", theory


def test_schwinger_s_first_term_is_half_of_alpha_over_pi_and_agrees_with_kusch_and_foley():
    assert math.isclose(tier17b.schwinger_first_term(), tier17b.ALPHA / (2.0 * math.pi), rel_tol=1e-6)
    for theory, prediction, measurement, model in tier17b.kusch_foley_evidence(None):
        separation = abs(prediction.value - measurement.value.value) / measurement.sigma.value
        assert abs(separation - 0.57) < 0.02  # the explainer's 0.6 standard uncertainties
        assert "0.6 standard uncertainties" in presets.find_preset("KUSCH_FOLEY_1948").explainer


def test_the_klein_nishina_ratios_are_the_engine_s_and_fall_with_energy():
    table = tier17b.sweep_table()
    values = [ratio for _, ratio in table]
    assert values == sorted(values, reverse=True)
    assert abs(tier17b.ratio_to_thomson(0.5) - 0.43468) < 1e-5  # the explainer's 0.43468 at 0.5 MeV


def test_the_alpha_ten_times_series_converges_to_its_explainer_s_figures():
    terms = tier17b.ten_alpha_series()
    assert abs(terms[0] - 0.0116141) < 1e-7
    assert abs(terms[2] - 0.0114517) < 1e-7
    assert abs(tier17b.ten_alpha() - 0.0729735) < 1e-6
