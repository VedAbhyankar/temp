"""The trigger to leave Tier 13b, in Tier 13b's vocabulary: two light clocks at rest, one 22.5 m
above the other, tick at the same rate in the flat spacetime of Tier 13b. Pound and Rebka
measured the shift between such heights both ways, source below and source above, and printed the
difference of the two, twice gh/c^2: (5.13 ± 0.51) × 10^-15 (PRL 4, 337, 1960). Tier 13b's clocks
give no shift, 10.1σ from the measurement.

Tier 15a passes the trigger: its clocks at the two heights differ by the measured shift. The
Tier 13b clocks stay in the test as the flat limit, the case Φ = 0."""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, decimal
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier13b_relativity.light_clock import LightClock
from engine.tier15a_clocks_in_gravity import clocks, metric

HARVARD_TOWER = decimal("22.5", METRE)  # Jefferson Tower, Pound and Rebka's flight path
MEASURED_BOTH_WAYS, MEASURED_SIGMA = 5.13e-15, 0.51e-15  # Pound and Rebka (1960), both ways
ORIGIN = Vector2(0.0 * METRE, 0.0 * METRE)
ACROSS = Vector2(0.0 * METRE, decimal("1", METRE))
AT_REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)


def test_the_weak_field_clocks_22_5_m_apart_shift_by_the_pound_rebka_fraction():
    """A15a.2, A15a.3: the Earth's potential at the two heights gives the shift the tower measured."""
    bottom = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS)
    top = metric.newtonian_potential(EARTH_GM, EARTH_RADIUS + HARVARD_TOWER)
    shift = clocks.clock_rate_shift(bottom, top).value  # the fractional rate difference
    assert abs(2.0 * shift - MEASURED_BOTH_WAYS) < 3 * MEASURED_SIGMA  # agrees within 3σ (A0.40)


def test_the_flat_limit_tier_13b_clocks_at_two_heights_tick_alike():
    """The limit Φ → 0: Tier 13b's clocks at 0 and 22.5 m tick at the same rate, a shift of zero."""
    bottom = LightClock(ORIGIN, ACROSS, AT_REST)
    top = LightClock(Vector2(0.0 * METRE, HARVARD_TOWER), ACROSS, AT_REST)
    assert (top.tick / bottom.tick).value - 1.0 == 0.0
