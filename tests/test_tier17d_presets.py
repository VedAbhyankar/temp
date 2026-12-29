"""Tier 17d's calculator presets: COUNTING_NEUTRINOS, Z_WIDTH_BUDGET and W_MASS_AT_TREE_LEVEL. Each scene holds one
body at rest; each explainer's numbers are the engine's, checked here by recomputing them from the engine.
"""

import math
import re
from pathlib import Path

from physics.fields.standard_model.constants import (
    ALPHA_MZ,
    ALPHA_S_Z,
    ALPHA_ZERO,
    FERMI_CONSTANT,
    GEV,
    Z_REST_ENERGY,
)
from physics.fields.standard_model.widths import (
    neutrino_lepton_ratio,
    neutrino_width,
    total_width,
    total_width_for_kinds,
)
from physics.fields.standard_model.wmass import loop_residual, tree_w_mass
from simulation import presets
from simulation.observables import readings
from simulation.epistemic.data import compare
from simulation.datasets.electroweak import ELECTROWEAK
from simulation.presets import tier17d_standard_model as tier17d

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)
KEYS = ("COUNTING_NEUTRINOS", "Z_WIDTH_BUDGET", "W_MASS_AT_TREE_LEVEL")


def mev(quantity):
    return (quantity / tier17d.MEV).value


def gev(quantity):
    return (quantity / GEV).value


def test_the_three_presets_are_registered_and_hold_one_body_at_rest():
    for key in KEYS:
        preset = presets.find_preset(key)
        assert preset in tier17d.TIER17D_PRESETS
        assert preset.tier == "17d"
        scene = presets.load(preset)
        [body] = scene.objects()  # one body at rest, for the sandbox to show
        assert scene.reading(body.id).v.value == 0.0


def test_the_neutrino_counts_widths_and_ratio_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("COUNTING_NEUTRINOS").explainer
    one = mev(neutrino_width(Z_REST_ENERGY, FERMI_CONSTANT))
    assert f"{one:.3f} MeV" in text  # 165.883
    for kinds in (2, 3, 4):
        invisible = kinds * one
        assert f"{invisible:.3f} MeV" in text  # 331.765, 497.648, 663.530
        total = mev(total_width_for_kinds(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z, kinds))
        assert f"{total:.3f} MeV" in text  # 2314.593, 2480.476, 2646.358
    ratio = neutrino_lepton_ratio(0.23153)
    assert f"{ratio:.6f}" in text  # 1.989143
    value = 5.943 / ratio
    sigma_r = 0.016 / ratio
    angle = abs(5.943 / neutrino_lepton_ratio(0.23153 + 0.00016) - value)
    assert f"{value:.4f}" in text  # 2.9877
    assert f"{math.hypot(sigma_r, angle):.4f}" in text  # 0.0080
    assert f"{(3 - value) / math.hypot(sigma_r, angle):.1f}σ below three" in text  # 1.5σ
    assert f"{499.0 / one:.3f}" in text  # 3.008, the direct quotient
    assert f"{499.0 / (501.7 / 3):.3f}" in text  # 2.984, over the Standard Model's Γ_νν
    assert f"{abs(3 * one - 499.0) / 1.5:.2f}σ" in text  # 0.90σ, from LEP's 499.0 MeV
    assert f"{(value - 2) / math.hypot(sigma_r, angle):.0f}σ from two" in text
    assert f"{(4 - value) / math.hypot(sigma_r, angle):.0f}σ from four" in text


def test_the_counting_ratio_method_is_the_one_the_dataset_derives():
    preset = presets.find_preset("COUNTING_NEUTRINOS")
    rows = readings.evidence(presets.load(preset), preset)
    assert len(rows) == 3
    assert [row["verdict"] for row in rows] == ["agrees", "agrees", "agrees"]


