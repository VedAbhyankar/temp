"""Readings for the spacetime views (docs/plans/spacetime_views.md, item 103): the boost along any direction, the
separation kind of pairs of events, the past light cone of an event, the projections and the distances from an event,
as plain data with ranges. The views only draw what these return (CLAUDE.md, rule 1).

Each event is a Tier 13b FourVector and each boost a Tier 13b Boost (lorentz.Boost.four_vector, the named Lorentz
transformation); the past cone is Tier 11c's retarded_time, the same solve as its Liénard–Wiechert field (A11.43).
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, METRE_PER_SECOND, SECOND, Quantity, sqrt
from engine.tier1_vectors.vector import Vector
from engine.tier11c_fields_that_move import retarded
from engine.tier13b_relativity import lorentz, spacetime


def unit(direction):
    """The unit vector along `direction` (a Vector of quantities with a nonzero length), dimensionless."""
    values = [q.value for q in direction.components]
    length = math.sqrt(sum(v * v for v in values))
    if not length > 0.0:
        raise ValueError(f"a boost needs a direction, not {direction}")
    return Vector(*[Quantity(v / length, DIMENSIONLESS) for v in values])


def boost_along(direction, speed, c=spacetime.C):
    """The Lorentz boost to the frame moving at `speed` (a Quantity, m/s) along `direction` (A13.4)."""
    return lorentz.Boost(unit(direction) * speed, c=c)


def event_of(time, place, time_radius=0.0, radii=None, c=spacetime.C):
    """The FourVector of an event at `time` (s) and `place` (a sequence of floats, m), with the ranges given by
    `time_radius` and `radii` (one per coordinate; zero if not given)."""
    radii = radii or [0.0] * len(place)
    t = Quantity(time, SECOND, time_radius)
    x = Vector(*[Quantity(p, METRE, r) for p, r in zip(place, radii)])
    return spacetime.event(t, x, c=c)


def boosted_events(scene, velocity, c=spacetime.C):
    """Every body's world line, each event boosted by the frame `velocity` (a Vector of m/s), as plain data:
    {name: [{"ct": (value, radius), "x": [(value, radius), ...]}, ...]}."""
    boost = lorentz.Boost(velocity, c=c)
    lines = {}
    for obj in scene.objects():
        trace = scene.trace(obj.id)
        points = []
        for k, t in enumerate(trace.time):
            place = [trace.column("x", i)[k] for i in range(trace.axes)]
            radii = [trace.radii("x", i)[k] for i in range(trace.axes)]
            e = event_of(t, place, trace.time_radius[k], radii, c)
            f = boost.four_vector(e)
            points.append({"ct": (f.time_part.value, f.time_part.radius),
                           "x": [(q.value, q.radius) for q in f.space_part.components]})
        lines[obj.name] = points
    return lines


def separation_kinds(events, lightlike=False):
    """The kind of the separation of every pair of events, as a square table: "timelike", "spacelike", "lightlike" or
    "undecided", each decided on its interval's range (A13.3). A range holding zero is undecided unless the scene states
    the pair joined by a flash (lightlike=True, A13.1)."""
    return [[spacetime.separation_kind(a, b, lightlike) for b in events] for a in events]


class WorldLine:
    """A body's sampled world line as a Tier 11c path: position(t), velocity(t) and acceleration(t) in metres and m/s,
    each a 3-tuple of floats, read by linear interpolation between the trace's samples. The interpolation's error is
    the sample spacing's, and is not in the ranges (docs/plans/spacetime_views.md, section 3)."""

    def __init__(self, scene, object_id):
        trace = scene.trace(object_id)
        self.times = list(trace.time)
        self.places = [self._three([trace.column("x", i)[k] for i in range(trace.axes)])
                       for k in range(len(self.times))]  # fmt: skip
        self.velocities = [self._three([trace.column("v", i)[k] for i in range(trace.axes)])
                           for k in range(len(self.times))]  # fmt: skip
        self.fastest = max(math.sqrt(sum(v * v for v in vel)) for vel in self.velocities) * (1.0 + 2.0**-50)
        self.place_radius = max(sum(trace.radii("x", i)[k] for i in range(trace.axes))
                                for k in range(len(self.times)))  # the largest L1 range of a sampled place, m

    @staticmethod
    def _three(values):
        return tuple(values) + (0.0,) * (3 - len(values))

    def check(self, speed):
        if not self.fastest < speed:  # A11.43: the retarded time is unique below c
            raise ValueError(f"a body as fast as {self.fastest} m/s is not slower than light ({speed} m/s)")

    def _index(self, t):
        if not self.times[0] <= t <= self.times[-1]:
            raise ValueError(f"the world line is sampled from {self.times[0]} s to {self.times[-1]} s, not {t} s")
        k = 0
        while k + 2 < len(self.times) and self.times[k + 1] < t:
            k += 1
        return k

    def _interpolate(self, table, t):
        k = self._index(t)
        t0, t1 = self.times[k], self.times[k + 1]
        w = (t - t0) / (t1 - t0)
        return tuple(a + w * (b - a) for a, b in zip(table[k], table[k + 1]))

    def position(self, t):
        return self._interpolate(self.places, t)

    def velocity(self, t):
        return self._interpolate(self.velocities, t)

    def acceleration(self, t):
        return (0.0, 0.0, 0.0)


