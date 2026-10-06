"""Tier 4 - every assumption momentum and collisions bring is stated, enforced
in code, and checked, by the same checks as the tiers before it, and no id is
used twice."""

from registry_checks import missing_tests, uncited_enforcers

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
    assert [a.id for a in ASSUMPTIONS] == [f"T4.{n}" for n in range(1, len(ASSUMPTIONS) + 1)]
