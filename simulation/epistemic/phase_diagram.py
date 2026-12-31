"""The directed phase diagram of a run (`world.py phase`, the sandbox's `show phase_portrait`): one (q, p) panel a
degree of freedom, with the run's path, the flow of the equations on a grid, the fixed points and the separatrices.

- A Scene body gives one panel an axis: q its place on the axis, p = m v on it (v for a body with no mass). The flow
  is the Scene's own acceleration at the sampled state, the body's other axes and the other bodies held at their
  state at the stop. The flow is drawn only where the recorded acceleration is a function of the state: at six of the
  run's samples, the Scene's acceleration at that sample's state is compared with the acceleration the run recorded
  there. A drive, a schedule, noise or a constraint's impulse fails the comparison, and the panel names the
failure.
- An action world gives one panel a coordinate: q the generalized coordinate, p its canonical momentum. The flow is
  Hamilton's equations (q_dot, p_dot) = (dH/dp, -dH/dq), the other coordinates held at their values at the stop.
  A Rayleigh function, a generalized force, a held constraint or an H that changes with t has no flow in (q, p).

A fixed point is a zero of p_dot on q_dot = 0: a saddle where p_dot grows with q, a centre where it falls. The
separatrix through a saddle is its level of the energy, p = p* +- sqrt(2 (E_s - V(q)) / K) with K = d2H/dp2; for a
Scene body V is the potential of the slice, -m times the integral of the acceleration along q, drawn only where the
acceleration does not depend on the velocity.

Every number is read from the Scene, the trace or the action world's record; floats, the nominal values: a figure, with
no enclosure.
"""

from __future__ import annotations

import html
import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from mathematics.geometry.vector import Vector

GRID = (15, 11)  # arrows of the flow across q and p
PATH_POINTS = 1500  # samples of a path drawn at most
CHECKS = 6  # samples where the Scene's acceleration is compared with the recorded one
AGREE = 1e-6  # the relative share within which the two accelerations agree (plus their ranges)
SCAN = 160  # points of the scan for the fixed points along q
MOST_PANELS = 12  # panels of one drawing where none is named


def figure_scene(seconds=None):
    """A Scene for a run made only to be drawn: the nominal values, with no declared error (the diagram states none)."""
    from simulation.scene import Scene

    scene = Scene()
    scene.figure_only = True
    scene.figure_seconds = seconds
    return scene


def _thin(points, most=PATH_POINTS):
    if len(points) <= most:
        return points
    step = (len(points) - 1) / (most - 1)
    return [points[round(k * step)] for k in range(most)]


def _extent(path):
    qs, ps = [q for _, q, _ in path], [p for _, _, p in path]
    q_lo, q_hi, p_lo, p_hi = min(qs), max(qs), min(ps), max(ps)
    dq = (q_hi - q_lo) or max(abs(q_lo), 1.0) * 0.1
    dp = (p_hi - p_lo) or max(abs(p_lo), 1.0) * 0.1
    return [q_lo - 0.12 * dq, q_hi + 0.12 * dq, p_lo - 0.15 * dp, p_hi + 0.15 * dp]


def _grid(box, field):
    nq, np_ = GRID
    arrows = []
    for a in range(nq):
        q = box[0] + (box[1] - box[0]) * (a + 0.5) / nq
        for b in range(np_):
            p = box[2] + (box[3] - box[2]) * (b + 0.5) / np_
            try:
                dq, dp = field(q, p)
            except (ValueError, ArithmeticError, TypeError):  # no flow where the equations fail
                continue
            if math.isfinite(dq) and math.isfinite(dp):
                arrows.append((q, p, dq, dp))
    return arrows


def _fixed(force, lo, hi):
    """Zeros of force(q) on [lo, hi]: (q, "saddle") where it grows, (q, "centre") where it falls."""
    xs = [lo + (hi - lo) * k / SCAN for k in range(SCAN + 1)]
    try:
        fs = [force(x) for x in xs]
    except (ValueError, ArithmeticError, TypeError):
        return []
    top = max(abs(v) for v in fs)
    if top < 1e-12:  # no force along q (a free axis): no fixed point but rounding
        return []
    fs = [0.0 if abs(v) < 1e-9 * top else v for v in fs]
    found = []
    for (a, fa), (b, fb) in zip(zip(xs, fs), zip(xs[1:], fs[1:])):
        if fa == 0.0 and fb == 0.0:
            continue
        if (fa < 0.0 <= fb) or (fa > 0.0 >= fb):
            kind = "saddle" if fa < fb else "centre"
            for _ in range(50):
                m = 0.5 * (a + b)
                if (force(m) < 0.0) == (fa < 0.0):
                    a = m
                else:
                    b = m
            found.append((0.5 * (a + b), kind))
    if len(found) > 6:  # a flat force (no fixed point but rounding): none kept
        return []
    return found


def _separatrix(levels, curve, rest, box):
    """The level curves through each saddle: p = p*(q) +- sqrt(2 (E_s - V(q)) / K(q)), split where they end."""
    lines = []
    for level in levels:
        upper, lower = [], []
        for k in range(161):
            q = box[0] + (box[1] - box[0]) * k / 160
            try:
                v, kk, p0 = curve(q), None, rest(q)
                kk = v[1]
                gap = level - v[0]
            except (ValueError, ArithmeticError, TypeError):
                gap, kk = -1.0, None
            if kk is not None and kk > 0.0 and gap >= 0.0:
                w = math.sqrt(2.0 * gap / kk)
                upper.append((q, p0 + w))
                lower.append((q, p0 - w))
            else:
                for run in (upper, lower):
                    if len(run) > 1:
                        lines.append(run[:])
                upper, lower = [], []
        lines += [run for run in (upper, lower) if len(run) > 1]
    return lines


