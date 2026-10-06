"""The assumptions of Tiers 0 to 6 a scene may bend, each registered with its rule.

A bend names our universe's rule and the parameter that bends it; the check that enforces
the assumption, in the scene or the engine, reads the scene's rule on its own line (A0.41).
Tier 7's bends are registered in simulation/contacts.py, beside the contacts they bend. The
contract: docs/UNIVERSES.md.
"""

from engine.tier1_vectors.metric import METRICS
from simulation import universe

# --- Tier 1: the metric of space (A1.3, A5.14) ---------------------------------------------


def _metric(name):
    if name not in METRICS:
        raise ValueError(f"a metric is one of {sorted(METRICS)}, not {name!r}")
    return name


def _metric_rule(name):
    return f"lengths are {METRICS[name].description}"


universe.register_bend(
    "A1.3",
    "The metric of space",
    tier=1,
    ours="lengths are Euclidean: the square root of the sum of the squares, the same in every "
    "direction",
    parameter="the metric",
    kind="choice",
    choices=tuple(METRICS),
    ours_value="euclidean",
    allowed="euclidean, manhattan or chebyshev",
    meaning="Every distance a field or a collision measures is measured by the metric. Off "
    "Euclidean space a length depends on its direction, so turning a scene changes what it "
    "does, and angular momentum or energy is lost (A5.13).",
    checked=_metric,
    rule=_metric_rule,
)
