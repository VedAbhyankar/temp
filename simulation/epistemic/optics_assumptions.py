"""The simulation's assumptions for Tier 11d's optical tables, in the engine's form; their ids
follow the engine's, from A11.77 (physics/assumptions/tier11d.py)."""

# Re-exported so that old imports still work; the registries live one per tier in
# simulation/tier_assumptions/ and simulation/epistemic/registry.py discovers them.
from simulation.tier_assumptions.tier11d import ASSUMPTIONS as TIER11D_SCENE_ASSUMPTIONS
