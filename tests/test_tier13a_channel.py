"""Tier 13a.3: Poiseuille flow in a channel with an inflow and an outflow, driven by a uniform body force.

The walled cavity of 13a.2.2 has no inflow or outflow condition: its walls pass no fluid, so with no lid it
stays at rest, and a driven pressure drop has no place to enter or leave. The channel of this slice is the
same staggered grid with two open ends, x = 0 (inflow, the profile prescribed) and x = L (outflow, the
pressure fixed at zero, the velocity taken from the pressure's correction). The body force G is the pressure
gradient's per-unit-mass equivalent, -dp/dx = G rho (A13a.3.2).

The continuum steady profile is u(y) = G y (H - y) / (2 nu), with flow rate per unit depth Q = G H^3 / (12 nu).
The grid's steady state is the discrete parabola of the one-dimensional scheme (A13a.3.3), which the test
computes exactly; its distance from the continuum parabola is second order in h, and the test states it.

The historical comparison (Hagen 1839, Poiseuille 1846) is a pipe's law. The channel's own closed form is set
beside it in the dataset record, and is not checked here.
"""

from engine.tier13a_continuum import channel

NY = 8  # places across the channel, h = H / NY = 1/8
NX = 16  # places along it: a channel of length 2 H, so the outflow is two heights from the middle
NU = 0.5  # m^2/s: the kinematic viscosity; the centre speed is G H^2 / (8 nu) = 0.25 m/s
G = 1.0  # m/s^2: the body force per unit mass, the pressure drop G L per unit density
H = 1.0  # m: the channel's width
SIGMAS = 3.0  # docs/guides/data.md: agreement within three standard uncertainties (the model error stands in for one)


def _run():
    return channel.run_to_steady(nx=NX, ny=NY, nu=NU, g=G, height=H)


def test_the_channel_reaches_steady_with_an_inflow_and_an_outflow():
    state = _run()
    assert (
        state.steady
    ), "the channel with inflow and outflow does not reach the steady criterion (A13a.3.1)"
    assert state.time < 20.0 * H * H / NU, "the steady state takes longer than twenty viscous times"


def test_the_steady_profile_at_mid_channel_and_at_the_outflow_is_the_discrete_parabola():
    state = _run()
    expected = channel.steady_profile(NY, H / NY, NU, G)
    centre = channel.profile_at(state, NX // 2)
    outlet = channel.profile_at(state, NX - 1)
    u_centre = channel.centre_speed(G, NU, H)
    for name, column in (("mid-channel", centre), ("outflow", outlet)):
        worst = max(abs(a - b) for a, b in zip(column, expected))
        assert worst <= 1e-3 * u_centre, (
            f"the {name} profile lies {worst:.2e} m/s from the discrete parabola, above 1e-3 of the centre "
            f"speed {u_centre} m/s (A13a.3.3)"
        )


def test_the_flux_in_at_the_inflow_equals_the_flux_out_at_the_outflow():
    state = _run()
    q_in = channel.flow_rate(state, 0)
    q_out = channel.flow_rate(state, NX)
    assert (
        abs(q_out - q_in) <= 1e-3 * q_in
    ), f"the outflow carries {q_out} m^2/s against the inflow's {q_in} m^2/s (A13a.3.1)"


def test_the_discrete_parabola_is_second_order_from_the_continuum_parabola():
    h = H / NY
    expected = channel.steady_profile(NY, h, NU, G)
    exact = [channel.continuum_parabola(y, G, NU, H) for y, _ in channel.cell_centres(NY, h)]
    worst = max(abs(a - b) for a, b in zip(expected, exact))
    # A13a.3.3: the largest deviation is exactly (h/H)^2 of the centre speed, the same at every row, for every grid
    # (measured at 4 to 64 places to 1e-12, and in closed form: the one-dimensional scheme's quadratic in j).
    # Its flux excess is exactly 2 (h/H)^2 of the continuum flux. Both pin the second-order constant.
    scale = (h / H) ** 2 * channel.centre_speed(G, NU, H)
    assert (
        abs(worst - scale) <= 1e-9 * scale
    ), f"the largest deviation {worst} m/s is not (h/H)^2 of the centre speed, {scale} m/s (A13a.3.3)"
    q_expected = G * H**3 / (12.0 * NU)
    q_discrete = sum(expected) * h
    assert abs(q_discrete / q_expected - 1.0 - 2.0 * (h / H) ** 2) <= 1e-9 * (
        1.0 + 2.0 * (h / H) ** 2
    ), f"the discrete flux excess {q_discrete / q_expected - 1.0} is not 2 (h/H)^2 (A13a.3.3)"


def test_the_step_refuses_a_time_step_past_the_explicit_diffusion_bound():
    import pytest

    h = H / NY
    too_long = 2.0 * h * h / (4.0 * NU)
    state = channel.start(nx=NX, ny=NY, nu=NU, g=G, height=H)
    with pytest.raises(ValueError, match="A13a.3.4"):
        channel.step(state, too_long)


def test_the_outflow_divergence_is_at_the_solver_residual_while_the_pressure_is_not_zero():
    # A13a.3.1: the outflow corrector takes the gradient over half a place, the Dirichlet ghost's place (A13a.5.1);
    # over a full place the 8-place channel's faces had a divergence of 0.6875 per second at the first step
    n, nu, g = 8, 0.5, 1.0
    nx = 2 * n
    state = channel.start(nx, n, nu, g)
    dt = channel.stable_time_step(nx, n, nu, g)
    worst = 0.0
    for _ in range(12):
        state = channel.step(state, dt)
        worst = max(worst, channel.max_divergence(state))
    assert any(abs(x) > 0.0 for row in state.phi for x in row)  # the transient: the pressure is not zero
    assert worst <= 2.0 * channel.PRESSURE_TOLERANCE
