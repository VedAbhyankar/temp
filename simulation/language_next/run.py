"""Sprint B24 of docs/project/plans/language_spec.md (section 12.2): the run of W5, a lowered form made on a Scene.

run(form) builds a fresh Scene, makes the form's calls in the form's order, each argument turned into its engine value
(I4): a quantity from its three binary64 numbers, a vector from its components, a word or a switch or a count or a text
as it stands, the word none as None (B23's ruling, section 12.5), a reference as the id its declaring call returned (a
body's name gives the id add_body returned; a watch's label gives the Watch that watch_position returned). Then it runs
the Scene to its stop (Scene.run, bounded by RUN_STEP_LIMIT, A0.33).

A call the Scene refuses is E801 (E6): the Scene's message, the assumption behind the refusal (readings.assumptions_behind,
A0.39) and the span of the argument that filled the parameter at fault. The parameter is the one whose value the Scene's
check holds: the object passed in is found among the locals of the frames the refusal passed through, so a check of
dt names dt. An argument with no span, or no such frame, leaves the statement's span. Any other exception, of the
compiler or of the engine outside its refusals, is E901 (E7) at the statement's span, with the exception's name.

run returns a Run with the Scene, the names, what each call returned, whether the stop was reached, and the errors; the
run stops at its first error and reports it. Each error is an errors.Error, so the caller formats it with errors.

Standard library and the sibling modules of simulation/language_next, and the simulation's own modules (readings, scene)
and mathematics/ only.
"""

from __future__ import annotations

import importlib
import re
from dataclasses import dataclass

from mathematics.vector import Vector
from simulation import readings
from simulation.language_next import errors, form as F
from simulation.scene import Scene

NONE = "none"  # the word that lowers to Python's None (B23, section 12.5)
MAKERS = ("add_body", "add_object", "add_rate_object", "add_rigid_body", "add_path")  # the calls that declare a body
_SPAN = re.compile(r"^(.+):(\d+):(\d+)-(\d+)$")  # E1 as text: FILE:LINE:FIRST-LAST


@dataclass(frozen=True)
class Run:
    """The outcome of one run: the Scene, the names it made (("body", name) -> id, ("watch", label) -> Watch), what each
    call returned in the form's order, whether the stop was reached, and the errors (none when the run went through)."""

    scene: object
    names: dict
    returned: tuple
    stopped: bool
    errors: tuple = ()
    stop: str = ""  # the stop as the program wrote it, "stop when w1" or "stop at 3 s" (B25b, E802's naming)

    @property
    def ok(self) -> bool:
        return not self.errors


def run(form: F.Form, *, scene_factory=Scene) -> Run:
    """The run of a form (W5): its calls on a fresh Scene, then its stop. Stops at the first error."""
    scene = scene_factory()
    names: dict = {}
    pool: dict = {}  # the engine's quantities, one object per distinct form value (see _engine)
    labels = {watch.call: watch.label for watch in form.watches}
    returned: list = []
    for position, call in enumerate(form.calls):
        passed: dict = {}
        try:
            kwargs = {name: _engine(argument.value, names, pool) for name, argument in call.args.items()}
            passed = kwargs.copy()
            result = getattr(scene, call.method)(**kwargs)
        except Exception as failure:  # noqa: BLE001 - every failure is classified here (E801 or E901)
            return _failed(scene, names, returned, call, failure, passed, form)
        returned.append(result)
        if call.method in MAKERS and "name" in call.args and isinstance(call.args["name"].value, F.Text):
            # a body with no id (add_path's PrescribedPath) is named by the object add_path returns
            names[("body", call.args["name"].value.text)] = getattr(result, "id", result)
        if position in labels:
            names[("watch", labels[position])] = result
    try:
        stopped = bool(scene.run())
    except Exception as failure:  # noqa: BLE001
        stop = next((c for c in form.calls if c.method.startswith("stop")), None)
        where = stop.span if stop is not None else f"{form.source.path}:1:1-1"
        return _failed(scene, names, returned, None, failure, {}, form, where=where)
    return Run(scene, names, tuple(returned), stopped, stop=_stop_text(form))


