"""Tier 2 - every assumption dynamics brings is stated, enforced in code, and
checked: that mass is conserved (A2.1), that it is inertia, a surely positive
number of kilograms, that F = ma, that forces add as vectors and act for one
step, the first law, that weight is mass times the field, that acceleration is
caused by the net force, and that every force comes from outside. The registry is
held to the code by the same checks as Tier 0's and Tier 1's, and no id is
used twice."""

from registry_checks import missing_tests, uncited_enforcers

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier1_vectors.assumptions import ASSUMPTIONS as TIER1
from engine.tier2_dynamics.assumptions import ASSUMPTIONS


def test_every_tier_2_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_spec_entry_that_first_needs_a_mass_is_here_and_no_id_is_used_twice():
    ids = [assumption.id for assumption in ASSUMPTIONS]
    assert (
        "A2.1" in ids and "A5.1" not in ids
    )  # A5.1, action at a distance, is gravitation's (Tier 5)
    everything = ids + [a.id for a in TIER0] + [a.id for a in TIER1]
    assert len(everything) == len(set(everything))
