"""The simulation's assumptions for Tier 12's statistical systems: lattices, chains, rings,
grids and grains held by the Scene beside its bodies. In the engine's form; their ids follow
the engine's, from A12.66 (engine/tier12_thermodynamics/statistical_assumptions.py)."""

# Re-exported so that old imports still work; the registries live one per tier in
# simulation/tier_assumptions/ and simulation/registry.py discovers them.
from simulation.tier_assumptions.tier12 import ASSUMPTIONS as TIER12_STATISTICAL_ASSUMPTIONS
