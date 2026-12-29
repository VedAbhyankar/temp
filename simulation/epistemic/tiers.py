"""The tiers' order, from physics/tiers.py, for the interfaces and the scene language, which read the simulation only.

LABELS is the tier labels in order (0 to 10, 11a to 11d, 12, 13a, 13b, ... 19); `position` is a label's place in it,
`later_of` the later of two, `key` the label a tier is named by. The code lives in physics/tiers.py, the one place.
"""

from physics.tiers import LABELS, NAMES, TIERS, key, later_of, ordered, position, tier_key, tier_order, tier_title

__all__ = ["LABELS", "NAMES", "TIERS", "key", "later_of", "ordered", "position", "tier_key", "tier_order", "tier_title"]
