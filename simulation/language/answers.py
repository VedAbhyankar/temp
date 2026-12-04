"""Sprint B25 of docs/project/plans/language_spec.md (section 12.2): the answers of W6 to W9, read from a run's record.

A question is one of the classes below, written by the caller or lowered from a program's text (B25b: from_form reads
the form's Question, which lower.py writes). answer_questions(run, form) answers every question of a form, in the
program's order. answer(run, question) gives an Answer: its value (a range, a list of ranges, a Comparison, or an
agreement), its label ("estimated" where the World estimates the run, else "proven"), and where the run cannot answer,
its errors.Error of E802 at the question's span (W6), the other answers standing.

- B25b (section 12.5, B25): a moment or an event past the run's stop is E802, naming the stop; the stop is the step
  end that detected the crossing for the nominal run, and no quadratic is carried past it. A window reaching past the
  stop (by a step, or by the spread of an uncertain input's landing times) takes the Scene's proven state window over
  the whole window for the part past the stop.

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
  program gives (the label of a `model error` line of the run's scene): agrees within 3 sigma, in tension to 5,
  disagrees beyond.
- An expression over readings (W6, B25b's next sprint) is a tree: each reading is answered by the rules above, its
  range taken, and the engine's operations (evaluate.combine_values, negate_value, power_value, call_value) are applied
  to the ranges. Two readings of one body at one moment are independent ranges: the answer then holds every value the
  readings allow, which can be wider than the dependent truth (the sound choice; a reading's range is its own).

Standard library and the sibling modules of simulation/language, mathematics/, and the simulation's own modules
(readings, data, datasets) only. Conventions: docs/guides/data.md; the reading's rules: A0.15 (docs/project/plans/
language_spec.md section 7.4).
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass, field

from mathematics.quantity import METRE, METRE_PER_SECOND, METRE_PER_SECOND_SQUARED, SECOND, DimensionError, Quantity
from mathematics.vector import Vector
from simulation import data, datasets, readings
from simulation.language import errors, evaluate
from simulation.language import form as F

E802_SPAN = errors.Span("program.scene", 1, 1, 1)  # the span a caller gives; questions carry their own when they have one
AXES = {"x": 0, "y": 1, "z": 2}
ROLES = {"x": (METRE, "x"), "v": (METRE_PER_SECOND, "v"), "a": (METRE_PER_SECOND_SQUARED, "a")}
HELP_E802 = "the stop, the event or the index to change"
_SPAN = re.compile(r"^(.+):(\d+):(\d+)-(\d+)$")  # E1 as text: FILE:LINE:FIRST-LAST (I5)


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
class VectorAt:
    """A vector reading at a moment (`B.v at M`): one At per axis, in the axes' order; its value is a Vector of them."""

    parts: tuple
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
class Constant:
    """A part of an expression with no reading in it: its engine value (a quantity or a vector), exact."""

    value: object
    span: object = E802_SPAN


@dataclass(frozen=True)
class Arith:
    """`left OP right` for + - * / over readings and constants (W6); op is the operator's text."""

    op: str
    left: object
    right: object
    span: object = E802_SPAN


@dataclass(frozen=True)
class Negate:
    """`-of` over readings and constants (W6)."""

    of: object
    span: object = E802_SPAN


@dataclass(frozen=True)
class Power:
    """`of ^ exponent` over readings and constants (W6); the exponent is an integer as the program writes it."""

    of: object
    exponent: int
    span: object = E802_SPAN


@dataclass(frozen=True)
class Call:
    """A function of the function table over readings and constants (W6): its name, its arguments in the table's order."""

    name: str
    args: tuple
    span: object = E802_SPAN


@dataclass(frozen=True)
class Evidence:
    """`evidence "THEORY": P against dataset KEY "L" [with model "M"]` (W9): model_label names a `model error` line of
    the program, or is None."""

    theory: str
    prediction: object
    key: str
    label: str
    model_label: str | None = None
    span: object = E802_SPAN
    measurement: object = None  # the record as a linked artifact carries it; None reads simulation/datasets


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
    name: str | None = None  # the ask's label, as the program writes it (B25b); None where it has none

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


class _Refused(Exception):
    """The engine's arithmetic refuses an operation on the readings' ranges: the error (E406, or E415 of a comparison)."""

    def __init__(self, error):
        super().__init__(error.message)
        self.error = error


# ---- the entry point ---------------------------------------------------------------------------------------------------


def answer(run, question) -> Answer:
    """The answer to one question of a run (W6 to W9). A question the run cannot answer is E802; the others stand."""
    try:
        return _answer(run, question)
    except _Cannot as reason:
        span = getattr(question, "span", E802_SPAN)
        error = errors.Error("E802", span, f"the run cannot answer this question: {reason}", HELP_E802)
        return Answer(error=error, run=run)
    except _Refused as refusal:
        return Answer(error=refusal.error, run=run)


