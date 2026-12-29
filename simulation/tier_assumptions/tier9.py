"""The simulation layer's assumptions of Tier 9, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_OSC = "simulation.mechanics.oscillation"
_SPRUNG = "tests/test_tier9_scene.py::"

ASSUMPTIONS = (
    Assumption(
        "A9.17",
        "Springs, dashpots and drives are named and change at any moment",
        "A spring, a dashpot, drag or a drive acts on point bodies with a mass, by name; each is "
        "added or taken away at any moment, and each change starts a new stretch for the laws "
        "and for every closed form, from the bodies' state then. The bodies they hold are "
        "stepped together by Tier 9's world, apart from Tier 5's, which alone steps "
        "gravitation between bodies: a held body in such a pull is refused.",
        [f"{_SCENE}._held_body", f"{_SCENE}._springs_changed", f"{_OSC}.Oscillation.step"],
        [f"{_SPRUNG}test_a_spring_on_a_body_with_a_shape_is_refused_and_says_why"],
    ),
    Assumption(
        "A9.18",
        "The springs' energy account",
        "A spring between two bodies is internal: it promises momentum and angular momentum, "
        "and energy unless a dashpot, drag or a drive acts. The springs' stored energy joins "
        "the potential energy; the heat the dashpots, drag and meetings make is summed by the "
        "trapezoid over each step, the drives' work beside it, and the mechanical energy now, "
        "with that heat added and that work taken away, is checked against the start.",
        [f"{_SCENE}.potential_energy", f"{_OSC}.Oscillation.step", "simulation.observables.readings._ledger"],
        [f"{_SPRUNG}test_the_dashpots_heat_balances_the_energy_the_block_lost"],
    ),
    Assumption(
        "A9.19",
        "A string's energy is read",
        "A string's energy, the kinetic sum of mu ds u'^2 / 2 and the stretch sum of "
        "T (Delta u)^2 / (2 ds), is read each step beside its rounding radius, its largest "
        "slope and, where the step is exact, its gap from d'Alembert's solution.",
        ["simulation.observables.readings.strings"],
        [f"{_SPRUNG}test_a_strings_reading_gives_its_energy_and_its_gap_from_dalembert"],
    ),
    Assumption(
        "A9.20",
        "A body's material gives its speed of sound",
        "A body with a shape may be given a material, a row of the sound dataset: its bar "
        "speed c, its crossing time tau = L / c over its longest chord, and after each blow "
        "the band Delta v tau of the rigid limit (A9.14) in its contacts' records. A point has "
        "no length to cross and is refused; a body with no material is rigid by assumption, "
        "and flagged.",
        [f"{_SCENE}.set_material", "simulation.mechanics.rigidity.blow", "simulation.observables.readings.rigidity"],
        [
            "tests/test_tier9_rigid_limit.py::test_a_ball_of_steel_records_its_crossing_and_one"
            "_with_no_material_is_flagged"
        ],
    ),
    Assumption(
        "A9.21",
        "A parameter is measured, with its source, or labelled chosen",
        "A material is a row of the sound dataset, with its source and its uncertainty, or "
        "it is refused; every spring's reading names where its parameters come from, "
        '"chosen" or the dataset row.',
        [f"{_SCENE}.set_material", "simulation.observables.readings.springs"],
        [f"{_SPRUNG}test_the_springs_reading_gives_stretch_tension_and_energy"],
    ),
    Assumption(
        "A9.22",
        "A wave's arrival is a watch",
        "When a push arrives at a body is the moment the body first passes its place now "
        "moved by a stated displacement, along a stated axis: a position watch, found within "
        "the window of the step it falls in (A0.27).",
        [f"{_SCENE}.watch_arrival"],
        [f"{_SPRUNG}test_a_waves_arrival_is_found_within_the_step_it_falls_in"],
    ),
    Assumption(
        "A9.24",
        "A harmonic closed form only where the law is linear",
        "A body's harmonic closed form is made only where its law is linear, so that no "
        "finite swing is checked against a linear formula: a body on a spring with a cubic "
        "term has none, its period depending on its swing (A9.23), and a body that swings "
        "off one line, a pendulum's bob, has none either. Where a preset or a lesson sets a "
        "finite swing beside a linear formula, it gives the amplitude's correction, exact by "
        "the arithmetic-geometric mean (A9.23). The planned widening of a harmonic stretch by "
        "its amplitude correction is not built, since no stretch needs it.",
        ["simulation.mechanics.oscillator._find_line"],
        [f"{_SPRUNG}test_a_block_on_a_cubic_spring_has_no_harmonic_closed_form"],
    ),
    Assumption(
        "A9.25",
        "A body on springs alone on a line keeps to the oscillator's closed form",
        "A body held by springs, dashpots and drives to fixed points along one line carries "
        "the damped, driven oscillator's closed form (A9.15), begun afresh at every change; "
        "every step its place and velocity must overlap the closed form's within their "
        "ranges, or the step is reported as failed. Past an anchor the line's law ends, and the "
        "form with it.",
        [f"{_OSC}.Oscillation.check", f"{_SCENE}.reading"],
        [f"{_SPRUNG}test_a_block_on_a_spring_in_the_earths_pull_follows_its_closed_form"],
    ),
    Assumption(
        "A9.26",
        "A speed of sound below the speed of light",
        "A chain's speed of sound, a sqrt(k/m), is surely below the speed of light, "
        "c = 299792458 m/s exactly, or the chain is refused: in our universe no push crosses "
        "a body faster than light (special relativity, Tier 13b). A scene may bend it (A0.43) "
        "to allow any speed, and a push then outruns light.",
        [f"{_OSC}.add_chain", f"{_OSC}._sound_admit"],
        [
            "tests/test_tier9_universes.py::test_a_chain_whose_sound_outruns_light_is_refused"
            "_in_our_universe_and_runs_in_one_that_bends_a9_26"
        ],
    ),
    Assumption(
        "A9.28",
        "A drag outside its regime is flagged, and the run goes on",
        "Each step, a body under quadratic air drag whose Reynolds number lies outside its "
        "drag's regime (A9.27) is flagged, the span from the step's start to the last step "
        "outside it kept with the Reynolds numbers met and the reason; the run keeps the "
        "constant C_d it was given and goes on. The Scene's reading gives the drag, the "
        "Reynolds number, the terminal speed sqrt(W / kappa) in the pull acting now and, for a "
        "body that started at rest, the closed form of its fall over every value the pull took.",
        [f"{_OSC}.Oscillation.note_regimes", "simulation.scene.Scene.air_drag_reading"],
        [
            "tests/test_tier9_air_drag.py::test_a_drop_from_rest_is_flagged_below_re_ten_cubed"
            "_and_keeps_running",
            "tests/test_tier9_air_drag.py::test_a_globe_dropped_in_still_air_reaches_root_two_m"
            "_g_over_rho_c_d_a",
        ],
    ),
)

TIER = 9
LAYER = "simulation"
