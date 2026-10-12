"""Tier 13a.2.2: the lid-driven cavity at Re = 100, a walled square driven by its top lid.

The periodic projection of 13a.2 cannot hold a wall: the lid moves at U = 1 along y = 1 and the
other three walls stand still, with no slip. The walled grid of 13a.2.2 uses a staggered (MAC)
arrangement, the pressure's Neumann condition at the walls, and no-slip by ghost cells.

The reference is Ghia, Ghia and Shin (1982), J. Comput. Phys. 48, 387-411, their Table I for Re = 100:
u along the vertical centreline x = 1/2 against y, with the minimum u = -0.21090 at y = 0.4531.
The minimum value is recorded from memory of Table I and is UNVERIFIED: the paper was not opened
(Crossref confirms the bibliographic record only). The tolerance is set before the run, from the
grid: first-order upwind adds the numerical viscosity U h / 2 = 1/48 (about 0.021) to the physical
1 / Re = 0.01, so the effective Reynolds number at N = 24 is about 33, not 100. The labelled
estimate of the minimum's error is therefore of order 25 %, and the test asserts that bound.
"""

GHIA_MIN_U = -0.21090  # Ghia, Ghia and Shin (1982), Table I, Re = 100, UNVERIFIED (table not opened)
GHIA_MIN_Y = 0.4531  # the same table's y of the minimum, UNVERIFIED
RELATIVE_TOLERANCE_U = 0.25  # labelled estimate: first-order upwind at 24 places per side (see above)
TOLERANCE_Y = 0.10  # the nearest cell centres are 1/24 apart; about two places of the labelled estimate
N = 24  # places per side, h = 1/24: the pure-Python run keeps under a minute
RE = 100.0
LID = 1.0  # m/s, the top wall's speed U, with the cavity side L = 1 m


def test_the_walled_cavity_centreline_minimum_agrees_with_ghia():
    from engine.tier13a_continuum import cavity

    state = cavity.run_to_steady(n=N, reynolds=RE, lid=LID)
    assert state.steady, "the steady criterion is not reached within the time limit (13a.2.2)"
    u_min, y_min = cavity.centreline_minimum(state)
    assert abs(u_min - GHIA_MIN_U) <= RELATIVE_TOLERANCE_U * abs(GHIA_MIN_U)
    assert abs(y_min - GHIA_MIN_Y) <= TOLERANCE_Y


def test_the_walls_pass_no_fluid_and_the_projection_leaves_the_divergence_below_1e6():
    from engine.tier13a_continuum import cavity

    state = cavity.run_to_steady(n=N, reynolds=RE, lid=LID, max_time=0.5)
    assert all(state.u[0][j] == 0.0 and state.u[N][j] == 0.0 for j in range(N))
    assert all(state.v[i][0] == 0.0 and state.v[i][N] == 0.0 for i in range(N))
    assert cavity.max_divergence(state) <= 1e-6  # 1/s: the Poisson residual's tolerance (13a.2.2)