def past_cone_of(scene, observer, object_id):
    """Where a body's world line meets the past light cone of the observer event (a FourVector): the retarded event on
    the line, from Tier 11c's retarded_time (the same bisection and bracket as its Liénard–Wiechert field, A11.43), as a
    FourVector with its range."""
    c = float(spacetime.C.value)
    line = WorldLine(scene, object_id)
    t_obs = observer.time_part.value / c
    x_obs = WorldLine._three([q.value for q in observer.space_part.components])
    tr = retarded.retarded_time(line, x_obs, t_obs, c)
    place = line.position(tr.value)
    count = len(observer.space_part.components)
    observer_place = sum(q.radius for q in observer.space_part.components)
    # the observer's ct range is already in metres, as are its place and the body's place ranges: g moves by their sum
    widened = (observer.time_part.radius + observer_place + line.place_radius) / (c - line.fastest)
    return event_of(tr.value, list(place[:count]), tr.radius + widened, None, spacetime.C)


def _sum_squares(vector):
    """The sum of the squares of a Vector's components, as a quantity (its first square starts the sum, so the
    dimensions are the components' own)."""
    parts = [q * q for q in vector.components]
    total = parts[0]
    for part in parts[1:]:
        total = total + part
    return total


def distances_from(scene, event, object_id):
    """The distance of a body's world line from an event: for each sample, Δt = t − t_e and r = |x − x_e| as quantities
    with their ranges, and the cone margin r − c|Δt| (zero on the light cone, negative inside), as plain data."""
    trace = scene.trace(object_id)
    c = spacetime.C
    rows = []
    for k, t in enumerate(trace.time):
        place = [trace.column("x", i)[k] for i in range(trace.axes)]
        radii = [trace.radii("x", i)[k] for i in range(trace.axes)]
        dt = Quantity(t, SECOND, trace.time_radius[k]) - event.time_part / c
        here = Vector(*[Quantity(p, METRE, r) for p, r in zip(place, radii)])
        gap = here - event.space_part
        r = sqrt(_sum_squares(gap))
        margin = r - c * abs(dt)
        rows.append({"dt": (dt.value, dt.radius), "r": (r.value, r.radius),
                     "margin": (margin.value, margin.radius)})  # fmt: skip
    return rows


def projections(scene, velocity=None, c=spacetime.C):
    """Each body's world line projected on ct–x (and ct–y, ct–z in more axes), as plain data: the time part and one
    place coordinate, each with its range, in the frame `velocity` (a Vector of m/s), or the scene's own when None."""
    if velocity is None:
        velocity = Vector(*[Quantity(0.0, METRE_PER_SECOND) for _ in range(scene.axes)])
    lines = boosted_events(scene, velocity, c)
    names = ("x", "y", "z")[: scene.axes]
    return {name: {f"ct-{names[i]}": [(p["ct"], p["x"][i]) for p in points] for i in range(len(names))}
            for name, points in lines.items()}  # fmt: skip


