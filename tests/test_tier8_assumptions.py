"""Tier 8 - every assumption constraints, joints and friction bring is stated, enforced in code
that cites it on the line of its check, and checked by tests that exist; and no id is used
twice across the engine's and the simulation's registries."""

from registry_checks import missing_tests, numbered, uncited_enforcers

from physics.assumptions.tier8 import ASSUMPTIONS
from simulation.epistemic.constraint_assumptions import TIER8_ASSUMPTIONS as SIMULATION


def test_every_tier_8_assumption_names_code_that_cites_it_and_tests_that_exist():
    for registry in (ASSUMPTIONS, SIMULATION):
        assert uncited_enforcers(registry) == []
        assert missing_tests(registry) == []
        for assumption in registry:
            assert assumption.title and assumption.statement.endswith(".")
        assert numbered([a.id for a in registry], 8)


def test_the_engine_and_the_simulation_share_the_tiers_numbers_once():
    ids = [a.id for a in ASSUMPTIONS] + [a.id for a in SIMULATION]
    assert len(ids) == len(set(ids))
    assert "A8.3" in ids and "A8.19" in ids  # the bend and the held stretch are registered


def test_a8_3_is_bendable_and_names_a0_43():
    from simulation.epistemic import universe

    [bend] = [a for a in ASSUMPTIONS if a.id == "A8.3"]
    assert "A0.43" in bend.statement
    assert universe.bend_of("A8.3").ours_value == "coulomb"
