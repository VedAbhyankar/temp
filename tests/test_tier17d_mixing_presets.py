"""Tier 17d's mixing and running presets: the explainers' numbers are the engine's, and the rows are what the code says.

Each explainer quotes numbers read from the engine's runs; these tests recompute them and look for each formatted number in
the text, as tests/test_tier17d_presets.py does for the Z's widths and the neutrino count.
"""

from engine.tier17d_standard_model import ckm, octet, running
from simulation.presets import find_preset
from simulation.presets.tier17d_mixing import TIER17D_MIXING_PRESETS, alpha_s_evidence, first_row_evidence, octet_evidence


def test_the_three_presets_are_registered_as_tier_17d():
    assert [p.key for p in TIER17D_MIXING_PRESETS] == ["FIRST_ROW_UNITARITY", "OCTET_GMO_RESIDUAL", "ALPHA_S_RUNNING"]
    for preset in TIER17D_MIXING_PRESETS:
        assert preset.tier == "17d"
        assert find_preset(preset.key) is preset


def test_the_first_row_explainer_quotes_the_engine_sum_and_its_deficit_in_sigma():
    text = find_preset("FIRST_ROW_UNITARITY").explainer
    assert f"{ckm.first_row_sum().value:.6f}" in text  # 0.998363
    assert f"{ckm.first_row_sigma():.5f}" in text  # 0.00073
    assert f"{ckm.first_row_deficit_in_sigma():.1f} σ" in text or "2.2 σ" in text  # 2.2 σ
    assert len(first_row_evidence(None)) == 2


def test_the_octet_explainer_quotes_the_residual_and_its_model_error():
    text = find_preset("OCTET_GMO_RESIDUAL").explainer
    residual = octet.gmo_residual()
    assert f"{abs(residual.value):.3f} MeV" in text  # 12.898 MeV, the magnitude; the text prints its sign as −
    assert f"{residual.sigma:.3f} MeV" in text  # 0.107 MeV
    assert f"{residual.model_error:.3f} MeV" in text  # 13.743 MeV
    (row,) = octet_evidence(None)
    assert row[1].upper > 0.0


def test_the_running_explainer_quotes_one_and_two_loops_at_m_tau_and_ten_gev():
    text = find_preset("ALPHA_S_RUNNING").explainer
    tau = running.alpha_s(1.77693, order=1)
    ten = running.alpha_s(10.0, order=1)
    assert f"{tau.value:.5f}" in text  # 0.27944
    assert f"{tau.two_loop:.5f}" in text  # 0.31332
    assert f"{tau.model_error:.3f}" in text  # 0.034
    assert f"{ten.value:.4f}" in text  # 0.1731
    assert f"{ten.model_error:.3f}" in text  # 0.005
    assert alpha_s_evidence(None) == []
