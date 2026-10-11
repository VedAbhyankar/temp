"""Interactions between two bodies in a scene, each a pair (A2.18).

A push set as a pair, gravitation's pulls between two members, a collision's impulses and
each contact point's are listed here, and checked after every step: each pair's sum must
hold zero within its ranges. Derivation: docs/tier_notes/tier2.md, "Newton's laws, made
explicit".
"""

from engine.tier0_kinematics_scalar.quantity import IndeterminateError
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics import pairs
from engine.tier4_momentum import collisions
from engine.tier2_dynamics.units import NEWTON


class PairError(ValueError):
    """A pair that does not sum to zero; the scene raises it as a ValidationError."""


class Pairs:
    """The pushes a scene has set as pairs: (first body's id, name) -> second body's id."""

    def __init__(self):
        self.ends = {}

    def register(self, first, second, name):
        """`name` between the bodies `first` and `second` is a pair from now on (A2.18)."""
        if first.id == second.id:
            raise ValueError("a pair of forces acts between two bodies")
        for obj in (first, second):
            partner = self.partner(obj.id, name)
            if partner is not None and partner not in (first.id, second.id):  # A2.18
                raise ValueError(f"{obj.name}'s {name!r} is already a push with another body: "
                                 "one name, one pair (A2.18)")  # fmt: skip
        self.ends.pop((second.id, name), None)
        self.ends[(first.id, name)] = second.id

    def all(self):
        return [(first, second, name) for (first, name), second in self.ends.items()]

    def partner(self, object_id, name):
        """The other body of the pair `name` this body is one end of; None if none."""
        for (first, pair_name), second in self.ends.items():
            if pair_name == name and object_id in (first, second):
                return second if object_id == first else first
        return None

    def removed(self, object_id):
        self.ends = {k: v for k, v in self.ends.items() if object_id not in (k[0], v)}


def reaction_of(scene, action):
    """The second end of a push set as a pair: its reaction, -action, while the third law
    holds (A2.18); none while the law is off, the push acting on its first body alone
    (A2.19)."""
    if action is None or not scene.third_law:  # A2.19: the bent law makes no reaction
        return None
    return pairs.reaction(action)  # A2.18: the other end


def refuse_one_end(scene, object_id, name):
    """A2.18: a force that is one end of a pair is never changed alone."""
    partner = scene.pair_partner(object_id, name)
    if partner is not None:  # A2.18
        first, second = scene.get_object(object_id).name, scene.get_object(partner).name
        raise ValueError(
            f"{name!r} is a push between {first} and {second}, set as a pair: change it with "
            "set_force_pair, so that both ends change together (A2.18)"
        )


def named_forces(scene, bodies):
    """Whether named forces act, now or scheduled, on one body alone (`lone`), and whether
    any is one end of a push set as a pair (`paired`) (A2.18)."""
    ends = {(o, n) for first, second, n in scene.force_pairs() for o in (first, second)}
    engines = scene.rockets()  # A4.13: an engine's thrust is a push between body and exhaust
    named = [(o.id, n) for o in bodies for n in o.forces if not (n == "thrust" and o.id in engines)]
    named += [(c.object_id, c.name) for c in scene.scheduled_changes() if hasattr(c, "name")]
    return any(key not in ends for key in named), any(key in ends for key in named)


def promises(lone, paired, third_law=True):
    """What pushes set as pairs promise, where the environment promised it: {law: (expected,
    reason)} (A2.18, A2.19).

    Their two ends cancel in the total momentum, which they keep. They do work on both
    bodies, and may point off the line between them. With the third law off, a push acts
    on its first body alone, and keeps nothing.
    """
    if not paired or lone:
        return {}
    if not third_law:  # A2.19: one end alone, a force from outside the pair
        alone = "the third law is off: a push between two bodies acts on the first alone, so"
        return {
            "momentum": (False, f"{alone} the two bodies' total momentum changes by its impulse"),
            "energy": (False, f"{alone} it does work on that body"),
            "angular momentum": (False, f"{alone} it can turn the bodies about the origin"),
        }
    return {
        "momentum": (True, "every push between two bodies is a pair, equal and opposite, and so "
                     "is every pull between two members of a field"),
        "energy": (False, "a push between two bodies does work on both"),
        "angular momentum": (False, "a push between two bodies need not lie along the line "
                             "between them, so it can turn them about the origin"),
    }  # fmt: skip


def interactions(scene):
    """A2.18: every interaction between two bodies now, each a pair, as
    {"kind", "ids", "name", "on_first", "on_second"}."""
    return _pushes(scene) + _pulls(scene) + _collisions(scene) + _contacts(scene)


