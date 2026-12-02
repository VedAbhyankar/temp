"""Tier 1's thought experiments: Galileo's ship, put on rails.

Each is built from its program, worlds/tier1/KEY.scene (Tier 1 is cut over: language_spec.md 11.4).
Enforces A5.27. Proof: tier1.md, "Methods and proofs", `tier1_thought.py`, the module."""

from simulation.presets.programs import from_programs

TIER1_THOUGHT_PRESETS = from_programs(
    1,
    (
        "CATCH_ON_A_TRAIN",
        "FIRED_BACKWARDS_FROM_A_TRAIN",
        "ONE_BALL_TWO_TRAINS",
    ),
)
