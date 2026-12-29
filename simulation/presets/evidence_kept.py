"""The evidence of the presets of a tier cut over that their programs' `evidence` lines cannot state yet (M14).

A program states evidence as `evidence "THEORY": PREDICTION against dataset KEY "label"` (rule S25). Two presets of
Tier 0 set beside their run a figure the lines cannot say, so each keeps a Python function, found by the preset's key
through `found_by`; docs/lab/language_cutover.md lists each with its reason.

PATRIOT_CLOCK (`tier0_history._patriot_evidence`): its rows read the clock register the scene holds
(`Scene.clock_register`), which has no reading in the language, and run over the rows of the GAO's table.
GALILEOS_INCLINED_PLANE (`tier0_worlds._plane_evidence`): its measurements are built at the run, the folio's distances
with the sigmas of two models of the folio's errors (`folio_fit`, `model_sigmas`), and are no records of a dataset,
so no `dataset KEY "label"` names them; the unit the plane implies is a fit over them.

Four presets of Tier 1 keep theirs, found the same way: the Moon's inverse square (`tier1_curvilinear._moon_inverse_square_evidence`) and Newton's moon test
(`_newton_moon_evidence`) work their predictions and the model errors of the Moon's orbit (`lunar_orbit.inverse_square_terms`, `corrected_terms`, `newton_distance()`), none
of them a function of the language's table; Huygens's fall (`_huygens_fall_evidence`) is set beside
`HUYGENS_FALL`, a printed figure that is no record of a dataset (`dataset KEY "label"` names records); Galileo's
folio 116v (`tier1_folio._flight_evidence`) builds a model error for each of its ten rows at the run from the
difference of two landings and takes the rolling factor from `rolling_factor()`.

Tier 2 keeps eight (language_spec.md 11.4, M14), each a function of the scene's readings that the lines cannot state
(docs/lab/language_cutover.md lists each with its reason): MASSES_FALL_TOGETHER
(`tier2._falling_evidence`: the weights per mass of the bodies read from the run, and the Eotvos ratio of two
datasets' masses), CRATE_ON_THE_MOON (`tier2._moon_evidence`: the Moon's pull from its GM and mean radius, carried
by the free-air gradient), HAMMER_AND_FEATHER (`tier2_thought.equal_falls`: the accelerations of the two bodies at
their weights, a ratio of readings the run's trace does not hold), the three third-law presets
(`evidence.third_law_evidence`: the imbalance of two bodies' changes of motion, a function of the bodies' start and
now, with the law's own figure before any change), ARISTOTLES_WORLD (`evidence.aristotle_power`: a power read from
two moments of the trace by a logarithm of drops) and DIRECTIONAL_INERTIA (`evidence.inertia_anisotropy`: the body's
acceleration at the run's last step).

Tier 3 keeps one, JOULES_PADDLE (`tier3_history._joule_evidence`: the bath's warming over twenty falls, read from the scene's
`bath_warming` and `spring_heat`, which have no reading in the language). DROP_ENERGY and LEIBNIZ_LIVING_FORCE state theirs as
lines against the datasets GALILEO and TIMED_FALLS.

Tier 4 keeps seven: the collision presets STOP_SHOT, GLIDERS_EXCHANGE and GLIDERS_STICK (`tier4._collision_evidence`: the
momentum kept and the restitution read from the run, beside Newton's ratios), HUYGENS_AND_WREN (`tier4._huygens_evidence`),
ROBINS_PENDULUM (`evidence.third_law_evidence`), NEWTONS_PENDULUM_COLLISIONS (`tier4_thought.kept_in_newtons_collisions`:
the changes of motion by Descartes's rules and the impulse) and GODDARD_1926 (`tier4_rockets._goddard_evidence`: the highest
point of the run, a range read from the trace).

Tier 5 keeps 28 (`KEPT_BY_NAME`, each a plain function of the scene in the module of its data): the Kepler, moon-test and
Cavendish rows of the Newton presets, Kater's pendulum, the three predictions, the four of Neptune, the six of the Principia's
third book (`tier5_newton`, `tier5_newton_2`), the two tide presets that read the run's tide, the three oblate presets and
the two alternate universes (`evidence.changing_g`, `evidence.negative_mass_fall`); each reads the run's trace or a figure
of the dataset the lines cannot name. The other 36 have no evidence and no reason for lacking it (`LACKING`).

Presets of a tier cut over that state neither evidence nor a reason for lacking it (`LACKING`) leave the gap counted
as lacking (Preset's docstring, decision 94); their programs hold no `evidence` and no `no_evidence` line.

Tier 11a keeps five (`KEPT_TIER11A`: Millikan's two drops, Cavendish's shell, the bent exponent and Coulomb's balance,
each a function of the run that the lines cannot state yet). Tier 6 keeps five (`KEPT_TIER6`: the two Foucault pendulums with a dataset's runs beside the bob's turning, and the three bodies in space whose periods or rate the calculator reads); Tier 7 keeps five (BALL_BOUNCES_BACK, BALL_BOUNCES_LOWER, BALL_BOUNCES_ON_THE_MOON, BLOCK_ON_A_FRICTIONLESS_SLOPE, NEWTONS_PENDULUMS:
`tier7.KEPT_EVIDENCE`), each a prediction worked at the run from the drag's bound (`bounce_drag`) or the folio's power,
set beside a dataset's record; the other Tier 6 and Tier 7 presets built from their programs have no evidence and no
reason for lacking it (the open gap).

The functions stand in the modules of their data, and are found here when a program's preset is made, which happens at
the foot of those modules.
"""


