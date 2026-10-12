"""Tier 13a.2: the pressure projection. A velocity field carries itself: each component is advected
by the velocity with the upwind step of 13a.1, component by component. On the periodic grid the
Taylor-Green vortex, u = sin x cos y and v = -cos x sin y, has zero discrete divergence, and one
such step gives it a divergence that grows from zero. The projection removes it.

The trigger is a velocity field advected by itself without pressure: its divergence is not zero
after the step (the test below measures how far). The pressure projection of 13a.2 must keep the
divergence below 1e-10 after the same step.
"""

import math

N = 32  # places per side, as in the grid of the sub-tier (pure Python keeps it small)
L = 2.0 * math.pi  # m: the periodic box [0, 2 pi]^2, in the units of the vortex
H = L / N  # m: the spacing of the places, the same in both directions
DT = 0.5 * H  # s: a Courant number of one half at the vortex's peak speed of one (A13a.1.1)


def test_the_self_advected_vortex_gains_a_divergence_without_pressure():
    from engine.tier13a_continuum import projection

    # The vortex is divergence-free on the grid at the start, to rounding; one upwind step of each
    # component by the velocity makes its divergence grow to 0.19 per second on this grid (measured).
    u = projection.taylor_green(N, H)
    assert projection.max_divergence(u, H) < 1e-12
    advected = projection.advect_self(u, H, DT)
    assert projection.max_divergence(advected, H) > 1e-6


def test_the_projected_vortex_keeps_its_divergence_below_1e10_after_a_step():
    from engine.tier13a_continuum import projection

    # The projection solves the Poisson equation laplacian p = div u* on the periodic grid and
    # subtracts grad p; the divergence left is the solver's residual, held to 1e-12 per second.
    u = projection.taylor_green(N, H)
    stepped = projection.project(projection.advect_self(u, H, DT), H)
    assert projection.max_divergence(stepped, H) < 1e-10