def boost_plane(scene, direction, speed, c=spacetime.C):
    """The boost plane: each body's events, boosted along `direction` at `speed`, as (ct', place along the direction)
    pairs with their ranges. The places across the direction are unchanged by a pure boost along it, so this plane
    holds the whole transformation (docs/plans/spacetime_views.md, section 2)."""
    boost = boost_along(direction, speed, c)
    n = unit(direction)
    lines = {}
    for obj in scene.objects():
        trace = scene.trace(obj.id)
        points = []
        for k, t in enumerate(trace.time):
            place = [trace.column("x", i)[k] for i in range(trace.axes)]
            radii = [trace.radii("x", i)[k] for i in range(trace.axes)]
            f = boost.four_vector(event_of(t, place, trace.time_radius[k], radii, c))
            along = _dot(n, f.space_part)
            points.append((_range(f.time_part), _range(along)))
        lines[obj.name] = points
    return lines


def distance_plane(scene, event, object_id, c=spacetime.C):
    """The plane of ct against the distance from a chosen event: the body's points (c·Δt, r) with their ranges, and the
    event's cone as its two lines r = ±c·Δt. A point on the cone is exactly r = c·Δt (the future cone) or r = −c·Δt
    (the past cone), so the cone is the two lines of this plane."""
    rows = distances_from(scene, event, object_id)
    trace = scene.trace(object_id)
    points = []
    for row, t in zip(rows, trace.time):
        points.append(((c.value * row["dt"][0], c.value * row["dt"][1]), row["r"]))
    grid = [p[0][0] for p in points]
    cone = {"future": [(s, s) for s in grid], "past": [(s, -s) for s in grid]}
    return {"points": points, "cone": cone}


def _dot(a, b):
    """The dot product of two Vectors of the same length, as one quantity (the first product starts the sum)."""
    parts = [x * y for x, y in zip(a.components, b.components)]
    total = parts[0]
    for part in parts[1:]:
        total = total + part
    return total


def _range(q):
    return (q.value, q.radius)


OVERLAYS = ("cone", "axes", "simultaneity", "pairs")


def diagram(scene, velocity, observer=None, c=spacetime.C, shown=OVERLAYS):
    """What the 1+1 spacetime view draws, as plain data with ranges, in the frame `velocity` (a Vector of m/s along x).
    `shown` names the overlays to read (OVERLAYS, all by default): an overlay left out is None or empty.

    lines: each body's world line as (ct, x) points with their ranges, its colour, its clock's readings and its flash;
    events: each named event as (ct, x) with ranges, the boxes of the view;
    cone: with an observer (the name of a named event), the two lines of its light cone, ct - ct_e = ±(x - x_e);
    axes: the boosted frame's ct′ and x′ axes, x′ = 0 and ct′ = 0, and, through the observer, its line of simultaneity,
          ct′ = ct′_e (A13.21: the boosted frame's t′ is constant along it), with the observer as the boosted frame sees it;
    pairs: the separation kind of the observer and each named event (A13.3), decided on the range.
    The axes' and lines' extent is the largest coordinate drawn, in metres."""
    rel = scene._relativity
    if velocity is None:  # the scene's own frame, as the frame reading gives it at rest
        velocity = Vector(*[Quantity(0.0, METRE_PER_SECOND) for _ in range(scene.axes)])
    boost = lorentz.Boost(velocity, c=c)
    beta = (boost.velocity.components[0] / c).value  # β along x, a float for the drawn lines
    lines = []
    for name, points in boosted_events(scene, velocity, c).items():
        obj = next(o for o in scene.objects() if o.name == name)
        times, taus = scene.clock(obj.id)
        lines.append({"name": name, "color": obj.color, "flash": obj.id in rel.flashes,
                      "points": [(p["ct"], p["x"][0]) for p in points],
                      "clock": list(zip(times, taus))})  # fmt: skip
    events = []
    for name, (t_seen, place_seen) in scene.events(velocity).items():
        events.append({"name": name, "ct": _range(t_seen * c), "x": _range(place_seen.components[0])})
    named = {name: spacetime.event(t, place, c) for name, (t, place) in rel.events.items()}
    extent = [abs(p[0][0]) for line in lines for p in line["points"]]
    extent += [abs(p[1][0]) for line in lines for p in line["points"]]
    extent += [abs(e["ct"][0]) for e in events] + [abs(e["x"][0]) for e in events]
    span = max(extent) if extent else 1.0
    grid = _grid(span)
    # every drawn quantity is in the frame the view draws, the boosted one: its axes are x' = 0 and ct' = 0, and its
    # line of simultaneity through an event is ct' = const, the event's ct' (the boost is linear about the origin)
    out = {"lines": lines, "events": events, "beta": beta,
           "axes": None, "cone": None, "simultaneity": None, "pairs": {}}  # fmt: skip
    if "axes" in shown:
        out["axes"] = {"ct": [(s, 0.0) for s in grid], "x": [(0.0, s) for s in grid]}
    if observer is not None:
        e = named[observer]
        seen = boost.four_vector(e)  # the observer as the drawn frame sees it
        ct_e, x_e = seen.time_part.value, seen.space_part.components[0].value
        if "cone" in shown:
            out["cone"] = {"future": [(ct_e + s, x_e + s) for s in grid],
                           "past": [(ct_e + s, x_e - s) for s in grid]}  # fmt: skip
        if "simultaneity" in shown:
            out["simultaneity"] = [(ct_e, x) for x in grid]
        if "pairs" in shown:
            for name, other in named.items():
                if name != observer:
                    out["pairs"][name] = spacetime.separation_kind(e, other, lightlike=False)
    return out


