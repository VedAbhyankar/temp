"""Tier 5 - every assumption gravitation and its integrators bring is stated,
enforced in code, and checked, by the same checks as the tiers before it, and
no id is used twice."""

from registry_checks import missing_tests, uncited_enforcers

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS as TIER2
from engine.tier3_energy.assumptions import ASSUMPTIONS as TIER3
from engine.tier4_momentum.assumptions import ASSUMPTIONS as TIER4
from engine.tier5_gravitation.assumptions import ASSUMPTIONS


def test_every_tier_5_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_spec_entry_that_first_holds_here_is_here_and_no_id_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    assert "A5.1" in ids
    everything = ids + [a.id for registry in (TIER0, TIER1, TIER2, TIER3, TIER4) for a in registry]
    assert len(everything) == len(set(everything))
