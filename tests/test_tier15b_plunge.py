"""The plunge from just inside the ISCO reaches the horizon region in finite proper time (A15b.1, A15b.4).

Released at rest at 2.9 r_s with λ = 2.99, just below the ISCO's 3, the particle falls: its proper time
to 1.1 r_s is finite and below the proper time to the horizon, while its coordinate time keeps growing
as the run approaches the horizon."""

from physics.relativity.general import plunge, radii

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


def test_the_angle_swept_matches_the_quadrature_of_root_lambda_over_x_squared():
    """dφ/dσ = √λ/x², since L = √λ c r_s: the run's angle to 1.1 r_s agrees with ∫ √λ dx/(x²√(Ê² − V))
    by Simpson's rule after x = x0 − s² (A15b.1)."""
    import math

    to_1_1 = plunge.plunge(X0, LAM, x_stop=1.1, h=1e-4)
    e2, s_max, n = radii.effective_potential(X0, LAM), math.sqrt(X0 - 1.1), 4000

    def f(s):
        if s == 0.0:
            return 2.0 / math.sqrt(radii.potential_slope(X0, LAM)) * math.sqrt(LAM) / X0 ** 2
        x = X0 - s * s
        return 2.0 * s / math.sqrt(e2 - radii.effective_potential(x, LAM)) * math.sqrt(LAM) / x ** 2

    hh = s_max / n
    phi = (f(0.0) + f(s_max) + sum((4 if i % 2 else 2) * f(i * hh) for i in range(1, n))) * hh / 3
    assert abs(to_1_1["phi"] - phi) < 1e-6
