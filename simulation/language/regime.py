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
from simulation.language.table import columns, keys, num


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
            if getattr(system, "ideal_values", None) is not None:  # decision I2: each ideal part's small parameter
                rows[-1].update({"ideal." + k: x for k, x in system.ideal_values(q, v, tf).items()})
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
    pulls = _pair_pulls(world, scene, names)  # Tier 5 (decision A7.3): each body's |U|/m from the others, per sample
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
            if body_id in pulls:  # decision A7.3: the weak-field edge reads the pull of the other bodies, sum G m_j / r_ij
                found = pulls[body_id]
                k = min(range(len(found)), key=lambda i: abs(found[i][0] - t))
                row["potential"] = row["potential"] + found[k][1]
            states.append(row)
    return states


def _pair_pulls(world, scene, names, most=400):
    """{body id: [(t, sum over the others of G m_j / r_ij, the largest such m_j)]} for the bodies in Tier 5's
    gravitation (decision A7.3), at most `most` samples each; {} where the world has no gravitation between bodies."""
    from simulation.language import action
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
            except ZeroDivisionError:  # Coulomb's R = c |v| at rest has no derivative (A19.10): no reach read there
                continue
            reach = max(reach, 0.5 * math.sqrt(sum(_float(c) ** 2 for c in a)) * dt * dt)
        if reach > 0.0:
            return reach, f"step reach max |a| dt²/2, dt = {dt:g} s"
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    return extent * 2.0**-52, "binary64 resolution, extent × 2^-52"


class Inference:
    """The theory a run fits: the node, the precision and its basis, one row a term (the edge or idealization, the
    parameter, its largest value, the correction and its error in metres), the cheaper nodes ruled out, and a warning
    (or None) where the program names a cheaper theory."""

    __slots__ = ("node", "precision", "basis", "rows", "ruled_out", "warning")

    def __init__(self, node, precision, basis, rows, ruled_out, warning):
        self.node, self.precision, self.basis = node, precision, basis
        self.rows, self.ruled_out, self.warning = rows, ruled_out, warning

    @property
    def lines(self):
        """The rows and the ruled-out nodes as short lines: `not N: p = x`, `edge: p ≤ x, error e m`."""
        out = [f"not {name}: {p} reaches {num(x, 3)}" for name, p, x, _why in self.ruled_out]
        return out + [f"{edge}: {p} ≤ {num(x)}, error {num(e)} m" for edge, p, x, _c, e in self.rows]

    def text(self):
        out = keys([("theory", tree.SHORT[self.node]), ("precision", f"{num(self.precision)} m  ({self.basis})")])
        if self.rows:
            out += columns(("edge", "param", "max", "correction", "error"),
                           [(edge, p, num(x), num(c), f"{num(e)} m") for edge, p, x, c, e in self.rows])
        if self.ruled_out:
            out += columns(("ruled out", "param", "max", "why"),
                           [(name, p, num(x), why) for name, p, x, why in self.ruled_out])
        if self.warning:
            out += keys([("warning", self.warning)])
        return "\n".join(out)


def _error(step, extent):
    """The leading correction as a length: its share times the motion's extent."""
    if step.correction is None:
        return None
    return step.correction * (extent or 0.0)


