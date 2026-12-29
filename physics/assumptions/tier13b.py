"""Tier 13b's engine assumptions, the ones special relativity brings, in Tier 0's form.

The assumptions of Tiers 0 to 10 still hold, each within the bound limits.py declares.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.relativity.special"
_SPACETIME = "tests/test_tier13b_spacetime.py::"
_DYNAMICS = "tests/test_tier13b_dynamics.py::"
_FUNCTIONS = "tests/test_tier13b_functions.py::"

ASSUMPTIONS = (Assumption(
    "A13.1",
    "Light's speed is the same in every frame",
    "Light in vacuum moves at c = 299 792 458 m/s, exactly, in every inertial frame and "
    "whatever its source's motion.",
    ["mathematics.geometry.spacetime", "mathematics.geometry.spacetime.separation_kind"],
    [
        f"{_SPACETIME}test_a_flashs_interval_is_zero_in_two_frames_where_its_euclidean_length_differs"
    ],
), Assumption("A13.2", "A 4-vector is measured by the Minkowski product", "An event (ct, x) or a 4-momentum (E/c, p) is a FourVector of one dimension, measured " "by -a0 b0 + a · b; its Euclidean length and dot product are refused.", [
    "mathematics.geometry.spacetime.FourVector.magnitude",
    "mathematics.geometry.spacetime.minkowski",
    f"{_PKG}.collisions.rest_mass",
], [
    f"{_SPACETIME}test_a_flashs_interval_is_zero_in_two_frames_where_its_euclidean_length_differs"
],
),  # fmt: skip
 Assumption(
    "A13.3",
    "A separation's kind is decided on its range",
    "Timelike, lightlike or spacelike is read from the interval's range; a range holding "
    "zero is undecided, unless the scene states the pair joined by light.",
    ["mathematics.geometry.spacetime.separation_kind"],
    [f"{_SPACETIME}test_the_order_of_a_timelike_pair_is_kept_and_a_spacelike_pairs_reverses"],
), Assumption("A13.4", "Frames are related by Lorentz's transformation, below c", "A boost, or a body's speed, whose range reaches c is refused.", [
    f"{_PKG}.lorentz.gamma_of_speed",
    f"{_PKG}.dynamics.RelativisticParticle.__init__",
    f"{_PKG}.limits.momentum_error",
], [
    f"{_DYNAMICS}test_a_flash_moves_at_c_and_a_body_cannot_be_set_moving_at_c",
    f"{_SPACETIME}test_velocities_compose_below_c_and_a_speed_reaching_c_is_refused",
],
),  # fmt: skip
 Assumption(
    "A13.5",
    "γ and the hyperbolic functions carry proven ranges",
    "γ and γ - 1 come from the proper velocity with no subtraction of nearly equal "
    "numbers; exp, log, sinh, cosh, tanh, asinh and atanh carry proven ranges.",
    [f"{_PKG}.lorentz.gamma", "mathematics.special.hyperbolic.atanh", f"{_PKG}.closed_form"],
    [f"{_FUNCTIONS}test_each_functions_range_holds_the_value_at_every_argument_of_a_grid"],
), Assumption("A13.6", "A body's state is its place and proper velocity", "u = γ v; p = m u; E = γ m c^2; and E^2 = (p c)^2 + (m c^2)^2.", [
    f"{_PKG}.dynamics.RelativisticParticle.momentum",
    f"{_PKG}.dynamics.RelativisticParticle.energy",
], [
    f"{_DYNAMICS}test_an_electron_through_a_megavolt_stays_slower_than_light"
],
),  # fmt: skip
 Assumption("A13.7", "A force is the rate of change of momentum", "F = dp/dt at every speed; a force held through a step moves the body along its exact " "closed form, so the step adds rounding alone.", [
    f"{_PKG}.dynamics.RelativisticParticle.apply_force",
    f"{_PKG}.dynamics.RelativisticParticle.step",
], [
    f"{_DYNAMICS}test_a_hundred_steps_of_a_force_agree_with_the_one_closed_form_of_the_stretch"
],
),  # fmt: skip
 Assumption("A13.8", "Rest mass includes internal energy", "A body's rest mass is the same in every frame and surely above zero; a system's is " "√(-P · P)/c of its total 4-momentum, so heat and light taken in or given out change it.", [
    f"{_PKG}.dynamics.checked_rest_mass",
    f"{_PKG}.collisions.rest_mass",
], [
    f"{_DYNAMICS}test_two_balls_at_six_tenths_of_c_stick_into_two_and_a_half_kilograms_at_rest",
    f"{_DYNAMICS}test_a_body_that_sends_out_two_flashes_stays_at_rest_and_weighs_less_by_their_energy",
],
),  # fmt: skip
 Assumption("A13.9", "Collisions keep the 4-momentum", "Sticking, an elastic bounce and an emission each keep the total (E/c, p); an elastic " "bounce turns the momenta in the centre-of-momentum frame.", [
    f"{_PKG}.collisions",
    f"{_PKG}.collisions.elastic",
    f"{_PKG}.collisions.sticking",
], [
    f"{_DYNAMICS}test_an_elastic_bounce_keeps_the_four_momentum_and_a_head_on_pair_trades_velocities"
],
),  # fmt: skip
 Assumption(
    "A13.10",
    "Each body carries a proper time",
    "A body's clock advances by the integral of dt/γ, exact along the closed form of each "
    "step's held force.",
    [f"{_PKG}.closed_form.ConstantForce.proper_time", f"{_PKG}.dynamics.RelativisticParticle.step"],
    [
        f"{_DYNAMICS}test_one_g_for_a_year_reaches_point_seven_two_c_and_the_crew_ages_point_eight_eight_years"
    ],
    ),  # fmt: skip
    Assumption(
        "A13.11",
        "Velocities compose by Lorentz's rule",
        "A velocity seen from a moving frame, or added to a frame's, follows Lorentz's rule; "
        "Galileo's u - v is its slow limit.",
        [f"{_PKG}.lorentz.relative_velocity", f"{_PKG}.lorentz.add_proper_velocities"],
        [f"{_SPACETIME}test_velocities_compose_below_c_and_a_speed_reaching_c_is_refused"],
    ),
    Assumption(
        "A13.13",
        "Newton's mechanics is the slow limit",
        "Newton's speed, momentum, kinetic energy and clock differ from relativity's by exact "
        "shares of γ - 1, each a proven range.",
        [f"{_PKG}.limits.speed_error"],
        [
            f"{_DYNAMICS}test_newtons_speed_error_reaches_a_thousandth_at_four_and_a_half_hundredths_of_c"
        ],
    ),
    Assumption(
        "A13.18",
        "A flash of light moves at c",
        "A flash carries a lightlike 4-momentum (E/c, (E/c) n) with n of length one.",
        [f"{_PKG}.dynamics.Flash.__init__", f"{_PKG}.dynamics.Flash.step"],
        [f"{_DYNAMICS}test_a_flash_moves_at_c_and_a_body_cannot_be_set_moving_at_c"],
    ),
    Assumption(
        "A13.28",
        "A light clock's mirrors move together, at any angle to the motion",
        "Two mirrors moving together and unpushed, d apart in the scene's frame, return a flash "
        "at c every 2√Δ/(c^2 - v^2), Δ = (d · v)^2 + (c^2 - v^2) d · d: γ 2L0/c, L0 their "
        "distance in their own frame, across the motion or along it.",
        [f"{_PKG}.light_clock.LightClock.__init__"],
        [
            "tests/test_tier13b_light_clock.py::test_a_clock_whose_mirrors_lie_along_its_motion"
            "_ticks_with_one_across_and_an_undecided_count_raises",
            "tests/test_tier13b_light_clock.py::test_the_scenes_clock_follows_its_mirrors_and"
            "_light_and_is_refused_when_they_part",
        ],
    ),
)

TIER = 13  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
