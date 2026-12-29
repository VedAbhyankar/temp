"""The narrow phase: whether two outlines touch, and where (A7.3, A7.4).

The separating axis test decides whether two convex outlines touch; the face of least
penetration gives the normal; clipping the incident face gives up to two points.
Decisions are made on the values the step reached, and what the ranges leave open is
named. Derivation: docs/notes/tier_notes/tier7.md, "The separating axis test" and "The
contact manifold".

The entry point is `contact`. It returns a Manifold: the unit normal from the first body
toward the second, up to two ContactPoints, and the questions the ranges left open
(TOUCHING, REFERENCE, INCIDENT). Two discs, a polygon and a disc, and two polygons each
have their own routine.
"""

TIER = (7, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import IndeterminateError, Quantity
from physics.rotation.body import perpendicular
from physics.collision.outline import Polygon, Round, least

TOUCHING = "whether the outlines touch"
REFERENCE = "which face the contact pushes on"
INCIDENT = "which edge meets the face"


def length(gap):
    """|gap| as a range holding the length of every vector the components' ranges allow (A7.3).

    The value comes from the nominal components. The nearest end takes each component at the
    end of its range closest to zero, the far end at the end farthest from it. Both are
    rounded outward past the error of math.hypot.
    """
    nominal = gap.nominal().magnitude()
    near = math.hypot(*(max(0.0, c.lower, -c.upper) for c in gap))
    far = math.hypot(*(max(abs(c.lower), abs(c.upper)) for c in gap))
    near = math.nextafter(near, 0.0) * (1.0 - 2.0**-50)  # rounded down past hypot's error
    far = math.nextafter(far, math.inf) * (1.0 + 2.0**-50)  # rounded up past it
    radius = max(nominal.upper - near, far - nominal.lower, nominal.radius)
    return Quantity(nominal.value, nominal.dimension, math.nextafter(radius, math.inf))


class ContactPoint:
    """One point of a contact (A7.4).

    position: the midpoint between the two surfaces
    depth: how far the outlines overlap there, positive where they do
    owner: 0 or 1, the body whose corner or disc's surface point it is; None for two discs
    clipped: whether it was cut from an edge at the reference face's end, so no corner
    feature: what made it, the same a step later for the same point (Tier 8's A8.6):
    ("centres",) for two discs; ("face", i) or ("corner", i) of the polygon a disc meets;
    for two polygons (reference body, reference face, incident face) and the incident
    corner kept, ("corner", k), or the strip's side that cut it, ("cut", "start" or "end")
    """

    __slots__ = ("position", "depth", "owner", "clipped", "feature")

    def __init__(self, position, depth, owner, clipped=False, feature=None):
        """A point of a contact, with the attributes the class describes."""
        self.position, self.depth, self.owner, self.clipped = position, depth, owner, clipped
        self.feature = feature

    def __repr__(self):
        """The position and the depth."""
        return f"ContactPoint({self.position}, depth={self.depth})"


class Manifold:
    """Where two outlines touch (A7.3, A7.4).

    normal: the unit normal from the first body toward the second
    separation: the largest gap along any axis tried, below zero where they overlap
    normal_from: ("face", k), ("centres",) or ("corner", k), k the body it belongs to
    touching: the decision on the values the step reached
    undecided: what the ranges left undecided, in words
    """

    __slots__ = ("normal", "points", "separation", "normal_from", "touching", "undecided")

    def __init__(self, normal, points, separation, normal_from, touching=True, undecided=()):
        """A contact of these points, with the attributes the class describes."""
        self.normal, self.points, self.separation = normal, list(points), separation
        self.normal_from, self.touching = normal_from, touching
        self.undecided = list(undecided)

    def swapped(self):
        """The same contact seen from the other body (A7.3).

        The normal turns round, each point's owner and the body named in `normal_from` swap.
        """
        kind, *which = self.normal_from
        points = [
            ContactPoint(
                p.position, p.depth, None if p.owner is None else 1 - p.owner, p.clipped, p.feature
            )
            for p in self.points
        ]
        normal = None if self.normal is None else -self.normal
        return Manifold(
            normal, points, self.separation, (kind, *(1 - k for k in which)), self.touching,
            self.undecided,
        )  # fmt: skip

    def __repr__(self):
        """The normal and the points."""
        return f"Manifold(normal={self.normal}, points={self.points})"


def contact(first, second, margin=0.0, leave=None):
    """Where two outlines touch, a Manifold; None where they are surely apart (A7.3).

    The outlines are a Round (a disc) or a Polygon (a box), in either order.
    Outlines apart on the values the step reached, whose ranges leave it open, give a
    Manifold with no points and `touching` False. margin, in metres: two outlines apart by
    no more than it still give their points, each gap a negative depth (Tier 8's contact
    that persists, A8.6); zero for Tier 7.
    """
    if isinstance(first, Round) and isinstance(second, Round):
        return _discs(first, second, margin)
    if isinstance(first, Polygon) and isinstance(second, Round):
        return _polygon_disc(first, second, margin, leave)
    if isinstance(first, Round) and isinstance(second, Polygon):
        found = _polygon_disc(second, first, margin, leave)
        return None if found is None else found.swapped()
    return _polygons(first, second, margin)


def _apart(separation, normal_from):
    """None where the separation is surely above zero; else an empty manifold (A7.3).

    separation: the gap along the axis that separates best, from the narrow routine.
    The manifold has touching False and names TOUCHING as the question the ranges left open.
    """
    if separation.lower > 0.0:  # A7.3: surely apart
        return None
    return Manifold(None, [], separation, normal_from, touching=False, undecided=[TOUCHING])


def _undecided_touch(separation):
    """[TOUCHING] where the separation's range reaches above zero, so touching is open (A7.3)."""
    return [TOUCHING] if separation.upper > 0.0 else []


def _discs(a, b, margin=0.0):
    """Two discs touch when their centres are at most r_a + r_b apart; a pair in contact
    the step before, at most r_a + r_b + margin (A8.6).

        n = (c_b - c_a) / |c_b - c_a|

    (A7.3)
    """
    gap = b.centre - a.centre
    distance = length(gap)
    separation = distance - (a.radius + b.radius)
    if separation.value > margin:  # A7.3: apart on the values reached (A8.6: by the margin)
        return _apart(separation, ("centres",))
    if distance.lower <= 0.0:  # A7.3
        raise IndeterminateError(
            "the two discs' centres may coincide: no line between them to push along (A7.3)"
        )
    normal = (1.0 / distance) * gap
    position = 0.5 * (a.centre + a.radius * normal + b.centre - b.radius * normal)
    point = ContactPoint(position, _depth(separation), None, feature=("centres",))
    return Manifold(normal, [point], separation, ("centres",), True, _undecided_touch(separation))


def _polygon_disc(polygon, disc, margin=0.0, leave=None):
    """A polygon (body 0) and a disc (body 1): the face the centre lies farthest beyond
    decides (A7.3); a pair in contact the step before touches across a gap up to the margin
    (A8.6).

        s_i = n_i . (c - v_i)

    The disc touches that face along its normal, or the face's nearer corner along the
    line from the corner to the centre.
    """
    c, r = disc.centre, disc.radius
    beyond = [n.dot(c - v) for v, n in zip(polygon.corners, polygon.normals)]
    i = max(range(len(beyond)), key=lambda k: beyond[k].value)
    s = beyond[i]
    v1, v2, n = polygon.face(i)
    if s.value > r.value + margin:  # A7.3: beyond a face's line by more than the radius (A8.6)
        return _apart(s - r, ("face", 0))
    normal_from, feature = ("face", 0), ("face", i)
    corner = _nearer_corner(v1, v2, c) if s.value >= 0.0 else None  # the centre outside
    if corner is not None:
        gap = c - corner
        distance = length(gap)
        if distance.value > r.value + margin:  # A7.3: the corner farther than the radius (A8.6)
            return _apart(distance - r, ("corner", 0))
        if distance.lower <= 0.0:  # A7.3
            raise IndeterminateError(
                "the disc's centre may lie on the polygon's corner: no line from the "
                "corner to push along (A7.3)"
            )
        if leave is not None and leave(gap, distance, r):  # A8.25: the centre leaves the corner
            return _apart(distance - r, ("corner", 0))
        n, s, normal_from = (1.0 / distance) * gap, distance, ("corner", 0)
        feature = ("corner", i if corner is v1 else (i + 1) % len(polygon.corners))
    separation = s - r
    position = c - (r + 0.5 * separation) * n
    point = ContactPoint(position, _depth(separation), 1, feature=feature)
    return Manifold(n, [point], separation, normal_from, True, _undecided_touch(separation))


def _depth(separation):
    """A point's depth: |s| where the outlines overlap; a gap within the margin, -s, a negative
    depth (A8.6)."""
    return abs(separation) if separation.value <= 0.0 else -separation


def _nearer_corner(v1, v2, c):
    """The face's corner the centre c lies beyond along the face, or None where it lies beside it.

    The face runs from v1 to v2. c lies beyond v1 where (c - v1) . (v2 - v1) <= 0, and
    beyond v2 where (c - v2) . (v1 - v2) <= 0.
    """
    for corner, other in ((v1, v2), (v2, v1)):
        if (c - corner).dot(other - corner).value <= 0.0:
            return corner
    return None


def separations(p, q):
    """For each face of the polygon p, the gap to the polygon q, as a list of s_i.

        s_i = min over q's corners w of n_i . (w - v_i)

    s_i is the signed distance from face i's line of q's deepest corner, the one farthest
    behind it; positive where all of q lies outside the line, which then separates the
    polygons (A7.3).
    """
    return [least(n.dot(w - v) for w in q.corners) for v, n in zip(p.corners, p.normals)]


def _parallel(n, m):
    """Whether the unit normals n and m may point opposite ways along one line (A7.4).

    Two faces lying flat against each other have such normals, and give one contact between them.
    """
    across = n.cross(m)
    return across.lower <= 0.0 <= across.upper and n.dot(m).value < 0.0


def _polygons(a, b, margin=0.0):
    """Two convex polygons: the separating axis test, then the incident face clipped
    to the reference face (A7.3, A7.4).

    The reference face is the one of either polygon with the largest separation, the face
    the contact pushes on. The incident face is the other polygon's face turned most nearly
    against it. The clipped incident corners are the contact points.
    margin: a gap up to this still gives points, as a negative depth (A8.6).
    """
    polygons = (a, b)
    faces = [(s, 0, i) for i, s in enumerate(separations(a, b))]
    faces += [(s, 1, i) for i, s in enumerate(separations(b, a))]
    best = max(faces, key=lambda f: (f[0].value, -f[1]))  # on an exact tie, body 0's face
    separation, owner, i = best
    if separation.value > margin:  # A7.3: a face's line separates them (A8.6: by the margin)
        return _apart(separation, ("face", owner))
    reference, incident = polygons[owner], polygons[1 - owner]
    n = reference.normals[i]
    undecided = [REFERENCE] if _reference_tied(faces, best, polygons) else []
    facing = [n.dot(m) for m in incident.normals]
    k = min(range(len(facing)), key=lambda j: facing[j].value)
    points = _clipped(reference, i, incident, k, 1 - owner, margin)
    for j, f in enumerate(facing):  # A7.4: an incident face tying within the ranges
        if j != k and f.lower <= facing[k].upper:
            if not _same_points(points, _clipped(reference, i, incident, j, 1 - owner, margin)):
                undecided.append(INCIDENT)
                break
    if not points:
        return _apart(separation, ("face", owner))
    normal = n if owner == 0 else -n
    if any(p.depth.lower <= 0.0 for p in points):  # A7.3: a point that may not touch
        undecided.append(TOUCHING)
    return Manifold(normal, points, separation, ("face", owner), True, undecided)


def _reference_tied(faces, best, polygons):
    """Whether another face ties with the reference face within the ranges (A7.4).

    A face of the other body lying flat against the reference gives the same contact.
    """
    separation, owner, i = best
    n = polygons[owner].normals[i]
    for s, other, k in faces:  # A7.4: another face tying within the ranges
        if (other, k) != (owner, i) and s.upper >= separation.lower:
            if other == owner or not _parallel(n, polygons[other].normals[k]):
                return True
    return False


def _clipped(reference, i, incident, k, incident_owner, margin=0.0):
    """The incident face k's points against the reference face i (A7.4).

    Its two corners are clipped to the strip t . v1 <= t . p <= t . v2, t along the
    face. Those beneath the face, n . (p - v1) <= 0, are kept, each moved halfway out
    to the reference surface.
    """
    v1, v2, n = reference.face(i)
    along = perpendicular(n)  # along the face, from v1 toward v2
    e1, e2, _ = incident.face(k)
    corners = len(incident.corners)
    ends = [(e1, ("corner", k % corners)), (e2, ("corner", (k + 1) % corners))]
    ends = _clip(ends, -along, -along.dot(v1), "start")
    ends = _clip(ends, along, along.dot(v2), "end")
    found = []
    for place, made in ends:
        s = n.dot(place - v1)
        if s.value <= margin:  # A7.4: beneath the reference face (A8.6: or within the margin)
            feature = (1 - incident_owner, i, k) + made
            cut = made[0] == "cut"
            depth = abs(s) if s.value <= 0.0 else -s  # a gap within the margin: negative
            found.append(ContactPoint(place - (0.5 * s) * n, depth, incident_owner, cut, feature))
    return found


def _clip(points, side, offset, which):
    """The points of a segment on the inner side of the line side . p = offset
    (box2d-lite's ClipSegmentToLine), each with what made it; a crossing is ("cut", which).

        crossing = p0 + (p1 - p0) d0 / (d0 - d1)

    A segment that may lie along the line adds no crossing.
    """
    distances = [side.dot(place) - offset for place, _ in points]
    kept = [point for point, d in zip(points, distances) if d.value <= 0.0]
    if len(points) == 2:
        (p0, _), (p1, _) = points
        d0, d1 = distances
        if d0.value * d1.value < 0.0:
            gap = d0 - d1
            if gap.lower > 0.0 or gap.upper < 0.0:
                kept.append((p0 + (d0 / gap) * (p1 - p0), ("cut", which)))
    return kept


def _same_points(first, second):
    """Whether two lists of contact points hold the same points, in either order."""
    if len(first) != len(second):
        return False
    remaining = list(second)
    for p in first:
        match = next((q for q in remaining if _agree(p.position, q.position)), None)
        if match is None:
            return False
        remaining.remove(match)
    return True


def _agree(x, y):
    """Whether the ranges of two places overlap on every axis."""
    difference = x - y
    return all(c.lower <= 0.0 <= c.upper for c in difference)
