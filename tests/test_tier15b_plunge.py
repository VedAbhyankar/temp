"""The plunge from just inside the ISCO reaches the horizon region in finite proper time (A15b.1, A15b.4).

Released at rest at 2.9 r_s with λ = 2.99, just below the ISCO's 3, the particle falls: its proper time
to 1.1 r_s is finite and below the proper time to the horizon, while its coordinate time keeps growing
as the run approaches the horizon."""

from engine.tier15b_geodesics import plunge, radii

X0, LAM = 2.9, 2.99


def test_the_plunge_reaches_inside_1_1_r_s_in_finite_proper_time():
    """The run to 1.1 r_s takes a finite proper time, below the proper time to the horizon."""
    to_1_1 = plunge.plunge(X0, LAM, x_stop=1.1, h=1e-4)
    horizon, estimate = plunge.horizon_proper_time(X0, LAM)
    assert to_1_1["x"] <= 1.1
    assert 0.0 < to_1_1["sigma"] < horizon
    assert abs(estimate) < 1e-6  # Simpson's panels converge at this count (A15b.4)


def test_the_plunge_is_open_because_the_potential_rises_for_lambda_below_three():
    """V' > 0 at 2.9 for λ = 2.99: no barrier stands between the release and the horizon (A15b.1)."""
    assert radii.potential_slope(X0, LAM) > 0
    assert plunge.release(X0, LAM) == radii.effective_potential(X0, LAM)


def test_the_run_says_the_coordinate_time_diverges_toward_the_horizon():
    """The stop reason names the divergence, and the coordinate time at 1.01 exceeds the one at 1.1."""
    to_1_1 = plunge.plunge(X0, LAM, x_stop=1.1, h=1e-4)
    to_1_01 = plunge.plunge(X0, LAM, x_stop=1.01, h=1e-4)
    assert "diverged" in to_1_01["reason"]
    assert to_1_01["t"] > to_1_1["t"]
