"""The answers of W6 to W9, read from the record of a run.

answer_questions(run, form) answers each question of a form in the program's order. answer(run, question) reads one
question of the form (form.Question, I5) and gives an Answer: its value (a range, a list of ranges, a Comparison or
an Agreement), its label ("estimated" where the World estimates the run, else "proven"), or E802 at the question's
span where the run cannot answer.

- A reading at a time inside a step is the step's quadratic (A0.15): x = x_k + v_k tau + a_k tau^2 / 2. At an event it
  is the hull of that quadratic over the event's window, the vertex included where it lies inside a step.
- `R max` and `R min` take the extreme of each step's quadratic, then the extreme over the steps.
- A moment or a window past the stop is E802, which names the stop.
- compare (W8) agrees where the ranges overlap (every component), else it gives the gap.
- evidence (W9) is simulation.data.compare of the prediction and the record, with the program's model error.
- An expression over readings applies the engine's operations to the ranges of its readings. Two readings are
  independent ranges, so the answer can be wider than the dependent truth.
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import NamedTuple

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    Quantity,
)
from mathematics.core.units_energy import JOULE
from mathematics.geometry.vector import Vector
from simulation.epistemic import data
from simulation import datasets
from simulation.observables import readings
from simulation.language.frontend import errors
from simulation.language.checker import evaluate
from simulation.language.lowering import form as F

AXES = {"x": 0, "y": 1, "z": 2}
ROLES = {"x": (METRE, "x"), "v": (METRE_PER_SECOND, "v"), "a": (METRE_PER_SECOND_SQUARED, "a")}
HELP_E802 = "the stop, the event or the index to change"


class _Of(NamedTuple):
    """The reading a question names: a body's position "x", velocity "v" or acceleration "a", on an axis."""

    body: str
    role: str
    axis: int


@dataclass
class Answer:
    """A question's answer: value, its label ("proven" or "estimated"), its run, its error (E802)."""

    value: object = None
    label: str = "proven"
    run: object = None
    error: object = None
    details: dict = field(default_factory=dict)
    name: str | None = None  # the ask's label, as the program writes it (B25b); None where it has none

    @property
    def ok(self) -> bool:
        return self.error is None


@dataclass(frozen=True)
class Series:
    """An ask of readings with no moment (rule 6.6.8): the expression's value at the run's steps (floats in SI, thinned
    to at most SERIES_POINTS of them), the unit, and the title of the plot panel the series is drawn in."""

    title: str
    unit: str
    times: tuple
    values: tuple


SERIES_POINTS = 720  # the most moments a series is read at


@dataclass(frozen=True)
class Agreement:
    """compare's verdict: "agree" when the ranges overlap (every component), else "disagree" with the gap."""

    verdict: str
    gap: float


class _Cannot(Exception):
    """The run cannot answer this question: the reason, written into E802's message (W6)."""


class _Refused(Exception):
    """The engine's arithmetic refuses an operation on the readings' ranges: the error (E406, or E415 of a comparison)."""

    def __init__(self, error):
        super().__init__(error.message)
        self.error = error


# ---- the entry point ---------------------------------------------------------------------------------------------------


def window(label: str, k: int = 1, span: str = "program.scene:1:1-1") -> F.Question:
    """The question `label[k].time`: the k-th occurrence's window (W6), as the form writes it."""
    return F.Question("window", span, None, {"event": F.Reference("watch", label), "k": F.Count(k)})


def answer(run, question: F.Question, records=None) -> Answer:
    """The answer to one question of the form (I5) on a run (W6 to W9). A question the run cannot answer is E802; the
    others stand. `records` maps (key, label) to the measurement a linked artifact holds; without it a record is read
    from simulation/datasets."""
    try:
        return _answer(run, question, records)
    except _Cannot as reason:
        error = errors.Error("E802", errors.Span.parse(question.span), f"the run cannot answer this question: {reason}",
                             HELP_E802)
        return Answer(error=error, run=run)
    except _Refused as refusal:
        return Answer(error=refusal.error, run=run)


def answer_questions(run, form, records=None) -> list:
    """Every question of a form, answered on its run (B25b), in the program's order; each Answer carries its ask's
    name."""
    answers = []
    for question in form.questions:
        got = answer(run, question, records)
        got.name = question.label
        handed = form.header.get("handed")
        if handed is not None and getattr(handed, "text", "").endswith("(estimated)") and got.ok:
            got.label = "estimated"  # rule 6.4.6: a start handed from a reading labelled estimated
        answers.append(got)
    return answers


