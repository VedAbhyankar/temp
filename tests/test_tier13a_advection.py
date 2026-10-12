"""Tier 13a.1: a dye carried by a current. The diffusion of 13a.0 spreads a drop of dye and cannot
move its centre: a river of speed u carries the drop downstream, and the grid's profile must
follow it. A first-order upwind step carries it at u, conserving the dye on a periodic grid, while
the Courant number C = |u| dt / dx is kept at or below one (A13a.1.1).

The speed u is illustrative: a river's sourced speed is recorded with its uncertainty in docs/DATA.md
when the tier's notes are written.
"""

import math

import pytest

U = 1e-3  # m/s, a slow current; illustrative (see the module docstring)
DX = 2e-5  # m: 20 um, as in 13a.0
PLACES = 601  # half-width 6 mm, the grid of 13a.0
SIGMA = 3e-4  # m: the drop's spread at release, fifteen places
X0 = -2.5e-3  # m: the release, upstream of the grid's centre
COURANT = 0.5  # C = |u| dt / dx for the trigger's run
DT = COURANT * DX / U  # s: 0.01 s
T = 3.0  # s: the drop moves u T = 3 mm, from -2.5 mm to 0.5 mm


def _drop(x):
    """A Gaussian of mass one and spread SIGMA about X0."""
    return math.exp(-((x - X0) ** 2) / (2.0 * SIGMA * SIGMA)) / (SIGMA * math.sqrt(2.0 * math.pi))


def _centre(x, c):
    """The dye's centre, sum x_i c_i / sum c_i."""
    return math.fsum(xi * ci for xi, ci in zip(x, c)) / math.fsum(c)


def _variance(x, c):
    """The dye's spread squared about its centre."""
    m = _centre(x, c)
    return math.fsum((xi - m) ** 2 * ci for xi, ci in zip(x, c)) / math.fsum(c)


def test_the_dye_carried_by_a_current_moves_its_centre_and_keeps_its_mass():
    from engine.tier13a_continuum import advection, diffusion

    # The trigger: the diffusion of 13a.0 holds the centre at X0 whatever the time, since no
    # term of it moves a profile; the current must carry it to X0 + u T, within one place.
    x = diffusion.positions(PLACES, DX)
    c0 = [_drop(xi) for xi in x]
    c = advection.run(c0, U, DX, DT, round(T / DT))
    assert abs(_centre(x, c) - (X0 + U * T)) < DX
    assert diffusion.mass(c, DX) == pytest.approx(diffusion.mass(c0, DX), rel=1e-12)


def test_the_upwind_step_refuses_a_courant_number_above_one():
    from engine.tier13a_continuum import advection

    # A13a.1.1: the step is refused for |u| dt / dx above one, for a current in either direction.
    c = [0.0, 1.0, 0.0, 0.0, 0.0]
    dt = (1.0 + 1e-9) * DX / U
    with pytest.raises(ValueError):
        advection.upwind_step(c, U, DX, dt)
    with pytest.raises(ValueError):
        advection.upwind_step(c, -U, DX, dt)


def test_at_courant_one_the_upwind_step_is_an_exact_shift_by_one_place():
    from engine.tier13a_continuum import advection

    # At C = 1 the upwind step takes each place's dye to its downstream neighbour, exactly, on a
    # periodic grid: no numerical diffusion is left (see the estimate below).
    c = [0.0, 1.0, 2.0, 0.0, 0.5]
    n = len(c)
    out = advection.upwind_step(c, U, DX, DX / U)
    assert out == pytest.approx([c[(i - 1) % n] for i in range(n)], abs=1e-15)
    back = advection.upwind_step(c, -U, DX, DX / U)
    assert back == pytest.approx([c[(i + 1) % n] for i in range(n)], abs=1e-15)


def test_the_numerical_diffusion_is_the_labelled_estimate_u_dx_one_minus_c_over_two():
    from engine.tier13a_continuum import advection, diffusion

    # ESTIMATE, labelled, not a theorem: the first-order upwind step has the modified equation
    # c_t + u c_x = D_num c_xx + O(dx^2), with D_num = u dx (1 - C) / 2 (A13a.1.1). Its variance
    # therefore grows at 2 D_num. The measured rate from the trigger's run must match the estimate.
    x = diffusion.positions(PLACES, DX)
    c0 = [_drop(xi) for xi in x]
    c = advection.run(c0, U, DX, DT, round(T / DT))
    estimate = U * DX * (1.0 - COURANT) / 2.0
    measured = (_variance(x, c) - _variance(x, c0)) / (2.0 * T)
    assert measured == pytest.approx(estimate, rel=0.05)
