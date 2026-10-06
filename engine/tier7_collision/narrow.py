"""The narrow phase: whether two outlines touch, and where (A7.3, A7.4).

The separating axis theorem: two convex shapes are apart exactly when some
line separates them, and for two convex polygons it is enough to try the lines
along each face's normal. Along the normal n of a face of P, through its corner
v, the corners w of Q lie at signed distances n . (w - v); the least of them is
how far Q's deepest corner lies beyond the face, the separation along that
axis. If any face of either polygon gives a separation above zero, that face's
line separates them. Otherwise they overlap, and the face of least penetration,
the largest separation, is the reference face: the contact pushes along its
normal (Gregorius, "The Separating Axis Test"; Catto, box2d-lite's Collide).

The points where they touch come from the other polygon's incident face, the one
whose normal is most nearly opposite the reference normal: its two corners are
clipped to the strip between the reference face's two side lines, and those that
lie beneath the reference face are the contact points, at most two, each with
its depth (Catto, box2d-lite; Sutherland and Hodgman's clipping). Each is placed
halfway between the two surfaces; an impulse along n has the same turning effect
wherever along n it is applied, r x n being unchanged when r moves along n.

A disc is the limit of a polygon of infinitely many faces. Two discs touch when
the distance between their centres is at most the sum of their radii, and push
along the line of centres. A disc and a polygon: the face whose line the disc's
centre lies farthest beyond decides, and the disc touches the face, along its
normal, or the face's nearer corner, along the line from that corner to the
centre (Catto, Box2D's b2CollidePolygonAndCircle).

Every distance is worked in the engine's arithmetic. Whether two outlines touch
is decided on the values the step reached, as an event is noticed (A0.27,
A4.4); where the ranges leave it undecided, the manifold says so in words. So
too where two faces that are not parallel tie for the reference within their
ranges, or two incident faces would give different points (A7.3, A7.4).
"""

from engine.tier0_kinematics_scalar.quantity import IndeterminateError
from engine.tier6_rotation.body import perpendicular
from engine.tier7_collision.outline import Polygon, Round, least

TOUCHING = "whether the outlines touch"
REFERENCE = "which face the contact pushes on"
INCIDENT = "which edge meets the face"


class ContactPoint:
    """One point of a contact: its position, the midpoint between the two
    surfaces; its depth, how far the outlines overlap there (positive where they
    do); its owner, 0 or 1, the body whose corner or disc's surface point it is,
    or None for two discs, whose line of centres places it; and whether it was
    clipped, cut from an edge at the end of the reference face, so no corner
    (A7.4)."""

    __slots__ = ("position", "depth", "owner", "clipped")

    def __init__(self, position, depth, owner, clipped=False):
        self.position, self.depth, self.owner, self.clipped = position, depth, owner, clipped

    def __repr__(self):
        return f"ContactPoint({self.position}, depth={self.depth})"


class Manifold:
    """Where two outlines touch (A7.4): `normal`, the unit normal from the first
    body toward the second; `points`, one or two; `separation`, the largest gap
    along any axis tried, below zero where they overlap; `normal_from`, where the
    normal comes from: ("face", k), a face of body k; ("centres",), the line
    between two discs' centres; ("corner", k), the line from a corner of body k to
    a disc's centre; `touching`, the decision on the values the step reached; and
    `undecided`, what the ranges left undecided, in words (A7.3)."""

    __slots__ = ("normal", "points", "separation", "normal_from", "touching", "undecided")

    def __init__(self, normal, points, separation, normal_from, touching=True, undecided=()):
        self.normal, self.points, self.separation = normal, list(points), separation
        self.normal_from, self.touching = normal_from, touching
        self.undecided = list(undecided)

    def swapped(self):
        """The same contact seen from the other body: the normal turned round, and
        body 0 and body 1 exchanged."""
        kind, *which = self.normal_from
        points = [
            ContactPoint(p.position, p.depth, None if p.owner is None else 1 - p.owner, p.clipped)
            for p in self.points
        ]
        normal = None if self.normal is None else -self.normal
        return Manifold(
            normal, points, self.separation, (kind, *(1 - k for k in which)), self.touching,
            self.undecided,
        )  # fmt: skip

    def __repr__(self):
        return f"Manifold(normal={self.normal}, points={self.points})"


