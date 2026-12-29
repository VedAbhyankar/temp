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

from mathematics.core import numbers
from physics.theories import grid, tree


def _float(x):
    while not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _places_and_speeds(system, q, q_dot, t):
    """Each particle's place (a list of floats) and speed (m/s) at a state (floats)."""
    tag = numbers.new_tag(False)
    qs = [numbers.seeded(x, w, tag) for x, w in zip(q, q_dot)]
    places, speeds = [], []
    for x in system.places_of(qs, numbers.seeded(t, 1.0, tag), system.p(False)):
        v = numbers.slope(x, tag)
        parts = v.components if hasattr(v, "components") else (v,)
        speeds.append(math.sqrt(sum(_float(c) ** 2 for c in parts)))
        places.append([_float(c) for c in (x.components if hasattr(x, "components") else (x,))])
    return places, speeds


def speed(system, q, q_dot, t):
    """The largest particle speed (m/s) at a state (floats)."""
    return max(_places_and_speeds(system, q, q_dot, t)[1], default=0.0)


def margin(theory, state, share):
    """(margin, the binding grid.Bound or None) of a theory's domain at a reading of the state (A19.9)."""
    return grid.domain(grid.Place(theory)).margin(state, share)


def _reading(system, phase, start=None):
    """The tree's readings at a phase: the largest speed; with the start's places given, also those of the edges
    above special relativity. Phi is the planet's pull from its centre, G M/(R + h), the only potential the action's
    rows mark as gravity (a `potential` row's zero is the program's, so |U|/m of it measures nothing), else 0; the
    quantum spread hbar t/(m L^2) takes the lightest mass, the time since the start and L the farthest any particle
    has moved from its start."""
    s = system.to_state(phase)
    q, v, t = [_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t)
    places, speeds = _places_and_speeds(system, q, v, t)
    reading = {"speed": max(speeds, default=0.0)}
    if start is None:
        return reading
    p = system.p(False)
    reach = max((math.dist(a, b) for a, b in zip(places, start)), default=0.0)
    reading.update(time=t, mass=min(abs(_float(getattr(p, m))) for m in system.masses) if system.masses else None,
                   extent=reach or None, potential=0.0)
    if hasattr(p, "gm"):
        gm, radius = _float(p.gm), _float(p.radius)
        reading["potential"] = max(gm / (radius + (x[1] if len(x) > 1 else x[0])) for x in places)
    reading["potential"] = max([reading["potential"]] + _pulls(system, places))
    return reading


def _pulls(system, places):
    """Decision S1: |U|/m at each particle from the world's gravitation over the particles (J/kg, floats; 0 where the
    world has none): sum over the other members of G m_j / r for the inverse square, G m_j (1 m)^(n-2) / ((n-1) r^(n-1))
    for a bent power n (A5.3), the law's potential per unit mass."""
    found = getattr(system, "gravitation", None)
    out = [0.0] * len(places)
    if not found:
        return out
    members, power, _ = found
    p = system.p(False)
    g, reach = _float(p.G), _float(p.reach)
    for k in members:
        for j in members:
            if j == k:
                continue
            r = math.dist(places[k], places[j])
            if r > 0.0:
                out[k] += g * abs(_float(getattr(p, f"m{j}"))) / r * (reach / r) ** (power - 2) / (power - 1)
    return out


