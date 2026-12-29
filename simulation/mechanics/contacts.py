"""Contacts between shapes in a scene: Tier 7's pipeline, run after each step.

The scene's shaped bodies are tried pair by pair. The touching pairs are solved
together, island by island, by the engine's sequential impulses; the result is
applied, each touched body's calculators begin again, and each island is logged with
its checks. Derivation: docs/notes/tier_notes/tier7.md, "The contact step".

The engine's Tier 7 decides and solves on plain bodies. This module holds what a scene adds:
which bodies take part, the scene's restitution and each pair's own, the lag a planet's pull
gives each body, the law checks of each island, and the log. `resolve` is the entry point
the scene calls after each step. The last part registers the bend of A7.6 for the sandbox.
"""

import itertools

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND_SQUARED,
    IndeterminateError,
    between,
    decimal,
)
from mathematics.core.quantity import agrees as quantities_agree
from mathematics.geometry.vector import Vector, agrees
from physics.energy import energy
from physics.momentum import momentum
from physics.momentum.collisions import PAIR
from mathematics.core.units_rotation import RADIAN_PER_SECOND_SQUARED
from physics.collision import broad, narrow, outline, solver
from physics.collision.impulse import (
    ONE_LINE,
    OURS,
    checked_line,
    checked_range,
    checked_restitution,
)
from physics.collision.restitution import SpeedLaw, envelope
from simulation.mechanics import rigidity
from simulation.epistemic import universe

ELASTIC = decimal("1", DIMENSIONLESS)  # the scene's restitution until one is chosen (A7.14)
LAWS = ("momentum", "angular momentum", "energy")  # the laws each island's contact is checked on
HIGHEST = 10.0  # a bent restitution's top: each contact multiplies a closing speed by at most it


class ContactError(ValueError):
    """A contact the step cannot resolve; the scene raises it as a ValidationError."""


class PointRecord:
    """One contact point as logged: its place, the unit normal from body a toward body b,
    its depth, the impulse the solve gave it, and the two bodies' ids. reaction: λ, the
    impulse body a took as a multiple of b's, as the universe has A4.3; PAIR, 1, in ours and
    at a static body."""

    __slots__ = ("position", "normal", "depth", "impulse", "ids", "reaction")

    def __init__(self, position, normal, depth, impulse, ids, reaction=PAIR):
        """A point's record, with the attributes the class describes."""
        self.position, self.normal, self.depth = position, normal, depth
        self.impulse, self.ids, self.reaction = impulse, ids, reaction

    def __repr__(self):
        """The two ids, the place and the impulse."""
        return f"PointRecord({self.ids}, at {self.position}, j = {self.impulse})"