def _widened(box, fixed, separatrix):
    """The box grown to hold the nearest saddle on each side of the path, any inside, and their separatrices."""
    saddles = [q for q, _, kind in fixed if kind == "saddle"]
    below = [q for q in saddles if q < box[0]]
    above = [q for q in saddles if q > box[1]]
    lo = max(below) if below else box[0]
    hi = min(above) if above else box[1]
    pad = 0.06 * (hi - lo)
    box = [min(box[0], lo - (pad if below else 0.0)), max(box[1], hi + (pad if above else 0.0)), box[2], box[3]]
    ps = [p for line in separatrix for q, p in line if box[0] <= q <= box[1]]
    if ps:
        pad = 0.08 * (max(ps) - min(ps) or 1.0)
        box[2], box[3] = min(box[2], min(ps) - pad), max(box[3], max(ps) + pad)
    return box


def _inside(box, fixed):
    return [f for f in fixed if box[0] <= f[0] <= box[1] and box[2] <= f[1] <= box[3]]


def _marks(record_times, occurrences, path):
    """Each watch's firing as (label, q, p, t) at the path's sample nearest its time."""
    marks = []
    for label, t in occurrences:
        if not path:
            break
        k = min(range(len(path)), key=lambda j: abs(path[j][0] - t))
        marks.append((label, path[k][1], path[k][2], t))
    return marks


def _occurrences(scene, names):
    labels = {id(v): key[1] for key, v in (names or {}).items() if isinstance(key, tuple) and key[0] == "watch"}
    found = []
    for occurrence in scene.occurrences():
        watch = getattr(occurrence, "watch", None)
        window = getattr(occurrence, "window", None)
        if window is None:
            continue
        label = labels.get(id(watch)) or str(getattr(watch, "label", "") or "watch")
        found.append((label, float(window.value)))
    return found


# ---- a Scene body ------------------------------------------------------------------------------------------------


_PROBES = []  # every probe's vectors, alive until the state is put back: a cache keyed by id() never sees an id reused


def _vec_values(val):
    if hasattr(val, "components"):
        return [float(c.value) for c in val.components]
    return [float(val.value)]


def _set(obj, x, v):
    px, pv = obj.particle.x, obj.particle.v
    if hasattr(px, "components"):
        nx = Vector(*(Quantity(c, a.dimension) for c, a in zip(x, px.components)))
    else:
        nx = Quantity(x[0], px.dimension)
    if hasattr(pv, "components"):
        nv = Vector(*(Quantity(c, a.dimension) for c, a in zip(v, pv.components)))
    else:
        nv = Quantity(v[0], pv.dimension)
    made = (nx, nv)
    _PROBES.append(made)
    obj.particle.x = nx
    try:
        obj.particle.v = nv
    except AttributeError:
        pass


def _acceleration(scene, obj):
    acc = scene.acceleration_now(obj.id)
    if hasattr(acc, "components"):
        return [float(c.value) for c in acc.components]
    return [float(acc.value)]


class _Held:
    """The Scene's state at the stop, put back after every probe."""

    def __init__(self, scene, bodies):
        self.scene, self.bodies = scene, bodies
        self.saved = [(b, b.particle.x, b.particle.v) for b in bodies]

    def restore(self):
        for b, x, v in self.saved:
            b.particle.x = x
            try:
                b.particle.v = v
            except AttributeError:
                pass
        _PROBES.clear()


def _state_function(scene, bodies, traces):
    """None where the recorded acceleration is the Scene's at each checked sample's state; else the reason."""
    n = min(len(t.time) for t in traces.values())
    if n < 2:
        return "the run has fewer than two samples"
    held = _Held(scene, bodies)
    try:
        # the first sample is skipped: the recorder reads the acceleration before the first step's pulls are
        # applied, so it holds no recorded acceleration to compare (a world of gravitation, ADAMS_PLANET, is
        # refused by it alone, with the Scene's value 8e-8 m/s^2 against a recorded 0)
        for k in sorted({round(j * (n - 1) / CHECKS) for j in range(1, CHECKS + 1)}):
            for b in bodies:
                tr = traces[b.id]
                _set(b, [tr.column("x", i)[k] for i in range(tr.axes)], [tr.column("v", i)[k] for i in range(tr.axes)])
            for b in bodies:
                tr = traces[b.id]
                now = _acceleration(scene, b)
                for i in range(tr.axes):
                    was, width = tr.column("a", i)[k], tr.radii("a", i)[k]
                    if abs(now[i] - was) > AGREE * max(abs(was), abs(now[i])) + width + 1e-300:
                        return (f"the recorded acceleration of {b.name} at t = {tr.time[k]:.4g} s is not the Scene's "
                                f"at that state ({was:.6g} against {now[i]:.6g} m/s^2): it hangs on t or on the run's "
                                "history (a drive, a schedule, noise or an impulse)")
    except (ValueError, ArithmeticError, TypeError, KeyError, IndexError) as failure:
        return f"the Scene's acceleration cannot be read off the path ({failure})"
    finally:
        held.restore()
    return None


def scene_panels(scene, names=None, flow=True):
    """The panels of every moving Scene body with a trace: one an axis."""
    bodies = [b for b in scene.objects() if not getattr(b, "static", False) and b.id in scene._traces]
    traces = {b.id: scene.trace(b.id) for b in bodies}
    bodies = [b for b in bodies if len(traces[b.id].time) > 1]
    if not bodies:
        return []
    refusal = _state_function(scene, bodies, traces) if flow else None
    occurrences = _occurrences(scene, names)
    panels = []
    for b in bodies:
        tr = traces[b.id]
        m = None if b.mass is None else float(b.mass.value)
        x_end = _vec_values(b.particle.x)
        v_end = _vec_values(b.particle.v)
        for i in range(tr.axes):
            xs, vs, ts = tr.column("x", i), tr.column("v", i), tr.time
            path = _thin([(ts[k], xs[k], (m * vs[k]) if m else vs[k]) for k in range(len(ts))])
            box = _extent(path)
            panel = {"name": f"{b.name} {'xyzw'[i]}", "body": b.id, "q_label": f"{'xyzw'[i]}", "q_unit": "m",
                     "p_label": f"p_{'xyzw'[i]}" if m else f"v_{'xyzw'[i]}", "p_unit": "kg m/s" if m else "m/s",
                     "path": path, "box": box, "field": [], "fixed": [], "separatrix": [], "note": refusal,
                     "marks": _marks(None, occurrences, path),
                     "held": len(bodies) * tr.axes > 1, "canonical": False, "kind": "cartesian"}
            if flow and refusal is None:
                panel["flow"] = (lambda b=b, i=i, m=m, x=x_end, v=v_end, p=panel:
                                 _scene_flow(scene, b, i, m, x, v, p))
            panels.append(panel)
    return panels


