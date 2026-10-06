"""Every assumption Tier 9's engine adds, with where it is enforced and checked.

The assumptions of Tiers 0 to 7 still hold. A9.8 to A9.11 come with the string; A9.17 to
A9.22, A9.24 and A9.25 are the simulation's.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier9_oscillation"
_SPRINGS = "tests/test_tier9_springs.py::"
_MATHS = "tests/test_tier9_mathematics.py::"
_LINEAR = "tests/test_tier9_linear.py::"
_CHAIN = "tests/test_tier9_chain.py::"
_CONTACTS = "tests/test_tier9_contacts.py::"
_RIGID = "tests/test_tier9_rigid_limit.py::"

ASSUMPTIONS = (
    Assumption(
        "A9.1",
        "Hooke's law",
        "A spring pulls its two ends together along the line between them with k (l - l_0), "
        "plus c (l - l_0)^3 where it has a cubic term, equal and opposite on its two ends; its "
        "stiffness is surely positive and its rest length at least zero. A spring of zero rest "
        "length pulls with k times the separation itself.",
        [
            f"{_PKG}.spring.Spring.__init__",
            f"{_PKG}.spring.Spring.tension",
            f"{_PKG}.spring.Spring.pull",
            f"{_PKG}.system.SpringSystem.forces",
        ],
        [
            f"{_SPRINGS}test_a_stretched_spring_pulls_its_two_ends_together_equally_and_stores"
            "_half_k_s_squared"
        ],
    ),
    Assumption(
        "A9.2",
        "A spring has no mass",
        "A spring stores 1/2 k (l - l_0)^2, plus 1/4 c (l - l_0)^4 with a cubic term, and "
        "carries no mass of its own; a spring with mass is built as a chain of masses.",
        [f"{_PKG}.spring.Spring.energy", f"{_PKG}.system.SpringSystem.energy"],
        [
            f"{_SPRINGS}test_a_stretched_spring_pulls_its_two_ends_together_equally_and_stores"
            "_half_k_s_squared",
            f"{_MATHS}test_a_spring_with_mass_swings_slower_by_about_a_third_of_its_mass",
        ],
    ),
    Assumption(
        "A9.3",
        "Damping is linear",
        "A dashpot resists the rate at which its two ends part, b times that rate along the "
        "line between them; drag on a body is -b v. The damping b is surely at least zero, "
        "unless the scene names the outside source that feeds a damping below zero (a wind, "
        "walkers).",
        [
            f"{_PKG}.spring.checked_damping",
            f"{_PKG}.spring.drag",
            f"{_PKG}.spring.Dashpot.pull",
            f"{_PKG}.system.SpringSystem.set_drag",
        ],
        [
            f"{_SPRINGS}test_a_dashpot_resists_the_rate_its_ends_part_and_a_damping_below_zero"
            "_needs_a_source"
        ],
    ),
    Assumption(
        "A9.4",
        "A drive comes from outside",
        "A driving force F_0 cos(Omega t + phi) depends on the time alone and comes from "
        "outside the bodies: energy is not promised while it acts.",
        [f"{_PKG}.driving.DrivingForce.__init__", f"{_PKG}.driving.DrivingForce.at"],
        [f"{_SPRINGS}test_a_drive_reads_f0_cos_omega_t_plus_phi_at_any_time"],
    ),
    Assumption(
        "A9.5",
        "exp and log with proven ranges",
        "e^x and ln x are computed from their series after a reduction, each with a range "
        "that holds the true value, rounding and the series' tail included.",
        [f"{_PKG}.functions.exp", f"{_PKG}.functions.log"],
        [f"{_MATHS}test_e_to_the_x_and_ln_x_hold_their_exact_values_at_two_thousand_points"],
    ),
    Assumption(
        "A9.6",
        "A linear oscillator's truncation is proven; any other spring run's is estimated",
        "For a body alone on a line under a linear law, the step's matrix and the exact flow's "
        "are worked with ranges, and the global error is at most the sum of the local terms "
        "on the run's own state, each grown by the flow's norm. Every other system of springs "
        "declares its error from a shadow run at half the step, times 2^p / (2^p - 1) plus "
        "one gap more, each step's rounding added.",
        [
            f"{_PKG}.linear.LineBound.step",
            f"{_PKG}.linear.LineBound.bounds",
            f"{_PKG}.stepping.richardson",
            f"{_PKG}.stepping.SpringWorld.step",
        ],
        [
            f"{_LINEAR}test_the_proven_bound_holds_the_closed_form_for_ten_seconds_under_each"
            "_integrator",
            f"{_LINEAR}test_verlets_step_less_the_exact_flow_is_the_per_mode_analysiss",
        ],
    ),
    Assumption(
        "A9.7",
        "A step past the stable limit is refused",
        "Velocity Verlet and symplectic Euler are stable for omega dt < 2, omega the highest "
        "angular frequency; a chain's is 2 sqrt(k/m). A step at or past the limit is refused.",
        [f"{_PKG}.linear.checked_step", f"{_PKG}.chain.highest_frequency"],
        [f"{_LINEAR}test_a_step_past_the_stable_limit_is_refused"],
    ),
    Assumption(
        "A9.12",
        "A contact spring pushes and cannot pull",
        "Closer than its reach, a contact spring pushes its two ends apart along the line "
        "between them, by Hooke's law k d or Hertz's (4/3) E sqrt(R d) d, d the compression; "
        "apart it gives no force. Where the distance's range holds the moment of touching, the "
        "force's range runs from zero to the law at the largest compression allowed.",
        [
            f"{_PKG}.spring.ContactSpring.__init__",
            f"{_PKG}.spring.ContactSpring.pull",
            f"{_PKG}.spring.ContactSpring._clamped",
            f"{_PKG}.system.SpringSystem.forces",
        ],
        [
            f"{_CONTACTS}test_a_contact_spring_pushes_while_pressed_gives_nothing_apart_and"
            "_never_pulls",
            f"{_CONTACTS}test_hertzs_contact_pushes_with_four_thirds_e_root_r_d_times_d",
            f"{_CONTACTS}test_three_balls_part_at_minus_0_130_0_150_0_980_keeping_momentum_and"
            "_energy",
        ],
    ),
    Assumption(
        "A9.13",
        "Masses that meet stick",
        "Two masses of a chain whose spring would carry them past each other meet and move on "
        "as one lump, by Tier 4's perfectly inelastic collision; the kinetic energy lost is "
        "heat, and the overshoot within the step is declared as a lag.",
        [
            f"{_PKG}.system.SpringSystem.meetings",
            f"{_PKG}.system.stuck",
            f"{_PKG}.stepping.SpringWorld._meet",
        ],
        [
            f"{_SPRINGS}test_two_bodies_that_meet_stick_and_their_lost_kinetic_energy_is_heat",
            f"{_CHAIN}test_a_slinky_let_go_keeps_its_bottom_still_until_the_news_arrives",
        ],
    ),
    Assumption(
        "A9.14",
        "A rigid body is the limit of an elastic one",
        "A uniform bar's points stay within (2/3) a tau^2 of the rigid motion under a steady "
        "push and within dv tau after a blow, tau = L/c the time sound takes to cross it; for "
        "other shapes the same with the longest dimension, estimated.",
        [f"{_PKG}.rigid_limit.steady_push_bound", f"{_PKG}.rigid_limit.blow_bound"],
        [
            f"{_RIGID}test_a_metre_of_mild_steel_pushed_at_1000_stays_within_24_65_micrometres",
            f"{_RIGID}test_a_pushed_bar_of_masses_keeps_its_far_end_still_then_stays_in_the_band",
        ],
    ),
    Assumption(
        "A9.15",
        "Damping's regime is decided on ranges",
        "A damped oscillator's closed form takes its regime from the range of gamma - omega_0; "
        "where that range holds zero, the series about critical damping is computed, which "
        "joins the three regimes.",
        [f"{_PKG}.closed_form.regime", f"{_PKG}.closed_form.damped"],
        [f"{_MATHS}test_damping_is_decided_on_ranges_and_the_series_joins_the_three_regimes"],
    ),
    Assumption(
        "A9.16",
        "A chain's normal modes are its calculator",
        "A chain of equal masses and springs with free, fixed or fixed-free ends moves as the "
        "sum of its normal modes, closed forms with Tier 1's sines; the shapes are orthogonal "
        "and a state's mode amplitudes are its projections on them.",
        [f"{_PKG}.chain.normal_modes", f"{_PKG}.chain.mode_amplitudes"],
        [
            f"{_CHAIN}test_a_fixed_chains_lowest_mode_is_twice_root_k_over_m_times_sin_pi_over"
            "_2_n_plus_2",
            f"{_CHAIN}test_the_modes_sum_gives_back_the_state_they_were_projected_from",
        ],
    ),
    Assumption(
        "A9.23",
        "The linear model is the small-amplitude limit",
        "A period set beside a finite swing carries its amplitude correction: exact by the "
        "arithmetic-geometric mean for the pendulum, the cubic spring and the deck's twist, "
        "T/T_0 = 1/M(1, cos(theta_0/2)) for the pendulum; estimated from a run at half the "
        "amplitude for coupled coordinates; or the amplitude is chosen so that the correction "
        "lies below the declared error.",
        [
            f"{_PKG}.closed_form.pendulum_period_ratio",
            f"{_PKG}.closed_form.twist_period_ratio",
            f"{_PKG}.closed_form.cubic_period",
            f"{_PKG}.elliptic.arithmetic_geometric_mean",
        ],
        [
            f"{_MATHS}test_a_pendulums_period_grows_with_its_swing_as_the_arithmetic_geometric"
            "_mean_gives_it",
            f"{_MATHS}test_a_cubic_clock_ticks_twice_as_fast_wound_twice_as_far",
        ],
    ),
)
