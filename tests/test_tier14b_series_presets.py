"""Tier 14b.2's presets: LYMAN_ALPHA_SCHRODINGER, HALPHA_ALLOWED_COMPONENTS and HYDROGEN_LEVELS_BY_L. Each explainer
quotes numbers read from the evidence rows and the runs; this file reads the same rows and the levels and checks them.
"""

import re

import pytest

from simulation import presets
from simulation.epistemic.data import compare
from simulation.presets import tier14b_series as T
from simulation.presets.tier14b_series import TIER14B_SERIES_PRESETS

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### Look",
    "### What it shows",
    "### Try",
    "### Build it yourself",
)
KEYS = ["LYMAN_ALPHA_SCHRODINGER", "HALPHA_ALLOWED_COMPONENTS", "HYDROGEN_LEVELS_BY_L"]


def test_the_presets_are_registered_and_in_the_tier_14b_list():
    assert [preset.key for preset in TIER14B_SERIES_PRESETS] == KEYS
    for key in KEYS:
        assert presets.find_preset(key) in TIER14B_SERIES_PRESETS


def test_the_lyman_verdicts_are_disagrees_then_agrees():
    rows = T.lyman_evidence(None)
    verdicts = [compare(theory, prediction, measurement).verdict for theory, prediction, measurement in rows]
    assert verdicts == ["disagrees", "agrees"]


def test_the_lyman_explainer_quotes_the_separations_of_its_rows():
    preset = presets.find_preset("LYMAN_ALPHA_SCHRODINGER")
    rows = T.lyman_evidence(None)
    bare = compare(*rows[0]).separation
    dressed = compare(*rows[1]).separation
    assert f"{bare:.2f} standard uncertainties" in preset.explainer  # 7.28
    assert f"{dressed:.2f}σ" in preset.explainer  # 0.79 sigma


def test_the_halpha_rows_are_the_seven_allowed_components_and_the_m1_is_refused():
    rows = T.halpha_evidence(None)
    assert len(rows) == 7
    assert all("M1" not in theory for theory, _, _ in rows)


def test_bare_the_halpha_components_disagree_and_with_the_first_omitted_term_they_agree():
    from simulation.datasets.hydrogen_series import HALPHA_COMPONENTS

    prediction = T._metres(T.series.schrodinger_wavelength_air_nm(3, 2))
    for label, measurement in HALPHA_COMPONENTS.measurements.items():
        if "M1" in label:
            continue
        bare = compare(label, prediction, measurement)
        assert bare.verdict == "disagrees" and bare.separation > 400, label
    rows = T.halpha_evidence(None)
    separations = [compare(*row).separation for row in rows]
    assert all(compare(*row).verdict == "agrees" for row in rows)
    assert max(separations) < 1.1 and min(separations) > 0.8  # 0.86 to 1.04 sigma


@pytest.mark.parametrize("key", KEYS)
def test_the_explainer_has_its_sections_in_order_and_a_moment_by_moment_look(key):
    preset = presets.find_preset(key)
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), key
    assert re.search(r"^At t = [0-9.]+ s", preset.explainer, re.MULTILINE), key


def test_the_levels_of_the_run_are_the_coulomb_values_to_the_labelled_error():
    for n, l, energy, error in T.levels_by_l():
        assert abs(energy + 1.0 / (2.0 * n * n)) <= max(error, 2e-10) * 1.5, (n, l)


def test_the_levels_explainer_quotes_the_run_to_the_digits_it_prints():
    preset = presets.find_preset("HYDROGEN_LEVELS_BY_L")
    for n, l, energy, _ in T.levels_by_l():
        if (n, l) == (2, 0):
            assert f"{abs(energy):.10f}" in preset.explainer  # the sign is printed as a Unicode minus
