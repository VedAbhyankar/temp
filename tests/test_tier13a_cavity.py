"""Tier 13a.2.2: the lid-driven cavity at Re = 100, a walled square driven by its top lid.

The periodic projection of 13a.2 cannot hold a wall: the lid moves at U = 1 along y = 1 and the
other three walls stand still, with no slip. The walled grid of 13a.2.2 uses a staggered (MAC)
arrangement, the pressure's Neumann condition at the walls, and no-slip by ghost cells.

The reference is Ghia, Ghia and Shin (1982), J. Comput. Phys. 48, 387-411, their Table I for Re = 100:
u along the vertical centreline x = 1/2 against y, with the least tabulated u = -0.21090 at y = 0.4531.
That value is recorded from memory of Table I and is UNVERIFIED: the paper was not opened (Crossref
confirms the bibliographic record only), and the comparison below rests on it.

One grid's minimum is no statement of agreement: first-order upwinding leaves an error of order h, 9 %
of the minimum at N = 32. The test runs N = 16, 24 and 32, and Richardson's extrapolation gives the
observed order p and the limit h -> 0. The labelled error estimate of the limit is the spread between
the limit at the observed order and the limit at the scheme's order one from N = 24 and 32. The limit
must agree with Ghia's value within three times that estimate (docs/guides/data.md, the 3 sigma rule, the
estimate standing in for a standard uncertainty). Measured: p = 0.872, limit -0.21369, at order one
-0.21066, estimate 0.0030, the gap to Ghia 0.0028. The run takes about 46 s in pure Python.
"""

from simulation.datasets import cavity_ghia

GHIA_MIN_U = cavity_ghia.least_u()  # Ghia, Ghia and Shin (1982), Table I, Re = 100, UNVERIFIED: the dataset record
GHIA_MIN_Y = cavity_ghia.least_u_place()  # the same table's y of that value, UNVERIFIED
TOLERANCE_Y = 0.10  # labelled estimate: Ghia's table places near the minimum are about 0.05 to 0.17 apart
SIDES = (16, 24, 32)  # places per side of the three grids, h = 1/16, 1/24, 1/32
ORDER_RANGE = (0.5, 1.5)  # labelled estimate: first-order upwind, so the observed order is near one
SIGMAS = 3.0  # docs/guides/data.md: agreement within three standard uncertainties
N = 24  # places per side of the divergence test
RE = 100.0
LID = 1.0  # m/s, the top wall's speed U, with the cavity side L = 1 m


def test_the_cavity_minimum_extrapolated_from_three_grids_agrees_with_ghia():
    from engine.tier13a_continuum import cavity

    minima = []
    for n in SIDES:
        state = cavity.run_to_steady(n=n, reynolds=RE, lid=LID)
        assert state.steady, f"the steady criterion is not reached within the time limit at N = {n} (13a.2.2)"
        u_min, y_min = cavity.centreline_minimum(state)
        assert abs(y_min - GHIA_MIN_Y) <= TOLERANCE_Y
        minima.append(u_min)
    order, limit = cavity.richardson(SIDES, minima)
    assert ORDER_RANGE[0] <= order <= ORDER_RANGE[1]
    h2, h3 = 1.0 / SIDES[1], 1.0 / SIDES[2]
    limit_first_order = minima[2] - (minima[1] - minima[2]) * h3 / (h2 - h3)
    estimate = abs(limit - limit_first_order)
    assert abs(limit - GHIA_MIN_U) <= SIGMAS * estimate


def test_the_walls_pass_no_fluid_and_the_projection_leaves_the_divergence_below_1e6():
    from engine.tier13a_continuum import cavity

    state = cavity.run_to_steady(n=N, reynolds=RE, lid=LID, max_time=0.5)
    assert all(state.u[0][j] == 0.0 and state.u[N][j] == 0.0 for j in range(N))
    assert all(state.v[i][0] == 0.0 and state.v[i][N] == 0.0 for i in range(N))
    assert cavity.max_divergence(state) <= 1e-6  # 1/s: the Poisson residual's tolerance (13a.2.2)


def test_richardson_recovers_the_order_and_limit_of_an_exact_power_law():
    from engine.tier13a_continuum import cavity

    # f = -0.2 + 0.4 h^0.9 on N = 16, 24 and 32: the order and the limit come back to rounding.
    values = [-0.2 + 0.4 * (1.0 / n) ** 0.9 for n in SIDES]
    order, limit = cavity.richardson(SIDES, values)
    assert abs(order - 0.9) < 1e-9 and abs(limit + 0.2) < 1e-9
