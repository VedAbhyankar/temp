"""Tier 11c: what the grid's dispersion proves, and what refinement estimates."""

import math
import signal
from decimal import Decimal, localcontext

import pytest

from mathematics.core.quantity import Quantity
from physics.electromagnetism.fields_that_move import dispersion, refinement
from physics.electromagnetism.fields_that_move.yee import YeeGrid
from mathematics.special.angles import PI
from tests.rigor_helpers import holds


@pytest.mark.parametrize(
    "cells, courant, direction, percent",
    [
        (10, 0.5, (1.0, 0.0), -1.241),
        (10, 0.5, dispersion.diagonal(2), -0.415),
        (20, 0.5, (1.0, 0.0), -0.309),
        (20, 0.5, dispersion.diagonal(2), -0.103),
        (40, 0.5, (1.0, 0.0), -0.077),
        (40, 0.5, dispersion.diagonal(2), -0.026),
        (20, 1.0 / math.sqrt(2.0), (1.0, 0.0), -0.207),
    ],
)
def test_the_phase_error_of_each_plane_wave_matches_the_table(cells, courant, direction, percent):
    error = dispersion.phase_error(cells, courant, direction)
    assert error.radius < 1e-13
    assert round(100.0 * error.value, 3) == percent
    # on a line at S = 1 every wave is exact: the magic step
    assert abs(dispersion.phase_error(cells, 1.0, (1.0,)).value) < 1e-13


def periodic(x, x0, period, width):
    return sum(math.exp(-((x - x0 + m * period) ** 2) / (2 * width**2)) for m in (-2, -1, 0, 1, 2))


def test_a_gaussian_pulse_stays_within_its_proven_bound_on_a_line_and_a_plane():
    # a line: nature's field is half the pulse running each way
    n, width, steps = 200, 4.0, 150
    grid = YeeGrid((n,), 1.0, 0.5)
    grid.paint("E", 1, lambda x: math.exp(-((x[0] - 100.0) ** 2) / (2 * width**2)))
    grid.start_at_rest()
    for _ in range(steps):
        grid.step()
    ct = 0.5 * steps
    error = max(
        abs(
            grid.E[1][i]
            - 0.5 * (periodic(i - ct, 100.0, n, width) + periodic(i + ct, 100.0, n, width))
        )
        for i in range(n)
    )
    bound = dispersion.pulse_error_bound((n,), 0.5, 1.0, width, steps) + grid.radius()
    assert 0.3 * bound < error <= bound
    # a plane, E across it: nature's field as the sum of the repeated pulse's waves
    n, width, steps = 32, 2.5, 12
    grid = YeeGrid((n, n), 1.0, 0.5, polarization="across")
    grid.paint("E", 2, lambda x: math.exp(-((x[0] - 16) ** 2 + (x[1] - 16) ** 2) / (2 * width**2)))
    grid.start_at_rest()
    for _ in range(steps):
        grid.step()
    bound = dispersion.pulse_error_bound((n, n), 0.5, 1.0, width, steps) + grid.radius()
    size = 2 * math.pi * width**2 / n**2
    worst = 0.0
    for i, j in ((16, 16), (16, 22), (20, 20), (16, 26)):
        field = 0.0
        for p in range(-n, n + 1):
            for q in range(-n, n + 1):
                k2 = (2 * math.pi / n) ** 2 * (p * p + q * q)
                field += (size * math.exp(-k2 * width**2 / 2) * math.cos(math.sqrt(k2) * 0.5 * steps)
                          * math.cos(2 * math.pi * (p * (i - 16) + q * (j - 16)) / n))  # fmt: skip
        worst = max(worst, abs(grid.value("E", 2, (i, j, 0)) - field))
    assert 0.0 < worst <= bound


def sheet_pulse(cells_per_metre, courant=0.5):
    """A sheet whose current rises and falls as a Gaussian in time, read 0.5 m away at 3.336 ns, as it passes."""
    cell = 1.0 / cells_per_metre
    grid = YeeGrid((4 * cells_per_metre,), cell, courant, origin=(-2.0,))
    tau, t0 = 0.3e-9, 1.5e-9
    for _ in range(80 * cells_per_metre // 40):  # to 3.336 ns at each resolution alike
        t = grid.time + 0.5 * grid.dt
        grid.step(grid.current_kicks(1, (0.0,), math.exp(-(((t - t0) / tau) ** 2))))
    return grid.at("E", 1, (0.5,))


def test_a_pulse_from_a_source_converges_at_second_order():
    coarse, fine, finest = (sheet_pulse(n) for n in (40, 80, 160))
    order = refinement.observed_order(coarse, fine, finest)
    assert refinement.trusted(order), order
    assert abs(finest - fine) < refinement.estimate(coarse, fine)



def _asin_near_one_60(k):
    """asin(1 - 2^-(2k+1)) to 60 digits: pi/2 - 2 asin(s) with s = sqrt((1 - x)/2) = 2^-(k+1),
    asin(s) by its series sum (2n)! s^(2n+1) / (4^n (n!)^2 (2n+1)), summed at 80 digits."""
    with localcontext() as ctx:
        ctx.prec = 80
        s = Decimal(2) ** -(k + 1)
        term, total, n = s, Decimal(0), 0
        while term > Decimal(10) ** -78:
            total += term / (2 * n + 1)
            term = term * s * s * (2 * n + 1) / (2 * n + 2)
            n += 1
        ctx.prec = 60
        return +(PI_60 / 2 - 2 * total)


PI_60 = Decimal("3.14159265358979323846264338327950288419716939937510582097494")


def test_asin_near_one_stops():
    """asin(1 - 2^-53) returns within 2 s and holds pi/2 - 2 asin(2^-27) = 1.5707963118937354...,
    its upper end at (pi/2).upper but for the range's outward rounding (A11.38)."""

    def timeout_handler(signum, frame):
        raise TimeoutError("asin took too long")

    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(2)
    try:
        result = dispersion.asin(Quantity(1.0 - 2.0**-53))
    finally:
        signal.alarm(0)
    assert holds(result, _asin_near_one_60(26))
    cap = (PI / 2.0).upper
    assert result.upper <= cap + 4.0 * math.ulp(cap)


def test_asin_holds_its_value_where_the_sine_resolves_it():
    """asin(1 - 2^-21) = pi/2 - 2 asin(2^-11), held in a range far narrower than the cap's."""
    result = dispersion.asin(Quantity(1.0 - 2.0**-21))
    assert holds(result, _asin_near_one_60(10))
    assert result.upper - result.lower < 1e-11


def test_asin_refuses_outside_domain():
    """asin refuses x at 1, above 1 and below 0 (A11.38)."""
    for x in (1.0, 1.0000001, 1.5, -1e-300):
        with pytest.raises(ValueError, match="A11.38"):
            dispersion.asin(Quantity(x))
