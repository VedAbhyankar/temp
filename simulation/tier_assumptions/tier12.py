"""The simulation layer's assumptions of Tier 12, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/statistical_assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_SYSTEMS = "simulation.mixins.systems.SystemsMixin"
_SPINS = "simulation.mixins.spins"
_READ = "simulation.observables.system_readings"
_TESTS = "tests/test_tier12_ising.py::"
_ENGINES = "simulation.mixins.engines"
_CYCLE_TESTS = "tests/test_tier12_cycles.py::"
_COUNTED = "simulation.mixins.counted"
_COUNTING_TESTS = "tests/test_tier12_counting.py::"
_FLUID_TESTS = "tests/test_tier12_fluids.py::"
_DEMON = "simulation.mixins.demon"
_DEMON_TESTS = "tests/test_tier12_demon.py::"
_GRAINS = "simulation.mixins.brownian"
_GRAIN_TESTS = "tests/test_tier12_brownian.py::"

ASSUMPTIONS = (
    Assumption(
        "A12.66",
        "Statistical systems on the scene's clock",
        "A scene may hold statistical systems beside its bodies, each under its own name. A "
        "system keeps its own ticks (sweeps, small steps), each a surely positive time, and is "
        "advanced to the scene's time at the end of every step, after the bodies. A lattice "
        "of more than 70 000 spins is refused: a sweep must fit a step of the sandbox.",
        [
            f"{_SYSTEMS}.add_system",
            f"{_SYSTEMS}._advance_systems",
            f"{_SYSTEMS}._checked_tick",
            f"{_SCENE}._step_once",
            f"{_SPINS}.SpinSystem.advance_to",
            f"{_SPINS}.SpinsMixin.add_spin_lattice",
        ],
        [f"{_TESTS}test_a_lattice_sweeps_once_per_sweep_time_on_the_scenes_clock"],
    ),
    Assumption(
        "A12.67",
        "Every random number from a recorded seed",
        "Each system draws its random numbers from its own generator, Python's Mersenne "
        "Twister seeded by the seed the scene records; a random start is drawn from it too. A "
        "reset returns the system to its start and its generator to its seed, so a run is "
        "repeated bit for bit on the same machine.",
        [
            f"{_SYSTEMS}._reset_systems",
            f"{_SCENE}.reset",
            f"{_SPINS}.SpinSystem.reset",
            f"{_SPINS}.SpinSystem._start_spins",
        ],
        [f"{_TESTS}test_a_reset_lattice_repeats_its_run_bit_for_bit"],
    ),
    Assumption(
        "A12.68",
        "A change starts a new stretch",
        "A change of a system's setting, made now, scheduled or ramped, or an edit by hand, "
        "starts a new stretch; averages are taken over the present stretch, its first settling "
        "sweeps left out, so a reading belongs to one temperature and one field. A change "
        "before the first sweep sets the start; one made later lasts until a reset; a "
        "scheduled one is made again after each reset.",
        [
            f"{_SPINS}.SpinSystem._set",
            f"{_SPINS}.SpinSystem.stretch",
            f"{_SPINS}.SpinSystem.change",
        ],
        [f"{_TESTS}test_a_change_of_temperature_starts_a_new_stretch_and_a_reset_forgets_it"],
    ),
    Assumption(
        "A12.69",
        "A sweep stands for a stretch of time",
        "Read as Glauber's kinetic Ising model, each spin is offered a flip once per sweep time "
        "on average, so the scene's clock counts sweeps in units of the sweep time. Wolff's "
        "clusters have no such dynamics: under them a sweep is a unit of work, given the same "
        "time.",
        [f"{_SPINS}.SpinSystem.advance_to"],
        [f"{_TESTS}test_a_lattice_sweeps_once_per_sweep_time_on_the_scenes_clock"],
    ),
    Assumption(
        "A12.70",
        "Readings say proven or statistical",
        "A reading of a run is a mean with its standard error, labelled statistical; an exact "
        "prediction is a proven range; the two are set side by side with A0.40's verdict: "
        "agrees within 3 standard errors, disagrees beyond 5.",
        [f"{_READ}.statistic", f"{_READ}.verdict_row"],
        [f"{_TESTS}test_a_lattices_reading_sets_each_average_beside_its_exact_prediction"],
    ),
    Assumption(
        "A12.75",
        "A heat engine on the scene's clock",
        "A heat engine holds 1 to 20 000 molecules in a cylinder of fixed cross-section, so its "
        "length stands for its volume and the force on its piston for its pressure. Its cycle "
        "is Carnot's, Stirling's or Otto's between a hot bath above a cold one, cut into legs "
        "of the quasi-static cycle: a stroke at the piston's steady speed, or a stay of 40 "
        "crossings at fixed volume. An isotherm's or a heating's end wall is the bath at that "
        "temperature; an adiabat's is insulating. The legs repeat turn after turn.",
        [f"{_ENGINES}.EnginesMixin.add_heat_engine", f"{_ENGINES}.HeatEngineSystem._legs"],
        [f"{_CYCLE_TESTS}test_an_engine_on_the_scenes_clock_repeats_its_run_from_its_seed"],
    ),
    Assumption(
        "A12.76",
        "An engine's efficiency is a statistic of its turns",
        "Each finished turn gives its work, the net heat from each bath and its efficiency, "
        "the work over the hot bath's heat. The turns are read as independent samples: the "
        "mean efficiency's standard error is the turns' spread over the square root of their "
        "count. It is set beside the quasi-static cycle and Carnot's bound (A12.70).",
        [f"{_READ}.heat_engine"],
        [f"{_CYCLE_TESTS}test_a_carnot_engine_of_molecules_agrees_with_its_quasi_static_cycle"],
    ),
    Assumption(
        "A12.79",
        "A counted system on the scene's clock",
        "Solids, urns and rings tick once per tick time, which is one step unless given, each "
        "tick a stated number of hops or moves; a system holds at most 100 000 oscillators, "
        "balls or sites. Its record keeps every tick's macrostate and ln of its count. An "
        "average is taken over the run's second half, as a correlated series thinned to at "
        "most 2000 samples (A12.62), and set beside the exact average (A12.70).",
        [f"{_COUNTED}.CountedMixin.add_einstein_solids", f"{_COUNTED}.CountedMixin.add_urns",
         f"{_COUNTED}.CountedMixin.add_kac_ring", f"{_READ}.counted"],  # fmt: skip
        [f"{_COUNTING_TESTS}test_counted_systems_tick_on_the_clock_and_repeat_from_their_seed"],
    ),
    Assumption(
        "A12.82",
        "A fluid on the scene's clock",
        "A fluid moves along straight legs in (t, v), each over a stated time, and is read at "
        "every step at the state its path reaches then: a quasi-static path of equilibrium "
        "states, with no time for the fluid to lag. Given its substance's T_c and P_c it is "
        "read in kelvin and pascal.",
        [
            "simulation.mixins.fluids.FluidSystem",
            "simulation.mixins.fluids.FluidsMixin.add_van_der_waals",
            f"{_READ}.fluid",
        ],
        [f"{_FLUID_TESTS}test_a_fluid_runs_its_path_and_condenses_where_maxwell_says"],
    ),
    Assumption(
        "A12.83",
        "Szilard's engine and Landauer's erasure",
        "One molecule in a cylinder; each turn the demon looks which half it is in and lets it "
        "push a partition out from the middle to the far end against the bath, the cylinder "
        "mirrored when the molecule is on the right. The demon's memory is a second "
        "one-molecule cylinder; to wipe it, its partition is lifted and the molecule squeezed "
        "back into the left half against the same bath. Both strokes are the piston gas's "
        "(A12.73), at the partition's steady speed. A scene may bend Landauer's price off "
        "(Scene.bend): the memory is then wiped with no stroke, no work and no heat.",
        [f"{_DEMON}.SzilardSystem._turn", f"{_DEMON}.SzilardSystem.set_price",
         f"{_DEMON}.DemonMixin.add_szilard_engine", "simulation.epistemic.thermal_bends._price_changed"],  # fmt: skip
        [f"{_DEMON_TESTS}test_szilards_work_and_landauers_cost_are_each_kt_ln_2_when_slow",
         f"{_DEMON_TESTS}test_a_demon_paid_nothing_draws_work_from_one_bath"],  # fmt: skip
    ),
    Assumption(
        "A12.84",
        "A demon on the scene's clock, read turn by turn",
        "Szilard's engine runs whole turns only, as many as fit the scene's time; a turn is "
        "one stroke, or two with the erasure. The turns are independent samples: each mean's "
        "standard error is the spread over the square root of the count, set beside k T ln 2 "
        "(A12.70).",
        [f"{_DEMON}.DemonMixin.add_szilard_engine", f"{_DEMON}.SzilardSystem.advance_to",
         f"{_READ}.szilard"],  # fmt: skip
        [f"{_DEMON_TESTS}test_a_demon_runs_whole_turns_and_repeats_from_its_seed"],
    ),
    Assumption(
        "A12.89",
        "Brownian grains on the scene's clock",
        "A scene holds 1 to 10 000 grains of one radius in one, two or three axes, each place "
        "marked every interval as Perrin marked his; each interval every grain takes one "
        "step, the grains independent of one another. The readings set the mean square of a "
        "projection beside 2 D t, count the displacements' lengths in rings a quarter of "
        "the root mean square wide against Gauss's law by chi-squared, nothing fitted, and "
        "read N_A back from the run.",
        [f"{_GRAINS}.BrownianMixin.add_brownian_grains", f"{_READ}.grains"],
        [f"{_GRAIN_TESTS}test_grains_walk_on_the_clock_repeat_from_their_seed_and_obey_gauss"],
    ),
    Assumption(
        "A12.90",
        "The liquid kicks its grains (bendable)",
        "In our universe the liquid's molecules kick each grain and drag it, and the grain "
        "walks. A scene may bend this (Scene.bend): the molecules then pass through, and "
        "each grain keeps a velocity drawn at T, sqrt(k T / m) an axis, and flies straight.",
        [f"{_GRAINS}.BrownianSystem._tick", f"{_GRAINS}.BrownianSystem.reset",
         f"{_GRAINS}.BrownianMixin.add_brownian_grains", f"{_GRAINS}.kicks_changed"],  # fmt: skip
        [f"{_GRAIN_TESTS}test_unkicked_grains_fly_straight_and_count_no_atoms"],
    ),
)

TIER = 12
LAYER = "simulation"
