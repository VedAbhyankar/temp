"""Tier 6's engine assumptions, the ones rotation brings, in Tier 0's registry form.

The assumptions of Tiers 0 to 5 still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier6_rotation"
_TESTS = "tests/test_tier6_rotation.py::"

ASSUMPTIONS = (
    Assumption(
        "A6.1",
        "The units of turning",
        "An angle is a plain number in radians; an angular velocity is radians per second; a "
        "torque is a newton metre, the dimension of a joule; a moment of inertia is a kilogram "
        "square metre; an angular momentum a kilogram square metre per second.",
        [f"{_PKG}.units"],
        [f"{_TESTS}test_a_torque_for_a_time_changes_the_spin_by_tau_dt_over_i"],
    ),
    Assumption(
        "A6.2",
        "A shape gives a moment of inertia",
        "A body's shape spreads its mass evenly: a disc's moment of inertia about its centre is "
        "1/2 m r^2, a solid ball's 2/5 m r^2, a box's m (w^2 + h^2) / 12, a thin rod's m L^2 / 12, a dumbbell's m L^2 / 4. "
        "About a parallel axis at distance d it is I + m d^2.",
        [
            f"{_PKG}.shapes.Disc.inertia",
            f"{_PKG}.shapes.Ball.inertia",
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
        "A rigid body is Tier 2's particle with a shape, an orientation and a spin; its "
        "orientation is a single angle, so it lives in a scene of two axes. Turning in three "
        "axes waits for a scene that needs it.",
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
)
