"""Tier 14b.3's presets and the bohr magneton's comparison with NIST: the family of the Zeeman effect (sprint 2)."""

import pytest

from physics.quantum.atom import zeeman
from simulation import presets
from simulation.epistemic.data import compare
from simulation.presets.tier14b_zeeman import TIER14B_ZEEMAN_PRESETS, base_evidence

KEYS = ["ZEEMAN_BASE_CASE", "ZEEMAN_HALPHA_TRIPLET", "ZEEMAN_FIELD_SWEEP"]


def test_the_family_has_the_three_presets_and_each_is_found_by_its_key():
    assert [preset.key for preset in TIER14B_ZEEMAN_PRESETS] == KEYS
    for key in KEYS:
        assert presets.find_preset(key) in TIER14B_ZEEMAN_PRESETS


def test_the_derived_bohr_magneton_agrees_with_nist_s_printed_codata_2022_value():
    ((label, prediction, measurement),) = base_evidence(None)
    row = compare(label, prediction, measurement)
    assert row.verdict == "agrees"
    assert row.separation == pytest.approx(0.013, abs=0.002)  # standard uncertainties of NIST's printed value


def test_the_breakdown_is_where_the_normal_step_equals_the_two_p_fine_interval():
    breakdown = zeeman.breakdown_field()
    assert breakdown == pytest.approx(0.78371, abs=1e-5)  # tesla
    assert zeeman.sweep_row(0.99 * breakdown)["weak_valid"]
    assert not zeeman.sweep_row(1.01 * breakdown)["weak_valid"]


def test_the_normal_step_is_linear_in_the_field_across_the_sweep():
    one = zeeman.sweep_row(1.0)["step_cm"]
    for field in (0.5, 2.0, 5.0):
        assert zeeman.sweep_row(field)["step_cm"] == pytest.approx(field * one, rel=1e-12)


def test_each_sub_line_has_one_third_of_its_angular_strength_in_each_delta_m():
    for l_upper, l_lower in ((2, 1), (1, 0), (0, 1)):  # 3d-2p, 3p-2s, 3s-2p
        fractions = zeeman.polarisation_fractions(l_upper, l_lower)
        for q in (-1, 0, 1):
            assert fractions[q] == pytest.approx(1.0 / 3.0, abs=1e-9)


def test_the_sweep_explainer_prints_the_rows_the_calculator_gives():
    text = presets.find_preset("ZEEMAN_FIELD_SWEEP").explainer
    for field in (0.5, 1.0, 2.0, 3.0, 4.0, 5.0):
        row = zeeman.sweep_row(field)
        printed = (f"| {field} | {row['step_cm']:.6f} | {row['step_nm']:.6f} | {row['ratio']:.3f} |")
        assert printed in text, printed
        assert f"| {row['anomaly_cm']:.5f} |" in text
