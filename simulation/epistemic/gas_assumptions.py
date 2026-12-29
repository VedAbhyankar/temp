"""The simulation's assumptions for Tier 12's gas: how a gas enters the scene, keeps its
clock and is read. Engine and simulation share the tier's numbers; the gas's run below A12.61."""

# Re-exported so that old imports still work; the registries live one per tier in
# simulation/tier_assumptions/ and simulation/epistemic/registry.py discovers them.
from simulation.tier_assumptions.tier12_gas import ASSUMPTIONS as TIER12_GAS_ASSUMPTIONS
