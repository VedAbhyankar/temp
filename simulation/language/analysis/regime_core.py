"""Pure theory-tree inference helpers shared by principles and regime reporting.

Contains `Inference`, `states_of`, `precision_of`, `infer`, and `walk_lines` with zero dependency on
`simulation.language.principles` or `simulation.language.pipeline`.
"""

from __future__ import annotations

import math

from physics.gravitation.units import G, PLANETS
from physics.theories import tree
from simulation.language.frontend.table import columns, keys, num


def _float(x):
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _extent(points):
    """The diagonal of the box that holds every place, in metres."""
    if not points:
        return None
    axes = len(points[0])
    return math.sqrt(sum((max(p[i] for p in points) - min(p[i] for p in points)) ** 2 for i in range(axes)))


def _body_states(scene, body_id):
    """A Scene body's samples: [(t, place, velocity, acceleration)] in floats, every sample."""
    bid = getattr(body_id, "id", body_id)
    try:
        trace = scene.trace(bid)
    except KeyError:
        return []
    axes = trace.axes
    cols = [[trace.column(role, i) for i in range(axes)] for role in ("x", "v", "a")]
    return [
        (trace.time[k], [c[k] for c in cols[0]], [c[k] for c in cols[1]], [c[k] for c in cols[2]])
        for k in range(len(trace.time))
    ]


def states_of(world, scene, names, most=400):
    """The run's states as tree readings: a list of dicts, at most `most` per body or system, evenly spread."""
    states = []
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    if record is not None:
        system = record.system
        history = record.history
        picks = (
            [history[round(k * (len(history) - 1) / (min(most, len(history)) - 1))] for k in range(min(most, len(history)))]
            if len(history) > 1
            else history
        )
        p = system.p(False)
        mass = sum(_float(getattr(p, name)) for name in system.masses) or None
        rows, points, heights = [], [], []
        for t, phase, _h in picks:
            s = system.to_state(phase)
            q, v, tf = [_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t)
            places, speeds = _places_and_speeds(system, q, v, tf)
            points.extend(places)
            heights.append(min((x[1] if len(x) > 1 else x[0]) for x in places) if places else 0.0)
            u = _float(system.potential_energy(q, tf))
            rows.append(
                {
                    "time": tf,
                    "speed": max(speeds, default=0.0),
                    "potential": abs(u) / mass if mass else None,
                    "mass": mass,
                }
            )
            if getattr(system, "ideal_values", None) is not None:
                rows[-1].update({"ideal." + k: x for k, x in system.ideal_values(q, v, tf).items()})
        extent = _extent(points)
        planet = next((t.data["planet"].text for t in getattr(world, "terms", ()) if t.kind == "planet field"), None)
        gm, radius = (_float(PLANETS[planet][0]), _float(PLANETS[planet][1])) if planet in PLANETS else (None, None)
        for row, height in zip(rows, heights):
            row["extent"] = extent
            if gm is not None:
                row.update(
                    potential=gm / (radius + height),
                    source_mass=gm / _float(G),
                    height=height,
                    radius=radius,
                )
        return rows
    planet = scene.planet if scene is not None and not callable(scene.planet) else None
    gm, radius = PLANETS[planet] if planet in PLANETS else (None, None)
    pulls = _pair_pulls(world, scene, names)
    for key, body in (names or {}).items():
        if key[0] != "body" or hasattr(body, "system"):
            continue
        body_id = getattr(body, "id", body)
        samples = _body_states(scene, body_id)
        if not samples:
            continue
        if len(samples) > most:
            samples = [samples[round(k * (len(samples) - 1) / (most - 1))] for k in range(most)]
        try:
            obj = scene.get_object(body_id)
        except KeyError:
            continue
        mass = _float(obj.mass) if getattr(obj, "mass", None) is not None else None
        extent = _extent([s[1] for s in samples])
        for t, x, v, _a in samples:
            row = {
                "time": t,
                "speed": math.sqrt(sum(c * c for c in v)),
                "mass": mass,
                "extent": extent,
                "potential": 0.0,
            }
            if gm is not None:
                height = x[1] if len(x) > 1 else x[0]
                row.update(potential=_float(gm) / (_float(radius) + height), source_mass=_float(gm) / _float(G))
            if body_id in pulls:
                found = pulls[body_id]
                k = min(range(len(found)), key=lambda i: abs(found[i][0] - t))
                row["potential"] = row["potential"] + found[k][1]
            states.append(row)
    return states


def _pair_pulls(world, scene, names, most=400):
    """{body id: [(t, sum over the others of G m_j / r_ij, largest m_j)]} for Tier 5 gravitation."""
    from simulation.language.lowering import action

    members = action.in_gravitation(world) if getattr(world, "form", None) is not None else ()
    if len(members) < 2 or scene is None:
        return {}
    ids = {name: getattr(names.get(("body", name)), "id", names.get(("body", name))) for name in members}
    if any(i is None for i in ids.values()):
        return {}
    samples = {name: _body_states(scene, i) for name, i in ids.items()}
    strengths = {}
    for name, i in ids.items():
        obj = scene.get_object(i)
        given = getattr(obj, "gm", None)
        strengths[name] = (_float(given) if given is not None else _float(G) * _float(obj.mass), _float(obj.mass))
    count = min(len(s) for s in samples.values())
    picks = range(count) if count <= most else [round(k * (count - 1) / (most - 1)) for k in range(most)]
    out = {}
    for name, i in ids.items():
        rows = []
        for k in picks:
            t, x = samples[name][k][0], samples[name][k][1]
            total, heaviest = 0.0, 0.0
            for other in members:
                if other == name:
                    continue
                y = samples[other][k][1]
                r = math.sqrt(sum((a - b) ** 2 for a, b in zip(x, y)))
                if r > 0.0:
                    total += strengths[other][0] / r
                    heaviest = max(heaviest, strengths[other][1])
            rows.append((t, total, heaviest))
        out[i] = rows
    return out


