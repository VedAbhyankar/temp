"""Tier 14c's presets: the silver beam's two spots and the Bell test's runs, each run from its seed,
with the figures its explainer prints checked against the run (A14c.2, A14c.3)."""

import math

from simulation import readings
from simulation.presets import find_preset
from simulation.scene import Scene
from simulation.spin_readings import spin_beam_readings, spin_pair_readings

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
