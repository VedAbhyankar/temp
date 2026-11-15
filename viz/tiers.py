"""The tiers by name, in order, read from the simulation, which reads physics/tiers.py: one place for the order, so
that "13a" comes before "13b" and "11a" before "12" in every reader."""

from simulation.tiers import NAMES, TIERS, ordered, tier_key, tier_order, tier_title

__all__ = ["NAMES", "TIERS", "ordered", "tier_key", "tier_order", "tier_title"]
