"""The evidence of the presets of a tier cut over that their programs' `evidence` lines cannot state yet (M14).

A program states evidence as `evidence "THEORY": PREDICTION against dataset KEY "label"` (rule S25). Two presets of
Tier 0 set beside their run a figure the lines cannot say, so each keeps a Python function, found by the preset's key
through `found_by`; docs/lab/language_cutover.md lists each with its reason.

PATRIOT_CLOCK (`tier0_history._patriot_evidence`): its rows read the clock register the scene holds
(`Scene.clock_register`), which has no reading in the language, and run over the rows of the GAO's table.
GALILEOS_INCLINED_PLANE (`tier0_worlds._plane_evidence`): its measurements are built at the run, the folio's distances
with the sigmas of two models of the folio's errors (`folio_fit`, `model_sigmas`), and are no records of a dataset,
so no `dataset KEY "label"` names them; the unit the plane implies is a fit over them.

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
    raise KeyError(
        f"{key}: the program's evidence lines state its evidence, or it has none"
    )
