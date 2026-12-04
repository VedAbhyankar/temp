"""A run's place on the tree of theories (milestone A3, docs/project/plans/action_language.md section 6): the states
the tree's small parameters are read from, the precision the run needs, and the theory the program fits.

- states_of(world, scene, names): each body's states over its run as the plain readings physics.theories.tree reads
  (speed, |U|/m, mass, the source's mass, height and radius over a planet, time, the motion's extent).
- precision_of(scene, names, states): the length the run can resolve, in metres, with its basis: the widest range of
  a body's place at the stop; else the step's own reach, the largest |a| dt^2/2 over the run; else the binary64
  resolution of the motion's extent, extent * 2^-52.
- infer(world, states, precision): the cheapest node of the tree whose every term from it to the root has its
  leading correction, times the motion's extent, below the precision; each term's numbers, the term that rules out
  each cheaper node, and a warning where the program names a cheaper theory than the inferred one.
- walk_lines(node, states): the walk from a node to the root as lines, or the refusal (A19.7).
- for_program(path): check, run, and infer.

Standard library, mathematics/, physics/ and the sibling modules of simulation/language.
"""

from __future__ import annotations

import math
from pathlib import Path

from physics.gravitation.units import G, PLANETS
from physics.theories import tree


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
    trace = scene.trace(body_id)
    axes = trace.axes
    columns = [[trace.column(role, i) for i in range(axes)] for role in ("x", "v", "a")]
    return [(trace.time[k], [c[k] for c in columns[0]], [c[k] for c in columns[1]], [c[k] for c in columns[2]])
            for k in range(len(trace.time))]


def states_of(world, scene, names, most=400):
    """The run's states as tree readings: a list of dicts, at most `most` per body or system, evenly spread."""
    states = []
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    if record is not None:  # a world of the action's rows, stepped as one system
        system = record.system
        history = record.history
        picks = [history[round(k * (len(history) - 1) / (min(most, len(history)) - 1))]
                 for k in range(min(most, len(history)))] if len(history) > 1 else history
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
            rows.append({"time": tf, "speed": max(speeds, default=0.0), "potential": abs(u) / mass if mass else None,
                         "mass": mass})
        extent = _extent(points)
        planet = next((t.data["planet"].text for t in getattr(world, "terms", ()) if t.kind == "planet field"), None)
        gm, radius = (_float(PLANETS[planet][0]), _float(PLANETS[planet][1])) if planet in PLANETS else (None, None)
        for row, height in zip(rows, heights):
            row["extent"] = extent
            if gm is not None:  # the planet's own pull: its |U|/m from the centre, not from the surface's zero
                row.update(potential=gm / (radius + height), source_mass=gm / _float(G), height=height,
                           radius=radius)
        return rows
    planet = scene.planet if scene is not None and not callable(scene.planet) else None
    gm, radius = (PLANETS[planet] if planet in PLANETS else (None, None))
    for key, body in (names or {}).items():
        if key[0] != "body" or hasattr(body, "system"):
            continue
        body_id = getattr(body, "id", body)
        samples = _body_states(scene, body_id)
        if len(samples) > most:
            samples = [samples[round(k * (len(samples) - 1) / (most - 1))] for k in range(most)]
        obj = scene.get_object(body_id)
        mass = _float(obj.mass) if getattr(obj, "mass", None) is not None else None
        extent = _extent([s[1] for s in samples])
        for t, x, v, _a in samples:
            row = {"time": t, "speed": math.sqrt(sum(c * c for c in v)), "mass": mass, "extent": extent,
                   "potential": 0.0}
            if gm is not None:  # the planet's own pull, never a uniform field, so h/R is not read
                height = x[1] if len(x) > 1 else x[0]
                row.update(potential=_float(gm) / (_float(radius) + height), source_mass=_float(gm) / _float(G))
            states.append(row)
    return states


def _places_and_speeds(system, q, v, t):
    from mathematics import numbers
    tag = numbers.new_tag(False)
    qs = [numbers.seeded(x, w, tag) for x, w in zip(q, v)]
    out_places, out_speeds = [], []
    for x in system.places_of(qs, numbers.seeded(t, 1.0, tag), system.p(False)):
        velocity = numbers.slope(x, tag)
        out_places.append([_float(c) for c in x.components])
        out_speeds.append(math.sqrt(sum(_float(c) ** 2 for c in velocity.components)))
    return out_places, out_speeds


