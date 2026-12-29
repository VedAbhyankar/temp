"""Tier 11b: every assumption the engine brings is stated, enforced in code that cites it, and
checked."""

from registry_checks import missing_tests, numbered, uncited_enforcers

from physics.assumptions.tier11b import ASSUMPTIONS
from simulation.tier_assumptions.tier11b import ASSUMPTIONS as TIER11B_SIMULATION


def test_every_tier_11b_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_tier_11b_ids_rise_and_are_used_once():
    ids = [a.id for a in ASSUMPTIONS]
    assert numbered(ids, 11) and len(ids) == len(set(ids))
    assert ids[0] == "A11.19" and ids[-1] == "A11.29"


def test_the_scenes_assumptions_a11_30_to_a11_32_are_cited_and_checked():
    assert uncited_enforcers(TIER11B_SIMULATION) == []
    assert missing_tests(TIER11B_SIMULATION) == []
    assert [a.id for a in TIER11B_SIMULATION] == ["A11.30", "A11.31", "A11.32"]