class Contact:
    """One island of bodies in contact, solved at the end of one step (A7.17).

    moving_ids, static_ids: the island's bodies; pairs: (id_a, id_b, e) for each pair
    velocities_before, velocities_after: id -> (v, omega)
    before, after: the moving bodies' momentum, angular momentum and kinetic energy
    expected, kept: law -> whether the contact must keep it, and whether it did
    reaction: λ where the universe bends A4.3 and two moving bodies touch, else None;
    reaction_kept: whether the moving bodies' momentum changed by (1 - λ) Σ j n, as it must
    where no static body pushes (A4.3)
    """

    __slots__ = (
        "time", "moving_ids", "static_ids", "pairs", "points", "proven", "reasons",
        "velocities_before", "velocities_after", "before", "after", "expected", "kept",
        "crossings", "reaction", "reaction_kept",
    )  # fmt: skip

    def __init__(self, time, moving, static_ids, pairs, points, island, before, after,
                 lines=ONE_LINE, reaction=None):  # fmt: skip
        """Log one island at `time`, and check the laws it must keep (A7.17).

        moving: the island's moving bodies, as the scene's objects.
        island: the engine's record of it, with its `proven` and `reasons`.
        before, after: id -> (v, omega), as the solve took and left them.
        lines: the offset s of the pushes' lines where the universe bends A7.5, or None.
        reaction: λ where the universe bends A4.3, None in ours; when bent no law is promised,
        and the momentum's change is checked against (1 - λ) Σ j n.
        Momentum and angular momentum are expected kept where no static body pushes; energy
        where every restitution is exactly 1. "kept" is whether the ranges before and after agree.
        """
        self.time, self.static_ids, self.pairs, self.points = time, static_ids, pairs, points
        self.moving_ids = [obj.id for obj in moving]
        self.proven, self.reasons = island["proven"], list(island["reasons"])
        self.velocities_before, self.velocities_after = before, after
        self.crossings = {}  # A7.21, A9.14: each moving body's rigid limit, set by resolve
        self.before, self.after = _totals(moving, before), _totals(moving, after)
        alone = not static_ids  # A7.17: a static body is outside the system
        elastic = all(e.value == 1.0 and e.radius == 0.0 for _, _, e in pairs)
        one_line = lines is ONE_LINE  # A7.5: two lines apart make a couple, and turn the pair
        self.expected = {
            "momentum": alone, "angular momentum": alone and one_line, "energy": elastic
        }  # fmt: skip
        self.kept = {
            "momentum": agrees(self.before["momentum"], self.after["momentum"]),
            "angular momentum": quantities_agree(
                self.before["angular momentum"], self.after["angular momentum"]
            ),
            "energy": quantities_agree(self.before["energy"], self.after["energy"]),
        }
        self.reaction, self.reaction_kept = reaction, True
        if reaction is not None:  # A4.3 bent: a's impulse λ times b's, so no law is promised
            self.expected = {law: False for law in LAWS}
            if alone:  # A4.3: the momentum changes by (1 - λ) Σ j n, and by nothing else
                made = None
                for point in points:
                    part = point.normal * (point.impulse * (PAIR - point.reaction))
                    made = part if made is None else made + part
                change = self.after["momentum"] - self.before["momentum"]
                self.reaction_kept = agrees(change, made)

    @property
    def object_ids(self):
        """The ids of the island's moving bodies, then its static ones."""
        return tuple(self.moving_ids) + tuple(self.static_ids)

    def __repr__(self):
        """The ids and the time."""
        return f"Contact({self.object_ids}, at {self.time})"


class Contacts:
    """What a scene knows of contacts: its restitution, each pair's own, the pairs surely
    apart at the end of the last step, and the log."""

    def __init__(self):
        """A scene's contact state, begun elastic with no pair's own restitution and no log."""
        self.restitution = ELASTIC
        self.pairs = {}  # frozenset of two ids -> e
        self.apart = set()  # frozensets of two ids, surely apart at the last step's end
        self.log = []

    def restitution_of(self, first_id, second_id):
        """The pair's own restitution, or the scene's (A7.14)."""
        return self.pairs.get(frozenset((first_id, second_id)), self.restitution)  # A7.14

    def set_restitution(self, e, rule=(OURS, "")):
        """The scene's restitution, within the universe's rule, (range, words) (A7.14)."""
        self.restitution = checked_restitution(e, *rule)  # A7.14, by the engine's check (A7.6)

    def set_pair(self, first_id, second_id, e, rule=(OURS, "")):
        """A pair's own restitution, or None to give it the scene's again (A7.14)."""
        key = frozenset((first_id, second_id))
        if e is None:
            self.pairs.pop(key, None)
        else:
            self.pairs[key] = checked_restitution(e, *rule)  # A7.14, by the engine's check (A7.6)

    def all(self):
        """The scene's restitution and every pair's own."""
        return [self.restitution, *self.pairs.values()]

    def forget(self, object_id):
        """A body moved by hand: its pairs are no longer known apart (A7.16)."""
        self.apart = {key for key in self.apart if object_id not in key}  # A7.16

    def removed(self, object_id):
        """A body taken out of the scene: forget it, and drop its pairs' own restitutions."""
        self.forget(object_id)
        self.pairs = {key: e for key, e in self.pairs.items() if object_id not in key}

    def reset(self):
        """Begin again: no pair known apart, no log. The restitutions stay."""
        self.apart, self.log = set(), []


