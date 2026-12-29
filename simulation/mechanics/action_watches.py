"""Watches on a world of the action's rows (docs/project/plans/action_language.md, milestone A1).

A particle of an action world is no Scene body: its place is a function of the system's coordinates, x_k(q, t)
(simulation/action_world.py). The language names it as it names a body, so a watch `Bob.x reaches -0.6 m` makes the
same call, watch_position, with an ActionPart in place of the body's id, and the Scene hands it here.

A watch is the zero of a reading g(q, q_dot, t) - target: a particle's place or velocity on an axis, or a coordinate
or its rate. After each of the Scene's steps the reading is taken at the states of the step's substeps; where its sign
changes the event lies in that substep. It is found on the substep's interpolant of Hermite's form, order five, which
matches q, q_dot and q_ddot at both ends (physics/analytical/section.py): the reading at the quintic's state, its
root by bisection; the root on the cubic, which matches q and q_dot alone, is an estimate of the quintic's error
(A10.14).

The integrator's error in the event time is Richardson's (A10.10). The system runs three times, at its substep h, at
h/2 (the shadow) and at h/4 (the quarter run), and each run's event time is found as above: t1, t2, t4. An integrator
of order p has t_h = t* + C h^p + D h^r + ..., with r = p + 2 for a symmetric step (Stormer-Verlet, the implicit
midpoint rule: its expansion holds even powers alone) and r = p + 1 otherwise. Eliminating C from two runs gives
R_a = t2 + (t2 - t1)/(2^p - 1) and R_b = t4 + (t4 - t2)/(2^p - 1), each in error by a term of order r. Where the
errors are in their asymptotic range, |e_b| <= |e_a|/2 (the order-r term falls by 2^r between the pairs), and then
|e_b| <= |R_a - R_b|: from e_a - e_b = R_a - R_b, |e_a| <= |R_a - R_b| + |e_a|/2, so |e_a| <= 2 |R_a - R_b| and
|e_b| <= |e_a|/2 <= |R_a - R_b|. The event is reported at R_b, its window |R_a - R_b| plus the widest of the three
interpolation estimates, labelled an estimate. The asymptotic range is checked on the leading term, the measured ratio
(t2 - t1)/(t4 - t2) at least 2; below it the window is reported as infinite. No factor enters the window.

Standard library, mathematics/ and physics/.
"""

from __future__ import annotations

import math

from mathematics.core import numbers
from mathematics.core.quantity import SECOND, Quantity
from physics.analytical import integrators, section


SYMMETRIC = ("stormer-verlet", "implicit-midpoint")  # A10.10: steps whose error expansion holds even powers alone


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


def _ends(system, before, after):
    """Each coordinate's (q0, v0, a0, q1, v1, a1) over one substep, for Hermite's interpolants."""
    a0 = [_float(x) for x in system.accelerations(list(before.q), list(before.q_dot), before.t)]
    a1 = [_float(x) for x in system.accelerations(list(after.q), list(after.q_dot), after.t)]
    return [(before.q[k], before.q_dot[k], a0[k], after.q[k], after.q_dot[k], a1[k]) for k in range(len(before.q))]


def _bisect(f, lo, hi):
    """The root of f between lo and hi, where f changes sign, by bisection."""
    rising = f(lo) < f(hi)
    for _ in range(section.BISECTIONS):
        mid = 0.5 * (lo + hi)
        if (f(mid) < 0.0) == rising:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _event_on(system, watch, before, after, lo=0.0, hi=1.0):
    """(t, interpolation width, g at the substep's start) of the event on the substep before to after, its root
    sought in s from lo to hi (beyond [0, 1] the polynomials are carried past the substep's ends), or None where the
    reading keeps its sign there."""
    h = after.t - before.t
    ends = _ends(system, before, after)

    def fine(s):
        return reading(system, watch, [section._quintic(e, h, s) for e in ends],
                       [section._quintic_rate(e, h, s) for e in ends], before.t + s * h)

    def coarse(s):
        return reading(system, watch, [section._cubic(e, h, s) for e in ends],
                       [e[1] + s * (e[4] - e[1]) for e in ends], before.t + s * h)

    f_lo, f_hi = fine(lo), fine(hi)
    if f_lo == 0.0:  # at the substep's start: the substep before holds it, as its end
        return None
    if (f_lo < 0.0) == (f_hi < 0.0) and f_hi != 0.0:
        return None
    s_fine = _bisect(fine, lo, hi)
    c_lo, c_hi = coarse(lo), coarse(hi)
    s_coarse = _bisect(coarse, lo, hi) if (c_lo < 0.0) != (c_hi < 0.0) or c_hi == 0.0 else math.inf
    return before.t + s_fine * h, abs(s_fine - s_coarse) * h, f_lo  # A10.14: the cubic's distance, an estimate


