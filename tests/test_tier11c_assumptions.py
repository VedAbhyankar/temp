"""Tier 11c - every assumption the moving fields bring is stated, enforced in code that
cites it, and checked, and no id is used twice."""

from registry_checks import missing_tests, uncited_enforcers

from engine.tier11c_fields_that_move.assumptions import ASSUMPTIONS
from simulation import readings


def test_every_tier_11c_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_registries_hold_tier_11c_once():
    ids = [entry["id"] for entry in readings.assumptions_held()]
    assert {a.id for a in ASSUMPTIONS} <= set(ids)
    assert len(ids) == len(set(ids))