def variant(make_run, question: Variant) -> Answer:
    """A variant (W7): make_run(switch, on) gives the run of the form with the switch set; the answer is on that run."""
    other = make_run(question.switch, question.on)
    inner = answer(other, question.question)
    inner.variant = f"{question.switch} {'on' if question.on else 'off'}"
    return inner


def answer_questions(run, form, records=None) -> list:
    """Every question of a form, answered on its run (B25b), in the program's order; each Answer carries its ask's name.
    `records` maps (key, label) to the measurement a linked artifact holds; without it a record is read from
    simulation/datasets."""
    answers = []
    for question in form.questions:
        got = answer(run, from_form(question, records))
        got.name = question.label
        answers.append(got)
    return answers


def from_form(question: F.Question, records=None):
    """The question of the form (I5, written by lower.py) as the class this module answers (W6, W8)."""
    args, span = question.args, _span(question.span)
    if question.kind == "literal":
        return Constant(_engine_value(args["value"]), span)
    if question.kind == "arith":
        return Arith(args["op"].word, from_form(args["left"], records), from_form(args["right"], records), span)
    if question.kind == "negate":
        return Negate(from_form(args["of"], records), span)
    if question.kind == "power":
        return Power(from_form(args["of"], records), args["exponent"].n, span)
    if question.kind == "call":
        return Call(args["name"].word, tuple(from_form(arg, records) for arg in args["args"]), span)
    if question.kind == "evidence":
        model = args["model"].text if "model" in args else None
        return Evidence(args["theory"].text, from_form(args["prediction"], records), args["key"].text, args["label"].text,
                        model, span, (records or {}).get((args["key"].text, args["label"].text)))
    if question.kind == "window":
        return Window(Event(args["event"].name, args["k"].n, span), span)
    if question.kind == "compare":
        return Compare(from_form(args["left"], records), from_form(args["right"], records), span)
    if question.kind == "vector":
        return VectorAt(tuple(from_form(part, records) for part in args["parts"]), span)
    of = Component(args["body"].name, args["role"].word, AXES[args["axis"].word], span)
    if question.kind == "extreme":
        return Extreme(of, args["kind"].word, span)
    if question.kind == "at_each":
        return AtEach(of, args["event"].name, span)
    if question.kind == "at":
        if "event" in args:
            return At(of, Event(args["event"].name, 1, span), span)
        return At(of, args["time"].to_quantity(), span)
    raise TypeError(f"a question of the kind {question.kind!r} is not answered here (W6 to W8)")


def _engine_value(value):
    """An I4 value as the engine's value: a quantity from its three binary64 numbers, a vector from its components."""
    if isinstance(value, F.Vector):
        return Vector(*(component.to_quantity() for component in value.components))
    return value.to_quantity()


def _span(text: str) -> errors.Span:
    """A span of the form, FILE:LINE:FIRST-LAST (E1), as the errors module keeps it."""
    match = _SPAN.match(text)
    if match is None:
        raise ValueError(f"a span is FILE:LINE:FIRST-LAST, not {text!r} (E1)")
    return errors.Span(match.group(1), int(match.group(2)), int(match.group(3)), int(match.group(4)))


def _past_stop(run, what: str, last: float) -> str:
    """The E802 reason of a moment or a window past the stop, naming the stop as the program wrote it (B25b)."""
    named = f" ({run.stop})" if getattr(run, "stop", "") else ""
    return f"{what} is past the stop at {last:g} s{named}"


def _answer(run, question) -> Answer:
    if isinstance(question, Compare):
        return _compare(run, question)
    if isinstance(question, Evidence):
        return _evidence(run, question)
    if isinstance(question, Variant):
        raise TypeError("a variant needs the form's other run: call variant(make_run, question) (W7)")
    if isinstance(question, VectorAt):
        return _vector(run, question)
    value, label = _value(run, question)
    return Answer(value=value, label=label, run=run)


def _vector(run, question: VectorAt) -> Answer:
    """A vector reading: each axis's reading (answer), its values as a Vector; the first axis's error stands for all
    (E802), and the label is estimated where any axis's is."""
    parts = [answer(run, part) for part in question.parts]
    for part in parts:
        if part.error is not None:
            return Answer(error=part.error, run=run)
    label = "estimated" if any(part.label == "estimated" for part in parts) else "proven"
    return Answer(value=Vector(*(part.value for part in parts)), label=label, run=run)


