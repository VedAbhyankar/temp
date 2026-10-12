"""Tier 8, Coulomb's oak sleds after their rests (arts. 9, 10, 19; A8.24): the preset COULOMBS_REPOSE
run once, and each sled's start force as the run gives it, beside Coulomb's figure and the model's.

Scenario: four 2474-livre sleds on oak, each set with its rest age (1/2 s, 2 s, 1 min, 2 h), each
pulled from 99.9 % of the model's start. The verdicts are the run's, in sigma of Coulomb's printed
figure. Each run's start is bracketed by two pulls one step apart (0.1 % of the start), and the
model's start lies within the bracket; the model fails at 1/2 s and 2 s.
"""

import pytest

from simulation.presets import tier8
from simulation.scene import Scene


@pytest.fixture(scope="module")
def starts():
    scene = Scene()
    tier8.coulombs_repose(scene)
    scene.run()
    return {row["label"]: row for row in tier8.coulomb_starts(scene)}


def test_the_preset_is_registered_with_the_tier_8_presets():
    assert "COULOMBS_REPOSE" in [preset.key for preset in tier8.TIER8_PRESETS]


def test_each_sled_starts_at_its_rest_age(starts):
    # the rest age is set at the start and counted to the moment of sliding (A8.24)
    for label, rest, _livres in tier8.COULOMB_REST_AGES:
        assert abs(starts[label]["rest_at_start"] - float(rest)) < 0.001


def test_the_run_brackets_the_model_start_within_one_step_of_the_pull(starts):
    # the last pull held and the first not held, one step apart: 0.1 % of the start (PULL_RISE dt)
    for row in starts.values():
        width = tier8.PULL_RISE * float(tier8.PULL_STEP) * tier8.PULL_BEGIN * row["model"]
        assert row["held"] <= row["model"] <= row["run"]
        assert row["held"] <= row["ceiling"] < row["run"]  # A8.2: the friction's ceiling, crossed
        assert row["run"] - row["held"] <= width * (1 + 1e-9)


def test_the_run_verdicts_against_coulombs_starts_as_the_run_gives_them(starts):
    # the run's starts in sigma of Coulomb's printed figure (its last livre), recorded
    assert abs(starts["1/2 s"]["run_sigma"] - 43.8) < 1.0
    assert abs(starts["2 s"]["run_sigma"] - (-55.8)) < 1.0
    assert abs(starts["1 min"]["run_sigma"] - 31.8) < 1.0


def test_the_model_is_rejected_at_the_short_rests_and_agrees_within_the_run(starts):
    assert abs(starts["1/2 s"]["model_sigma"]) > 5  # A8.24: the single timescale fails at 1/2 s
    assert abs(starts["2 s"]["model_sigma"]) > 5  # and at 2 s
    assert abs(starts["1 min"]["model_sigma"]) > 5  # the 2474 sled's minute start, 31 sigma off


def test_one_minute_and_two_hours_give_the_same_start(starts):
    # the law at 60 s and at 7200 s differs by e^(-60 / 0.943), about 1e-28: the same sled
    assert abs(starts["1 min"]["run"] - starts["2 h"]["run"]) < 1e-3  # newtons