LACKING = frozenset(
    {
        "CART_AND_CAR", "BLOCK_PUSHED", "CANNON_PUSH", "FIRST_LAW", "FORCES_ADD", "TUG_OF_WAR",
        "APPLE_IN_A_FALLING_ELEVATOR", "PULLED_TOGETHER", "MASSES_ON_ONE_PATH", "WIND_ON_LIGHT_AND_HEAVY",
        "CROSSWIND_KICK", "MODEL_ROCKET", "DOCKING", "HOVER", "THIRD_LAW_SWITCHED_OFF", "WEIGHED_WITHOUT_WEIGHT",
        "FALLING_ELEVATOR",
    }
) | frozenset(
    {
        "EULER_ENERGY_DRIFT", "BLOCK_WORK", "THROWN_UP_ENERGY", "LAUNCH_ENERGY", "SAME_SPEED_ANY_DIRECTION",
        "WORK_BY_WEIGHT", "SIDEWAYS_WORK", "CAR_POWER", "ROCKET_WORK", "BRAKING_WORK", "SAME_WORK_TWO_RATES",
        "PUSH_APART", "ZERO_OF_POTENTIAL", "HEAVY_AND_LIGHT_ENERGY", "KICKS_IN_SPACE", "DRONE_CLIMB",
        "PULL_SWITCHED_ON_MID_FLIGHT", "WORK_SEEN_FROM_A_TRAIN", "CRASH_AS_A_FALL",
    }
) | frozenset(
    {
        "BALL_ACROSS_A_MERRY_GO_ROUND", "SPINNING_WHEEL", "MOTOR_SPINS_A_WHEEL", "BRAKED_FLYWHEEL",
        "ONE_TORQUE_THREE_SHAPES", "SPINNING_BATON", "REACTION_WHEEL", "COUPLE_AND_PUSH", "WHERE_THE_MASS_IS",
        "BOX_LANDS_ON_A_CORNER", "DISCS_MEET_OFF_CENTRE", "THREE_BOX_STACK", "NEWTONS_CRADLE", "SUPERBALL_IN_A_BOX",
        "BALL_OFF_A_WALL", "ROD_STRUCK_OFF_CENTRE", "CORNER_SENDS_IT_BACK", "PUSHES_ON_TWO_LINES",
        "POINSOT_CONSTRUCTION", "TENNIS_RACKET_FLIP", "ROD_FROM_LUMPS", "FOUCAULT_PENDULUM_ON_A_TURNTABLE",
        "ICE_SPHERES_AND_SATURNS_RINGS", "ICE_LAW_BESIDE_CONSTANT_E", "THE_BREAK",
        "GLANCING_HIT_WITHOUT_THE_THIRD_LAW", "BALL_BOUNCES_HIGHER", "CRADLE_THAT_GAINS", "DOMINOES_ON_ICE", "THREE_RESTITUTIONS",
        "PASSING_THROUGH", "BOWLING", "TENNIS_AND_BASKETBALL", "REAR_END", "TACKLE", "CROSSROADS", "CUT_SHOT",
        "GLANCING_PUCKS", "COLLISION_IN_SPACE", "ROW_OF_BALLS", "AIR_TABLE", "SLED_PUSH", "PUCK_STRUCK_SIDEWAYS",
        "GLIDERS_PUSHED_APART", "THROWN_AT_EACH_OTHER", "THE_EARTH_RECOILS", "CRADLE_TWO_IN_TWO_OUT",
        "STACKED_BALL_DROP", "ASTRONAUT_THROWS_A_WRENCH", "MUNCHHAUSEN", "TSIOLKOVSKY_1903", "TWO_STAGES",
        "GRAVITY_LOSS", "MOMENTUM_FROM_NOWHERE", "NEGATIVE_MASS_COLLISION", "DESCARTES_RULES_OF_IMPACT",
    }
) | frozenset(
    {
    "VERLET_ENERGY_KEPT", "SYMPLECTIC_FALL", "SATELLITE_VERLET", "ORBIT_IN_COMPONENTS", "SATELLITE_SYMPLECTIC",
    "SATELLITE_EULER", "ESCAPE_SPEED", "BINARY_STARS", "EARTH_AND_MOON", "FIGURE_EIGHT", "ORBIT_RAISING_BURN",
    "EUCLIDEAN_ORBIT", "TAXICAB_ORBIT_BY_POTENTIAL", "TAXICAB_ORBIT_BY_FORCE", "FIELD_WITH_MEMBERS",
    "FIELD_TURNED_OFF", "NEWTONS_CANNON", "TROJAN_ASTEROID", "GRAVITATIONAL_SLINGSHOT", "MOON_AROUND_THE_SUN",
    "TIDAL_FIELD_ROUND_THE_EARTH", "TIDES_IN_AN_INVERSE_CUBE_UNIVERSE", "TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE",
    "PARKING_ORBIT_NODE_DRIFT", "PHASE_PATCH_EULER", "PHASE_PATCH_SYMPLECTIC_EULER", "PHASE_PATCH_LEAPFROG",
    "PHASE_PATCH_RK4", "PHASE_PATCH_STIFFENING_SPRING", "FLYBY_CANNOT_CAPTURE", "THREE_BODY_CAPTURE",
    "CAPTURE_BY_DRAG", "INVERSE_CUBE_SPIRAL", "FOUR_AXES_ORBITS", "MANHATTAN_SPEEDS", "FORWARD_DRIVE",
    }
) | frozenset(
    {  # Tier 11a (decision A9.2): the presets with no evidence function
    "LIKE_AND_UNLIKE", "CYCLOTRON_ORBIT", "DIPOLE_FIELD_LINES", "OPPOSITE_CURVES", "DRIFT_IN_CROSSED_FIELDS",
    "MASS_SPECTROMETER", "THOMSONS_TUBE", "LIKE_CHARGES_ATTRACT", "MAGNETIC_FORCE_DOES_WORK", "MONOPOLE_CONE",
    "MAGNETIC_BOTTLE", "OERSTEDS_NEEDLE", "WIRE_FIELD_FALLS_AS_ONE_OVER_R", "PARALLEL_CURRENTS_ATTRACT",
    "THIRD_LAW_FAILS", "AURORA", "MAGNETIC_FORCE_DOES_NO_WORK", "EARNSHAWS_SADDLE",
    }
) | frozenset(
    {  # Tier 11b (decision A10.3): the presets with no evidence function
    "MAGNET_THROUGH_A_RING", "FARADAYS_RING_1831", "BAR_ON_RAILS", "LENZ_REVERSED",
    }
) | frozenset(
    {  # Tier 12 (decision A11.17): the presets with no evidence function
    "REVERSED_GAS", "MAXWELL_BOLTZMANN_FROM_ONE_SPEED", "IDEAL_GAS_LAW", "CROWDED_WALLS", "MILLER_KUSCH_BEAM",
    "PISTON_SLOW_AND_SLAMMED", "SOUND_IN_A_NARROW_TUBE", "SOUND_WITHOUT_MEETINGS", "CARNOT_ENGINE",
    "CARNOT_SLOW_AND_FAST", "STIRLING_ENGINE", "OTTO_ENGINE", "ENGINE_WITHOUT_COLLISIONS", "TWO_EINSTEIN_SOLIDS",
    "SMALL_SOLIDS_COUNTED", "EHRENFEST_URNS", "EHRENFEST_RECURRENCE", "FLUCTUATIONS_SHRINK", "KAC_RING",
    "KAC_RING_BACKWARDS", "VAN_DER_WAALS_ISOTHERM", "CONTINUITY_OF_STATES", "CRITICAL_ISOTHERM", "SZILARD_ENGINE",
    "DEMON_WHO_NEVER_FORGETS", "SZILARD_IN_A_HURRY", "ISING_ORDER_AND_DISORDER", "ISING_EVERY_STATE_COUNTED",
    "ISING_ONSAGERS_TEMPERATURE", "ISING_HYSTERESIS", "ISING_CHAIN_NEVER_ORDERS", "ISING_FOUR_AXES",
    "ISING_CRITICAL_SLOWING_DOWN", "ISING_QUENCH", "BROWNIAN_GRAINS_IN_SPACE", "MOLECULES_NEVER_MEET",
    "DEMON_PAID_NOTHING", "GRAINS_NO_MOLECULE_KICKS", "COUNTS_IN_HALF_A_BOX", "COUNTS_IN_SPACE", "HOT_ELECTRON_GAS",
    }
) | frozenset(
    {  # Tiers 13a to 14e (decision A11.25): the presets with no evidence function
    "DYE_IN_A_STREAM", "DYE_SPREADS", "DYE_SPREADS_COARSE_GRID", "DYE_SPREADS_TEN_TIMES_D",
    "DYE_IN_A_STREAM_HALF_COURANT", "DYE_IN_A_STREAM_COURANT_TWO", "TAYLOR_GREEN_PROJECTED", "LID_DRIVEN_CAVITY",
    "LID_DRIVEN_CAVITY_RE_400", "LID_DRIVEN_CAVITY_RE_1000", "TAYLOR_GREEN_LOOSE_PROJECTION", "TAYLOR_GREEN_COURANT_TWO",
    "DIFFUSION_RUN_BACKWARDS", "VORTEX_WITHOUT_THE_PROJECTION", "CAVITY_OF_NEGATIVE_VISCOSITY", "CHANNEL_POISEUILLE",
    "CHANNEL_POISEUILLE_COARSE", "CHANNEL_POISEUILLE_FINE", "CHANNEL_POISEUILLE_STEP_PAST_BOUND", "CYLINDER_DRAG",
    "CYLINDER_DRAG_RE_HALF", "CYLINDER_DRAG_RE_TWO", "CYLINDER_DRAG_RE_FIVE", "CYLINDER_BLOCKAGE_EIGHTH",
    "CYLINDER_DRAG_RE_FORTY_SEVEN", "ELECTRON_THROUGH_A_MEGAVOLT", "HEAVIER_WHEN_STUCK",
    "FAST_BALL_STICKS_TO_ONE_AT_REST", "LIGHT_CLOCK", "TWIN_PARADOX", "BARN_AND_POLE", "ONE_G_FOR_A_YEAR",
    "MR_TOMPKINS_TOWN", "PUSHED_STEEL_ROD", "FREE_PACKET_SPREADS", "ELECTRON_IN_A_BOX", "BASEBALL_WAVELENGTH",
    "PROTON_MASS_ELECTRON", "WAVE_PACKET_SPREADS", "TUNNELLING_THROUGH_A_BARRIER", "HYDROGEN_LEVELS_IN_N",
    "MERCURY_1S", "MUONIC_HYDROGEN", "HYDROGEN_LEVELS_BY_L", "ZEEMAN_HALPHA_TRIPLET", "ZEEMAN_FIELD_SWEEP",
    "ORBITAL_1S", "ORBITAL_2PZ", "ORBITAL_2PX", "ORBITAL_2PY", "ORBITAL_3DZ2", "H2PLUS_LCAO", "STERN_GERLACH_SILVER",
    "GHZ_FOUR_SETTINGS", "GHZ_LOCAL_BREAKDOWN", "BLACK_BODY_FIRAS", "SIRIUS_B_DEGENERATE", "BOSE_CONDENSATE_RB87_BOX",
    "BOSE_TRAP_FINITE_SIZE", "RADON_INGROWTH", "THORIUM_X_RECOVERY", "BARIUM_LANTHANUM_TRANSIENT",
    "URANIUM_238_EARLY_CHAIN", "PP_CHAIN_GAMOW_PEAK", "SOLAR_CORE_LUMINOSITY",
    }
)  # the presets of Tiers 2 to 14e with no evidence and no reason for lacking it (the open gap)

