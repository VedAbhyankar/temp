"""The simulation's assumptions for Tier 11b's induction in a scene, in the engine's form; their
ids follow the engine's A11.19 to A11.29 (physics/assumptions/tier11b.py)."""

# Re-exported so that old imports still work; the registries live one per tier in
# simulation/tier_assumptions/ and simulation/epistemic/registry.py discovers them.
from simulation.tier_assumptions.tier11b import ASSUMPTIONS as TIER11B_SIMULATION