def _scene_flow(scene, obj, i, m, x_end, v_end, panel):
    held = _Held(scene, [obj])

    seen, holds = {}, {}  # every acceleration read once; "velocity": whether it holds the velocity at all

    def whole(q, v):
        if holds.get("velocity") is False:
            v = 0.0
        found = seen.get((q, v))
        if found is None:
            x, w = list(x_end), list(v_end)
            x[i], w[i] = q, v
            _set(obj, x, w)
            found = seen[(q, v)] = _acceleration(scene, obj)
        return found

    def accel(q, v):
        return whole(q, v)[i]

    def field(q, p):
        v = p / m if m else p
        return v, (m * accel(q, v)) if m else accel(q, v)

    box = panel["box"]
    try:
        vmax = max(abs(p) for _, _, p in panel["path"]) / (m or 1.0) or 1.0
        holds["velocity"] = not all(
            abs(accel(q, w) - accel(q, 0.0)) <= 1e-9 * (abs(accel(q, 0.0)) + 1e-30)
            for q in (box[0], x_end[i], box[1]) for w in (vmax, -0.5 * vmax))
        others = [b for b in scene.objects() if b is not obj and b.id in scene._traces and not getattr(b, "static", False)]
        still = all(abs(w) < 1e-12 for k, w in enumerate(v_end) if k != i) and all(
            abs(c) < 1e-12 for b in others for c in _vec_values(b.particle.v))

        def at_rest(q):  # A fixed point of the whole system: every other axis unforced at the held state
            found = whole(q, 0.0)
            scale = max(abs(a) for a in found) or 1.0
            return all(abs(a) <= 1e-6 * max(scale, abs(accel(box[0], 0.0)), abs(accel(box[1], 0.0)))
                       for k, a in enumerate(found) if k != i)

        wide = 3.0 * (box[1] - box[0])
        near = []
        if still:  # where anything else moves at the stop, no state of the slice is a fixed point of the whole
            near = [(q, kind) for q, kind in _fixed(lambda q: accel(q, 0.0), box[0] - wide, box[1] + wide)
                    if at_rest(q)]
        fixed = [(q, 0.0, kind) for q, kind in near]
        box = panel["box"] = _widened(box, fixed, [])
        saddles = [q for q, kind in near if kind == "saddle" and box[0] <= q <= box[1]]
        if saddles:  # the slice's potential, where the acceleration holds no velocity
            if not holds["velocity"]:
                lo, hi = min([box[0]] + saddles), max([box[1]] + saddles)
                xs = [lo + (hi - lo) * k / SCAN for k in range(SCAN + 1)]
                fs = [accel(x, 0.0) for x in xs]
                pot = [0.0]
                for k in range(1, len(xs)):
                    pot.append(pot[-1] - 0.5 * (fs[k] + fs[k - 1]) * (xs[k] - xs[k - 1]))
                scale = (m or 1.0) ** 2  # E = p^2 / (2 m) + m V: K = 1 / m, V times m; with no mass p = v

                def curve(q):
                    j = max(0, min(len(xs) - 2, int((q - lo) / (hi - lo) * SCAN)))
                    s = (q - xs[j]) / (xs[j + 1] - xs[j])
                    return ((pot[j] + s * (pot[j + 1] - pot[j])) * scale, 1.0)

                levels = [curve(s)[0] for s in saddles]
                panel["separatrix"] = _separatrix(levels, curve, lambda q: 0.0, box)
                box = panel["box"] = _widened(box, fixed, panel["separatrix"])
        panel["fixed"] = _inside(box, fixed)
        panel["field"] = _grid(box, field)
    except (ValueError, ArithmeticError, TypeError) as failure:
        panel["note"] = f"no flow: the Scene's acceleration fails off the path ({failure})"
        panel["field"] = []
    finally:
        held.restore()
        try:
            scene.acceleration_now(obj.id)  # the step ahead read again at the stop's own state
        except (ValueError, ArithmeticError, TypeError):
            pass


# ---- an action world ---------------------------------------------------------------------------------------------


def _p_unit(dimension):
    """The momentum's unit: the action's (kg m^2/s) over the coordinate's."""
    from mathematics.core.quantity import Dimension

    action = Dimension(2, -1, mass=1)
    return str(action / dimension)


def _action_refusal(system, now):
    if getattr(system, "rayleigh", None) is not None:
        return "a Rayleigh function (dissipation) has no flow of Hamilton's equations in (q, p)"
    if getattr(system, "generalized", None) is not None:
        return "a generalized force with no potential (non-variational) has no flow in (q, p)"
    if getattr(system, "holds", None):
        return "a constraint held by a multiplier has no flow in the free (q, p)"
    try:
        a = system.phase_velocity(list(now.q), list(now.p), now.t)[1]
        b = system.phase_velocity(list(now.q), list(now.p), now.t + 0.37)[1]
    except (ValueError, ArithmeticError, TypeError) as failure:
        return f"Hamilton's equations fail at the stop ({failure})"
    if any(abs(float(x) - float(y)) > 1e-9 * (abs(float(x)) + abs(float(y))) + 1e-300 for x, y in zip(a, b)):
        return "H changes with t (a drive): no one flow in (q, p)"
    return None