def _engine_value(value):
    """An I4 value as the engine's value: a quantity from its three binary64 numbers, a vector from its components."""
    if isinstance(value, F.Vector):
        return Vector(*(component.to_quantity() for component in value.components))
    return value.to_quantity()


def _past_stop(run, what: str, last: float) -> str:
    """The E802 reason of a moment or a window past the stop, naming the stop as the program wrote it (B25b)."""
    named = f" ({run.stop})" if getattr(run, "stop", "") else ""
    return f"{what} is past the stop at {last:g} s{named}"


def _answer(run, question, records) -> Answer:
    if question.kind == "series":
        return Answer(value=_series(run, question), label="estimated", run=run)
    if question.kind == "compare":
        return _compare(run, question, records)
    if question.kind == "evidence":
        return _evidence(run, question, records)
    if question.kind == "vector":
        return _vector(run, question, records)
    value, label = _value(run, question)
    return Answer(value=value, label=label, run=run)


def _vector(run, question, records) -> Answer:
    """A vector reading: each axis's reading (answer), its values as a Vector; the first axis's error stands for all
    (E802), and the label is estimated where any axis's is."""
    parts = [answer(run, part, records) for part in question.args["parts"]]
    for part in parts:
        if part.error is not None:
            return Answer(error=part.error, run=run)
    label = "estimated" if any(part.label == "estimated" for part in parts) else "proven"
    return Answer(value=Vector(*(part.value for part in parts)), label=label, run=run)


def _value(run, question):
    args, kind = question.args, question.kind
    if kind == "literal":
        return _engine_value(args["value"]), "proven"
    if kind in ("arith", "negate", "power", "call"):
        return _expression(run, question)
    label = "estimated" if readings.world_estimate(run.scene) is not None else "proven"
    if kind == "variable":  # annex C: a variable at the stop, an estimate (A10.41)
        world = run.names.get(("variable", args["variable"].name))
        if world is None:
            raise _Cannot(f"there is no variable {args['variable'].name!r} in the run")
        return world.quantity(args["variable"].name), "estimated"
    if kind == "field":  # annex C: a field's reading of the run, an estimate (A10.36)
        return _field_reading(run, args["field"].name, args["reading"].word), "estimated"
    if getattr(run.names.get(("body", getattr(args.get("body"), "name", None))), "field_trace", None) is not None:
        label = "estimated"  # a body of a world of fields: the run's error is not enclosed (A10.32)
    if kind == "now":
        return _at(run, _Of(args["body"].name, args["role"].word, AXES[args["axis"].word]), _NOW[-1]), label
    if kind == "scan":
        return _scan(run, question), "estimated"
    if kind == "window":
        occurrence = _occurrence(run, args["event"].name, args["k"].n)
        if hasattr(occurrence.watch, "part"):  # an action world's watch: its window is an estimate (A10.14)
            label = "estimated"
        return occurrence.window, label
    of = _Of(args["body"].name, args["role"].word, AXES[args["axis"].word])
    if kind == "at":
        if "event" in args:
            occurrence = _occurrence(run, args["event"].name, 1)
            return _hull(run, of, _span_of(occurrence), occurrence), label
        found = run.names.get(("body", of.body)) or run.names.get(("coordinate", of.body))
        if hasattr(found, "coordinate") and isinstance(getattr(found, "system", None), str):
            label = "estimated"  # an action world's state between its steps: Hermite's interpolant (rule 6.6.3a)
        if getattr(getattr(found, "path", None), "kind", "") in ("geodesic", "evolved"):
            label = "estimated"  # a geodesic of Tier 15b (Dormand-Prince at its tolerance) or a body of the evolved
            # field equations (the grid's truncation): no enclosure (A15b.5)
        moment = args["time"]
        if isinstance(moment, F.Question):  # rule 6.6.3b: a moment read from the run, answered first
            moment, moment_label = _value(run, moment)
            if not isinstance(moment, Quantity) or moment.dimension != SECOND:
                raise _Cannot(f"the moment {moment} is no time")
            label = "estimated" if moment_label == "estimated" else label
            return _at_range(run, of, moment), label
        return _at(run, of, moment.to_quantity().value), label
    if kind == "at_each":
        return [_hull(run, of, _span_of(o), o) for o in _occurrences(run, args["event"].name)], label
    if kind == "extreme":
        body = _body_id(run, of.body)
        if hasattr(body, "system") and hasattr(body, "coordinate") and isinstance(body.system, str):
            label = "estimated"
        return _extreme(run, of, args["kind"].word), label
    raise TypeError(f"a question of the kind {kind!r} is not answered here (W6 to W9)")