def readings(system, phase, start):
    """Each particle's own reading at a phase, as _reading's with the start's places given, but of that particle
    alone: its speed, its mass, the distance it has moved from its start and its planet's pull (A4: each particle of
    an adaptive world is a subsystem of its own on axis one)."""
    s = system.to_state(phase)
    q, v, t = [_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t)
    places, speeds = _places_and_speeds(system, q, v, t)
    p = system.p(False)
    pulls = _pulls(system, places)
    out = []
    for k, (x, u) in enumerate(zip(places, speeds)):
        reach = math.dist(x, start[k]) if k < len(start) else 0.0
        reading = {"speed": u, "time": t, "mass": abs(_float(getattr(p, system.masses[k]))), "extent": reach or None,
                   "potential": pulls[k]}
        if hasattr(p, "c"):
            reading["light"] = _float(p.c)  # the world's own c (ours unless a `speed_of_light` row sets it)
        if hasattr(p, "hbar"):
            reading["hbar"] = _float(p.hbar)  # the world's own hbar (ours unless a `planck` row sets it)
        if hasattr(p, "gm"):
            reading["potential"] += _float(p.gm) / (_float(p.radius) + (x[1] if len(x) > 1 else x[0]))
        out.append(reading)
    return out


def _start_places(record):
    system, phase = record.system, record.history[0][1]
    s = system.to_state(phase)
    return _places_and_speeds(system, [_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t))[0]


STEPPED = (tree.NEWTONIAN, tree.SPECIAL, tree.POST_NEWTONIAN)  # the theories of axis one the action steps a
# particle in (decision S2: post-Newtonian where the world has gravitation by our law)


def parents(system):
    """Decision S2: the theories above Newton's a particle of this world may be handed to. A world with gravitation
    by our law (the inverse square in three axes) goes to post-Newtonian gravity, whose L holds the kinetic term's
    first relativistic correction too; a world with a bent law has no expansion of general relativity to go to, so
    it stays and its stretches outside the domain are reported; a world with no gravitation goes to special
    relativity."""
    found = getattr(system, "gravitation", None)
    if found is None:
        return (tree.SPECIAL,)
    return (tree.POST_NEWTONIAN,) if found[1] == 2 and _axes(system) == 3 else ()


def _axes(system):
    return (system.world or {}).get("axes", 3)


def _names(system):
    return [p["name"] for p in (system.world or {}).get("particles", [])] or ["world"]


def start_theory(system, share):
    """Each particle's start theory, a tuple: the cheapest of STEPPED whose domain holds the particle's start."""
    q, v = system.start
    places, speeds = _places_and_speeds(system, [_float(x) for x in q], [_float(x) for x in v], 0.0)
    pulls, above = _pulls(system, places), parents(system)
    up = above[0] if above else tree.NEWTONIAN
    p = system.p(False)
    own = {"light": _float(p.c)} if hasattr(p, "c") else {}  # the world's own c, where a program sets it
    return tuple(tree.NEWTONIAN if margin(tree.NEWTONIAN, {"speed": u, "potential": phi, **own}, share)[0] > 1.0 else up
                 for u, phi in zip(speeds, pulls)) or (tree.NEWTONIAN,)


def _target(current, now, then, share, above=(tree.SPECIAL,)):
    """(the theory a particle goes to or None, the binding Bound or None, margin before, margin after); `above` the
    parents this world may be handed to (parents)."""
    m1, bound = margin(current, now, share)
    m0, _ = margin(current, then, share)
    if m1 <= 1.0 and bound is not None:  # up an edge whose term binds, to a parent the engine steps
        binding = [b for b in grid.domain(grid.Place(current)).bounds(now, share)
                   if b.value is not None and b.margin <= 1.0 and b.edge[1] in STEPPED and b.edge[1] in above]
        if binding:
            bound = min(binding, key=lambda b: b.margin)
            return bound.edge[1], bound, m0, m1
    elif current != tree.NEWTONIAN:
        below, _ = margin(tree.NEWTONIAN, now, share)
        was, _ = margin(tree.NEWTONIAN, then, share)
        if below > 1.0 and below > was:  # within the precision, its correction falling: hand down
            return tree.NEWTONIAN, None, was, below
    return None, bound, m0, m1


