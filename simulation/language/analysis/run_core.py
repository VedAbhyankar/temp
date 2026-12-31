"""Core execution of a lowered Form on a fresh Scene (W5), independent of `pipeline.py`."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from simulation.mechanics import action_watches
from simulation.observables import readings
from simulation.language.frontend import errors
from simulation.language.lowering import form as F
from simulation.language.lowering.values import NONE, to_engine_value as _engine  # noqa: F401
from simulation.scene import Scene

MAKERS = (
    "add_body",
    "add_object",
    "add_rate_object",
    "add_rigid_body",
    "add_path",
    "add_curve",
    "add_static_body",
    "add_string",
    "add_rocket",
    "add_source",
    "add_geodesic_body",
    "add_light_ray",
)
NAMED_BY_THEIR_NAME = {
    "add_field_grid": "field_grid",
    "add_ring": "ring",
    "add_bar_on_rails": "bar_on_rails",
    "add_copper_tube": "copper_tube",
    "carry_magnet": "magnet",
    "add_optical_table": "optical_table",
    "add_wave_bench": "wave_bench",
    "add_gas": "gas",
    "add_kac_ring": "kac_ring",
    "add_spin_lattice": "spin_lattice",
    "add_wave_function": "wave_function",
    "add_wave_plane": "wave_plane",
    "add_atom": "atom",
    "add_universe": "universe",
    "add_comoving_galaxy": "comoving_galaxy",
}
GENERAL_SOLVER_FIELDS = (
    "add_fluid_box",
    "add_acoustic_box",
    "add_acoustic_3d",
    "add_maxwell_fdtd",
    "add_gpe_field",
    "add_lindblad_system",
    "add_elastic_solid",
    "add_fem_domain",
    "add_plasma_mhd",
    "add_vlasov_plasma",
    "add_dirac_field",
    "add_eigen_well",
    "add_rg_flow",
    "add_bssn_spacetime",
    "add_bridge",
    "add_microphone",
    "add_coupling",
    "add_mesh_world",
    "add_unified_world",
    "add_world_entity",
    "add_reacting_flow",
    "add_adaptive_fem3d",
    "add_fluid_box_3d",
    "add_reacting_flow_3d",
    "add_elasticity_fem3d",
    "add_nonlinear_fem3d",
    "add_unstructured_cfd_3d",
    "add_gpu_compute",
)
_SPAN = re.compile(r"^(.+):(\d+):(\d+)-(\d+)$")


@dataclass(frozen=True)
class Run:
    """The outcome of one run: Scene, declared names, call returns, stop state, and any errors."""

    scene: object
    names: dict
    returned: tuple
    stopped: bool
    errors: tuple = ()
    stop: str = ""

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass(frozen=True)
class Made:
    """The calls of a form applied on a fresh Scene prior to running."""

    scene: object
    names: dict
    returned: tuple
    failed: object = None


def make_calls(form: F.Form, *, scene_factory=Scene) -> Made:
    """Execute each call in `form` on a fresh Scene, stopping at the first refusal."""
    scene = scene_factory()
    names: dict = {}
    pool: dict = {}
    labels = {watch.call: watch.label for watch in form.watches}
    returned: list = []
    for position, call in enumerate(form.calls):
        passed: dict = {}
        try:
            kwargs = {name: _engine(argument.value, names, pool) for name, argument in call.args.items()}
            passed = kwargs.copy()
            result = getattr(scene, call.method)(**kwargs)
        except Exception as failure:  # noqa: BLE001
            failed = _failed(scene, names, returned, call, failure, passed, form)
            return Made(scene, names, tuple(returned), failed)
        returned.append(result)
        if call.method == "add_field_system":
            from simulation.solvers.field_world import FieldBody

            for body in result.bodies:
                names[("body", body.name)] = FieldBody(result, body.name)
            for comp in result.components:
                names[("field", comp)] = result
        if call.method == "add_equation_system":
            for name in result.vars:
                names[("variable", name)] = result
        if call.method == "add_action_system":
            for part in action_watches.parts(result):
                names[(part.kind, part.name)] = part
        if call.method == "add_lagrangian_system" and isinstance(call.args["name"].value, F.Text):
            names[("system", call.args["name"].value.text)] = call.args["name"].value.text
        elif call.method == "add_chain" and isinstance(call.args["name"].value, F.Text):
            names[("chain", call.args["name"].value.text)] = tuple(result)
        elif call.method == "add_light_clock" and isinstance(call.args["name"].value, F.Text):
            names[("body", call.args["name"].value.text)] = scene.light_clocks()[call.args["name"].value.text][0]
        elif call.method == "add_string" and isinstance(call.args["name"].value, F.Text):
            names[("string", call.args["name"].value.text)] = call.args["name"].value.text
        elif call.method in MAKERS and "name" in call.args and isinstance(call.args["name"].value, F.Text):
            names[("body", call.args["name"].value.text)] = getattr(result, "id", result)
            if "x" in kwargs:
                names[("place", call.args["name"].value.text)] = kwargs["x"]
        if call.method in GENERAL_SOLVER_FIELDS and isinstance(call.args["name"].value, F.Text):
            names[("field", call.args["name"].value.text)] = result
        if call.method in NAMED_BY_THEIR_NAME and isinstance(call.args["name"].value, F.Text):
            names[(NAMED_BY_THEIR_NAME[call.method], call.args["name"].value.text)] = call.args["name"].value.text
        if call.method in ("add_path", "add_curve") and isinstance(call.args["name"].value, F.Text):
            names[("path", call.args["name"].value.text)] = result
        if position in labels:
            names[("watch", labels[position])] = result
    return Made(scene, names, tuple(returned))


def run(form: F.Form, *, scene_factory=Scene) -> Run:
    """Apply `form` onto a fresh Scene and run to its stop."""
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
    """Program metadata extracted before running: name, tier, axes, defaults, watches, asks, stop."""

    name: str
    tier: str
    axes: int
    defaults: tuple
    watches: tuple
    asks: tuple
    stop: str


@dataclass(frozen=True)
class Built:
    """A built but unrun Scene with its record, names, sources, and any diagnostic errors."""

    scene: object = None
    record: object = None
    errors: tuple = ()
    sources: dict = field(default_factory=dict)
    reason: str = ""
    names: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.scene is not None


def build_form(form: F.Form, *, sources=None, scene_factory=Scene) -> Built:
    """Apply a lowered Form onto a Scene without running it."""
    made = make_calls(form, scene_factory=scene_factory)
    if made.failed is not None:
        return Built(errors=made.failed.errors, sources=sources or {})
    tier = form.tier.stated if form.tier.stated is not None else form.tier.needed
    record = Record(
        name=form.header["title"].text,
        tier=tier,
        axes=form.axes,
        defaults=tuple(d.sentence for d in form.defaults),
        watches=tuple(w.label for w in form.watches),
        asks=tuple(form.questions),
        stop=_stop_text(form),
    )
    return Built(made.scene, record, sources=sources or {}, names=made.names)


def _stop_text(form: F.Form) -> str:
    """The form's stop written as text."""
    for call in form.calls:
        if call.method == "stop_when":
            return f"stop when {call.args['watch'].value.name}"
        if call.method == "stop_at_time":
            return f"stop at {call.args['time'].cause}"
    return ""


