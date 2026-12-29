"""The simulation layer's assumptions of Tier 2, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_DYNAMICS = "tests/test_simulation_dynamics.py::"

ASSUMPTIONS = (
    Assumption(
        "A2.11",
        "A body with a mass is moved by its forces",
        "A body with a mass is Tier 2's particle: each step every force on it, its weight and "
        "its named forces, is applied to it for that step alone, and it is never given an "
        "acceleration, by an edit or a schedule.",
        [
            f"{_SCENE}._step_once",
            f"{_SCENE}.set_acceleration",
            f"{_SCENE}.schedule_acceleration",
        ],
        [
            f"{_DYNAMICS}test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a"
            "_1000kg_car_to_0_4",
            f"{_DYNAMICS}test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is"
            "_chosen_before_a_run",
        ],
    ),
    Assumption(
        "A2.12",
        "A force lasts until it is changed",
        "A body's named force acts from the moment it is set, by hand or by a schedule, until "
        "it is changed or ended; set at the start it is part of the start, and Reset brings "
        "back the forces the body started with.",
        [
            f"{_SCENE}.set_force",
            f"{_SCENE}.schedule_force",
            f"{_SCENE}._apply_due_changes",
            f"{_SCENE}.reset",
        ],
        [
            f"{_DYNAMICS}test_reset_brings_back_the_start_forces_and_a_later_force_lasts_until"
            "_reset",
            f"{_DYNAMICS}test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a"
            "_1000kg_car_to_0_4",
        ],
    ),
    Assumption(
        "A2.13",
        "The calculator follows a = F / m",
        "For a body with a mass, each stretch of the calculator's motion has the acceleration "
        "its forces give, F / m, the forces summed from zero in the order the particle adds "
        "them, weight first; each change of a force begins a new stretch.",
        [f"{_SCENE}._forces_on", f"{_SCENE}._net_force", f"{_SCENE}._acceleration"],
        [
            f"{_DYNAMICS}test_a_1kg_block_under_5N_reaches_10m_per_s_and_10m_after_2s",
            f"{_DYNAMICS}test_balanced_forces_leave_a_puck_at_its_velocity_and_forces_add_as"
            "_vectors",
        ],
    ),
    Assumption(
        "A2.14",
        "One uniform field per scene",
        "A scene has at most one uniform field g, a field of its environment, set, changed or "
        "taken away at any moment; every body with a mass registered to it weighs m g in it, "
        "and a body without a mass is not pulled: its acceleration is given.",
        [f"{_SCENE}.set_gravity", f"{_SCENE}._forces_on", f"{_SCENE}.weight"],
        [
            f"{_DYNAMICS}test_a_2kg_and_a_10kg_ball_dropped_together_from_20m_land_together_at"
            "_2_0203s",
            f"{_DYNAMICS}test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is"
            "_chosen_before_a_run",
        ],
    ),
    Assumption(
        "A2.15",
        "A push between two bodies is a pair",
        "A push between two bodies is set, scheduled and ended as a pair: the force on one and "
        "its opposite on the other, under one name (Newton's third law, A2.18); with the third "
        "law turned off, the force on the first alone (A2.19).",
        [f"{_SCENE}.set_force_pair", f"{_SCENE}.schedule_force_pair"],
        [f"{_DYNAMICS}test_two_skaters_pushing_apart_feel_one_push_equal_and_opposite"],
    ),
    Assumption(
        "A2.16",
        "A mass is chosen before a run",
        "A body's mass may be chosen at the start; during a run only a rocket's engine "
        "changes it (the spec's A2.1, held by the scene, re-opened at A4.15).",
        [f"{_SCENE}.set_mass"],
        [
            f"{_DYNAMICS}test_a_body_with_a_mass_is_never_told_its_acceleration_and_its_mass_is"
            "_chosen_before_a_run"
        ],
    ),
    Assumption(
        "A2.17",
        "A mass needs vectors",
        "Bodies with a mass, their forces and the field are vectors: they live in scenes of two "
        "or three axes; Tier 0's line has none.",
        [f"{_SCENE}.add_body", f"{_SCENE}.set_gravity"],
        [f"{_DYNAMICS}test_masses_and_forces_are_refused_where_they_do_not_belong"],
    ),
    Assumption(
        "A2.18",
        "The third law: every interaction is a pair",
        "Every interaction between two bodies is a pair at one instant: the push the first "
        "gives the second and the push the second gives the first are equal and opposite, "
        "F_12 = -F_21, and so are their integrals over an instant, a collision's or a contact "
        "point's impulses. A push between two bodies, gravitation's pulls between two members, "
        "a collision and a contact point are each made as such a pair, one end the other's "
        "reaction, and one end of a push set as a pair is never changed alone. After every "
        "step each pair's sum must hold zero within its ranges, or the step fails naming the "
        "pair. Gravitation's pulls, a collision's impulses and a contact point's lie along one "
        "line; a push between two bodies may point anywhere, so it keeps the total momentum "
        "and may turn the pair about the origin. The law holds where action is instantaneous "
        "(the spec's A5): a contact, and Newton's gravitation, which acts at once across any "
        "distance. Between moving charges it fails (Tier 11a, A11.13): a charge moving at v makes "
        "a magnetic field (mu0 / 4 pi) q v x r / r^3, and the magnetic forces two moving charges "
        "give each other are unequal and off the line between them. Where a charge moves in "
        "another's magnetic field the scene withholds momentum and angular momentum (A11.17), "
        "and the forces are made as no pair; Tier 11c finds the missing momentum in the field.",
        [
            f"{_SCENE}.set_force_pair",
            f"{_SCENE}.schedule_force_pair",
            f"{_SCENE}.interactions",
            f"{_SCENE}.laws",
            "simulation.mechanics.interactions.Pairs.register",
            "simulation.mechanics.interactions.refuse_one_end",
            "simulation.mechanics.interactions.interactions",
            "simulation.mechanics.interactions.promises",
            "simulation.scene.Collision",
            "physics.dynamics.pairs.reaction",
            "physics.dynamics.pairs.balanced",
            "physics.momentum.collisions.elastic",
            "physics.momentum.collisions.stuck",
            "physics.gravitation.fields.Gravitation.pair_force",
            "physics.gravitation.fields.Gravitation.forces",
            "physics.collision.solver.apply_impulse",
            "simulation.mechanics.charges.Charges.withheld",
        ],
        [
            f"{_DYNAMICS}test_two_skaters_pushing_apart_feel_one_push_equal_and_opposite",
            f"{_DYNAMICS}test_every_interaction_is_a_pair_whose_sum_holds_zero_at_every_step",
            f"{_DYNAMICS}test_a_pair_that_does_not_sum_to_zero_fails_the_step_naming_the_third"
            "_law",
            f"{_DYNAMICS}test_a_push_set_as_a_pair_keeps_momentum_and_one_end_is_never_set_alone",
            "tests/test_tier2_dynamics.py::test_a_push_returns_its_reaction_and_a_pair_sums_to"
            "_zero_within_its_ranges",
            "tests/test_simulation_charges.py::test_two_moving_charges_feel_magnetic_forces_that"
            "_are_no_pair",
        ],
    ),
    Assumption(
        "A2.19",
        "The third law may be turned off",
        "A scene may turn Newton's third law off for pushes between two bodies, before a run: "
        "a push set as a pair then acts on its first body alone, its reaction never made, a "
        "scheduled reaction included. Collisions, contacts and gravitation keep their pairs; "
        "the bend of A4.3 reaches a collision's and a contact point's. "
        "The step's check applies the bent law: a push carries no reaction on its second body, "
        "or the step fails. The environment no longer promises momentum, energy or angular "
        "momentum for the pair, and the Laws table says why: the two bodies' total momentum "
        "changes by the push's impulse. The switch is a bend of the scene's universe (A0.43): "
        'set_third_law(on) is bend("A2.19", on), and the Universe panel shows it.',
        [
            f"{_SCENE}.set_third_law",
            f"{_SCENE}.third_law",
            f"{_SCENE}.remake_reactions",
            "simulation.epistemic.bends._third_law_withholds",
            f"{_SCENE}.set_force_pair",
            f"{_SCENE}.laws",
            f"{_SCENE}._apply_due_changes",
            "simulation.mechanics.interactions.reaction_of",
            "simulation.mechanics.interactions.check",
            "simulation.mechanics.interactions.promises",
        ],
        [
            f"{_DYNAMICS}test_with_the_third_law_off_a_push_acts_on_the_first_alone_and"
            "_momentum_is_not_promised",
            f"{_DYNAMICS}test_with_the_third_law_off_a_reaction_found_fails_the_step",
            "tests/test_simulation_universe.py::test_the_third_law_is_a_bend_of_a2_19_and_its"
            "_scene_call_the_same",
        ],
    ),
    Assumption(
        "A2.20",
        "A frame that accelerates is read from the scene's own",
        "The scene steps in its own frame, inertial (A2.10). It may be read from a frame riding "
        "a body with a mass: its origin at the body's centre X, its axes parallel to the "
        "scene's. There a body reads x' = x - X, v' = v - V and a' = a - A, and the first two "
        "laws hold once the frame force -m A is counted on every body. After every step, with "
        "the frame's forces counted, each body's a' less the forces counted over its mass must "
        "hold zero within its ranges, or the step fails. Uncounted, the readings show the laws "
        "failing wherever A is not zero.",
        [
            f"{_SCENE}.set_frame",
            f"{_SCENE}.set_fictitious_forces",
            f"{_SCENE}.frame_view",
            f"{_SCENE}._step_once",
            "simulation.mechanics.frames.observe",
            "simulation.mechanics.frames.check",
            "simulation.observables.readings.frame",
            "physics.dynamics.frames.seen",
            "physics.dynamics.frames.frame_force",
            "physics.dynamics.frames.unexplained",
            "physics.dynamics.frames.holds",
        ],
        [
            f"{_DYNAMICS}test_in_a_falling_elevator_the_laws_hold_once_the_frame_force_is_counted",
            f"{_DYNAMICS}test_a_frame_force_left_out_of_the_count_fails_the_step",
        ],
    ),
    Assumption(
        "A2.21",
        "Inertia is the same in every direction",
        "A body's inertia is one number, its mass, whichever way it is pushed, so a net force "
        "gives an acceleration along itself. A scene's universe may bend that (A0.43): the "
        "mass is then the tensor m (1 + δ ŷŷ), δ above -0.5 and at most 1, and a = M⁻¹ F; the "
        "World steps every body with a mass, and a line, rigid bodies, springs, charges, "
        "collisions, relativity and Aristotle's law are refused. Drever's 1961 nuclear "
        "precession bounds δ below 5e-23.",
        [
            "physics.dynamics.closed_form.acceleration",
            "physics.dynamics.closed_form.checked_anisotropy",
            f"{_SCENE}._step_once",
        ],
        [
            "tests/test_universes_batch2.py::test_with_inertia_heavier_along_y_a_push_at_45"
            "_degrees_accelerates_at_33_7_degrees",
        ],
    ),
)

TIER = 2
LAYER = "simulation"
