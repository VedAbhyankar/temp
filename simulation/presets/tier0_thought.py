"""Tier 0's thought experiments: scenes that make the lesson's laws vivid on a line.

Each is built from its program, worlds/tier0/KEY.scene (Tier 0 is cut over: language_spec.md 11.4).
Proof: tier0.md, "Methods and proofs", `tier0_thought.py`, the module."""

from simulation.presets.programs import from_programs

TIER0_THOUGHT_PRESETS = from_programs(
    0,
    (
        "ACHILLES_AND_THE_TORTOISE",
        "CHASE_ON_A_MOVING_DECK",
        "ONE_MEETING_ON_THREE_WORLDS",
    ),
)