def action_panels(record, occurrences=()):
    """Build per-coordinate phase-space panel dictionaries `(q_i, p_i)` with lazy flow samplers for an action run."""
    system, now = record.system, record.phase
    names = list(system.coordinates.names)
    dims = list(system.coordinates.dimensions)
    refusal = _action_refusal(system, now)
    t = now.t
    panels = []
    for i, name in enumerate(names):
        path = _thin([(float(t_), float(ph.q[i]), float(ph.p[i])) for t_, ph, _ in record.history])
        box = _extent(path)
        angle = dims[i] == DIMENSIONLESS
        panel = {"name": name, "q_label": name, "q_unit": "rad" if angle else str(dims[i]),
                 "p_label": f"p_{name}", "p_unit": _p_unit(dims[i]), "path": path, "box": box, "field": [],
                 "fixed": [], "separatrix": [], "note": refusal, "marks": _marks(None, occurrences, path),
                 "held": len(names) > 1, "canonical": True, "kind": "canonical"}
        if refusal is None:
            panel["flow"] = lambda i=i, angle=angle, p=panel: _action_flow(system, now, i, angle, p)
        panels.append(panel)
    return panels


def _action_flow(system, now, i, angle, panel):
    t, base, p_now = now.t, [float(x) for x in now.q], [float(x) for x in now.p]

    def at(x):
        q = list(base)
        q[i] = x
        return q

    def field(q, p):
        ps = list(p_now)
        ps[i] = p
        v, f = system.phase_velocity(at(q), ps, t)
        return float(v[i]), float(f[i])

    def rest(x):
        return float(system.momenta(at(x), [0.0] * len(base), t)[i])

    def curve(x):  # (H at p*, d2H/dp2)
        q = at(x)
        ps = [float(v) for v in system.momenta(q, [0.0] * len(base), t)]
        h0 = float(system.hamiltonian(q, ps, t))
        step = max(abs(ps[i]), 1.0) * 1e-3
        up, down = list(ps), list(ps)
        up[i], down[i] = ps[i] + step, ps[i] - step
        k = (float(system.hamiltonian(q, up, t)) - 2.0 * h0 + float(system.hamiltonian(q, down, t))) / step ** 2
        return h0, k

    def force(x):
        q = at(x)
        return float(system.phase_velocity(q, list(system.momenta(q, [0.0] * len(base), t)), t)[1][i])

    def at_rest(x):  # a fixed point of the whole system: every other coordinate unforced, all at rest
        q = at(x)
        f = [float(v) for v in system.phase_velocity(q, list(system.momenta(q, [0.0] * len(base), t)), t)[1]]
        scale = max(abs(force(box[0])), abs(force(box[1])), max(abs(v) for v in f)) or 1.0
        return all(abs(v) <= 1e-6 * scale for k, v in enumerate(f) if k != i)

    box = panel["box"]
    try:
        reach = 2.0 * math.pi if angle else 3.0 * (box[1] - box[0])
        fixed = [(q, rest(q), kind) for q, kind in _fixed(force, box[0] - reach, box[1] + reach) if at_rest(q)]
        box = _widened(box, fixed, [])
        saddles = [q for q, _, kind in fixed if kind == "saddle" and box[0] <= q <= box[1]]
        if saddles:
            levels = [curve(s)[0] for s in saddles]
            panel["separatrix"] = _separatrix(levels, curve, rest, box)
            box = _widened(box, fixed, panel["separatrix"])
        panel["box"] = box
        panel["fixed"] = _inside(box, fixed)
        panel["field"] = _grid(box, field)
    except (ValueError, ArithmeticError, TypeError) as failure:
        panel["note"] = f"no flow: Hamilton's equations fail off the path ({failure})"
        panel["field"] = []


def equation_panels(scene):
    """Phase panels for general ODE/DAE equation worlds (`scene._equation_worlds`).

    Pairs consecutive differential variables `(v_i, v_{i+1})` when at least two exist, or `(v_0, dv_0/dt)`
    for scalar rate equations, so ODE systems always produce directed phase-space portraits.
    """
    eq_worlds = getattr(scene, "_equation_worlds", None) or {}
    out = []
    for world_name, ew in eq_worlds.items():
        trace = getattr(ew, "trace", None) or []
        names = list(getattr(ew, "diff", None) or ())
        if len(trace) < 2 or not names:
            v_names = list(getattr(ew, "vars", None) or ())
            if v_names and hasattr(ew, "quantity"):
                pts = []
                for idx, vn in enumerate(v_names):
                    try:
                        val = float(ew.quantity(vn).value)
                        if math.isfinite(val):
                            pts.append((float(idx), float(idx), val))
                    except Exception:  # noqa: BLE001
                        continue
                if len(pts) == 1:
                    pts.append((1.0, 1.0, pts[0][2]))
                if len(pts) >= 2:
                    out.append({
                        "name": f"{world_name} equilibrium",
                        "body": None,
                        "q_label": "variable index",
                        "p_label": str(v_names[-1]),
                        "q_unit": "1",
                        "p_unit": "1",
                        "path": pts,
                        "box": _extent(pts),
                        "field": [],
                        "fixed": [],
                        "separatrix": [],
                        "marks": [],
                        "note": f"algebraic equilibrium from {world_name}",
                    })
            continue
        ts = [float(row[0]) for row in trace]
        cols = [[float(row[1][i]) for row in trace] for i in range(len(names))]
        if len(names) >= 2:
            for idx in range(len(names) - 1):
                q_vals, p_vals = cols[idx], cols[idx + 1]
                path = _thin(list(zip(ts, q_vals, p_vals)))
                box = _extent(path)
                out.append({
                    "name": f"{names[idx]} vs {names[idx + 1]}",
                    "body": None,
                    "q_label": names[idx],
                    "p_label": names[idx + 1],
                    "q_unit": "1",
                    "p_unit": "1",
                    "path": path,
                    "box": box,
                    "field": [],
                    "fixed": [],
                    "separatrix": [],
                    "marks": [],
                    "note": f"coupled ODE trajectory from {world_name}",
                })
        else:
            q_vals = cols[0]
            rates = []
            for k in range(len(ts)):
                lo = max(0, k - 1)
                hi = min(len(ts) - 1, k + 1)
                dt = ts[hi] - ts[lo]
                rates.append((q_vals[hi] - q_vals[lo]) / dt if dt > 0.0 else 0.0)
            path = _thin(list(zip(ts, q_vals, rates)))
            box = _extent(path)
            out.append({
                "name": f"{names[0]} phase",
                "body": None,
                "q_label": names[0],
                "p_label": f"d({names[0]})/dt",
                "q_unit": "1",
                "p_unit": "1/s",
                "path": path,
                "box": box,
                "field": [],
                "fixed": [],
                "separatrix": [],
                "marks": [],
                "note": f"scalar ODE trajectory from {world_name}",
            })
    return out


