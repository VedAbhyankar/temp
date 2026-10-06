"""Tier 11b: every assumption the engine brings is stated, enforced in code that cites it, and
checked."""

from registry_checks import missing_tests, numbered, uncited_enforcers

from engine.tier11b_induction.assumptions import ASSUMPTIONS


def test_every_tier_11b_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_tier_11b_ids_rise_and_are_used_once():
    ids = [a.id for a in ASSUMPTIONS]
    assert numbered(ids, 11) and len(ids) == len(set(ids))
    assert ids[0] == "A11.19" and ids[-1] == "A11.29"
