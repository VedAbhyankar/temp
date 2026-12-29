"""The simulation layer's assumptions of Tier 7, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_CONTACT = "simulation.mechanics.contacts"
_TOUCH = "tests/test_simulation_contacts.py::"

ASSUMPTIONS = (
    Assumption(
        "A7.12",
        "A static body in a scene",
        "A scene of two axes may hold static bodies: a shape with an outline, a place and an "
        "angle, with no mass. A static body stands outside the system and stays where it is: a "
        "velocity, an acceleration or a scheduled one is refused. It keeps its start on a reset, "
        "and may be moved by hand. Its scene keeps its two axes.",
        [
            f"{_SCENE}.add_static_body",
            f"{_SCENE}.schedule_acceleration",
            f"{_SCENE}._change_dimension",
        ],
        [f"{_TOUCH}test_a_static_floor_never_moves_lies_in_a_plane_and_keeps_its_start"],
    ),
    Assumption(
        "A7.13",
        "Contact is a way bodies meet, chosen before a run",
        "In contact mode every static body and every rigid body whose shape has an outline (a "
        "disc, or a box with a height) meets the others at its contact points; a body with no "
        "shape, a rod and a dumbbell pass through, as at the tiers before. Tier 4's closed "
        "forms, elastic and stick, stay the way points meet. The mode is chosen before a run.",
        [f"{_SCENE}.set_collisions", f"{_SCENE}._collide", f"{_CONTACT}.takes_part"],
        [f"{_TOUCH}test_contact_is_chosen_before_a_run_and_points_rods_and_dumbbells_pass_through"],
    ),
    Assumption(
        "A7.14",
        "Restitution: the scene's, and a pair's own",
        "Every pair meets with the scene's coefficient of restitution, 1 until one is chosen, or "
        "with its own; each is a plain number within 0 and 1, or within the range a bend of A7.6 "
        "gives (A0.43), or a law of the normal impact speed (A7.23), checked by the engine (A7.6), "
        "and chosen before a run.",
        [
            f"{_SCENE}.set_restitution",
            f"{_SCENE}.set_pair_restitution",
            f"{_CONTACT}.Contacts.restitution_of",
            f"{_CONTACT}.Contacts.set_restitution",
            f"{_CONTACT}.Contacts.set_pair",
        ],
        [f"{_TOUCH}test_restitution_is_checked_chosen_before_a_run_and_a_pair_may_have_its_own"],
    ),
    Assumption(
        "A7.15",
        "Contacts are resolved after each step",
        "After each step is checked, every pair of shapes that touch is found by the broad and "
        "the narrow phase and solved together with the others of its island by the engine's "
        "sequential impulses; the result is applied. Each body a contact touched begins a new "
        "stretch of its calculator and of its turning calculator from the velocity and spin the "
        "contact set, and its watches and its work account start over (A4.11).",
        [
            f"{_CONTACT}.resolve",
            f"{_SCENE}.begin_after_contact",
            f"{_SCENE}._begin_phase",
            f"{_SCENE}._step_once",
        ],
        [
            f"{_TOUCH}test_a_ball_dropped_on_a_floor_on_the_earth_rises_to_e_squared_of_its_height",
            f"{_TOUCH}test_after_a_contact_each_calculator_begins_again_and_a_watch_starts_over",
        ],
    ),
    Assumption(
        "A7.16",
        "Which contacts can be proven",
        "A pair is fresh when it was surely apart at the end of the step before and neither body "
        "was touched by a contact or moved by hand since: the contact began within the step. "
        "Only a fresh pair's single point carries a proven range (A7.9, A7.10); every other "
        "contact's range is estimated.",
        [
            f"{_CONTACT}.resolve",
            f"{_CONTACT}.Contacts.forget",
            f"{_SCENE}._edit",
            f"{_SCENE}._set_spin",
        ],
        [f"{_TOUCH}test_a_balls_first_strike_is_fresh_and_a_body_moved_by_hand_is_not"],
    ),
    Assumption(
        "A7.17",
        "Every contact is logged and checked",
        "Each island solved at a step is logged: its bodies, its pairs and their restitution, "
        "each point's place, normal, depth and impulse, whether its ranges are proven, and its "
        "moving bodies' momentum, angular momentum about the origin and kinetic energy before "
        "and after. An island of moving bodies alone must keep its momentum and angular "
        "momentum, and its kinetic energy where every pair has e = 1, or the step fails; a "
        "static body's push changes the first two legitimately. Where a scene's universe bends "
        "A4.3 (A0.43) and two moving bodies touch, no law is promised, and the island's "
        "momentum must change by (1 - λ) Σ j n, the impulses' imbalance, or the step fails.",
        [f"{_CONTACT}.Contact", f"{_CONTACT}._checked", "simulation.observables.readings.contact_rows"],
        [
            f"{_TOUCH}test_two_discs_meeting_off_centre_keep_the_islands_momentum_angular"
            "_momentum_and_energy",
            "tests/test_simulation_universe.py::test_a4_3_bent_reaches_tier_7s_contact_points"
            "_between_moving_shapes_and_not_a_static_floor",
        ],
    ),
    Assumption(
        "A7.18",
        "The laws contacts keep",
        "Where a pair with e below 1 can meet, the environment no longer promises energy: each "
        "such contact loses kinetic energy. Where a static body can push, it no longer promises "
        "momentum or angular momentum: the static body stands outside the system.",
        [f"{_SCENE}.laws", f"{_CONTACT}.withheld"],
        [
            f"{_TOUCH}test_the_laws_withdraw_energy_below_e_1_and_momentum_where_a_static_body"
            "_pushes"
        ],
    ),
    Assumption(
        "A7.19",
        "A contact the step cannot resolve fails it",
        "The step fails, naming the reason, where a body's ranges have grown too wide to place "
        "its outline, where the ranges leave two discs no line between their centres, or where a "
        "touched body is pulled by gravitation between bodies, which bounds no acceleration "
        "through the step.",
        [f"{_CONTACT}._outline", f"{_CONTACT}._manifold", f"{_CONTACT}._rates"],
        [f"{_TOUCH}test_a_contact_whose_ranges_cannot_place_it_fails_the_step_and_says_why"],
    ),
    Assumption(
        "A7.20",
        "The lag's acceleration through the step",
        "A body's acceleration through the step a contact was found in bounds the lag (A7.10): "
        "its named forces and a uniform field hold through a step; a planet's pull is widened by "
        "its variation over every place the step can reach, as A5.28 bounds it; its angular "
        "acceleration is its torques' over its moment of inertia.",
        [f"{_CONTACT}._rates", f"{_SCENE}.planet_variation"],
        [f"{_TOUCH}test_in_a_planets_pull_the_lags_acceleration_holds_the_pull_along_the_step"],
    ),
    Assumption(
        "A7.21",
        "A rigid body moves as one, the limit of a finite speed of sound",
        "A contact's impulse changes the whole body's velocity and spin at once, in the step "
        "the contact is found, its far side included: the body is rigid, the limit of a "
        "material in which sound travels infinitely fast. Re-opened at Tier 9: a body given a "
        "material (Scene.set_material) has the bar speed c from the dataset, a crossing time "
        "tau = L / c over its longest chord L, and each contact's record carries tau, tau over "
        "the step and the band Delta v tau within which a uniform bar's points keep to the "
        "rigid motion after the blow (A9.14), an estimate for a disc or a box. A body with no "
        "material is flagged rigid by assumption. A push that crosses at its finite speed is "
        "simulated by a body built as a chain of masses (Scene.add_chain, Tier 9).",
        [f"{_CONTACT}.resolve", f"{_CONTACT}._crossings"],
        [
            f"{_TOUCH}test_a_push_at_one_corner_moves_the_far_corner_in_the_same_step",
            "tests/test_tier9_rigid_limit.py::test_a_ball_of_steel_records_its_crossing_and_one"
            "_with_no_material_is_flagged",
        ],
    ),
    Assumption(
        "A7.22",
        "The bounce rows' drag: a smooth sphere the size of the largest, lightest regulation ball",
        "Allen and Allen name no mass or size for their basketball or tennis ball, and no drag. "
        "The drag bound that widens the bounce rows' prediction (decisions 9) takes each ball as "
        "a smooth sphere of the largest size and least mass its rules allow (FIBA size 7, ITF "
        "type 3; BALL_LIMITS), with the greatest drag coefficient of Morrison's smooth-sphere "
        "correlation over the drop's Reynolds numbers, in the densest room air. Its limit: a ball "
        "outside the rules (a size 6 basketball has 2.2 percent more cross-section per mass, a "
        "lightweight size 5 33 percent), a ball's seams, grooves and felt, which raise its drag "
        "coefficient above a smooth sphere's, the correlation's own scatter about Schlichting's "
        "data, spin and wind are not held. A greater drag lowers the bound and the separations "
        "it gives; the rows' verdicts are statistical and rest on this assumption.",
        ["simulation.presets.bounce_drag._ball", "simulation.presets.bounce_drag.drag_terms"],
        [
            "tests/test_evidence_data.py::test_the_drag_bound_takes_the_largest_lightest_regula"
            "tion_ball_and_more_drag_lowers_it",
        ],
    ),
)

TIER = 7
LAYER = "simulation"
