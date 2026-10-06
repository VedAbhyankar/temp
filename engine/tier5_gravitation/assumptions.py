"""Every assumption Tier 5's engine adds, stated, with where it is enforced and
checked, in Tier 0's form. A5 is the spec's Foundational Assumptions Registry
entry that first holds here; T5.n are Tier 5's own. The assumptions of Tiers 0
to 4 still hold."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_GRAVITY = "engine.tier5_gravitation.gravity"
_WORLD = "engine.tier5_gravitation.integrators.World"
_TESTS = "tests/test_tier5_gravitation.py::"

ASSUMPTIONS = (
    Assumption(
        "A5",
        "Forces act instantly at a distance",
        "A body's gravitational pull on another depends on where the other is at the same "
        "moment, however far apart they are: the force has no speed and no delay.",
        [f"{_GRAVITY}.acceleration", "engine.tier5_gravitation.integrators.mutual_gravitation"],
        [
            f"{_TESTS}test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line"
            "_between"
        ],
    ),
    Assumption(
        "T5.1",
        "G is a measured constant",
        "Newton's constant is CODATA 2018's 6.67430e-11 m^3 kg^-1 s^-2, its range CODATA's "
        "standard uncertainty: a measurement's range, not a proof's, carried into every "
        "gravitational force and energy.",
        ["engine.tier5_gravitation.units"],
        [
            f"{_TESTS}test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line"
            "_between"
        ],
    ),
    Assumption(
        "T5.2",
        "Gravitation is G m1 m2 over r squared",
        "Two bodies attract each other along the line between them with a force of size "
        "G m1 m2 / r^2, equal and opposite: the first force that depends on where another "
        "body is.",
        [f"{_GRAVITY}.acceleration", f"{_GRAVITY}.force"],
        [
            f"{_TESTS}test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line"
            "_between"
        ],
    ),
    Assumption(
        "T5.3",
        "A force is the negative gradient of its potential",
        "A force that comes from a potential energy U is -grad U; the engine derives it "
        "exactly, by differentiating U forward in its own interval arithmetic, with no "
        "difference quotient and no step to choose.",
        ["engine.tier5_gravitation.potential.force_from", f"{_GRAVITY}.potential_energy"],
        [f"{_TESTS}test_the_force_is_the_negative_gradient_of_the_potential_derived_exactly"],
    ),
    Assumption(
        "T5.4",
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
        "T5.5",
        "Truncation proven where it can be, estimated where it cannot",
        "Under a uniform field a step's truncation is known exactly and declared in the "
        "ranges. Under forces that depend on position it is estimated, not proven: a shadow "
        "run at half the step is carried beside the full-step run, and their gap, times "
        "2^p / (2^p - 1) for an integrator of order p, is declared as the full-step run's "
        "global error. An estimate's range may miss the truth; the closed-form orbit checks "
        "whether it does.",
        [
            f"{_WORLD}._proven_truncation",
            f"{_WORLD}._estimated_step",
            f"{_WORLD}.restart",
            f"{_WORLD}.applied_accelerations",
        ],
        [
            f"{_TESTS}test_every_step_encloses_the_true_circular_orbit",
            f"{_TESTS}test_explicit_eulers_declared_error_grows_until_it_cannot_say_where_the"
            "_body_is",
        ],
    ),
)