def contact(first, second):
    """Where two outlines touch (A7.3): a Manifold whose `touching` is True; for
    outlines apart on the values the step reached whose ranges leave it
    undecided, a Manifold with no points and `touching` False; None for outlines
    surely apart."""
    if isinstance(first, Round) and isinstance(second, Round):
        return _discs(first, second)
    if isinstance(first, Polygon) and isinstance(second, Round):
        return _polygon_disc(first, second)
    if isinstance(first, Round) and isinstance(second, Polygon):
        found = _polygon_disc(second, first)
        return None if found is None else found.swapped()
    return _polygons(first, second)


def _apart(separation, normal_from):
    """None where the outlines are surely apart; a manifold of no points, flagged,
    where they are apart on the values reached and the range leaves it open (A7.3)."""
    if separation.lower > 0.0:  # A7.3: surely apart
        return None
    return Manifold(None, [], separation, normal_from, touching=False, undecided=[TOUCHING])


def _undecided_touch(separation):
    """A7.3: the contact is found on the values reached; its range may still
    reach above zero, where the outlines would be apart."""
    return [TOUCHING] if separation.upper > 0.0 else []


def _discs(a, b):
    """Two discs: their centres at most r_a + r_b apart; the normal along the line
    of centres, n = (c_b - c_a) / |c_b - c_a| (A7.3)."""
    gap = b.centre - a.centre
    distance = gap.magnitude()
    separation = distance - (a.radius + b.radius)
    if separation.value > 0.0:  # A7.3: apart on the values reached
        return _apart(separation, ("centres",))
    if distance.lower <= 0.0:  # A7.3
        raise IndeterminateError(
            "the two discs' centres may coincide: no line between them to push along (A7.3)"
        )
    normal = (1.0 / distance) * gap
    position = 0.5 * (a.centre + a.radius * normal + b.centre - b.radius * normal)
    point = ContactPoint(position, abs(separation), None)
    return Manifold(normal, [point], separation, ("centres",), True, _undecided_touch(separation))


def _polygon_disc(polygon, disc):
    """A polygon (body 0) and a disc (body 1): the face whose line the centre lies
    farthest beyond, s_i = n_i . (c - v_i), decides. Beyond it by more than the
    radius, they are apart. With the centre inside, the disc is pushed out along
    that face's normal; outside, it touches the face along its normal, or the
    nearer corner along the line from the corner to the centre (A7.3)."""
    c, r = disc.centre, disc.radius
    beyond = [n.dot(c - v) for v, n in zip(polygon.corners, polygon.normals)]
    i = max(range(len(beyond)), key=lambda k: beyond[k].value)
    s = beyond[i]
    v1, v2, n = polygon.face(i)
    if s.value > r.value:  # A7.3: beyond a face's line by more than the radius
        return _apart(s - r, ("face", 0))
    normal_from = ("face", 0)
    if s.value >= 0.0:  # the centre outside the polygon: the face, or one of its corners
        for corner, other in ((v1, v2), (v2, v1)):
            if (c - corner).dot(other - corner).value <= 0.0:
                gap = c - corner
                distance = gap.magnitude()
                if distance.value > r.value:  # A7.3: the corner farther than the radius
                    return _apart(distance - r, ("corner", 0))
                if distance.lower <= 0.0:  # A7.3
                    raise IndeterminateError(
                        "the disc's centre may lie on the polygon's corner: no line from the "
                        "corner to push along (A7.3)"
                    )
                n, s, normal_from = (1.0 / distance) * gap, distance, ("corner", 0)
                break
    separation = s - r
    position = c - (r + 0.5 * separation) * n
    point = ContactPoint(position, abs(separation), 1)
    return Manifold(n, [point], separation, normal_from, True, _undecided_touch(separation))


def separations(p, q):
    """For each face of polygon p, how far q's deepest corner lies beyond it:
    the least over q's corners w of n_i . (w - v_i) (A7.3)."""
    return [least(n.dot(w - v) for w in q.corners) for v, n in zip(p.corners, p.normals)]


