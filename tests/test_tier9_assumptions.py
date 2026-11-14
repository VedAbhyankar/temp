"""Tier 9 - every assumption springs, damping, contacts, chains and the rigid limit bring is
stated, enforced in code that cites it on the line of its check, and checked by tests that
exist; and no id is used twice, Tier 6's re-opening A6.14 among them."""

from registry_checks import missing_tests, numbered, uncited_enforcers

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS as TIER2
from engine.tier3_energy.assumptions import ASSUMPTIONS as TIER3
from engine.tier4_momentum.assumptions import ASSUMPTIONS as TIER4
from engine.tier5_gravitation.assumptions import ASSUMPTIONS as TIER5
from engine.tier6_rotation.assumptions import ASSUMPTIONS as TIER6
from engine.tier9_oscillation.assumptions import ASSUMPTIONS


def test_every_tier_9_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")
    assert numbered([a.id for a in ASSUMPTIONS], 9)


def test_tier_6s_rigid_limit_is_registered_and_cited_where_a_rigid_body_moves():
    [rigid] = [a for a in TIER6 if a.id == "A6.14"]
    assert uncited_enforcers([rigid]) == [] and missing_tests([rigid]) == []
    registries = (TIER0, TIER1, TIER2, TIER3, TIER4, TIER5, TIER6)
    everything = [a.id for a in ASSUMPTIONS] + [a.id for r in registries for a in r]
    assert len(everything) == len(set(everything))