def takes_part(obj):
    """Whether a body meets others by contact: a static body, or a rigid body whose shape
    has an outline (A7.13)."""
    if obj.static:
        return True
    return obj.shape is not None and outline.has_outline(obj.shape)  # A7.13


def resolve(scene, was):
    """The contact step after a scene's step: every island solved, applied and logged.

    The order is: try each pair (broad, then narrow phase), solve the touching ones by
    island, apply the velocities, check each island's laws, and begin each touched body's
    calculators again.
    was: the place each body in a planet's pull had when the step began, for the lag.
    Returns the step's Contact records (A7.15).
    """
    state, candidates = scene.contact_state(), [o for o in scene.objects() if takes_part(o)]
    if len(candidates) < 2:
        state.apart = set()
        return []
    apart, touching = _pairs(candidates, state)
    fresh = [_key(candidates, i, j) in state.apart for i, j, _, _ in touching]  # A7.16
    if not touching:
        state.apart = apart
        return []
    bodies = [obj.particle for obj in candidates]
    rates = [_rates(scene, obj, was) for obj in candidates]
    before = {k: (bodies[k].v, bodies[k].omega) for k, o in enumerate(candidates) if not o.static}
    within, bent = restitution_rule(scene)
    reaction = scene.rule("A4.3")  # A4.3: λ between two moving bodies, as the universe has it
    resolution = solver.resolve(
        bodies, touching, scene.step_size, rates, fresh, within=within, bent=bent,
        line=line_rule(scene), reaction=reaction,
    )  # fmt: skip  # A7.6, A7.5, A4.3: e's range, the pushes' lines and λ, as the universe has them
    resolution.apply(bodies)  # A7.21: each impulse moves the whole body at once, the rigid limit
    records = [
        _record(scene, candidates, island, resolution, before, touching)
        for island in resolution.islands
    ]
    for record in records:
        _checked(record)
        record.crossings = _crossings(scene, record)  # A7.21, A9.14: the limit's declared band
    touched = {candidates[k].id for k in resolution.velocities}
    for k in resolution.velocities:
        _begin_again(scene, candidates[k])
    state.apart = {key for key in apart if not key & touched}  # A7.16: touched, so not apart
    state.log += records
    return records


def _pairs(candidates, state, margin=0.0, kept=frozenset(), scene=None):
    """The pairs surely apart, and the touching ones as the solver takes them.

    Returns (apart, touching): `apart` the set of pair keys, `touching` a list of
    (i, j, Manifold, e). A pair in `kept`, the keys of pairs in contact the step before, is
    found touching across a gap of up to `margin` (Tier 8, A8.6).
    """
    outlines = [_outline(obj) for obj in candidates]
    fixed = [obj.static for obj in candidates]
    near = set(broad.pairs([outline.bounds(o) for o in outlines], fixed))
    apart, touching = set(), []
    for i, j in itertools.combinations(range(len(candidates)), 2):
        if fixed[i] and fixed[j]:
            continue
        key = _key(candidates, i, j)
        manifold = None
        if (i, j) in near:
            leave = _leave_hook(scene, candidates, outlines, i, j)  # A8.25
            manifold = _manifold(candidates[i], candidates[j], outlines[i], outlines[j],
                                 margin if key in kept else 0.0, leave)  # fmt: skip
        if manifold is None:
            apart.add(key)
        elif manifold.touching:
            e = state.restitution_of(candidates[i].id, candidates[j].id)
            touching.append((i, j, manifold, e))
    return apart, touching


def _key(candidates, i, j):
    """The pair's key: the frozenset of its two bodies' ids."""
    return frozenset((candidates[i].id, candidates[j].id))


