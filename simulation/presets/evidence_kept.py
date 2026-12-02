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

The functions stand in the modules of their data, and are found here when a program's preset is made, which happens at
the foot of those modules.
"""


def found_by(key):
    """The evidence function kept for the preset `key`; KeyError where the program's lines must state it."""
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