def test_the_z_width_budget_numbers_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("Z_WIDTH_BUDGET").explainer
    channels = tier17d.open_widths()
    by_kind = {"leptons": 0.0, "neutrinos": 0.0, "up": 0.0, "down": 0.0}
    for fermion, width in channels:
        if fermion.charge == 0.0:
            by_kind["neutrinos"] += mev(width)
        elif fermion.quark:
            by_kind["up" if fermion.charge > 0 else "down"] += mev(width)
        else:
            by_kind["leptons"] += mev(width)
    total = mev(total_width(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z))
    assert f"{by_kind['leptons']:.3f} MeV" in text  # 249.992
    assert f"{by_kind['neutrinos']:.3f} MeV" in text  # 497.648
    assert f"{by_kind['up']:.3f} MeV" in text  # 591.562
    assert f"{by_kind['down']:.3f} MeV" in text  # 1141.275
    assert f"{total:.3f} MeV" in text  # 2480.476
    assert f"{100 * by_kind['leptons'] / total:.1f}%" in text  # 10.1%
    assert f"{100 * by_kind['neutrinos'] / total:.1f}%" in text  # 20.1%
    assert f"{100 * (by_kind['up'] + by_kind['down']) / total:.1f}%" in text  # 69.9%
    measured = ELECTROWEAK["Z total width"]
    gap = mev(measured.value) - total
    assert f"{gap:.3f} MeV" in text  # 14.724 (the text rounds it to 14.724)
    assert f"{100 * (mev(measured.value) / total - 1):.3f}%" in text  # 0.594%
    assert f"{gap / mev(measured.sigma):.1f}σ" in text  # 6.4σ
    electron = mev(tier17d.width_of("electron"))
    lepton = ELECTROWEAK["charged lepton width"]
    assert f"{mev(lepton.value) - electron:.3f} MeV" in text  # 0.591 MeV
    assert f"{100 * (mev(lepton.value) / electron - 1):.3f}%" in text  # 0.709%
    assert f"{(mev(lepton.value) - electron) / mev(lepton.sigma):.1f}σ" in text  # 6.9σ
    full = ELECTROWEAK["Z total width, full SM"]
    assert f"{mev(full.value) - total:.3f} MeV" in text  # 14.084 (the text rounds it)
    assert f"{(mev(measured.value) - mev(full.value)) / math.hypot(mev(measured.sigma), mev(full.sigma)):.2f}σ" in text


def test_the_z_width_shifts_by_the_angle_and_alpha_s_uncertainties_as_the_explainer_says():
    base = mev(total_width(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z))
    angle = abs(mev(total_width(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153 + 0.00016, ALPHA_S_Z)) - base)
    alpha = abs(mev(total_width(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z + 0.0009)) - base)
    assert 0.35 < angle < 0.45  # 0.4 MeV
    assert 0.45 < alpha < 0.55  # 0.5 MeV


def test_the_w_mass_numbers_in_the_explainer_are_the_engine_s():
    text = presets.find_preset("W_MASS_AT_TREE_LEVEL").explainer
    tree = gev(tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_MZ))
    zero = gev(tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_ZERO))
    assert f"{tree:.4f} GeV" in text  # 79.8286
    assert f"{zero:.4f} GeV" in text  # 80.9389
    a_big = math.pi * ALPHA_ZERO.value / (math.sqrt(2.0) * FERMI_CONSTANT.value)
    assert f"{math.sqrt(a_big) / GEV.value:.5f} GeV" in text  # 37.28038
    world = ELECTROWEAK["W mass, world average"]
    cdf = ELECTROWEAK["W mass, CDF 2022"]
    world_value, world_sigma = gev(world.value), gev(world.sigma)
    cdf_value, cdf_sigma = gev(cdf.value), gev(cdf.sigma)
    assert f"{world_value - tree:.4f} GeV" in text  # 0.5339 low
    assert f"{(world_value - tree) / world_sigma:.1f}σ" in text  # 69.3σ
    assert f"{(cdf_value - tree) / cdf_sigma:.1f}σ" in text  # 64.4σ
    assert f"{zero - world_value:.4f} GeV" in text  # 0.5764 high
    assert f"{(zero - world_value) / world_sigma:.1f}σ" in text  # 74.9σ
    dr_world = loop_residual(world.value, Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_ZERO).value
    dr_cdf = loop_residual(cdf.value, Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_ZERO).value
    assert f"{dr_world:.5f}" in text  # 0.03639
    assert f"{dr_cdf:.5f}" in text  # 0.03214
    assert f"{dr_world - dr_cdf:.5f}" in text  # 0.00425
    assert f"{(cdf_value - world_value) / math.hypot(cdf_sigma, world_sigma):.1f}σ" in text  # 5.8σ
    high = gev(tier17d.tree_w_mass_at(127.938))
    low = gev(tier17d.tree_w_mass_at(127.922))
    assert f"{(high - low) / 2:.4f} GeV" in text  # 0.0011, the spread from α(m_Z)'s ±0.008
    assert f"{(high - low) / 2:.4f}" in text


