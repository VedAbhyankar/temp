"""Every assumption Tier 9's engine adds, with where it is enforced and checked.

The assumptions of Tiers 0 to 7 still hold. A9.17 to A9.22, A9.24 and A9.25 are the
simulation's.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.oscillation"
_SPRINGS = "tests/test_tier9_springs.py::"
_MATHS = "tests/test_tier9_mathematics.py::"
_LINEAR = "tests/test_tier9_linear.py::"
_CHAIN = "tests/test_tier9_chain.py::"
_CONTACTS = "tests/test_tier9_contacts.py::"
_RIGID = "tests/test_tier9_rigid_limit.py::"
_STRING = "tests/test_tier9_string.py::"
_AIR = "tests/test_tier9_air_drag.py::"

ASSUMPTIONS = (
    Assumption(
        "A9.1",
        "Hooke's law",
        "A spring pulls its two ends together along the line between them with k (l - l_0), "
        "plus c (l - l_0)^3 where it has a cubic term, equal and opposite on its two ends; its "
        "stiffness is surely positive and its rest length at least zero. A spring of zero rest "
        "length pulls with k times the separation itself. A scene may bend the stiffness's "
        "sign (A0.43): in a universe of either sign a stiffness is surely nonzero, and one "
        "below zero pushes its ends away from its rest length.",
        [
            f"{_PKG}.spring.Spring.__init__",
            f"{_PKG}.spring.Spring.tension",
            f"{_PKG}.spring.Spring.pull",
            f"{_PKG}.system.SpringSystem.forces",
        ],
        [
            f"{_SPRINGS}test_a_stretched_spring_pulls_its_two_ends_together_equally_and_stores"
            "_half_k_s_squared",
            "tests/test_tier9_universes.py::test_a_negative_stiffness_is_refused_in_our_universe"
            "_and_runs_away_as_cosh_in_one_that_bends_a9_1",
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
        ["mathematics.special.functions.exp", "mathematics.special.functions.log"],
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
        "A9.8",
        "The string is a field with a state of its own",
        "A string's displacements are held at N + 1 nodes as floats with one rounding radius "
        "for them all, stepped by leapfrog on the scene's clock. Every operation's rounding is "
        "found exactly; an error made at step m reaches step n at most (n - m) times its size "
        "in each mode, so the radius is sqrt(2 (N + 1)) times the sum of (n - m) e_m. A pluck "
        "is drawn on a grid of 2^-40 m.",
        [f"{_PKG}.string.String.pluck", f"{_PKG}.string.String.step"],
        [
            f"{_STRING}test_over_a_hundred_thousand_steps_the_rounding_radius_stays_zero",
            f"{_STRING}test_below_r_1_the_radius_grows_from_each_steps_rounding_and_the_energy"
            "_is_kept",
        ],
    ),
    Assumption(
        "A9.9",
        "The Courant number is at most 1",
        "A string steps at r = c dt / ds at most 1, beyond which the leapfrog grows without "
        "bound; at r = 1 the step is d'Alembert's solution on the nodes, exactly.",
        [f"{_PKG}.string.String.__init__"],
        [
            f"{_STRING}test_at_r_1_the_string_is_dalemberts_solution_on_the_nodes_exactly",
            f"{_STRING}test_a_courant_number_above_1_or_an_end_that_does_not_exist_is_refused",
        ],
    ),
    Assumption(
        "A9.10",
        "A string's ends are fixed, free or joined",
        "Each end of a string is fixed (u = 0) or free (du/ds = 0, by a mirrored node), or both "
        "are joined in a ring; past an end the shape continues as its image, upside down at a "
        "fixed end and upright at a free one.",
        [
            f"{_PKG}.string.String.__init__",
            f"{_PKG}.string.String._neighbours",
            f"{_PKG}.string.String._extended",
        ],
        [f"{_STRING}test_a_courant_number_above_1_or_an_end_that_does_not_exist_is_refused"],
    ),
    Assumption(
        "A9.11",
        "Small slopes",
        "A string's tension is constant while its slopes are small; past |du/ds| = 0.1 the "
        "linear wave equation is flagged.",
        [f"{_PKG}.string.String.largest_slope", f"{_PKG}.string.String.small_slopes"],
        [f"{_STRING}test_plucked_at_a_fifth_the_5th_10th_and_15th_harmonics_are_silent"],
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
            "mathematics.special.elliptic_period.arithmetic_geometric_mean",
        ],
        [
            f"{_MATHS}test_a_pendulums_period_grows_with_its_swing_as_the_arithmetic_geometric"
            "_mean_gives_it",
            f"{_MATHS}test_a_cubic_clock_ticks_twice_as_fast_wound_twice_as_far",
        ],
    ),
    Assumption(
        "A9.27",
        "Air drag grows as the square of the speed",
        "A body in still air feels -(1/2) rho C_d A |v| v, a scalar times its velocity, with "
        "C_d and rho at least zero and A, the length across the flow L and the viscosity mu "
        "surely above zero. C_d is held constant, which for a smooth sphere holds between "
        "Re = rho |v| L / mu of 10^3 and 2 x 10^5; outside that span the run flags the span and "
        "keeps running. The air is still and of one density; its lift, a named force where a "
        "scene gives it; the added mass of the air the body drags along is left out.",
        [
            f"{_PKG}.air_drag.AirDrag.__init__",
            f"{_PKG}.air_drag.AirDrag.force",
            f"{_PKG}.air_drag.AirDrag.inside",
            f"{_PKG}.air_drag.AirDrag.terminal_speed",
            f"{_PKG}.system.SpringSystem.forces",
        ],
        [
            f"{_AIR}test_the_drag_is_a_scalar_times_the_velocity_against_it_growing_as_its"
            "_square",
            f"{_AIR}test_the_reynolds_number_says_whether_a_sphere_is_in_the_constant_drag"
            "_regime",
            f"{_AIR}test_a_globe_dropped_in_still_air_reaches_root_two_m_g_over_rho_c_d_a",
        ],
    ),
    Assumption(
        "A9.29",
        "A slinky is a uniform spring of zero natural length, and its collapse is the continuum's",
        "A spring of mass m and total stiffness k has zero natural length and zero solid length, "
        "so each turn's length is its stretch under its tension, and its mass is uniform along "
        "its length: the collapse time sqrt(m (m + 3M) / (3 k (m + M))) of falling_slinky holds "
        "for a spring of N turns as N tends to infinity. The discrete chain of N masses, by the "
        "same centre-of-mass argument, collapses at t_N^2 = t_c^2 - (m/(k (m + M))) (M/N + "
        "m/(3 N^2)) (chain_collapse_time, derived): its model error is of order 1/N with the "
        "end mass and 1/N^2 without it, -5.20 ms at 20 coils here. The runs agree with t_N within "
        "their windows once the 1 mm watch's lag, about 0.30 ms (a labelled estimate), is added. "
        "The spring's mass m and the end mass M are surely positive and at least zero, k surely "
        "positive, and a chain is refused where its correction reaches t_c^2.",
        [f"{_PKG}.falling_slinky.collapse_time", f"{_PKG}.falling_slinky.chain_collapse_time"],
        [
            "tests/test_tier9_falling_slinky.py::test_the_collapse_time_is_the_closed_form_and"
            "_its_zero_end_mass_limit",
            "tests/test_tier9_falling_slinky.py::test_a_negative_end_mass_or_a_massless_spring"
            "_is_refused",
            "tests/test_tier9_falling_slinky.py::test_the_chain_s_collapse_and_landing_are_the_derived_"
            "chain_s_within_the_runs_windows",
            "tests/test_tier9_falling_slinky.py::test_the_chain_s_error_is_one_over_n_with_the_end_mass"
            "_and_one_over_n_squared_without",
        ],
    ),
    Assumption(
        "A9.30",
        "Every turn stays open under the weight's tension",
        "Below the collapse front each turn carries the weight below it, T = g (m (1 - xi) + M) "
        "for the share xi of the spring's mass above it, and stays open: its tension is at least "
        "zero, so no turn goes slack and none reaches solid length. An end mass M below zero "
        "would make the bottom turns slack and is refused. A turn at the bottom of a slinky with "
        "M = 0 has zero tension at its end, the limit the formula takes. Model error: the first "
        "turn that goes slack would enter at a tension below zero, left out here; at M >= 0 the "
        "error is zero by the statement.",
        [f"{_PKG}.falling_slinky.collapse_time"],
        [
            "tests/test_tier9_falling_slinky.py::test_a_negative_end_mass_or_a_massless_spring"
            "_is_refused",
        ],
    ),
    Assumption(
        "A9.31",
        "The weight and the lump merge inelastically, and the weight falls with the lump",
        "After the collapse front reaches the end mass M, the spring and the weight move as one "
        "lump of mass m + M at the common velocity g t (the momentum over the mass), by A9.13's "
        "perfectly inelastic merging: the kinetic energy lost is heat, and the lump's momentum, "
        "which fixes its velocity, is unchanged by it. The weight then falls with the acceleration "
        "g from the planet record, landing at sqrt(t_c^2 + 2h/g); the instant twin falls at "
        "sqrt(2h/g). Model error: the overshoot within one step, O(dt), and the discrete chain's, "
        "derived in A9.29 (-3.13 ms on the landing at 20 coils); the planet's pull is the record's G M / R^2, 9.8202 m/s^2, "
        "not the standard 9.80665.",
        [
            f"{_PKG}.falling_slinky.landing_time",
            f"{_PKG}.falling_slinky.instant_landing_time",
            f"{_PKG}.falling_slinky.pull",
        ],
        [
            "tests/test_tier9_falling_slinky.py::test_the_weight_lands_after_the_twin_by_the"
            "_collapse_time_and_both_use_the_planets_pull",
            "tests/test_tier9_falling_slinky.py::test_the_momentum_balance_integral_gives_the"
            "_closed_form_by_quadrature",
        ],
    ),
    Assumption(
        "A9.32",
        "A chain of masses is a string at long wavelengths, with its error carried",
        "A chain of N equal masses at the midpoints of N cells of length a, joined by springs of "
        "stiffness K, has w = 2 sqrt(K/m) sin(k a / 2) against the string's w = c k, c = a sqrt(K/m). "
        "The relative gap is (k a)^2/24 to its leading order, and its first omitted term, (k a)^4/1920, "
        "is carried beside it. The criterion k a is computed on the line of its check, and the "
        "comparison is refused at k a at or past pi, the zone edge: the chain's wavenumber is defined "
        "only modulo 2 pi / a, so past the edge the wave is the same as one of a shorter k, and no long "
        "wave is left to compare with the string.",
        [f"{_PKG}.chain.string_error"],
        [
            "tests/test_tier9_continuum_chain.py::test_the_chains_gap_to_the_string_is_k_a_squared"
            "_over_24_to_its_next_order",
            "tests/test_tier9_continuum_chain.py::test_a_wave_at_or_past_the_zone_edge_ka_equal_pi"
            "_is_refused_where_the_expansion_breaks",
        ],
    ),
    Assumption(
        "A9.33",
        "Friction at a contact is Coulomb's, rounded below a creep speed",
        "While a contact spring presses (A9.12), its two ends rub with F = mu N w / sqrt(|w|^2 + v_c^2), "
        "w the part of their relative velocity across the normal, N the push, mu at least zero and v_c "
        "surely above zero, given together. |F| never exceeds mu N; above v_c it is Coulomb's kinetic "
        "friction against the sliding, below v_c a viscous grip mu N / v_c, so a contact creeps where "
        "Coulomb's would stick. Model error: a resting contact under a sideways pull F_s below mu N slides "
        "at about v_c F_s / (mu N) where Coulomb's law holds it at rest. The pair's two forces are equal and opposite, so the "
        "momentum is kept; they act across the line between the ends, so the angular momentum is not, "
        "and the sliding's energy is heat (A9.18).",
        [
            f"{_PKG}.spring.ContactSpring.__init__",
            f"{_PKG}.spring.ContactSpring.rub",
            f"{_PKG}.system.SpringSystem.forces",
        ],
        [
            f"{_CONTACTS}test_friction_at_a_contact_is_at_most_mu_n_against_the_sliding_and_creeps_below_v_c",
        ],
    ),
    Assumption(
        "A9.34",
        "The Stormer-Verlet split: forces of places kicked, dissipation as exact flows, kinks located",
        "Under the integrator `stormer verlet` the forces that depend on places alone (springs, contacts' pushes, "
        "drives, outside forces) are stepped by Stormer-Verlet, kick, drift, kick; dashpots, contacts' friction and "
        "drag act for half a step before and after, each pair's or body's as the exact flow of its own law with the "
        "places held, in one order and then the reverse (Strang, second order). Each flow's factor lies in (0, 1]: it "
        "lowers the kinetic energy, and the motion it resists keeps its direction, and the energy it takes is booked as "
        "heat exactly, so kinetic + stored + heat changes only by Stormer-Verlet's bounded error. In a bent metric with "
        "kinks (A1.3, manhattan or chebyshev) the step is cut where its drift crosses a kink of a link's length, and each "
        "piece takes one smooth branch of the force; without the cut the energy bound of a symplectic step is lost at "
        "each crossing. Model error: friction's grip is taken at the sliding half the flow on (second order in the "
        "step). Measured on the lattice collision (worlds/collision): kinetic + stored + heat drifts by 1.25 J by 0.8 s "
        "under explicit Euler and by 1e-4 J under the split; in the taxicab twin by 2.87 J and by 1.5e-4 J, which "
        "falls as dt^2 with the kinks cut and does not fall without them.",
        [
            f"{_PKG}.stepping.SpringWorld._split",
            f"{_PKG}.stepping.SpringWorld._kicks",
            f"{_PKG}.stepping.SpringWorld.dissipate",
            f"{_PKG}.spring.measured",
        ],
        [
            f"{_CONTACTS}test_the_split_closes_the_energy_ledger_of_a_bonded_pair_rubbing_on_a_third",
            f"{_CONTACTS}test_cutting_the_step_at_taxicab_kinks_makes_the_energy_error_fall_as_dt_squared",
        ],
    ),
)

TIER = 9  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