KEPT_BY_NAME = {  # Tier 5: the key -> the module of simulation.presets and the function there (a function of the scene)
    "MERCURY_ELLIPSE": ("tier5", "_kepler_evidence"),
    "FALL_FROM_THE_MOONS_DISTANCE": ("tier5", "_moon_test_evidence"),
    "BALLS_PULL_AS_THEY_FALL": ("tier5", "_cavendish_evidence"),
    "UNIFORM_FIELD_FROM_NEWTON": ("tier5_surface", "_kater_evidence"),
    "HALLEYS_COMET_RETURNS": ("tier5_predictions", "halley_evidence"),
    "CAVENDISH_WEIGHS_THE_EARTH": ("tier5_predictions", "cavendish_evidence"),
    "MERCURYS_PERIHELION": ("tier5_predictions", "mercury_evidence"),
    "UNSEEN_PLANET_FOUND": ("tier5_neptune", "neptune_evidence"),
    "LE_VERRIERS_PLANET": ("tier5_neptune", "le_verrier_evidence"),
    "ADAMS_PLANET": ("tier5_neptune", "adams_evidence"),
    "NEPTUNE_INVERSE_PROBLEM": ("tier5_neptune", "inverse_evidence"),
    "MARS_ELLIPSE_AND_EQUANT": ("tier5_newton", "tycho_evidence"),
    "KEPLER_THIRD_LAW": ("tier5_newton", "third_law_evidence"),
    "THIRD_LAW_INVERSE_CUBE": ("tier5_newton", "third_law_evidence"),
    "GALILEAN_MOONS": ("tier5_newton", "moons_evidence"),
    "EARTH_FLATTENED": ("tier5_newton", "earth_shape_evidence"),
    "ROEMER_LIGHT_TIME": ("tier5_newton", "roemer_evidence"),
    "GALILEOS_MOONS_1610": ("tier5_newton_2", "_galileos_moons_evidence"),
    "NEWTONS_MOON_TEST": ("tier5_newton_2", "_moon_test_evidence"),
    "SCHIEHALLION": ("tier5_newton_2", "_schiehallion_evidence"),
    "NEWTONS_MOUNTAIN": ("tier5_newton_2", "_mountain_evidence"),
    "SPRING_AND_NEAP_TIDES": ("tier5_tides", "_spring_and_neap_evidence"),
    "NEWTONS_SUN_TO_MOON": ("tier5_tides", "_newton_evidence"),
    "SUN_SYNCHRONOUS_ORBIT": ("tier5_oblate", "_sun_synchronous_evidence"),
    "LAUNCH_SITE_SPEED": ("tier5_oblate", "_launch_evidence"),
    "EAGLES_DESCENT_ORBIT": ("tier5_oblate", "_eagle_evidence"),
    "GROWING_G": ("evidence", "changing_g"),
    "NEGATIVE_MASS_RUNAWAY": ("evidence", "negative_mass_fall"),
}