def _field_reading(run, name, member):
    """A field's reading of the run (annex C): its spectrum, a list of angular frequencies each with the gap between
    two windows as its range (A10.36), or its energy at the stop."""
    from simulation.solvers import field_world

    world = run.names.get(("field", name))
    if world is None:
        raise _Cannot(f"there is no field {name!r} in the run")
    if hasattr(world, "reading"):  # a world of field equations gives its own readings (A10.37)
        found = world.reading(name, member)
        if found is None:
            raise _Cannot(f"a field of a world of equations has no reading {member!r}")
        return found
    if member == "spectrum":
        found = field_world.field_spectrum(world)
        if not found:
            raise _Cannot(f"the spectrum of {name} has no peak")
        per_second = DIMENSIONLESS / SECOND
        return [Quantity(omega, per_second, gap) for omega, gap in found]
    if member == "energy":
        return Quantity(world.energy(), JOULE)
    raise _Cannot(f"a field has no reading {member!r}")


def _expression(run, question):
    """An expression over readings (W6): each operand's range, then the engine's operation on the ranges (evaluate's
    operations), the label "estimated" where an operand is. A refusal of the engine's arithmetic is E406 at the
    expression's span (S19)."""
    args, kind = question.args, question.kind
    operands = (args["left"], args["right"]) if kind == "arith" else args["args"] if kind == "call" else (args["of"],)
    parts = [_value(run, operand) for operand in operands]
    values = [value for value, _ in parts]
    label = "estimated" if any(part_label == "estimated" for _, part_label in parts) else "proven"
    try:
        if kind == "arith":
            return evaluate.combine_values(args["op"].word, *values), label
        if kind == "negate":
            return evaluate.negate_value(values[0]), label
        if kind == "power":
            return evaluate.power_value(values[0], args["exponent"].n,
                                        args["root"].n if "root" in args else 1), label
        return evaluate.call_value(args["name"].word, values), label
    except (ArithmeticError, ValueError, DimensionError) as refusal:
        raise _Refused(errors.Error(
            code="E406", primary=errors.Span.parse(question.span),
            message=f"the engine's arithmetic refuses this expression: {refusal}",
            help=errors.CODES["E406"]["help"],
        )) from None


_NOW: list = []  # the moment a scan reads its expression at (seconds)
_SUBSTEPS = 4  # readings of a scan on each side of a turning point


def _times(run, name):
    """The moments of a body's steps: its trace's, or its action system's history's (rules 6.6.3a, 6.6.6: an action
    world's part is read at the ends of its record's steps)."""
    first = _body_id(run, name)
    if hasattr(first, "coordinate") and isinstance(getattr(first, "system", None), str):
        return [float(moment) for moment, _phase, _h in run.scene.lagrangian_component().get(first.system).history]
    return list(run.scene.trace(first).time)


