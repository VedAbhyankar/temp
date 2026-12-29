"""The simulation layer's assumptions of Tier 4, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_COLLIDE = "tests/test_simulation_collisions.py::"
_ROCKETS = "tests/test_tier4_rocket.py::"

ASSUMPTIONS = (
    Assumption(
        "A4.8",
        "Radii and collisions are chosen before a run",
        "A body with a mass may have a radius, a length; the scene's bodies pass through each "
        "other, collide elastically or stick, as chosen; both are chosen before a run.",
        [f"{_SCENE}.set_collisions", f"{_SCENE}.set_radius", f"{_SCENE}.add_body"],
        [f"{_COLLIDE}test_collisions_are_chosen_before_a_run_and_a_radius_is_a_length"],
    ),
    Assumption(
        "A4.9",
        "Contacts are resolved at the end of a step",
        "After each step every pair of bodies with a radius that touch while closing collides "
        "there and then, pair after pair, by Tier 4's closed form; the true moment of contact "
        "lies within that step. The calculator starts a new stretch for each body from its new "
        "velocity, and every step is still checked against it.",
        [f"{_SCENE}._collide", f"{_SCENE}._begin_phase"],
        [
            f"{_COLLIDE}test_a_billiard_ball_at_2m_per_s_stops_and_the_struck_one_leaves_at_2",
            f"{_COLLIDE}test_equal_balls_meeting_off_centre_leave_at_right_angles",
        ],
    ),
    Assumption(
        "A4.10",
        "Every contact is checked",
        "Each contact is logged with its bodies' velocities, total momentum and total kinetic "
        "energy before and after; the momentum must be kept, and the kinetic energy too if the "
        "collision is elastic, or the step fails. Where a bend of A4.3 sets the reaction, the "
        "first body's impulse must be minus the reaction times the second's, and an elastic "
        "collision's closing speed must reverse whole (A0.43).",
        [
            f"{_SCENE}._collide",
            "simulation.scene.Collision",
            "simulation.scene._reverses",
            "simulation.observables.readings.collision_rows",
        ],
        [
            f"{_COLLIDE}test_2kg_at_3m_per_s_sticking_to_1kg_at_rest_go_on_together_at_2_losing"
            "_3_of_9_J",
            f"{_COLLIDE}test_an_isolated_scenes_total_momentum_never_changes",
        ],
    ),
    Assumption(
        "A4.11",
        "A collision's velocity is no motion for a watch",
        "The velocity a collision sets is set in an instant: a watch starts over from it, as "
        "from an edit by hand, and the work account starts over too.",
        [f"{_SCENE}._collide", "simulation.observables.readings.work_done"],
        [
            f"{_COLLIDE}test_a_collision_starts_the_work_account_over_and_a_snapshot_reads"
            "_contacts_and_momentum"
        ],
    ),
    Assumption(
        "A4.12",
        "A scene that does not collide lets bodies pass",
        "Unless the scene collides its bodies, they pass through each other as at the tiers "
        "before, whatever their radii.",
        [f"{_SCENE}.set_collisions", f"{_SCENE}._collide"],
        [f"{_COLLIDE}test_a_scene_that_does_not_collide_lets_bodies_pass_through_each_other"],
    ),
    Assumption(
        "A4.15",
        "A rocket's mass changes during a run, by its engine alone",
        "A rocket is a body with stages chosen before a run, each a dry mass, a propellant, a "
        "mass flow and an exhaust speed, burning in turn along a thrust direction of length 1. "
        "The stage burning throws out one parcel a step, mdot h, the last the propellant left, "
        "so a burn ends on a step; the body carries T = (dm / h) c d for that step and is "
        "lighter by dm after it, and a spent stage drops its dry mass. No other mass changes "
        "during a run (A2.1). The momentum of the exhaust and the dropped stages is booked "
        "with the system's; their energy and angular momentum are not, and the laws withdraw "
        "those two while a rocket has stages.",
        [
            f"{_SCENE}.set_mass",
            f"{_SCENE}.add_stage",
            f"{_SCENE}._burn_rockets",
            f"{_SCENE}._reset_rockets",
            f"{_SCENE}.rockets_withheld",
            "simulation.mixins.rockets._unit",
        ],
        [
            f"{_ROCKETS}test_a_rockets_stepped_gain_closes_on_tsiolkovskys_as_the_step_shrinks",
            f"{_ROCKETS}test_a_mass_changes_during_a_run_only_by_an_engine",
            f"{_ROCKETS}test_two_stages_drop_their_dry_masses_and_keep_the_systems_momentum",
        ],
    ),
    Assumption(
        "A4.16",
        "The collision law: the vector momentum is kept",
        "A collision's impulses are a pair, equal and opposite, so the vector momentum is kept "
        "(A4.3, A4.10). A scene may bend the law (A0.43): Descartes's seven rules of impact "
        "(Principia philosophiae, 1644, Part II, arts. 46 to 52) decide a collision along the "
        "line of centres, with the quantity of motion, size times speed, kept and the vector "
        "momentum not; a body's motion across that line is kept. Two bodies of unequal sizes "
        "head on at unequal speeds have no rule, and the run refuses them. Our universe keeps "
        "the pair.",
        [
            f"{_SCENE}._collide",
            "simulation.scene._descartes_after",
            "simulation.epistemic.bends._law_admits",
            "simulation.epistemic.bends._law_withholds",
            "simulation.mechanics.interactions._collisions",
            "simulation.mechanics.interactions.check",
            "physics.momentum.descartes.collide",
        ],
        [
            "tests/test_tier4_descartes.py::test_each_rule_is_the_collision_a_scene_gives_on_a_line",
            "tests/test_tier4_descartes.py::test_the_scene_keeps_the_quantity_of_motion_and_loses_the_vector_momentum",
            "tests/test_tier4_descartes.py::test_an_oblique_head_on_collision_acts_along_the_line_of_centres_and_keeps_the_transverse",
            "tests/test_tier4_descartes.py::test_the_bend_is_admitted_in_two_axes_and_refused_with_shapes",
            "tests/test_tier4_descartes.py::test_two_bodies_meeting_at_unequal_speeds_head_on_are_refused_by_the_run",
            "tests/test_viz_universe.py::test_descartes_rules_of_impact_are_chosen_and_undone_from_the_universe_panel",
        ],
    ),
)

TIER = 4
LAYER = "simulation"
