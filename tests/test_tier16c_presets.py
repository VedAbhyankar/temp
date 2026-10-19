"""Tier 16c's presets: THOMAS_DOUBLET and WIGNER_SWEEP are registered, hold one body at rest, have their explainers' sections
in order, and print the engine's own figures; the evidence rows agree or disagree as the budget says (A16c.2, A16c.3)."""

from engine.tier16c_thomas import spin_orbit as so
from engine.tier16c_thomas.wigner import wigner_angle_perpendicular
from simulation.presets import TIER16C_PRESETS
from simulation.presets.tier16c_thomas import (
    SWEEP_BETAS,
    THOMAS_DOUBLET,
    WIGNER_SWEEP,
    dimensionless,
    sweep_rows,
    thomas_evidence,
)

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def _text(preset):
    return preset.explainer


def test_the_two_are_registered_under_tier_sixteen_c():
    keys = [p.key for p in TIER16C_PRESETS]
    assert keys == ["THOMAS_DOUBLET", "WIGNER_SWEEP"]
    assert all(p.tier == "16c" for p in TIER16C_PRESETS)
    assert all(p.explainer.strip() for p in TIER16C_PRESETS)


def test_each_explainer_has_its_sections_in_order():
    for preset in TIER16C_PRESETS:
        positions = [_text(preset).find(section) for section in SECTIONS]
        assert all(p >= 0 for p in positions), preset.key
        assert positions == sorted(positions), preset.key


def test_the_doublet_explainer_prints_the_engine_s_figures():
    text = _text(THOMAS_DOUBLET)
    assert f"{so.doublet(thomas=False).value:.6f} cm⁻¹" in text
    assert f"{so.doublet(thomas=True).value:.6f} cm⁻¹" in text
    assert f"{so.doublet_with_anomaly(thomas=True).value:.6f} cm⁻¹" in text
    assert f"{so.model_error(anomaly=True).value:.4e} cm⁻¹" in text
    assert f"{so.model_error(anomaly=False).value:.4e} cm⁻¹" in text


def test_the_sweep_explainer_prints_each_beta_row_from_the_engine():
    text = _text(WIGNER_SWEEP)
    for beta, angle, cos_matrix in sweep_rows():
        assert f"| {beta} |" in text, beta
        assert f"{angle.value:.9f}" in text, beta
        assert f"{cos_matrix.value:.9f}" in text, beta
    assert len(sweep_rows()) == len(SWEEP_BETAS)


def test_the_sweep_angle_at_point_six_is_two_arctan_one_ninth():
    angle = wigner_angle_perpendicular((dimensionless(0.6), dimensionless(0), dimensionless(0)),
                                       (dimensionless(0), dimensionless(0.6), dimensionless(0)))
    assert abs(angle.value - 0.22131444234779) < 1e-12


def test_the_evidence_rows_split_the_plain_sum_from_the_thomas_half():
    from engine.tier16b_fine_structure.constants import LIGHT_CM_PER_S
    from simulation.datasets.hydrogen_lines import NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM

    plain, half, with_anomaly = thomas_evidence(None)
    nist_hz = NIST_SPLITTING_CM * LIGHT_CM_PER_S
    sigma_hz = NIST_SPLITTING_SIGMA_CM * LIGHT_CM_PER_S
    # the plain sum is far beyond the measurement; the Thomas half with the anomaly lies within 3 combined sigma
    assert abs(plain[1].value - nist_hz) > 1e4 * sigma_hz
    model_hz = so.model_error(anomaly=True).value * LIGHT_CM_PER_S
    assert abs(with_anomaly[1].value - nist_hz) <= 3.0 * (model_hz**2 + sigma_hz**2) ** 0.5
    assert half[1].radius > 0.0
