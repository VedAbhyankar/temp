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


def test_a_place_reads_as_a_vector_of_quantities_in_the_field_dimension():
    from engine.tier0_kinematics_scalar.quantity import METRE_PER_SECOND
    from engine.tier1_vectors.vector import Vector
    from engine.tier13a_continuum import projection

    # The vortex at place (N/4, 0) has u = sin(pi/2) cos 0 = 1 and v = 0: the reading is a Vector
    # of two Quantities, and the field's dimension is carried to each of them.
    reading = projection.taylor_green(N, H).at(N // 4, 0)
    assert isinstance(reading, Vector)
    assert reading[0].value == 1.0 and abs(reading[1].value) < 1e-15
    physical = projection.VelocityField([[2.0] * 3] * 3, [[0.0] * 3] * 3, METRE_PER_SECOND)
    assert physical.at(0, 0)[0].dimension == METRE_PER_SECOND