def _grid(span, count=41):
    """A grid of `count` values from -span to span (metres): the parameter of a drawn line."""
    return [span * (2.0 * k / (count - 1) - 1.0) for k in range(count)]


def frame_velocity(direction, speed):
    """The velocity (a Vector of m/s) of a frame moving at `speed` along any direction of the plane or of space
    (A13.4): a boost in any direction, the unit direction times the speed."""
    return unit(direction) * speed


def world_lines_planar(scene, velocity=None, c=spacetime.C):
    """2+1: each body's world line as (ct, x, y) events, each coordinate a (value, radius) pair in metres, read in the
    frame `velocity` (a Vector of m/s in the plane, or None for the scene's own frame):
    {name: [{"ct": (v, r), "x": (v, r), "y": (v, r)}, ...]}."""
    if scene.axes != 2:
        raise ValueError(f"a plane's world lines need two space axes (2+1), not {scene.axes}")
    if velocity is None:
        velocity = Vector(*[Quantity(0.0, METRE_PER_SECOND) for _ in range(2)])
    lines = boosted_events(scene, velocity, c)
    return {name: [{"ct": p["ct"], "x": p["x"][0], "y": p["x"][1]} for p in points]
            for name, points in lines.items()}  # fmt: skip


def cone_sections(observer, times, count=72):
    """The light cone of `observer` (a FourVector in two space axes) as its sections: for each ct T in `times` (metres),
    the circle where the cone meets the plane ct = T, of radius |T − ct_e| about the observer's place (A13.1: a light
    ray's path is r = c|t − t_e|). Each section is {"ct": T, "radius": (ρ, r_ct), "place": (x_e, y_e), "points": [(x, y)]}
    with `count` points on the circle; the radius's range is the observer's ct range, and T is exact. T above ct_e is the
    future cone, below it the past one."""
    ct_e = observer.time_part
    x_e, y_e = observer.space_part.components[0], observer.space_part.components[1]
    sections = []
    for big_t in times:
        rho = abs(big_t - ct_e.value)
        points = [(x_e.value + rho * math.cos(2.0 * math.pi * k / count),
                   y_e.value + rho * math.sin(2.0 * math.pi * k / count)) for k in range(count)]
        sections.append({"ct": (big_t, 0.0), "radius": (rho, ct_e.radius),
                         "place": (x_e.value, y_e.value), "points": points})
    return sections