def _parallel(n, m):
    """Whether two unit normals point surely opposite ways along one line: their
    cross product's range holds zero and their dot product is below zero."""
    across = n.cross(m)
    return across.lower <= 0.0 <= across.upper and n.dot(m).value < 0.0


def _polygons(a, b):
    """Two convex polygons by the separating axis test, the contact points by
    clipping the incident face to the reference face (A7.3, A7.4)."""
    polygons = (a, b)
    faces = [(s, 0, i) for i, s in enumerate(separations(a, b))]
    faces += [(s, 1, i) for i, s in enumerate(separations(b, a))]
    best = max(faces, key=lambda f: (f[0].value, -f[1]))  # on an exact tie, body 0's face
    separation, owner, i = best
    if separation.value > 0.0:  # A7.3: a face's line separates them
        return _apart(separation, ("face", owner))
    undecided = []
    reference, incident = polygons[owner], polygons[1 - owner]
    n = reference.normals[i]
    for s, other, k in faces:  # A7.4: another face tying within the ranges
        if (other, k) != (owner, i) and s.upper >= separation.lower:
            # a face of the other body lying flat against this one gives the same contact
            if other == owner or not _parallel(n, polygons[other].normals[k]):
                undecided.append(REFERENCE)
                break
    facing = [n.dot(m) for m in incident.normals]
    k = min(range(len(facing)), key=lambda j: facing[j].value)
    points = _clipped(reference, i, incident, k, 1 - owner)
    for j, f in enumerate(facing):  # A7.4: an incident face tying within the ranges
        if j != k and f.lower <= facing[k].upper:
            if not _same_points(points, _clipped(reference, i, incident, j, 1 - owner)):
                undecided.append(INCIDENT)
                break
    if not points:
        return _apart(separation, ("face", owner))
    normal = n if owner == 0 else -n
    if any(p.depth.lower <= 0.0 for p in points):  # A7.3: a point that may not touch
        undecided.append(TOUCHING)
    return Manifold(normal, points, separation, ("face", owner), True, undecided)


def _clipped(reference, i, incident, k, incident_owner):
    """The contact points of the incident polygon's face k against the reference
    polygon's face i: the face's two corners clipped to the strip between the
    reference face's side lines, t . v1 <= t . p <= t . v2 with t along the face,
    and of those, the points beneath the face, n . (p - v1) <= 0, each moved
    halfway out to the reference surface (A7.4)."""
    v1, v2, n = reference.face(i)
    along = perpendicular(n)  # along the face, from v1 toward v2
    e1, e2, _ = incident.face(k)
    ends = _clip([(e1, False), (e2, False)], -along, -along.dot(v1))
    ends = _clip(ends, along, along.dot(v2))
    found = []
    for place, cut in ends:
        s = n.dot(place - v1)
        if s.value <= 0.0:  # A7.4: beneath the reference face
            found.append(ContactPoint(place - (0.5 * s) * n, abs(s), incident_owner, cut))
    return found


def _clip(points, side, offset):
    """The points of a segment on the inner side of the line side . p = offset,
    side . p - offset <= 0; where the segment crosses the line, the crossing,
    p0 + (p1 - p0) d0 / (d0 - d1), is kept as a clipped point (box2d-lite's
    ClipSegmentToLine). A crossing whose two distances may be equal within their
    ranges is a segment lying along the line, and adds nothing."""
    distances = [side.dot(place) - offset for place, _ in points]
    kept = [point for point, d in zip(points, distances) if d.value <= 0.0]
    if len(points) == 2:
        (p0, _), (p1, _) = points
        d0, d1 = distances
        if d0.value * d1.value < 0.0:
            gap = d0 - d1
            if gap.lower > 0.0 or gap.upper < 0.0:
                kept.append((p0 + (d0 / gap) * (p1 - p0), True))
    return kept


def _same_points(first, second):
    """Whether two lists of contact points hold the same points, within their
    ranges, in either order."""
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
    difference = x - y
    return all(c.lower <= 0.0 <= c.upper for c in difference)
