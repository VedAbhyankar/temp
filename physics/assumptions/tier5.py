"""Every assumption Tier 5's engine adds, with where it is enforced and checked.

Each Assumption holds its id, a title, its statement, the code that enforces it (dotted
names) and the tests that check it. A5.1 is the spec's foundational A5, which first holds
here. The assumptions of Tiers 0 to 4 still hold. A5.11 to A5.13 describe the environment
and its fields, A5.18 to A5.20 the dual-number calculus and the plane, A5.21 the planet's
surface, A5.23 to A5.25 the World's declared error, and A5.32 the step's turn.
"""

from physics.assumptions.tier0 import Assumption

_GRAVITY = "physics.gravitation.gravity"
_WORLD = "simulation.world.World"
_TESTS = "tests/test_tier5_gravitation.py::"
_ERROR = "tests/test_tier5_world_error.py::"
_SENSITIVITY = "mathematics.analysis.sensitivity"
_ENCLOSURE = "mathematics.core.enclosure"
_TIDES = "physics.gravitation.tides"
_TIDE_TESTS = "tests/test_tier5_tides.py::"

ASSUMPTIONS = (
    Assumption(
        "A5.1",
        "Gravitation acts instantly at a distance (spec A5)",
        "A body's gravitational pull on another depends on where the other is at the same "
        "moment, however far apart they are: the force has no speed and no delay. Since Tier "
        "11c this is gravitation's assumption alone: electromagnetic influence travels at c "
        "(A11.34). Its size in each scene is read as the crossing ratio, light's time across "
        "the bodies over the time in which they move, beside the post-Newtonian sizes (v/c)^2 "
        "and G M/(r c^2), labelled estimates (A11.52).",
        [f"{_GRAVITY}.acceleration", "physics.gravitation.laws.mutual_gravitation"],
        [
            f"{_TESTS}test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line"
            "_between"
        ],
    ),
    Assumption(
        "A5.2",
        "G is a measured constant",
        "Newton's constant is CODATA 2018's 6.67430e-11 m^3 kg^-1 s^-2, its range three of "
        "CODATA's standard uncertainties, the convention for a measurement (A0.40), and so for "
        "the planets' G M; the range is carried into every gravitational force and energy. "
        "It is the same at every moment. A scene's universe may bend that (A0.43): G is then "
        "G0 exp(λ t), λ = Ġ / G within -1 and 1 per second, taken at each step's middle; a "
        "planet's measured G M and a catalogue system's refuse the bend.",
        [
            "physics.gravitation.units",
            "physics.gravitation.fields.checked_rate",
            "physics.gravitation.fields.Gravitation.at",
        ],
        [
            f"{_TESTS}test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line"
            "_between",
            "tests/test_universes_batch2.py::test_a_growing_g_shrinks_an_orbit_as_1_over_g_keeping"
            "_angular_momentum_not_energy",
            "tests/test_universes_batch2.py::test_g_bends_only_within_its_range_and_refuses_a_planet",
        ],
    ),
    Assumption(
        "A5.3",
        "Gravitation is G m1 m2 over r squared",
        "Two bodies attract each other along the line between them with a force of size "
        "G m1 m2 / r^2, equal and opposite: the first force that depends on where another "
        "body is. A scene's universe may bend the power of r to 3 or 4 (A0.43): the pull "
        "between bodies is then G m1 m2 / r^2 (1 m / r)^(n - 2), Newton's at 1 m.",
        [
            f"{_GRAVITY}.acceleration",
            f"{_GRAVITY}.force",
            "physics.gravitation.fields.checked_power",
            "physics.gravitation.fields.Gravitation.pair_force",
        ],
        [
            f"{_TESTS}test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line"
            "_between"
        ],
    ),
    Assumption(
        "A5.4",
        "A force is the negative gradient of its potential",
        "A force that comes from a potential energy U is -grad U; the engine derives it "
        "exactly, by differentiating U forward in its own interval arithmetic, with no "
        "difference quotient and no step to choose.",
        ["physics.gravitation.potential.force_from", f"{_GRAVITY}.potential_energy"],
        [f"{_TESTS}test_the_force_is_the_negative_gradient_of_the_potential_derived_exactly"],
    ),
    Assumption(
        "A5.5",
        "Three integrators, one of them known bad",
        "A World steps its bodies together by explicit Euler, Tier 0's, kept as the known-bad "
        "baseline; by symplectic Euler, whose energy in an orbit oscillates without drifting; "
        "or by velocity Verlet, second order and exact under a constant acceleration.",
        [_WORLD, f"{_WORLD}._advance"],
        [
            f"{_TESTS}test_explicit_euler_spirals_out_and_symplectic_euler_and_verlet_do_not",
            f"{_TESTS}test_a_ball_falling_100s_at_dt_0_1s_under_velocity_verlet_keeps_its_energy"
            "_to_a_millionth",
        ],
    ),
    Assumption(
        "A5.6",
        "Truncation proven where it can be, estimated where it cannot",
        "Under a uniform field a step's truncation is known exactly and declared in the "
        "ranges. Under forces that depend on position it is estimated: shadow runs at half and "
        "a quarter of the step are carried beside the full-step run, and Richardson's table "
        "takes out the error's first two powers of h, h^p and h^q (1 and 2 for either Euler, "
        "2 and 4 for Verlet, whose expansion is even). The run's error is declared as the "
        "table's estimate on each axis, with the second column's length, the term a "
        "two-run estimate leaves out, on every axis as the margin for the rest. It holds the "
        "closed-form circle and ellipse at every step where the expansion holds, while the "
        "run's error is small beside the orbit. It is an estimate: once forward Euler's run "
        "has left the orbit, its error as large as the orbit itself, its range may miss, at "
        "any step size given time. On an ellipse of eccentricity 0.8 at 200 steps a period "
        "(0.47 rad a step at periapsis) it is 91 m from the truth with a range of 74 m after "
        "183 steps; on the 10 m circle at 50 steps a period (0.13 rad a step) it is 35 m from "
        "the truth on y with a range of 33 m at the start of the ninth period. The World "
        "checks the premise the estimate rests on: a fourth run, at an eighth of the step, "
        "takes the table to its third column, whose difference from the second estimates the "
        "remainder the margin is to cover. Once that remainder passes half the margin on any "
        "body's place or velocity, the World says its ranges are no longer trustworthy from "
        "that step until the estimate starts again, and the sandbox flags A5.6 at that "
        "moment. The check is an estimate too: it rose before each escape above, on the "
        "velocity, whose range escapes first (at step 40 of the circle's 402, 189 before the "
        "velocity's miss at 226 on e = 0.8 at 300 steps, 585 before 698 on e = 0.9 at 1000 "
        "steps); it stays down on the circle at 100 steps under each integrator and on e = "
        "0.5 at 400 under symplectic Euler and Verlet; it rises on forward-Euler runs whose "
        "range holds (e = 0.5 at 400 steps at step 372, the circle at 200 steps at 389, the "
        "satellite of SATELLITE_EULER at 8820 s); and a limit of a half covers the third "
        "column falling short by a factor of 2, where the escapes reach 2.07. It is blind where "
        "all four runs fail in one step, as on a close pass; the step's turn flags those steps "
        "(A5.32). Beside it the "
        "World declares how far the run its inputs' true values "
        "make can be from its own, proven (A5.23 to A5.25).",
        [
            f"{_WORLD}._proven_truncation",
            f"{_WORLD}._estimated_step",
            f"{_WORLD}._declared",
            f"{_WORLD}._remainder_share",
            f"{_WORLD}.step",
            f"{_WORLD}.restart",
            f"{_WORLD}.applied_accelerations",
            "simulation.scene.Scene.estimate_trust",
            "simulation.scene.Scene._step_once",
            "simulation.observables.readings.world_estimate",
        ],
        [
            f"{_ERROR}test_the_flag_rises_on_forward_eulers_escapes_before_the_range_misses",
            f"{_ERROR}test_the_flag_stays_down_on_the_circle_where_the_range_holds",
            f"{_ERROR}test_the_flag_stays_down_on_the_ellipse_of_eccentricity_half_where_the"
            "_range_holds",
            f"{_ERROR}test_the_flag_rises_falsely_on_two_forward_euler_runs_whose_range_holds",
            f"{_ERROR}test_a_restart_trusts_the_estimate_again_and_a_uniform_field_needs_no"
            "_trust",
            "tests/test_simulation_gravitation.py::test_the_worlds_estimate_is_read_trusted"
            "_until_the_step_its_premise_fails",
            "tests/test_viz_momentum_and_gravitation.py::test_the_assumptions_panel_flags_the"
            "_step_from_which_the_worlds_estimate_is_untrusted",
            "tests/test_simulation_gravitation.py::test_the_laws_table_says_from_when_its_verdicts"
            "_rest_on_untrusted_ranges",
            "tests/test_viz_momentum_and_gravitation.py::test_the_laws_table_reads_its_verdicts"
            "_on_untrusted_ranges_from_the_step_the_check_rose",
            f"{_TESTS}test_every_step_encloses_the_true_circular_orbit",
            f"{_TESTS}test_explicit_eulers_declared_error_grows_until_it_cannot_say_where_the"
            "_body_is",
            f"{_ERROR}test_with_every_input_exact_the_estimate_alone_holds_the_circle_at_every"
            "_step",
            f"{_ERROR}test_every_integrators_declared_place_holds_the_circle_at_every_step",
            f"{_ERROR}test_every_integrators_declared_place_holds_the_ellipse_at_every_step",
            "tests/test_simulation_gravitation.py::test_explicit_eulers_reading_holds_the_closed"
            "_form_orbit_at_every_step",
        ],
    ),
    Assumption(
        "A5.11",
        "Fields are properties of the environment, with members",
        "An environment is space with its metric and the fields acting in it, each with the set "
        "of bodies registered to it. A body's net force is the sum, over the fields that are on "
        "and hold it, of each field's force on it; a field turned off, or a body taken out of "
        "its set, gives it none.",
        [
            "physics.gravitation.fields.Environment",
            "physics.gravitation.fields.Environment.forces",
            "physics.gravitation.fields.Environment.law",
            "physics.gravitation.fields.UniformField",
        ],
        [
            "tests/test_tier5_fields.py::test_an_environment_sums_the_fields_that_are_on_over_their_members"
        ],
    ),
    Assumption(
        "A5.12",
        "A field is formulated as a force or as a potential",
        "A field gives its force either as a law, the cause (the force formulation), or as the "
        "negative gradient of its potential energy, derived exactly by dual numbers (the potential "
        "formulation). Gravitation's force law points along the line between two bodies, its "
        "length and direction by the metric; its potential is -G m1 m2 / r, r by the metric. In "
        "Euclidean space the two agree. A field is read at any place as a test body of one "
        "kilogram registered to nothing would feel it: its potential phi, in J/kg, a scalar field, "
        "one number at each place; and its field g, in m/s^2, a vector field, -grad phi in the "
        "potential formulation, the law in the force formulation. A body's potential energy is "
        "U = m phi and its force F = m g = -grad U. Fields of another kind (Tier 11a's electric "
        "interaction, read per coulomb in volts and V/m) are read and summed apart, each kind in "
        "its own unit, so a sum never mixes a J/kg with a volt.",
        [
            "physics.gravitation.fields.Gravitation",
            "physics.gravitation.fields.Gravitation.pair_force",
            "physics.gravitation.fields.Field",
            "physics.gravitation.fields.Field.potential_at",
            "physics.gravitation.fields.Field.field_at",
            "physics.gravitation.fields.Environment._reading",
        ],
        [
            "tests/test_tier5_fields.py::test_in_euclidean_space_the_force_law_and_the_gradient_agree",
            "tests/test_tier11a_coulomb.py::test_an_environment_reads_gravitation_and_charge_apart_"
            "each_in_its_own_unit",
            "tests/test_tier5_fields.py::test_in_taxicab_space_the_gradient_leaves_the_line_and_the_"
            "force_law_keeps_it",
            "tests/test_tier5_fields.py::test_the_potential_is_a_scalar_field_and_the_field_its_"
            "negative_gradient",
        ],
    ),
    Assumption(
        "A5.13",
        "The laws a field keeps follow from its formulation and the metric",
        "Energy is kept where every acting field's force is the negative gradient of its energy; "
        "a force law whose curl where one of its members is has a range clear of zero is proven "
        "to be no such gradient (A5.19). Momentum is kept where no acting field pulls from "
        "outside; angular momentum where every pull is along the line between two bodies and "
        "nothing pulls from outside. A potential in a non-Euclidean metric keeps energy and "
        "breaks angular momentum; a force law there keeps angular momentum and breaks energy. "
        "Named forces besides the fields promise nothing.",
        [
            "physics.gravitation.fields.Environment.laws",
            "physics.gravitation.fields.Gravitation.conservative",
            "physics.gravitation.fields.Gravitation.central",
        ],
        [
            "tests/test_tier5_fields.py::test_the_laws_an_environment_promises_follow_its_fields_and"
            "_metric",
            "tests/test_tier5_fields.py::test_a_taxicab_orbit_keeps_what_its_formulation_promises_and"
            "_breaks_the_rest",
        ],
    ),
    Assumption(
        "A5.18",
        "Vector calculus by dual numbers",
        "A scalar field, a function giving one number at each place, has a gradient, the vector "
        "of its partial derivatives; a vector field has a divergence, the sum of each component's "
        "partial along its own axis, and a curl, dF_y/dx - dF_x/dy in two axes and a vector in "
        "three. The engine takes each partial by one dual number seeded along its axis, exact "
        "within its range, each rounding counted. Each seed has its own tag, a later seed's "
        "larger; a dual whose parts are duals of an earlier seed carries second derivatives, and "
        "a later seed takes an earlier one's dual as a constant, so derivatives along different "
        "seeds never mix.",
        [
            "mathematics.analysis.calculus.Dual",
            "mathematics.analysis.calculus.Dual._meets",
            "mathematics.analysis.calculus.partial",
            "mathematics.analysis.calculus.gradient",
            "mathematics.analysis.calculus.divergence",
            "mathematics.analysis.calculus.curl",
            "mathematics.analysis.calculus.sqrt",
            "mathematics.analysis.calculus.sin",
            "mathematics.analysis.calculus.cos",
            "physics.gravitation.potential.force_from",
        ],
        [
            "tests/test_tier5_calculus.py::test_the_gradient_of_the_potential_is_the_field_reversed"
            "_and_the_force_is_m_times_it",
            "tests/test_tier5_calculus.py::test_divergence_and_curl_of_a_field_that_spreads_and_one"
            "_that_turns",
            "tests/test_tier5_calculus.py::test_second_derivatives_by_nested_duals_agree_in_either"
            "_order_and_seeds_never_mix",
        ],
    ),
    Assumption(
        "A5.19",
        "A force law with a curl has no potential",
        "A field that is -grad phi has no curl wherever phi is twice continuously "
        "differentiable, since its second derivatives are symmetric, d2phi/dxdy = d2phi/dydx. So "
        "a force law whose curl at some place has a range clear of zero is the negative gradient "
        "of no energy: its work round a small loop there is the curl times the loop's area "
        "(Stokes), and energy is not kept. On a region in which every loop can shrink to a point "
        "and the field's curl is zero at every place, the field is -grad of a potential. The taxicab potential fails the "
        "condition on the lines through each body parallel to the axes, where |dx| or |dy| has a "
        "kink and no slope (A5.17). The environment computes each force law's curl where its "
        "members are, and the laws it promises quote a curl that decides them.",
        [
            "physics.gravitation.fields.Field.curl_at",
            "physics.gravitation.fields.Environment.curl_found",
            "physics.gravitation.fields.Environment.laws",
            "mathematics.analysis.calculus.curl",
        ],
        [
            "tests/test_tier5_fields.py::test_the_taxicab_force_law_has_a_curl_so_it_is_the_negative"
            "_gradient_of_no_energy",
            "tests/test_tier5_fields.py::test_the_euclidean_law_and_every_gradient_have_no_curl_where"
            "_phi_is_smooth",
        ],
    ),
    Assumption(
        "A5.20",
        "A flat scene is a plane through space",
        "In two axes gravitation keeps the inverse square of three, G M / r^2: the bodies move in "
        "a plane through space, in the field of space. In three axes the field's divergence is "
        "zero at every place away from the masses, Gauss's law in empty space, div g = "
        "-4 pi G rho with rho = 0. In the plane the same inverse square spreads less, and its "
        "divergence in empty space is G M / r^3, positive; a world of two dimensions, where "
        "Gauss's law held in the plane, would pull with a force falling as 1 / r.",
        [
            "physics.gravitation.gravity.acceleration",
            "physics.gravitation.fields.Gravitation.field_at",
        ],
        [
            "tests/test_tier5_fields.py::test_in_three_axes_the_field_has_no_divergence_in_empty"
            "_space_and_in_a_plane_it_has",
        ],
    ),
    Assumption(
        "A5.21",
        "A uniform field stands in for a planet's pull near its surface",
        "Near the surface of a sphere of mass M and radius R, Newton's potential is a constant "
        "plus g h to first order in h / R: phi(R + h) - phi(R) = g h - g h^2 / R + ..., with "
        "g = G M / R^2. For 0 <= h < R the series alternates with shrinking terms, so what g h "
        "leaves out is at most g h^2 / R. A uniform field built for the heights from 0 to H has "
        "g's range widened to hold G M / (R + h)^2 at every one of them, so a closed form with "
        "that g holds the Newtonian motion of a body that stays in that stretch. A rise in "
        "potential is worked with G once, G M (r2 - r1) / (r1 r2), so that its range carries G's "
        "share of the rise alone. G M / R^2 for the Earth's mass and mean radius is 9.820 m/s^2; "
        "the presets' 9.8 m/s^2 is the standard 9.80665 rounded, a convention near the fall "
        "measured at sea level at 45 degrees of latitude, which folds in the Earth's spin and "
        "flattening.",
        [
            "physics.gravitation.gravity.surface_gravity",
            "physics.gravitation.gravity.surface_field",
            "physics.gravitation.gravity.surface_truncation",
            "physics.gravitation.gravity.potential_rise",
            "physics.gravitation.fields.UniformField",
        ],
        [
            "tests/test_tier5_surface.py::test_g_at_the_earths_surface_is_g_m_over_r_squared_9_820"
            "_above_the_standard_9_80665",
            "tests/test_tier5_surface.py::test_the_uniform_potential_is_newtons_to_first_order_its"
            "_remainder_at_most_g_h2_over_r",
            "tests/test_tier5_surface.py::test_a_uniform_field_built_from_the_earth_holds_newtons"
            "_pull_and_fall_up_to_its_height",
        ],
    ),
    Assumption(
        "A5.23",
        "A World carries its inputs' ranges to first order",
        "Where the forces depend on position a World makes one run, from the middle of every "
        "range, and carries beside it the run's change along each input whose range is wider "
        "than 2^-40 of it: the start's places and velocities, G, a planet's G M, each mass, a "
        "field's g, a named force, the step. Each change is a column of first derivatives, "
        "carried through every step by the slopes of the pull, worked by dual numbers (A5.18). "
        "A narrower range, a decimal's gap, is carried in each step's rounding (A5.25).",
        [
            f"{_SENSITIVITY}.significant",
            f"{_SENSITIVITY}.Sensitivity.__init__",
            f"{_SENSITIVITY}._Step._kick_pushes",
            f"{_WORLD}.seeded",
            "physics.gravitation.laws.stand_in",
        ],
        [
            f"{_ERROR}test_the_first_and_second_order_hold_the_runs_from_every_corner_of_the"
            "_inputs_ranges",
            f"{_ERROR}test_a_range_narrower_than_two_to_the_minus_40_of_its_number_is_carried_in"
            "_the_rounding",
        ],
    ),
    Assumption(
        "A5.24",
        "The second order carried, the third bounded over every place the run can be in",
        "Beside the first order a World carries the second, a column for each pair of inputs, "
        "by nested dual numbers. What the two leave out, the remainder, is bounded at each kick "
        "by the curvatures' ranges over a box that holds every place the true run can be in, and "
        "by the slopes' spread over it, taken from the Hessian by the mean value theorem where "
        "that spread leads. The bound is proven where the pull has a slope at every place of the "
        "box. Where it has none, at a body's centre or a kink of the metric, the remainder is "
        "estimated from the slopes at the nominal places, and the World counts each such step.",
        [
            f"{_SENSITIVITY}._Step.kick",
            f"{_SENSITIVITY}._Step._kick_remainder",
            f"{_SENSITIVITY}._Step.finish",
            f"{_SENSITIVITY}._Pull.spread",
            "mathematics.analysis.slopes._along",
            "mathematics.analysis.slopes.hessian",
        ],
        [
            f"{_ERROR}test_the_first_and_second_order_hold_the_runs_from_every_corner_of_the"
            "_inputs_ranges",
            f"{_ERROR}test_the_second_order_column_is_the_runs_curvature_along_g",
            f"{_ERROR}test_where_the_pull_has_no_slope_in_the_box_the_remainder_is_counted_an"
            "_estimate",
            f"{_TESTS}test_every_step_encloses_the_true_circular_orbit",
        ],
    ),
    Assumption(
        "A5.25",
        "Every rounding counted, carried in a box that turns with the motion",
        "The nominal step is worked in interval arithmetic from its point state, so its radius "
        "holds the step's rounding; the sensitivity's own float arithmetic rounds by at most "
        "gamma_n of the sizes it adds (Higham). These fresh deviations and the remainder gather "
        "in a parallelepiped whose columns turn with the motion and are made orthonormal again "
        "each step (Lohner's QR method), its inverse bounded while it stays near orthonormal. "
        "After each block of steps its columns are frozen, each times its width, and carried "
        "exactly from then on. The bound is proven.",
        [
            f"{_ENCLOSURE}.Enclosure.advance",
            f"{_ENCLOSURE}.Enclosure._freeze",
            f"{_ENCLOSURE}.sizes",
            f"{_SENSITIVITY}._Step.__init__",
            f"{_WORLD}._nominal_step",
        ],
        [
            f"{_ERROR}test_with_every_input_exact_the_declared_rest_holds_the_exact_arithmetic"
            "_run",
            f"{_ERROR}test_a_range_narrower_than_two_to_the_minus_40_of_its_number_is_carried_in"
            "_the_rounding",
        ],
    ),
    Assumption(
        "A5.29",
        "A long run is one nominal run in floats, its truncation estimated by halving the step",
        "Where a run spans decades and a World would take hours, a LongRun steps the same law "
        "by velocity Verlet in binary64 floats, from the middles of its inputs alone. Each body "
        "is given by its G M, zero or above, in three axes; it steps forward, a whole number of "
        "steps; two bodies at one place have no pull. Its truncation is estimated by the same run "
        "at half the step, |r_h - r_(h/2)| / 3; its inputs' ranges by runs from other inputs; "
        "its rounding, far below the truncation, is not counted. Every figure is an estimate. "
        "It is checked against a World: on the Mercury window, 88 days at half a day, the two "
        "runs' Mercury lie 0.69 mm apart, inside the World's declared range.",
        [
            "physics.gravitation.long_run.LongRun.__init__",
            "physics.gravitation.long_run.LongRun.accelerations",
            "physics.gravitation.long_run.LongRun.step",
            "physics.gravitation.long_run.LongRun.run",
            "physics.gravitation.long_run.whole_steps",
            "physics.gravitation.long_run.closest_approaches",
            "physics.gravitation.long_run.richardson",
            "simulation.presets.tier5_predictions.long_run_beside_the_world",
        ],
        [
            "tests/test_tier5_long_run.py::test_the_float_pull_is_gravity_accelerations_law_axis"
            "_by_axis",
            "tests/test_tier5_long_run.py::test_a_circle_returns_after_keplers_period_its_miss"
            "_falling_as_h_squared",
            "tests/test_tier5_long_run.py::test_a_long_run_refuses_what_a5_29_rules_out",
            "tests/test_tier5_long_run.py::test_a_long_run_tolerance_for_whole_steps_is_rigorous",
            "tests/test_tier5_predictions.py::test_the_float_run_lies_inside_the_worlds_range_on"
            "_the_mercury_window",
        ],
    ),
    Assumption(
        "A5.32",
        "A step turns the motion by strictly less than half the radius of its expansion in h",
        "The error's expansion in powers of the step, which Richardson's table rests on (A5.6), "
        "is assumed to converge as the motion's Taylor series in time does, out to the radius "
        "rho: the distance to the nearest critical value of Kepler's equation, where a body "
        "meets the mass that pulls it. Proven: on every ellipse of eccentricity 0 to 1 and at "
        "every place, less near-radial orbits (e > 1 - 1e-8) within E = 0.001 of their "
        "collision, kappa rho >= 0.7591, kappa the pull rate, the larger of sqrt(|J|_F / 2) and "
        "|J v| / |a|, J the slopes of the accelerations: tools/figures_cli/turn_radius.py covers the domain "
        "with 70 795 boxes in outward-rounded interval arithmetic, each clearing 0.7591 (the "
        "infimum is 0.75913). Within half of rho each power's term is bounded by half the "
        "bound of the one before. The World reads the step's turn h kappa at the start of every "
        "step and allows it only strictly under 0.379, 0.00055 under half the proven bound "
        "(0.37955), so h < rho / 2 strictly. Every hyperbola, radial escapes included, is "
        "proven too (rho = sqrt(M^2 + c^2), only the nearest collision pair on the motion's "
        "branch; 479 boxes and three lemmas); it flags a parabola (1/a = 0) and a near-radial "
        "ellipse within E = 0.002 of its collision (e > 1 - 2e-8), which the proof does not cover. "
        "From the first step either fails it says its ranges are no longer trustworthy, as "
        "A5.6's remainder check does; each step carries its own flag, and the Laws table reads "
        "its verdicts on untrusted ranges from that step. It rises at the first step of the "
        "close passes the remainder check misses: Verlet on e = 0.95 at 200 steps a period "
        "(turn 3.92, 2.9 radii) and on e = 0.9 at 50 (5.48), forward Euler on e = 0.95 at 100 "
        "(7.85). The bound is proven for one body about one point mass held still; a body "
        "pulled by other bodies of the World is read by the assumption that the nearest mass "
        "sets the radius, each pair by its own crossing rate |J_ij (v_i - v_j)| / |a_ij|, so "
        "pulls that cancel on a body do not raise the rate, and a pull that does not come from a point mass (a constant force, "
        "another exponent, another metric) by the same rate without a derived radius.",
        [
            "physics.gravitation.laws.pull_rate",
            "physics.gravitation.laws.unproven_orbit",
            f"{_WORLD}._estimated_step",
            f"{_WORLD}.step",
            f"{_WORLD}.restart",
            "simulation.scene.Scene.estimate_trust",
            "simulation.observables.readings.world_estimate",
            "simulation.observables.readings._untrusted_ranges",
        ],
        [
            f"{_ERROR}test_the_pull_rate_reads_the_frequency_and_the_crossing_rate_of_one"
            "_point_mass",
            f"{_ERROR}test_the_turn_flags_the_close_passes_the_remainder_does_not_see",
            f"{_ERROR}test_pulls_that_cancel_on_a_body_leave_its_turn_to_its_pairs",
            f"{_ERROR}test_each_step_whose_turn_passes_the_limit_carries_its_own_flag",
            "tests/test_simulation_gravitation.py::test_a_close_pass_under_verlet_flags_its_first"
            "_step_by_the_turn_in_the_laws_table",
            f"{_ERROR}test_the_flag_rises_at_or_before_every_miss_on_the_ellipses",
            f"{_ERROR}test_the_turn_bound_is_proven_on_every_served_ellipse_and_the_limit_sits"
            "_under_half_of_it",
            f"{_ERROR}test_the_box_bound_lies_under_every_place_of_its_box",
            f"{_ERROR}test_the_turn_bound_is_proven_on_every_hyperbola",
            f"{_ERROR}test_the_hyperbola_box_and_corner_bounds_lie_under_every_place_they_cover",
            f"{_ERROR}test_only_the_nearest_collision_pair_lies_on_the_hyperbola_s_branch",
            f"{_ERROR}test_a_step_is_flagged_at_the_limit_itself",
            f"{_ERROR}test_an_orbit_outside_the_proof_is_flagged_from_its_first_step_and_runs_on",
            f"{_ERROR}test_a_near_radial_orbit_near_its_collision_is_flagged",
        ],
    ),
    Assumption(
        "A5.41",
        "The tide is the difference of two pulls, its leading term bounded",
        "A source's tidal acceleration at a point of a planet is its pull there less its pull "
        "at the planet's centre, each gravity.acceleration's, as vectors. For an offset r from "
        "the centre and a distance d to the source, r < d, its first term in r / d is "
        "(k / d^(n + 1)) ((n + 1)(u . r) u - r), with k = G M (1 m)^(n - 2) and u the unit "
        "vector from the source to the centre: 2 G M r / d^3 outward along the line and "
        "G M r / d^3 inward across it for the inverse square. What the first term leaves out "
        "is at most n (n + 1) k r^2 / (2 (d - r)^(n + 2)), Taylor's remainder with the field's "
        "second derivative along any direction at most n (n + 1) k / rho^(n + 2): for the Moon "
        "at the Earth's surface 2.92e-8 m/s^2, 2.7 % of the leading 1.10e-6 m/s^2. A point as "
        "far from the centre as the source is refused.",
        [
            f"{_TIDES}._inside",
            f"{_TIDES}.tidal_acceleration",
            f"{_TIDES}.leading_term",
            f"{_TIDES}.remainder_bound",
        ],
        [
            f"{_TIDE_TESTS}test_the_tide_is_two_pulls_apart_and_its_leading_term_agrees_within"
            "_the_bound",
            f"{_TIDE_TESTS}test_a_point_as_far_out_as_the_source_is_refused",
        ],
    ),
    Assumption(
        "A5.42",
        "The equilibrium tide: the sea stands level on the tidal potential at every moment",
        "Newton's equilibrium tide takes the sea's surface to lie at every moment where the "
        "planet's pull and the tide's potential sum to a constant, over a rigid planet wholly "
        "covered by the sea: g h + phi_tide = const, so the range from high water under the "
        "source to low water across it is (n + 1) k R^2 / (2 g d^(n + 1)), 0.535 m for the "
        "Moon and 0.246 m for the Sun. Two sources at an angle psi raise a range "
        "sqrt(H1^2 + H2^2 + 2 H1 H2 cos 2 psi): 0.781 m aligned (spring) and 0.289 m at right "
        "angles (neap). The sources lie in the planet's equatorial plane, so at latitude phi "
        "the range is H cos^2 phi, a latitude beyond 90 degrees refused. Left out, each "
        "named with its limit: the sea's own motion (to stay under the Moon the bulge sweeps "
        "the equator at 450 m/s, and a long wave in an ocean 4 km deep runs at sqrt(g h), "
        "198 m/s, so the sea cannot keep up), resonance of basins and shelves (the Bay of Fundy's mouth "
        "reads 5.59 m, 20.8 times the 0.268 m of the equilibrium range at its 44.9 degrees "
        "north), the coasts that block the bulge, the "
        "solid Earth's own tide and the bulge's own pull (Love's numbers, a factor near "
        "0.69), and tidal friction. A source inside the planet's radius is refused.",
        [f"{_TIDES}.equilibrium_range", f"{_TIDES}.combined_range", f"{_TIDES}.local_range"],
        [
            f"{_TIDE_TESTS}test_newtons_equilibrium_tide_is_0_535_m_from_the_moon_and_0_246_m"
            "_from_the_sun",
            f"{_TIDE_TESTS}test_spring_and_neap_ranges_are_the_sum_and_difference",
            f"{_TIDE_TESTS}test_the_range_at_a_latitude_is_cos_squared_of_the_equators",
            "tests/test_tier5_tide_presets.py::test_the_bay_of_fundys_mouth_reads_twenty_times_its"
            "_local_equilibrium_range",
        ],
    ),
    Assumption(
        "A5.43",
        "A pull is given by its G M where G M is what is measured",
        "The Sun's, the planets' and the Moon's pulls are measured as the product G M, from "
        "orbits, far better than G alone: the Sun's G M to 2 parts in 10^10, the Earth's to "
        "6 in 10^9 and the Moon's to 6 in 10^8 at three standard uncertainties, G to 6.7 in "
        "10^5 (IERS Conventions 2010, Table 1.1; GRAIL; CODATA 2018). A body may be given by "
        "its G M, in m^3/s^2: its pull on another body is m k / r^2 with k its G M, and G's "
        "range does not enter it. Its mass, for its inertia, momentum and energy, is G M / G "
        "and carries G's range; where a body's mass is what is measured, its pull stays "
        "G m. Given as a mass G M / G, a body's pull would be G (G M / G), G's range twice "
        "over, and the World would carry it as two inputs that do not know they are one: "
        "over a synodic month the Moon's distance from the Earth spread by 1.1e7 m. A body "
        "is given by exactly one of a mass and a G M; a G M of another "
        "dimension is refused.",
        [
            "physics.gravitation.fields.Gravitation.by_gm",
            "physics.gravitation.fields.Gravitation._strength",
            "physics.gravitation.fields.Gravitation.pair_force",
            "physics.gravitation.fields.Gravitation.pair_energy",
        ],
        [
            "tests/test_tier5_gm_pulls.py::test_a_pull_given_by_g_m_carries_g_ms_range_alone",
            "tests/test_tier5_gm_pulls.py::test_a_field_of_bodies_given_by_g_m_has_no_g_to_seed",
            "tests/test_tier5_gm_pulls.py::test_a_g_m_of_another_dimension_is_refused",
            "tests/test_tier5_gm_pulls.py::test_a_body_is_given_by_a_mass_or_a_g_m_not_both",
            "tests/test_tier5_gm_pulls.py::test_a_month_of_the_sun_earth_and_moon_by_g_m_keeps"
            "_the_moons_distance_to_tens_of_metres",
        ],
    ),
    Assumption(
        "A5.45",
        "A centred planet may turn, and its frame is read by the change of frame",
        "A scene centred on its planet (A5.27, centred) is inertial, its origin the planet's "
        "centre, z toward the north pole. Asked to, the planet turns about z at its sidereal "
        "rate, the Earth's 7.292115e-5 rad/s (IERS 2010, GRS80's nominal rate, 1e-11 rad/s "
        "taken as its range), its rotation angle Omega t from t = 0; its angle on a date (UT1, "
        "the Earth rotation angle) is not yet held. Bodies need neither a Coriolis nor a "
        "centrifugal term, the frame being inertial; the ground and every place on it are "
        "carried at Omega k x x. The turning frame reads a body at x' = R(-theta) x, "
        "v' = R(-theta)(v - Omega k x x), and adds -Omega k x (Omega k x x') and -2 Omega k x v', "
        "each a Vector operation by Rodrigues's turn. Left out: the precession and nutation of "
        "the pole (50.3 arcseconds a year), polar motion (about 0.3 arcseconds) and the change "
        "of the day's length (milliseconds a day).",
        [
            "physics.rotation.planet_frame.turned",
            "physics.rotation.planet_frame.ground_place",
            "physics.rotation.planet_frame.seen",
            "simulation.scene.Scene.set_planet",
            "simulation.scene.Scene.planet_fixed",
        ],
        [
            "tests/test_tier5_oblate.py::test_cape_canaverals_ground_is_carried_east_at_408"
            "_metres_a_second",
            "tests/test_tier5_oblate.py::test_the_turning_frame_reads_a_body_at_rest_on_the_ground"
            "_at_rest_with_its_centrifugal_pull",
            "tests/test_tier5_oblate.py::test_a_body_in_orbit_of_a_turning_centred_earth_runs",
        ],
    ),
    Assumption(
        "A5.46",
        "A centred planet's field may hold its oblateness to degree 2",
        "The Earth's potential to degree 2 is phi = -(G M/r)[1 - J2 (a_E/r)^2 P2(sin lat)], "
        "P2(s) = (3 s^2 - 1)/2, the latitude geocentric, the pole the scene's last axis; "
        "J2 = 1.0826359e-3 (sigma 1e-10) and a_E = 6378136.6 m (sigma 0.1 m), IERS Conventions "
        "2010, Table 1.1, zero-tide; EGM2008's tide-free J2 lies 6e-9 away. The pull is "
        "-grad phi by the calculus's gradient in the potential formulation, and the same "
        "gradient worked by hand in the force formulation; the two agree within their ranges. "
        "Only a centred planet, in Euclidean space, holds it; in a plane of two axes the plane "
        "is the equator. Left out: the terms above degree 2, the largest J3 = -2.53e-6 and "
        "J4 = -1.62e-6 (EGM2008), whose pull is at most |J3| (a_E/r)^3 of the central pull "
        "(2.3e-6 in Apollo 11's parking orbit), and the Moon's J2, which waits for GRAIL's "
        "coefficients. The node of an orbit turns at -(3/2) n J2 (a_E/p)^2 cos i, first order "
        "in J2, its range 8 J2 (a_E/p)^2 of itself (physics.gravitation.oblate).",
        [
            "physics.gravitation.fields.PlanetField",
            "physics.gravitation.fields.PlanetField.potential_at",
            "physics.gravitation.fields.PlanetField.field_at",
            "physics.gravitation.oblate.nodal_rate",
            "physics.rotation.nodes.read_turn",
            "simulation.scene.Scene.set_oblateness",
        ],
        [
            "tests/test_tier5_oblate.py::test_the_oblate_pull_is_minus_the_gradient_of_the_degree"
            "_2_potential_in_both_formulations",
            "tests/test_tier5_oblate.py::test_a_parking_orbit_node_drifts_7_6_degrees_a_day",
            "tests/test_tier5_oblate.py::test_an_oblate_field_needs_a_centred_planet",
            "tests/test_tier5_oblate.py::test_the_engines_j2_and_equatorial_radius_are_the_figures"
            "_iers_prints",
        ],
    ),
    Assumption(
        "A5.47",
        "A body's pull from a body with a radius is the point mass's only outside its surface",
        "A body with a radius is a sphere whose pull on a body outside it is G M / r^2 toward "
        "its centre, as if its mass were at the centre (Newton's shell theorem, Principia Book I, "
        "Section XII, Props. 70-73). Inside it the pull is the mass within the body's place, "
        "falling linearly to zero at the centre: not G M / r^2. So the point-mass pull holds only "
        "for r >= R, R the attracting body's radius. The engine refuses a body whose place may lie "
        "inside that radius: the separation's range must lie at or beyond R, else the run stops, "
        "naming both bodies, the separation's range and R. A body with no radius is a point and "
        "is not checked. Bent (A0.43): a scene may let a body lie inside a radius, taking the "
        "point-mass pull there, which is wrong inside a uniform sphere. Left out: the planet's "
        "pull of a set_planet scene (A5.27) is not checked here; its sphere is a model, and its "
        "height is the ground's (A5.21).",
        [
            "physics.gravitation.fields.Gravitation.forces",
            "physics.gravitation.fields.Gravitation._outside",
            "physics.gravitation.fields.Gravitation.by_radius",
            "simulation.scene.Scene._by_gm",
            "simulation.epistemic.bends._inside_changed",
        ],
        [
            "tests/test_tier5_inside_a_planet.py::test_a_shot_fired_at_3_km_s_from_100_km_up_is"
            "_refused_when_it_reaches_the_surface",
            "tests/test_tier5_inside_a_planet.py::test_a_circular_orbit_at_7_9_km_s_runs_a_full"
            "_period_with_no_refusal",
            "tests/test_tier5_inside_a_planet.py::test_a_body_with_no_radius_is_a_point_and_is"
            "_never_refused",
            "tests/test_tier5_inside_a_planet.py::test_a_scene_that_bends_a5_47_may_let_a_body"
            "_lie_inside_a_radius",
        ],
    ),
    Assumption(
        "A5.48",
        "A body's gravitational mass is its inertial mass",
        "The mass gravitation acts on, and by which a body pulls, is the mass in its kinetic energy, so every body "
        "falls alike whatever it is made of (the weak equivalence principle). Measured: MICROSCOPE's titanium and "
        "platinum fall alike to eta = -1.5e-15 +- 2.75e-15 (simulation/datasets/falling.py). A body of the general "
        "path may state a gravitational_mass; where it differs from its mass the program is refused unless it bends "
        "this (A0.43). Newton's pull and reaction share one gravitational mass, active and passive. General "
        "relativity holds the two as one, so post-Newtonian stepping refuses the bend.",
        [
            "simulation.language.lowering.action._Rows._particle",
            "simulation.solvers.action_world.gravitation_u",
        ],
        [
            "tests/test_language_gaps.py::test_a_gravitational_mass_apart_from_the_inertial_mass_falls_faster"
            "_and_needs_the_bend_of_a5_48",
        ],
    ),
)

TIER = 5  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