def _series(run, question):
    """An ask of readings with no moment (rule 6.6.8): read at each step's start, evenly thinned."""
    found = sorted(_bodies_of(question, set()))
    if not found:
        raise _Cannot("a series reads no body")
    steps = _times(run, found[0])
    stride = max(1, -(-len(steps) // SERIES_POINTS))
    kept = steps[::stride]
    if steps and kept[-1] != steps[-1]:
        kept.append(steps[-1])
    readings_at = [_read_at(run, question.args["of"], moment) for moment in kept]
    unit = "" if not readings_at else str(readings_at[0].dimension)
    return Series(question.args["title"].text, "" if unit == "1" else unit, tuple(kept),
                  tuple(float(reading.value) for reading in readings_at))


def series_of(scene, names, questions):
    """The series of a program's questions on a scene that holds its run so far (the sandbox's preview run), in the
    program's order, as (name of the ask, Series); a question the run cannot answer is left out."""
    run = SimpleNamespace(scene=scene, names=names, stop="")
    found = []
    for question in questions:
        if question.kind == "series":
            got = answer(run, question)
            if got.ok:
                found.append((question.label or "", got.value))
    return found


def _bodies_of(question, found):
    for value in question.args.values():
        for part in (value if isinstance(value, tuple) else (value,)):
            if isinstance(part, F.Question):
                if part.kind == "now":
                    found.add(part.args["body"].name)
                _bodies_of(part, found)
    return found


def _scan(run, question):
    """`(EXPR) max` and `(EXPR).time max` (core row `scan`): the turning points of the expression over the run, and
    the greatest (max) or least (min) of them. The expression is read at every step's start; where its samples turn
    (a local extreme inside the run), _SUBSTEPS points either side refine the turning point, and a parabola through
    the best three readings gives its moment. The answer is an estimate, with the refined sampling interval as the
    range of the moment (the run has no proof that no turning point lies between samples)."""
    args = question.args
    bodies = sorted(_bodies_of(question, set()))
    if not bodies:
        raise _Cannot("a scan reads no body")
    cache = run.__dict__.setdefault("_scan_cache", {})
    key = (question.args["of"].span, args["kind"].word, question.args["other"].span if "other" in args else None)
    if key not in cache:
        cache[key] = _scan_turning_point(run, args, bodies)
    value, moment = cache[key]
    if "other" in args:  # value_at_min / value_at_max: a second expression, read where the first turns
        return _read_at(run, args["other"], moment.value)
    return moment if args["time"].word == "time" else value


def value_at_turning(key, value):
    """The engine function of the rows value_at_min and value_at_max: the call on readings is answered by the scan
    (_scan); a call with the values given already has no turning point, and refuses."""
    raise ValueError("value_at_min and value_at_max read the turning point of a run: write readings of a body in the key")


def _read_at(run, inner, moment):
    _NOW.append(moment)
    try:
        return _value(run, inner)[0]
    finally:
        _NOW.pop()


def _scan_turning_point(run, args, bodies):
    steps = _times(run, bodies[0])
    if len(steps) < 3:
        raise _Cannot("the run has too few steps for a turning point")
    sign = 1.0 if args["kind"].word == "max" else -1.0
    coarse = [sign * _read_at(run, args["of"], moment).value for moment in steps]
    turning = [k for k in range(1, len(steps) - 1) if coarse[k] > coarse[k - 1] and coarse[k] >= coarse[k + 1]]
    if not turning:
        raise _Cannot(f"the expression has no turning point of its {args['kind'].word} inside the run")
    k = max(turning, key=coarse.__getitem__)
    moments = [steps[k - 1] + (steps[k + 1] - steps[k - 1]) * j / (2 * _SUBSTEPS) for j in range(2 * _SUBSTEPS + 1)]
    fine = [_read_at(run, args["of"], moment) for moment in moments]
    nominal = [sign * reading.value for reading in fine]
    best = max(range(len(nominal)), key=nominal.__getitem__)
    h = moments[1] - moments[0]
    if 0 < best < len(nominal) - 1:
        y0, y1, y2 = nominal[best - 1], nominal[best], nominal[best + 1]
        curve = y0 - 2.0 * y1 + y2
        shift = 0.5 * h * (y0 - y2) / curve if curve != 0.0 else 0.0
    else:
        shift = 0.0
    found = _read_at(run, args["of"], moments[best] + shift) if shift else fine[best]  # the reading at the fitted moment
    return found, Quantity(moments[best] + shift, SECOND, h)


# ---- the trace: the samples of one body and its step quadratics -----------------------------------------------------


def _body_id(run, name):
    try:
        return run.names[("body", name)] if ("body", name) in run.names else run.names[("coordinate", name)]
    except KeyError as missing:
        raise _Cannot(f"there is no body {name!r} in the run") from missing


def _samples(run, component: _Of):
    """The body's trace, its times, and the (x, v, a) of its axis at each sample, each a Quantity with its range."""
    scene = run.scene
    cache = run.__dict__.setdefault("_sample_cache", {})
    key = (component.body, component.axis)
    if key in cache:
        return cache[key]
    trace = scene.trace(_body_id(run, component.body))
    axis = component.axis
    times = list(trace.time)
    rows = []
    columns = {role: (trace.column(role, axis), trace.radii(role, axis)) for role in ("x", "v", "a")}
    for index, moment in enumerate(times):
        rows.append({role: Quantity(columns[role][0][index], ROLES[role][0], columns[role][1][index])
                     for role in ("x", "v", "a")})
    cache[key] = (times, rows)
    return times, rows


def _tau(t, t0):
    return Quantity(t - t0, SECOND)


def _quadratic(row, tau, role):
    """The step's quadratic at tau from its sample row: x_k + v_k tau + a_k tau^2 / 2, or v_k + a_k tau (A0.15)."""
    if role == "x":
        return row["x"] + row["v"] * tau + row["a"] * tau * tau * 0.5
    if role == "v":
        return row["v"] + row["a"] * tau
    return row["a"]


def _end_of_run(run, times):
    if not times:
        raise _Cannot("the body has no samples")
    return times[-1]


def _stop_moment(run, component):
    """The moment of the run's last sample, with its own range (the trace's time radius)."""
    trace = run.scene.trace(_body_id(run, component.body))
    return Quantity(trace.time[-1], SECOND, trace.time_radius[-1])


def _past_the_stop(run, component, occurrence, span, last):
    """The reading over the part of the window past the stop: the axis of the body's x or v range the Scene proved over
    the whole window (Occurrence.state_windows, A0.28), which holds the part past the stop. An acceleration has no
    such range, so its reading past the stop is E802."""
    lo, hi = span
    body = _body_id(run, component.body)
    windows = occurrence.state_windows.get(body)
    if component.role == "a" or windows is None:
        raise _Cannot(_past_stop(run, f"the window {lo:g} s to {hi:g} s, where {component.role} has no proven range",
                                 last))
    whole = windows[0] if component.role == "x" else windows[1]
    return whole[component.axis] if isinstance(whole, Vector) else whole


def _at(run, component, t):
    """A reading at moment t (seconds): the quadratic of the step that holds it, or the sample at a sample's moment.
    A prescribed path (a geodesic of Tier 15b's spacetime among them) has no trace: its state at t is its own."""
    body = _body_id(run, component.body)
    if hasattr(body, "system") and hasattr(body, "coordinate") and isinstance(body.system, str):
        return _action_at(run, body, component, t)  # a particle or a coordinate of an action world (rule 6.6.3a)
    if hasattr(body, "path") and hasattr(body, "pole"):
        state = body.state(Quantity(t, SECOND))
        whole = {"x": state.r, "v": state.v, "a": state.a}[component.role]
        return whole[component.axis] if isinstance(whole, Vector) else whole
    times, rows = _samples(run, component)
    last = _end_of_run(run, times)
    # a run may run backward (a negative step): its times fall, and the moments beyond its stop lie on its own side
    direction = 1.0 if last >= times[0] else -1.0
    if (t - last) * direction > 0.0:
        raise _Cannot(_past_stop(run, f"the moment {t:g} s", last))
    if (t - times[0]) * direction < 0.0:
        raise _Cannot(f"the moment {t:g} s is outside the run, which holds {times[0]:g} s to {last:g} s")
    if direction > 0.0:
        index = bisect.bisect_right(times, t) - 1
    else:  # the times fall: the step that holds t is the last step whose start is not before t
        index = bisect.bisect_right([-moment for moment in times], -t) - 1
    if times[index] == t or index >= len(times) - 1:
        return rows[index][component.role]
    return _quadratic(rows[index], _tau(t, times[index]), component.role)


def _at_range(run, component, moment):
    """A reading at a moment known only within a range (rule 6.6.3b): the hull of the readings at its two ends and at
    its value, which holds the reading where the reading is monotone across the range; the moment's range is narrow
    (a watch's window), so the hull is taken as the reading's range."""
    readings = [_at(run, component, t) for t in (moment.lower, moment.value, moment.upper)]
    low = min(r.lower for r in readings)
    high = max(r.upper for r in readings)
    middle = readings[1]
    return Quantity(middle.value, middle.dimension, max(middle.value - low, high - middle.value))


def _action_at(run, part, component, t):
    """A reading of an action world's particle or coordinate at moment t (rule 6.6.3a). The system's record holds its
    state (t, q, p) at the end of every step of the Scene; q_dot is the system's own M^-1 (p - b) and q_ddot its
    equations of motion. Inside a step the state is Hermite's quintic, which matches q, q_dot and q_ddot at both ends
    (the interpolant of the action watches, physics/analytical/section.py); the reading's range is the gap between the
    quintic's reading and the cubic's, which matches q and q_dot alone, an estimate of the interpolation's error
    (A10.14). At a step's end the reading is the state's own, with no width. The integrator's own error is not in the
    range: the step is the program's, chosen so that it does not reach the reading's figures."""
    from physics.analytical import section

    record = run.scene.lagrangian_component().get(part.system)
    system, history = record.system, record.history
    times = [moment for moment, _phase, _h in history]
    if not times:
        raise _Cannot("the action world has no states")
    last = times[-1]
    if t > last + 1e-12 * max(1.0, abs(last)):
        raise _Cannot(_past_stop(run, f"the moment {t:g} s", last))
    if t < times[0]:
        raise _Cannot(f"the moment {t:g} s is outside the run, which holds {times[0]:g} s to {last:g} s")
    if part.index is not None and component.role == "a":
        raise _Cannot("an action world's particle is read by its place and its velocity; its acceleration is not "
                      "read at a moment")
    index = min(bisect.bisect_right(times, t) - 1, len(times) - 1)
    states = [system.to_state(phase) for _moment, phase, _h in history[index:index + 2]]
    floats = [([_float(x) for x in st.q], [_float(x) for x in st.q_dot], _float(st.t)) for st in states]
    if len(states) == 1 or t == floats[0][2]:
        q, q_dot, moment = floats[0]
        value, width = _action_reading(system, part, component, q, q_dot, moment), 0.0
    else:
        (q0, v0, t0), (q1, v1, t1) = floats
        a0 = [_float(x) for x in system.accelerations(list(q0), list(v0), t0)]
        a1 = [_float(x) for x in system.accelerations(list(q1), list(v1), t1)]
        ends = [(q0[k], v0[k], a0[k], q1[k], v1[k], a1[k]) for k in range(len(q0))]
        h, s = t1 - t0, (t - t0) / (t1 - t0)
        fine = _action_reading(system, part, component, [section._quintic(e, h, s) for e in ends],
                               [section._quintic_rate(e, h, s) for e in ends], t)
        coarse = _action_reading(system, part, component, [section._cubic(e, h, s) for e in ends],
                                 [e[1] + s * (e[4] - e[1]) for e in ends], t)
        value, width = fine, abs(fine - coarse)
    if part.coordinate is not None:
        dimension = system.coordinates.dimensions[part.coordinate]
        dimension = dimension / SECOND if component.role == "v" else dimension
    else:
        dimension = ROLES[component.role][0]
    return Quantity(value, dimension, width)


def _action_reading(system, part, component, q, q_dot, t):
    """The float reading of a part at a state: a coordinate or its rate, or a particle's place or velocity on an axis
    (the readings of the action watches, simulation/mechanics/action_watches.py)."""
    from mathematics.core import numbers

    if part.coordinate is not None:
        return float(q[part.coordinate] if component.role == "x" else q_dot[part.coordinate])
    if component.role == "x":
        place = system.places_of(list(q), t, system.p(False))[part.index]
    else:
        tag = numbers.new_tag(False)
        seeded = [numbers.seeded(x, w, tag) for x, w in zip(q, q_dot)]
        place = numbers.slope(system.places_of(seeded, numbers.seeded(t, 1.0, tag), system.p(False))[part.index], tag)
    parts = place.components if hasattr(place, "components") else (place,)
    return _float(parts[component.axis])


def _float(x):
    while hasattr(x, "value") and not isinstance(x, (float, int)):
        x = x.value
    return float(x)


def _hull(run, component, span, occurrence):
    """The hull of a reading over an event's window (lo, hi) of time: each step's quadratic over the part of the window
    the run holds, and where the window reaches past the stop, the body's proven ranges over the whole window.

    B25b: the stop is the step end that detected the crossing for the nominal run. The window is where the event surely
    lies for every run the inputs' ranges allow, so it can end past the stop: by a step where the stop's own sample is
    not surely past the target, and by the inputs' spread of landing times where an input is uncertain (a ball whose
    elevation is 28.59 +- 1.09 deg lands between 1.881 s and 2.018 s; the nominal run stops at 1.950 s). The trace holds
    no step past the stop, so no quadratic is carried there. That part is covered by the occurrence's state window: the
    Scene's lookahead ran on to the window's end and enclosed the body's x and v over the whole window (Scene._finish,
    A0.28). A window that ends inside the stop sample's own time range ends at the stop, and needs no more.
    An event whose window starts past the stop is E802."""
    lo, hi = span
    times, rows = _samples(run, component)
    last = _end_of_run(run, times)
    if lo > last:
        raise _Cannot(_past_stop(run, f"the window {lo:g} s to {hi:g} s", last))
    if lo < times[0]:
        raise _Cannot(f"the window {lo:g} s to {hi:g} s is outside the run, which holds {times[0]:g} s to {last:g} s")
    beyond = None
    if hi > _stop_moment(run, component).upper:  # B25b, A0.28: the true event can lie past the run's last sample
        beyond = _past_the_stop(run, component, occurrence, (lo, hi), last)
    hi = min(hi, last)
    ends = times[1:]
    pieces = []
    for index, end in enumerate(ends):
        a, b = max(lo, times[index]), min(hi, end)
        if a > b:
            continue
        row = rows[index]
        pieces.append(_quadratic(row, _tau(a, times[index]), component.role))
        pieces.append(_quadratic(row, _tau(b, times[index]), component.role))
        vertex = _vertex(row, times[index], component.role, end)
        if vertex is not None and a <= vertex[0] <= b:
            pieces.append(vertex[1])
    if not pieces:
        raise _Cannot(f"the window {lo:g} s to {hi:g} s holds no step of the run")
    if beyond is not None:
        pieces.append(beyond)  # after the quadratics: the nominal stays the first step's (_envelope)
    return _envelope(pieces, component.role)


def _vertex(row, t0, role, t1):
    """The step's vertex of a position or a velocity: its moment and its value, where it lies inside the step; else None.
    A position's vertex is where its velocity is zero (tau = -v/a); a velocity has no vertex."""
    if role != "x":
        return None
    a_nominal = row["a"].value
    if a_nominal == 0.0:
        return None
    tau_nominal = -row["v"].value / a_nominal
    if not 0.0 < tau_nominal < (t1 - t0):
        return None
    moment = t0 + tau_nominal
    value = row["x"] - row["v"] * row["v"] / (row["a"] * 2.0)  # x_k - v_k^2 / (2 a_k), the vertex's value (A0.15)
    return moment, value


def _envelope(pieces, role):
    """The hull of ranged values: the nominal of the one the largest nominal (or the first), with the ends of all."""
    dimension = ROLES[role][0]
    lower = min(p.lower for p in pieces)
    upper = max(p.upper for p in pieces)
    nominal = pieces[0].value
    return Quantity.from_ends(min(max(nominal, lower), upper), lower, upper, dimension)


def _action_extreme(run, part, component, kind):
    """The extreme (max or min) of an action-world particle or coordinate across its recorded history."""
    record = run.scene.lagrangian_component().get(part.system)
    system, history = record.system, record.history
    if not history:
        raise _Cannot("the action world has no states")
    if part.index is not None and component.role == "a":
        raise _Cannot("an action world's particle is read by its place and its velocity; its acceleration is not read")
    sign = 1.0 if kind == "max" else -1.0
    best_val = None
    for _moment, phase, _h in history:
        st = system.to_state(phase)
        q = [_float(x) for x in st.q]
        q_dot = [_float(x) for x in st.q_dot]
        val = _action_reading(system, part, component, q, q_dot, _float(st.t))
        if best_val is None or sign * val > sign * best_val:
            best_val = val
    if part.coordinate is not None:
        dimension = system.coordinates.dimensions[part.coordinate]
        dimension = dimension / SECOND if component.role == "v" else dimension
    else:
        dimension = ROLES[component.role][0]
    return Quantity(best_val, dimension, 0.0)


def _extreme(run, component, kind):
    """The extreme of a reading over the run: each step's extreme, then the extreme of those (W6)."""
    if kind not in ("max", "min"):
        raise ValueError(f"an extreme is max or min, not {kind!r}")
    body = _body_id(run, component.body)
    if hasattr(body, "system") and hasattr(body, "coordinate") and isinstance(body.system, str):
        return _action_extreme(run, body, component, kind)
    times, rows = _samples(run, component)
    _end_of_run(run, times)
    sign = 1.0 if kind == "max" else -1.0
    best = None
    for index in range(len(times) - 1):
        candidates = [rows[index][component.role], rows[index + 1][component.role]] if component.role != "x" else [
            rows[index]["x"], _quadratic(rows[index], _tau(times[index + 1], times[index]), "x")]
        vertex = _vertex(rows[index], times[index], component.role, times[index + 1])
        if vertex is not None:
            candidates.append(vertex[1])
        step = max(candidates, key=lambda q: sign * q.value)
        if best is None or sign * step.value > sign * best.value:
            best = step
    if best is None:
        if len(rows) == 1:
            return rows[0][component.role]
        raise _Cannot("the run has no step")
    return best


# ---- events ----------------------------------------------------------------------------------------------------------


def _occurrences(run, label):
    try:
        watch = run.names[("watch", label)]
    except KeyError as missing:
        raise _Cannot(f"there is no watch {label!r} in the program") from missing
    return run.scene.occurrences(watch)


def _occurrence(run, label: str, k: int):
    """The k-th occurrence of the event, with a proven window (W6)."""
    occurrences = _occurrences(run, label)
    if not occurrences:
        raise _Cannot(f"the event {label} never occurs in the run")
    if k > len(occurrences):
        raise _Cannot(f"{label} occurs {len(occurrences)} times; there is no occurrence {k}")
    occurrence = occurrences[k - 1]
    if occurrence.window is None:
        raise _Cannot(f"the window of {label} occurrence {k} is not proven")
    return occurrence


def _span_of(occurrence):
    window = occurrence.window
    if window is None:
        raise _Cannot("an occurrence has no proven window")
    return (window.lower, window.upper)


# ---- W8 and W9 -------------------------------------------------------------------------------------------------------


def _compare(run, question, records) -> Answer:
    """compare (W8): the verdict is proven from the two sides' ranges; it is labelled estimated where either side is."""
    left, right = _answer(run, question.args["left"], records), _answer(run, question.args["right"], records)
    label = "estimated" if "estimated" in (left.label, right.label) else "proven"
    return Answer(value=_agreement(left.value, right.value), label=label, run=run)


def _agreement(a, b) -> Agreement:
    pairs = list(zip(_parts(a), _parts(b)))
    gap = 0.0
    for first, second in pairs:
        if first.lower > second.upper or second.lower > first.upper:
            gap = max(gap, first.lower - second.upper, second.lower - first.upper)
    return Agreement("agree" if gap == 0.0 else "disagree", gap)


def _parts(value):
    return value.components if isinstance(value, Vector) else (value,)


def _model(run, question):
    """The model error a `with model` clause names, from the run's scene; None without the clause (E802 where the scene
    holds no such label)."""
    if "model" not in question.args:
        return None
    label, models = question.args["model"].text, run.scene.model_errors()
    if label not in models:
        raise _Cannot(f"there is no model error {label!r} in the program")
    return models[label]


def evidence_row(run, question, records=None):
    """The row of an `evidence` question (W9) as a preset's evidence function gives it: (theory, prediction,
    measurement) and, where the line has `with model`, the model error of the run's scene named by the label as a fourth
    (`Preset.evidence`, `readings.evidence_rows`). A label the scene does not hold is E802 (_Cannot)."""
    return _row(run, question, records)[0]


def _row(run, question, records):
    args = question.args
    prediction, label = _value(run, args["prediction"])
    key, record = args["key"].text, args["label"].text
    measurement = (records or {}).get((key, record)) or datasets.find(key)[record]
    model = _model(run, question)
    row = (args["theory"].text, prediction, measurement)
    return (row if model is None else row + (model,)), label


def _evidence(run, question, records) -> Answer:
    """evidence (W9, S25): the prediction's range against the dataset's measurement, through simulation.data.compare.
    The model error is the run's scene's, named by its label (`with model`); a label the program does not hold is E802."""
    (theory, prediction, measurement, *model), label = _row(run, question, records)
    try:
        comparison = data.compare(theory, prediction, measurement, model[0] if model else None)
    except DimensionError as refusal:  # S25: the prediction, the record and the model error share one dimension
        raise _Refused(errors.Error(
            code="E415", primary=errors.Span.parse(question.span),
            message=f"the prediction is in {prediction.dimension}, and the record in {measurement.value.dimension}"
                    f" (or its model error): {refusal}",
            help=errors.CODES["E415"]["help"],
        )) from None
    return Answer(value=comparison, label=label, run=run)
