"""Tier 13a.0: a drop of dye spreading in water. The walkers cannot give its profile to one
percent; the grid can. Diffusion constant of fluorescein in water at 25 C: Culbertson,
Jacobson and Ramsey, Talanta 56, 365 (2002), doi 10.1016/s0039-9140(01)00602-6.

Derivation and the stability bound: docs/tier_notes/tier13a.md, "The dye that is not followed".
"""

import math
import random

import pytest

D = 4.25e-10  # m^2/s, fluorescein in water at 25 C (Culbertson et al. 2002)
T = 1000.0  # s, the drop released at a point at t = 0 and read at this time
WALKERS = 10**4


def _bin_probabilities(sigma, bins_per_sigma=4, reach=4):
    """Each bin's probability under the Gaussian of spread sigma, from the error function."""
    edges = [sigma * (k / bins_per_sigma - reach) for k in range(2 * reach * bins_per_sigma + 1)]
    cdf = [0.5 * (1.0 + math.erf(e / (sigma * math.sqrt(2.0)))) for e in edges]
    return [b - a for a, b in zip(cdf, cdf[1:])], edges


@pytest.mark.xfail(strict=True, reason="the walkers' profile is noisier than one percent: the trigger")
def test_the_walkers_cannot_give_the_profile_to_one_percent():
    # Each walker's place at T is Gaussian with variance 2 D T, exactly, since Brownian
    # increments are independent; the walkers are sampled at T in one draw each.
    sigma = math.sqrt(2.0 * D * T)
    rng = random.Random(1)
    positions = [rng.gauss(0.0, sigma) for _ in range(WALKERS)]
    probability, edges = _bin_probabilities(sigma)
    counts = [0] * len(probability)
    for x in positions:
        for k in range(len(probability)):
            if edges[k] <= x < edges[k + 1]:
                counts[k] += 1
                break
    peak = max(probability)
    errors = [
        abs(n / WALKERS - p) / p for n, p in zip(counts, probability) if p >= 0.1 * peak
    ]
    # A bin's count is binomial, so its relative noise is about 1 / sqrt(N p): near 3 % at the
    # profile's centre with 10^4 walkers, far from 1 %.
    assert max(errors) < 0.01


# The grid: a point release at 0 read at T, the grid begun at T0 from the closed form there, so
# the closed form at T is the exact answer the scheme must reproduce (A13a.0.2).
T0 = 20.0  # s
DX = 2e-5  # m: 20 um, forty-six times smaller than the profile's spread at T (0.92 mm)
DT = 0.4  # s: r = D dt / dx^2 = 0.425, below the explicit bound 1/2 (A13a.0.3)
PLACES = 601  # half-width 6 mm, 6.5 sigma at T: the unbounded line within rounding (A13a.0.1)


def _profile_at(scheme, places=PLACES, dx=DX, dt=DT, end=T):
    from engine.tier13a_continuum import diffusion

    x = diffusion.positions(places, dx)
    c0 = [diffusion.gaussian(xi, D, T0) for xi in x]
    c = diffusion.run(c0, D, dx, dt, round((end - T0) / dt), scheme)
    exact = [diffusion.gaussian(xi, D, end, mass=diffusion.mass(c0, dx)) for xi in x]
    return x, c, exact


@pytest.mark.parametrize("scheme", ["explicit", "crank_nicolson"])
def test_the_grid_profile_is_within_one_percent_of_the_closed_form(scheme):
    from engine.tier13a_continuum import diffusion

    x, c, exact = _profile_at(scheme)
    assert diffusion.peak_relative_error(c, exact) < 0.01
    sigma = math.sqrt(2.0 * D * T)
    assert max(abs(xi) for xi in x) > 6.0 * sigma  # the ends are far from the drop


def test_the_explicit_scheme_refuses_a_step_past_the_stability_bound():
    from engine.tier13a_continuum import diffusion

    bound = diffusion.largest_stable_time_step(D, DX)  # A13a.0.3: dt = dx^2 / (2 D)
    assert bound == pytest.approx(DX * DX / (2 * D), rel=1e-15)
    assert diffusion.diffusion_number(D, bound, DX) == pytest.approx(0.5, rel=1e-12)
    with pytest.raises(ValueError):
        diffusion.explicit_step([0.0, 1.0, 0.0], 0.5 + 1e-9)


def test_both_ends_conserve_the_dye():
    from engine.tier13a_continuum import diffusion

    x, c, exact = _profile_at("crank_nicolson", end=200.0)
    before = diffusion.mass([diffusion.gaussian(xi, D, T0) for xi in x], DX)
    after = diffusion.mass(c, DX)
    assert after == pytest.approx(before, rel=1e-12)


def test_crank_nicolson_stays_bounded_far_past_the_explicit_bound():
    from engine.tier13a_continuum import diffusion

    # r = 5 is ten times the explicit bound. Every mode's factor has modulus at most one, so the
    # run stays bounded and the dye is conserved (A13a.0.4). Stability is not positivity: above
    # r = 1 Crank-Nicolson has no maximum principle (a single spike goes to -0.40 at its centre
    # in one step at r = 5); this smooth-edged block stays within [0, 1].
    x = diffusion.positions(41, 1e-3)
    c0 = [1.0 if abs(xi) < 5e-3 else 0.0 for xi in x]
    c = diffusion.run(c0, 1.0, 1e-3, 5e-6, 50, "crank_nicolson")
    assert all(-1e-12 <= v <= 1.0 + 1e-12 for v in c)
    assert diffusion.mass(c, 1e-3) == pytest.approx(diffusion.mass(c0, 1e-3), rel=1e-12)


def test_halving_dx_cuts_the_truncation_error_by_four():
    from engine.tier13a_continuum import diffusion

    # At a fixed r the time step is tied to dx, so the order in dx is the scheme's spatial order:
    # second for both schemes (A13a.0.5). Measured at T = 100 s, where the run is cheap.
    errors = {}
    for scheme in ("explicit", "crank_nicolson"):
        coarse = _profile_at(scheme, places=191, dx=DX, dt=DT, end=100.0)
        fine = _profile_at(scheme, places=381, dx=DX / 2, dt=DT / 4, end=100.0)
        errors[scheme] = (
            diffusion.peak_relative_error(coarse[1], coarse[2]),
            diffusion.peak_relative_error(fine[1], fine[2]),
        )
        order = diffusion.observed_order(*errors[scheme])
        assert order == pytest.approx(2.0, abs=0.25), scheme


def test_the_closed_form_solves_the_diffusion_equation():
    from engine.tier13a_continuum import diffusion

    # A central difference in t against D times a central second difference in x, at a few places
    # and times: the residual is the truncation error of the two differences, far below 1 %
    # of either term (A13a.0.2).
    h_x = 1e-7  # m, a four-thousandth of the spread at the earliest time
    for x0, t0 in ((3e-4, 50.0), (-8e-4, 400.0), (0.0, 1000.0)):
        h_t = 1e-3 * t0
        dc_dt = (diffusion.gaussian(x0, D, t0 + h_t) - diffusion.gaussian(x0, D, t0 - h_t)) / (2 * h_t)
        f = lambda x: diffusion.gaussian(x, D, t0)  # noqa: E731
        d2c = (f(x0 + h_x) - 2 * f(x0) + f(x0 - h_x)) / (h_x * h_x)
        assert dc_dt == pytest.approx(D * d2c, rel=1e-5)