def test_the_w_mass_gives_no_verdict_without_its_model_error_and_the_tree_alone_disagrees():
    # item 72: the tree-level m_W's model error is the loops (Δr), with no recorded theory value: no evidence row
    preset = presets.find_preset("W_MASS_AT_TREE_LEVEL")
    assert readings.evidence(presets.load(preset), preset) == []
    assert compare("check", tree_w_mass(Z_REST_ENERGY, FERMI_CONSTANT, ALPHA_MZ),
                   ELECTROWEAK["W mass, world average"]).verdict == "disagrees"


def test_the_explainers_have_their_sections_in_order_and_no_look():
    for key in KEYS:
        text = presets.find_preset(key).explainer
        positions = [text.find(section) for section in SECTIONS]
        assert all(p >= 0 for p in positions), key
        assert positions == sorted(positions), key
        assert "### Look" not in text


def test_the_explainers_code_builds_the_preset_it_explains():
    from mathematics.core import quantity
    from simulation.scene import Scene

    for key in KEYS:
        preset = presets.find_preset(key)
        [code] = re.findall(r"```python\n(.*?)```", preset.explainer, re.DOTALL)
        built_by_hand = Scene()
        namespace = {"scene": built_by_hand, **{name: getattr(quantity, name) for name in quantity.__all__}}
        exec(code, namespace)
        built_by_preset = presets.load(preset)
        assert readings.snapshot(built_by_hand) == readings.snapshot(built_by_preset), key


def test_the_three_presets_are_linked_from_the_tier_note():
    note = (ROOT / "docs/notes/tier_notes/tier17d.md").read_text(encoding="utf-8")
    for key in KEYS:
        assert f"(preset:{key})" in note, key


def test_three_kinds_is_the_total_width_and_each_extra_kind_adds_one_neutrino_width():
    from physics.fields.standard_model.widths import total_width as total_width_all_species

    three = total_width_for_kinds(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z, 3)
    assert abs(mev(three) - mev(total_width_all_species(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z))) < 1e-9
    four = total_width_for_kinds(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z, 4)
    assert abs(mev(four) - mev(three) - mev(neutrino_width(Z_REST_ENERGY, FERMI_CONSTANT))) < 1e-9
    for bad in (-1, 2.5):
        try:
            total_width_for_kinds(Z_REST_ENERGY, FERMI_CONSTANT, 0.23153, ALPHA_S_Z, bad)
        except ValueError:
            continue
        raise AssertionError(f"{bad} kinds should be refused (A17d.1)")


def test_the_tree_z_width_with_its_model_error_agrees():
    preset = presets.find_preset("Z_WIDTH_BUDGET")
    rows = readings.evidence(presets.load(preset), preset)
    assert [row["verdict"] for row in rows] == ["agrees", "agrees"]


def test_the_engine_s_inputs_are_the_records_figures():
    from physics.fields.standard_model import constants

    gev = constants.GEV.value
    assert constants.Z_REST_ENERGY.value == ELECTROWEAK["Z mass"].value.value
    assert abs(constants.FERMI_CONSTANT.value * gev * gev - ELECTROWEAK["Fermi constant, GeV^-2"].value.value) <= 1e-20
    assert constants.SIN2_THETA_W.value == ELECTROWEAK["sin2 theta eff"].value.value
    assert constants.ALPHA_S_Z.value == ELECTROWEAK["alpha_s at m_Z"].value.value

