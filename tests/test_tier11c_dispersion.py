"""Tier 11c: what the grid's dispersion proves, and what refinement estimates."""

import math

import pytest

from engine.tier11c_fields_that_move import dispersion, refinement
from engine.tier11c_fields_that_move.yee import YeeGrid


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


def test_asin_near_one_stops():
    """asin with x very close to 1.0 should return quickly, with upper bound at π/2."""
    import signal

    from engine.tier1_vectors.angles import PI
    from engine.tier0_kinematics_scalar.quantity import Quantity

    def timeout_handler(signum, frame):
        raise TimeoutError("asin took too long")

    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(2)  # 2 second timeout

    try:
        x = Quantity(1.0 - 2.0**-53)
        result = dispersion.asin(x)

        # Check that result is valid
        assert result.value < math.pi / 2
        # Check that upper bound is at most π/2's upper bound
        assert result.upper <= (PI / 2).upper
    finally:
        signal.alarm(0)


def test_asin_refuses_outside_domain():
    """asin should refuse x at 1.0 and above 1.0."""
    from engine.tier0_kinematics_scalar.quantity import Quantity

    with pytest.raises(ValueError, match="A11.38"):
        dispersion.asin(Quantity(1.0))

    with pytest.raises(ValueError, match="A11.38"):
        dispersion.asin(Quantity(1.0000001))

    with pytest.raises(ValueError, match="A11.38"):
        dispersion.asin(Quantity(1.5))