def _stop_text(form: F.Form) -> str:
    """The form's stop as the program wrote it (B25b): "stop when w1", or "stop at" and the time's own text."""
    for call in form.calls:
        if call.method == "stop_when":
            return f"stop when {call.args['watch'].value.name}"
        if call.method == "stop_at_time":
            return f"stop at {call.args['time'].cause}"
    return ""


def _engine(value, names, pool=None):
    """An I4 value as the engine's argument (W5).

    A quantity is one object per distinct form value: the pool holds the Quantity made for each, so a pure value written
    twice (surface_pull(earth) in two bodies) reaches the engine as one quantity. The engine tracks identity: x - x is
    exactly zero only for the same object (A0.20, mathematics/quantity.py), while two equal copies differ by their
    ranges (0 +- 1.2e-7 for the accelerations of two bodies in one field). Correlated ranges are what make a meeting of
    two bodies in the same field a line (A0.11, physics/kinematics/line_closed_form.py). The key is the three binary64
    numbers' bits, so -0.0 and 0.0 stay two quantities, as the program writes them."""
    if isinstance(value, F.QuantityValue):
        if pool is None:
            return value.to_quantity()
        key = (value.value.hex(), value.lower.hex(), value.upper.hex(), value.dimension, value.angle)
        if key not in pool:
            pool[key] = value.to_quantity()
        return pool[key]
    if isinstance(value, F.Vector):
        return Vector(*(_engine(component, names, pool) for component in value.components))
    if isinstance(value, F.Text):
        return value.text
    if isinstance(value, F.Count):
        return value.n
    if isinstance(value, F.Switch):
        return value.on
    if isinstance(value, F.Word):
        return None if value.word == NONE else value.word
    if isinstance(value, F.Reference):
        return names[(value.kind, value.name)]
    if isinstance(value, F.Build):
        module, _, attribute = value.builder.rpartition(".")
        builder = getattr(importlib.import_module(module), attribute)
        return builder(**{name: _engine(part, names, pool) for name, part in value.args.items()})
    raise NotImplementedError(f"a value of the kind {type(value).__name__} has no engine value yet (W5)")


def _failed(scene, names, returned, call, failure, passed, form, where=None) -> Run:
    """The error of a failure: E801 where the Scene refuses (an assumption behind it), else E901."""
    if call is not None:
        span = _span_of(call, failure, passed)
    else:
        span = _parse(where)
    ids = readings.assumptions_behind(failure)
    if ids:
        error = errors.Error("E801", span, str(failure) or repr(failure), _help(ids))
    else:
        error = errors.Error("E901", span, f"the compiler failed on this line: {type(failure).__name__}: {failure}",
                             "report it; the program may be correct")
    return Run(scene, names, tuple(returned), False, (error,))


def _span_of(call, failure, passed) -> errors.Span:
    """The argument's span where the refusal's frames hold the value that filled it; else the call's span."""
    frames = []
    tb = failure.__traceback__
    while tb is not None:
        frames.append(tb.tb_frame)
        tb = tb.tb_next
    for frame in reversed(frames[1:]):  # the innermost frame first; the run's own frame holds no argument
        for local in frame.f_locals.values():
            for name, value in passed.items():
                if local is value and name in call.args and call.args[name].span is not None:
                    return _parse(call.args[name].span)
    return _parse(call.span)


def _parse(text: str) -> errors.Span:
    match = _SPAN.match(text)
    if match is None:
        raise ValueError(f"a span is FILE:LINE:FIRST-LAST, not {text!r} (E1)")
    file, line, first, last = match.group(1), int(match.group(2)), int(match.group(3)), int(match.group(4))
    return errors.Span(file, line, first, last)


def _help(ids) -> str:
    titles = {entry["id"]: entry["title"] for entry in readings.assumptions_held()}
    return "the assumption behind it: " + "; ".join(f"{i} ({titles.get(i, 'no title')})" for i in ids)