def check(record, before):
    """After a Scene's step from the phase `before`: hand each particle of the record's world up or down an edge where
    its own margin falls past 1 or recovers, the others staying where they are, and log it. Returns the handovers' log entries."""
    system = record.system
    share = system.share
    start = _start_places(record)
    now, then = readings(system, record.phase, start), readings(system, before, start)
    kinds, names = list(system.kinds), _names(system)
    t0, t1 = before.t, record.phase.t
    goal, entries = list(kinds), []
    for k, current in enumerate(kinds):
        target, bound, m0, m1 = _target(current, now[k], then[k], share, parents(system))
        mine = margin(current, now[k], share)
        record.validity.append((t1, names[k], current, mine[0],
                                mine[1].term.parameter.symbol if mine[1] else None))
        if target is None:
            continue
        goal[k] = target
        crossing = t0 + (m0 - 1.0) / (m0 - m1) * (t1 - t0) if bound is not None and m0 != m1 else t1  # an estimate
        entries.append({"t": crossing, "step": (t0, t1), "subsystem": names[k], "index": k, "from": current,
                        "to": target, "speed": now[k]["speed"], "beta": now[k]["speed"] / now[k].get("light", tree.C),
                        "margins": (m0, m1), "share": share,
                        "correction": None if bound is None else bound.correction,
                        "symbol": None if bound is None else bound.term.parameter.symbol,
                        "value": None if bound is None else bound.value,  # the crossing term's parameter (S8)
                        "map": grid.STATE_MAPS.get((current, target), ("q and p carry over", None))[0]})
    if not entries:
        return []
    before_speeds = [r["speed"] for r in now]
    h_before = _float(record.hamiltonian(record.phase))
    record.system = system.variants[tuple(goal)]
    record.retheory()
    after = readings(record.system, record.phase, start)
    h_after = _float(record.hamiltonian(record.phase))
    for entry in entries:
        entry["v_before"], entry["v_after"] = before_speeds[entry["index"]], after[entry["index"]]["speed"]
        entry["energy"] = (h_before, h_after)
        k = entry["index"]
        mass = abs(_float(getattr(record.system.p(False), record.system.masses[k])))
        mine = [i for i, name in enumerate(record.system.coordinates.names) if name.startswith(names[k] + ".")]
        mine = mine or (list(range(len(record.phase.p))) if len(names) == 1 else [])
        entry["kinetic"] = sum(_float(record.phase.p[i]) ** 2 for i in mine) / (2.0 * mass)  # its own coordinates
        # (a held particle has none, so the slice by an equal share of p per particle was wrong; decision S8)
    record.handovers.extend(entries)
    return entries


def band(scene):
    """A4: the validity band of a scene's adaptive world, as plain data for the sandbox, or None where no system of
    the scene hands over: {"until": the run's end (its stop time, else now), "rows": [(subsystem, [(from, to,
    theory, margin at the stretch's end, its parameter)])], "crossings": [each handover's log entry]}."""
    component = scene.lagrangian_component() if scene is not None else None
    record = component.records.get("world") if component is not None else None
    if record is None or not getattr(record.system, "variants", None):
        return None
    now = _float(record.phase.t)
    stop = getattr(scene, "stop", None)
    until = max(now, _float(stop) if stop is not None and hasattr(stop, "value") else now)
    by = {}
    for name in _names(record.system):
        by[name] = []
    for t, name, theory, m, symbol in record.validity:
        stretches = by.setdefault(name, [])
        if stretches and stretches[-1][2] == theory:
            stretches[-1] = (stretches[-1][0], t, theory, m, symbol)
        else:
            stretches.append((stretches[-1][1] if stretches else 0.0, t, theory, m, symbol))
    start = record.system.start_theory or ()
    for k, (name, stretches) in enumerate(by.items()):
        if not stretches:  # before the first step: the start's theory, a point
            stretches.append((0.0, 0.0, start[k] if k < len(start) else tree.NEWTONIAN, math.inf, None))
    return {"until": until or 1.0, "rows": list(by.items()), "crossings": list(record.handovers)}
