"""Tier 11c's triggers to leave: glass on the grid (to 11d), Maxwell under Galileo (to 13b)."""

import math

import pytest

from physics.electromagnetism.fields_that_move import galilean
from physics.electromagnetism.fields_that_move.yee import LIGHT, YeeGrid


@pytest.mark.xfail(
    strict=True, reason="Tier 11d: matter on the grid, its permittivity", raises=AttributeError
)
def test_a_plane_wave_meets_glass_and_four_percent_reflects():
    n = 1.5
    assert round((n - 1.0) ** 2 / (n + 1.0) ** 2, 2) == 0.04
    grid = YeeGrid((400,), 0.01, 0.5, boundary="absorbing", layer=40)
    grid.set_permittivity((2.0, 3.0), n * n)  # the grid holds vacuum alone


@pytest.mark.xfail(
    strict=True, reason="Tier 13b: Lorentz's rules for the fields", raises=AssertionError
)
def test_maxwells_equations_hold_in_a_frame_moving_at_half_the_speed_of_light():
    c, v = LIGHT, 0.5 * LIGHT
    amplitude, slope = 1.0, 2.0 * math.pi / 3.0  # E0 = 1 V/m, f' = 2 pi / 3 per metre
    faraday, ampere = galilean.residuals(amplitude, slope, c, v)
    assert abs(faraday) <= 1e-9 * amplitude * slope * c
    # 0.75 c^2 dB'/dx' is left over: (c^2 - (c - v)^2) of E0 f' / c
    assert ampere == pytest.approx(-0.75 * c * c * amplitude * slope / c, rel=1e-12)
    assert ampere == 0.0
