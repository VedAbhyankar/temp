"""Sprint B25 of docs/project/plans/language_spec.md (section 12.2): the answers of W6 to W9, read from a run's record.

A question is one of the classes below, written by the caller: the form's `questions` are not lowered yet (lower.py
holds them for B25), so the readings of W6 are given as Component, Event and Moment values, and the statements of W8
and W9 as Compare and Evidence. answer(run, question) gives an Answer: its value (a range, a list of ranges, a
Comparison, or an agreement), its label ("estimated" where the World estimates the run, else "proven"), and where the
run cannot answer, its errors.Error of E802 at the question's span (W6), the other answers standing.

- A reading at a time inside a step is the step's quadratic in time (A0.15): x(tau) = x_k + v_k tau + a_k tau^2 / 2 and
  v(tau) = v_k + a_k tau, from the trace's samples at the step's ends, each with its range; at a sample's moment it is
  the sample.
- A reading at an event is its hull over the event's window (the stretch the event surely lies in), the same quadratic
  over each step the window meets, with the vertex where it lies inside.
- `at each E` is the list of those hulls, one per occurrence; `E[k].time` is the k-th window as a range.
- `R max` and `R min` take, over each step, the extreme of its quadratic (at an end, or at the vertex where the vertex
  lies inside the step), then the extreme of those over the steps. The vertex of a step lies at tau = -v_k / a_k.
- A variant (W7) runs the form again with a switch set (the caller's make_run) and answers on that run.
- compare (W8) is proven: the two sides agree when their ranges overlap (for vectors, every component), else the gap
  between the nearest ends.
- evidence (W9) is simulation.data.compare of the prediction and the dataset's measurement, with the model error the
  program gives (a ModelError or None): agrees within 3 sigma, in tension to 5, disagrees beyond.

Standard library and the sibling modules of simulation/language_next, mathematics/, and the simulation's own modules
(readings, data, datasets) only. Conventions: docs/guides/data.md; the reading's rules: A0.15 (docs/project/plans/
language_spec.md section 7.4).
"""

from __future__ import annotations

import bisect
from dataclasses import dataclass, field

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, Quantity
from mathematics.vector import Vector
from simulation import data, datasets, readings
from simulation.language_next import errors

E802_SPAN = errors.Span("program.scene", 1, 1, 1)  # the span a caller gives; questions carry their own when they have one
AXES = {"x": 0, "y": 1, "z": 2}
ROLES = {"x": (METRE, "x"), "v": (METRE_PER_SECOND, "v"), "a": (METRE_PER_SECOND_SQUARED, "a")}
HELP_E802 = "the stop, the event or the index to change"


# ---- the questions ---------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Component:
    """A reading of a body: its position "x", velocity "v" or acceleration "a", on an axis (Ball.y is ("x", 1))."""

    body: str
    role: str = "x"
    axis: int = 0
    span: object = E802_SPAN


@dataclass(frozen=True)
class Event:
    """A watch's label, and the k-th occurrence (from 1): E[k]."""

    label: str
    k: int = 1
    span: object = E802_SPAN


@dataclass(frozen=True)
class At:
    """A reading at a moment: a time in seconds, or an event (its window's hull)."""

    of: Component
    moment: object  # a float (seconds) or an Event
    span: object = E802_SPAN


@dataclass(frozen=True)
class AtEach:
    """`R at each E`: the reading at each occurrence of the event."""

    of: Component
    label: str
    span: object = E802_SPAN


@dataclass(frozen=True)
class Extreme:
    """`R max` or `R min` over the run."""

    of: Component
    kind: str  # "max" or "min"
    span: object = E802_SPAN


@dataclass(frozen=True)
class Window:
    """`E[k].time`: the k-th occurrence's window as a range."""

    event: Event
    span: object = E802_SPAN


@dataclass(frozen=True)
class Compare:
    """`compare A with B` (W8)."""

    left: object
    right: object
    span: object = E802_SPAN


@dataclass(frozen=True)
class Evidence:
    """`evidence "THEORY": P against dataset KEY "L"` (W9); model_error is the program's ModelError or None."""

    theory: str
    prediction: object
    key: str
    label: str
    model_error: object = None
    span: object = E802_SPAN


@dataclass(frozen=True)
class Variant:
    """`P with S on|off` (W7): the question answered on the run made with the switch set."""

    question: object
    switch: str
    on: bool


@dataclass
class Answer:
    """A question's answer: value, its label ("proven" or "estimated"), the variant it holds, its run, its error (E802)."""

    value: object = None
    label: str = "proven"
    variant: str | None = None
    run: object = None
    error: object = None
    details: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.error is None


@dataclass(frozen=True)
class Agreement:
    """compare's verdict: "agree" when the ranges overlap (every component), else "disagree" with the gap."""

    verdict: str
    gap: float


class _Cannot(Exception):
    """The run cannot answer this question: the reason, written into E802's message (W6)."""


# ---- the entry point ---------------------------------------------------------------------------------------------------


def answer(run, question) -> Answer:
    """The answer to one question of a run (W6 to W9). A question the run cannot answer is E802; the others stand."""
    try:
        return _answer(run, question)
    except _Cannot as reason:
        span = getattr(question, "span", E802_SPAN)
        error = errors.Error("E802", span, f"the run cannot answer this question: {reason}", HELP_E802)
        return Answer(error=error, run=run)


def variant(make_run, question: Variant) -> Answer:
    """A variant (W7): make_run(switch, on) gives the run of the form with the switch set; the answer is on that run."""
    other = make_run(question.switch, question.on)
    inner = answer(other, question.question)
    inner.variant = f"{question.switch} {'on' if question.on else 'off'}"
    return inner