def _places_and_speeds(system, q, v, t):
    from mathematics.core import numbers

    tag = numbers.new_tag(False)
    qs = [numbers.seeded(x, w, tag) for x, w in zip(q, v)]
    out_places, out_speeds = [], []
    for x in system.places_of(qs, numbers.seeded(t, 1.0, tag), system.p(False)):
        velocity = numbers.slope(x, tag)
        out_places.append([_float(c) for c in x.components])
        out_speeds.append(math.sqrt(sum(_float(c) ** 2 for c in velocity.components)))
    return out_places, out_speeds


def precision_of(scene, names, states):
    """(metres, basis): the length the run resolves."""
    widest = 0.0
    for key, body in (names or {}).items():
        if key[0] == "body" and not hasattr(body, "system"):
            try:
                trace = scene.trace(getattr(body, "id", body))
            except KeyError:
                continue
            if len(trace.time):
                widest = max([widest] + [trace.radii("x", i)[-1] for i in range(trace.axes)])
    if widest > 0.0:
        return widest, "widest place range at stop"
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    if record is not None and len(record.history) > 2:
        dt = record.history[1][0] - record.history[0][0]
        reach = 0.0
        system = record.system
        for t, phase, _h in record.history[:: max(1, len(record.history) // 200)]:
            s = system.to_state(phase)
            try:
                a = system.accelerations([_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t))
            except ZeroDivisionError:
                continue
            reach = max(reach, 0.5 * math.sqrt(sum(_float(c) ** 2 for c in a)) * dt * dt)
        if reach > 0.0:
            return reach, f"step reach max |a| dt²/2, dt = {dt:g} s"
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    return extent * 2.0**-52, "binary64 resolution, extent × 2^-52"


class Inference:
    """The theory a run fits, with precision basis, edge errors, ruled-out nodes, and any warning."""

    __slots__ = ("node", "precision", "basis", "rows", "ruled_out", "warning")

    def __init__(self, node, precision, basis, rows, ruled_out, warning):
        self.node, self.precision, self.basis = node, precision, basis
        self.rows, self.ruled_out, self.warning = rows, ruled_out, warning

    @property
    def lines(self):
        """The rows and ruled-out nodes as short lines."""
        out = [f"not {name}: {p} reaches {num(x, 3)}" for name, p, x, _why in self.ruled_out]
        return out + [f"{edge}: {p} ≤ {num(x)}, error {num(e)} m" for edge, p, x, _c, e in self.rows]

    def text(self):
        out = keys([("theory", tree.SHORT[self.node]), ("precision", f"{num(self.precision)} m  ({self.basis})")])
        if self.rows:
            out += columns(
                ("edge", "param", "max", "correction", "error"),
                [(edge, p, num(x), num(c), f"{num(e)} m") for edge, p, x, c, e in self.rows],
            )
        if self.ruled_out:
            out += columns(
                ("ruled out", "param", "max", "why"),
                [(name, p, num(x), why) for name, p, x, why in self.ruled_out],
            )
        if self.warning:
            out += keys([("warning", self.warning)])
        return "\n".join(out)


def _error(step, extent):
    """The leading correction as a length: its share times the motion's extent."""
    if step.correction is None:
        return None
    return step.correction * (extent or 0.0)


def infer(world, states, precision, basis="given"):
    """The cheapest node of the tree whose leading corrections to the root stay below `precision`."""
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    rows, chosen, errors_of, ruled_out = [], None, {}, []
    for node in tree.ORDER:
        steps = tree.judge(node, states)
        failing = [s for s in steps if s.parent and (s.breaks or (_error(s, extent) or 0.0) >= precision)]
        errors_of[node] = max(
            (math.inf if s.breaks else _error(s, extent) or 0.0 for s in steps if s.parent),
            default=0.0,
        )
        if failing:
            worst = max(failing, key=lambda s: math.inf if s.breaks else _error(s, extent) or 0.0)
            p = worst.term.parameter
            why = (
                f"> radius {num(p.radius)}"
                if worst.breaks
                else f"error {num(_error(worst, extent))} m > {num(precision)} m"
            )
            ruled_out.append((tree.SHORT[node], p.symbol, worst.largest, why))
            continue
        chosen = node
        for s in steps:
            if s.largest is None:
                continue
            edge = f"{tree.SHORT[s.child]}→{tree.SHORT[s.parent]}" if s.parent else f"{tree.SHORT[node]} (ideal.)"
            rows.append((edge, s.term.parameter.symbol, s.largest, s.correction, _error(s, extent)))
        break
    if chosen is None:
        chosen = tree.CORE
    warning = None
    for s in tree.judge_ideal(states):
        error = _error(s, extent)
        rows.append((f"{tree.SHORT[s.child]}→{tree.SHORT[s.parent]}", s.term.parameter.symbol, s.largest, s.correction, error))
        if error is not None and error >= precision:
            warning = (
                f"the ideal part's {s.term.parameter.symbol} errs by {num(error)} m > {num(precision)} m; "
                "theory --verify runs its resolved form"
            )
    named = tree.NAMES.get(str(getattr(world, "theory", "") or "").lower())
    if named in tree.ORDER and tree.ORDER.index(named) < tree.ORDER.index(chosen):
        warning = f"program names {tree.SHORT[named]}; error {num(errors_of[named])} m > {num(precision)} m"
    return Inference(chosen, precision, basis, rows, ruled_out, warning)


def walk_lines(node, states):
    """The walk from `node` to the root as lines (tree.walk), raising RegimeError on refusal (A19.7)."""
    return [step.line() for step in tree.walk(node, states)]
