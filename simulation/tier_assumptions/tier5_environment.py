"""The simulation layer's assumptions of Tier 5, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_ENV = "tests/test_simulation_environment.py::"

ASSUMPTIONS = (
    Assumption(
        "A5.14",
        "The metric is the scene's, chosen before a run",
        "A scene chooses the metric of its space before a run: Euclidean, manhattan or "
        "chebyshev, a metric other than Euclid's a bend of A1.3 (A0.43). Every distance a field "
        "or a collision measures is measured by it; vectors, the dot product, kinetic energy and "
        "work stay as they are.",
        [f"{_SCENE}.set_metric", f"{_SCENE}._touching"],
        [
            f"{_ENV}test_the_metric_is_chosen_before_a_run_and_measures_where_bodies_touch",
        ],
    ),
    Assumption(
        "A5.15",
        "Fields are the environment's, with members, changed at any moment",
        "The scene's uniform field and its gravitation are fields of its environment, each with "
        "the set of bodies registered to it and a formulation; a body with a mass is registered "
        "to every field when it is made, and may be taken out or put back. A field may be turned "
        "on or off, re-formulated or changed at any moment, by hand or scheduled for a moment "
        "ahead, as a force is: each member's calculator then starts a new stretch and the World "
        "is made afresh. A reset turns each scheduled field back as it began.",
        [
            f"{_SCENE}.set_field_on",
            f"{_SCENE}.remove_field",
            f"{_SCENE}.set_formulation",
            f"{_SCENE}.register",
            f"{_SCENE}.unregister",
            f"{_SCENE}._fields_changed",
            f"{_SCENE}._law",
            f"{_SCENE}._potential_energy",
            f"{_SCENE}.set_gravity",
            f"{_SCENE}.schedule_field",
            f"{_SCENE}._apply_due_changes",
        ],
        [
            f"{_ENV}test_a_field_acts_on_its_members_alone_and_turns_on_and_off_mid_run",
            f"{_ENV}test_a_field_scheduled_off_lets_the_ball_coast_and_a_reset_turns_it_back_on",
        ],
    ),
    Assumption(
        "A5.16",
        "The laws are checked, and a broken promise is flagged",
        "After every step the system's energy, momentum and angular momentum are set beside "
        "their totals when the present stretch began: the start of the run, or the moment the "
        "environment last changed or a body was set by hand. A law whose total disagrees at any "
        "step, within the ranges, is not kept from that moment on, though the total come back. "
        "Each is set against what the environment promises: kept; changing, as the environment "
        "allows; or BROKEN, where a promised law fails, the flag that the run and the "
        "environment disagree.",
        [
            "simulation.observables.readings.laws",
            f"{_SCENE}.laws",
            f"{_SCENE}._check_laws",
            f"{_SCENE}._laws_restart",
            f"{_SCENE}._system_totals",
        ],
        [
            f"{_ENV}test_in_taxicab_space_each_formulation_keeps_what_it_promises_and_the_laws_say_so",
            f"{_ENV}test_a_law_broken_at_one_step_stays_broken_though_its_total_comes_back",
            f"{_ENV}test_a_field_scheduled_off_lets_the_ball_coast_and_a_reset_turns_it_back_on",
        ],
    ),
    Assumption(
        "A5.17",
        "A law undefined at a place is flagged, and the step refused",
        "Where the environment's law has no value, as a potential's gradient has none where the "
        "metric has a kink (the taxicab distance wherever a component of the separation is zero), "
        "the pull is read as undefined, with the reason, and a step that needs it is refused "
        "with that reason, as a step that breaks a range is.",
        [f"{_SCENE}.undefined_pulls", f"{_SCENE}.pulls", f"{_SCENE}._step_once"],
        [f"{_ENV}test_a_taxicab_potential_on_an_axis_is_flagged_and_the_step_refused"],
    ),
    Assumption(
        "A5.22",
        "A watched law warns at once",
        "Any of the three conservation laws may be watched, at any moment. While one is, a "
        "setting under which the environment does not promise it (a uniform field for momentum, "
        "a non-Euclidean metric, bodies that stick) is a warning with the environment's reason, "
        "and so is the first step of a stretch at which the run does not keep it, with the "
        "moment. The sandbox pops each warning up once, pauses a run that breaks a watched law, "
        "and keeps the laws watched from scene to scene.",
        [f"{_SCENE}.set_law_check", f"{_SCENE}.law_checks", "simulation.observables.readings.law_warnings"],
        [
            f"{_ENV}test_a_watched_law_warns_of_a_setting_that_does_not_promise_it_and_of_the"
            "_step_that_breaks_it",
        ],
    ),
    Assumption(
        "A5.26",
        "The scene's measured numbers are the World's inputs",
        "The scene's law of motion names the numbers its accelerations are made of: every "
        "acting field's (G, a planet's G M), the uniform field's g and each named force. It "
        "takes from the World a stand-in for any of them, so that the World carries each one's "
        "range through the run (A5.23).",
        [f"{_SCENE}._law", f"{_SCENE}._forces_on"],
        [
            f"{_ENV}test_the_world_takes_the_planets_g_m_and_a_named_force_as_its_inputs",
        ],
    ),
    Assumption(
        "A5.27",
        "A scene may stand on a planet, its real pull the background",
        "No pull in nature is uniform. A scene may stand on the Earth or the Moon: a sphere of "
        "geocentric constant G M and mean radius R, fixed, its centre straight below the origin "
        "at depth R, so that y is the height above the ground beneath the origin. Its pull on a "
        "body with a mass registered to it is Newton's, G M / r^2 toward the centre, r by the "
        "scene's metric: 9.82022 m/s^2 at the Earth's ground, falling as the body rises and "
        "tilting toward the centre as it moves along. Its potential is zero at that ground, "
        "phi = G M (r - R) / (r R), and a body's potential energy m phi. G M is taken as "
        "measured, the Earth's to two parts in a billion (IERS 2010), far better than G times M; the "
        "sphere is a model, exact by choice. Centred (set_planet(..., centred=True), re-opened "
        "for orbits), the planet's centre is the origin instead, its potential -G M / r zero far "
        "away, and its field may hold J2 (A5.46). The planet does not turn unless A5.30 or "
        "A5.45 turns it. "
        "Still, its turning, at its sidereal rate Omega, 7.292115e-5 rad/s for the Earth "
        "(IERS 2010) and 2.6617e-6 rad/s for the Moon, would add to a body's acceleration at "
        "most Omega^2 r, the centrifugal pull at its distance r from the centre, 0.0339 m/s^2 "
        "at the Earth's ground, and 2 Omega |v|, the Coriolis pull, 1.458e-4 m/s^2 for each m/s "
        "of its speed. That bound is named beside every run on a still planet and kept out of "
        "the ranges, which are the model's.",
        [
            "physics.gravitation.fields.PlanetField",
            "physics.gravitation.fields.PlanetField.potential_at",
            "physics.gravitation.fields.PlanetField.field_at",
            f"{_SCENE}.set_planet",
            f"{_SCENE}.field_potential",
            f"{_SCENE}._g_on",
            f"{_SCENE}.turning_left_out",
        ],
        [
            "tests/test_tier5_planet.py::test_the_earths_pull_is_g_m_over_r_squared_toward_its"
            "_centre_and_falls_with_height",
            f"{_ENV}test_a_ball_on_the_earth_falls_in_its_real_pull_and_the_closed_form_holds_it"
            "_within_its_bound",
            f"{_ENV}test_the_planet_does_not_turn_and_what_its_turning_would_add_is_bounded",
        ],
    ),
    Assumption(
        "A5.28",
        "A closed form follows a body in a planet's pull, its error bounded",
        "A body in a planet's pull keeps its calculator: a closed form whose constant "
        "acceleration is the pull where the stretch began. What that leaves out is bounded each "
        "step by the pull's variation over a region holding every place the body can reach in "
        "the step (the span of its ranges at the step's two ends, widened on each axis by "
        "|a_i| dt^2), worked in the engine's arithmetic: the stretch's error in velocity grows by "
        "the variation times dt, in position by that error times dt and half the variation times "
        "dt^2, and every position, velocity and moment the calculator gives is widened by it. A "
        "body stepped by forward Euler, its weight taken where the step began, has its own "
        "ranges widened by the variation within the step. A moment where the error cannot be "
        "turned into a time, at a turning point, is undetermined.",
        [
            "physics.gravitation.fields.PlanetField.variation",
            f"{_SCENE}._bound_planet_model",
            f"{_SCENE}._root_widened",
            f"{_SCENE}._calculated",
            "simulation.scene.Phase",
        ],
        [
            "tests/test_tier5_planet.py::test_the_pulls_variation_over_a_region_bounds_how_far_it"
            "_strays_from_one_place",
            f"{_ENV}test_a_ball_on_the_earth_falls_in_its_real_pull_and_the_closed_form_holds_it"
            "_within_its_bound",
        ],
    ),
    Assumption(
        "A5.30",
        "A planet may turn, when the scene makes it turn",
        "A scene's planet turns only when set_planet asks it to, at its sidereal rate (the "
        "Earth's 7.292115e-5 rad/s, IERS 2010), the origin at a chosen latitude, the plumb line's, "
        "as a place is stated (A10.12). The scene's frame "
        "stays inertial (A2.10): the turning reaches the systems named in the ground's turning "
        "coordinates, Foucault's pendulum and the eastward fall, whose Coriolis and centrifugal "
        "terms come from L (A10.12), and they take the scene's planet, rate and latitude. A body "
        "of the World under a turning planet's pull is refused at the step, since its step holds "
        "neither term, unless the planet is centred: that scene is inertial about the planet's "
        "centre and its bodies need neither term (A5.45). On a still planet every ground preset "
        "names the turning's largest effects as its limit (A5.27).",
        [f"{_SCENE}.set_planet", f"{_SCENE}._step_once", f"{_SCENE}.add_lagrangian_system"],
        [
            "tests/test_simulation_systems.py::test_a_turning_planet_turns_foucaults_plane_and_"
            "refuses_a_body_of_the_world",
        ],
    ),
    Assumption(
        "A5.31",
        "Halley's comet as Clairaut made it: one element chosen to meet the return before",
        "The comet starts at Halley's perihelion of 1682 on his elements of 1705 (Synopsis, "
        "p. 7), all but the semi-major axis. That axis is chosen so that the long run backward "
        "among the planets passes perihelion within 0.01 days of Halley's perihelion of 1607 "
        "(the same table): the planets' pull over the revolution before is counted once, as "
        "Clairaut counted it. The run backward is the run with every velocity reversed, since "
        "Newton's law and velocity Verlet are both symmetric in time. The shoot takes Kepler's "
        "slope for its first correction and secant steps after; a shoot that has not met 1607 "
        "after six runs is refused. Each step h and h/2 has its own shoot; the two returns' "
        "difference is the estimate (A5.29). Halley printed no uncertainty for the other four "
        "elements: the trace moves each by his error of 1682 (against SAO/1682) and by his "
        "error of 1607 (against SAO/1607), shoots again, and takes the 1607 moves in "
        "quadrature as the prediction's sigma, an estimate.",
        [
            "simulation.epistemic.predictions.previous_perihelion",
            "simulation.epistemic.predictions.clairaut_shoot",
            "simulation.epistemic.predictions.compute_halley_trace",
        ],
        [
            "tests/test_tier5_predictions.py::test_clairauts_orbit_meets_1607_and_its_return_"
            "comes_nearer_than_the_76_year_ellipse",
            "tests/test_tier5_predictions.py::test_halleys_errors_of_1682_carry_the_miss_and_"
            "those_of_1607_give_its_sigma",
        ],
    ),
    Assumption(
        "A5.44",
        "A phase patch is carried by its body's springs alone, along one axis",
        "A patch of starting states differs from its body's start along one axis only, place "
        "and momentum; each state is carried by the springs' force on the body there, the "
        "other end of each spring its anchor or the other body held at its start. Every other "
        "force, a named force, a field's pull, another body's, a dashpot's, a drag, a drive, "
        "a contact spring, is left out of the patch's map. Where the scene has one at the "
        "start, or the body starts moving off the axis, the patch is flagged as outside A5.44 "
        "with what is left out, and drawn still. The patch is a reading: the scene's run is "
        "stepped as before.",
        ["simulation.mixins.phase_patch.spring_force", "simulation.mixins.phase_patch.left_out"],
        [
            "tests/test_tier5_phase_patch.py::test_a_force_besides_the_springs_flags_the_patch_"
            "and_it_is_drawn_still",
            "tests/test_tier5_phase_patch.py::test_euler_grows_the_area_by_one_plus_h_squared_"
            "omega_squared_a_step",
        ],
    ),
    Assumption(
        "A5.51",
        "A body's orbit about another is read as the two bodies alone, bound by its energy's sign",
        "The orbit of a body about a primary is read from their relative place r and velocity "
        "v as if the two were alone: mu = G (M + m), the angular momentum per unit reduced mass "
        "h = r x v, the eccentricity vector e = (v x h) / mu - r / |r| and the energy per unit "
        "reduced mass eps = v.v / 2 - mu / |r|, each a Quantity with its range. The orbit is "
        "bound where the whole range of eps lies below zero, unbound where it lies at or above "
        "zero, and undecided where it straddles zero: no verdict is given that the range does "
        "not prove. Where a third body pulls or a drag or a tide acts, these are the osculating "
        "readings, the conic the two bodies alone would follow from that instant, and they "
        "change; with the two bodies alone they are constant, which the run's readings test.",
        ["simulation.observables.orbit_readings.kepler_state"],
        [
            "tests/test_tier5_capture.py::test_a_flyby_keeps_its_energy_and_its_conic_and_leaves",
            "tests/test_tier5_capture.py::test_the_verdict_is_given_only_where_the_range_proves_it",
        ],
    ),
)

TIER = 5
LAYER = "simulation"
