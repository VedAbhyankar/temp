"""Tier 15a - every assumption the weak-field clock brings is stated, enforced in code that cites it,
and checked, and no id is used twice."""

from registry_checks import missing_tests, numbered, uncited_enforcers

from engine.tier15a_clocks_in_gravity.assumptions import ASSUMPTIONS


def test_every_tier_15a_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence():
    assert numbered([a.id for a in ASSUMPTIONS], "15a")