def _outline(obj):
    """The body's outline where it is now, refused where its ranges cannot place it (A7.19)."""
    try:
        return outline.of(obj.particle)
    except ValueError as reason:  # A7.19: an angle's range wider than the sines can reach
        raise ContactError(
            f"{obj.name}'s ranges have grown too wide to place its outline ({reason}): each "
            "contact solved with no memory of the step before widens them (A7.19)"
        ) from reason


def _leave_hook(scene, candidates, outlines, i, j):
    """The A8.25 hook for a pair of a round body and a polygon, None for any other pair."""
    rounds = [k for k in (i, j) if isinstance(outlines[k], outline.Round)]
    if len(rounds) != 1:
        return None
    return _leaving(scene, candidates[rounds[0]])


def _leaving(scene, disc):
    """The corner test's hook for a round body that may leave a convex corner (A8.25).

    Given the corner's gap from the centre (the centre less the corner), its distance and the
    radius, it answers True only where the ranges decide that its contact could not push,
    v_perp^2 > R (-f . n) with v_perp the velocity across the normal n and f the field's pull
    there, and allow that it moves away, v . n > 0 at its upper bound. The direction is not
    decided: at a table's edge the corner's normal carries about 0.3 rad and v . n spans both
    signs. A ball surely moving into the corner, or one whose push the ranges leave open, keeps
    the contact as before. Only the field's pull counts; a force the scene applies does not.
    """
    def leaves(gap, distance, radius):
        if scene is None:
            return False
        field = scene.field_at(disc.particle.x)
        if field is None:
            return False
        n = (1.0 / distance) * gap
        v = disc.particle.v
        along = v.dot(n)
        if along.upper <= 0.0:  # moving into the corner, or surely not away from it
            return False
        across = max(along.upper, -along.lower)
        perp2 = v.dot(v).lower - across * across
        pull_out = -field.dot(n).lower * radius.upper  # R (-f . n), m^2/s^2, its upper bound
        return perp2 > pull_out

    return leaves


def _manifold(first, second, outline_a, outline_b, margin=0.0, leave=None):
    """The narrow phase's answer for a pair, refused where the ranges leave no normal (A7.19)."""
    try:
        return narrow.contact(outline_a, outline_b, margin, leave)
    except IndeterminateError as reason:  # A7.19: no line to push along
        raise ContactError(f"{first.name} and {second.name}: {reason} (A7.19)") from reason


def _rates(scene, obj, was):
    """The body's acceleration and angular acceleration through the step just taken (A7.20).

    Named forces and a uniform field hold through a step. A planet's pull is widened by
    its variation over every place the step can reach (A5.28).
    """
    if obj.static:
        return Vector.zero(2, METRE_PER_SECOND_SQUARED), 0.0 * RADIAN_PER_SECOND_SQUARED
    if not scene._calculated(obj):  # A7.19: gravitation's pulls have no bound through the step
        raise ContactError(
            f"{obj.name} is pulled by gravitation between bodies, which bounds no acceleration "
            "through the step: a contact needs a closed form to follow it (A7.19)"
        )
    a = scene._acceleration(obj)
    if obj.id in was:  # A7.20: the planet's pull along the step's path
        x0, x1, dt = was[obj.id][0], obj.particle.x, scene.step_size
        span = Vector(*(between(p, q) for p, q in zip(x0, x1))).widened_by(
            a.axis_sizes() * (dt * dt)
        )
        a = a.widened_by(scene.planet_variation(span, x1))  # A7.20
    return a, obj.spins[-1].alpha


