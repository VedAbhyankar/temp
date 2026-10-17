"""Readings for the spacetime views (docs/plans/spacetime_views.md, item 103): the boost along any direction, the
separation kind of pairs of events, the past light cone of an event, the projections and the distances from an event,
as plain data with ranges. The views only draw what these return (CLAUDE.md, rule 1).

Each event is a Tier 13b FourVector and each boost a Tier 13b Boost (lorentz.Boost.four_vector, the named Lorentz
transformation); no component arithmetic is written here.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier13b_relativity import lorentz, spacetime


def unit(direction):
    """The unit vector along `direction` (a Vector of quantities with a nonzero length), dimensionless."""
    values = [q.value for q in direction.components]
    length = _norm(values)
    if not length > 0.0:
        raise ValueError(f"a boost needs a direction, not {direction}")
    return Vector(*[Quantity(v / length, DIMENSIONLESS) for v in values])


def _norm(values):
    total = 0.0
    for v in values:
        total += v * v
    return total ** 0.5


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
