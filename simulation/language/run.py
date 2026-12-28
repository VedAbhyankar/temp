"""The run of a form (W5): its calls made on a fresh Scene, then the Scene run to its stop.

Each argument becomes its engine value (I4): a quantity from its three binary64 numbers, a vector from its components,
the word none as None, a reference as the id its declaring call returned. The run is bounded by RUN_STEP_LIMIT (A0.33).

A call the Scene refuses is E801 (E6), with the Scene's message, the assumption behind the refusal and the span of the
argument at fault (found among the locals of the refusal's frames). Any other exception is E901 (E7). The run stops at
its first error. run() returns a Run: the Scene, the names, what each call returned, the stop and the errors.
"""

from __future__ import annotations

import importlib
import re
from dataclasses import dataclass, field

from mathematics.vector import Vector
from simulation import readings
from simulation import action_watches
from simulation.language import errors, form as F, pipeline
from simulation.scene import Scene

NONE = "none"  # the word that lowers to Python's None (B23, section 12.5)
MAKERS = ("add_body", "add_object", "add_rate_object", "add_rigid_body", "add_path", "add_curve", "add_static_body",
          "add_string", "add_rocket", "add_source", "add_geodesic_body", "add_light_ray")  # the calls that declare a name
# The calls whose thing the Scene keeps by the name given: the kind a reference to it holds (`ref magnet`, `ref field_grid`)
NAMED_BY_THEIR_NAME = {"add_field_grid": "field_grid", "add_ring": "ring", "add_bar_on_rails": "bar_on_rails",
                       "add_copper_tube": "copper_tube", "carry_magnet": "magnet",
                       "add_optical_table": "optical_table", "add_wave_bench": "wave_bench",  # decision A10.5
                       "add_gas": "gas", "add_kac_ring": "kac_ring", "add_spin_lattice": "spin_lattice",  # A11.14
                       "add_wave_function": "wave_function", "add_wave_plane": "wave_plane",
                       "add_atom": "atom", "add_universe": "universe",
                       "add_comoving_galaxy": "comoving_galaxy"}  # A11.21, A14a.17, A16b.4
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


@dataclass(frozen=True)
class Made:
    """The calls of a form made on a fresh Scene and not yet run (W5): the Scene, the names, what each call returned,
    and the Run that reports the first refused call (None when every call was made)."""

    scene: object
    names: dict
    returned: tuple
    failed: object = None  # a Run with the errors, or None


def make_calls(form: F.Form, *, scene_factory=Scene) -> Made:
    """Make the form's calls in the form's order on a fresh Scene, each argument turned into its engine value; no run.
    Stops at the first refused call. The one loop of W5: run and the sandbox's open both make the calls here."""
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
            failed = _failed(scene, names, returned, call, failure, passed, form)
            return Made(scene, names, tuple(returned), failed)
        returned.append(result)
        if call.method == "add_field_system":  # A10.32: its bodies named as bodies, its fields by name
            from simulation.solvers.field_world import FieldBody
            for body in result.bodies:
                names[("body", body.name)] = FieldBody(result, body.name)
            for comp in result.components:
                names[("field", comp)] = result
        if call.method == "add_equation_system":  # A10.41: its variables by name
            for name in result.vars:
                names[("variable", name)] = result
        if call.method == "add_action_system":  # A1: its particles are named as bodies, its coordinates by name
            for part in action_watches.parts(result):
                names[(part.kind, part.name)] = part
        if call.method == "add_lagrangian_system" and isinstance(call.args["name"].value, F.Text):
            # a system (Tier 10) is kept by its name in the Scene, which the twin, the cloud and the section take
            names[("system", call.args["name"].value.text)] = call.args["name"].value.text
        elif call.method == "add_chain" and isinstance(call.args["name"].value, F.Text):
            # decision A11.15: a chain is named by the ids of its masses, in order, which a strike takes
            names[("chain", call.args["name"].value.text)] = tuple(result)
        elif call.method == "add_light_clock" and isinstance(call.args["name"].value, F.Text):
            # decision A11.16: a light clock is named as a body by its first mirror, whose proper time is the clock's
            names[("body", call.args["name"].value.text)] = scene.light_clocks()[call.args["name"].value.text][0]
        elif call.method == "add_string" and isinstance(call.args["name"].value, F.Text):
            # K13: a string is named by its own name, which pluck's reference holds
            names[("string", call.args["name"].value.text)] = call.args["name"].value.text
        elif call.method in MAKERS and "name" in call.args and isinstance(call.args["name"].value, F.Text):
            # a body with no id (add_path's PrescribedPath) is named by the object add_path returns
            names[("body", call.args["name"].value.text)] = getattr(result, "id", result)
            if "x" in kwargs:  # K11: a body's place as it was made, which its joints' anchors are taken from
                names[("place", call.args["name"].value.text)] = kwargs["x"]
        if call.method in NAMED_BY_THEIR_NAME and isinstance(call.args["name"].value, F.Text):
            # a thing the Scene keeps by its own name is named by it: a grid (K18), a ring, a bar, a tube, a magnet (K17)
            names[(NAMED_BY_THEIR_NAME[call.method], call.args["name"].value.text)] = call.args["name"].value.text
        if call.method in ("add_path", "add_curve") and isinstance(call.args["name"].value, F.Text):
            # K18: a path is named by the object add_path returned (a body too, below), which a moving charge holds
            names[("path", call.args["name"].value.text)] = result
        if position in labels:
            names[("watch", labels[position])] = result
    return Made(scene, names, tuple(returned))