def _record(scene, candidates, island, resolution, before, touching):
    """The log's Contact for one island of the resolution (A7.17).

    candidates: the bodies in the order the solver took them. before: index -> (v, omega).
    """
    pairs = set(island["manifolds"])
    moving = [candidates[k] for k in island["bodies"]]
    static_ids = sorted(
        {candidates[k].id for i, j in pairs for k in (i, j) if candidates[k].static}
    )
    restitutions = [
        (candidates[i].id, candidates[j].id, _pair_restitution(e, i, j, resolution))
        for i, j, _, e in touching
        if (i, j) in pairs
    ]
    reaction = scene.rule("A4.3")  # A4.3, as the universe has it
    points = [
        PointRecord(p.position, p.manifold.normal, p.depth, p.impulse,
                    (candidates[p.a].id, candidates[p.b].id),
                    PAIR if candidates[p.a].static or candidates[p.b].static else reaction)
        for p in resolution.points
        if (p.a, p.b) in pairs
    ]  # fmt: skip
    between_moving = any(point.reaction is not PAIR for point in points)
    velocities_before = {candidates[k].id: before[k] for k in island["bodies"]}
    velocities_after = {candidates[k].id: resolution.velocities[k] for k in island["bodies"]}
    return Contact(
        scene.time, moving, static_ids, restitutions, points, island, velocities_before,
        velocities_after, line_rule(scene),
        reaction if scene.universe.is_bent("A4.3") and between_moving else None,
    )  # fmt: skip


def _pair_restitution(e, i, j, resolution):
    """The restitution a pair's island is logged with: e itself, or for a law (A7.23) the
    envelope of the e each of its points was read at."""
    if not isinstance(e, SpeedLaw):
        return e
    read = [point.e for point in resolution.points if (point.a, point.b) == (i, j)]
    return envelope(read) if read else e


def _ends(e):
    """The least and the greatest e a restitution may take: a range's ends, or for a law the
    law at its highest stated speed and 1 (A7.23)."""
    if isinstance(e, SpeedLaw):
        return e.least(), 1.0
    return e.lower, e.upper


def _e_text(e):
    """A restitution in words for a refusal or a warning: its value, or the law."""
    return e.describe() if isinstance(e, SpeedLaw) else f"{e.value:g}"


def _totals(bodies, velocities):
    """The momentum, the angular momentum about the origin and the kinetic energy of the bodies.

        p = sum m v,   L = sum (x cross m v + I omega),   K = sum (m v^2 / 2 + I omega^2 / 2)

    On their places as the step reached them and the velocities given: id -> (v, omega).
    """
    found = {}
    for obj in bodies:
        v, omega = velocities[obj.id]
        inertia, place = obj.particle.inertia, obj.particle.x.nominal()
        p = momentum.of(obj.mass, v)
        spin = place.cross(p) + inertia * omega
        k = energy.kinetic(obj.mass, v) + inertia * omega * omega * 0.5
        for law, part in (("momentum", p), ("angular momentum", spin), ("energy", k)):
            found[law] = part if law not in found else found[law] + part
    return found


def _checked(record):
    """A7.17: a law the contact must keep, and did not, fails the step. Where the universe
    bends A4.3, the moving bodies' momentum must change by (1 - λ) Σ j n (A4.3)."""
    if not record.reaction_kept:  # A4.3: the impulses λ to 1, and nothing else
        raise ContactError(
            f"the contact of {', '.join(record.object_ids)} at t = {record.time} changed the "
            f"momentum by {record.after['momentum'] - record.before['momentum']}; the bent "
            f"rule asks for (1 - λ) Σ j n with λ = {record.reaction.value:g} (A4.3)"
        )
    for law in LAWS:
        if record.expected[law] and not record.kept[law]:  # A7.17
            raise ContactError(
                f"the contact of {', '.join(record.object_ids)} at t = {record.time} did not "
                f"keep the island's {law}: before {record.before[law]}, after "
                f"{record.after[law]} (A7.17)"
            )


def _begin_again(scene, obj):
    """A touched body's calculators begin a new stretch from the velocity and spin set (A7.15).

    Its turning calculator does too, and its watches start over (A4.11).
    """
    scene.begin_after_contact(obj)  # A7.15