def _value(run, question):
    if isinstance(question, Constant):
        return question.value, "proven"
    if isinstance(question, (Arith, Negate, Power, Call)):
        return _expression(run, question)
    scene = run.scene
    label = "estimated" if readings.world_estimate(scene) is not None else "proven"
    if isinstance(question, At):
        if isinstance(question.moment, Event):
            occurrence = _occurrence(run, question.moment)
            return _hull(run, question.of, _span_of(occurrence), occurrence), label
        return _at(run, question.of, _seconds(question.moment)), label
    if isinstance(question, AtEach):
        occurrences = _occurrences(run, question.label)
        return [_hull(run, question.of, _span_of(o), o) for o in occurrences], label
    if isinstance(question, Extreme):
        return _extreme(run, question.of, question.kind), label
    if isinstance(question, (Window, Event)):
        event = question.event if isinstance(question, Window) else question
        occurrence = _occurrence(run, event)
        if hasattr(occurrence.watch, "part"):  # an action world's watch: its window is an estimate (A10.14)
            label = "estimated"
        return occurrence.window, label
    raise TypeError(f"a question of the kind {type(question).__name__} is not answered here (W6 to W9)")


def _expression(run, question):
    """An expression over readings (W6): each operand's range, then the engine's operation on the ranges (evaluate's
    operations), the label "estimated" where an operand is. A refusal of the engine's arithmetic is E406 at the
    expression's span (S19)."""
    if isinstance(question, Arith):
        parts = [_value(run, question.left), _value(run, question.right)]

        def compute():
            return evaluate.combine_values(question.op, parts[0][0], parts[1][0])
    elif isinstance(question, Negate):
        parts = [_value(run, question.of)]

        def compute():
            return evaluate.negate_value(parts[0][0])
    elif isinstance(question, Power):
        parts = [_value(run, question.of)]

        def compute():
            return evaluate.power_value(parts[0][0], question.exponent)
    else:
        parts = [_value(run, arg) for arg in question.args]

        def compute():
            return evaluate.call_value(question.name, [value for value, _ in parts])
    label = "estimated" if any(part_label == "estimated" for _, part_label in parts) else "proven"
    try:
        return compute(), label
    except (ArithmeticError, ValueError, DimensionError) as refusal:
        raise _Refused(errors.Error(
            code="E406", primary=question.span,
            message=f"the engine's arithmetic refuses this expression: {refusal}",
            help=errors.CODES["E406"]["help"],
        )) from None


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
    """A reading at moment t (seconds): the quadratic of the step that holds it, or the sample at a sample's moment."""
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
    return _occurrence(run, event).window


def _occurrence(run, event: Event):
    """The k-th occurrence of the event, with a proven window (W6)."""
    occurrences = _occurrences(run, event.label)
    if not occurrences:
        raise _Cannot(f"the event {event.label} never occurs in the run")
    if event.k > len(occurrences):
        raise _Cannot(f"{event.label} occurs {len(occurrences)} times; there is no occurrence {event.k}")
    occurrence = occurrences[event.k - 1]
    if occurrence.window is None:
        raise _Cannot(f"the window of {event.label} occurrence {event.k} is not proven")
    return occurrence


def _span_of(occurrence):
    window = occurrence.window
    if window is None:
        raise _Cannot("an occurrence has no proven window")
    return (window.lower, window.upper)


# ---- W8 and W9 -------------------------------------------------------------------------------------------------------


def _compare(run, question: Compare) -> Answer:
    """compare (W8): the verdict is proven from the two sides' ranges; it is labelled estimated where either side is."""
    left, right = _answer(run, question.left), _answer(run, question.right)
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


def evidence_row(run, question: Evidence):
    """The row of an `evidence` line (W9) as a preset's evidence function gives it: (theory, prediction, measurement)
    and, where the line has `with model`, the model error of the run's scene named by the label as a fourth
    (`Preset.evidence`, `readings.evidence_rows`). A label the scene does not hold is E802 (_Cannot)."""
    prediction, _ = _value(run, question.prediction)
    measurement = datasets.find(question.key)[question.label]
    if question.model_label is None:
        return (question.theory, prediction, measurement)
    models = run.scene.model_errors()
    if question.model_label not in models:
        raise _Cannot(f"there is no model error {question.model_label!r} in the program")
    return (question.theory, prediction, measurement, models[question.model_label])


def _evidence(run, question: Evidence) -> Answer:
    """evidence (W9, S25): the prediction's range against the dataset's measurement, through simulation.data.compare.
    The model error is the run's scene's, named by its label (`with model`); a label the program does not hold is E802."""
    prediction, label = _value(run, question.prediction)
    measurement = question.measurement
    if measurement is None:
        measurement = datasets.find(question.key)[question.label]
    model = None
    if question.model_label is not None:
        models = run.scene.model_errors()
        if question.model_label not in models:
            raise _Cannot(f"there is no model error {question.model_label!r} in the program")
        model = models[question.model_label]
    try:
        comparison = data.compare(question.theory, prediction, measurement, model)
    except DimensionError as refusal:  # S25: the prediction, the record and the model error share one dimension
        raise _Refused(errors.Error(
            code="E415", primary=question.span,
            message=f"the prediction is in {prediction.dimension}, and the record in {measurement.value.dimension}"
                    f" (or its model error): {refusal}",
            help=errors.CODES["E415"]["help"],
        )) from None
    return Answer(value=comparison, label=label, run=run)