def field_panels(scene):
    """Spatial/MC phase-portrait panels for FieldEquations, FieldWorld, FieldEnsemble, and GaugeEnsemble."""
    fw_map = getattr(scene, "_field_worlds", None) or {}
    out = []
    for world_name, fw in fw_map.items():
        # 1. GaugeEnsemble (Wilson U(1)/Z(N)/SU(2)/SU(3) lattice Monte Carlo action history)
        actions = list(getattr(fw, "actions", None) or ())
        if actions and len(actions) >= 2:
            vals = [float(a) for a in actions]
            diffs = [vals[min(len(vals) - 1, k + 1)] - vals[max(0, k - 1)] for k in range(len(vals))]
            pts = _thin([(float(k), vals[k], diffs[k]) for k in range(len(vals))])
            out.append({
                "name": f"{world_name} gauge MC",
                "body": None,
                "q_label": "action",
                "p_label": "d_action",
                "q_unit": "1",
                "p_unit": "1",
                "path": pts,
                "box": _extent(pts),
                "field": [],
                "fixed": [],
                "separatrix": [],
                "marks": [],
                "note": f"lattice gauge Monte Carlo chain ({len(vals)} sweeps)",
            })
            continue

        # 2. FieldWorld (variational Lagrangian density field evolution: fw.f and fw.v)
        f_arr = getattr(fw, "f", None)
        v_arr = getattr(fw, "v", None)
        comps = list(getattr(fw, "components", None) or ())
        n_cells = int(getattr(fw, "N", 0) or 0)
        if f_arr is not None and len(f_arr) >= 4 and n_cells >= 4:
            u_vals = [float(x) for x in list(f_arr)[:n_cells]]
            grid = getattr(fw, "grid", None)
            dx = float(getattr(grid, "dx", 1.0) or 1.0)
            c0 = comps[0] if comps else str(world_name)
            if v_arr is not None and len(v_arr) >= n_cells:
                p_vals = [float(x) for x in list(v_arr)[:n_cells]]
                p_lbl, p_unit = f"d({c0})/dt", "1/s"
            else:
                p_vals = [
                    (u_vals[min(n_cells - 1, k + 1)] - u_vals[max(0, k - 1)]) / (2.0 * dx)
                    for k in range(n_cells)
                ]
                p_lbl, p_unit = f"d({c0})/dx", "1/m"
            # If Euclidean FieldEnsemble has meas history, prefer non-flat spatial or sweep trace
            meas = getattr(fw, "meas", None)
            if v_arr is None and meas is not None and len(meas) >= 4:
                m_vals = [float(x) for x in list(meas)]
                m_diff = [m_vals[min(len(m_vals) - 1, k + 1)] - m_vals[max(0, k - 1)] for k in range(len(m_vals))]
                pts = _thin([(float(k), m_vals[k], m_diff[k]) for k in range(len(m_vals))])
                out.append({
                    "name": f"{c0} Euclidean MC",
                    "body": None,
                    "q_label": f"<{c0}^2>",
                    "p_label": "delta",
                    "q_unit": "1",
                    "p_unit": "1",
                    "path": pts,
                    "box": _extent(pts),
                    "field": [],
                    "fixed": [],
                    "separatrix": [],
                    "marks": [],
                    "note": f"Euclidean path-integral Monte Carlo ({len(m_vals)} sweeps)",
                })
                continue
            xs = [k * dx for k in range(n_cells)]
            f_full = [float(x) for x in list(f_arr)]
            v_full = [float(x) for x in list(v_arr)] if v_arr is not None else []
            n_comp = max(1, len(comps))
            for ci in range(n_comp):
                start_i = ci * n_cells
                end_i = start_i + n_cells
                if end_i > len(f_full):
                    break
                cname = comps[ci] if ci < len(comps) else f"{world_name}[{ci}]"
                cu_vals = f_full[start_i:end_i]
                if len(v_full) >= end_i:
                    cp_vals = v_full[start_i:end_i]
                    cp_lbl, cp_unit = f"d({cname})/dt", "1/s"
                else:
                    cp_vals = [
                        (cu_vals[min(n_cells - 1, k + 1)] - cu_vals[max(0, k - 1)]) / (2.0 * dx)
                        for k in range(n_cells)
                    ]
                    cp_lbl, cp_unit = f"d({cname})/dx", "1/m"
                path = _thin(list(zip(xs, cu_vals, cp_vals)))
                out.append({
                    "name": f"{cname} field phase",
                    "body": None,
                    "q_label": cname,
                    "p_label": cp_lbl,
                    "q_unit": "1",
                    "p_unit": cp_unit,
                    "path": path,
                    "box": _extent(path),
                    "field": [],
                    "fixed": [],
                    "separatrix": [],
                    "marks": [],
                    "note": f"spatial field phase snapshot at t = {float(getattr(fw, 't', 0.0)):.4g} s",
                })
            # Also emit (q, p) panels for every coupled moving body inside the FieldWorld
            fw_bodies = list(getattr(fw, "bodies", None) or ())
            fw_states = list(getattr(fw, "states", None) or ())
            fw_times = list(getattr(fw, "times", None) or ())
            fw_axes = int(getattr(fw, "axes", 1) or 1)
            if fw_bodies and len(fw_times) >= 2 and len(fw_states) == len(fw_times):
                axis_labels = "xyzw"
                for bi, body in enumerate(fw_bodies):
                    bname = str(getattr(body, "name", f"body{bi}"))
                    bmass = float(getattr(body, "mass", 1.0) or 1.0)
                    for ax in range(fw_axes):
                        col = bi * fw_axes + ax
                        if col >= len(fw_states[0][0]) or col >= len(fw_states[0][1]):
                            continue
                        qs = [float(st[0][col]) for st in fw_states]
                        ps = [bmass * float(st[1][col]) for st in fw_states]
                        if max(qs) - min(qs) < 1e-12 and max(ps) - min(ps) < 1e-12:
                            continue
                        bpath = _thin(list(zip((float(tv) for tv in fw_times), qs, ps)))
                        albl = axis_labels[ax] if ax < 4 else f"q{ax}"
                        out.append({
                            "name": f"{bname} {albl}",
                            "body": bname,
                            "q_label": albl,
                            "p_label": f"p_{albl}",
                            "q_unit": "m",
                            "p_unit": "kg m/s",
                            "path": bpath,
                            "box": _extent(bpath),
                            "field": [],
                            "fixed": [],
                            "separatrix": [],
                            "marks": [],
                            "note": "coupled body in variational FieldWorld",
                        })
            continue

        # 3. FieldEquations (method-of-lines PDE: fw.y)
        y_vec = list(getattr(fw, "y", None) or ())
        if not comps or n_cells < 4 or len(y_vec) < n_cells:
            continue
        grid = getattr(fw, "grid", None)
        dx = float(getattr(grid, "dx", 1.0) or 1.0)
        u_vals = [float(v) for v in y_vec[:n_cells]]
        has_rate = len(y_vec) >= 2 * n_cells
        if has_rate:
            p_vals = [float(v) for v in y_vec[n_cells : 2 * n_cells]]
            p_lbl, p_unit = f"d({comps[0]})/dt", "1/s"
        else:
            p_vals = [
                (u_vals[min(n_cells - 1, k + 1)] - u_vals[max(0, k - 1)]) / (2.0 * dx)
                for k in range(n_cells)
            ]
            p_lbl, p_unit = f"d({comps[0]})/dx", "1/m"
        xs = [k * dx for k in range(n_cells)]
        path = _thin(list(zip(xs, u_vals, p_vals)))
        box = _extent(path)
        out.append({
            "name": f"{comps[0]} field phase",
            "body": None,
            "q_label": comps[0],
            "p_label": p_lbl,
            "q_unit": "1",
            "p_unit": p_unit,
            "path": path,
            "box": box,
            "field": [],
            "fixed": [],
            "separatrix": [],
            "marks": [],
            "note": f"spatial field phase snapshot at t = {float(getattr(fw, 't', 0.0)):.4g} s",
        })
    return out


