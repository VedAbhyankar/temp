"""The simulation layer's assumptions of Tier 13, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_REL = "simulation.spacetime.relativity"
_RSCENE = "tests/test_tier13b_scene.py::"
_FINITE = "tests/test_tier13b_finite_propagation.py::"

ASSUMPTIONS = (
    Assumption(
        "A13.14",
        "No rigid body in a relativistic scene: it is the limit of infinite sound speed",
        "A rigid body moves its far side in the step it is pushed, the limit of infinite sound "
        "speed (A7.21) and a signal faster than light; a relativistic scene refuses it and "
        "names Tier 9's chain at its sound speed a sqrt(k/m) as the body it stands for.",
        [f"{_REL}.Relativity.refusals", f"{_SCENE}.add_rigid_body"],
        [f"{_FINITE}test_a_rigid_body_is_refused_as_the_limit_of_infinite_sound_and_pointed_to_"
         "the_chain",
         "tests/test_tier13b_barn_and_pole.py::test_a_rigid_pole_is_refused_and_its_rear_cannot"
         "_learn_of_the_stop_before_light_could_tell_it"],
    ),  # fmt: skip
    Assumption(
        "A13.15",
        "No spring at once in a relativistic scene",
        "A massless spring or dashpot pushes both its ends at once across its length; a "
        "relativistic scene refuses it, and a chain or slinky made of them, and names the chain "
        "whose push crosses at a sqrt(k/m), in a Newtonian scene where that is far below c.",
        [f"{_REL}.Relativity.refusals", f"{_SCENE}._refuse_at_once", f"{_SCENE}.add_spring",
         f"{_SCENE}.add_chain"],
        [f"{_FINITE}test_a_spring_is_refused_in_a_relativistic_scene_and_pointed_to_the_chain"],
    ),  # fmt: skip
    Assumption(
        "A13.16",
        "No gravitation at once in a relativistic scene",
        "Newton's pull acts at once (A5.1); a relativistic scene refuses gravitation between "
        "bodies and a uniform field, names gravity at light's speed (A13.30) in their place, and "
        "takes a planet's pull only where its weak field holds (A15a.1) and its next order passes "
        "the model tolerance no more (A15a.3): re-opened by Tier 15a (item 112).",
        [f"{_REL}.Relativity.refusals", f"{_SCENE}.set_gravitation", f"{_SCENE}.set_planet",
         f"{_SCENE}.set_gravity", f"{_SCENE}.planet_refusal"],
        [f"{_FINITE}test_newtons_gravitation_at_once_is_refused_and_gravity_at_light_speed_"
         "offered",
         f"{_RSCENE}test_relativity_is_chosen_before_a_run_and_takes_a_planets_weak_field",
         "tests/test_tier15a_relaxation.py::test_a_strong_planet_field_is_refused_past_the_"
         "model_tolerance"],
    ),  # fmt: skip
    Assumption(
        "A13.19",
        "Newton's or Einstein's mechanics, chosen before a run",
        "A scene's mechanics is chosen before a run; a Newtonian scene's readings declare each "
        "body's model error and the moment it passed the scene's model tolerance.",
        [f"{_SCENE}.set_relativity", f"{_REL}.newtonian_domain"],
        [f"{_RSCENE}test_newtons_electron_is_flagged_outside_his_domain_at_four_and_a_half_hundredths_of_c",
         f"{_RSCENE}test_relativity_is_chosen_before_a_run_and_takes_a_planets_weak_field"],
    ),  # fmt: skip
    Assumption(
        "A13.20",
        "The scene's clock is its frame's; each body keeps its own",
        "A step is a slice of the scene's coordinate time; each body's proper time is read, "
        "watched, recorded and checked against its calculator every step.",
        [f"{_SCENE}.proper_time", f"{_SCENE}.watch_proper_time", f"{_REL}.RelativisticPhase.proper_time"],
        [f"{_RSCENE}test_a_muon_clock_watch_fires_at_gamma_times_its_mean_life"],
    ),  # fmt: skip
    Assumption(
        "A13.21",
        "An event is read in any inertial frame",
        "A named event (t, x) is carried to the chosen frame by Lorentz's transformation; a "
        "body at rest is read on an observer's line of simultaneity, refused when it moves.",
        [f"{_SCENE}.events", f"{_REL}.Relativity.event", f"{_REL}.simultaneous_reading"],
        [f"{_RSCENE}test_a_flash_runs_at_c_and_a_simultaneous_pair_on_a_train_is_ordered_by_the_frame",
         "tests/test_tier13b_twins.py::test_each_twin_reads_the_other_and_a_moving_clock_is_refused"],
    ),  # fmt: skip
    Assumption(
        "A13.22",
        "A pair's order is kept in every frame when it is surely timelike",
        "A surely spacelike pair's order depends on the frame; a pair its ranges cannot decide "
        "is undecided.",
        [f"{_SCENE}.order"],
        [f"{_RSCENE}test_a_flash_runs_at_c_and_a_simultaneous_pair_on_a_train_is_ordered_by_the_frame"],
    ),  # fmt: skip
    Assumption(
        "A13.25",
        "A what-if speed of light",
        "A scene may set its own speed of light before a run, surely above zero; every reading "
        "of the scene then uses it.",
        [f"{_SCENE}.set_speed_of_light", f"{_REL}.checked_speed_of_light"],
        [f"{_RSCENE}test_a_slower_light_makes_a_cyclist_shorter_and_her_watch_slow"],
    ),
    Assumption(
        "A13.27",
        "A body without a mass keeps a given proper acceleration",
        "In a relativistic scene a body without a mass reads its given acceleration as its "
        "proper acceleration, what an accelerometer it carries shows.",
        [f"{_SCENE}.add_object", "physics.relativity.special.dynamics.RelativisticParticle.apply_force"],
        [f"{_RSCENE}test_a_slower_light_makes_a_cyclist_shorter_and_her_watch_slow"],
    ),  # fmt: skip
    Assumption(
        "A13.29",
        "A clock's rate is set by its speed alone",
        "In a relativistic scene a clock runs at dτ/dt = 1/γ; its height in a planet's "
        "potential, which makes it faster by G M (1/r_ref - 1/r)/c^2, is left out and declared "
        "by gravity_left_out, valid while G M/(r c^2) is small.",
        [f"{_REL}.gravity_left_out", f"{_REL}.RelativisticPhase.proper_time"],
        ["tests/test_tier13b_presets.py::test_a_gps_clock_falls_seven_microseconds_a_day_behind"
         "_and_its_height_is_named_as_left_out"],
    ),  # fmt: skip
    Assumption(
        "A13.30",
        "Gravity's change travels at c, a what if of its direction",
        "In a relativistic scene with gravity at light's speed each body is pulled by G M m/r^2 "
        "toward each other body's retarded place, the moment found by bisection as a proven "
        "range; before the start each body moved uniformly at its start velocity. For a source "
        "at rest before and after a move it agrees with general relativity's weak field once "
        "the news has passed; for one in uniform motion it keeps an aberration of order v/c "
        "that general relativity cancels.",
        [f"{_SCENE}.set_gravity_at_light_speed", f"{_REL}._world_place",
         "physics.relativity.special.gravity.retarded_moment",
         "physics.relativity.special.gravity.retarded_pull"],
        [f"{_FINITE}test_the_earth_feels_the_suns_move_499_seconds_later_and_not_before",
         f"{_FINITE}test_the_retarded_moment_is_a_light_delay_and_its_range_holds_it",
         f"{_FINITE}test_newtons_gravitation_at_once_is_refused_and_gravity_at_light_speed_"
         "offered"],
    ),  # fmt: skip
    Assumption(
        "A13.31",
        "A test charge is pushed and pushes nothing back",
        "A test charge moves by dp/dt = q (E + v x B), p = gamma m v, under the fields of the scene's driven charges "
        "and wires; its own field acts on nothing and not on itself. Its path is stepped by the classical Runge-Kutta "
        "rule in binary64 on the scene's clock, a labelled estimate.",
        ["simulation.mechanics.charged_wire.TestCharge", "simulation.mechanics.charged_wire.TestCharge.step_to"],
        ["tests/test_tier13b_wire.py::test_the_pull_is_magnetic_in_the_lab_and_electric_in_the_charges_frame"],
    ),  # fmt: skip
)

TIER = 13
LAYER = "simulation"
