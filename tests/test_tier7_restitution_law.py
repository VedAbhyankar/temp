"""Tier 7's restitution that falls with the normal impact speed (A7.23), a logged re-opening of A7.6.

The law is Bridges, Hatzes and Lin's fit as Paper II quotes it: e = C u^(-p), u in cm/s, with
C = 0.32 and p = 0.24, for u above 0.05 cm/s (simulation/datasets/ice_restitution.py). The
tests run on the engine's own law with those constants and on its ranges.
"""

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    Quantity,
    between,
    decimal,
)
from engine.tier7_collision.impulse import checked_restitution
from engine.tier7_collision.restitution import SpeedLaw, envelope, restitution_at
from simulation.datasets import ice_restitution as ice

CM = 0.01  # metres a centimetre


def _law(c=None, p=None):
    """The ice law with the printed constants (or the given ones), speeds in m/s."""
    return SpeedLaw(
        ice.C if c is None else c,
        ice.P if p is None else p,
        ice.SPEED_UNIT,
        ice.LOWEST,
        ice.HIGHEST,
    )


def _exact_law():
    """The ice law with its constants held exactly, for the bounds at the speeds' end points."""
    return _law(c=Quantity(0.32, DIMENSIONLESS), p=Quantity(0.24, DIMENSIONLESS))


def _speed(low_cm, high_cm):
    """The range of normal speeds from low_cm to high_cm centimetres a second, in m/s."""
    low = decimal(repr(low_cm * CM), METRE_PER_SECOND)
    high = decimal(repr(high_cm * CM), METRE_PER_SECOND)
    return between(low, high)


def test_the_law_is_one_at_and_below_its_critical_speed():
    law = _law()
    v_c = law.critical_speed
    assert law.value(0.999 * v_c) == 1.0
    assert law.value(0.0) == 1.0
    assert law.value(v_c) == pytest.approx(1.0, abs=1e-12)


def test_the_printed_fit_gives_0_32_u_to_the_minus_0_24_in_centimetres_a_second():
    law = _law()
    for u_cm in (0.1, 0.2, 0.5, 1.0, 1.5):  # the speeds of the fit's stated range
        expected = 0.32 * u_cm ** -0.24
        assert law.value(u_cm * CM) == pytest.approx(expected, rel=1e-12)


def test_the_critical_speed_is_the_scale_at_which_the_fit_reaches_one():
    v_c_cm = _law().critical_speed / CM
    assert v_c_cm == pytest.approx(0.32 ** (1 / 0.24), rel=1e-12)
    assert 0.0086 < v_c_cm < 0.0088  # 0.00867 cm/s: the fit's own crossing of one


def test_the_range_of_e_follows_the_end_points_of_the_speed_range():
    exact = _exact_law()
    e = exact.restitution(_speed(0.2, 0.5))
    assert e.lower == pytest.approx(exact.value(0.5 * CM), abs=1e-12)
    assert e.upper == pytest.approx(exact.value(0.2 * CM), abs=1e-12)
    law = _law()  # with the constants' uncertainty the range holds the printed law at every speed
    wide = law.restitution(_speed(0.2, 0.5))
    assert wide.lower < exact.value(0.5 * CM) < wide.upper
    for k in range(0, 21):  # every speed of the range lies inside e's range
        v = (0.2 + 0.3 * k / 20) * CM
        assert exact.value(v) <= wide.upper and wide.lower <= exact.value(v)


def test_below_the_stated_speeds_e_is_at_least_the_law_at_the_lowest_and_at_most_one():
    law = _law()
    e = law.restitution(_speed(0.01, 0.03))  # below 0.05 cm/s, where the fit is not stated
    assert e.upper <= 1.0 and e.upper > 1.0 - 1e-12
    assert e.lower == pytest.approx(law.value(0.05 * CM), abs=0.03)  # the constants' spread


def test_above_the_stated_speeds_e_is_at_least_zero_and_at_most_the_law_at_the_highest():
    law = _law()
    e = law.restitution(_speed(1.5, 3.0))  # the upper end above 2 cm/s, where it is not stated
    assert e.lower == 0.0
    assert e.upper == pytest.approx(law.value(1.5 * CM), abs=0.01)  # the constants' spread


def test_the_constants_uncertainty_widens_the_range_at_a_fixed_speed():
    exact = _law(c=Quantity(0.32, DIMENSIONLESS), p=Quantity(0.24, DIMENSIONLESS))
    printed = _law()  # C = 0.32 ± 0.005, p = 0.24 ± 0.005 (quoted to half a unit)
    point = _speed(0.5, 0.5)
    narrow, wide = exact.restitution(point), printed.restitution(point)
    assert narrow.radius < 1e-12
    assert wide.radius > 1e-3
    assert wide.lower <= narrow.lower and wide.upper >= narrow.upper


def test_a_speed_with_a_radius_gives_a_range_holding_the_law_at_every_speed_in_it():
    law = _law()
    speed = Quantity(0.002, METRE_PER_SECOND, 0.0005)  # 0.2 cm/s, its radius 0.05 cm/s
    e = law.restitution(speed)
    for v in (speed.lower, speed.value, speed.upper):
        if v > 0.0:
            assert e.lower <= law.value(v) <= e.upper


def test_the_law_is_refused_unless_its_constants_and_speeds_are_positive_and_ordered():
    with pytest.raises(ValueError):
        SpeedLaw(Quantity(0.0, DIMENSIONLESS), ice.P, ice.SPEED_UNIT, ice.LOWEST, ice.HIGHEST)
    with pytest.raises(ValueError):
        SpeedLaw(ice.C, ice.P, ice.SPEED_UNIT, ice.HIGHEST, ice.LOWEST)
    with pytest.raises(ValueError):
        SpeedLaw(ice.C, ice.P, ice.SPEED_UNIT, Quantity(0.0, METRE_PER_SECOND), ice.HIGHEST)


def test_a_law_is_within_a_restitution_range_only_if_the_range_holds_zero_to_one():
    law = _law()
    assert checked_restitution(law) is law  # A7.6, A7.23: our range, 0 to 1
    assert checked_restitution(law, (-0.5, 1.5)) is law  # a bend that holds 0 to 1 holds the law
    with pytest.raises(ValueError):
        checked_restitution(law, (0.0, 0.5))  # the bend's top is below 1: the law is refused


def test_restitution_at_reads_e_at_the_impact_speed_and_a_number_stays_a_number():
    law = _law()
    closing = _speed(0.5, 0.5) * -1.0  # the closing speed before the solve, negative
    assert restitution_at(law, closing).lower == law.restitution(_speed(0.5, 0.5)).lower
    e = decimal("0.5", DIMENSIONLESS)
    assert restitution_at(e, closing) is e  # A7.6: a constant e is read as it is


def test_envelope_holds_each_restitution_of_a_pair_and_is_a_plain_quantity_when_one():
    low, high = decimal("0.4", DIMENSIONLESS), decimal("0.9", DIMENSIONLESS)
    both = envelope([low, high])
    assert both.lower == pytest.approx(low.lower, abs=1e-15)
    assert both.upper == pytest.approx(high.upper, abs=1e-15)
