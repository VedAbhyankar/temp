"""Tier 14c's presets: the silver beam's two spots and the Bell test's runs, each run from its seed,
with the figures its explainer prints checked against the run (A14c.2, A14c.3)."""

import math

from simulation.observables import readings
from simulation.presets import find_preset
from simulation.scene import Scene
from simulation.observables.spin_readings import spin_beam_readings, spin_pair_readings
from simulation.mixins.ghz_runs import ghz_triple_readings
from physics.quantum.spin.ghz import QUANTUM_VALUES

SILVER = find_preset("STERN_GERLACH_SILVER")
BELL = find_preset("BELL_CHSH")


def _run(preset):
    scene = Scene()
    preset.build(scene)
    scene.run()
    return scene


def test_the_silver_beam_draws_every_atom_into_one_of_the_two_spots():
    found = spin_beam_readings(_run(SILVER), "silver")
    assert found["atoms"] == 4000
    assert found["up"] + found["down"] == 4000
    assert found["seed"] == 1922


def test_the_silver_beam_splits_evenly_within_three_sigma_of_the_half():
    found = spin_beam_readings(_run(SILVER), "silver")
    assert abs(found["up"] - 2000) < 3 * found["sigma up"]


def test_the_silver_explainer_prints_the_counts_the_run_gives():
    found = spin_beam_readings(_run(SILVER), "silver")
    assert f"up: {found['up']} atoms" in SILVER.explainer
    assert f"down: {found['down']} atoms" in SILVER.explainer
    assert f"{found['sigma up']:.1f}" in SILVER.explainer


def test_the_bell_runs_each_draw_their_4000_pairs_from_their_seeds():
    scene = _run(BELL)
    singlet = spin_pair_readings(scene, "singlet")
    local = spin_pair_readings(scene, "local")
    assert singlet["pairs"] == local["pairs"] == 4000
    assert (singlet["seed"], local["seed"]) == (1964, 1969)
    assert (singlet["model"], local["model"]) == ("singlet", "local")


def test_the_singlet_run_gives_s_at_two_root_two_within_three_sigma():
    singlet = spin_pair_readings(_run(BELL), "singlet")
    assert abs(singlet["S"] - 2.0 * math.sqrt(2.0)) < 3 * singlet["sigma S"]


def test_the_local_run_keeps_s_within_its_bound_at_three_sigma():
    local = spin_pair_readings(_run(BELL), "local")
    assert local["S"] < 2.0 + 3 * local["sigma S"]


def test_the_bell_evidence_sets_both_predictions_beside_hensen_and_both_agree():
    scene = Scene()
    BELL.build(scene)
    rows = readings.evidence(scene, BELL)
    assert [row["verdict"] for row in rows] == ["agrees", "agrees"]
    separations = [round(row["separation"], 1) for row in rows]
    assert separations == [2.0, 2.1]


def test_the_bell_explainer_prints_the_run_figures_it_reads():
    scene = _run(BELL)
    singlet = spin_pair_readings(scene, "singlet")
    local = spin_pair_readings(scene, "local")
    assert f"S = {singlet['S']:.3f} ± {singlet['sigma S']:.3f}" in BELL.explainer
    assert f"S = {local['S']:.3f} ± {local['sigma S']:.3f}" in BELL.explainer


GHZ_BASE = find_preset("GHZ_FOUR_SETTINGS")
GHZ_BREAKDOWN = find_preset("GHZ_LOCAL_BREAKDOWN")


def test_the_ghz_run_draws_its_4000_triples_from_its_seed_in_the_four_settings():
    found = ghz_triple_readings(_run(GHZ_BASE), "ghz")
    assert found["triples"] == 4000
    assert found["seed"] == 1989
    assert found["model"] == "ghz"
    assert sum(found["counts"].values()) == 4000
    assert all(count > 0 for count in found["counts"].values())


def test_every_ghz_run_gives_its_setting_s_quantum_value_exactly():
    found = ghz_triple_readings(_run(GHZ_BASE), "ghz")
    for label, (mean, _sigma) in found["means"].items():
        assert abs(mean - QUANTUM_VALUES[label]) < 1e-12


def test_the_breakdown_draws_local_assignments_and_none_matches_all_four_products():
    found = ghz_triple_readings(_run(GHZ_BREAKDOWN), "local")
    assert found["model"] == "local"
    assert sum(found["match counts"].values()) == 4000
    assert found["match counts"][4] == 0


def test_the_ghz_explainer_prints_the_counts_and_the_means_the_run_gives():
    found = ghz_triple_readings(_run(GHZ_BASE), "ghz")
    for label in ("XXX", "XYY", "YXY", "YYX"):
        assert f"{label}: {found['counts'][label]} triples" in GHZ_BASE.explainer
    assert f"M = XXX − XYY − YXY − YYX: {found['M']:.3f} ± {found['sigma M']:.3f}" in GHZ_BASE.explainer


def test_the_breakdown_explainer_prints_the_tally_and_the_run_counts():
    found = ghz_triple_readings(_run(GHZ_BREAKDOWN), "local")
    assert f"Triples whose assignment matches one product: {found['match counts'][1]}" in GHZ_BREAKDOWN.explainer
    assert f"Triples matching three: {found['match counts'][3]}" in GHZ_BREAKDOWN.explainer
    printed = f"{found['M']:.3f} ± {found['sigma M']:.3f}".replace("-", "−")
    assert printed in GHZ_BREAKDOWN.explainer



def test_the_breakdown_m_keeps_within_the_local_bound_and_disagrees_with_the_quantum_four():
    """Mermin's estimate of the local run, checked as a number beside its printed form: below the local bound 2 at
    3 sigma, within 3 sigma of the uniform mixture's 0 (each of the four products averages 0 over the 64
    assignments, ghz.local_tally), and more than 5 sigma below the quantum 4 (docs/guides/data.md: 3 sigma agree, 5 disagree)."""
    found = ghz_triple_readings(_run(GHZ_BREAKDOWN), "local")
    sigma = found["sigma M"]
    assert 0.0 < sigma < 0.1  # four means of about 1000 products of +-1 each: sqrt(4 / 1000) = 0.063
    assert found["M"] < 2.0 + 3 * sigma
    assert abs(found["M"]) < 3 * sigma
    assert 4.0 - found["M"] > 5 * sigma


def test_the_ghz_run_m_is_the_quantum_four_and_above_the_local_bound():
    found = ghz_triple_readings(_run(GHZ_BASE), "ghz")
    assert abs(found["M"] - 4.0) < 1e-12
    assert found["sigma M"] == 0.0
    assert found["M"] > 2.0