def _event_near(system, watch, states, near):
    """The event of one run (its substep states over the Scene's step) nearest the time `near`: on a substep where
    the reading changes sign; else on the first or the last substep's polynomials carried one substep past its end,
    where a run's event falls just outside the Scene's step. None where neither holds one."""
    found = []
    for before, after in zip(states, states[1:]):
        hit = _event_on(system, watch, before, after)
        if hit is not None:
            found.append(hit)
    if not found and len(states) > 1:
        for hit in (_event_on(system, watch, states[0], states[1], -1.0, 0.0),
                    _event_on(system, watch, states[-2], states[-1], 1.0, 2.0)):
            if hit is not None:
                found.append(hit)
    return min(found, key=lambda e: abs(e[0] - near)) if found else None


def crossing(system, watch, runs, method):
    """(window, g at the start, reason) of the event in the Scene's step just taken, or None where the main run's
    reading keeps its sign through it. `runs` holds the substep states (floats) of the main run and, where the system
    has them, its runs at half and a quarter of the substep; `method` names the integrator (its order and whether
    its step is symmetric). The window is Richardson's estimate of the module's docstring, labelled an estimate."""
    main = runs[0]
    hits = [hit for hit in (_event_on(system, watch, b, a) for b, a in zip(main, main[1:])) if hit is not None]
    if not hits:
        return None
    t1, width1, g0 = hits[0]
    if len(runs) < 3:
        t, width = t1, width1
        reason = "an estimate: the cubic's distance from the quintic's root (A10.14); no runs at h/2 and h/4"
    else:
        others = [_event_near(system, watch, states, t1) for states in runs[1:3]]
        if None in others:
            t, width = t1, math.inf
            reason = "no estimate: a run at h/2 or h/4 holds no event near the main run's (A10.10)"
        else:
            (t2, width2, _), (t4, width4, _) = others
            p = integrators.ORDERS[method]
            c = 2.0**p - 1.0
            r_a, r_b = t2 + (t2 - t1) / c, t4 + (t4 - t2) / c  # A10.10: the order-p term eliminated
            ratio = abs(t2 - t1) / abs(t4 - t2) if t4 != t2 else math.inf
            t = r_b
            interpolation = max(width1, width2, width4)
            noise = 4096.0 * math.ulp(t1)  # decision I9: the runs agree to rounding where the step is exact
            if abs(t2 - t1) <= noise and abs(t4 - t2) <= noise:  # (a constant force: RK4 has no error there)
                width = abs(r_a - r_b) + abs(t4 - t1) + interpolation
                reason = ("an estimate: the runs at h, h/2 and h/4 agree to rounding, so the step adds no error; "
                          "the cubic's distance from the quintic's root (A10.14)")
            elif ratio >= 2.0:  # A10.10: the leading term falls at least by half, so |e_b| <= |R_a - R_b|
                width = abs(r_a - r_b) + interpolation
                reason = (f"an estimate: Richardson's from runs at h, h/2, h/4 (order {p} measured "
                          f"{math.log2(ratio):.2f}), and the cubic's distance from the quintic's root (A10.10, A10.14)")
            else:
                width = math.inf
                reason = (f"no estimate: the step's error is not in its asymptotic range, (t2 - t1)/(t4 - t2) = "
                          f"{ratio:.3g} < 2 (A10.10)")
    width = max(width, 4.0 * math.ulp(t))
    return Quantity.from_ends(t, t - width, t + width, SECOND), g0, reason
