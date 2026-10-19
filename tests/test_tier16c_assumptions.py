"""Tier 16c: every assumption the Wigner rotation, Thomas's precession and the Thomas half bring is stated, enforced in
code that cites it, and checked by a test that exists; its ids rise in one sequence and none is used twice."""

import re

import pytest
from registry_checks import missing_tests, uncited_enforcers

from engine.tier16c_thomas.assumptions import ASSUMPTIONS
from engine.tier16c_thomas.groups import Lorentz, SO3
from engine.tier16c_thomas.spin_orbit import check_leading_order, residual_cm, spin_orbit_factor
from simulation.datasets.hydrogen_lines import NIST_SPLITTING_CM


def test_every_tier_16c_assumption_names_code_that_cites_it_and_tests_that_exist():
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
    for assumption in ASSUMPTIONS:
        assert assumption.title and assumption.statement.endswith(".")


def test_the_ids_rise_in_one_sequence_and_none_is_used_twice():
    ids = [a.id for a in ASSUMPTIONS]
    numbers = [re.fullmatch(r"A16c\.(\d+)", i) for i in ids]
    assert all(numbers)
    assert [int(m.group(1)) for m in numbers] == sorted({int(m.group(1)) for m in numbers})


def test_a_matrix_that_does_not_keep_the_metric_is_refused():
    with pytest.raises(ValueError, match="A16c.1"):
        Lorentz(((2.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)))
    with pytest.raises(ValueError, match="A16c.1"):
        SO3(((2.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)))


def test_a_moment_not_above_one_is_refused():
    with pytest.raises(ValueError, match="A16c.2"):
        spin_orbit_factor(thomas=True, g_s=1.0)


def test_a_residual_beyond_the_model_error_is_refused():
    # The Thomas half without the anomaly is off by 8.6e-4 cm^-1, far beyond alpha^2 of the leading term (1.9e-5)
    with pytest.raises(ValueError, match="A16c.3"):
        check_leading_order(residual_cm(NIST_SPLITTING_CM, anomaly=False))
    assert check_leading_order(residual_cm(NIST_SPLITTING_CM, anomaly=True)) is not None