def _failed(scene, names, returned, call, failure, passed, form, where=None) -> Run:
    """Classify a Scene failure as E801 (refusal behind a registered assumption) or E901."""
    span = _span_of(call, failure, passed) if call is not None else _parse(where)
    ids = readings.assumptions_behind(failure)
    message = str(failure) or repr(failure)
    key = failure.args[0] if isinstance(failure, KeyError) and failure.args else None
    missing_name = isinstance(key, tuple) and len(key) == 2 and all(isinstance(k, str) for k in key)
    if missing_name:
        message = f"the run holds no {key[0]} named {key[1]}, so this line cannot reach it."
    own = getattr(failure, "code", None)
    if isinstance(own, str) and own in errors.CODES:
        error = errors.Error(own, span, message, errors.CODES[own]["help"])
    elif ids:
        error = errors.Error("E801", span, message, _help(ids))
    elif missing_name:
        error = errors.Error("E801", span, message, f"name a {key[0]} that the run declares")
    else:
        error = errors.Error(
            "E901",
            span,
            f"the compiler failed on this line: {type(failure).__name__}: {failure}",
            "report it; the program may be correct",
        )
    return Run(scene, names, tuple(returned), False, (error,))


def _span_of(call, failure, passed) -> errors.Span:
    """Locate the argument span matching the failing value in the traceback frames."""
    frames = []
    tb = failure.__traceback__
    while tb is not None:
        frames.append(tb.tb_frame)
        tb = tb.tb_next
    for frame in reversed(frames[1:]):
        for local in frame.f_locals.values():
            for name, value in passed.items():
                if local is value and name in call.args and call.args[name].span is not None:
                    return _parse(call.args[name].span)
    return _parse(call.span)


def _parse(text: str) -> errors.Span:
    match = _SPAN.match(text)
    if match is None:
        raise ValueError(f"expected FILE:LINE:FIRST-LAST span, received {text!r} (E1)")
    file, line, first, last = match.group(1), int(match.group(2)), int(match.group(3)), int(match.group(4))
    return errors.Span(file, line, first, last)


def _help(ids) -> str:
    titles = {entry["id"]: entry["title"] for entry in readings.assumptions_held()}
    return "the assumption behind it: " + "; ".join(f"{i} ({titles.get(i, 'no title')})" for i in ids)
