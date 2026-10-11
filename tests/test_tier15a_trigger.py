"""The trigger to leave Tier 13b, in Tier 13b's vocabulary: two light clocks at rest, one 22.5 m
above the other, tick at the same rate in the flat spacetime of Tier 13b. Pound and Rebka
measured a fractional shift of gh/c^2 = 2.46 × 10^-15 between such heights (PRL 4, 337, 1960),
measured as (2.57 ± 0.26) × 10^-15. Tier 13b's clocks give no shift, 9.9σ from the measurement."""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier13b_relativity.light_clock import LightClock

HARVARD_TOWER = decimal("22.5", METRE)  # Jefferson Tower, Pound and Rebka's flight path
MEASURED_SHIFT, MEASURED_SIGMA = 2.57e-15, 0.26e-15  # Pound and Rebka (1960)
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
ACROSS = Vector2(0.0 * METRE, decimal("1", METRE))
AT_REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def test_clocks_22_5_m_apart_shift_by_the_pound_rebka_fraction_which_tier_13b_gives_as_zero():
    bottom = LightClock(ORIGIN, ACROSS, AT_REST)
    top = LightClock(Vector2(0.0 * METRE, HARVARD_TOWER), ACROSS, AT_REST)
    shift = (top.tick / bottom.tick).value - 1.0  # the fractional rate difference, flat: zero
    assert abs(shift - MEASURED_SHIFT) < 3 * MEASURED_SIGMA  # agrees within 3σ (A0.40)
