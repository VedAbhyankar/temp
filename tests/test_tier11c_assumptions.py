"""Tier 11c - every assumption the moving fields bring is stated, enforced in code that
cites it, and checked, and no id is used twice."""

from registry_checks import missing_tests, uncited_enforcers

from physics.assumptions.tier11c import ASSUMPTIONS
from simulation.observables import readings
from simulation.epistemic.assumptions import TIER11C_ASSUMPTIONS


def test_every_tier_11c_assumption_names_code_that_cites_it_and_tests_that_exist():
    for registry in (ASSUMPTIONS, TIER11C_ASSUMPTIONS):
        assert uncited_enforcers(registry) == []
        assert missing_tests(registry) == []
        for assumption in registry:
            assert assumption.title and assumption.statement.endswith(".")


def test_the_registries_hold_tier_11c_once():
    ids = [entry["id"] for entry in readings.assumptions_held()]
    for assumption in ASSUMPTIONS + TIER11C_ASSUMPTIONS:
        assert ids.count(assumption.id) == 1, assumption.id