def precision_of(scene, names, states):
    """(metres, basis): the length the run resolves (see the module's docstring for the order of the bases)."""
    widest = 0.0
    for key, body in (names or {}).items():
        if key[0] == "body" and not hasattr(body, "system"):  # an action world's particle has no trace of its own
            trace = scene.trace(getattr(body, "id", body))
            if len(trace.time):
                widest = max([widest] + [trace.radii("x", i)[-1] for i in range(trace.axes)])
    if widest > 0.0:
        return widest, "the widest range of a body's place at the stop"
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    if record is not None and len(record.history) > 2:
        dt = record.history[1][0] - record.history[0][0]
        reach = 0.0
        system = record.system
        for t, phase, _h in record.history[:: max(1, len(record.history) // 200)]:
            s = system.to_state(phase)
            a = system.accelerations([_float(x) for x in s.q], [_float(x) for x in s.q_dot], _float(s.t))
            reach = max(reach, 0.5 * math.sqrt(sum(_float(c) ** 2 for c in a)) * dt * dt)
        if reach > 0.0:
            return reach, f"the step's reach, the largest |a| dt^2/2 over the run (dt = {dt:g} s)"
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    return extent * 2.0**-52, "the binary64 resolution of the motion's extent, extent x 2^-52"


class Inference:
    """The theory a run fits: the node, the precision and its basis, the lines that say why, and a warning (or
    None) where the program names a cheaper theory."""

    __slots__ = ("node", "precision", "basis", "lines", "warning")

    def __init__(self, node, precision, basis, lines, warning):
        self.node, self.precision, self.basis, self.lines, self.warning = node, precision, basis, lines, warning

    def text(self):
        head = [f"the theory: {tree.SHORT[self.node]} ({tree.NODES[self.node].name})",
                f"the precision: {self.precision:.3g} m, {self.basis}"]
        return "\n".join(head + [f"  {line}" for line in self.lines] + ([f"warning: {self.warning}"]
                                                                         if self.warning else []))


def _error(step, extent):
    """The leading correction as a length: its share times the motion's extent."""
    if step.correction is None:
        return None
    return step.correction * (extent or 0.0)


def infer(world, states, precision, basis="given"):
    """The cheapest node of the tree (tree.ORDER) whose every term up to the root has its leading correction, as a
    length over the motion's extent, below `precision` (metres), with the lines that say why."""
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    lines, chosen, errors_of, ruled_out = [], None, {}, []
    for node in tree.ORDER:
        steps = tree.judge(node, states)
        failing = [s for s in steps if s.parent and (s.breaks or (_error(s, extent) or 0.0) >= precision)]
        errors_of[node] = max((math.inf if s.breaks else _error(s, extent) or 0.0 for s in steps if s.parent),
                              default=0.0)
        if failing:
            worst = max(failing, key=lambda s: math.inf if s.breaks else _error(s, extent))
            p = worst.term.parameter
            why = (f"past the radius {p.radius:g} of its expansion" if worst.breaks else
                   f"its correction {worst.correction:.2g} of the motion's {extent:.3g} m is "
                   f"{_error(worst, extent):.2g} m, above the {precision:.2g} m precision")
            ruled_out.append((node, f"not {tree.SHORT[node]}: {p.symbol} reaches {worst.largest:.3g}, so {why}"))
            continue
        chosen = node
        for s in steps:
            if s.largest is None:
                lines.append(f"{tree.SHORT[node]}: {s.term.parameter.symbol} not read")
                continue
            size = _error(s, extent)
            within = "below" if size < precision else "ABOVE"
            lines.append(f"{tree.SHORT[node]}: {s.term.parameter.symbol} ≤ {s.largest:.2g}, so the correction is "
                         f"{'' if s.term.exact else 'of order '}{s.correction:.2g} ({size:.2g} m over "
                         f"{extent:.3g} m), {within} the {precision:.2g} m precision"
                         + (f" [{tree.SHORT[s.child]} to {tree.SHORT[s.parent]}]" if s.parent else
                            " [an idealization within the node" + ("]" if size < precision else
                                                                   ": drop it, the theory stays]")))
        break
    if chosen is None:
        chosen = tree.CORE
        lines.append("no stepped theory holds the run: only the Core Theory, which is only stated")
    lines[:0] = [f"{line}; {tree.SHORT[chosen]} is needed" for _node, line in ruled_out]
    warning = None
    named = tree.NAMES.get(str(getattr(world, "theory", "") or "").lower())
    if named in tree.ORDER and tree.ORDER.index(named) < tree.ORDER.index(chosen):
        warning = (f"the program names {tree.SHORT[named]}, cheaper than {tree.SHORT[chosen]}: it accepts an error "
                   f"of {errors_of[named]:.2g} m, above the {precision:.2g} m precision")
    return Inference(chosen, precision, basis, lines, warning)


def walk_lines(node, states):
    """The walk from `node` to the root as lines (tree.walk), its refusal raised as RegimeError (A19.7)."""
    return [step.line() for step in tree.walk(node, states)]


def for_program(path, precision=None):
    """(Inference, checked): check and run a program, read its states and infer its theory."""
    from simulation.language import action, pipeline, principles, run as language_run
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path))
    if checked.errors or checked.form is None:
        return None, checked
    form, world = action.through(checked.form)
    if isinstance(world, str):
        world = principles.world_of(text, path)
    result = language_run.run(form)
    states = states_of(world, result.scene, result.names)
    if precision is None:
        precision, basis = precision_of(result.scene, result.names, states)
    else:
        basis = "given on the command line"
    return infer(world, states, precision, basis), checked


