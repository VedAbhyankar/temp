"""Every assumption Tier 8's engine adds, with where it is enforced and checked.

The assumptions of Tiers 0 to 7 still hold. Engine and simulation share the tier's numbers:
the engine's run A8.1 to A8.8, A8.10, A8.11, A8.13, A8.14, A8.21, A8.23 to A8.29, the simulation's
A8.12 and A8.15 to A8.20 and A8.22 (simulation/tier_assumptions/tier8.py). A8.9, the driven body, waits
for its scene. The tuple lists them in the order they were made, which is their numeric order.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.constraints"
_T = "tests/test_tier8_constraints.py::test_"
_W = "tests/test_tier8_turn_within.py::test_"
_SLOPE = "tests/test_tier7_block_on_a_slope.py::test_a_steel_block_on_a_steel_slope_at_30_degrees_stays_put"
_STACK = (
    "tests/test_tier7_stacking.py::"
    "test_three_stacked_boxes_rest_for_a_second_within_a_hundredth_of_a_millimetre"
)

ASSUMPTIONS = (
    Assumption(
        "A8.1",
        "Coulomb's friction at a point",
        "A sliding point's friction is mu_k times its normal force, against the sliding; a "
        "sticking point's is at most mu_s times it. In a flat scene the cone is a wedge of "
        "half-angle atan mu_s about the normal, two clamps on one number.",
        [f"{_PKG}.constraint._update", f"{_PKG}.contact.ContactConstraint._friction_row"],
        [f"{_T}a_steel_block_on_a_40_degree_slope_slides_at_g_times_sin_less_mu_k_cos", _SLOPE],
    ),
    Assumption(
        "A8.2",
        "Sticking or sliding, decided by the ranges",
        "A point sticks while its sliding speed's range holds zero at the step's start and "
        "slides when the range excludes it; a sticking point still moving at its ceiling after "
        "the passes slides with mu_k from the step's start, the error at most (mu_s - mu_k) P_n "
        "declared.",
        [f"{_PKG}.friction.sliding_state", f"{_PKG}.constraint._broke_loose",
         f"{_PKG}.declared._broke_loose"],  # fmt: skip
        [f"{_T}a_steel_block_on_a_40_degree_slope_slides_at_g_times_sin_less_mu_k_cos",
         f"{_T}a_held_block_keeps_one_stretch_of_its_calculator_at_rest_and_sliding"],  # fmt: skip
    ),
    Assumption(
        "A8.3",
        "Friction's coefficients",
        "Both coefficients are plain numbers, at least zero, the kinetic at most the static. A "
        "scene may bend it (A0.43): friction that pushes admits a kinetic coefficient below "
        "zero, pushing along the sliding; static below kinetic admits the kinetic above the "
        "static. The static coefficient is at least zero in every rule.",
        [f"{_PKG}.friction.checked_friction", f"{_PKG}.constraint._update"],
        [f"{_T}checked_friction_refuses_a_kinetic_coefficient_above_the_static",
         f"{_T}a_universe_whose_friction_pushes_speeds_a_shoved_block_up_at_0_2_g"],  # fmt: skip
    ),
    Assumption(
        "A8.4",
        "A constraint is kept on velocities",
        "After the solve each row's rate J v equals its target, to the residual measured, by an "
        "impulse along J^T; the solve runs on nominal values, island by island.",
        [f"{_PKG}.constraint.solve", f"{_PKG}.constraint._passes",
         f"{_PKG}.joints.DistanceJoint.prepare"],  # fmt: skip
        [f"{_T}a_disc_on_a_distance_joint_keeps_its_length"],
    ),
    Assumption(
        "A8.5",
        "An ideal joint does no work",
        "A fixed, ideal joint's impulse lies along J^T; its power, impulse times residual over "
        "the step, agrees with zero within |P| |r| / dt.",
        [f"{_PKG}.joints.DistanceJoint.power", f"{_PKG}.joints.RevoluteJoint.power"],
        [f"{_T}the_readings_give_each_joint_and_each_friction_point"],
    ),
    Assumption(
        "A8.6",
        "A memory: warm starting",
        "A constraint that persists starts each step's solve from its last accumulated impulse, "
        "the part the step already applied taken out first; a joint persists, and a contact "
        "persists when its features match. A contact that begins within the step is an impact: "
        "its impulse, restitution included, is carried neither as a warm start nor as a force; "
        "a persisting point that separates, its rate above the range its bodies' declared "
        "velocities give it, is warm started with none.",
        [f"{_PKG}.constraint._solve_island", f"{_PKG}.constraint._remove_applied",
         f"{_PKG}.contact.ContactConstraint.warm", f"{_PKG}.contact.ContactConstraint.impulses"],
        [_STACK, f"{_T}a_warm_started_bounce_carries_no_impact_into_the_next_step",
         f"{_T}a_resting_stack_keeps_its_warm_start"],
    ),
    Assumption(
        "A8.7",
        "Position correction",
        "A projection moves places along M^-1 J^T and leaves velocities alone; Baumgarte's "
        "correction adds -beta C / dt to the target, a what-if; the distance moved is declared.",
        [f"{_PKG}.correction.project", f"{_PKG}.correction.bias"],
        [f"{_T}a_disc_on_a_distance_joint_keeps_its_length"],
    ),
    Assumption(
        "A8.8",
        "The ranges a solve declares, estimated",
        "A velocity after the solve is widened by the ranges it had, carried by the solve's "
        "derivative (each turned part carried as a vector), by what the passes left "
        "undone, by the rows' spread over the geometries the ranges allow (a joint's line turned "
        "by its reach across it alone; each joint row's and each held contact row's part carried "
        "as a vector), by each row's turn within the step, and by a "
        "coefficient's range. The turn within the step is a first-order estimate: the row's "
        "impulse acts at its mean pull over the step, and each body's velocity within the step "
        "stays within the step's whole change of it; a fresh contact's turn is Tier 7's drift "
        "(A7.10).",
        [f"{_PKG}.declared.estimated", f"{_PKG}.declared._within",
         f"{_PKG}.joints.direction_range", f"{_PKG}.constraint._tier8_ranges",
         f"{_PKG}.declared._with_turn", f"{_PKG}.within.turned_coefficients"],  # fmt: skip
        [f"{_T}a_disc_swung_from_level_holds_its_ranges_past_0_268_s",
         f"{_T}a_joints_line_turns_within_its_proven_range",
         f"{_W}a_bar_pinned_at_its_end_keeps_the_true_swing_in_its_ranges",
         f"{_W}a_bob_on_a_taut_rope_keeps_the_true_swing_in_its_ranges",
         f"{_W}a_disc_hung_by_its_rim_keeps_the_true_motion_until_its_ranges_refuse",
         f"{_W}a_bob_on_a_rod_kept_per_axis_keeps_the_true_swing_in_its_ranges",
         f"{_W}a_block_sliding_down_a_slope_keeps_the_true_slide_in_its_ranges"],  # fmt: skip
    ),
    Assumption(
        "A8.10",
        "A constraint's force",
        "A constraint's force is its impulse over the step, acting on the body through the next "
        "step; it is known to what the passes left undone, in its own step and the step before.",
        [f"{_PKG}.constraint.Constraint.force", f"{_PKG}.constraint._without_applied"],
        [f"{_T}a_held_block_keeps_one_stretch_of_its_calculator_at_rest_and_sliding"],
    ),
    Assumption(
        "A8.11",
        "The pendulum's period by the AGM",
        "A pendulum's period is 4 sqrt(L / g) K(sin(theta0 / 2)), K by Gauss's arithmetic-geometric "
        "mean, its range the mean's bracket; the small-angle period is its limit within k^2 / 4 "
        "to k^2 / (4 (1 - k^2)).",
        ["mathematics.special.elliptic.arithmetic_geometric_mean", f"{_PKG}.pendulum.small_angle_error"],
        [f"{_T}a_pendulum_swung_to_90_degrees_takes_2_36661_s",
         f"{_T}the_small_angle_error_at_5_degrees_lies_within_its_proven_bounds",
         f"{_T}the_bob_from_level_reaches_the_bottom_at_the_agm_quarter_period"],  # fmt: skip
    ),
    Assumption(
        "A8.13",
        "A rope pulls and cannot push",
        "A rope holds its anchors at most its length apart: while slack it has no row, and taut "
        "its impulse is at least zero, a pull.",
        [f"{_PKG}.joints.RopeJoint", f"{_PKG}.joints.RopeJoint.prepare"],
        [f"{_T}a_slack_rope_holds_nothing_and_the_bob_falls_freely"],
    ),
    Assumption(
        "A8.14",
        "The revolute block is never singular",
        "A revolute joint's 2 by 2 block is solved by Cramer's rule; its determinant is at least "
        "(1 / m_a + 1 / m_b)^2 for a moving pair, so its inverse exists, and a determinant whose "
        "range may reach zero is refused.",
        [f"{_PKG}.joints.block_inverse", f"{_PKG}.joints.RevoluteJoint.prepare"],
        [f"{_T}a_bar_pinned_at_one_end_keeps_its_pin"],
    ),
    Assumption(
        "A8.21",
        "A joint island's error in Lohner's turned frame, estimated",
        "The error of bodies held at their centres by distance joints is carried as a box in a "
        "frame the step's Jacobian turns and a QR factorisation keeps square, the part across "
        "the joints set by the joints themselves; each step adds its own error: Euler's, the "
        "widening, the passes' residual, the curvature beyond first order, and the impulse's "
        "turn within the step, |z| (|v| + |dv|) dt / (2 L - delta) across the line. The ranges "
        "are first-order estimates: the Jacobian D is taken at the nominal state, where Lohner "
        "(1987) and Nedialkov and Jackson enclose it over the set, and the turn takes the pull "
        "at its mean over the step.",
        ["mathematics.analysis.lohner.advance", "mathematics.analysis.lohner._turning", "mathematics.analysis.lohner._beyond_first",
         "mathematics.analysis.lohner._kick"],  # fmt: skip
        ["tests/test_tier8_lohner.py::test_the_bob_from_level_keeps_the_true_swing_in_its_range",
         "tests/test_tier8_lohner.py::test_a_5_degree_swing_keeps_the_true_swing_past_one_period"],
    ),
    Assumption(
        "A8.23",
        "A round body touches at its rim",
        "A disc's, a ball's or a ring's contact point lies on the normal through its centre at "
        "its radius (A7.5): from body a at +R n, from body b at -R n, whatever the centre's place "
        "and however deep the overlap. The rows act there, a contact that persists and one that "
        "began within the step alike, and their ranges take the offset as that one Vector "
        "relation, its range R's and the normal's. The point less the centre would carry the "
        "centre's range twice, and the overlap's midpoint lies R - d/2 from the centre, which "
        "reads a rolling ball as sliding at omega d/2.",
        [f"{_PKG}.contact.offset", f"{_PKG}.declared._rim", f"{_PKG}.declared.wide",
         f"{_PKG}.declared.geometric"],  # fmt: skip
        ["tests/test_tier8_rolling.py::"
         "test_a_disc_rolls_down_30_degrees_at_two_thirds_g_sin_theta_within_its_ranges",
         "tests/test_tier8_folio_shelf.py::"
         "test_a_ball_landing_rolling_rolls_on_at_its_speed_within_narrow_ranges"],
    ),
    Assumption(
        "A8.24",
        "Static friction grows with the time at rest",
        "A sticking point's static coefficient depends on the seconds t its pair's relative "
        "sliding has stayed at zero, and on that alone: not on the load history, the "
        "temperature or the "
        "sliding before. A scene chooses one of two forms. The saturating form mu_s(t) = mu_inf - "
        "(mu_inf - mu0) exp(-t / tau) is fitted to Coulomb's oak on oak (1785), and rejected there "
        "beyond 5 sigma (mu_0 = mu_k = 0.108, chi-squared 6042 on 3 degrees of freedom): the oak "
        "needs two time scales. "
        "Dieterich's form mu0 + b ln(1 + t / c) is the form for rock (1972); its parameters are "
        "untraced and no preset uses them. A pair with no repose law keeps a constant mu_s, the "
        "default; kinetic friction is unchanged. A scene may start a touching pair with its rest "
        "age already set (simulation/scene.py, set_rest_age), so a run begins at a rest time: "
        "the counter runs on from it while the pair sticks, and stops when it slides.",
        [f"{_PKG}.friction.ReposeLaw.static_at", f"{_PKG}.friction.SaturatingRepose.static_at",
         f"{_PKG}.friction.Friction.coefficient",
         f"{_PKG}.contact.ContactConstraint._friction_row",
         "simulation.scene.Scene.set_rest_age"],  # fmt: skip
        ["tests/test_tier8_repose.py::test_a_repose_law_raises_mu_s_with_the_time_at_rest",
         "tests/test_tier8_repose.py::test_a_constant_mu_s_is_unchanged_by_the_time_at_rest",
         "tests/test_tier8_repose.py::test_a_saturating_repose_law_rises_and_levels_off",
         "tests/test_tier8_repose.py::test_coulombs_oak_rejects_the_single_timescale_fit",
         "tests/test_tier8_repose_scene.py::test_a_pair_starts_with_its_rest_age_already_counted"],
    ),
    Assumption(
        "A8.25",
        "A round body leaves a convex corner when its ranges decide that the corner cannot push",
        "A round body's contact with a convex corner of a polygon ends where the ranges decide that "
        "the normal force the corner would need is negative, v_perp^2 > R (-f . n) at the lower "
        "bound of the left side and the upper bound of the right, v_perp the velocity across the "
        "normal n, f the field's pull there (no other force is counted), and allow that the body "
        "moves away from the corner (v . n > 0 at its upper bound; the direction is not decided). "
        "The condition is v^2 > g R cos theta whatever the inertia, which enters only through v. "
        "The body then flies freely with its velocity and spin: "
        "its contact's force ends and its calculator starts free flight at that step boundary, "
        "whether or not other bodies still touch. Undecided cases keep the "
        "corner contact as before.",
        ["simulation.mechanics.contacts._leaving", "physics.collision.narrow._polygon_disc",
         "simulation.mechanics.constraints._released"],  # fmt: skip
        ["tests/test_tier8_folio_shelf.py::"
         "test_a_ball_rolling_off_a_table_edge_flies_on_the_parabola_of_a_free_fall",
         "tests/test_tier8_folio_shelf.py::"
         "test_folio_116v_from_828_punti_lands_where_the_energy_law_puts_it_rolling_and_sliding"],
    ),
    Assumption(
        "A8.26",
        "A string over a wheel is inextensible and held taut",
        "A pulley's two legs keep their lengths' sum at the string's length: its row is an "
        "equality, with no clamp, so the impulse may take either sign while the string is taut "
        "(the joint is not slack-able). The arc on the wheel is constant and absorbed in the "
        "length; the legs run from the tangent points, so a body hangs straight below its tangent. "
        "Its limit: the tangent points are fixed at the axle -/+ R x, the ends of the wheel's "
        "level diameter. The legs' directions are exact while each leg is vertical; a leg at "
        "another angle, such as Amontons's level leg, is a string turned at a fixed point, a "
        "frictionless peg, whose touching point differs from the true tangent point.",
        [f"{_PKG}.joints.PulleyJoint.violation", f"{_PKG}.correction._pulley"],
        ["tests/test_tier8_pulley.py::test_atwood_with_massive_wheel_falls_at_the_closed_form_and_holds_its_string",
         "tests/test_tier8_pulley.py::test_atwood_with_ideal_wheel_falls_at_g_times_the_mass_difference"],  # fmt: skip
    ),
    Assumption(
        "A8.27",
        "A massive wheel turns without slipping, its two rows",
        "A wheel of moment I and radius R turns with the string: n_1 . v_1 - R w = 0 on the left "
        "leg and n_2 . v_2 + R w = 0 on the right, w counterclockwise. Each leg has its own "
        "tension, so T_1 - T_2 = I alpha / R follows from the wheel's torque, and the rows are "
        "solved as one block with K_12 = -R^2 / I. Its limit: the rows turn the wheel and do not "
        "push its centre, which the axle's revolute joint holds; the axle's reading carries the "
        "wheel's weight alone, and a real axle bears the legs' pulls T_1 + T_2 as well.",
        [f"{_PKG}.joints.PulleyJoint._prepare_wheel", f"{_PKG}.joints.PulleyJoint._wheel_k"],
        ["tests/test_tier8_pulley.py::test_atwood_with_massive_wheel_falls_at_the_closed_form_and_holds_its_string"],  # fmt: skip
    ),
    Assumption(
        "A8.28",
        "The string has no mass",
        "A pulley's string carries no inertia: each row's K is the two bodies' and the wheel's, "
        "with no term for the string. A string's mass would add its own to the effective mass; "
        "the closed forms of Atwood's machine assume it away.",
        [f"{_PKG}.joints.PulleyJoint.prepare"],
        ["tests/test_tier8_pulley.py::test_atwood_with_ideal_wheel_falls_at_g_times_the_mass_difference"],  # fmt: skip
    ),
    Assumption(
        "A8.29",
        "The wheel's axle is frictionless",
        "The wheel is pinned at its centre by a revolute joint, and its turn meets no friction "
        "torque: the only torques on it are the two legs' tensions, so its wheel K has no axle "
        "term.",
        [f"{_PKG}.joints.PulleyJoint._wheel_k"],
        ["tests/test_tier8_pulley.py::test_atwood_with_massive_wheel_falls_at_the_closed_form_and_holds_its_string"],  # fmt: skip
    ),
)

TIER = 8  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
