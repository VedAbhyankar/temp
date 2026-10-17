"""Tier 2's engine assumptions, the ones mass and force bring, in Tier 0's registry form.

Tier 0's and Tier 1's assumptions still hold. A2.1 is the spec's Foundational Assumptions
Registry entry that first needs a mass, and A2.2 onward are Tier 2's own.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PARTICLE = "engine.tier2_dynamics.particle.Particle"
_CALCULATOR = "engine.tier2_dynamics.closed_form"
_TESTS = "tests/test_tier2_dynamics.py::"

ASSUMPTIONS = (
    Assumption(
        "A2.1",
        "Mass is conserved (spec A9)",
        "A body's mass never changes: no energy given to it or taken from it alters it. "
        "Re-opened at Tier 4: a body with an engine loses the parcels it sheds to its exhaust "
        "(A4.13) and the stages it drops (A4.14), and the mass of body and exhaust together "
        "is kept. No line can check it: a mass is set when a body is made and no step writes "
        "it, and the test named beside this entry holds that it never changes.",
        [f"{_PARTICLE}.mass"],
        [f"{_TESTS}test_a_mass_never_changes_and_an_acceleration_is_never_set"],
    ),
    Assumption(
        "A2.2",
        "Mass is inertia, a surely positive number of kilograms",
        "A body's mass is a scalar in kilograms, the SI unit Tier 2 names with the newton, "
        "kg m/s^2; it is surely positive, zero, negative or possibly either is refused, and it "
        "measures how much the body resists a change of velocity. A scene's universe may bend "
        "the sign (A0.43): its masses may then be negative, surely nonzero, one mass resisting "
        "a push, feeling a pull and making one (Bondi 1957); a range holding zero is refused in "
        "every universe. Every check of a mass states the universe's signs on its line. Where a "
        "formula has no meaning for a negative mass it refuses one with its reason: a circular "
        "orbit about it, a gas of such molecules, a rigid body's contacts, a body turning in three "
        "axes; a collision, or a "
        "lump of bodies that met, whose masses may sum to zero is refused. Charges, joints, "
        "frames and relativity keep masses positive, and a scene that gives one of them a "
        "negative mass is refused.",
        [
            f"{_CALCULATOR}.checked_mass",
            f"{_CALCULATOR}.checked_signs",
            f"{_CALCULATOR}.checked_total",
            f"{_CALCULATOR}.acceleration",
            f"{_CALCULATOR}.weight",
            f"{_PARTICLE}.signs",
            "engine.tier2_dynamics.units",
            "engine.tier3_energy.energy.kinetic",
            "engine.tier4_momentum.momentum.of",
            "engine.tier4_momentum.collisions.elastic",
            "engine.tier4_momentum.collisions.stuck",
            "engine.tier5_gravitation.gravity.circular_speed",
            "engine.tier5_gravitation.gravity.period",
            "engine.tier6_rotation.body.RigidBody",
            "engine.tier6_rotation.space.SpinningBody",
            "engine.tier6_rotation.space.InertiaTensor.oblate",
            "engine.tier9_oscillation.system.SpringSystem.accelerations",
            "engine.tier12_thermodynamics.gas.Disc",
            "simulation.bends.negative_mass_reach",
            "simulation.oscillator._calculator",
            "simulation.propagation.rows",
        ],
        [
            f"{_TESTS}test_a_mass_is_a_surely_positive_number_of_kilograms",
            "tests/test_simulation_universe.py::test_a_negative_mass_is_refused_in_our_universe"
            "_and_zero_in_every_universe",
            "tests/test_simulation_universe.py::test_a_negative_and_a_positive_mass_run_away"
            "_together_keeping_momentum_and_energy",
            "tests/test_simulation_universe.py::test_a_negative_mass_is_refused_where_its_code"
            "_keeps_masses_positive_and_ours_unbends_none",
            "tests/test_simulation_universe.py::test_a_negative_mass_on_the_earth_falls_at_g_its"
            "_weight_upward_over_a_negative_inertia",
            f"{_TESTS}test_a_newton_is_a_kilogram_metre_per_second_squared_and_weight_is_mass"
            "_times_the_field",
            "tests/test_simulation_universe.py::test_a_negative_mass_strikes_a_positive_one_and"
            "_both_recoil_its_way",
            "tests/test_simulation_universe.py::test_a_pair_whose_masses_may_sum_to_zero_cannot"
            "_collide",
            "tests/test_simulation_universe.py::test_a_negative_mass_on_a_spring_runs_away_from"
            "_its_rest",
            "tests/test_simulation_universe.py::test_the_engine_reads_the_bend_where_it_takes_a"
            "_mass_and_names_what_has_no_meaning",
            "tests/test_simulation_universe.py::test_the_propagation_table_gives_no_orbit_widening"
            "_beside_a_negative_mass",
        ],
    ),
    Assumption(
        "A2.3",
        "The second law, F = ma",
        "A body's acceleration in a step is the net force on it then times one over its mass, "
        "and the step is Tier 1's forward Euler on that acceleration, axis by axis. A scene's "
        "universe may bend that to Aristotle's law (A0.43): the net force gives a body the "
        "velocity F / R, R the medium's resistance in kg/s, stepped by forward Euler on "
        "x' = F(x) / R; a rigid body, a spring, a charge, a collision and gravitation between "
        "bodies are refused there.",
        [
            f"{_CALCULATOR}.acceleration",
            f"{_PARTICLE}.step",
            f"{_CALCULATOR}.checked_resistance",
            f"{_CALCULATOR}.aristotle_velocity",
        ],
        [
            "tests/test_universes_batch2.py::test_in_aristotles_world_a_thrown_stone_falls"
            "_straight_down_the_heavier_twice_as_fast",
            "tests/test_universes_batch2.py::test_aristotles_law_refuses_what_it_cannot_step",
            f"{_TESTS}test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a"
            "_1000kg_car_to_0_4",
            f"{_TESTS}test_a_1kg_block_under_5N_for_2s_reaches_10m_per_s_and_10m",
            f"{_TESTS}test_a_step_is_tier_1s_step_on_the_acceleration_the_forces_give",
        ],
    ),
    Assumption(
        "A2.4",
        "Forces add as vectors",
        "The net force on a body is the vector sum of every force applied to it for a step; a "
        "force is a vector of newtons with the body's number of axes, and has no class of its "
        "own.",
        [f"{_PARTICLE}.apply_force"],
        [
            f"{_TESTS}test_forces_add_as_vectors_3N_east_and_4N_north_give_a_1kg_body_5m_per_s2",
            f"{_TESTS}test_a_force_is_a_vector_of_newtons_with_the_bodys_number_of_axes",
        ],
    ),
    Assumption(
        "A2.5",
        "A force acts for one step",
        "Forces are gathered for the next step, act through it, constant as acceleration is "
        "(A0.15), and are then cleared: what should go on acting is applied again each step. "
        "No line can check it: the clearing after a step is construction, and a force that "
        "outlived its step would show in the next step's sum, which the test named beside "
        "this entry holds.",
        [f"{_PARTICLE}.step"],
        [f"{_TESTS}test_a_force_acts_for_one_step_and_is_then_cleared"],
    ),
    Assumption(
        "A2.6",
        "The first law",
        "With no net force a body's velocity is unchanged, exactly: balanced forces sum to "
        "zero, and zero acceleration changes nothing. No line can check it: with no net force "
        "the acceleration is zero, and zero changes nothing in exact arithmetic; the test "
        "named beside this entry holds the velocity.",
        [f"{_PARTICLE}.step"],
        [f"{_TESTS}test_with_no_net_force_a_body_keeps_its_velocity_exactly"],
    ),
    Assumption(
        "A2.7",
        "Weight is mass times the field",
        "In a uniform field g a body's weight is m g; the mass that feels the field is the mass "
        "that resists it, so every body falls at g, whatever its mass: Galileo's result, now "
        "derived where Tier 0 built it in (A0.14). Checked by checked_vector and checked_mass "
        "in closed_form.weight for the field and the mass; the law "
        "itself is the function's value.",
        [f"{_CALCULATOR}.weight"],
        [
            f"{_TESTS}test_a_2kg_and_a_10kg_ball_dropped_from_20m_land_together_their_weights"
            "_over_their_masses",
        ],
    ),
    Assumption(
        "A2.8",
        "Acceleration comes from the net force",
        "A body with a mass has no acceleration of its own to set: its acceleration is what "
        "the forces on it give.",
        [f"{_PARTICLE}.a"],
        [f"{_TESTS}test_a_mass_never_changes_and_an_acceleration_is_never_set"],
    ),
    Assumption(
        "A2.9",
        "Forces come from outside",
        "Every force on a body is given to it: a push, or a uniform field's pull. No force "
        "depends on where another body is, so bodies never act on one another (two-body "
        "interaction is Tier 4's and Tier 5's). No line can check it: a force reaches a body "
        "as a vector with no record of its source, so no line can see whether another body "
        "gave it; the test named beside this entry holds the axes.",
        [f"{_PARTICLE}.apply_force"],
        [f"{_TESTS}test_a_force_is_a_vector_of_newtons_with_the_bodys_number_of_axes"],
    ),
    Assumption(
        "A2.10",
        "The frame is inertial",
        "Newton's laws hold in the frame positions are given in, which is itself not "
        "accelerating: a body's acceleration is the net force over its mass and nothing more, no "
        "fictitious force ever added. Re-opened in Tier 2: the scene may be read from a frame "
        "that accelerates, where the frame force -m A is counted (A2.20); it still steps in "
        "this one. Restated in Tier 10: the scene's frame is inertial, and turning coordinates "
        "are a choice of coordinates, and the scene never steps in them; read in them, a body at "
        "rest breaks the first law until the Coriolis and centrifugal terms are counted, which "
        "in a Lagrangian come from L itself (A10.12). No line can check it here: "
        "frames.unexplained counts the fictitious terms only where a frame is "
        "read, and the scene's frame is inertial by definition.",
        [f"{_PARTICLE}.step", "engine.tier2_dynamics.frames.unexplained"],
        [
            f"{_TESTS}test_with_no_net_force_a_body_keeps_its_velocity_exactly",
            f"{_TESTS}test_a_body_at_rest_read_in_turning_coordinates_breaks_the_first_law_until"
            "_its_terms_count",
        ],
    ),
)

TIER = 2  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
