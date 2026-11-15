"""The plunge of a particle released at rest inside the orbit that the ISCO would hold (A15b.1, A15b.4).

Released at rest at x0 (in r_s) with λ = L²/(c² r_s²), the particle has Ê² = V(x0). In the time
σ = c τ / r_s, its radius obeys (dx/dσ)² = Ê² − V(x) with V of radii.py, so

    d²x/dσ² = −V'(x)/2,    dt̂/dσ = Ê/(1 − 1/x),    dφ/dσ = √λ/x²,    t̂ = c t / r_s,

since dφ/dτ = L/r² and L = √λ c r_s.

Each is integrated by classical Runge–Kutta of order 4 in σ (A15b.4). The proper time from x0 to the
horizon is exact up to quadrature: τ_h = ∫_1^{x0} dx/√(Ê² − V(x)), by Simpson's rule after the
substitution x = x0 − s², which removes the square-root endpoint at x0 (A15b.4).

The coordinate time t̂ diverges at the horizon: dt̂/dσ = Ê/(1 − 1/x) grows as x → 1. The run stops at
a chosen x_stop above the horizon and records that in its stop reason.
"""

TIER = (15, "b")  # the tier that introduced this module

import math

from physics.relativity.general import radii


def _accel(x, lam):
    """d²x/dσ² = −V'(x)/2 at λ, the plunge's radial acceleration in σ = cτ/r_s."""
    return -0.5 * radii.potential_slope(x, lam)


def release(x0, lam):
    """Ê² = V(x0): a particle released at rest at x0 with angular momentum λ (A15b.1).

    The fall is open when V is rising at x0, as it is for λ < 3 (radii.py)."""
    if x0 <= 1.0 or lam <= 0.0:
        raise ValueError("a release is outside the horizon with a positive angular momentum (A15b.1)")
    return radii.effective_potential(x0, lam)


def plunge(x0, lam, x_stop=1.01, h=1e-5, max_steps=10_000_000):
    """Integrate the plunge from rest at x0 until x ≤ x_stop, in σ, by RK4 (A15b.4).

    Returns a dict: sigma (proper time, c τ / r_s, to x_stop), t (coordinate time, c t / r_s), phi
    (radians swept), turns (phi / 2π), x (the radius reached), and reason (why the run stopped).
    """
    if not 1.0 < x_stop < x0:
        raise ValueError("the run stops between the horizon and the release (A15b.4)")
    e_hat = math.sqrt(release(x0, lam))
    root_lam = math.sqrt(lam)  # L/(c r_s)
    x, v, t, phi, sigma = x0, 0.0, 0.0, 0.0, 0.0

    def rhs(state):
        xs, vs, ts, ps = state
        return (vs, _accel(xs, lam), e_hat / (1.0 - 1.0 / xs), root_lam / (xs * xs))  # dφ/dσ = √λ/x² (A15b.1)

    state = (x, v, t, phi)
    for _ in range(max_steps):
        k1 = rhs(state)
        s2 = tuple(a + 0.5 * h * b for a, b in zip(state, k1))
        k2 = rhs(s2)
        s3 = tuple(a + 0.5 * h * b for a, b in zip(state, k2))
        k3 = rhs(s3)
        s4 = tuple(a + h * b for a, b in zip(state, k3))
        k4 = rhs(s4)
        new = tuple(a + (h / 6.0) * (b1 + 2 * b2 + 2 * b3 + b4)
                    for a, b1, b2, b3, b4 in zip(state, k1, k2, k3, k4))  # fmt: skip
        sigma += h
        if new[0] <= x_stop:
            # stop: linear interpolation of the crossing between the last two states (error O(h^2))
            frac = (state[0] - x_stop) / (state[0] - new[0])
            cross = tuple(a + frac * (b - a) for a, b in zip(state, new))
            return {
                "sigma": sigma - h + frac * h,
                "t": cross[2],
                "phi": cross[3],
                "turns": cross[3] / (2.0 * math.pi),
                "x": cross[0],
                "reason": (
                    f"reached x = {x_stop} r_s, above the horizon: the coordinate time has "
                    "diverged toward it (dt/dσ = Ê/(1 − 1/x)), while the proper time stays finite"
                ),
            }
        state = new
    raise RuntimeError("the plunge did not reach x_stop within max_steps (A15b.4)")


def horizon_proper_time(x0, lam, panels=2000):
    """τ_h = ∫_1^{x0} dx/√(Ê² − V(x)) in σ = cτ/r_s, from x0 to the horizon x = 1 (A15b.4).

    Substitution x = x0 − s² removes the square-root endpoint at x0; Simpson's rule on `panels`
    panels (even) integrates the rest. Returns (τ_h, the difference from half the panels, as an estimate)."""
    if panels % 2:
        raise ValueError("Simpson's rule takes an even count of panels (A15b.4)")
    e_hat2 = radii.effective_potential(x0, lam)
    s_max = math.sqrt(x0 - 1.0)

    def f(s):
        x = x0 - s * s
        gap = e_hat2 - radii.effective_potential(x, lam)
        if s == 0.0:
            slope = radii.potential_slope(x0, lam)  # V'(x0) > 0 for λ < 3: the limit of 2s/√gap
            return 2.0 / math.sqrt(slope)
        return 2.0 * s / math.sqrt(gap)

    def simpson(n):
        hh = s_max / n
        total = f(0.0) + f(s_max)
        for i in range(1, n):
            total += (4.0 if i % 2 else 2.0) * f(i * hh)
        return total * hh / 3.0

    fine = simpson(panels)
    coarse = simpson(panels // 2)
    return fine, (fine - coarse) / 15.0
