"""Tier 14a's two runs against their closed forms: the free Gaussian packet's width, and the
particle in a box's levels, each read at two resolutions with Richardson's declared error
(A14a.3, A14a.4)."""

import pytest

from simulation.wave_runs import box_levels, davisson_germer_1927, free_packet, packet_width_closed


def test_davisson_germer_1927_the_peak_agrees_and_the_wavelength_is_read_in_sigma():
    # The peak agrees within 3 sigma (its range is set by the printed 2.15 Angstrom). The
    # wavelength, 1.669 Angstrom against the printed 1.65, lies 6.6 sigma away at the printed
    # precision, which decision 2 labels optimistic: the verdict stands as read.
    result = davisson_germer_1927()
    assert result["angle"].verdict == "agrees"
    assert result["wavelength"].verdict == "disagrees"
    assert result["wavelength"].separation == pytest.approx(6.57, abs=0.02)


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
