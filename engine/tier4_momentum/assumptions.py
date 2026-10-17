"""Tier 4's engine assumptions, the ones momentum and collisions bring, in Tier 0's form.

The assumptions of Tiers 0 to 3 still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_MOMENTUM = "engine.tier4_momentum.momentum"
_COLLISIONS = "engine.tier4_momentum.collisions"
_ROCKET = "engine.tier4_momentum.rocket"
_TESTS = "tests/test_tier4_momentum.py::"
_ROCKET_TESTS = "tests/test_tier4_rocket.py::"

ASSUMPTIONS = (
    Assumption(
        "A4.1",
        "Momentum is mass times velocity",
        "A body's momentum is m v, a vector in N s = kg m/s; it is read from the body "
        "after a step, and nothing in a step uses it. Checked by checked_mass and "
        "checked_vector in momentum.of for the mass and the velocity; the "
        "law m v is the function.",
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
        "An isolated system keeps its momentum",
        "With no force from outside, the total momentum of the bodies never changes: a "
        "collision, and every pair of equal and opposite forces, only moves momentum between "
        "them. A collision's reaction, the impulse the first body takes as a multiple of the "
        "one it gives, is 1; a scene's universe may bend it to a plain number within 0 and 2 "
        "(A0.43), and momentum then changes at each collision, and at each contact point "
        "between two moving shapes, where Tier 7's solver gives body a λ times the impulse it "
        "gives b. A static body takes no impulse, so its contacts keep λ = 1. Tier 8's friction "
        "and joints solve their rows as pairs and refuse a bent λ.",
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
        "bodies that are parting do not collide, and nothing spins. The line has a direction "
        "only where the centres are surely apart: its unit normal is made once, its range "
        "every direction the places' ranges allow. Where the centres may coincide the line may "
        "point anywhere: each component of n is 0 ± 1, and the run goes on, the width of the "
        "velocities after showing it. Checked by the widening in line_of_centres "
        "where the centres may coincide: n is widened to every "
        "direction and no refusal is raised.",
        [f"{_COLLISIONS}.closing", f"{_COLLISIONS}.line_of_centres", f"{_COLLISIONS}.elastic"],
        [
            f"{_TESTS}test_equal_masses_meeting_off_centre_in_a_plane_leave_at_right_angles",
            f"{_TESTS}test_the_line_of_centres_counts_the_ranges_of_the_places_once",
            f"{_TESTS}test_the_line_of_centres_holds_every_direction_its_places_allow",
            f"{_TESTS}test_centres_that_may_coincide_leave_the_line_any_direction_and_the_run_goes_on",
            f"{_TESTS}test_bodies_touch_when_their_centres_are_nearer_than_their_radii_and_collide"
            "_when_closing",
        ],
    ),
    Assumption(
        "A4.6",
        "An elastic collision keeps kinetic energy",
        "In an elastic collision both the momentum and the kinetic energy of the two bodies are "
        "kept: equal masses meeting head on exchange velocities, and meeting off centre leave "
        "at right angles. Checked by the energy check in Scene._collide (A4.10), which "
        "runs for elastic collisions only.",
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
        "momentum is kept and kinetic energy is lost, as Tier 3's diagnostic shows. Checked "
        "by the momentum check in Scene._collide (A4.10); the energy lost is no refusal, "
        "and Tier 3's kinetic energy reads it.",
        [f"{_COLLISIONS}.stuck"],
        [
            f"{_TESTS}test_a_2kg_body_at_3m_per_s_sticking_to_1kg_at_rest_moves_on_at_2_its_energy"
            "_down_9_to_6_J"
        ],
    ),
    Assumption(
        "A4.13",
        "A body sheds mass in parcels, each leaving at the exhaust velocity",
        "A body with an engine throws out its propellant in parcels, one a step, each at the "
        "velocity u relative to what remains, and the momentum of body and parcel is kept: "
        "v' = v - (dm / m) u, dm at least 0 and below m. The continuous law m dv/dt = u dm/dt + F "
        "is the limit of small parcels, and over a run the left and right sums of dm / m hold "
        "ln(m_0 / m_1) between them, their gap the error of the parcels' size. The flow is "
        "thrown out (mdot at least 0); the thrust is -mdot u, with no pressure term at the nozzle.",
        [f"{_ROCKET}.thrust", f"{_ROCKET}.shed", f"{_ROCKET}.lightened", f"{_ROCKET}.log_bracket"],
        [
            f"{_ROCKET_TESTS}test_a_rocket_that_burns_half_its_mass_gains_its_exhaust_speed_times"
            "_ln_2",
            f"{_ROCKET_TESTS}test_one_parcel_keeps_the_momentum_of_body_and_parcel",
        ],
    ),
    Assumption(
        "A4.14",
        "A stage drops at one place and one velocity",
        "A stage let go keeps the velocity of the moment, at the body's place: momentum and the "
        "centre of mass are kept, and no kinetic energy changes; the push of the separation "
        "itself is left out.",
        [f"{_ROCKET}.dropped"],
        [f"{_ROCKET_TESTS}test_a_dropped_stage_leaves_momentum_and_centre_of_mass_unchanged"],
    ),
)

TIER = 4  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
