"""Tier 4's engine assumptions, the ones momentum and collisions bring, in Tier 0's form.

The assumptions of Tiers 0 to 3 still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_MOMENTUM = "engine.tier4_momentum.momentum"
_COLLISIONS = "engine.tier4_momentum.collisions"
_TESTS = "tests/test_tier4_momentum.py::"

ASSUMPTIONS = (
    Assumption(
        "A4.1",
        "Momentum is mass times velocity",
        "A body's momentum is m v, a vector in N s = kg m/s; it is read from the body "
        "after a step, and nothing in a step uses it.",
        [f"{_MOMENTUM}.of", "engine.tier4_momentum.units"],
        [f"{_TESTS}test_momentum_is_mass_times_velocity_and_an_impulse_is_the_change_it_makes"],
    ),
    Assumption(
        "A4.2",
        "An impulse is the change of momentum",
        "A constant force acting for a time gives an impulse F dt, and that is the momentum it "
        "adds to the body.",
        [f"{_MOMENTUM}.impulse"],
        [f"{_TESTS}test_momentum_is_mass_times_velocity_and_an_impulse_is_the_change_it_makes"],
    ),
    Assumption(
        "A4.3",
        "An isolated system keeps its momentum, its field's included",
        "With no force from outside, the total momentum of the bodies never changes: a "
        "collision, and every pair of equal and opposite forces, only moves momentum between "
        "them. A collision's reaction, the impulse the first body takes as a multiple of the "
        "one it gives, is 1; a scene's universe may bend it to a plain number within 0 and 2 "
        "(A0.43), and momentum then changes at each collision, and at each contact point "
        "between two moving shapes, where Tier 7's solver gives body a λ times the impulse it "
        "gives b. A static body takes no impulse, so its contacts keep λ = 1. Tier 8's friction "
        "and joints solve their rows as pairs and refuse a bent λ. Since Tier 11c the pushes "
        "between moving charges need not pair, and the field between them holds momentum: "
        "an isolated system keeps the bodies' momentum plus the field's (A11.44, A11.45), proven "
        "by the momentum theorem and checked with the field's share integrated from E and B "
        "alone, its error estimated.",
        [
            f"{_MOMENTUM}.total_momentum",
            f"{_COLLISIONS}.elastic",
            f"{_COLLISIONS}.stuck",
            f"{_COLLISIONS}.checked_reaction",
            "engine.tier7_collision.solver.apply_impulse",
            "engine.tier7_collision.impulse.inverse_effective_mass",
            "engine.tier7_collision.declared.row",
            "engine.tier7_collision.declared.reaction_spread",
            "simulation.contacts._checked",
            "simulation.scene.Scene._refuse_bent_reaction",
        ],
        [
            f"{_TESTS}test_equal_masses_in_one_dimension_exchange_velocities_and_keep_momentum"
            "_and_energy",
            f"{_TESTS}test_a_2kg_body_at_3m_per_s_sticking_to_1kg_at_rest_moves_on_at_2_its"
            "_energy_down_9_to_6_J",
            f"{_TESTS}test_two_charges_at_half_light_keep_their_momentum_only_with_the_fields",
            f"{_TESTS}test_a_fields_momentum_is_a_momentum_in_the_bodies_own_space",
            "tests/test_simulation_universe.py::test_a4_3_bent_reaches_tier_7s_contact_points"
            "_between_moving_shapes_and_not_a_static_floor",
            "tests/test_simulation_universe.py::test_an_uncertain_reaction_widens_both_discs"
            "_velocities_to_the_ends_of_its_range",
            "tests/test_simulation_universe.py::test_friction_and_joints_refuse_a_bent_reaction"
            "_rather_than_keep_it_as_ours",
        ],
    ),
    Assumption(
        "A4.4",
        "A radius says only whether two bodies touch",
        "A body is still a point; its radius is a placeholder for a size, used only to say that "
        "two bodies touch when their centres are no farther apart than the sum of their radii, "
        "decided on the values the steps reached, as an event is noticed.",
        [f"{_COLLISIONS}.touching"],
        [
            f"{_TESTS}test_bodies_touch_when_their_centres_are_nearer_than_their_radii_and_collide"
            "_when_closing"
        ],
    ),
    Assumption(
        "A4.5",
        "A collision is instant, along the line of centres",
        "Two bodies that touch while closing collide in an instant, the velocities changing "
        "along the line through their centres, the only direction two points have; touching "
        "bodies that are parting do not collide, and nothing spins. The instant is a limit: a "
        "real ball's push crosses it at the speed of sound c_s, as through Tier 9's chain, and "
        "until it arrives the far side has not moved; every point stays within dv L / c_s of "
        "the instant motion, L the diameter (A9.14). Where the scene states the ball's "
        "material the band is declared in each collision's record, and a ball with none is "
        "flagged rigid by assumption.",
        [f"{_COLLISIONS}.closing", f"{_COLLISIONS}.elastic", "simulation.scene.Scene._crossing"],
        [
            "tests/test_simulation_collisions.py::"
            "test_two_steel_balls_of_25_mm_declare_the_instant_collisions_band_of_4_8_micrometres",
            f"{_TESTS}test_equal_masses_meeting_off_centre_in_a_plane_leave_at_right_angles",
            f"{_TESTS}test_bodies_touch_when_their_centres_are_nearer_than_their_radii_and_collide"
            "_when_closing",
        ],
    ),
    Assumption(
        "A4.6",
        "An elastic collision keeps kinetic energy",
        "In an elastic collision both the momentum and the kinetic energy of the two bodies are "
        "kept: equal masses meeting head on exchange velocities, and meeting off centre leave "
        "at right angles.",
        [f"{_COLLISIONS}.elastic"],
        [
            f"{_TESTS}test_a_billiard_ball_at_2m_per_s_stops_dead_and_sends_an_identical_ball_off"
            "_at_2",
            f"{_TESTS}test_equal_masses_meeting_off_centre_in_a_plane_leave_at_right_angles",
        ],
    ),
    Assumption(
        "A4.7",
        "Bodies that stick lose kinetic energy",
        "Bodies that stick together share one velocity, the total momentum over the total mass; "
        "momentum is kept and kinetic energy is lost, as Tier 3's diagnostic shows.",
        [f"{_COLLISIONS}.stuck"],
        [
            f"{_TESTS}test_a_2kg_body_at_3m_per_s_sticking_to_1kg_at_rest_moves_on_at_2_its_energy"
            "_down_9_to_6_J"
        ],
    ),
)