KEPT_TIER6 = {  # Tier 6: the key -> the module of simulation.presets and the function there (a function of the scene)
    "FOUCAULT_PENDULUM_AT_BLUMENAU": ("tier6", "foucault_evidence"),
    "FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE": ("tier6", "foucault_observatoire_evidence"),
    "TOUTATIS_TUMBLES": ("tier6_3d", "_toutatis_evidence"),
    "MOON_LIBRATION": ("tier6_3d", "_moon_evidence"),
    "PRECESSION_OF_THE_EQUINOXES": ("tier6_3d", "_precession_evidence"),
}


KEPT_TIER11A = {  # Tier 11a (decision A9.2): the key -> the module and the function (a function of the scene)
    "MILLIKANS_DROP": ("tier11a", "millikan_evidence"),
    "CAVENDISHS_SHELL": ("tier11a", "shell_evidence"),
    "COULOMB_EXPONENT_BENT": ("tier11a", "bent_evidence"),
    "MILLIKANS_DROP_FALLING_AND_RISING": ("tier11a_history", "millikan_drop_evidence"),
    "COULOMBS_BALANCE": ("tier11a_history", "coulomb_balance_evidence"),
}


KEPT_TIER12 = {  # Tiers 12 to 14e (decisions A11.17, A11.25): the key -> the module and the function of the run
    "BOYLES_J_TUBE": ("tier12_gas", "boyle_evidence"),
    "MILLER_KUSCH_1955": ("tier12_gas", "miller_kusch_evidence"),
    "NEWTON_AGAINST_LAPLACE": ("tier12_piston", "sound_evidence"),
    "POWER_STATIONS": ("tier12_engines", "_plants_evidence"),
    "ANDREWS_CARBON_DIOXIDE": ("tier12_fluids", "_carbon_dioxide_evidence"),
    "ISING_SPONTANEOUS_MAGNETIZATION": ("tier12_ising", "_exponent_evidence"),
    "ISING_IN_SPACE": ("tier12_ising", "_critical_coupling_evidence"),
    "PERRINS_RINGS": ("tier12_brownian", "_avogadro_evidence"),
    "CHAUDESAIGUES_ON_A_LINE": ("tier12_brownian", "_line_evidence"),
    "FOURIERS_LAW": ("tier12_transport", "_maxwell_evidence"),
    "EINSTEINS_RELATION": ("tier12_einstein", "_relation_evidence"),
    "ELECTRONS_AT_THE_ULTIMATE_SPEED": ("tier13b", "bertozzi_evidence"),
    "GALILEOS_UNIVERSE": ("tier13b", "michelson_morley_evidence"),
    "MICHELSON_AND_MORLEY": ("tier13b", "interferometer_evidence"),
    "MUONS_AT_GAMMA_29": ("tier13b", "storage_ring_evidence"),
    "MOUNT_WASHINGTON_MUONS": ("tier13b", "mount_washington_evidence"),
    "GPS_CLOCK": ("tier13b", "gps_evidence"),
    "SUNS_MOVE_REACHES_THE_EARTH": ("tier11c_look_back", "gravity_evidence"),
    "SUNS_MOVE_FELT_AT_ONCE": ("tier11c_look_back", "gravity_evidence"),
    "DAVISSON_GERMER_1927": ("tier14a", "davisson_evidence"),
    "BALMER_LINES": ("tier14b", "balmer_evidence"),
    "BALMER_1885": ("tier14b", "balmer_1885_evidence"),
    "LYMAN_ALPHA_SCHRODINGER": ("tier14b_series", "lyman_evidence"),
    "HALPHA_ALLOWED_COMPONENTS": ("tier14b_series", "halpha_evidence"),
    "ZEEMAN_BASE_CASE": ("tier14b_zeeman", "base_evidence"),
    "BELL_CHSH": ("tier14c", "_bell_evidence"),
    "BINDING_ENERGY_CURVE": ("tier14e", "binding_evidence"),
    "ALPHA_DECAY_GAMOW": ("tier14e", "gamow_evidence"),
    "PP_NEUTRINO_FLUX": ("tier14e_solar", "flux_evidence"),
}


