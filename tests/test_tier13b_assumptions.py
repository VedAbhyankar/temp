"""Tier 13b - every assumption special relativity brings is stated, enforced in code that
cites it, and checked, and no id is used twice."""

from registry_checks import missing_tests, numbered, uncited_enforcers

from physics.assumptions.tier0 import ASSUMPTIONS as TIER0
from physics.assumptions.tier1 import ASSUMPTIONS as TIER1
from physics.assumptions.tier2 import ASSUMPTIONS as TIER2
from physics.assumptions.tier3 import ASSUMPTIONS as TIER3
from physics.assumptions.tier4 import ASSUMPTIONS as TIER4
from physics.assumptions.tier5 import ASSUMPTIONS as TIER5
from physics.assumptions.tier13b import ASSUMPTIONS


def test_every_tier_13b_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence_and_none_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    assert numbered(ids, "13")
    everything = ids + [a.id for tier in (TIER0, TIER1, TIER2, TIER3, TIER4, TIER5) for a in tier]
    assert len(everything) == len(set(everything))