def infer(world, states, precision, basis="given"):
    """The cheapest node of the tree (tree.ORDER) whose every term up to the root has its leading correction, as a
    length over the motion's extent, below `precision` (metres)."""
    extent = max((s.get("extent") or 0.0 for s in states), default=0.0)
    rows, chosen, errors_of, ruled_out = [], None, {}, []
    for node in tree.ORDER:
        steps = tree.judge(node, states)
        failing = [s for s in steps if s.parent and (s.breaks or (_error(s, extent) or 0.0) >= precision)]
        errors_of[node] = max((math.inf if s.breaks else _error(s, extent) or 0.0 for s in steps if s.parent),
                              default=0.0)
        if failing:
            worst = max(failing, key=lambda s: math.inf if s.breaks else _error(s, extent) or 0.0)
            p = worst.term.parameter
            why = (f"> radius {num(p.radius)}" if worst.breaks else
                   f"error {num(_error(worst, extent))} m > {num(precision)} m")
            ruled_out.append((tree.SHORT[node], p.symbol, worst.largest, why))
            continue
        chosen = node
        for s in steps:
            if s.largest is None:
                continue  # a parameter the run does not read says nothing
            edge = (f"{tree.SHORT[s.child]}→{tree.SHORT[s.parent]}" if s.parent else f"{tree.SHORT[node]} (ideal.)")
            rows.append((edge, s.term.parameter.symbol, s.largest, s.correction, _error(s, extent)))
        break
    if chosen is None:
        chosen = tree.CORE
    warning = None
    for s in tree.judge_ideal(states):  # decision I2: the ideal parts' edges, rigid to Newtonian
        error = _error(s, extent)
        rows.append((f"{tree.SHORT[s.child]}→{tree.SHORT[s.parent]}", s.term.parameter.symbol, s.largest, s.correction,
                     error))
        if error is not None and error >= precision:
            warning = (f"the ideal part's {s.term.parameter.symbol} errs by {num(error)} m > {num(precision)} m; "
                       "theory --verify runs its resolved form")
    named = tree.NAMES.get(str(getattr(world, "theory", "") or "").lower())
    if named in tree.ORDER and tree.ORDER.index(named) < tree.ORDER.index(chosen):
        warning = (f"program names {tree.SHORT[named]}; error {num(errors_of[named])} m > {num(precision)} m")
    return Inference(chosen, precision, basis, rows, ruled_out, warning)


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
        basis = "given"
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
    rows = [["subsystem", "theory", "from s", "to s", "margin at end", "model error"]]
    share = getattr(record.system, "share", None)
    by = {}
    for t, name, theory, margin, symbol in record.validity:
        by.setdefault(name, []).append((t, theory, margin, symbol))
    for name, entries in by.items():
        start, least, least_symbol = 0.0, math.inf, None
        for k, (t, theory, margin, symbol) in enumerate(entries):
            if margin < least:
                least, least_symbol = margin, symbol
            if k == len(entries) - 1 or entries[k + 1][1] != theory:
                # item 72: the stretch's model error, its first omitted term at its largest, share / least margin
                error = "-" if least == math.inf or not share else \
                    f"{share / least:.3g} ({least_symbol}, first omitted term)"
                rows.append([name, theory, f"{start:.6g}", f"{t:.6g}",
                             "no term read" if margin == math.inf else f"{margin:.4g} ({symbol})", error])
                start, least, least_symbol = t, math.inf, None
    lines = [table(rows)]
    for h in record.handovers:
        m0, m1 = h["margins"]
        e0, e1 = h["energy"]
        lines.append(table([
            ["crossing", f"{h['subsystem']} at t {h['t']:.6g} s", f"step {h['step'][0]:.6g}..{h['step'][1]:.6g} s",
             "estimate"],
            ["edge", f"{h['from']} -> {h['to']}", f"{h['symbol'] or '-'} {h.get('value', h['beta']):.4g}" if h["symbol"] else "-", ""],
            ["correction", f"{h['correction']:.4g}" if h["correction"] is not None else "-", f"share {h['share']:g}",
             f"margin {m0:.4g} -> {m1:.4g}"],
            ["map", h["map"], "p x 1", f"v x {h['v_after'] / h['v_before']:.6g}" if h["v_before"] else ""],
            ["H", f"{e0:.6g} -> {e1:.6g} J", f"jump {e1 - e0:.4g} J",
             f"{abs(e1 - e0) / h['kinetic']:.4g} of p^2/2m (the edge's model error)" if h.get("kinetic") else ""]]))
    lines += coupling_lines(record, world)
    return "\n".join(lines)


def _kinetic(p, masses, axes):
    """sum |p_k|^2/(2 m_k), the Newtonian kinetic energy of the momenta (J): the scale an energy drift is read on."""
    return sum(sum(p[k * axes + i] ** 2 for i in range(axes)) / (2.0 * m) for k, m in enumerate(masses))