def general_solver_panels(scene):
    """Phase-space diagnostic panels for general solver adapters (`scene._general_solvers`)."""
    gs_map = getattr(scene, "_general_solvers", None) or {}
    out = []
    for name, gs in gs_map.items():
        trace = list(getattr(gs, "trace", None) or ())
        if len(trace) < 2:
            continue
        q_lbl, p_lbl, q_unit, p_unit = getattr(gs, "labels", ("q", "p", "1", "1"))
        path = _thin([(float(t), float(q), float(p)) for t, q, p in trace])
        box = _extent(path)
        out.append({
            "name": f"{name} ({getattr(gs, 'kind', 'solver')})",
            "body": None,
            "q_label": q_lbl,
            "p_label": p_lbl,
            "q_unit": q_unit,
            "p_unit": p_unit,
            "path": path,
            "box": box,
            "field": [],
            "fixed": [],
            "separatrix": [],
            "marks": [],
            "note": f"general pure-Python solver trajectory ({getattr(gs, 'kind', 'solver')})",
        })
    return out


def prescribed_panels(scene) -> list:
    """Phase panels `(q_i, v_i)` sampled along each prescribed Tier 1 curve/path."""
    prescribed = getattr(scene, "_prescribed", None) or {}
    if not prescribed:
        return []
    t_end_obj = getattr(scene, "_time", None)
    t_end = float(getattr(t_end_obj, "value", t_end_obj) or 0.0)
    if not math.isfinite(t_end) or t_end <= 0.0:
        t_end = 1.0
    from mathematics.core.quantity import SECOND
    out = []
    n_samples = 160
    for name, pp in prescribed.items():
        path_obj = getattr(pp, "path", None)
        state_fn = getattr(path_obj, "state", None)
        if not callable(state_fn):
            continue
        ts, xs, vs = [], [], []
        for k in range(n_samples + 1):
            tk = t_end * k / n_samples
            try:
                st = state_fn(Quantity(tk, SECOND))
            except Exception:  # noqa: BLE001
                continue
            if isinstance(st, tuple) and len(st) >= 2:
                pos, vel = st[0], st[1]
            else:
                pos = getattr(st, "r", None)
                if pos is None:
                    pos = getattr(st, "x", None)
                if pos is None:
                    pos = getattr(st, "position", None)
                vel = getattr(st, "v", None)
                if vel is None:
                    vel = getattr(st, "velocity", None)
            if pos is None or vel is None:
                continue
            pv = _vec_values(pos)
            vv = _vec_values(vel)
            if len(pv) == len(vv) and all(math.isfinite(c) for c in pv + vv):
                ts.append(tk)
                xs.append(pv)
                vs.append(vv)
        if len(ts) < 2:
            continue
        axes = len(xs[0])
        for i in range(axes):
            pts = [(ts[k], xs[k][i], vs[k][i]) for k in range(len(ts))]
            box = _extent(pts)
            lbl = "xyzw"[i] if i < 4 else f"q{i}"
            out.append({
                "name": f"{name} {lbl}",
                "body": None,
                "q_label": lbl,
                "p_label": f"v_{lbl}",
                "q_unit": "m",
                "p_unit": "m/s",
                "path": pts,
                "box": box,
                "field": [],
                "fixed": [],
                "separatrix": [],
                "marks": [],
                "note": "prescribed kinematic curve",
            })
    return out


