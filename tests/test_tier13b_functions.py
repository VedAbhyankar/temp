"""Tier 13b's functions: exp, log, sinh, cosh, tanh, asinh and atanh, each a range that
holds the exact value for every argument its input allows (A13.5).

Rapidities add where velocities along one line do not: 0.5 c on 0.5 c is
tanh(2 atanh 0.5) c = 0.8 c, and ten boosts of 0.5 c, each from the last frame, give
tanh(10 atanh 0.5) c = 0.999966 c, where Galileo's sum says 5 c.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    IndeterminateError,
    Quantity,
    decimal,
)
from engine.tier13b_relativity import functions

GRID = [-40.0, -3.1, -0.7, -0.5, -0.31, -1e-9, 0.0, 1e-12, 0.2, 0.49, 0.51, 1.3, 9.0, 120.0]
PAIRS = (
    (functions.exp, math.exp),
    (functions.sinh, math.sinh),
    (functions.cosh, math.cosh),
    (functions.tanh, math.tanh),
    (functions.asinh, math.asinh),
)


def test_half_the_speed_of_light_on_half_composes_to_four_fifths_through_rapidities():
    half = decimal("0.5", DIMENSIONLESS)
    w = functions.tanh(2.0 * functions.atanh(half))
    assert w.lower <= 0.8 <= w.upper and w.radius < 1e-14
    ten = functions.tanh(10.0 * functions.atanh(half))
    assert abs(ten.value - 0.999966130397968) < 1e-14 and ten.upper < 1.0


def test_each_functions_range_holds_the_value_at_every_argument_of_a_grid():
    for ours, reference in PAIRS:
        for x in GRID:
            for radius in (0.0, 1e-9):
                found = ours(Quantity(x, DIMENSIONLESS, radius))
                for nearby in (x - radius, x, x + radius):
                    exact = reference(nearby)
                    assert found.lower <= exact <= found.upper, (ours.__name__, x, radius)
                assert found.radius <= 1e-12 * max(1.0, abs(found.value)) + 3e-9 * max(
                    1.0, abs(found.value)
                )


def test_log_and_atanh_hold_their_values_and_refuse_where_they_are_infinite():
    for x in (1e-300, 3.7e-5, 0.5, 1.0, 2.0, 10.0, 1e10):
        found = functions.log(Quantity(x))
        assert found.lower <= math.log(x) <= found.upper
    for x in (0.0, 0.1, -0.5, 0.6, 0.99, 0.999966):
        found = functions.atanh(Quantity(x))
        assert found.lower <= math.atanh(x) <= found.upper
    with pytest.raises(IndeterminateError, match="reaches"):
        functions.atanh(Quantity(0.9999, DIMENSIONLESS, 0.001))  # A13.5: a range reaching 1
    with pytest.raises(IndeterminateError):
        functions.log(Quantity(1e-3, DIMENSIONLESS, 2e-3))
    with pytest.raises(OverflowError):
        functions.exp(Quantity(701.0))


def test_ln_two_is_summed_from_atanh_of_a_third_and_holds_ln_two():
    assert functions.LN2.lower <= math.log(2.0) <= functions.LN2.upper
    # Under F12b the ends lie on the grid (1.1e-16 apart) and each × and ÷ of the series still
    # builds them from the value and the derived radius, a step or two outward per operation:
    # measured 2.2e-15, a labelled estimate until F12c builds × and ÷ from the ends (A0.8)
    assert functions.LN2.radius < 3e-15


def test_exp_uses_no_libm(monkeypatch):
    """exp proves its slope and its floor without math.exp (rigour sweep S6, D5; A13.5, A0.2).

    Each range holds the exact value, read to 60 significant places by Decimal."""
    from decimal import Decimal, localcontext

    from tests.rigor_helpers import holds

    monkeypatch.setattr("engine.tier13b_relativity.functions.math.exp", _refused)
    spread = functions.exp(Quantity(3.0, DIMENSIONLESS, 0.1))
    below = functions.exp(Quantity(-800.0, DIMENSIONLESS))
    with localcontext() as context:
        context.prec = 60
        exact = [Decimal("2.9").exp(), Decimal("3.1").exp(), Decimal(-800).exp()]
    assert holds(spread, exact[0]) and holds(spread, exact[1])
    assert holds(below, exact[2]) and below.lower == 0.0


def test_exp_at_a_point_halfway_between_powers_of_two_returns():
    """An exact point whose reduced argument lies within an ulp of ln 2 / 2 once sent exp_upper
    back and forth between k and k + 1 without end (the review of S6)."""
    from decimal import Decimal, localcontext

    from tests.rigor_helpers import holds

    with localcontext() as context:
        context.prec = 60
        exact = Decimal(659.5295423027883).exp()
    assert Decimal(functions.exp_upper(659.5295423027883)) >= exact
    assert holds(functions.exp(Quantity(659.5295423027883)), exact)


def _refused(x):
    raise RuntimeError(f"math.exp({x}) called: exp proves its own slope and floor (A13.5)")
