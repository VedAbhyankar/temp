"""The assumptions of Tiers 0 to 6 a scene may bend, each registered with its rule.

A bend names our universe's rule and the parameter that bends it; the check that enforces
the assumption, in the scene or the engine, reads the scene's rule on its own line (A0.41).
Tier 7's bends are registered in simulation/contacts.py, beside the contacts they bend. The
contract: docs/UNIVERSES.md.
"""

from engine.tier1_vectors.metric import METRICS
from engine.tier4_momentum import collisions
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


# --- Tier 4: momentum at a collision (A4.3) -------------------------------------------------


def _reaction_rule(reaction):
    return (
        f"the first body of a colliding pair takes {reaction.value:g} times the impulse it gives "
        "the second: momentum changes at each collision"
    )


def _reaction_withholds(scene, reaction):
    """Momentum, angular momentum and energy, where two bodies can collide (A4.3 bent)."""
    if scene.collision_kind not in ("elastic", "stick"):
        return {}
    colliding = [o for o in scene.objects() if o.mass is not None and o.radius is not None]
    if len(colliding) < 2:
        return {}
    found = (
        f"a collision's impulses are no pair: the first body takes {reaction.value:g} times "
        "the impulse it gives"
    )
    return {
        "momentum": found,
        "angular momentum": found,
        "energy": found + ", so the energy a collision gives depends on the frame",
    }


universe.register_bend(
    "A4.3",
    "Momentum at a collision",
    tier=4,
    ours="the impulses of a collision are a pair, equal and opposite, so the momentum is kept",
    parameter="the reaction λ",
    kind="number",
    ours_value=collisions.PAIR,
    allowed="a plain number within 0 and 2",
    meaning="At a collision the first body takes λ times the impulse it gives the second. The "
    "pair's momentum changes by (1 - λ) times the second's impulse, and the kinetic energy a "
    "collision gives depends on the frame it is watched from.",
    checked=collisions.checked_reaction,
    rule=_reaction_rule,
    withholds=_reaction_withholds,
)