def withheld(scene):
    """The laws contacts can break, each with its reason (A7.18).

    Energy where a pair with e < 1 can meet; momentum and angular momentum where a static
    body can push.
    """
    if scene.collision_kind != "contact":
        return {}
    candidates = [o for o in scene.objects() if takes_part(o)]
    if not any(not o.static for o in candidates):
        return {}
    state, found = scene.contact_state(), {}
    for a, b in itertools.combinations(candidates, 2):
        e = state.restitution_of(a.id, b.id)
        if not (a.static and b.static) and _ends(e)[0] < 1.0:  # A7.18: e < 1 loses energy
            found["energy"] = (
                f"{a.name} and {b.name} meet with e = {_e_text(e)}, below 1: each contact loses "
                "kinetic energy"
            )
            break
    floor = next((o for o in candidates if o.static), None)
    if floor is not None:  # A7.18: a static body is outside the system
        found["momentum"] = (
            f"{floor.name} is a static body, outside the system: its pushes change the "
            "system's momentum"
        )
        found["angular momentum"] = (
            f"{floor.name} is a static body, outside the system: its pushes act about the "
            "origin and change the system's angular momentum"
        )
    return found


# --- the bends of Tier 7's assumptions (A0.43, docs/notes/UNIVERSES.md) --------------------------


def restitution_rule(scene):
    """(range, words) of e in the scene's universe (A7.6).

    The range is (lowest, highest) as plain numbers, and the words are what a refusal adds to
    name its bend of A7.6. In our universe: ((0, 1), "").
    """
    lowest, highest = scene.rule("A7.6")
    return (lowest.value, highest.value), scene.universe.named("A7.6")


def _restitution_range(value):
    """A bend of A7.6: (lowest, highest), plain numbers, holding ours, 0 to 1."""
    lowest, highest = value
    for end in (lowest, highest):
        if end.dimension != DIMENSIONLESS:
            raise ValueError(f"a restitution is a plain number, not {end}")
    checked_range((lowest.value, highest.value))  # A7.6: the lowest at least -1
    if lowest.upper > 0.0 or highest.lower < 1.0 or highest.upper > HIGHEST:
        raise ValueError(f"the range runs from -1 to 0 up to 1 to {HIGHEST:g}, not {lowest} to "
                         f"{highest}")  # fmt: skip
    return (lowest, highest)


def _restitution_rule(value):
    """This universe's rule for e, in words."""
    lowest, highest = value
    found = f"e lies within {lowest.value:g} and {highest.value:g}"
    if highest.value > 1.0:
        found += "; above 1 a contact gives the pair more kinetic energy than it met with"
    if lowest.value < 0.0:
        found += "; below 0 the points still close after it"
    return found


def _restitution_withholds(scene, value):
    """Energy, where a pair can meet with e above 1 or below 0 (A7.6 bent)."""
    if scene.collision_kind != "contact":
        return {}
    state = scene.contact_state()
    candidates = [o for o in scene.objects() if takes_part(o)]
    for a, b in itertools.combinations(candidates, 2):
        e = state.restitution_of(a.id, b.id)
        if a.static and b.static:
            continue
        if _ends(e)[1] > 1.0:
            return {"energy": f"{a.name} and {b.name} meet with e = {_e_text(e)}, above 1: each "
                              "contact gives them kinetic energy from nowhere"}  # fmt: skip
        if _ends(e)[0] < 0.0:
            return {"energy": f"{a.name} and {b.name} meet with e = {_e_text(e)}, below 0: the "
                              "points still close after each contact, and it repeats until "
                              "they close no more"}  # fmt: skip
    return {}


def _restitution_admits(scene, value):
    """The scene's restitution and each pair's lie within the new range (A7.6)."""
    lowest, highest = value
    for e in scene.contact_state().all():
        low, high = _ends(e)
        if low < lowest.value or high > highest.value:  # A7.6
            raise ValueError(
                f"the scene holds a restitution of {_e_text(e)}, outside {lowest.value:g} to "
                f"{highest.value:g}: set it within first (A7.6)"
            )


