"""Tier 4: every assumption momentum and collisions bring is stated, enforced in code, and checked.

The registry is held to the code by the checks of the tiers before it, and no id is used
twice.
"""

from registry_checks import missing_tests, numbered, uncited_enforcers, unexplained

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS as TIER2
from engine.tier3_energy.assumptions import ASSUMPTIONS as TIER3
from engine.tier4_momentum.assumptions import ASSUMPTIONS


def test_every_tier_4_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_no_id_is_used_twice_across_the_tiers():
    ids = [a.id for registry in (TIER0, TIER1, TIER2, TIER3, ASSUMPTIONS) for a in registry]
    assert len(ids) == len(set(ids))
    assert numbered([a.id for a in ASSUMPTIONS], 4)


# Tier 4's A4.2 is settled by audit Sprint 1 (the D9 ids), A4.4 by Sprint 13 (contact on ranges).
PENDING = ("A4.2", "A4.4")


def test_every_tier_4_entry_says_where_its_check_is_or_why_none_is_possible():
    # audit section 5, Sprint 7 (D10)
    assert unexplained(ASSUMPTIONS, pending=PENDING) == []