def table(rows):
    """Rows of cells as aligned columns, two spaces apart."""
    rows = [[str(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in rows if i < len(r)) for i in range(max(len(r) for r in rows))]
    return "\n".join("  ".join(c.ljust(widths[i]) for i, c in enumerate(r)).rstrip() for r in rows)


def validity_map(scene, world):
    """The validity map of a run (milestone A4): each stretch of the world's run in one theory, with its margin at
    the stretch's end, and each handover's crossing, edge, parameter, correction, share, margins and state map."""
    record = scene.lagrangian_component().records.get("world") if scene is not None else None
    if record is None:
        return "map: no action world"
    if not record.validity:  # one theory throughout: each subsystem's fixed place and the couplings
        from simulation.language import principles
        return "\n".join(principles.subsystem_lines(world, scene)) if (world.subsystems or record.ledger) else \
            f"map: one theory throughout, {world.theory}; no handover (a world of `theory adaptive` hands over)"
    who = ",".join(p.name for p in world.particles) or "world"
    rows, start = [["subsystem", "theory", "from s", "to s", "margin at end"]], 0.0
    for k, (t, theory, margin) in enumerate(record.validity):
        last = k == len(record.validity) - 1
        if last or record.validity[k + 1][1] != theory:
            rows.append([who, theory, f"{start:.6g}", f"{t:.6g}",
                         "no term read" if margin == math.inf else f"{margin:.4g}"])
            start = t
    lines = [table(rows)]
    for h in record.handovers:
        m0, m1 = h["margins"]
        lines.append(table([
            ["crossing", f"t {h['t']:.6g} s", f"step {h['step'][0]:.6g}..{h['step'][1]:.6g} s", "estimate"],
            ["edge", f"{h['from']} -> {h['to']}", f"{h['symbol'] or '-'} {h['beta']:.4g}" if h["symbol"] else "-", ""],
            ["correction", f"{h['correction']:.4g}" if h["correction"] is not None else "-", f"share {h['share']:g}",
             f"margin {m0:.4g} -> {m1:.4g}"],
            ["map", h["map"], f"p x {1.0 / math.sqrt(1.0 - h['beta'] ** 2):.6g}" if h["to"] == tree.SPECIAL
             else "", ""]]))
    return "\n".join(lines)


def map_for_program(path):
    """(text, checked): check and run a program, and its validity map."""
    from simulation.language import action, pipeline, principles, run as language_run
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path))
    if checked.errors or checked.form is None:
        return None, checked
    form, world = action.through(checked.form)
    if isinstance(world, str):
        world = principles.world_of(text, path)
    result = language_run.run(form)
    return validity_map(result.scene, world), checked


