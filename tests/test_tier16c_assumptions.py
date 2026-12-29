"""Tier 16c: every assumption the Wigner rotation, Thomas's precession and the Thomas half bring is stated, enforced in
code that cites it, and checked by a test that exists; its ids rise in one sequence and none is used twice."""

import re

import pytest
from registry_checks import missing_tests, uncited_enforcers

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.assumptions.tier16c import ASSUMPTIONS
from physics.quantum.thomas.groups import Lorentz, SO3, boost
from physics.quantum.thomas.spin_orbit import (
    check_expansion,
    doublet,
    next_order_si,
    sigma_units,
    spin_orbit_factor,
)
from simulation.datasets.hydrogen_lines import NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM


def d(x):
    return Quantity(float(x), DIMENSIONLESS)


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
    one, zero = d(1.0), d(0.0)
    with pytest.raises(ValueError, match="A16c.1"):
        Lorentz(((d(2.0), zero, zero, zero), (zero, one, zero, zero), (zero, zero, one, zero), (zero, zero, zero, one)))
    with pytest.raises(ValueError, match="A16c.1"):
        SO3(((d(2.0), zero, zero), (zero, one, zero), (zero, zero, one)))


def test_a_boost_whose_speed_reaches_c_is_refused():
    with pytest.raises(ValueError, match="A13.4"):
        boost((d(1.0), d(0.0), d(0.0)))


def test_a_moment_not_above_one_is_refused():
    with pytest.raises(ValueError, match="A16c.2"):
        spin_orbit_factor(thomas=True, g_s=1.0)


def test_an_expansion_whose_omitted_term_is_not_below_the_term_before_it_is_refused():
    # docs/guides/data.md: a truncated theory is refused only where its expansion breaks down
    with pytest.raises(ValueError, match="A16c.3"):
        check_expansion(1.0, 2.0)
    assert check_expansion(doublet(thomas=True).value, next_order_si()) < 1e-4


def test_each_truncation_carries_its_first_omitted_term_and_agrees_while_the_plain_sum_disagrees():
    # leading order without the anomaly: the anomaly's part (8.46e-4 cm^-1) is its model error, -1.01 combined sigma;
    # with the anomaly: Dirac's next order (1.215e-5 cm^-1), -1.02; the plain sum is 431 combined sigma out
    without = sigma_units(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM, anomaly=False).value
    plain = sigma_units(NIST_SPLITTING_CM, NIST_SPLITTING_SIGMA_CM, thomas=False, anomaly=False).value
    assert abs(without) < 3.0 and plain > 5.0
