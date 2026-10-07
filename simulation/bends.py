"""The assumptions of Tiers 0 to 6 a scene may bend, each registered with its rule.

A bend names our universe's rule and the parameter that bends it; the check that enforces
the assumption, in the scene or the engine, reads the scene's rule on its own line (A0.43).
Tier 7's bends are registered in simulation/contacts.py, beside the contacts they bend. The
contract: docs/UNIVERSES.md.
"""

from engine.tier1_vectors.metric import METRICS
from engine.tier4_momentum import collisions
from engine.tier5_gravitation import fields
from engine.tier7_collision import outline
from simulation import interactions, universe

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


# --- Tier 2: Newton's third law for pushes between two bodies (A2.19) ----------------------


def _switch(on):
    if not isinstance(on, bool):
        raise ValueError(f"the third law is on (True) or off (False), not {on!r}")
    return on


def _third_law_rule(on):
    if on:
        return "a push between two bodies acts on both, equal and opposite"
    return "a push between two bodies acts on its first body alone, its reaction never made"


def _third_law_withholds(scene, on):
    """Momentum, energy and angular momentum, where pushes set as pairs act (A2.19 bent)."""
    if on:
        return {}
    massive = [o for o in scene.objects() if o.mass is not None]
    lone, paired = interactions.named_forces(scene, massive)
    return {
        law: reason
        for law, (_, reason) in interactions.promises(lone, paired, third_law=False).items()
    }


def _third_law_changed(scene):
    """Each push set as a pair gains or loses its reaction, as the universe has it (A2.19)."""
    scene.remake_reactions()


universe.register_bend(
    "A2.19",
    "Newton's third law for pushes",
    tier=2,
    ours="a push between two bodies acts on both, equal and opposite",
    parameter="the third law",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Off, a push set as a pair acts on its first body alone and its reaction is never "
    "made. The two bodies' total momentum changes by the push's impulse. Collisions, contacts "
    "and gravitation keep their pairs; A4.3 bends a collision's and a contact point's.",
    checked=_switch,
    rule=_third_law_rule,
    withholds=_third_law_withholds,
    changed=_third_law_changed,
)


# --- Tier 4: momentum at a collision (A4.3) -------------------------------------------------


def _reaction_rule(reaction):
    return (
        f"the first body of a colliding pair takes {reaction.value:g} times the impulse it gives "
        "the second: momentum changes at each collision"
    )


def _outlined(obj):
    """Whether a body meets others at Tier 7's contact points: a shape with an outline (A7.13)."""
    return obj.shape is not None and outline.has_outline(obj.shape)


def _reaction_withholds(scene, reaction):
    """Momentum, angular momentum and energy, where two bodies can collide, or two moving
    shapes touch at a contact (A4.3 bent)."""
    if scene.collision_kind not in ("elastic", "stick", "contact"):
        return {}
    if scene.collision_kind == "contact":  # A4.3 at Tier 7's points: two moving shapes
        colliding = [o for o in scene.objects() if not o.static and _outlined(o)]
    else:
        colliding = [o for o in scene.objects() if o.mass is not None and o.radius is not None]
    if len(colliding) < 2:
        return {}
    where = "contact point" if scene.collision_kind == "contact" else "collision"
    found = (
        f"a {where}'s impulses are no pair: the first body takes {reaction.value:g} times "
        "the impulse it gives"
    )
    return {
        "momentum": found,
        "angular momentum": found,
        "energy": found + f", so the energy a {where} gives depends on the frame",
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
    meaning="At a collision, and at a contact point between two moving shapes, the first body "
    "takes λ times the impulse it gives the second. The pair's momentum changes by (1 - λ) "
    "times the second's impulse, and the kinetic energy a collision gives depends on the frame "
    "it is watched from. A static body takes no impulse, so its contacts keep λ = 1.",
    checked=collisions.checked_reaction,
    rule=_reaction_rule,
    withholds=_reaction_withholds,
)


# --- Tier 5: the power of distance in gravitation's law (A5.3) ------------------------------


def _power(value):
    return fields.checked_power(int(value) if isinstance(value, str) else value)


def _power_rule(power):
    if power == fields.INVERSE_SQUARE:
        return "the pull between two bodies is G m1 m2 / r², the inverse square"
    return (
        f"the pull between two bodies is G m1 m2 / r² (1 m / r)^{power - 2}, falling as "
        f"1 / r^{power}: Newton's at 1 m, weaker beyond it and stronger within"
    )


def _power_admits(scene, power):
    """A planet's pull stays the inverse square: a scene standing on one keeps A5.3."""
    if scene.planet is not None and power != fields.INVERSE_SQUARE:  # A5.3
        raise ValueError(f"the scene stands on {scene.planet}, whose pull is the inverse square")


def _power_changed(scene):
    """The scene's gravitation, where it has one, pulls by the universe's power (A5.3)."""
    found = scene._fields.get("gravitation")  # the field object the scene holds
    if found is not None:
        found.power = scene.rule("A5.3")  # A5.3, as the universe has it


universe.register_bend(
    "A5.3",
    "The power of distance in gravitation",
    tier=5,
    ours="the pull between two bodies is G m1 m2 / r², the inverse square",
    parameter="the power n",
    kind="choice",
    choices=("2", "3", "4"),
    ours_value=fields.INVERSE_SQUARE,
    allowed="2, 3 or 4",
    meaning="The pull between two bodies falls as 1 / r^n, equal to Newton's at 1 m. Energy, "
    "momentum and angular momentum are all kept, yet for n of 3 or more no circular orbit is "
    "stable: a body a little too slow spirals into the other, a little too fast spirals away.",
    checked=_power,
    rule=_power_rule,
    admits=_power_admits,
    changed=_power_changed,
)
