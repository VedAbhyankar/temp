"""The simulation's assumptions for Tier 8: how joints, surfaces and the solver enter the scene
and are read. Engine and simulation share the tier's numbers: the engine's run A8.1 to A8.14
(engine/tier8_constraints/assumptions.py)."""

# Re-exported so that old imports still work; the registries live one per tier in
# simulation/tier_assumptions/ and simulation/registry.py discovers them.
from simulation.tier_assumptions.tier8 import ASSUMPTIONS as TIER8_ASSUMPTIONS