def coupling_lines(record, world):
    """A4: each row that joins particles of an adaptive world (a coupling), its place on the grid, the lowest common
    ancestor of the particles' places over the run, and the balance across it: Newton's third law from the row's
    translation symmetry (the sum of its forces over the particles, worst share of its largest force), the momentum
    each particle takes through it (the impulse, by the trapezoid over the Scene's steps), the total momentum against
    the outside rows' impulse, and H within each stretch between handovers. Lines, or [] without a coupling."""
    from physics.theories import grid
    system = record.system
    if system.term_forces is None or len(world.particles) < 2:
        return []
    names = [p.name for p in world.particles]
    axes = system.world["axes"]
    par = system.p(False)
    masses = [abs(_float(getattr(par, m))) for m in system.masses]
    labels = [t.label for t in world.terms if t.kind == "potential"] if hasattr(world, "terms") else []
    samples = []
    for t, phase, h in record.history:
        q = [_float(x) for x in phase.q]
        samples.append((t, q, [_float(x) for x in phase.p], system.term_forces(q, _float(phase.t)), _float(h)))
    n = len(samples[0][3])
    joins = []
    for r in range(n):
        on = {i // axes for _t, _q, _p, f, _h in samples for i, x in enumerate(f[r]) if x != 0.0}
        if len(on) >= 2:
            joins.append((r, sorted(on)))
    if not joins:
        return []
    theories = {name: {tree.NEWTONIAN} for name in names}
    for _t, name, theory, _m, _s in record.validity:
        theories[name].add(theory)
    lines = []
    impulse = [[0.0] * len(samples[0][1]) for _ in range(n)]
    for (t0, _q0, _p0, f0, _), (t1, _q1, _p1, f1, _) in zip(samples, samples[1:]):
        for r in range(n):
            for i in range(len(f0[r])):
                impulse[r][i] += 0.5 * (t1 - t0) * (f0[r][i] + f1[r][i])
    for r, on in joins:
        tops = [max(theories[names[k]], key=lambda x: tree.NODES[x].rank or 0) for k in on]
        place = grid.lca(grid.Place(tops[0]), grid.Place(tops[1])) if len(tops) > 1 else grid.Place(tops[0])
        worst = 0.0
        for _t, _q, _p, f, _h in samples:
            big = max(abs(x) for x in f[r]) or 1.0
            for i in range(axes):
                worst = max(worst, abs(sum(f[r][k * axes + i] for k in on)) / big)
        label = labels[r] if r < len(labels) else f"row {r}"
        rows = [["coupling", label, "between " + ", ".join(names[k] for k in on),
                 f"at {place.name()} (lowest common ancestor)"],
                ["third law", f"sum of forces {worst:.3g} of the largest", "", ""]]
        for k in on:
            taken = math.sqrt(sum(impulse[r][k * axes + i] ** 2 for i in range(axes)))
            rows.append(["takes", names[k], f"|impulse| {taken:.6g} kg m/s", ""])
        lines.append(table(rows))
    p0, p1 = samples[0][2], samples[-1][2]
    outside = [r for r in range(n) if r not in [j[0] for j in joins]]
    rows = [["balance", "axis", "delta sum p kg m/s", "outside impulse kg m/s", "residual"]]
    for i in range(axes):
        dp = sum(p1[k * axes + i] - p0[k * axes + i] for k in range(len(names)))
        ext = sum(impulse[r][k * axes + i] for r in outside for k in range(len(names)))
        rows.append(["momentum", "xyz"[i], f"{dp:.10g}", f"{ext:.10g}", f"{dp - ext:.3g}"])
    cuts = [0] + [next(j for j, s in enumerate(samples) if s[0] >= h["step"][1]) for h in record.handovers] + \
        [len(samples)]
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 2:
            continue
        span = range(a + 1 if a else a, b)
        hs = [samples[j][4] for j in span]
        if not hs:
            continue
        drift = max(abs(x - hs[0]) for x in hs)
        scale = max(_kinetic(samples[j][2], masses, axes) for j in span) or 1.0
        rows.append(["energy", f"{samples[a][0]:.6g}..{samples[b - 1][0]:.6g} s", f"H {hs[0]:.10g} J",
                     f"drift {drift:.3g} J", f"{drift / scale:.3g} of the largest p^2/2m"])
    lines.append(table(rows))
    return lines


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
    forced = out_of_domain(form, world, result.scene)
    return "\n".join([validity_map(result.scene, world)] + forced), checked


def _with_theory(form, theory, precision=None):
    """The form with its action world's theory replaced (a world of the action's rows), and its precision where one is
    given, or None where it has none."""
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
        if precision is not None:
            world["precision"] = precision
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
            scene = language_run.run(varied).scene
            if "world" in scene.lagrangian_component().records:  # special stepping holds free particles alone (A4)
                runs[theory] = _track(scene)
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
    lines += resolved_lines(path, text, base.scene, states, extent, precision)
    return "\n".join(lines), checked


def resolved_text(path, text):
    """Decision I2: the program with each ideal part's include replaced by the part its `idealization` row names as
    `resolved`, the bindings kept; (text, [(ideal, resolved)]), the list empty where no include names an ideal part."""
    import re
    from simulation.language import expand
    root = Path(__file__).resolve().parents[2]
    swaps, out = [], []
    for line in text.splitlines(keepends=True):
        m = re.match(r"(\s*include\s+)([A-Za-z_][A-Za-z0-9_]*)(.*)", line, re.S)
        found = expand._find_part(m.group(2), Path(path).parent, root) if m else None
        resolved = re.search(r"^\s+resolved\s+([A-Za-z_][A-Za-z0-9_]*)", found.read_text(encoding="utf-8"), re.M) \
            if found else None
        if resolved:
            swaps.append((m.group(2), resolved.group(1)))
            line = m.group(1) + resolved.group(1) + m.group(3)
        out.append(line)
    return "".join(out), swaps


def _named_track(scene):
    """{particle name: [(t, place)]} of the action world's run, floats."""
    record = scene.lagrangian_component().records["world"]
    system = record.system
    names = [p["name"] for p in system.world["particles"]]
    out = {n: [] for n in names}
    for t, phase, _h in record.history:
        s = system.to_state(phase)
        q = [_float(x) for x in s.q]
        for n, x in zip(names, system.places_of(q, _float(s.t), system.p(False))):
            out[n].append((t, [_float(c) for c in (x.components if hasattr(x, "components") else (x,))]))
    return out


def resolved_lines(path, text, scene, states, extent, precision):
    """Decision I2: each ideal part's edge, its error estimated (the leading correction times the motion's extent)
    against the error measured: the resolved form's run, each particle of both forms apart at their common samples."""
    from simulation.language import pipeline, run as language_run
    steps = tree.judge_ideal(states)
    if not steps:
        return []
    changed, swaps = resolved_text(path, text)
    rows = [["edge", "param", "max", "correction", "estimated m"]]
    total = 0.0
    for s in steps:
        e = _error(s, extent) or 0.0
        total += e
        rows.append([s.term.parameter.key.split(".", 1)[1], s.term.parameter.symbol, f"{s.largest:.3g}",
                     f"{s.correction:.3g}", f"{e:.3g}"])
    lines = ["", "ideal parts (rigid to Newtonian)", table(rows)]
    if not swaps:
        return lines + ["resolved   no include names a resolved part"]
    checked = pipeline.check(changed, file=str(path))
    if checked.errors or checked.form is None:
        return lines + [f"resolved   refused: {checked.errors[0] if checked.errors else 'no form'}"]
    ideal, real = _named_track(scene), _named_track(language_run.run(checked.form).scene)
    system = scene.lagrangian_component().records["world"].system
    h = max((i[3] for i in system.impacts), default=None)
    snap = min((i[0] for i in system.impacts if i[3] == h), default=None)  # the ideal run's first impact

    def apart_until(end):
        worst, who = 0.0, None
        for name in ideal:
            if name not in real:
                continue
            for (t, x), (u, y) in zip(ideal[name], real[name]):
                if end is not None and t > end:
                    break
                d = math.sqrt(sum((a - b) ** 2 for a, b in zip(x, y)))
                if d > worst:
                    worst, who = d, (name, t)
        return worst, who

    apart, who = apart_until(None)
    lines += [f"resolved   {', '.join(f'{a} -> {b}' for a, b in swaps)}",
              f"estimated  {total:.3g} m  (sum of the edges' corrections times the extent {extent:.3g} m)",
              f"measured   {apart:.3g} m  (the largest distance apart, {who[0]} at t = {who[1]:.4g} s)" if who else
              "measured   no particle in both forms",
              f"ratio      {apart / total:.3g}" if total and who else "ratio      -"]
    if snap is not None and who:  # decision I8: an impact is a breakdown of the expansion; the edge holds up to it
        before, at = apart_until(snap)
        lines.append(f"to impact  {before:.3g} m  (up to the ideal run's first impact at t = {snap:.4g} s; ratio "
                     f"{before / total:.3g})" if at else f"to impact  -  (the first impact at t = {snap:.4g} s)")
    if who and not apart <= 100.0 * max(extent, total):  # decision I17: a resolved run that left the motion
        lines.append(f"warning    the resolved run left the motion: {apart:.3g} m apart, over 100 times the extent; "
                     "its fastest mode may be past the step's limit of stability: take a shorter step")
    return lines


FORCED_SHARE = 1e-3  # the share a forced world's domain is read at where its program states no precision (A4.6)
FORCED = {"newtonian": tree.NEWTONIAN, "special": tree.SPECIAL, "special_relativistic": tree.SPECIAL}


def _sample(record, phase):
    """[(place, speed)] of each particle at a phase of a record, floats."""
    from simulation.solvers import handover
    system = record.system
    s = system.to_state(phase)
    places, speeds = handover._places_and_speeds(system, [_float(x) for x in s.q], [_float(x) for x in s.q_dot],
                                                 _float(s.t))
    return list(zip(places, speeds))


def out_of_domain(form, world, scene):
    """A4, god mode: where a program forces a theory (`theory newtonian` or `theory special`), each particle's
    stretches of the run outside that theory's domain (its margin at or below 1, read each step at the program's
    `precision`, else FORCED_SHARE), and the error accepted there, measured against the same program run as
    `theory adaptive` at the same share: the largest distance apart of the particle's places and the largest
    difference of its speeds within each stretch. Lines, or [] where the world is adaptive or not an action world."""
    from simulation.solvers import handover
    from simulation.language import run as language_run
    if isinstance(world, str) or world is None or getattr(world, "theory", None) not in FORCED or scene is None:
        return []
    record = scene.lagrangian_component().records.get("world")
    if record is None or record.validity:
        return []
    node = FORCED[world.theory]
    share = world.precision if world.precision is not None else FORCED_SHARE
    basis = "given" if world.precision is not None else "default"
    names = [p.name for p in world.particles] or ["world"]
    start = handover._start_places(record)
    per = []  # each sample: [(margin, symbol)] a particle
    for _t, phase, _h in record.history:
        row = []
        for reading in handover.readings(record.system, phase, start):
            m, bound = handover.margin(node, reading, share)
            row.append((m, bound.term.parameter.symbol if bound else None))
        per.append(row)
    stretches = []  # (particle index, first sample, last sample)
    for k in range(len(names)):
        first = None
        for i, row in enumerate(per):
            out = k < len(row) and row[k][0] <= 1.0
            if out and first is None:
                first = i
            if first is not None and (not out or i == len(per) - 1):
                stretches.append((k, first, i if out else i - 1))
                first = None
    head = f"domain  {tree.SHORT[node]} forced; share {share:g} ({basis})"
    if not stretches:
        least = min((r[0] for row in per for r in row), default=math.inf)
        return [head, f"domain  holds throughout; least margin {least:.4g}"]
    adaptive = language_run.run(_with_theory(form, "adaptive", share)).scene
    other = adaptive.lagrangian_component().records["world"]
    rows = [["subsystem", "outside", "from s", "to s", "least margin", "places apart m", "speeds apart m/s"]]
    for k, a, b in stretches:
        apart = speeds = 0.0
        for i in range(a, b + 1):
            if i >= len(other.history):
                break
            mine, theirs = _sample(record, record.history[i][1]), _sample(other, other.history[i][1])
            apart = max(apart, math.dist(mine[k][0], theirs[k][0]))
            speeds = max(speeds, abs(mine[k][1] - theirs[k][1]))
        least = min(per[i][k] for i in range(a, b + 1))
        rows.append([names[k], tree.SHORT[node], f"{record.history[a][0]:.6g}", f"{record.history[b][0]:.6g}",
                     f"{least[0]:.4g} ({least[1]})", f"{apart:.4g}", f"{speeds:.4g}"])
    return [head, table(rows), "measured  against `theory adaptive` at the same share, sample by sample"]