universe.register_bend(
    "A7.6",
    "Restitution's range",
    tier=7,
    ours="e lies within 0, the points staying together, and 1, elastic",
    parameter="the range e may take",
    kind="range",
    ours_value=(decimal("0", DIMENSIONLESS), decimal("1", DIMENSIONLESS)),
    allowed="a lowest within -1 and 0 and a highest within 1 and 10",
    meaning="Above 1 a contact gives back more speed than it met, and a ball bounces higher "
    "each time, with energy from nowhere. Below 0 the points go on closing after the contact, "
    "and it repeats at every step until they close no more.",
    checked=_restitution_range,
    rule=_restitution_rule,
    withholds=_restitution_withholds,
    admits=_restitution_admits,
)


def _crossings(scene, record):
    """What moving each body as one leaves out (A7.21, A9.14, A9.20).

    For a body with a material, the blow's record from simulation.rigidity: its crossing time
    tau, the band Delta v tau within which its points keep to the rigid motion, and whether tau
    is short beside the step. For one with no material, the flag that it is rigid by assumption
    (A7.21): an infinite speed of sound.
    """
    found = {}
    for object_id in record.moving_ids:
        material = scene.material(object_id)
        if material is None:  # A7.21: no speed of sound, so the infinite one is assumed
            found[object_id] = rigidity.RIGID
            continue
        change = record.velocities_after[object_id][0] - record.velocities_before[object_id][0]
        obj = scene.get_object(object_id)
        found[object_id] = rigidity.blow(obj, material, change, scene.step_size)
    return found


def line_rule(scene):
    """The offset s of a's push's line in the scene's universe, b's at -s; None for ours (A7.5)."""
    shift = scene.rule("A7.5")
    return ONE_LINE if shift.value == 0.0 and shift.radius == 0.0 else shift  # A7.5


def _line_rule(shift):
    """This universe's rule for the pushes' lines, in words."""
    if shift.value == 0.0:
        return "the two pushes of a contact act on one line, through the contact point"
    return (
        f"the two pushes of a contact act on parallel lines {2.0 * abs(shift.value):g} m apart, "
        "equal and opposite: momentum is kept and angular momentum is not"
    )


def _line_withholds(scene, shift):
    """Angular momentum, where two moving bodies can meet (A7.5 bent)."""
    if scene.collision_kind != "contact" or shift.value == 0.0:
        return {}
    moving = [o for o in scene.objects() if takes_part(o) and not o.static]
    if len(moving) < 2:
        return {}
    return {
        "angular momentum": f"a contact's pushes act on lines {2.0 * abs(shift.value):g} m "
        "apart: each is a couple, and turns the pair"
    }


def _line_admits(scene, shift):
    """Tier 8's solver keeps one line for both pushes: a scene on it keeps A7.5."""
    if shift.value != 0.0 and scene.solver == "tier 8":  # A7.5: Tier 8's rows read no bend
        raise ValueError("the scene's contacts are solved by Tier 8's solver, whose pushes act "
                         "on one line: choose Tier 7's (A7.5)")  # fmt: skip


universe.register_bend(
    "A7.5",
    "The line of a contact's pushes",
    tier=7,
    ours="the two pushes of a contact act on one line, through the contact point",
    parameter="the offset s of each push's line",
    kind="number",
    unit=METRE,
    ours_value=0.0 * METRE,
    allowed="a length within -0.1 m and 0.1 m",
    meaning="The push on the first body acts on a line moved sideways by s, the push on the "
    "second on a line moved by -s. They stay equal and opposite, so momentum is kept, and the "
    "energy at e = 1; they make a couple of moment 2 s j, so each contact changes the pair's "
    "angular momentum, the third law's strong form broken and its weak form kept.",
    checked=checked_line,
    rule=_line_rule,
    withholds=_line_withholds,
    admits=_line_admits,
)
