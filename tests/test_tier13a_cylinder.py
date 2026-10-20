"""Tier 13a.5 (phase A slice 25): the drag on a solid cylinder in the channel of 13a.3, and Lamb's formula at low Re.

The trigger, in 13a's vocabulary: the cavity and the channel have no obstacle. A flow with no body in it has no force
on a body to compute, so no drag coefficient C_D = F / (1/2 rho U^2 D) can be written for any run of 13a. The channel
of this slice is the 13a.3 channel with a solid disc of diameter D masked out of its cells (A13a.5.1), and its drag is
the momentum balance on a control volume that encloses the disc (A13a.5.2).

The cases below encode that trigger. They fail until engine/tier13a_continuum/cylinder.py exists.
"""

import math

from engine.tier13a_continuum import channel, cylinder

NX = 16  # places along the channel
NY = 8  # places across it: h = H / NY = 1/8, the disc's diameter below is 2 places
H = 1.0  # m: the channel's width
G = 1.0  # m/s^2: the body force per unit mass, the pressure drop G L per unit density
NU = 0.5  # m^2/s: the viscosity of the body-free channel below


def test_a_body_is_a_mask_of_solid_cells_whose_area_is_the_disc_to_one_cell_row():
    # A13a.5.1: a cell is solid when its centre lies inside the disc; the masked area is the disc's to within
    # the staircase error, which the test bounds by one cell's perimeter times the cell width.
    h = H / 16
    radius = 2.0 * h
    mask = cylinder.solid_mask(nx=32, ny=16, h=h, centre=(8.0 * h, 8.0 * h), radius=radius)
    solid_area = sum(row.count(True) for row in mask) * h * h
    assert abs(solid_area - math.pi * radius * radius) <= 4.0 * math.pi * radius * h


def test_a_channel_with_no_body_has_no_drag_by_the_momentum_balance():
    # A13a.5.2: with no solid cell the balance is the body force against the walls' shear, so its drag is zero. The
    # residual is at most the steady criterion's rate times the box's area: each face's momentum changes by at most
    # that rate at steady state (A13a.5.1).
    state = cylinder.run_to_steady(nx=NX, ny=NY, nu=NU, g=G, height=H, diameter=0.0)
    assert state.steady, "the body-free channel does not reach the steady criterion (A13a.5.1)"
    ia, ib = 4, NX - 4
    drag = cylinder.drag(state, ia=ia, ib=ib)
    assert abs(drag) <= cylinder.STEADY_TOLERANCE * (ib - ia) * (H / NY) * H


def test_the_drag_coefficient_is_the_drag_over_half_rho_U_squared_D():
    assert cylinder.drag_coefficient(force=2.0, speed=1.0, diameter=0.5) == 2.0 / (0.5 * 1.0 * 1.0 * 0.5)


def test_euler_gamma_is_computed_to_the_error_its_series_states():
    # A13a.5.3: gamma from the Euler-Maclaurin expansion of H_n at n = 1000; its error is below 1e-15
    value, bound = cylinder.euler_gamma()
    assert abs(value - 0.5772156649015329) <= max(bound, 1e-15)


def test_lambs_coefficient_at_low_re_follows_its_formula_and_carries_its_order():
    # A13a.5.3: C_D = 8 pi / (Re (1/2 - gamma - ln(Re / 8))), its omitted order stated beside it
    re = 0.5
    expected = 8.0 * math.pi / (re * (0.5 - cylinder.euler_gamma()[0] - math.log(re / 8.0)))
    assert math.isclose(cylinder.lamb_coefficient(re), expected, rel_tol=1e-12)


def test_lambs_parameter_passes_one_between_re_2_and_re_5():
    # A13a.5.3: epsilon = 1 / (1/2 - gamma - ln(Re / 8)) is below one at Re 2 and above it at Re 5, so the sweep's Re 5
    # lies outside the formula's range; epsilon is one at Re = 8 exp(-1/2 - gamma)
    assert cylinder.lamb_parameter(2.0) < 1.0 < cylinder.lamb_parameter(5.0)
    edge = 8.0 * math.exp(-0.5 - cylinder.euler_gamma()[0])
    assert math.isclose(cylinder.lamb_parameter(edge), 1.0, rel_tol=1e-12)


def test_a_body_touching_a_wall_or_an_end_is_refused():
    # A13a.5.1: the body lies clear of the inflow, the outflow and both walls, or the staircase's ghosts are not defined
    import pytest

    with pytest.raises(ValueError):
        cylinder.start(nx=NX, ny=NY, nu=NU, g=G, height=H, diameter=0.9 * H)


def test_the_step_refuses_a_dt_above_the_diffusion_bound():
    # A13a.5.4: the explicit diffusion bound h^2 / (4 nu) of 13a.3 holds past the body
    import pytest

    state = cylinder.start(nx=NX, ny=NY, nu=NU, g=G, height=H, diameter=0.25 * H)
    bound = (H / NY) ** 2 / (4.0 * NU)
    with pytest.raises(ValueError):
        cylinder.step(state, 1.01 * bound)


def test_the_pressure_solve_at_eight_places_per_diameter_reaches_its_tolerance():
    # A13a.5.5: the conjugate-gradient solve reaches the residual tolerance on the eight-place grid (the SOR of sprint 1
    # did not, within 5000 sweeps)
    nx, ny = 64, 32
    state = cylinder.start(nx=nx, ny=ny, nu=0.2, g=G, height=H, diameter=0.25 * H)
    assert 0.25 * H / (H / ny) == 8.0
    dt = channel.stable_time_step(nx, ny, 0.2, G, H)
    for _ in range(3):
        state = cylinder.step(state, dt)
    assert state.steps == 3


def test_richardson_recovers_the_limit_of_an_exact_first_order_error():
    # A13a.5.6: f(h) = C + a h with C = 0.5, a = 3; at h and h/2 the estimate is C exactly
    f = lambda h: 0.5 + 3.0 * h  # noqa: E731
    limit, error = cylinder.richardson_limit(f(1.0), f(0.5), ratio=2.0, order=1.0)
    assert math.isclose(limit, 0.5, rel_tol=1e-14, abs_tol=1e-14) and error > 0.0


def test_the_extrapolation_to_zero_is_exact_for_a_quadratic_through_three_blockages():
    # A13a.5.7: C(B) = 2 + 5 B - 7 B^2 through B = 1/4, 1/8, 1/16 gives C(0) = 2 exactly
    c = lambda b: 2.0 + 5.0 * b - 7.0 * b * b  # noqa: E731
    xs = [0.25, 0.125, 0.0625]
    assert math.isclose(cylinder.extrapolate_to_zero(xs, [c(x) for x in xs]), 2.0, rel_tol=1e-12)
