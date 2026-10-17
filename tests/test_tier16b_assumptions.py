"""Tier 16b: every assumption the Dirac levels bring is stated, enforced in code that cites it, and
checked by a test that exists; its ids rise in one sequence and none is used twice."""

import re

import pytest
from registry_checks import missing_tests, uncited_enforcers

from engine.tier16b_fine_structure.assumptions import ASSUMPTIONS
from engine.tier16b_fine_structure.dirac import energy_above_rest
from engine.tier16b_fine_structure.fine_structure import check_recoil_scale


def test_every_tier_16b_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence_and_none_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    numbers = [re.fullmatch(r"A16b\.(\d+)", i) for i in ids]
    assert all(numbers)
    assert [int(m.group(1)) for m in numbers] == sorted({int(m.group(1)) for m in numbers})


def test_a_residual_beyond_the_recoil_scale_is_refused():
    check_recoil_scale(3e-6)  # within 3.46e-6 + 5.7e-7 cm^-1: allowed
    with pytest.raises(ValueError, match="A16b.1/A16b.3"):
        check_recoil_scale(8.5e-4)  # Dirac's residual before the anomaly: refused


def test_a_level_with_j_outside_its_range_is_refused():
    with pytest.raises(ValueError, match="A16b.2"):
        energy_above_rest(2, 2.5, 1.0)  # j = 5/2 has no n = 2 level: j <= n - 1/2 = 3/2
