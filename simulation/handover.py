"""A world handed between theories mid-run (milestone A4 of docs/project/plans/action_language.md, section 7).

An adaptive world (`theory adaptive`, with its precision as a share) is built in each theory of
action_world.VARIANTS. It starts in the cheapest whose domain of validity holds its start (physics/theories/grid.py),
and after each of the Scene's steps its state is read against that domain: the margin is the precision share over the
largest leading correction of the edges above it, here (v/c)^2/4, the first relativistic term of the kinetic energy.
Where the margin falls to 1 or below, the world is handed up the binding edge, to its parent; where the theory below
holds the state again with its correction falling over the step, it is handed down. The state map is the edge's
(grid.STATE_MAPS): each run's phase-space point (main, shadow, quarter), the places q and the canonical momenta p,
carries over, and the velocities are derived by the new theory. Under one force both theories obey dp/dt = F, so p is
continuous at the crossing; v drops by 1/sqrt(1 + (v/c)^2) going up. Every handover is logged with the step that
holds the crossing (a term binding on two edges, Newtonian to post-Newtonian and to special, goes to the one the
engine steps), the crossing's time by the margin's linear interpolation over the step, an estimate, and the
margins at the step's ends.

Hysteresis: a hand-down asks that the correction be falling over the step as well as within the precision, so a
correction that only grazes the boundary does not hand the world back and forth.

Standard library, mathematics/ and physics/.
"""

from __future__ import annotations

import math

from mathematics import numbers
from physics.theories import grid, tree


def _float(x):
    while not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def speed(system, q, q_dot, t):
    """The largest particle speed (m/s) at a state (floats)."""
    tag = numbers.new_tag(False)
    qs = [numbers.seeded(x, w, tag) for x, w in zip(q, q_dot)]
    fastest = 0.0
    for x in system.places_of(qs, numbers.seeded(t, 1.0, tag), system.p(False)):
        v = numbers.slope(x, tag)
        parts = v.components if hasattr(v, "components") else (v,)
        fastest = max(fastest, math.sqrt(sum(_float(c) ** 2 for c in parts)))
    return fastest


def margin(theory, state, share):
    """(margin, the binding grid.Bound or None) of a theory's domain at a reading of the state."""
    return grid.domain(grid.Place(theory)).margin(state, share)


def _reading(system, phase):
    s = system.to_state(phase)
    q, v, t = [_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t)
    return {"speed": speed(system, q, v, t)}


def start_theory(system, share):
    """The cheapest theory of the variants whose domain holds the start."""
    q, v = system.start
    reading = {"speed": speed(system, [_float(x) for x in q], [_float(x) for x in v], 0.0)}
    return "newtonian" if margin(tree.NEWTONIAN, reading, share)[0] > 1.0 else "special_relativistic"


def _swap(record, theory):
    """Hand the record's system to `theory`: each run's (q, p) carried over, its velocities derived by the new theory
    (grid.STATE_MAPS). Returns the largest speed before and after (m/s)."""
    before = _reading(record.system, record.phase)["speed"]
    record.system = record.system.variants[theory]
    record.retheory()
    return before, _reading(record.system, record.phase)["speed"]


def check(record, before):
    """After a Scene's step from the phase `before`: hand the record's world up or down an edge where its margin says
    so, and log it. Returns the handover's log entry or None."""
    system = record.system
    share = system.share
    now, then = _reading(system, record.phase), _reading(system, before)
    current = system.theory
    m1, bound = margin(current, now, share)
    m0, _ = margin(current, then, share)
    record.validity.append((record.phase.t, current, m1))
    target = None
    if m1 <= 1.0 and bound is not None:  # up an edge whose term binds, to a parent the engine steps
        binding = [b for b in grid.domain(grid.Place(current)).bounds(now, share)
                   if b.value is not None and b.margin <= 1.0 and b.edge[1] in system.variants]
        if binding:
            bound = min(binding, key=lambda b: b.margin)
            target = bound.edge[1]
    elif current != "newtonian":
        below, _ = margin(tree.NEWTONIAN, now, share)
        was, _ = margin(tree.NEWTONIAN, then, share)
        if below > 1.0 and below > was:  # within the precision, its correction falling: hand down
            target, bound, m0, m1 = "newtonian", None, was, below
    if target is None:
        return None
    t0, t1 = before.t, record.phase.t
    if bound is not None and m0 != m1:
        crossing = t0 + (m0 - 1.0) / (m0 - m1) * (t1 - t0)  # an estimate: the margin linear over the step
    else:
        crossing = t1
    edge = (current, target)
    words = grid.STATE_MAPS.get(edge, ("q and p carry over", None))[0]
    entry = {"t": crossing, "step": (t0, t1), "from": current, "to": target, "speed": now["speed"],
             "beta": now["speed"] / tree.C, "margins": (m0, m1), "share": share,
             "correction": None if bound is None else bound.correction,
             "symbol": None if bound is None else bound.term.parameter.symbol, "map": words}
    entry["v_before"], entry["v_after"] = _swap(record, target)
    record.handovers.append(entry)
    return entry
