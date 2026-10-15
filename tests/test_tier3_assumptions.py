"""Tier 3: every assumption work and energy bring is stated, enforced in code, and checked.

The registry is held to the code by the checks of the tiers before it, and no id is used
twice.
"""

from registry_checks import missing_tests, numbered, uncited_enforcers, unexplained

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS as TIER2
from engine.tier3_energy.assumptions import ASSUMPTIONS


def test_every_tier_3_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_no_id_is_used_twice_across_the_tiers():
    ids = [a.id for registry in (TIER0, TIER1, TIER2, ASSUMPTIONS) for a in registry]
    assert len(ids) == len(set(ids))
    assert numbered([a.id for a in ASSUMPTIONS], 3)


# Tier 3's A3.3 is settled by audit Sprint 8 (kinetic energy never below zero, D1).
PENDING = ("A3.3",)


def test_every_tier_3_entry_says_where_its_check_is_or_why_none_is_possible():
    # audit section 5, Sprint 7 (D10)
    assert unexplained(ASSUMPTIONS, pending=PENDING) == []
