"""Tier 16a's Dirac scenarios in 1+1 dimensions: zitterbewegung at 2 m c^2 / hbar (Dirac 1928;
Schrodinger 1930), and a packet of positive energy alone, which shows none.

Units: hbar = c = m = 1. Lengths are then in hbar/mc and times in hbar/mc^2, which is 1.288e-21 s
for the electron. The zitterbewegung angular frequency 2 m c^2 / hbar is 2 in these units, and its
amplitude hbar/2mc is 0.5. The sampling step 0.5 resolves the period pi with about six points.

The mixed packet's spinor is (1,1)/sqrt(2). The parity sigma_z is a symmetry of the free equation, so
a spinor (1,0) packet is parity-even and its mean position stays at the centre: that spinor cannot
show the zitterbewegung in <x>. The positive-energy projection of the same spinor has a mean velocity
that is constant in time (the projected velocity commutes with H), so <x>(t) is exactly linear and
its second differences vanish.
"""

GRID_POINTS = 192
LENGTH = 96.0  # periodic box, in hbar/mc
PACKET_CENTRE = LENGTH / 2.0
PACKET_WIDTH = 6.0  # sigma_x, in hbar/mc: 6 >> dx; the edge weight at the wall is exp(-32) ~ 1e-14
TIMES = [0.5 * n for n in range(61)]  # t in [0, 30], hbar/mc^2
ZB_FREQUENCY = 2.0  # 2 m c^2 / hbar, in units of mc^2/hbar
TOLERANCE = 0.01  # relative, on the zitterbewegung frequency
POSITIVE_BOUND = 1e-9  # hbar/mc: the oscillation amplitude of a positive-energy packet


def test_zitterbewegung_of_a_mixed_packet_oscillates_at_two_mc_squared_over_hbar():
    from physics.quantum.relativistic import dirac

    mixed = dirac.gaussian_packet(GRID_POINTS, LENGTH, PACKET_CENTRE, PACKET_WIDTH, positive_only=False)
    series = dirac.mean_position_series(mixed, TIMES, GRID_POINTS, LENGTH)
    frequency = dirac.dominant_frequency(TIMES, series, low=1.9, high=2.1, steps=4000)
    assert abs(frequency - ZB_FREQUENCY) / ZB_FREQUENCY < TOLERANCE
    # The oscillation is present: its amplitude is of the order of hbar/2mc (0.5 here), far above
    # the rounding level of about 1e-12.
    assert dirac.oscillation_amplitude(TIMES, series, ZB_FREQUENCY) > 0.1


def test_a_packet_of_positive_energy_alone_shows_no_zitterbewegung():
    from physics.quantum.relativistic import dirac

    positive = dirac.gaussian_packet(GRID_POINTS, LENGTH, PACKET_CENTRE, PACKET_WIDTH, positive_only=True)
    series = dirac.mean_position_series(positive, TIMES, GRID_POINTS, LENGTH)
    # <x>(t) is exactly linear for positive energy: its second differences vanish to rounding.
    second = [series[i + 1] - 2.0 * series[i] + series[i - 1] for i in range(1, len(series) - 1)]
    assert max(abs(s) for s in second) < POSITIVE_BOUND
    # The mixed packet of the same spinor has second differences far above the bound.
    mixed = dirac.gaussian_packet(GRID_POINTS, LENGTH, PACKET_CENTRE, PACKET_WIDTH, positive_only=False)
    mixed_series = dirac.mean_position_series(mixed, TIMES, GRID_POINTS, LENGTH)
    mixed_second = [mixed_series[i + 1] - 2.0 * mixed_series[i] + mixed_series[i - 1] for i in range(1, len(mixed_series) - 1)]
    assert max(abs(s) for s in mixed_second) > 1e-3


def test_a_packet_too_narrow_for_the_grid_is_refused():
    # A16a.3: width 0.5 on dx = 0.5 has exp(-(pi)^2) = 5e-5 at Nyquist, above 1e-8: refused.
    from physics.quantum.relativistic import dirac

    try:
        dirac.gaussian_packet(GRID_POINTS, LENGTH, PACKET_CENTRE, 0.5, positive_only=False)
    except ValueError as error:
        assert "A16a.3" in str(error)
    else:
        raise AssertionError("an unresolved packet was accepted")
