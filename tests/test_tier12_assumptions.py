"""Tier 12 - every assumption the gas brings is stated, enforced in code that cites it, and
checked by tests that exist, and no id is used twice."""

from registry_checks import missing_tests, uncited_enforcers

from engine.tier0_kinematics_scalar.assumptions import ASSUMPTIONS as TIER0
from engine.tier12_thermodynamics.assumptions import ASSUMPTIONS


def test_every_tier_12_gas_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_gas_ids_rise_below_a12_61_and_none_is_used_twice():
    numbers = [int(a.id.split(".")[1]) for a in ASSUMPTIONS]
    assert numbers == sorted(numbers) and numbers[-1] < 61
    ids = [a.id for a in ASSUMPTIONS] + [a.id for a in TIER0]
    assert len(ids) == len(set(ids))
