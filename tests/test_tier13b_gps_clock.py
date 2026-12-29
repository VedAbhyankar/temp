"""The trigger to leave Tier 13b: a GPS satellite's clock gains about 38.6 μs a day on a clock
on the ground (Ashby, 2003). Tier 13b's clocks run at a rate set by speed alone, so the
satellite's clock loses 7.2131 μs a day; the clock's height in the Earth's potential, general
relativity's weak-field term, is outside the spec until its own trigger (Tier 15a of
docs/project/plans/archive/beyond_tier_13.md, clocks in gravity). Kept as a strict expected failure."""

import pytest

from mathematics.core.quantity import SECOND, decimal
from simulation import presets
from simulation.datasets.relativity import RELATIVITY


@pytest.mark.xfail(strict=True, reason="clocks in gravity: Tier 15a, beyond the spec's 13b")
def test_a_gps_clock_gains_38_microseconds_a_day():
    scene = presets.load(presets.find_preset("GPS_CLOCK"))
    scene.run()
    satellite, ground = (scene.objects()[i].id for i in (0, 1))
    gained = scene.proper_time(satellite) - scene.proper_time(ground)
    offset = RELATIVITY["GPS clock's fractional rate offset"].value  # Ashby's equation (35)
    expected = -offset * decimal("86400", SECOND)  # +38.575 μs a day
    assert abs(gained.value - expected.value) < 1e-6  # within 1 μs of Ashby's