def _pair(kind, ids, name, on_first, on_second):
    return {"kind": kind, "ids": tuple(ids), "name": name, "on_first": on_first,
            "on_second": on_second}  # fmt: skip


def _pushes(scene):
    """Each push set as a pair, both ends as they act now; a missing end pushes with zero."""
    found = []
    for first, second, name in scene.force_pairs():
        ends = [scene.get_object(i).forces.get(name) for i in (first, second)]
        if any(end is not None for end in ends):
            zero = Vector.zero(scene.axes, NEWTON)
            ends = [zero if end is None else end for end in ends]
            found.append(_pair("push", (first, second), name, *ends))
    return found


def _pulls(scene):
    """Gravitation's pull of each member on each other, both ways, at the bodies' nominal
    places, as the World's next step takes them (A5.9); a pull the law leaves undefined is
    left out, flagged elsewhere (A5.17)."""
    if not scene.gravitation:
        return []
    field = scene._fields["gravitation"]
    members = scene.members("gravitation")
    found = []
    for i, first_id in enumerate(members):
        first = scene.get_object(first_id)
        here = first.particle.x.nominal()
        for second_id in members[i + 1 :]:
            second = scene.get_object(second_id)
            there = second.particle.x.nominal()
            try:
                on_first = field.pair_force(first.mass, here, second.mass, there, scene.metric,
                                            second.gm)  # A5.43: G M where given  # fmt: skip
                on_second = field.pair_force(second.mass, there, first.mass, here, scene.metric,
                                             first.gm)  # A5.43: G M where given  # fmt: skip
            except IndeterminateError:  # A5.17
                continue
            found.append(_pair("gravitation", (first_id, second_id), "gravitation", on_first,
                               on_second))  # fmt: skip
    return found


def _collisions(scene):
    """A collision's impulses at this moment, m (v' - v) each (A4.10), with its reaction λ
    where a bend of A4.3 sets one."""
    found = []
    for c in scene.collisions():
        if c.time is scene.time:
            found.append(_pair("collision", c.object_ids, c.kind, *c.impulses))
            if scene.universe.is_bent("A4.3"):  # A4.3 bent: the first's impulse is λ to 1
                found[-1]["reaction"] = c.reaction
            if scene.universe.is_bent("A4.16"):  # A4.16 bent: Descartes's impulses are no pair
                found[-1]["law"] = "descartes"
    return found


def _contacts(scene):
    """Each contact point's impulses at this moment: + on b, its reaction on a (A7.17),
    λ times it between two moving bodies where a bend of A4.3 sets λ."""
    found = []
    for contact in scene.contacts():
        if contact.time is scene.time:
            for point in contact.points:
                on_b = point.normal * point.impulse
                on_a = pairs.reaction(on_b)
                reaction = getattr(point, "reaction", collisions.PAIR)
                bent = reaction is not collisions.PAIR
                if bent:  # A4.3 bent: a takes λ times b's impulse
                    on_a = on_a * point.reaction
                found.append(_pair("contact", point.ids, "a contact point", on_a, on_b))
                if bent:
                    found[-1]["reaction"] = point.reaction
    return found


def check(scene):
    """A2.18: each interaction's pair sums to zero within its ranges, or PairError names it.
    With the third law off a push carries no reaction on its second body (A2.19)."""
    for pair in interactions(scene):
        if pair.get("law") == "descartes":  # A4.16 bent: no pair; the scene checks the quantity of motion
            continue
        if pair["kind"] == "push" and not scene.third_law:  # A2.19: the bent law
            if any(part.value != 0.0 or part.radius != 0.0 for part in pair["on_second"]):
                first, second = (scene.get_object(i).name for i in pair["ids"])
                raise PairError(
                    f"the third law is off, yet the push {pair['name']!r} of {first} acts on "
                    f"{second} with {pair['on_second']}: a push acts on its first body alone "
                    "(A2.19)"
                )
            continue
        reaction = pair.get("reaction")  # A4.3 as the universe has it: λ, or a pair
        on_second = pair["on_second"] if reaction is None else pair["on_second"] * reaction
        if not pairs.balanced(pair["on_first"], on_second):
            first, second = (scene.get_object(i).name for i in pair["ids"])
            left = pairs.imbalance(pair["on_first"], on_second)
            scaled = "" if reaction is None else f" times the reaction {reaction.value:g}"
            raise PairError(  # A2.18: equal and opposite, at one instant
                f"the {pair['kind']} {pair['name']!r} between {first} and {second} is no pair: "
                f"{pair['on_first']} on {first} and {pair['on_second']} on {second}{scaled} "
                f"sum to {left}, which is not zero within its ranges (A2.18)"
            )
