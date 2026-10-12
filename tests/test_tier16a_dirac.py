"""Tier 16a's Dirac scenarios in 1+1 dimensions: zitterbewegung at 2 m c^2 / hbar (Dirac 1928;
Schrodinger 1930), and a packet of positive energy alone, which shows none.

Units: hbar = c = m = 1. Lengths are then in hbar/mc and times in hbar/mc^2, which is 1.288e-21 s
for the electron. The zitterbewegung angular frequency 2 m c^2 / hbar is 2 in these units, and its
amplitude hbar/2mc is 0.5. The sampling step 0.5 resolves the period pi with about six points.

The engine module engine.tier16a_relativistic.dirac is imported inside each test, so the strict
xfail marks stay red until the module exists, and go green when the module is written.
"""

import pytest

GRID_POINTS = 192
LENGTH = 96.0  # periodic box, in hbar/mc
PACKET_CENTRE = LENGTH / 2.0
PACKET_WIDTH = 8.0  # sigma_x, in hbar/mc: 8 >> dx, and the packet fits the box
TIMES = [0.5 * n for n in range(61)]  # t in [0, 30], hbar/mc^2
ZB_FREQUENCY = 2.0  # 2 m c^2 / hbar, in units of mc^2/hbar
TOLERANCE = 0.01  # relative, on the zitterbewegung frequency
POSITIVE_BOUND = 1e-9  # hbar/mc: the oscillation amplitude of a positive-energy packet


@pytest.mark.xfail(
    strict=True,
    reason="engine.tier16a_relativistic.dirac is not written yet: the trigger is the two-component "
    "equation's zitterbewegung, which the scalar Klein-Gordon field of tier 16a cannot carry",
)
def test_zitterbewegung_of_a_mixed_packet_oscillates_at_two_mc_squared_over_hbar():
    from engine.tier16a_relativistic import dirac

    mixed = dirac.gaussian_packet(GRID_POINTS, LENGTH, PACKET_CENTRE, PACKET_WIDTH, positive_only=False)
    series = dirac.mean_position_series(mixed, TIMES, GRID_POINTS, LENGTH)
    frequency = dirac.dominant_frequency(TIMES, series, low=1.9, high=2.1, steps=4000)
    assert abs(frequency - ZB_FREQUENCY) / ZB_FREQUENCY < TOLERANCE
    # The oscillation is present: its amplitude is of the order of hbar/2mc, not a rounding error.
    assert dirac.oscillation_amplitude(TIMES, series, ZB_FREQUENCY) > 0.1


@pytest.mark.xfail(
    strict=True,
    reason="engine.tier16a_relativistic.dirac is not written yet: the positive-energy packet is the "
    "projection of the same spinor onto the positive-energy eigenspace",
)
def test_a_packet_of_positive_energy_alone_shows_no_zitterbewegung():
    from engine.tier16a_relativistic import dirac

    positive = dirac.gaussian_packet(GRID_POINTS, LENGTH, PACKET_CENTRE, PACKET_WIDTH, positive_only=True)
    series = dirac.mean_position_series(positive, TIMES, GRID_POINTS, LENGTH)
    assert max(abs(x - series[0]) for x in series) < POSITIVE_BOUND
