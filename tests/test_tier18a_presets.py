"""Tier 18a's calculator presets: the fit, the ages and the tension as the explainers print them, the
verdicts the sandbox sets beside them, and the worlds they run."""

import math

from physics.cosmology.expansion.fit import chi2_at
from physics.cosmology.expansion.units import GYR_PER_INVERSE_HUBBLE
from simulation.observables import readings
from simulation.datasets.pantheon_plus import table
from simulation.presets import find_preset
from simulation.presets import tier18a as t
from simulation.scene import Scene

SECTIONS = (
    "### The question",
    "### The calculator's answer",
    "### In the scene",
    "### What it shows",
    "### Try",
    "### Build it yourself",
    "### Sources",
)


def _run(key):
    preset = find_preset(key)
    scene = Scene()
    preset.build(scene)
    scene.run()
    return preset, readings.evidence(scene, preset)


def test_the_fit_puts_omega_m_at_0_349_with_its_interval_and_excludes_the_other_two_models():
    fit = t.supernova_fit()
    assert fit["count"] == 1590
    assert abs(fit["omega_m"] - 0.349) < 0.001
    assert round(fit["low"], 3) == 0.330 and round(fit["high"], 3) == 0.368
    assert abs(fit["eds"] - 652.3) < 0.1
    assert abs(fit["milne"] - 36.5) < 0.1


def test_the_sandbox_verdicts_put_einstein_de_sitter_out_and_planck_in():
    _, rows = _run("SUPERNOVAE_ACCELERATE")
    verdicts = {row["theory"].split(", ")[0].split(": ")[1].split(" ")[0]: row["verdict"] for row in rows}
    assert verdicts == {"Einstein–de": "disagrees", "flat": "agrees"}


def test_the_flat_lcdm_residuals_lie_within_two_sigma_in_every_bin():
    for low, high, count, mean, error in t.residual_bins()["flat ΛCDM, fitted Ω_m"]:
        assert abs(mean) < 2.0 * error, (low, high, mean, error)
    eds = t.residual_bins()["Einstein–de Sitter"]
    assert eds[0][3] < -0.1 and eds[-2][3] > 0.4  # the curve: shortfall at low z, excess at high z


def test_the_three_ages_are_the_engine_figures_the_explainer_prints():
    ages = t.ages()
    assert math.isclose(ages["eds"], 2.0 / 3.0 * GYR_PER_INVERSE_HUBBLE / 67.36, rel_tol=1e-9)
    assert abs(ages["eds"] - 9.677) < 0.001
    assert abs(ages["planck"] - 13.795) < 0.001
    assert abs(ages["shoes"] - 12.722) < 0.001
    assert abs(ages["eds_shoes"] - 8.925) < 0.001


def test_against_the_globular_clusters_both_h0_agree_and_the_matter_only_ages_disagree():
    _, rows = _run("AGE_OF_THE_UNIVERSE")
    verdicts = [row["verdict"] for row in rows]
    assert verdicts == ["disagrees", "disagrees", "agrees", "agrees"]
    assert abs(rows[0]["separation"] - 7.32) < 0.01 and abs(rows[3]["separation"] - 1.49) < 0.01


def test_the_tension_is_4_85_sigma_in_tension_and_short_of_five():
    _, rows = _run("HUBBLE_TENSION")
    (row,) = rows
    assert row["verdict"] == "in tension"
    assert abs(row["least"] - 4.847) < 0.01


def test_the_fit_does_not_depend_on_the_hubble_constant():
    zs, mus, sigmas = table()
    at_70 = chi2_at(zs, mus, sigmas, 0.3493, 1.0 - 0.3493, H0=70.0)
    at_73 = chi2_at(zs, mus, sigmas, 0.3493, 1.0 - 0.3493, H0=73.04)
    assert math.isclose(at_70, at_73, rel_tol=1e-9)


def test_the_explainers_print_the_engine_figures_in_their_order():
    sn = find_preset("SUPERNOVAE_ACCELERATE").explainer
    age = find_preset("AGE_OF_THE_UNIVERSE").explainer
    hub = find_preset("HUBBLE_TENSION").explainer
    for text in (sn, age, hub):
        positions = [text.find(section) for section in SECTIONS]
        assert all(p >= 0 for p in positions) and positions == sorted(positions)
    for figure in ("0.349", "0.3303", "0.3683", "652.3", "36.5", "684.60", "1 590"):
        assert figure in sn
    for figure in ("13.795", "9.677", "12.722", "8.925", "7.32 σ", "1.49 σ"):
        assert figure in age
    for figure in ("4.85 σ", "4.847", "5.68", "1.17"):
        assert figure in hub
