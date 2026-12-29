"""Tier 14a's two runs against their closed forms: the free Gaussian packet's width, and the
particle in a box's levels, each read at two resolutions with Richardson's declared error
(A14a.3, A14a.4)."""

import pytest

from simulation.mechanics.wave_runs import (
    box_levels,
    davisson_germer_1927,
    free_packet,
    packet_width_closed,
)


def test_davisson_germer_1927_both_beams_agree_under_the_papers_four_degree_bound():
    # Phys. Rev. 30, 705 (1927): the 54 V beam at 50 degrees and the 65 V beam at 44 degrees
    # (Table I), each angle within the paper's own 0 to 4 degree offsets from the grating lines
    # (p. 730), a maximum, sigma = 4 / sqrt 3 degrees. de Broglie's first orders, 50.92 and 45.03
    # degrees, lie 0.4 sigma from them. The derived d sin(theta) is the same measurement as the
    # 54 V angle, and agrees with it.
    result = davisson_germer_1927()
    for key in ("angle", "angle_65", "wavelength"):
        assert result[key].verdict == "agrees", key
    assert result["angle"].separation == pytest.approx(0.40, abs=0.02)
    assert result["angle_65"].separation == pytest.approx(0.45, abs=0.02)
    assert result["angle"].measurement.sigma.value == pytest.approx(4.0 / 3.0**0.5, rel=1e-9)


def test_the_free_packet_spreads_as_sigma_zero_root_one_plus_t_squared_within_the_declared_error():
    result = free_packet()
    assert len(result["rows"]) == 5
    for row in result["rows"]:
        assert row["agrees"], row
        assert abs(row["extrapolated"] - row["closed"]) <= row["declared_error"]
        assert row["closed"] == pytest.approx(packet_width_closed(result["sigma0"], row["t"]))
    assert result["norm_drift_fine"] < 1e-11  # the norm is kept to rounding over 2000 steps


def test_the_box_levels_agree_with_n_squared_pi_squared_hbar_squared_over_2_m_L_squared():
    rows = box_levels()
    assert [row["n"] for row in rows] == [1, 2, 3]
    for row in rows:
        assert row["agrees"], row
        assert abs(row["relative_error"]) < 1e-5  # the box's levels within 10 parts per million


def test_the_grid_error_falls_as_the_square_of_the_spacing():
    # Second order: halving dx and dt divides the level's error by 4 (within 5 per cent).
    row = box_levels(levels=(1,))[0]
    coarse_error = row["coarse"] - row["closed"]
    fine_error = row["fine"] - row["closed"]
    assert coarse_error / fine_error == pytest.approx(4.0, rel=0.05)
