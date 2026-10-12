"""Tier 14b: every assumption the atom brings is stated, enforced in code that cites it, and
checked by a test that exists; its ids rise in one sequence and none is used twice."""

import re

import pytest
from registry_checks import missing_tests, uncited_enforcers

from engine.tier14b_atom.assumptions import ASSUMPTIONS
from engine.tier14b_atom.radial import check_boundary, require_non_relativistic


def test_every_tier_14b_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence_and_none_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    numbers = [re.fullmatch(r"A14b\.(\d+)", i) for i in ids]
    assert all(numbers)
    assert [int(m.group(1)) for m in numbers] == sorted({int(m.group(1)) for m in numbers})


def test_a_level_faster_than_one_per_cent_of_light_is_refused():
    require_non_relativistic(1)  # v/c = alpha = 0.0073: allowed
    with pytest.raises(ValueError, match="A14b.1"):
        require_non_relativistic(0.5)  # a level whose electron moves at v/c = 0.0146


def test_a_boundary_too_near_for_its_level_is_refused():
    check_boundary(-0.5, 60.0)  # the ground state's tail e^-120: allowed
    with pytest.raises(ValueError, match="A14b.4"):
        check_boundary(-0.5, 10.0)  # e^-20 = 2e-9 is above the limit
