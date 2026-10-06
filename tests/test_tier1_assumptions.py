"""Tier 1: every assumption vectors bring is stated, enforced in code, and checked.

The registry is held to the code by Tier 0's checks: each entry names code that cites
it back and tests that exist. Tier 0's assumptions still hold, and no id is used twice.
"""

from registry_checks import missing_tests, uncited_enforcers

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS


def test_every_tier_1_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_spec_entries_that_first_hold_at_tier_1_are_here_and_no_id_is_used_twice():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    assert {"A1.1", "A1.2", "A1.3"} <= set(ids)
    assert not {"A5.1", "A2.1"} & set(ids)  # gravitation's (Tier 5) and mass's (Tier 2)
    everything = ids + [assumption.id for assumption in TIER0]
    assert len(everything) == len(set(everything))


def test_the_metric_measures_space_within_one_frame_and_spacetimes_interval_is_tier_13bs():
    [metric] = [assumption for assumption in ASSUMPTIONS if assumption.id == "A1.3"]
    assert "within one frame" in metric.statement and "Tier 13b" in metric.statement
