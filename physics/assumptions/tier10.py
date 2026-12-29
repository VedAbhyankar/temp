"""Tier 10's engine assumptions, the ones analytical mechanics brings, in Tier 0's form.

The ids follow the plan's register (docs/project/plans/archive/tier10.md, "Assumptions to register"). A10.17
onward are the simulation's.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.analytical"
_LAG = "tests/test_tier10_lagrangian.py::"
_HAM = "tests/test_tier10_hamiltonian.py::"
_IMP = "tests/test_tier10_implicit.py::"
_OWN = "tests/test_tier10_assumptions.py::"
_DEN = "tests/test_tier10_density.py::"
_EQN = "tests/test_tier10_equation.py::"
_EUC = "tests/test_tier10_euclidean.py::"
_VAR = "tests/test_tier10_variables.py::"
_GAU = "tests/test_tier10_gauge.py::"

ASSUMPTIONS = (
    Assumption(
        "A10.1",
        "A system is its coordinates and L = T - U",
        "A system is given by generalized coordinates, each with its dimension, by the places "
        "of its masses or its kinetic energy written by hand, and by L = T - U; the what-if "
        "L = T + U is flagged by the system's sign.",
        [
            f"{_PKG}.lagrangian.LagrangianSystem.__init__",
            f"{_PKG}.lagrangian.LagrangianSystem.what_if",
        ],
        [f"{_OWN}test_a_system_with_no_kinetic_energy_or_a_sign_other_than_one_is_refused"],
    ),
    Assumption(
        "A10.2",
        "The Euler-Lagrange equations by nested dual numbers",
        "Every derivative of L, of the places and of U is taken by nested dual numbers: the "
        "chain rule applied exactly, with no step to choose, each derivative within its range.",
        [f"{_PKG}.lagrangian.LagrangianSystem.accelerations",
         f"{_PKG}.lagrangian.LagrangianSystem._lagrangian_equations"],  # fmt: skip
        [f"{_LAG}test_lagranges_identities_and_the_full_lagrangian_give_one_acceleration"],
    ),
    Assumption(
        "A10.3",
        "The mass matrix is surely positive definite",
        "The mass matrix is factored as L D L^T with each pivot a range; a pivot whose range "
        "reaches zero refuses the state, as at a cycloid's cusp.",
        ["mathematics.linalg.linear.cholesky"],
        [f"{_OWN}test_a_bead_at_the_cycloids_cusp_has_no_mass_to_move_and_is_refused"],
    ),
    Assumption(
        "A10.4",
        "L is quadratic in the velocities; constraints are holonomic",
        "L is 1/2 q_dot^T M q_dot + b . q_dot + L0, by construction from places; constraints "
        "are absorbed in the coordinates, fixed or given functions of time.",
        [f"{_PKG}.lagrangian.LagrangianSystem.mass_and_offset",
         f"{_PKG}.hamiltonian.HamiltonianSystem.velocities"],  # fmt: skip
        [f"{_HAM}test_the_hamiltonian_is_the_legendre_transform_and_t_plus_u_on_fixed_places"],
    ),
    Assumption(
        "A10.5",
        "H is the Legendre transform of L",
        "H = p . q_dot - L at q_dot = M^-1 (p - b); it is T + U where the places do not depend "
        "on t, Jacobi's integral in turning coordinates, and kept where L has no t.",
        [f"{_PKG}.lagrangian.LagrangianSystem.hamiltonian",
         f"{_PKG}.hamiltonian.HamiltonianSystem.hamiltonian"],  # fmt: skip
        [f"{_HAM}test_the_hamiltonian_is_the_legendre_transform_and_t_plus_u_on_fixed_places"],
    ),
    Assumption(
        "A10.6",
        "A symmetry is promised by L's form",
        "A symmetry is promised where the slope of L along it is exactly zero; a slope that "
        "only agrees with zero is evidence at the states checked; one surely nonzero breaks it.",
        [f"{_PKG}.noether.verdict", f"{_PKG}.noether.promised_quantities"],
        [
            "tests/test_tier10_noether.py::test_the_hoops_jacobi_integral_is_kept_while_its_energy_is_not"
        ],
    ),
    Assumption(
        "A10.7",
        "A symplectic step is checked",
        "A step's Jacobian is found by dual seeds, and every entry of Phi^T Omega Phi - Omega "
        "must agree with zero within its range, or the step is not symplectic.",
        [f"{_PKG}.integrators.step_jacobian", f"{_PKG}.integrators.is_symplectic"],
        [
            f"{_HAM}test_each_verlet_step_is_symplectic_within_its_ranges_and_rk4s_and_eulers_are_not"
        ],
    ),
    Assumption(
        "A10.8",
        "An implicit step is proven by Krawczyk's test",
        "The implicit midpoint rule's solution is proven to exist and be unique in a box by "
        "Krawczyk's test; a step whose box fails is halved up to three times, then refused. An "
        "equilibrium is proven the same way.",
        [
            f"{_PKG}.krawczyk.krawczyk",
            f"{_PKG}.krawczyk.proven_midpoint",
            f"{_PKG}.modes.equilibrium",
        ],
        [f"{_IMP}test_krawczyks_first_box_fails_about_a_wrong_guess_and_a_failing_step_is_halved"],
    ),
    Assumption(
        "A10.9",
        "Stormer-Verlet only for a separable H",
        "Stormer-Verlet is used only where H is T(p) + U(q) with a constant mass matrix; any "
        "other system is refused it and stepped by the implicit midpoint rule.",
        [f"{_PKG}.integrators.stormer_verlet", f"{_PKG}.integrators.separable_mass"],
        [f"{_IMP}test_stormer_verlet_refuses_the_double_pendulum_whose_mass_matrix_moves"],
    ),
    Assumption(
        "A10.10",
        "Truncation is estimated, and proven for a linear system",
        "A run's truncation is estimated by Richardson's rule; for a linear oscillator under "
        "Stormer-Verlet the band about the shadow energy is proven. For a nonlinear separable H "
        "the modified Hamiltonian H + h^2 H2 is the series cut after its first correction, its "
        "remainder of order h^4 estimated.",
        [f"{_PKG}.bands.band", f"{_PKG}.bands.verlet_shadow"],
        ["tests/test_tier10_linear_band.py::test_verlet_keeps_the_shadow_energy_and_h_stays_in_its"
         "_proven_band",
         "tests/test_tier10_shadow.py::test_verlet_keeps_its_modified_hamiltonian_to_order_h4_on_a"
         "_pendulum"],  # fmt: skip
    ),
    Assumption(
        "A10.11",
        "Twins and the horizon are read from runs",
        "Equal starts give equal runs; a twin's separation and the Lyapunov exponent are read "
        "from runs by Benettin's renormalization; the horizon is where a range spans a turn.",
        [f"{_PKG}.chaos.benettin", f"{_PKG}.chaos.horizon"],
        ["tests/test_tier10_twins.py::test_a_twin_with_no_offset_never_parts_and_benettin"
         "_refuses_it"],  # fmt: skip
    ),
    Assumption(
        "A10.12",
        "Turning coordinates are a choice of coordinates",
        "A system may name its places in axes that turn, a turntable's or a turning planet's "
        "ground; the scene's frame stays inertial (A2.10), the places are read into it, and the "
        "Coriolis and centrifugal terms come from L with no force typed. A turning planet's "
        "ground is given at the latitude a place is stated at, the plumb line's; the sphere's "
        "origin stands at the geocentric latitude phi whose plumb line points there, "
        "tan phi = (1 - Omega^2 R^3 / G M) tan phi_plumb, 48.748068 degrees beneath the "
        "Pantheon's 48.8462. The Earth's flattening (1/f = 298.25642, IERS 2010) and the "
        "deflection of the vertical are left out: the turning reads the vertical alone.",
        [f"{_PKG}.frames.turning", f"{_PKG}.frames.on_turning_planet"],
        ["tests/test_tier10_frames.py::test_foucaults_plane_turns_at_the_sine_law_with_the"
         "_plumb_line_and_airys_ellipse_counted",
         "tests/test_tier10_frames.py::test_the_sphere_stands_where_its_plumb_line_points_to"
         "_the_stated_latitude"],  # fmt: skip
    ),
    Assumption(
        "A10.13",
        "A bracket that holds zero is evidence at the state",
        "A Poisson bracket whose range holds zero is evidence at the states checked, labelled "
        "so; one whose range excludes zero proves the quantity changes.",
        [f"{_PKG}.brackets.verdict"],
        ["tests/test_tier10_central.py::test_the_bracket_of_e_with_h_holds_zero_at_n_2_and"
         "_excludes_it_at_n_2_point_1"],  # fmt: skip
    ),
    Assumption(
        "A10.14",
        "A section's crossing lies within its window",
        "A run's crossing of a section is the root of the step's interpolant of order five, "
        "and its window is the distance to the cubic's root, an estimate labelled so.",
        [f"{_PKG}.section.PoincareSection.crossing"],
        ["tests/test_tier10_section.py::test_the_crossing_window_is_the_cubics_distance_from"
         "_the_quintics_root"],  # fmt: skip
    ),
    Assumption(
        "A10.15",
        "Interactions in a Lagrangian act at once",
        "U depends on the coordinates at one moment and on t alone; a delay needs a field's "
        "own coordinates, which arrive at Tier 11c.",
        [f"{_PKG}.lagrangian.LagrangianSystem.__init__"],
        [f"{_OWN}test_a_potential_that_reads_the_velocities_is_refused"],
    ),
    Assumption(
        "A10.16",
        "A pull as r^-n with n other than 2 is a what-if",
        "A central pull F0 (a / r)^n with n other than 2 is flagged as a law of another "
        "universe; n = 1 is refused; the eccentricity vector is kept at n = 2 alone.",
        [f"{_PKG}.central.CentralPower.__init__", f"{_PKG}.central.CentralPower.what_if"],
        ["tests/test_tier10_central.py::test_an_exponent_of_one_is_refused_and_any_other_but_two"
         "_is_a_what_if"],  # fmt: skip
    ),
    Assumption(
        "A10.30",
        "A grid of equal cells, its section uniform",
        "A field lives on a grid of equal cells over its domain, periodic or with its end nodes "
        "held; a domain of fewer than three axes is uniform across its section, which turns the "
        "density's integral into the action.",
        ["simulation.solvers.field_world.Grid.__init__", "simulation.language.lowering.action._Rows._grid"],
        [f"{_DEN}test_maxwells_density_steps_as_the_yee_grid"],
    ),
    Assumption(
        "A10.31",
        "Any start of a field",
        "A field starts from any value and rate given as expressions of the place; its unit is its "
        "start's, and its rate is in that unit per second.",
        ["simulation.language.lowering.action._Rows._field", "simulation.solvers.field_world.FieldWorld.__init__"],
        [f"{_DEN}test_the_klein_gordon_run_follows_the_lattice_dispersion_and_the_continuums_within_its"
         "_model_error"],  # fmt: skip
    ),
    Assumption(
        "A10.32",
        "A density of first order in its derivatives, at most quadratic in its rates",
        "The density holds the fields, their rates and first derivatives, the place and t; its "
        "kinetic matrix holds no field; a component with no rate is refused (a gauge constraint); "
        "the discrete action is the density at each cell with forward differences, so its "
        "Euler-Lagrange equations are the functional derivative with the flux's backward difference.",
        ["physics.analytical.field_theory.Density.__init__", "physics.analytical.field_theory.kinetic_form"],
        [f"{_DEN}test_a_component_with_no_rate_is_refused_and_a_step_past_the_leapfrogs_limit_is_refused"],
    ),
    Assumption(
        "A10.33",
        "A field at a body by the quadratic B-spline, both ways",
        "A field's value at a body is the grid's values weighted by the quadratic B-spline of the "
        "body's place; the same weights deposit the body's source on the grid and gather the force "
        "on the body, so the field and the body share one action. A body stays 1.5 cells inside a "
        "fixed boundary.",
        ["simulation.solvers.field_world.FieldWorld._weights", "simulation.solvers.field_world.spline"],
        [f"{_DEN}test_a_charged_sheet_is_damped_by_its_own_radiation_at_the_exact_rate"],
    ),
    Assumption(
        "A10.34",
        "The implicit midpoint rule solved to 1e-13",
        "The implicit midpoint step of a world of fields is solved by fixed-point sweeps to a "
        "relative change of 1e-13 in every part of the state; a step that needs more than 60 "
        "sweeps is refused.",
        ["simulation.solvers.field_world.FieldWorld._midpoint", "simulation.solvers.field_world.FieldWorld._first_order"],
        [f"{_DEN}test_schrodingers_levels_in_a_harmonic_well_are_the_runs_spectrum"],
    ),
    Assumption(
        "A10.35",
        "The leapfrog below its stability limit",
        "A world stepped by the leapfrog has dt omega_max below 2, omega_max the largest frequency "
        "of its linearized forces at the start, found by power iteration and taken 5 per cent high.",
        ["simulation.solvers.field_world.FieldWorld.check_step", "simulation.solvers.field_world.FieldWorld.omega_max"],
        [f"{_DEN}test_a_component_with_no_rate_is_refused_and_a_step_past_the_leapfrogs_limit_is_refused"],
    ),
    Assumption(
        "A10.36",
        "A spectrum from the run's autocorrelation, an estimate",
        "A field's spectrum is the peaks of the windowed Fourier transform of its autocorrelation "
        "over the run; each peak's range is the gap between its places under two windows, an "
        "unproven estimate of its neighbours' leakage.",
        ["simulation.solvers.field_world.spectrum"],
        [f"{_DEN}test_schrodingers_levels_in_a_harmonic_well_are_the_runs_spectrum"],
    ),
    Assumption(
        "A10.37",
        "A field equation by the method of lines, central differences of second order",
        "A field equation of first or second order in time, where no action is written, is "
        "discretized by the central difference of second order of each spatial derivative "
        "(Fornberg's weights, a mixed derivative the product of its axes') and stepped as one system "
        "over the nodes by an explicit integrator, RK4 or forward Euler; each field has one equation; "
        "a fixed boundary holds every node its stencil cannot reach past. The discretization's model "
        "error is of order h^2.",
        ["simulation.solvers.field_equation.FieldEquations.__init__", "simulation.solvers.field_equation.build",
         "simulation.language.lowering.action._Rows._equation"],
        [f"{_EQN}test_a_gaussian_spreads_as_the_exact_solution_and_its_error_falls_as_h_squared"],
    ),
    Assumption(
        "A10.38",
        "The method of lines' step inside its integrator's stability",
        "Every eigenvalue lambda of the frozen-coefficient von Neumann symbol of the linearized right "
        "side has |R(1.02 dt lambda)| <= max(1, exp(Re(1.02 dt lambda))), R the integrator's "
        "amplification: the step damps what the equation damps and amplifies no mode more than the "
        "equation; checked at the start and every 64 steps, and a value that is not finite refused.",
        ["simulation.solvers.field_equation.FieldEquations.check_step", "simulation.solvers.field_equation.FieldEquations.run_steps"],
        [f"{_EQN}test_a_step_past_the_stability_limit_is_refused_and_one_below_it_runs"],
    ),
    Assumption(
        "A10.39",
        "A Euclidean action sampled by Metropolis's chain from a seed",
        "A Euclidean action on a grid, S_E = sum_cells w L_E(f, D+ f, x) in units of hbar (or E / k T), "
        "is sampled with the weight exp(-S_E) by single-node Metropolis updates in a fixed order, the "
        "proposal f + delta (2u - 1); delta is tuned toward an acceptance of one half during the "
        "thermalisation and fixed during the measured sweeps, so the chain keeps detailed balance; the "
        "random numbers are xoshiro256** seeded by splitmix64; the action reads no rate and no time.",
        ["simulation.solvers.field_ensemble.FieldEnsemble.__init__", "simulation.solvers.field_ensemble.FieldEnsemble.run",
         "simulation.solvers.field_ensemble.build", "simulation.language.lowering.action._Rows._euclidean"],
        [f"{_EUC}test_a_free_lattice_field_has_the_exact_propagator_and_half_a_unit_of_action_per_mode"],
    ),
    Assumption(
        "A10.40",
        "An ensemble's estimate carries its autocorrelation-aware error",
        "Each estimate of an ensemble is the mean of its measured sweeps with the error "
        "sqrt(2 tau_int var / n), tau_int the integrated autocorrelation time summed to Sokal's "
        "window, the smallest W with W >= 6 tau_int(W); a window that does not close within half the "
        "run is refused. The error is statistical, one standard error, and an estimate.",
        ["simulation.solvers.field_ensemble.FieldEnsemble.estimate"],
        [f"{_EUC}test_the_seed_reproduces_a_run_and_a_run_shorter_than_its_autocorrelation_is_refused"],
    ),
    Assumption(
        "A10.41",
        "Equations over variables by Radau IIA and Newton's method, their error from two tolerances",
        "The rate equations over the `variable` rows are stepped by the three-stage Radau IIA rule (order 5, "
        "L-stable) with the Jacobian derived symbolically, each step kept where Richardson's estimate is "
        "below 1e-11 of each component; the variables with no rate are fixed by the algebraic equations "
        "and the least values, by damped Newton, at every evaluation (an index-1 system); the variables "
        "with no rate are as many as those equations. The error estimate is the steps' estimates plus the "
        "gap to a shadow run at a tolerance 100 times looser.",
        ["simulation.solvers.equation_world.EquationWorld.__init__", "simulation.solvers.equation_world.EquationWorld.advance_to",
         "simulation.solvers.equation_world.EquationWorld.algebraic", "simulation.solvers.equation_world.build"],
        [f"{_VAR}test_a_decay_chain_of_nubase_half_lives_is_batemans_closed_form"],
    ),
    Assumption(
        "A10.42",
        "An equilibrium system ends at its end or at the zero of its until",
        "A system whose rates are slopes in a variable Y, or that sweeps a variable with an `end` or an "
        "`until`, is integrated from Y's start to its end or to the first zero of its until, found by "
        "bisection; a zero the rates cannot cross is extrapolated from the last three values of until. "
        "The place's error is the gap between runs at two tolerances plus that extrapolation.",
        ["simulation.solvers.equation_world.EquationWorld.solve_equilibrium", "mathematics.analysis.odes.integrate"],
        [f"{_VAR}test_lane_emden_and_a_star_in_si_units_end_at_the_same_surface"],
    ),
    Assumption(
        "A10.43",
        "A least value is a minimum",
        "`equation NAME least F` sets grad F = 0 over its variables with no rate and no algebraic "
        "equation; the Hessian there must be positive definite (Cholesky succeeds), and a stationary "
        "point that is a saddle or a most is refused.",
        ["simulation.solvers.equation_world.EquationWorld.algebraic"],
        [f"{_VAR}test_the_least_free_energy_gives_sahas_balance_and_a_most_is_refused"],
    ),
    Assumption(
        "A10.44",
        "A lattice gauge field: links of a group on a periodic grid, an action of the plaquette's trace",
        "A `gauge` row puts one element of u1, zN (N >= 2) or su2 on each link of a periodic grid of two axes or more; "
        "its `euclidean` rows read P = Re tr U_p / n of each plaquette alone, so the action is gauge invariant, and "
        "each plaquette carries the weight of a cell. The links start at the identity; u1 and su2 are sampled by "
        "Metropolis's chain with a symmetric proposal, delta tuned toward an acceptance of one half during the "
        "thermalisation, and zN by the heat-bath over its N values.",
        ["simulation.solvers.gauge_ensemble.GaugeEnsemble.__init__", "simulation.solvers.gauge_ensemble.GaugeEnsemble.sweep",
         "simulation.solvers.gauge_ensemble.build", "simulation.language.lowering.action._Rows._gauge"],
        [f"{_GAU}test_the_mean_plaquette_of_two_dimensional_gauge_theories_is_the_exact_one",
         f"{_GAU}test_a_group_the_code_does_not_hold_and_an_action_of_another_reading_are_refused"],
    ),
    Assumption(
        "A10.45",
        "An integral inside a law, by adaptive Gauss-Kronrod quadrature, its error a labelled estimate",
        "`integral(F, x, A, B)` in an equation row is the integral of F over x from A to B, x a new name bound inside "
        "F alone; F may hold another integral. It is computed by the 15-point Kronrod rule with its 7-point Gauss "
        "rule, the panel with the largest |K15 - G7| split until the sum is below a thousandth of the run's relative "
        "tolerance, or refused past 2000 panels. Its derivative by an outer variable is Leibniz's rule. The run at a "
        "tolerance 100 times looser takes its integrals 100 times looser too, so the two runs' gap holds their error.",
        ["mathematics.analysis.kronrod.integral", "simulation.language.lowering.action._Rows.integral",
         "simulation.solvers.equation_world._to_symbolic", "mathematics.analysis.symbolic._derive_base"],
        [f"{_VAR}test_an_integral_inside_a_law_nested_or_alone_and_one_with_no_bound_name_is_refused"],
    ),
    Assumption(
        "A10.46",
        "A sum over whole numbers inside a law, to its limit or to convergence, its remainder a labelled estimate",
        "`sum(F, n, A, B)` in an equation row is the sum of F over the whole numbers n from A to B, and "
        "`sum(F, n, A)` the sum from A on. The second reads blocks of 16 terms and stops where the last block's size M "
        "and its ratio r to the block before give a tail M r / (1 - r) below the integrals' tolerance times the sum: a "
        "geometric fall is assumed past that point, so the remainder is an estimate. A series that does not reach it "
        "in 10^6 terms is refused. Its derivative is taken term by term.",
        ["mathematics.analysis.series.total", "simulation.language.lowering.action._Rows.series",
         "simulation.solvers.equation_world._to_symbolic", "mathematics.analysis.symbolic._derive_base"],
        [f"{_VAR}test_a_sum_over_a_discrete_index_finite_or_to_convergence_and_a_slow_one_is_refused"],
    ),
)

TIER = 10  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