def held_system_panels(scene) -> list:
    """Phase portraits for held physical systems (Tier 6 rigid rotation, Atom Dirac ladders, WavePlane psi)."""
    held = getattr(scene, "_systems_held", None) or {}
    out = []
    for name, sys_obj in held.items():
        # 1. Atom (Dirac/Bohr energy ladder)
        if getattr(sys_obj, "kind", "") == "atom" or (hasattr(sys_obj, "z") and hasattr(sys_obj, "n_max")):
            try:
                z_num = float(getattr(sys_obj, "z", 1.0))
                n_max = max(2, int(getattr(sys_obj, "n_max", 4)))
                pts = [(float(n), float(n), -13.605693 * (z_num * z_num) / (n * n)) for n in range(1, n_max + 1)]
                out.append({
                    "name": f"{name} energy ladder",
                    "body": None,
                    "q_label": "principal n",
                    "p_label": "E_n",
                    "q_unit": "1",
                    "p_unit": "eV",
                    "path": pts,
                    "box": _extent(pts),
                    "field": [],
                    "fixed": [],
                    "separatrix": [],
                    "marks": [],
                    "note": f"atomic bound-state ladder (Z = {int(z_num)})",
                })
                continue
            except Exception:  # noqa: BLE001
                pass

        # 2. WavePlane / WaveFunction (2D/1D complex wavefunction psi)
        psi = getattr(sys_obj, "psi", None)
        if psi is not None:
            try:
                flat = list(psi)
                if flat and isinstance(flat[0], (list, tuple)):
                    flat = list(flat[len(flat) // 2])
                if len(flat) >= 4:
                    pts = _thin([
                        (float(i), float(complex(z).real), float(complex(z).imag))
                        for i, z in enumerate(flat)
                    ])
                    out.append({
                        "name": f"{name} psi(Re, Im)",
                        "body": None,
                        "q_label": "Re(psi)",
                        "p_label": "Im(psi)",
                        "q_unit": "1",
                        "p_unit": "1",
                        "path": pts,
                        "box": _extent(pts),
                        "field": [],
                        "fixed": [],
                        "separatrix": [],
                        "marks": [],
                        "note": "quantum wavefunction complex phase slice",
                    })
                    continue
            except Exception:  # noqa: BLE001
                pass

        # 3. Rigid-body polhode (omega_1, omega_2, omega_3)
        rec = getattr(sys_obj, "record", None)
        if isinstance(rec, dict) and rec.get("time") and rec.get("omega"):
            ts = rec["time"]
            omegas = rec["omega"]
            if len(ts) >= 2 and len(omegas) >= 2:
                pts12 = _thin([(float(t), float(w[0]), float(w[1])) for t, w in zip(ts, omegas) if len(w) >= 2])
                if len(pts12) >= 2:
                    out.append({
                        "name": f"{name} (omega_1, omega_2)",
                        "body": None,
                        "q_label": "omega_1",
                        "p_label": "omega_2",
                        "q_unit": "rad/s",
                        "p_unit": "rad/s",
                        "path": pts12,
                        "box": _extent(pts12),
                        "field": [],
                        "fixed": [],
                        "separatrix": [],
                        "marks": [],
                        "note": "rigid-body angular-velocity polhode",
                    })
                if len(omegas[0]) >= 3:
                    pts23 = _thin([(float(t), float(w[1]), float(w[2])) for t, w in zip(ts, omegas) if len(w) >= 3])
                    if len(pts23) >= 2:
                        out.append({
                            "name": f"{name} (omega_2, omega_3)",
                            "body": None,
                            "q_label": "omega_2",
                            "p_label": "omega_3",
                            "q_unit": "rad/s",
                            "p_unit": "rad/s",
                            "path": pts23,
                            "box": _extent(pts23),
                            "field": [],
                            "fixed": [],
                            "separatrix": [],
                            "marks": [],
                            "note": "rigid-body angular-velocity polhode",
                        })
    return out


def panels(scene, names=None, pairs=None, flow=True):
    """The panels of a run's Scene: its action worlds' coordinates, its bodies' axes, plus ODE, field, prescribed, and held-system panels."""
    found = []
    occurrences = _occurrences(scene, names)
    component = scene.lagrangian_component()
    for record in (component.records.values() if component is not None else ()):
        if getattr(record, "history", None) and getattr(record.system, "coordinates", None) is not None:
            found += action_panels(record, occurrences)
    found = found + scene_panels(scene, names, flow=flow)
    if not found:
        found = (
            equation_panels(scene)
            + field_panels(scene)
            + general_solver_panels(scene)
            + prescribed_panels(scene)
            + held_system_panels(scene)
        )
    found = chosen(found, pairs)
    for panel in found:
        work = panel.pop("flow", None)
        if work is not None and flow:
            work()
    return found


def principal_panels(found, *, max_modes: int = 2):
    """Build orthogonal canonical principal-mode panels `(Q_k, P_k)` from multi-coordinate panels."""
    from simulation.epistemic import phase_analytics

    groups = {}
    for p in found:
        if p.get("kind") == "principal_mode" or len(p.get("path") or ()) < 4:
            continue
        key = p.get("body") if p.get("body") is not None else ("__canonical__" if p.get("canonical") else None)
        if key is None:
            continue
        groups.setdefault(key, []).append(p)

    out = []
    for key, items in groups.items():
        if len(items) < 2:
            continue
        n = min(len(item["path"]) for item in items)
        if n < 4:
            continue
        ts = [pt[0] for pt in items[0]["path"][:n]]
        if not all(len(it["path"]) == n for it in items):
            continue
        q_rows = [[float(it["path"][k][1]) for it in items] for k in range(n)]
        p_rows = [[float(it["path"][k][2]) for it in items] for k in range(n)]
        pca_info, q_modes, p_modes = phase_analytics.principal_projection(q_rows, p_rows)
        prefix = "canonical" if key == "__canonical__" else str(items[0]["name"]).rsplit(" ", 1)[0]
        q_unit = items[0].get("q_unit", "1")
        p_unit = items[0].get("p_unit", "1")
        count = min(max_modes, len(q_modes))
        for m in range(count):
            ratio = pca_info["explained_variance_ratios"][m]
            path = _thin([(ts[k], q_modes[m][k], p_modes[m][k]) for k in range(n)])
            out.append({
                "name": f"{prefix} Q_{m + 1}",
                "body": None if key == "__canonical__" else key,
                "q_label": f"Q_{m + 1}",
                "p_label": f"P_{m + 1}",
                "q_unit": q_unit,
                "p_unit": p_unit,
                "path": path,
                "box": _extent(path),
                "field": [],
                "fixed": [],
                "separatrix": [],
                "marks": [],
                "note": f"principal canonical mode {m + 1} ({100.0 * ratio:.1f}% variance)",
                "held": True,
                "canonical": True,
                "kind": "principal_mode",
                "variance_ratio": ratio,
            })
    return out


def analyze_panels(found, *, label: str = "", section_q0: float | None = None):
    """Run `phase_analytics.analyze_phase_space` across compatible phase panels."""
    from simulation.epistemic import phase_analytics

    usable = [p for p in found if len(p.get("path") or ()) >= 4]
    if not usable:
        return None
    canonical = [p for p in usable if p.get("canonical")]
    target = canonical if canonical else usable
    n = len(target[0]["path"])
    same = [p for p in target if len(p["path"]) == n]
    ts = [pt[0] for pt in same[0]["path"]]
    q_rows = [[pt[1] for pt in p["path"]] for p in same]
    p_rows = [[pt[2] for pt in p["path"]] for p in same]
    return phase_analytics.analyze_phase_space(
        ts, q_rows, p_rows, label=label or same[0]["name"], section_q0=section_q0
    )


def most_moving(found, most=MOST_PANELS):
    """At most `most` of the panels, preserving order. Prioritizes canonical generalized coordinates
    `(q_i, p_i)` and principal-mode panels `(Q_k, P_k)` ahead of raw Cartesian axis clutter; within
    each tier, axes whose q moves under 5% of their body's widest axis rank last."""
    if len(found) <= most:
        return found

    def span(p):
        qs = [q for _, q, _ in p["path"]]
        return max(qs) - min(qs)

    def p_span(p):
        ps = [v for _, _, v in p["path"]]
        return max(ps) - min(ps)

    widest = {}
    for p in found:
        widest[p.get("body")] = max(widest.get(p.get("body"), 0.0), span(p))

    def priority_key(p):
        kind = p.get("kind", "")
        if kind == "canonical" or (p.get("canonical") and kind != "principal_mode"):
            tier = 0
        elif kind == "principal_mode":
            tier = 1
        elif p.get("body") is not None and widest.get(p.get("body"), 0.0) > 0.0 and span(p) < 0.05 * widest[p["body"]]:
            tier = 3
        else:
            tier = 2
        activity = -(span(p) + p_span(p))
        return (tier, activity)

    kept = {id(p) for p in sorted(found, key=priority_key)[:most]}
    return [p for p in found if id(p) in kept]


def chosen(found, pairs):
    """The panels `pairs` names (each a panel's name or its 1-based index), all of them for none."""
    if not pairs:
        return found
    kept = []
    for pick in pairs:
        if pick.isdigit() and 1 <= int(pick) <= len(found):
            kept.append(found[int(pick) - 1])
        else:
            match = [p for p in found if p["name"] == pick or p["name"].replace(" ", ".") == pick]
            if not match:
                raise KeyError(f"no panel {pick!r}: the panels are {', '.join(p['name'] for p in found)}")
            kept += match
    return kept


def diagnostic_fault_svg(title: str, stage: str, error_lines) -> str:
    """Emit a self-contained diagnostic phase-space SVG when compilation or execution faults."""
    fault_col = "#b91c1c"
    fault_bg = "#fef2f2"
    ink = "#1b1f24"
    faint = "#5a6470"
    wrapped = []
    for raw in error_lines:
        clean = str(raw).rstrip()
        if not clean:
            continue
        while len(clean) > 86:
            wrapped.append(clean[:86])
            clean = "  " + clean[86:]
        wrapped.append(clean)
    shown = wrapped[:14]
    diag_h = 44 + 16 * max(2, len(shown))
    width, head, plot_h = 720, 52, 190
    height = head + plot_h + diag_h + 24
    fw, fh = width - 110, plot_h - 46

    def _txt(x, y, words, anchor="start", size=11, col=ink, weight=None):
        st = f"fill:{col};" + (f"font-weight:{weight};" if weight else "")
        return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" style="{st}">{html.escape(words)}</text>'

    parts = [
        f'<rect width="{width}" height="{height}" style="fill:#fff"/>',
        f'<rect x="0" y="0" width="{width}" height="{head - 6}" style="fill:{fault_bg}"/>',
        _txt(14, 22, f"DIAGNOSTIC PHASE DIAGRAM — {title[:85]}", "start", 13, fault_col, "700"),
        _txt(14, 39, f"Halted at stage: {stage.upper()} · Inspect error details below", "start", 10.5, faint),
        f'<rect x="74" y="{head + 16}" width="{fw}" height="{fh}" style="fill:#fafafa;stroke:{fault_col};stroke-width:1.2;stroke-dasharray:6 4"/>',
        _txt(74 + fw / 2, head + 16 + fh / 2 - 4, f"✕ Halted in `{stage}` before phase-space integration", "middle", 12, fault_col, "700"),
        _txt(74 + fw / 2, head + 16 + fh + 18, "q (generalized coordinate)", "middle", 10.5, faint),
        _txt(64, head + 16 + fh / 2, "p", "end", 11, faint),
        f'<rect x="14" y="{head + plot_h + 6}" width="{width - 28}" height="{diag_h}" rx="6" style="fill:{fault_bg};stroke:{fault_col};stroke-width:1.2"/>',
        _txt(26, head + plot_h + 26, f"Compiler / Runtime Diagnostic ({stage.upper()}):", "start", 11, fault_col, "700"),
    ]
    for idx, line in enumerate(shown):
        parts.append(_txt(26, head + plot_h + 44 + 16 * idx, line, "start", 10, ink))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" role="img" aria-label="{html.escape(title)}" '
        'style="font-family:Menlo, Consolas, monospace">' + "".join(parts) + "</svg>\n"
    )
