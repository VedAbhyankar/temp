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

Presets of a tier cut over that state neither evidence nor a reason for lacking it (`LACKING`) leave the gap counted
as lacking (Preset's docstring, decision 94); their programs hold no `evidence` and no `no_evidence` line.

Tier 7 keeps four (BALL_BOUNCES_BACK, BALL_BOUNCES_LOWER, BALL_BOUNCES_ON_THE_MOON, BLOCK_ON_A_FRICTIONLESS_SLOPE:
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
        "GLANCING_HIT_WITHOUT_THE_THIRD_LAW", "BALL_BOUNCES_HIGHER", "CRADLE_THAT_GAINS",
    }
)  # the presets of Tiers 2, 3, 6 and 7 with no evidence and no reason for lacking it (the open gap)


def found_by(key):
    """The evidence function kept for the preset `key`, or None for a preset that lacks it (LACKING); KeyError where
    the program's lines must state it."""
    if key in LACKING:
        return None
    if key in ("BALL_BOUNCES_BACK", "BALL_BOUNCES_LOWER", "BALL_BOUNCES_ON_THE_MOON", "BLOCK_ON_A_FRICTIONLESS_SLOPE"):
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
    raise KeyError(
        f"{key}: the program's evidence lines state its evidence, or it has none"
    )
