"""Tier 7's alternate universes from the collisions catalogue, each through scene.bend.

A universe where a contact's two pushes act on parallel lines apart (A7.5 bent): equal and
opposite, so momentum is kept, and a couple, so angular momentum is not. It is built from its
program, worlds/tier7/PUSHES_ON_TWO_LINES.scene (language_spec.md 11.4); its explainer shows
the same scene as calls of the Scene. The contract: docs/notes/UNIVERSES.md; the derivation:
docs/notes/tier_notes/tier7.md, "Pushes on two lines".
"""

from simulation.presets.programs import from_programs

TIER7_UNIVERSE_PRESETS = from_programs(7, ("PUSHES_ON_TWO_LINES",))