def _with_theory(form, theory):
    """The form with its action world's theory replaced (a world of the action's rows), or None where it has none."""
    import json
    from dataclasses import replace
    from simulation.language import form as F
    calls = list(form.calls)
    for k, call in enumerate(calls):
        if call.method != "add_action_system":
            continue
        build = call.args["system"].value
        world = json.loads(build.args["text"].text)
        world["theory"] = theory
        text = F.Text(json.dumps(world))
        system = F.Argument(F.Build(build.builder, dict(build.args, text=text)))
        calls[k] = replace(call, args=dict(call.args, system=system))
        return replace(form, calls=tuple(calls))
    return None


def _track(scene):
    """[(t, [place per particle])] of the action world's run, floats."""
    record = scene.lagrangian_component().records["world"]
    system, out = record.system, []
    for t, phase, _h in record.history:
        s = system.to_state(phase)
        q = [_float(x) for x in s.q]
        out.append((t, [[_float(c) for c in (x.components if hasattr(x, "components") else (x,))]
                        for x in system.places_of(q, _float(s.t), system.p(False))]))
    return out


def _apart(a, b):
    """The largest distance between the same particle's places in two runs, over their common samples (m)."""
    worst = 0.0
    for (_t, xs), (_u, ys) in zip(a, b):
        for x, y in zip(xs, ys):
            worst = max(worst, math.sqrt(sum((p - q) ** 2 for p, q in zip(x, y))))
    return worst


def verify_for_program(path, precision=None):
    """(text, checked): run the program in every candidate theory the engine steps it in (an action world: Newtonian
    and special-relativistic; a Scene body: Newtonian alone), measure each neighbour pair's largest distance apart, and
    pick the lowest theory whose measured difference from the next is within the precision; the estimated model error
    (infer's, the leading corrections times the extent) beside the measured one."""
    from simulation.language import action, pipeline, principles, run as language_run
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    checked = pipeline.check(text, file=str(path))
    if checked.errors or checked.form is None:
        return None, checked
    form, world = action.through(checked.form)
    if isinstance(world, str):
        world = principles.world_of(text, path)
    base = language_run.run(form)
    states = states_of(world, base.scene, base.names)
    if precision is None:
        precision, basis = precision_of(base.scene, base.names, states)
    else:
        basis = "given"
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    candidates = [tree.NEWTONIAN, tree.SPECIAL]
    runs = {}
    for theory in candidates:
        varied = _with_theory(form, theory)
        if varied is not None:
            runs[theory] = _track(language_run.run(varied).scene)
    rows = [["theory", "stepped", "measured m", "estimated m", "vs"]]
    chosen = None
    for k, theory in enumerate(candidates):
        upper = candidates[k + 1] if k + 1 < len(candidates) else None
        steps = tree.judge(theory, states)
        estimate = max((_error(s, extent) or 0.0 for s in steps if s.parent and s.term.parameter.key == "v/c"),
                       default=0.0)
        measured = (_apart(runs[theory], runs[upper]) if theory in runs and upper in runs else None)
        rows.append([tree.SHORT[theory], "yes" if theory in runs or (theory == tree.NEWTONIAN) else "no",
                     "-" if measured is None else f"{measured:.3g}", f"{estimate:.3g}" if upper else "-",
                     tree.SHORT[upper] if upper else "-"])
        if chosen is None and (theory in runs or theory == tree.NEWTONIAN):
            if measured is not None and measured <= precision:
                chosen = theory
            elif measured is None and (upper not in runs):
                chosen = theory  # no stepped neighbour above: the lowest stepped theory, by its estimate alone
    lines = [table(rows), "observable  each particle's place over the run (momenta and energies differ apart from it)",
             f"precision  {precision:.3g} m  {basis}",
             f"chosen     {tree.SHORT[chosen] if chosen else 'none stepped'}"
             + ("  (by measurement)" if chosen in runs and len(runs) > 1 else "  (by estimate: no stepped neighbour)")]
    return "\n".join(lines), checked