def _answer(run, question) -> Answer:
    if isinstance(question, Compare):
        return _compare(run, question)
    if isinstance(question, Evidence):
        return _evidence(run, question)
    if isinstance(question, Variant):
        raise TypeError("a variant needs the form's other run: call variant(make_run, question) (W7)")
    value, label = _value(run, question)
    return Answer(value=value, label=label, run=run)


def _value(run, question):
    scene = run.scene
    label = "estimated" if readings.world_estimate(scene) is not None else "proven"
    if isinstance(question, At):
        if isinstance(question.moment, Event):
            return _hull(run, question.of, _window_span(run, question.moment)), label
        return _at(run, question.of, _seconds(question.moment)), label
    if isinstance(question, AtEach):
        occurrences = _occurrences(run, question.label)
        return [_hull(run, question.of, _span_of(o)) for o in occurrences], label
    if isinstance(question, Extreme):
        return _extreme(run, question.of, question.kind), label
    if isinstance(question, Window):
        return _window(run, question.event), label
    if isinstance(question, Event):
        return _window(run, question), label
    raise TypeError(f"a question of the kind {type(question).__name__} is not answered here (W6 to W9)")


# ---- the trace: the samples of one body and its step quadratics -----------------------------------------------------


def _body_id(run, name):
    try:
        return run.names[("body", name)]
    except KeyError as missing:
        raise _Cannot(f"there is no body {name!r} in the run") from missing


def _samples(run, component: Component):
    """The body's trace, its times, and the (x, v, a) of its axis at each sample, each a Quantity with its range."""
    scene = run.scene
    trace = scene.trace(_body_id(run, component.body))
    axis = component.axis
    times = list(trace.time)
    rows = []
    for index, moment in enumerate(times):
        rows.append({
            role: Quantity(trace.column(role, axis)[index], ROLES[role][0], trace.radii(role, axis)[index])
            for role in ("x", "v", "a")
        })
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


def _at(run, component, t):
    """A reading at moment t (seconds): the quadratic of the step that holds it, or the sample at a sample's moment."""
    times, rows = _samples(run, component)
    last = _end_of_run(run, times)
    if t < times[0] or t > last:
        raise _Cannot(f"the moment {t:g} s is outside the run, which holds {times[0]:g} s to {last:g} s")
    index = bisect.bisect_right(times, t) - 1
    if times[index] == t or index >= len(times) - 1:
        return rows[index][component.role]
    return _quadratic(rows[index], _tau(t, times[index]), component.role)


def _hull(run, component, span):
    """The hull of a reading over a window (lo, hi) of time: each step's quadratic over the part of the window it holds.

    A window that reaches past the last sample (a stop at the event: the window is proven by the ranges of v and a,
    and reaches a little past the step that crossed the event) is held by the last sample's quadratic, carried on past
    the stop (A0.15: the acceleration is constant through the step the window lies in)."""
    lo, hi = span
    times, rows = _samples(run, component)
    last = _end_of_run(run, times)
    if lo < times[0]:
        raise _Cannot(f"the window {lo:g} s to {hi:g} s is outside the run, which holds {times[0]:g} s to {last:g} s")
    ends = times[1:] + [max(hi, last)]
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
    tau = Quantity(tau_nominal, SECOND)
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


def _extreme(run, component, kind):
    """The extreme of a reading over the run: each step's extreme, then the extreme of those (W6)."""
    if kind not in ("max", "min"):
        raise ValueError(f"an extreme is max or min, not {kind!r}")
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


def _seconds(moment):
    if isinstance(moment, Quantity):
        return moment.value
    return float(moment)


# ---- events ----------------------------------------------------------------------------------------------------------


def _occurrences(run, label):
    try:
        watch = run.names[("watch", label)]
    except KeyError as missing:
        raise _Cannot(f"there is no watch {label!r} in the program") from missing
    return run.scene.occurrences(watch)


def _window(run, event: Event):
    """E[k].time: the k-th occurrence's window as a range (W6)."""
    occurrences = _occurrences(run, event.label)
    if not occurrences:
        raise _Cannot(f"the event {event.label} never occurs in the run")
    if event.k > len(occurrences):
        raise _Cannot(f"{event.label} occurs {len(occurrences)} times; there is no occurrence {event.k}")
    window = occurrences[event.k - 1].window
    if window is None:
        raise _Cannot(f"the window of {event.label} occurrence {event.k} is not proven")
    return window


def _span_of(occurrence):
    window = occurrence.window
    if window is None:
        raise _Cannot("an occurrence has no proven window")
    return (window.lower, window.upper)


def _window_span(run, event):
    window = _window(run, event)
    return (window.lower, window.upper)


# ---- W8 and W9 -------------------------------------------------------------------------------------------------------


def _compare(run, question: Compare) -> Answer:
    left, right = _answer(run, question.left), _answer(run, question.right)
    return Answer(value=_agreement(left.value, right.value), label=left.label, run=run)


def _agreement(a, b) -> Agreement:
    pairs = list(zip(_parts(a), _parts(b)))
    gap = 0.0
    for first, second in pairs:
        if first.lower > second.upper or second.lower > first.upper:
            gap = max(gap, first.lower - second.upper, second.lower - first.upper)
    return Agreement("agree" if gap == 0.0 else "disagree", gap)


def _parts(value):
    return value.components if isinstance(value, Vector) else (value,)


def _evidence(run, question: Evidence) -> Answer:
    prediction = _answer(run, question.prediction)
    measurement = datasets.find(question.key)[question.label]
    comparison = data.compare(question.theory, prediction.value, measurement, question.model_error)
    return Answer(value=comparison, label=prediction.label, run=run)
