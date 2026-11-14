"""Tier 1, Pass 1 sprint P6: the model error of Galilean addition, the first omitted term of Einstein's (A1.13).

A train at 30 m/s and a ball thrown at 4 m/s: the first omitted term is uv/c² = 1.3e-15 of the sum (the
owner's note; the audit's pass 1). c is passed in, exact by definition (the SI record).
"""

from fractions import Fraction

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND, decimal
from engine.tier1_vectors.galilean import galilean_model_error

C = decimal("299792458", METRE_PER_SECOND)  # exact by definition (1983)


def test_the_first_omitted_term_of_the_train_and_the_throw_is_uv_over_c_squared_of_the_sum():
    u = decimal("30", METRE_PER_SECOND)
    v = decimal("4", METRE_PER_SECOND)
    term = galilean_model_error(u, v, C)
    total = 30.0 + 4.0
    ratio = Fraction(term.value) / Fraction(total)
    assert term.dimension == METRE_PER_SECOND
    # uv/c² = 120 / c², to the rounding of the ranges
    assert abs(ratio - Fraction(120) / Fraction(C.value) ** 2) <= Fraction(1, 10**12) * ratio
    assert Fraction(term.lower) <= Fraction(total) * Fraction(120) / Fraction(C.value) ** 2 <= Fraction(term.upper)


def test_a_speed_that_may_reach_c_is_refused_by_the_check_of_a_1_13():
    with pytest.raises(ValueError, match="A1.13"):
        galilean_model_error(C, decimal("4", METRE_PER_SECOND), C)
    with pytest.raises(ValueError, match="A1.13"):
        galilean_model_error(decimal("4", METRE_PER_SECOND), C, C)
