"""Tier 3: every assumption work and energy bring is stated, enforced in code, and checked.

The registry is held to the code by the checks of the tiers before it, and no id is used
twice.
"""

from registry_checks import missing_tests, numbered, uncited_enforcers, unexplained

from physics.assumptions.tier0 import ASSUMPTIONS as TIER0
from physics.assumptions.tier1 import ASSUMPTIONS as TIER1
from physics.assumptions.tier2 import ASSUMPTIONS as TIER2
from physics.assumptions.tier3 import ASSUMPTIONS


def test_every_tier_3_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_no_id_is_used_twice_across_the_tiers():
    ids = [a.id for registry in (TIER0, TIER1, TIER2, ASSUMPTIONS) for a in registry]
    assert len(ids) == len(set(ids))
    assert numbered([a.id for a in ASSUMPTIONS], 3)


# A3.3 was settled by audit Sprint 8 (kinetic energy never below zero, D1).
PENDING = ()


def test_every_tier_3_entry_says_where_its_check_is_or_why_none_is_possible():
    # audit section 5, Sprint 7 (D10)
    assert unexplained(ASSUMPTIONS, pending=PENDING) == []
