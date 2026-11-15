"""Tier 13a's engine assumptions (13a.0 and 13a.1), the ones a field on a grid brings, in Tier 0's form.

Each states where it is enforced and where it is checked. The assumptions of Tiers 0 to 12
still hold where this tier's grid meets them.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier13a_continuum.diffusion"
_TESTS = "tests/test_tier13a_diffusion.py::"
_ADV = "engine.tier13a_continuum.advection"
_ADV_TESTS = "tests/test_tier13a_advection.py::"
_PROJ = "engine.tier13a_continuum.projection"
_PROJ_TESTS = "tests/test_tier13a_projection.py::"
_CAV = "engine.tier13a_continuum.cavity"
_CAV_TESTS = "tests/test_tier13a_cavity.py::"
_CHAN = "engine.tier13a_continuum.channel"  # Re-opening of Tier 13a, 2026-10-19: the channel's open ends (13a.3)
_CHAN_TESTS = "tests/test_tier13a_channel.py::"
_CYL = "engine.tier13a_continuum.cylinder"
_CYL_TESTS = "tests/test_tier13a_cylinder.py::"

ASSUMPTIONS = (
    Assumption(
        "A13a.0.1",
        "The dye is a field on a uniform grid, and its ends pass no dye",
        "The concentration c is a list of floats at places x_i = (i - (n - 1) / 2) dx, n of two "
        "or more and dx above zero. Each end's ghost place mirrors its neighbour, so no flux "
        "crosses an end, and the total sum c_i dx is conserved to rounding. No molecule is "
        "followed; the closed form is the unbounded line, so the grid's half-width must "
        "exceed six spreads at the time read.",
        [f"{_PKG}.positions", f"{_PKG}._neighbours", f"{_PKG}.mass"],
        [
            f"{_TESTS}test_both_ends_conserve_the_dye",
            f"{_TESTS}test_the_grid_profile_is_within_one_percent_of_the_closed_form",
        ],
    ),
    Assumption(
        "A13a.0.2",
        "Fick's law with a constant diffusivity gives the diffusion equation",
        "The flux is J = -D dc/dx with D constant and above zero, so dc/dt = D d2c/dx2; a point "
        "release of mass M at t = 0 has the Gaussian M exp(-x^2 / 4 D t) / sqrt(4 pi D t) for "
        "t above zero. The diffusion number r = D dt / dx^2 is the one dimensionless number of "
        "both schemes. A scene may bend the sign (A0.43; re-opening of Tier 13a, 2026-11-14): D of either sign and "
        "not zero, the explicit scheme alone, the backward heat equation dc/dt = -|D| d2c/dx2 whose mode k grows as "
        "exp(|D| k^2 t); the closed form stays refused for D below zero.",
        [
            f"{_PKG}.gaussian",
            f"{_PKG}.diffusion_number",
            f"{_PKG}.checked_diffusivity",
            f"{_PKG}.checked_signs",
            f"{_PKG}.run",
            "simulation.flow_bends",
            "simulation.grid_field.GridFieldMixin.add_field",
        ],
        [
            f"{_TESTS}test_the_closed_form_solves_the_diffusion_equation",
            f"{_TESTS}test_the_grid_profile_is_within_one_percent_of_the_closed_form",
            "tests/test_tier13a_universes.py::test_a_diffusivity_below_zero_is_refused_in_our_universe_and_blows_up_in_a_bent_one",
        ],
    ),
    Assumption(
        "A13a.0.3",
        "The explicit scheme is stable only for r at most one half",
        "The explicit (FTCS) step is taken only for 0 < r <= 1/2, that is dt <= dx^2 / (2 D); "
        "above it the amplification factor 1 - 4 r sin^2(k dx / 2) leaves [-1, 1] and the "
        "highest mode grows without bound, so the step is refused. Where A13a.0.2 is bent to either sign the bound reads "
        "|r| (the factor 1 + 4 |r| sin^2 is above one for every mode, and at most 3).",
        [f"{_PKG}.explicit_step", f"{_PKG}.largest_stable_time_step"],
        [f"{_TESTS}test_the_explicit_scheme_refuses_a_step_past_the_stability_bound"],
    ),
    Assumption(
        "A13a.0.4",
        "Crank-Nicolson is stable for every diffusion number",
        "The implicit half (I - r/2 L) is diagonally dominant for every r > 0: its pivots stay "
        "positive in Thomas's algorithm, and the amplification factor (1 - 2 r s)/(1 + 2 r s) "
        "has modulus at most one, so the step is taken at any r above zero and the run stays "
        "bounded for any data. Bounded is not positive: above r = 1 the scheme has no maximum "
        "principle, and a spike's centre goes negative.",
        [f"{_PKG}.crank_nicolson_step", f"{_PKG}._solve_tridiagonal"],
        [f"{_TESTS}test_crank_nicolson_stays_bounded_far_past_the_explicit_bound"],
    ),
    Assumption(
        "A13a.0.5",
        "The truncation error is second order in dx at a fixed diffusion number",
        "The explicit scheme's error is O(dt) + O(dx^2) and Crank-Nicolson's O(dt^2) + O(dx^2); "
        "at a fixed r, dt is tied to dx^2, so both are second order in dx. The error is "
        "measured as the largest difference from the closed form in units of the peak, and "
        "its order is log2 of the ratio at dx and dx / 2. Measured: 2.00 for each scheme at "
        "T = 100 s, and 9e-5 (explicit) and 6e-5 (Crank-Nicolson) of the peak at T = 1000 s.",
        [f"{_PKG}.peak_relative_error", f"{_PKG}.observed_order"],
        [
            f"{_TESTS}test_halving_dx_cuts_the_truncation_error_by_four",
            f"{_TESTS}test_the_grid_profile_is_within_one_percent_of_the_closed_form",
        ],
    ),
    Assumption(
        "A13a.1.1",
        "The current carries the dye by the upwind flux form, and the Courant number is at most one",
        "The dye is carried by a uniform current u by the first-order upwind flux form, the flux "
        "taken from the upstream place, so the sum c_i dx is conserved to rounding. The step is "
        "taken only for the Courant number C = |u| dt / dx at most one, to the slack "
        "CFL_TOLERANCE; above it the highest mode's factor |1 - 2C| exceeds one. The numerical "
        "diffusion u dx (1 - C) / 2 is a labelled estimate of the modified equation; no code "
        "checks it. The drift of the walkers in a stream is the same current, carried exactly.",
        [
            f"{_ADV}.upwind_step",
            f"{_ADV}.courant_number",
            f"{_ADV}.run",
        ],
        [
            f"{_ADV_TESTS}test_the_dye_carried_by_a_current_moves_its_centre_and_keeps_its_mass",
            f"{_ADV_TESTS}test_the_upwind_step_refuses_a_courant_number_above_one",
            f"{_ADV_TESTS}test_at_courant_one_the_upwind_step_is_an_exact_shift_by_one_place",
            f"{_ADV_TESTS}test_the_numerical_diffusion_is_the_labelled_estimate_u_dx_one_minus_c_over_two",
            "tests/test_tier13a_stream.py::test_the_stream_preset_is_registered_and_its_walkers_drift_with_the_current",
        ],
    ),
    Assumption(
        "A13a.1.2",
        "The grid of the current is periodic: the dye leaving one end enters the other",
        "The upwind step's last face wraps to the first place, so the dye leaving the downstream "
        "end enters the upstream one and the sum c_i dx is conserved across the seam. Unlike "
        "13a.0's no-flux ends (A13a.0.1), these ends are not walls: the profile must stay off the "
        "seam for the closed form to hold.",
        [f"{_ADV}.upwind_step"],
        ["tests/test_tier13a_stream.py::test_the_periodic_ends_carry_the_dye_across_the_seam_and_keep_it"],
    ),
    Assumption(
        "A13a.1.3",
        "Advection and diffusion are split: one step of each in turn, labelled first order",
        "A split step is one upwind advection step then one Crank-Nicolson diffusion step at the "
        "diffusion number of 13a.0. Lie splitting's error is (dt/2) [A, B] per unit time, which is zero "
        "for constant-coefficient advection and diffusion in the continuum; the error that remains "
        "is the sub-steps' own truncation, first order in dt from the upwind step (labelled "
        "estimate; no code checks it).",
        [f"{_ADV}.split_step"],
        ["tests/test_tier13a_stream.py::test_the_split_step_is_one_advection_step_then_one_diffusion_step"],
    ),
    Assumption(
        "A13a.2.1",
        "The velocity is incompressible, periodic and of constant density, and the projection removes its divergence",
        "The velocity is a pair of grids on a periodic square of n >= 3 places per side and spacing h, with "
        "density one. The projection solves laplacian p = div u* by Gauss-Seidel sweeps and subtracts grad p with "
        "the same central differences, so laplacian is div grad exactly and the divergence left is the residual, "
        "at most 1e-12 per second. The solver refuses to return unless the residual reaches the tolerance within "
        "MAX_SWEEPS sweeps. The self-advection is the upwind step of A13a.1.1, checked there; its divergence is "
        "not zero before the projection, which is the trigger. A scene may bend the projection off (A0.43; re-opening of "
        "Tier 13a, 2026-11-14): the periodic vortex is then carried by its own velocity alone and its divergence is "
        "what the upwind step leaves; the walled flows refuse the bend.",
        [
            f"{_PROJ}.divergence",
            f"{_PROJ}.gradient",
            f"{_PROJ}.laplacian",
            f"{_PROJ}.solve_poisson",
            f"{_PROJ}.project",
            f"{_PROJ}.advect_self",
            f"{_PROJ}.VelocityField.at",
            "simulation.flow_bends",
            "simulation.flow_grid.FlowField._tick",
        ],
        [
            f"{_PROJ_TESTS}test_the_self_advected_vortex_gains_a_divergence_without_pressure",
            f"{_PROJ_TESTS}test_the_projected_vortex_keeps_its_divergence_below_1e10_after_a_step",
            f"{_PROJ_TESTS}test_a_place_reads_as_a_vector_of_quantities_in_the_field_dimension",
            "tests/test_tier13a_universes.py::test_a_vortex_without_the_projection_keeps_the_divergence_the_step_leaves",
        ],
    ),
    Assumption(
        "A13a.2.2",
        "The walled cavity: a staggered grid, no slip by ghost cells, and the pressure's Neumann condition at each wall",
        "The lid-driven cavity of unit side L and lid speed U = 1 is a MAC grid of N by N cells, h = L/N: u on "
        "the vertical faces, v on the horizontal, pressure at the centres. Each wall's normal velocity is zero on "
        "its face, so no fluid crosses a wall, and the faces it cuts are never corrected. No slip is by ghost "
        "rows and columns: the tangential ghost is the negative of its neighbour at a fixed wall and "
        "2U minus the neighbour at the lid. The pressure solve is SOR on the cell-centred five-point Laplacian "
        "with the mirrored ghost (the Neumann condition), whose right side is div u* / dt, so the divergence and "
        "the Poisson operator share one stencil. The residual tolerance is 1e-6 per second; the steady criterion is "
        "a largest face-velocity rate of change at or below 1e-3 per second. Re = U L / nu. Upwind advection adds "
        "the numerical viscosity |u| h / 2, at most U h / 2 (labelled estimate, first order), so one grid's minimum "
        "carries an error of order h. The comparison with Ghia, Ghia and Shin (1982) is the Richardson limit of "
        "three grids (N = 16, 24, 32), its observed order checked near one, its error estimated by the spread "
        "between the limits at the observed order and at order one. "
        "The Ghia minimum is UNVERIFIED (from memory of Table I, the paper not opened). The periodic path of 13a.2.1 "
        "is unchanged. Each step is refused past the explicit bound 1 / (2 |u|max / h + 4 |nu| / h^2), |u|max the "
        "fastest face or the lid, whichever is faster: the step set at the call from the lid's speed holds only while "
        "no face outruns the lid.",
        [
            f"{_CAV}.run_to_steady",
            f"{_CAV}.step",
            f"{_CAV}._ghost_u",
            f"{_CAV}._ghost_v",
            f"{_CAV}._poisson",
            f"{_CAV}._neighbour_sum",
            f"{_CAV}.centreline_minimum",
            f"{_CAV}.max_divergence",
            f"{_CAV}.centreline_value",
            f"{_CAV}.richardson",
            f"{_CAV}.checked_reynolds",
            f"{_CAV}.checked_signs",
            "simulation.flow_bends",
        ],
        [
            f"{_CAV_TESTS}test_the_cavity_minimum_extrapolated_from_three_grids_agrees_with_ghia",
            f"{_CAV_TESTS}test_richardson_recovers_the_order_and_limit_of_an_exact_power_law",
            f"{_CAV_TESTS}test_the_walls_pass_no_fluid_and_the_projection_leaves_the_divergence_below_1e6",
            "tests/test_tier13a_universes.py::test_a_reynolds_number_below_zero_is_refused_in_our_universe_and_grows_in_a_bent_one",
        ],
    ),
    Assumption(
        "A13a.3.1",
        "The channel has an inflow at x = 0 and an outflow at x = L, and its walls pass no fluid",
        "Re-opening of Tier 13a (2026-10-19): the walled grid of A13a.2.2 with its two ends open. The inflow's "
        "normal velocity is the prescribed steady profile of A13a.3.3 and is not corrected. The outflow's pressure is "
        "fixed at zero on its face (phi = 0 beyond the last column, the Dirichlet ghost -phi of its cell); its "
        "normal velocity is the predicted last column, corrected by the gradient over half a place from the last cell's centre to the face (A13a.5.1). The walls y = 0 and y = H "
        "keep A13a.2.2's no slip and zero normal velocity. The pressure solve is SOR, refused unless its residual "
        "reaches 1e-6 per second within MAX_SWEEPS sweeps. The steady criterion is a largest face-velocity rate of "
        "change at or below 1e-5 m/s^2. The flux in at the inflow and out at the outflow agree, since the steady "
        "state is x-independent; the test states it to 1e-3.",
        [
            f"{_CHAN}.step",
            f"{_CHAN}._correct",
            f"{_CHAN}._poisson",
            f"{_CHAN}._neighbours",
            f"{_CHAN}.run_to_steady",
            f"{_CHAN}.flow_rate",
        ],
        [
            f"{_CHAN_TESTS}test_the_channel_reaches_steady_with_an_inflow_and_an_outflow",
            f"{_CHAN_TESTS}test_the_flux_in_at_the_inflow_equals_the_flux_out_at_the_outflow",
        ],
    ),
    Assumption(
        "A13a.3.2",
        "The body force G drives the flow as the pressure gradient's per-unit-mass equivalent",
        "The predictor adds G to u* in x for every interior and outflow face, so the fluid is driven by the same "
        "acceleration a pressure drop G L per unit density gives (-dp/dx = G rho, rho = 1). The pressure is the "
        "projection's; it is not the drive: with the walls at rest and the inflow at the steady profile, the pressure is zero in the steady state, "
        "and the body force alone balances the viscous stress. The steady centre speed G H^2 / (8 nu) is the check.",
        [f"{_CHAN}.start", f"{_CHAN}.centre_speed", f"{_CHAN}._predict"],
        [f"{_CHAN_TESTS}test_the_steady_profile_at_mid_channel_and_at_the_outflow_is_the_discrete_parabola"],
    ),
    Assumption(
        "A13a.3.3",
        "The steady profile of the one-dimensional scheme is a discrete parabola, second order from the continuum one",
        "The steady state of the channel is x-independent, so it is the one-dimensional scheme's solution: "
        "nu (u_{j+1} - 2 u_j + u_{j-1}) / h^2 + G = 0 in the interior, with the wall ghosts u_{-1} = -u_0 and "
        "u_ny = -u_{ny-1}, solved exactly by Thomas's algorithm. Its largest deviation from the continuum parabola "
        "G y (H - y) / (2 nu) is (h/H)^2 of the centre speed, a uniform offset G h^2 / (8 nu) at every row (the wall ghost's error), and its flux excess is 2 (h/H)^2 "
        "(closed form, checked to 1e-12 at 4 to 64 places). The continuum parabola is not the grid's answer; the "
        "difference is the labelled model error of the walled scheme, second order in h.",
        [f"{_CHAN}.steady_profile", f"{_CHAN}._thomas", f"{_CHAN}.continuum_parabola", f"{_CHAN}.cell_centres"],
        [
            f"{_CHAN_TESTS}test_the_steady_profile_at_mid_channel_and_at_the_outflow_is_the_discrete_parabola",
            f"{_CHAN_TESTS}test_the_discrete_parabola_is_second_order_from_the_continuum_parabola",
        ],
    ),
    Assumption(
        "A13a.3.4",
        "The explicit steps are bounded by the diffusion number and the advection number, with a safety factor",
        "A step is refused above h^2 / (4 nu) (the explicit diffusion bound, in the step's own check, on its line), and "
        "stable_time_step takes SAFETY = 1/2 of the smaller of that and h / U_ref, U_ref the centre speed. The "
        "advection bound is the labelled estimate of the upwind step's stability; no code checks the advective "
        "bound inside a step, only the diffusion one.",
        [f"{_CHAN}.step", f"{_CHAN}.stable_time_step"],
        [f"{_CHAN_TESTS}test_the_step_refuses_a_time_step_past_the_explicit_diffusion_bound"],
    ),
    Assumption(
        "A13a.4.1",
        "The strong blast: a point release whose shock is far stronger than the gas's pressure",
        "A release of energy E at a point of a gas of uniform density rho, the gas ahead of the "
        "shock at rest and its pressure negligible beside the pressure behind it, gives a shock "
        "of radius R = xi (E t^2 / rho)^(1/(d+2)) in d axes (Taylor 1950; Sedov 1946, 1959). The "
        "exponent is exact for the self-similar blast; xi depends on the ratio of heats and is "
        "read from a run or a table, labelled. The law ends as the shock weakens to sound.",
        ["engine.tier13a_continuum.blast.exponent", "engine.tier13a_continuum.blast.scale"],
        ["tests/test_tier13a_blast.py::test_the_strong_blasts_exponent_is_two_over_d_plus_two",
         "tests/test_tier13a_blast.py::test_the_scale_has_the_units_of_a_length_and_grows_as_the_exponent_says"],  # fmt: skip
    ),
    Assumption(
        "A13a.5.1",
        "A solid cylinder is a staircase of masked cells, with no slip at its surface by ghost cells",
        "The body is the set of cells whose centre lies inside the disc of diameter D (solid_mask); a face touching a solid "
        "cell is blocked, its normal velocity zero, and the pressure solve takes the Neumann condition across it. A tangential "
        "neighbour across a solid or wall boundary takes the ghost -u, so the velocity there is zero half a place away. The "
        "staircase's diameter error 2 sqrt(A / pi) / D - 1 is computed (staircase_diameter_error) and carried as a labelled "
        "estimate of the body's geometry, first order in h. The steady criterion is a largest face-velocity rate of at most "
        "1e-4 m/s^2 at G = 1 m/s^2. A body that reaches the inflow, the outflow or a wall is refused.",
        [
            f"{_CYL}.solid_mask",
            f"{_CYL}.staircase_diameter_error",
            f"{_CYL}._faces",
            f"{_CYL}._u_wall",
            f"{_CYL}._v_wall",
            f"{_CYL}.start",
            f"{_CYL}.run_to_steady",
        ],
        [
            f"{_CYL_TESTS}test_a_body_is_a_mask_of_solid_cells_whose_area_is_the_disc_to_one_cell_row",
            f"{_CYL_TESTS}test_a_channel_with_no_body_has_no_drag_by_the_momentum_balance",
            f"{_CYL_TESTS}test_a_body_touching_a_wall_or_an_end_is_refused",
        ],
    ),
    Assumption(
        "A13a.5.2",
        "The drag is the momentum balance on a control box around the cylinder, with C_D = F / (1/2 U^2 D)",
        "The force the fluid exerts on the body, per unit density, is the body force on the fluid in the box of columns ia to "
        "ib, less the momentum flux and the normal stress through its two planes and the shear through its two walls (the "
        "surface of the body is not used: the staircase is coarse there). It is exact for the discrete steady state up to the "
        "steady criterion's rate times the box's area, and it does not depend on the planes' places to the tested digit "
        "(at four places per diameter and blockage 1/4, the two plane pairs agree to 0.7 to 0.9 per cent at Re 0.5 and 1). The coefficient "
        "C_D = F / (1/2 U^2 D) per unit length takes U = G H^2 / (12 nu), the undisturbed channel's mean speed, which is "
        "the free-stream speed of Lamb's formula only in the limit of a wide channel: the walls' blockage D / H is the model "
        "error of the comparison, and no code corrects it.",
        [
            f"{_CYL}.drag",
            f"{_CYL}.drag_coefficient",
            f"{_CYL}.undisturbed_mean_speed",
            f"{_CYL}.reynolds",
        ],
        [
            f"{_CYL_TESTS}test_a_channel_with_no_body_has_no_drag_by_the_momentum_balance",
            f"{_CYL_TESTS}test_the_drag_coefficient_is_the_drag_over_half_rho_U_squared_D",
        ],
    ),
    Assumption(
        "A13a.5.3",
        "Lamb's formula gives the drag of a cylinder in an unbounded flow at low Reynolds number, with gamma computed",
        "C_D = 8 pi / (Re (1/2 - gamma - ln(Re / 8))), Re = U D / nu, is the leading-order drag per unit length of a cylinder "
        "in an unbounded uniform flow, from the logarithmic stream function that Stokes's paradox forces (no Stokes law exists "
        "in two dimensions, Lamb 1932; the paradox's statement is read from Wikipedia's Stokes's paradox, which cites Lamb 1945, "
        "pp. 602 to 604). gamma is Euler's constant from the Euler-Maclaurin expansion of H_n at n = 1000, error below 1e-14. The formula is the "
        "leading term in epsilon = 1 / (1/2 - gamma - ln(Re / 8)), which is 2.55 at Re 5, above one: there the formula is outside "
        "its range (epsilon passes one at Re 2.72). The formula "
        "is positive only below 8 exp(1/2 - gamma), about 7.4, and lamb_coefficient refuses above it. Its omitted order is not "
        "stated here: the next term of its expansion is to read (Proudman and Pearson 1957), and the comparison carries the "
        "walls' blockage instead.",
        [
            f"{_CYL}.euler_gamma",
            f"{_CYL}.lamb_coefficient",
            f"{_CYL}.lamb_limit",
            f"{_CYL}.lamb_parameter",
        ],
        [
            f"{_CYL_TESTS}test_euler_gamma_is_computed_to_the_error_its_series_states",
            f"{_CYL_TESTS}test_lambs_coefficient_at_low_re_follows_its_formula_and_carries_its_order",
            f"{_CYL_TESTS}test_lambs_parameter_passes_one_between_re_2_and_re_5",
        ],
    ),
    Assumption(
        "A13a.5.4",
        "A step past the cylinder is refused above the explicit diffusion bound h^2 / (4 nu)",
        "The body's step is the channel's projection (13a.3, A13a.3.4) with the masked faces. It is refused above h^2 / (4 nu), "
        "in step's own check on its line; the advection bound is kept by the safety factor of stable_time_step, as in 13a.3.",
        [f"{_CYL}.step", f"{_CYL}._predict", f"{_CYL}._correct", f"{_CYL}._poisson"],
        [f"{_CYL_TESTS}test_the_step_refuses_a_dt_above_the_diffusion_bound"],
    ),
    Assumption(
        "A13a.5.5",
        "The pressure solve on the masked cells is conjugate gradient, to the residual tolerance",
        "The projection's Poisson equation on the fluid cells, with the Neumann condition across the body and walls and the "
        "Dirichlet condition at the outflow, is symmetric and positive definite; it is solved by conjugate gradient, warm-started "
        "from the previous phi, and returned only when the largest residual is at or below 1e-6 per second. Successive "
        "over-relaxation with a fixed omega (13a.3) did not reach that tolerance at eight places per diameter within 5000 sweeps: "
        "its rate falls as 1 - O(1/N^2), so its sweeps grow with the square of the grid's side. The iteration limit is 5000.",
        [f"{_CYL}._solve_cg", f"{_CYL}._poisson"],
        [f"{_CYL_TESTS}test_the_pressure_solve_at_eight_places_per_diameter_reaches_its_tolerance"],
    ),
    Assumption(
        "A13a.5.6",
        "The grid limit of the body's drag: Richardson's estimate from two grids, the order assumed",
        "The drag at two grid spacings in the ratio 2 gives its limit as h -> 0 by Richardson's formula (richardson_limit) "
        "for an error of order p, with the error estimate |f_fine - f_coarse| / (2^p - 1). The order of the drag cannot be "
        "measured from two grids: a third is needed, and the sixteen-place grid was not run. The order used is labelled: the "
        "staircase's geometric error, measured from the masked area at 16 to 64 places per diameter, falls about as N^-1.5 with "
        "irregular steps (the worst of four centre offsets), so p = 1 and p = 2 are both shown beside the limit. The passage "
        "from the staircase body to the disc is a discrete-to-continuous step (discrete_to_continuous.md, section 1): its "
        "criterion is the cell centre inside the disc, its error the staircase_diameter_error, and its limit this estimate.",
        [f"{_CYL}.richardson_limit"],
        [f"{_CYL_TESTS}test_richardson_recovers_the_limit_of_an_exact_first_order_error"],
    ),
    Assumption(
        "A13a.5.7",
        "The blockage's extrapolation to zero is a polynomial through the sweep's points: a labelled illustration that tests nothing",
        "The walls' effect on the drag is taken as a polynomial in the blockage D / H through the sweep's points "
        "(extrapolate_to_zero), evaluated at D / H = 0. Its form is a labelled choice; no wall theory of the "
        "channel was derived or read for this slice (Faxen's correction for a cylinder between plates is to read). At the blockages that "
        "run in minutes the walls dominate, so the value at zero is an illustration of the trend, and it carries no sigma "
        "verdict against Lamb's formula: its error is not a measured one, and this slice does not test Lamb's formula.",
        [f"{_CYL}.extrapolate_to_zero"],
        [f"{_CYL_TESTS}test_the_extrapolation_to_zero_is_exact_for_a_quadratic_through_three_blockages"],
    ),
)

TIER = 13  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
