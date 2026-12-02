"""The evidence of the presets of a tier cut over that their programs' `evidence` lines cannot state yet (M14).

A program states evidence as `evidence "THEORY": PREDICTION against dataset KEY "label"` (rule S25). Two presets of
Tier 0 set beside their run a figure the lines cannot say, so each keeps a Python function, found by the preset's key
through `found_by`; docs/lab/language_cutover.md lists each with its reason.

PATRIOT_CLOCK (`tier0_history._patriot_evidence`): its rows read the clock register the scene holds
(`Scene.clock_register`), which has no reading in the language, and run over the rows of the GAO's table.
GALILEOS_INCLINED_PLANE (`tier0_worlds._plane_evidence`): its measurements are built at the run, the folio's distances
with the sigmas of two models of the folio's errors (`folio_fit`, `model_sigmas`), and are no records of a dataset,
so no `dataset KEY "label"` names them; the unit the plane implies is a fit over them.

Tier 2 keeps nine (language_spec.md 11.4, M14), each a function of the scene's readings that the lines cannot state
(docs/lab/language_cutover.md lists each with its reason): MARS_CLIMATE_ORBITER (`tier0_history._mco_evidence`: the
prediction is the quotient of two exact unit scales, which no literal states to the same ends), MASSES_FALL_TOGETHER
(`tier2._falling_evidence`: the weights per mass of the bodies read from the run, and the Eotvos ratio of two
datasets' masses), CRATE_ON_THE_MOON (`tier2._moon_evidence`: the Moon's pull from its GM and mean radius, carried
by the free-air gradient), HAMMER_AND_FEATHER (`tier2_thought.equal_falls`: the accelerations of the two bodies at
their weights, a ratio of readings the run's trace does not hold), the three third-law presets
(`evidence.third_law_evidence`: the imbalance of two bodies' changes of motion, a function of the bodies' start and
now, with the law's own figure before any change), ARISTOTLES_WORLD (`evidence.aristotle_power`: a power read from
two moments of the trace by a logarithm of drops) and DIRECTIONAL_INERTIA (`evidence.inertia_anisotropy`: the body's
acceleration at the run's last step).

Presets of a tier cut over that state neither evidence nor a reason for lacking it (`LACKING`) leave the gap counted
as lacking (Preset's docstring, decision 94); their programs hold no `evidence` and no `no_evidence` line.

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
)  # Tier 2's presets with no evidence and no reason for lacking it (the open gap)


def found_by(key):
    """The evidence function kept for the preset `key`, or None for a preset that lacks it (LACKING); KeyError where
    the program's lines must state it."""
    if key in LACKING:
        return None
    if key == "MARS_CLIMATE_ORBITER":
        from simulation.presets.tier0_history import _mco_evidence

        return _mco_evidence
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
    if key == "PATRIOT_CLOCK":
        from simulation.presets.tier0_history import _patriot_evidence

        return _patriot_evidence
    if key == "GALILEOS_INCLINED_PLANE":
        from simulation.presets.tier0_worlds import _plane_evidence

        return _plane_evidence
    raise KeyError(
        f"{key}: the program's evidence lines state its evidence, or it has none"
    )