def run(form: F.Form, *, scene_factory=Scene) -> Run:
    """The run of a form (W5): its calls on a fresh Scene, then its stop. Stops at the first error."""
    made = make_calls(form, scene_factory=scene_factory)
    if made.failed is not None:
        return made.failed
    scene, names, returned = made.scene, made.names, made.returned
    try:
        stopped = bool(scene.run())
    except Exception as failure:  # noqa: BLE001
        stop = next((c for c in form.calls if c.method.startswith("stop")), None)
        where = stop.span if stop is not None else f"{form.source.path}:1:1-1"
        return _failed(scene, names, returned, None, failure, {}, form, where=where)
    return Run(scene, names, returned, stopped, stop=_stop_text(form))


@dataclass(frozen=True)
class Record:
    """A program's record (T2), read before any run: its name (the header's scene), its tier and axes, its defaults
    (S35), its watches' labels, its asks (W6 to W10, the questions) and its stop as the program wrote it (B25b)."""

    name: str
    tier: str
    axes: int
    defaults: tuple
    watches: tuple
    asks: tuple
    stop: str


@dataclass(frozen=True)
class Built:
    """A program built and not run (the sandbox's open): its Scene with every call made, its record, and the errors
    that stopped it (E1 each, with the sources of their files). `reason` says why a checked program does not lower yet."""

    scene: object = None
    record: object = None
    errors: tuple = ()
    sources: dict = field(default_factory=dict)
    reason: str = ""
    names: dict = field(default_factory=dict)  # the names the calls made (as run's Run carries them, for the answers)

    @property
    def ok(self) -> bool:
        return self.scene is not None


def build(text: str, *, file: str, folder=None, scene_factory=Scene) -> Built:
    """A program's text, checked and lowered, with its calls made on a Scene and not run (W5 without scene.run())."""
    checked = pipeline.check(text, file=file, folder=folder)
    if checked.errors or checked.form is None:
        reason = "" if checked.errors else checked.lowering
        return Built(errors=checked.errors, sources=checked.sources, reason=reason)
    return build_form(checked.form, sources=checked.sources, scene_factory=scene_factory)


def build_form(form: F.Form, *, sources=None, scene_factory=Scene) -> Built:
    """A lowered form's calls made on a Scene and not run: the sandbox's open, from a source (build) or from a linked
    artifact (tools/world.py open FILE.world)."""
    made = make_calls(form, scene_factory=scene_factory)
    if made.failed is not None:
        return Built(errors=made.failed.errors, sources=sources or {})
    tier = form.tier.stated if form.tier.stated is not None else form.tier.needed
    record = Record(name=form.header["title"].text, tier=tier, axes=form.axes,
                    defaults=tuple(d.sentence for d in form.defaults),
                    watches=tuple(w.label for w in form.watches), asks=tuple(form.questions),
                    stop=_stop_text(form))
    return Built(made.scene, record, sources=sources or {}, names=made.names)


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
    if isinstance(value, F.Pair):  # a bend's range, `0 to 2`: the (low, high) tuple the Scene's bend takes (D22)
        return (_engine(value.low, names, pool), _engine(value.high, names, pool))
    if isinstance(value, F.Count):
        return value.n
    if isinstance(value, F.Switch):
        return value.on
    if isinstance(value, F.Word):
        return None if value.word == NONE else value.word
    if isinstance(value, F.Reference):
        return names[(value.kind, value.name)]
    if isinstance(value, F.Anchor):  # K11: the body's place as it was made, and the offset (A8.15, a place now)
        place = names[("place", value.reference.name)]
        if value.offset is None:
            return place
        return place + _engine(value.offset, names, pool)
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
    message = str(failure) or repr(failure)
    key = failure.args[0] if isinstance(failure, KeyError) and failure.args else None
    if isinstance(key, tuple) and len(key) == 2 and all(isinstance(k, str) for k in key):  # a name the run lacks
        message = f"the run holds no {key[0]} named {key[1]}, so this line cannot reach it."
    own = getattr(failure, "code", None)  # a refusal that names its own code (Tier 15b's spacetime: E803 to E808)
    if isinstance(own, str) and own in errors.CODES:
        error = errors.Error(own, span, message, errors.CODES[own]["help"])
    elif ids:
        error = errors.Error("E801", span, message, _help(ids))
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
