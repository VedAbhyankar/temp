"""Tier 6's engine assumptions, the ones rotation brings, in Tier 0's registry form.

The assumptions of Tiers 0 to 5 still hold.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.rotation"
_TESTS = "tests/test_tier6_rotation.py::"
_SPACE = "tests/test_tier6_space.py::"
_SP = f"{_PKG}.space"
_CF = f"{_PKG}.closed_form_space"
_SHAPES = f"{_PKG}.shapes"

ASSUMPTIONS = (
    Assumption(
        "A6.1",
        "The units of turning",
        "An angle is a plain number in radians; an angular velocity is radians per second; a "
        "torque is a newton metre, the dimension of a joule; a moment of inertia is a kilogram "
        "square metre; an angular momentum a kilogram square metre per second.",
        ["mathematics.core.units_rotation"],
        [f"{_TESTS}test_a_torque_for_a_time_changes_the_spin_by_tau_dt_over_i"],
    ),
    Assumption(
        "A6.2",
        "A shape gives a moment of inertia",
        "A body's shape spreads its mass evenly: a disc's moment of inertia about its centre is "
        "1/2 m r^2, a solid ball's 2/5 m r^2, a thin ring's m r^2, a box's m (w^2 + h^2) / 12, a thin rod's m L^2 / 12, a dumbbell's m L^2 / 4. "
        "About a parallel axis at distance d it is I + m d^2.",
        [
            f"{_PKG}.shapes.Disc.inertia",
            f"{_PKG}.shapes.Ball.inertia",
            f"{_PKG}.shapes.Ring.inertia",
            f"{_PKG}.shapes.Box.inertia",
            f"{_PKG}.shapes.Dumbbell.inertia",
            f"{_PKG}.closed_form.parallel_axis",
            f"{_PKG}.body.RigidBody.inertia",
        ],  # fmt: skip
        [f"{_TESTS}test_moments_of_inertia_of_a_disc_a_box_and_a_rod_and_the_parallel_axis"],
    ),
    Assumption(
        "A6.3",
        "A torque is r cross F",
        "A force applied at a point turns a body about its centre of mass with the torque r x F, "
        "r the point's offset from the centre: in a plane one number, positive counterclockwise. "
        "The same force also moves the centre as any force does.",
        [
            f"{_PKG}.closed_form.torque",
            f"{_PKG}.body.RigidBody.apply_torque",
            f"{_PKG}.body.RigidBody.apply_force_at",
        ],  # fmt: skip
        [f"{_TESTS}test_a_torque_for_a_time_changes_the_spin_by_tau_dt_over_i"],
    ),
    Assumption(
        "A6.4",
        "Torque turns as force moves",
        "The angular acceleration is the net torque over the moment of inertia, alpha = tau / I; "
        "under a constant torque the orientation is theta0 + omega0 t + 1/2 alpha t^2. A step "
        "turns the body by forward or symplectic Euler, declaring the 1/2 |alpha| dt^2 each leaves "
        "out on its orientation, or by velocity Verlet, exact under a constant torque.",
        [
            f"{_PKG}.closed_form.angular_acceleration",
            f"{_PKG}.closed_form.orientation_at",
            f"{_PKG}.closed_form.angular_velocity_at",
            f"{_PKG}.body.RigidBody.step",
            f"{_PKG}.body.RigidBody.turn",
        ],  # fmt: skip
        [
            f"{_TESTS}test_a_torque_for_a_time_changes_the_spin_by_tau_dt_over_i",
            f"{_TESTS}test_a_rod_released_held_at_one_end_turns_at_first_with_three_g_over_two_l",
        ],
    ),
    Assumption(
        "A6.5",
        "A rigid body turns in a plane",
        "A RigidBody is Tier 2's particle with a shape, an orientation and a spin; its "
        "orientation is a single angle, so it lives in a scene of two axes. Relaxed by "
        "re-opening 2: a body turning in three axes about a centre that stays put is a "
        "SpinningBody (A6.15 to A6.20).",
        [f"{_PKG}.body.RigidBody", f"{_PKG}.body.RigidBody.step"],
        [
            f"{_TESTS}test_a_rigid_body_turns_only_in_a_plane",
            f"{_TESTS}test_a_rod_falling_with_no_torque_does_not_turn",
        ],
    ),
    Assumption(
        "A6.6",
        "A pull from far away acts where the mass is",
        "A disc's or a box's mass is taken at its centre for a pull from far away; a dumbbell's "
        "at its two lumps, so that a pull that differs across it gives a torque.",
        [
            f"{_PKG}.shapes.Disc.lumps",
            f"{_PKG}.shapes.Box.lumps",
            f"{_PKG}.shapes.Dumbbell.lumps",
            f"{_PKG}.turning.pull",
        ],
        [
            f"{_TESTS}test_moments_of_inertia_of_a_disc_a_box_and_a_rod_and_the_parallel_axis",
            f"{_TESTS}test_tier_5s_asteroid_has_its_spin_changed_by_the_pull_and_keeps_its_angular"
            "_momentum",
        ],
    ),
    Assumption(
        "A6.7",
        "Angular momentum and rotational energy",
        "A body's angular momentum about its centre is I omega, and about a point P adds the "
        "orbital part (x - P) x m v; with no torque it is kept. Its rotational kinetic energy "
        "is 1/2 I omega^2.",
        [
            f"{_PKG}.body.RigidBody.angular_momentum",
            f"{_PKG}.body.RigidBody.rotational_kinetic_energy",
        ],  # fmt: skip
        [f"{_TESTS}test_a_spinning_disc_with_no_torque_keeps_its_spin_and_its_angular_momentum"],
    ),
    Assumption(
        "A6.8",
        "A pulled body turns by Verlet, its error estimated",
        "A rigid body pulled by fixed masses is stepped by velocity Verlet in its place and its "
        "angle together; as at Tier 5, the error each step leaves out is estimated from a run at "
        "half the step and declared in the ranges of the place, the velocity, the angle and the "
        "spin.",
        [f"{_PKG}.turning.Tumbling", f"{_PKG}.turning.Tumbling.step"],
        [
            f"{_TESTS}test_tier_5s_asteroid_has_its_spin_changed_by_the_pull_and_keeps_its_angular"
            "_momentum"
        ],
    ),
    Assumption(
        "A6.14",
        "A rigid body passes a push across itself at once",
        "Tier 6 re-opened at Tier 9: a force at one point of a rigid body moves and turns the "
        "whole body within the step it acts, its far side included, as if its speed of sound "
        "were infinite. A real body carries the push at its speed of sound c, crossing a length "
        "L in tau = L/c; Tier 9 bounds what this assumption leaves out, (2/3) a tau^2 in place "
        "under a steady push and dv tau after a blow, for a uniform bar (A9.14).",
        [f"{_PKG}.body.RigidBody.apply_force_at", f"{_PKG}.body.RigidBody.step"],
        [
            f"{_TESTS}test_a_push_at_one_end_of_a_rod_moves_its_far_end_in_the_same_step",
            "tests/test_tier9_rigid_limit.py::test_a_pushed_bar_of_masses_keeps_its_far_end_still"
            "_then_stays_in_the_band",
        ],
    ),
    Assumption(
        "A6.15",
        "An inertia tensor with three principal moments",
        "Tier 6 re-opened for a body turning in three axes: its inertia tensor about its centre "
        "is diagonal in its principal axes, diag(I_1, I_2, I_3), so I u = sum of I_k u_k e_k. "
        "No moment exceeds the sum of the other two. A solid ellipsoid of semi-axes a, b, c has "
        "I_1 = m (b^2 + c^2) / 5 and its kin, its mass spread evenly.",
        [f"{_SP}.Ellipsoid.moments", f"{_SP}.InertiaTensor", f"{_SP}.InertiaTensor.apply",
         f"{_SP}.InertiaTensor.solve", f"{_SP}.InertiaTensor.of"],  # fmt: skip
        [f"{_SPACE}test_an_ellipsoid_has_the_principal_moments_of_a_fifth_m_times_the_other_two"
         "_squares"],  # fmt: skip
    ),
    Assumption(
        "A6.16",
        "Euler's equations in the body's frame",
        "A body turning in three axes about a centre that stays put obeys I dw/dt = tau - w x "
        "(I w), w and tau read along its principal axes. Its angular momentum in the scene's "
        "axes is q (I w) q*, kept with no torque, and its energy 1/2 w . I w.",
        [f"{_SP}.euler_rates", f"{_SP}.SpinningBody.angular_momentum",
         f"{_SP}.SpinningBody.energy"],  # fmt: skip
        [f"{_SPACE}test_a_free_body_keeps_its_angular_momentum_in_space_and_its_energy",
         f"{_SPACE}test_a_racket_spun_about_its_intermediate_axis_flips_at_every_half_polhode"
         "_period"],  # fmt: skip
    ),
    Assumption(
        "A6.17",
        "An orientation is a unit quaternion",
        "A body's orientation is a unit quaternion q = (s, u), turning a vector of its frame "
        "into the scene's as v + 2 s (u x v) + 2 u x (u x v), and changing as dq/dt = 1/2 q "
        "(0, w). Each step ends by dividing q by its length, after a check that |q|^2 - 1 is "
        "within 1e-9; a quaternion farther from a unit is refused.",
        [f"{_SP}.Quaternion.checked_unit", f"{_SP}.Quaternion.to_unit",
         f"{_SP}.Quaternion.rotate", f"{_SP}.Quaternion.about", f"{_SP}.orientation_rate",
         f"{_SP}._rk4", f"{_SP}._rates"],  # fmt: skip
        [f"{_SPACE}test_a_quaternion_turns_a_vector_as_a_rotation_and_is_kept_a_unit"],
    ),
    Assumption(
        "A6.18",
        "A body in space turns by Runge and Kutta, its error estimated",
        "A SpinningBody steps q and w by the classical Runge-Kutta method of order four, in "
        "binary64 on the nominal state. As at A6.8, the error is estimated from a run at half "
        "the step, |full - halves| 16/15, plus 16 units of rounding of each component for every "
        "step run, and declared in the ranges of q and w: an estimate, which holds while the "
        "run's error is small beside the motion.",
        [f"{_SP}.SpinningBody.step", f"{_SP}.SpinningBody.restart"],
        [f"{_SPACE}test_a_racket_spun_about_its_intermediate_axis_flips_at_every_half_polhode"
         "_period"],  # fmt: skip
    ),
    Assumption(
        "A6.19",
        "A point mass turns a body with a shape by its gradient",
        "A point mass M at r from a body's centre turns it with MacCullagh's torque, 3 G M / "
        "r^5 r x (I r), the potential of the body's mass expanded to its second moments; the "
        "terms of order (size / r)^3 are left out. An oblate planet's moments come from its J2 "
        "and its dynamical flattening H = (C - A) / C: C = J2 M R^2 / H, A = B = C (1 - H).",
        [f"{_SP}.gravity_gradient_torque", f"{_SP}.gravity_gradient_floats",
         f"{_SP}.InertiaTensor.oblate"],  # fmt: skip
        [f"{_SPACE}test_a_three_moment_moon_swings_about_the_line_to_its_planet_at_root_three"
         "_gamma_n",
         f"{_SPACE}test_an_oblate_planet_tilted_to_a_ring_of_mass_precesses_at_the_averaged"
         "_rate"],  # fmt: skip
    ),
    Assumption(
        "A6.20",
        "The calculator of a body in space",
        "Beside the run, closed forms with proven ranges: the polhode's period 4 K(k) / p from "
        "Jacobi's solution, for moments that surely rise, K by the arithmetic-geometric mean "
        "between its iterates; the intermediate axis's growth rate; a moon's small swing, "
        "2 pi / (n sqrt(3 gamma)); and the averaged precession of an oblate planet under rings "
        "of mass, -(3/2) sum (G M / a^3) (C - A) / (C w) cos(tilt).",
        [f"{_CF}.agm", f"{_CF}._ordered", f"{_CF}.polhode_period", f"{_CF}.growth_rate",
         f"{_CF}.small_swing_period", f"{_CF}.precession_rate"],  # fmt: skip
        [f"{_SPACE}test_a_racket_spun_about_its_intermediate_axis_flips_at_every_half_polhode"
         "_period",
         f"{_SPACE}test_an_oblate_planet_tilted_to_a_ring_of_mass_precesses_at_the_averaged"
         "_rate"],  # fmt: skip
    ),
    Assumption(
        "A6.22",
        "A rod of N lumps is the thin rod, short by m L^2 / (12 N^2)",
        "A rod built of N equal lumps at the midpoints of N equal cells has the moment of inertia "
        "sum m_i x_i^2 = (m L^2 / 12)(1 - 1/N^2), short of the thin rod's m L^2 / 12 by m L^2 / (12 N^2): "
        "that gap is the model error, the criterion being the lump spacing against the rod, 1/N. "
        "N is a whole number, at least one.",
        [f"{_SHAPES}.LumpedRod.__init__", f"{_SHAPES}.LumpedRod.lumps",
         f"{_SHAPES}.LumpedRod.inertia", f"{_SHAPES}.LumpedRod.model_error"],  # fmt: skip
        ["tests/test_tier6_lumped_rod.py::test_a_rod_of_n_lumps_has_the_continuum_moment_less_m_l"
         "_squared_over_12_n_squared",
         "tests/test_tier6_lumped_rod.py::test_the_lumps_sit_at_the_midpoints_of_equal_cells"
         "_with_equal_masses"],  # fmt: skip
    ),
)

TIER = 6  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
