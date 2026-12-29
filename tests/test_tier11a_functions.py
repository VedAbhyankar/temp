"""Tier 11a: atan and atan2 with proven ranges (functions.py), against values computed to 60 digits
and more; atan's series counts 1/n's rounding (D2 of docs/notes/rigor/archive/tier11a_audit.md, sprint 1).
"""

from decimal import Decimal, localcontext
import random

import pytest

from mathematics.core.quantity import IndeterminateError, Quantity
from mathematics.special import elementary as functions
from physics.electromagnetism.charge import lorentz
from tests.rigor_helpers import holds

PI_60 = Decimal("3.14159265358979323846264338327950288419716939937510582097494")


def _atan_60(t):
    """atan(t) for abs(t) < 1/10 by its alternating series, summed at 80 digits, rounded to 60."""
    with localcontext() as ctx:
        ctx.prec = 80
        t = Decimal(t)
        term, total, k = t, Decimal(0), 0
        while abs(term) > Decimal(10) ** -75:
            total += term / (2 * k + 1)
            term = -term * t * t
            k += 1
        ctx.prec = 60
        return +total


def test_atan2_refuses_across_the_cut():
    """y in [-1.01e-10, 0.99e-10] at x = -1: the angles lie near +pi and near -pi (A11.10)."""
    with pytest.raises(IndeterminateError):
        functions.atan2(Quantity(-1e-12, radius=1e-10), Quantity(-1.0))


def test_atan2_on_the_negative_x_axis_is_pi():
    """y = 0 exactly at x = -1 gives pi, the upper end of (-pi, pi]."""
    assert holds(functions.atan2(Quantity(0.0), Quantity(-1.0)), PI_60)


def test_atan2_above_the_negative_x_axis():
    """atan2(1e-3, -1) = pi - atan(1e-3), with 1e-3 the float's exact binary value."""
    exact = PI_60 - _atan_60(Decimal(1e-3))
    assert holds(functions.atan2(Quantity(1e-3), Quantity(-1.0)), exact)


def test_atan2_below_the_negative_x_axis():
    """atan2(-1e-3, -1) = -pi + atan(1e-3)."""
    exact = -PI_60 + _atan_60(Decimal(1e-3))
    assert holds(functions.atan2(Quantity(-1e-3), Quantity(-1.0)), exact)


def test_atan2_refuses_a_box_that_holds_the_origin():
    """x and y both reach 0: the point may be the origin, which has no angle (A0.11)."""
    with pytest.raises(IndeterminateError):
        functions.atan2(Quantity(0.0, radius=1e-3), Quantity(0.0, radius=1e-3))



def _atan_70(y):
    """atan y for |y| <= tan(pi/8), by its alternating series summed at 90 digits, rounded to 70.

    y is taken as Decimal(y), the float's binary value exactly, so the reference is atan of
    the very number the engine receives.
    """
    with localcontext() as ctx:
        ctx.prec = 90
        y = Decimal(y)
        term, total, k = y, Decimal(0), 0
        while abs(term) > Decimal(10) ** -85:
            total += term / (2 * k + 1)
            term = -term * y * y
            k += 1
        ctx.prec = 70
        return +total


def test_atan_term_holds_the_exact_coefficient():
    """Each term of atan's series holds (-1)^j y^n / n exactly, 1/n's rounding counted (D2).

    The old form power * (1/n) multiplied by fl(1/3) = 1/3 - 1/(3 2^54) as if exact: the
    point 1 * fl(1/3) misses 1/3, which the first assertion records.
    """
    with localcontext() as ctx:
        ctx.prec = 80
        third = Decimal(1) / Decimal(3)
    assert not holds(Quantity(1.0) * (1.0 / 3.0), third)
    for n in range(3, 61, 2):
        for power_ in (1.0, 0.1, 2.0**-40, 0.123456789):
            with localcontext() as ctx:
                ctx.prec = 80
                exact = Decimal(power_) / Decimal(n)
                negated = -exact  # unary minus rounds to the context's digits too
            assert holds(functions._atan_term(Quantity(power_), n, False), exact)
            assert holds(functions._atan_term(Quantity(power_), n, True), negated)


def test_atan_holds_its_value_at_4000_arguments():
    """atan(y), y = 10^u with u uniform in (-6, -0.4), holds the 70-digit series: 0 misses (D2)."""
    rng = random.Random(11)
    for _ in range(4000):
        y = 10.0 ** rng.uniform(-6.0, -0.4)
        found = functions.atan(Quantity(y))
        assert holds(found, _atan_70(y)), f"atan({y!r}) = {found!r}"


def test_boris_phase_error_holds_the_case_d2_found():
    """boris_phase_error(0.0011208696354541212) holds 2 atan(w/2) - w to 70 digits (D2).

    Before F12b and D2's fix its range [-1.17350240706059240e-10, -1.17350240565884e-10]
    missed -1.1735024070605924329e-10.
    """
    w = 0.0011208696354541212
    with localcontext() as ctx:
        ctx.prec = 80
        exact = 2 * _atan_70(Decimal(w) / 2) - Decimal(w)
    assert holds(lorentz.boris_phase_error(Quantity(w)), exact)
