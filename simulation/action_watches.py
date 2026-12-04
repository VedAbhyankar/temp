"""Watches on a world of the action's rows (docs/project/plans/action_language.md, milestone A1).

A particle of an action world is no Scene body: its place is a function of the system's coordinates, x_k(q, t)
(simulation/action_world.py). The language names it as it names a body, so a watch `Bob.x reaches -0.6 m` makes the
same call, watch_position, with an ActionPart in place of the body's id, and the Scene hands it here.

A watch is the zero of a reading g(q, q_dot, t) - target: a particle's place or velocity on an axis, or a coordinate
or its rate. At the end of each of the Scene's steps the reading is taken at the system's states before and after;
where its sign changes the event lies in the step. It is found on the step's interpolant of Hermite's form, order
five, which matches q, q_dot and q_ddot at both ends (physics/analytical/section.py): the reading at the quintic's
state, its root by bisection. Its window is the distance to the root found on the cubic, which matches q and q_dot
alone, an estimate of the cubic's error that bounds the quintic's by the factor h^2 the orders differ by; to it is
added the integrator's error, Richardson's estimate from the shadow run at half the substep (A10.10), as a time.
Each window is labelled an estimate (A10.14).

Standard library, mathematics/ and physics/.
"""

from __future__ import annotations

import math

from mathematics import numbers
from mathematics.quantity import SECOND, Quantity
from physics.analytical import section


SAFETY = 2.0  # Richardson's estimate doubled: on ROD_PENDULUM's half period it fell 5e-10 s short of an RK4 reference


class ActionPart:
    """A particle (`index`, its place x_index(q, t)) or a coordinate (`coordinate`) of the action system `system`,
    named `name` in the program."""

    __slots__ = ("system", "index", "coordinate", "name", "kind")

    def __init__(self, system, name, index=None, coordinate=None):
        self.system, self.name, self.index, self.coordinate = system, name, index, coordinate
        self.kind = "body" if coordinate is None else "coordinate"

    def __repr__(self):
        return f"ActionPart({self.name!r} of {self.system!r})"


def parts(record):
    """The parts of an action world's record a program names: each particle (as a body) and each coordinate."""
    world = getattr(record.system, "world", None) or {}
    found = [ActionPart(record.name, p["name"], index=k) for k, p in enumerate(world.get("particles", []))]
    found += [ActionPart(record.name, name, coordinate=i)
              for i, name in enumerate(record.system.coordinates.names)]
    return found


class ActionWatch:
    """When does an action part's place ("position") or velocity ("velocity") on `axis` reach `target` (SI, a
    float)? Its occurrences are the Scene's Occurrence records, each window an estimate (A10.14)."""

    __slots__ = ("kind", "part", "target", "axis", "object_ids", "previous")

    def __init__(self, kind, part, target, axis):
        self.kind, self.part, self.target, self.axis = kind, part, float(target), axis
        self.object_ids, self.previous = (), None

    def __repr__(self):
        return f"ActionWatch({self.kind} of {self.part.name} reaches {self.target:g})"


def _float(x):
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def reading(system, watch, q, q_dot, t):
    """The watched reading at a state (floats), minus the target."""
    part = watch.part
    if part.coordinate is not None:
        value = q[part.coordinate] if watch.kind == "position" else q_dot[part.coordinate]
        return value - watch.target
    if watch.kind == "position":
        place = system.places_of(list(q), t, system.p(False))[part.index]
    else:
        tag = numbers.new_tag(False)
        seeded = [numbers.seeded(x, w, tag) for x, w in zip(q, q_dot)]
        place = numbers.slope(system.places_of(seeded, numbers.seeded(t, 1.0, tag), system.p(False))[part.index], tag)
    parts = place.components if hasattr(place, "components") else (place,)
    return _float(parts[watch.axis or 0]) - watch.target


def crossing(system, watch, before, after, shadow=None):
    """(t, window) of the event between two States of the system h apart (floats), or None where the reading keeps
    its sign through the step. With `shadow`, the state at the step's end of the run at half the substep, the window
    also holds the integrator's error: Richardson's estimate of the reading's error, 4/3 of its difference from the
    shadow's (an order-two step), times SAFETY for the terms past h^2, over the reading's rate (A10.10)."""
    g0 = reading(system, watch, before.q, before.q_dot, before.t)
    g1 = reading(system, watch, after.q, after.q_dot, after.t)
    if g0 == 0.0 or (g0 < 0.0) == (g1 < 0.0) and g1 != 0.0:
        return None
    h = after.t - before.t
    a0 = [_float(x) for x in system.accelerations(list(before.q), list(before.q_dot), before.t)]
    a1 = [_float(x) for x in system.accelerations(list(after.q), list(after.q_dot), after.t)]
    ends = [(before.q[k], before.q_dot[k], a0[k], after.q[k], after.q_dot[k], a1[k]) for k in range(len(before.q))]

    def fine(s):
        q = [section._quintic(e, h, s) for e in ends]
        v = [section._quintic_rate(e, h, s) for e in ends]
        return reading(system, watch, q, v, before.t + s * h)

    def coarse(s):
        q = [section._cubic(e, h, s) for e in ends]
        v = [e[1] + s * (e[4] - e[1]) for e in ends]
        return reading(system, watch, q, v, before.t + s * h)

    s_fine, s_coarse = section._root(fine), section._root(coarse)
    t = before.t + s_fine * h
    width = abs(s_fine - s_coarse) * h  # A10.14: an estimate of the quintic's error, by the cubic's
    if shadow is not None:  # A10.10: the integrator's error in the reading, as a time
        rate = (g1 - g0) / h
        error = abs(g1 - reading(system, watch, shadow.q, shadow.q_dot, shadow.t)) * 4.0 / 3.0 * SAFETY
        width = width + (error / abs(rate) if rate != 0.0 else math.inf)
    width = max(width, 4.0 * math.ulp(t))
    return Quantity.from_ends(t, t - width, t + width, SECOND), g0