COLLIDING = {  # the two bodies of each collision preset whose momentum kept is read from the run (Tier 4)
    "STOP_SHOT": ("Cue ball", "Object ball"),
    "GLIDERS_EXCHANGE": ("Left glider", "Right glider"),
    "GLIDERS_STICK": ("Heavy glider", "Light glider"),
}


def found_by(key):
    """The evidence function kept for the preset `key`, or None for a preset that lacks it (LACKING); KeyError where
    the program's lines must state it."""
    if key in LACKING:
        return None
    if key in ("BALL_BOUNCES_BACK", "BALL_BOUNCES_LOWER", "BALL_BOUNCES_ON_THE_MOON", "BLOCK_ON_A_FRICTIONLESS_SLOPE", "NEWTONS_PENDULUMS"):
        from simulation.presets.tier7 import KEPT_EVIDENCE

        return KEPT_EVIDENCE[key]
    if key == "MASSES_FALL_TOGETHER":
        from simulation.presets.tier2 import _falling_evidence

        return _falling_evidence
    if key == "CRATE_ON_THE_MOON":
        from simulation.presets.tier2 import _moon_evidence

        return _moon_evidence
    if key == "HAMMER_AND_FEATHER":
        from simulation.presets.tier2_thought import equal_falls

        return equal_falls
    if key in ("SKATERS_PUSH_APART", "SKATERS_WITHOUT_THE_THIRD_LAW"):
        from simulation.presets.evidence import third_law_evidence

        return third_law_evidence("Heavy skater", "Light skater")
    if key == "PAIR_PUSHES_ITSELF":
        from simulation.presets.evidence import third_law_evidence

        return third_law_evidence("Rear cart", "Front cart")
    if key == "ARISTOTLES_WORLD":
        from simulation.presets.evidence import aristotle_power

        return aristotle_power
    if key == "DIRECTIONAL_INERTIA":
        from simulation.presets.evidence import inertia_anisotropy

        return inertia_anisotropy
    if key == "JOULES_PADDLE":
        from simulation.presets.tier3_history import _joule_evidence

        return _joule_evidence
    if key == "PATRIOT_CLOCK":
        from simulation.presets.tier0_history import _patriot_evidence

        return _patriot_evidence
    if key == "GALILEOS_INCLINED_PLANE":
        from simulation.presets.tier0_worlds import _plane_evidence

        return _plane_evidence
    if key == "MOON_CENTRIPETAL":
        from simulation.presets.tier1_curvilinear import _moon_inverse_square_evidence

        return _moon_inverse_square_evidence
    if key == "MOON_CENTRIPETAL_AS_NEWTON":
        from simulation.presets.tier1_curvilinear import _newton_moon_evidence

        return _newton_moon_evidence
    if key == "HUYGENS_CENTRIFUGA":
        from simulation.presets.tier1_curvilinear import _huygens_fall_evidence

        return _huygens_fall_evidence
    if key == "GALILEOS_FOLIO_116V_FLIGHTS":
        from simulation.presets.tier1_folio import _flight_evidence

        return _flight_evidence
    if key in ("STOP_SHOT", "GLIDERS_EXCHANGE", "GLIDERS_STICK"):
        from simulation.presets.tier4 import _collision_evidence

        return _collision_evidence(*COLLIDING[key])
    if key == "HUYGENS_AND_WREN":
        from simulation.presets.tier4 import _huygens_evidence

        return _huygens_evidence
    if key == "ROBINS_PENDULUM":
        from simulation.presets.evidence import third_law_evidence

        return third_law_evidence("Ball", "Pendulum block", "Momentum kept in the collision")
    if key == "NEWTONS_PENDULUM_COLLISIONS":
        from simulation.presets.tier4_thought import kept_in_newtons_collisions

        return kept_in_newtons_collisions
    if key == "GODDARD_1926":
        from simulation.presets.tier4_rockets import _goddard_evidence

        return _goddard_evidence
    if key in KEPT_BY_NAME or key in KEPT_TIER6 or key in KEPT_TIER11A or key in KEPT_TIER12:
        import importlib

        module, name = {**KEPT_BY_NAME, **KEPT_TIER6, **KEPT_TIER11A, **KEPT_TIER12}[key]
        return getattr(importlib.import_module(f"simulation.presets.{module}"), name)
    late = _late_preset(key)
    if late is not None:  # decision A12.2: Tiers 15a to 19 keep the preset's own evidence function, read by the key
        return late.evidence
    raise KeyError(
        f"{key}: the program's evidence lines state its evidence, or it has none"
    )


LATE_TIERS = ("15a", "15b", "15c", "15d", "16a", "16b", "16c", "17a", "17b", "17c", "17d", "18a", "18b", "18c", "18d",
              "19")  # decision A12.2: tiers whose presets keep their Python build and evidence (not cut over, M14)
_LATE_PRESETS = {}


def wire_registry(all_presets):
    """Register kept-evidence lookup and index LATE_TIERS presets without importing simulation.presets."""
    from simulation.presets.preset import register_evidence_finder

    _LATE_PRESETS.clear()
    for preset in all_presets:
        if str(preset.tier) in LATE_TIERS:
            _LATE_PRESETS[preset.key] = preset
    register_evidence_finder(found_by)


def _late_preset(key):
    """The Python preset of a tier in LATE_TIERS with this key, or None (decision A12.2)."""
    return _LATE_PRESETS.get(key)


def ground_marks(key):
    """The marks a preset's evidence puts on the ground, [(x in metres, label)], for the view to draw: the folio's
    recorded landing distances for GALILEOS_FOLIO_116V_FLIGHTS; [] for any other preset."""
    if key == "GALILEOS_FOLIO_116V_FLIGHTS":
        from simulation.presets.tier1_folio import ground_marks as folio

        return folio()
    return []
