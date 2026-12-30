"""Public Python SDK for the verified physics compiler, general solvers, and epistemic layer.

This module exposes one cohesive programmatic surface covering both architectural layers defined in
`docs/project/GOAL.md`:

- Base general solver layer: `.scene` compilation (`compile_scene`, `compile_file`), Python
  interval emission (`emit_scene`), execution (`run_scene`), symbolic principles and Noether
  conservation analysis (`inspect_principles`), plus direct multi-physics composition via
  `WorldState`, `WorldRunner`, and the solver `Term` adapters.
- Opt-in granular and empirical layer: two-axis theory-tree inspection and adaptive handover maps
  (`theory_tree`, `infer_theory`), registered `A<tier>.<n>` assumption lookup
  (`list_assumptions`, `get_assumption`), and primary-source empirical dataset comparison in
  standard uncertainties (`list_datasets`, `get_dataset`, `compare_with_dataset`).

Every numerical output preserves outward-rounded binary64 interval bounds `(value, lower, upper)`,
SI dimensions, epistemic labels (`"proven"` or `"estimated"`), and registry assumption IDs.

Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

import json
import math
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from mathematics.core.quantity import Dimension, Quantity
from mathematics.geometry.vector import Vector
from physics import assumptions as assumption_registry
from physics.kinematics.records import UpperLimit
from physics.theories import grid as theory_grid, tree as theory_tree_mod
from simulation.epistemic import data as data_mod
from simulation import datasets as datasets_mod
from simulation.language.lowering import action as language_action
from simulation.language.analysis import (
    answers as language_answers,
    principles as language_principles,
    regime as language_regime,
    run as language_run,
)
from simulation.language.codegen import (
    emit as language_emit,
    emit_targets as language_emit_targets,
)
from simulation.language import pipeline as language_pipeline
from simulation.solvers.state import (
    ActionTerm,
    CouplingTerm,
    EnsembleTerm,
    EquationTerm,
    FieldEquationTerm,
    FieldSlot,
    FieldTerm,
    FluidProjectionTerm,
    SpacetimeTerm,
    Term,
    WorldRunner,
    WorldState,
)

ROOT = Path(__file__).resolve().parents[2]
WORLDS_DIR = ROOT / "worlds"

__all__ = [
    "ActionTerm",
    "CompileResult",
    "CouplingTerm",
    "DiagnosticRecord",
    "EmitResult",
    "EnsembleTerm",
    "EquationTerm",
    "FieldEquationTerm",
    "FieldSlot",
    "FieldTerm",
    "FluidProjectionTerm",
    "PrinciplesResult",
    "QuantityRecord",
    "RunResult",
    "SpacetimeTerm",
    "Term",
    "TheoryResult",
    "WorldRunner",
    "WorldState",
    "compare_with_dataset",
    "compile_file",
    "compile_scene",
    "emit_scene",
    "get_assumption",
    "get_dataset",
    "infer_theory",
    "inspect_principles",
    "list_assumptions",
    "list_datasets",
    "list_worlds",
    "run_file",
    "run_scene",
    "theory_tree",
]


def _json_clean(obj: Any) -> Any:
    """Convert nested dataclasses, tuples, Paths, and non-finite floats into JSON-safe values."""
    if isinstance(obj, float):
        if math.isnan(obj):
            return "NaN"
        if math.isinf(obj):
            return "Infinity" if obj > 0 else "-Infinity"
        return obj
    if isinstance(obj, Path):
        return obj.as_posix()
    if isinstance(obj, dict):
        return {str(k): _json_clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_clean(v) for v in obj]
    return obj


@dataclass(frozen=True)
class QuantityRecord:
    """Serialized outward-rounded binary64 quantity preserving bounds and SI dimension."""

    value: float
    lower: float
    upper: float
    radius: float
    dimension: str
    label: str = "proven"

    @classmethod
    def from_quantity(cls, q: Quantity, *, label: str = "proven") -> QuantityRecord:
        return cls(
            value=float(q.value),
            lower=float(q.lower),
            upper=float(q.upper),
            radius=float(q.radius),
            dimension=str(q.dimension),
            label=label,
        )

    def to_dict(self) -> dict[str, Any]:
        return _json_clean(asdict(self))


@dataclass(frozen=True)
class DiagnosticRecord:
    """One structured compiler or runtime diagnostic carrying exact span and help text."""

    code: str
    file: str
    line: int
    col_start: int
    col_end: int
    message: str
    help: str = ""

    @classmethod
    def from_error(cls, err) -> DiagnosticRecord:
        span = getattr(err, "primary", None)
        return cls(
            code=str(getattr(err, "code", "")),
            file=str(getattr(span, "file", "")) if span is not None else "",
            line=int(getattr(span, "start_line", 1)) if span is not None else 1,
            col_start=int(getattr(span, "start_col", 1)) if span is not None else 1,
            col_end=int(getattr(span, "end_col", 1)) if span is not None else 1,
            message=str(getattr(err, "message", "")),
            help=str(getattr(err, "help", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return _json_clean(asdict(self))


@dataclass
class CompileResult:
    """Structured outcome of compiling a `.scene` program through lex, parse, link, check, and lower."""

    ok: bool
    file: str
    title: str = ""
    tier_stated: str | None = None
    tier_needed: str | None = None
    axes: int = 1
    diagnostics: list[DiagnosticRecord] = field(default_factory=list)
    report: str = ""
    lowering_reason: str = ""
    action_summary: dict[str, Any] | None = None
    emittable: bool = False
    emit_method: str | None = None
    emit_reason: str = ""
    _checked: Any = field(default=None, repr=False, compare=False)

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "ok": self.ok,
            "file": self.file,
            "title": self.title,
            "tier_stated": self.tier_stated,
            "tier_needed": self.tier_needed,
            "axes": self.axes,
            "diagnostics": [d.to_dict() for d in self.diagnostics],
            "report": self.report,
            "lowering_reason": self.lowering_reason,
            "action_summary": self.action_summary,
            "emittable": self.emittable,
            "emit_method": self.emit_method,
            "emit_reason": self.emit_reason,
        }
        return _json_clean(payload)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


@dataclass
class EmitResult:
    """Structured outcome of emitting a `.scene` program to straight-line interval code."""

    ok: bool
    file: str
    backend: str
    method: str = ""
    step_size_s: float = 0.0
    state_names: list[str] = field(default_factory=list)
    observable_names: list[str] = field(default_factory=list)
    instruction_count: int = 0
    source_code: str = ""
    reason: str = ""
    diagnostics: list[DiagnosticRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return _json_clean(asdict(self))

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


@dataclass
class RunResult:
    """Structured outcome of running a `.scene` program on either the reference or emitted backend."""

    ok: bool
    file: str
    backend: str
    stopped: bool = False
    stop: str = ""
    steps: int = 0
    watches: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    answers: list[dict[str, Any]] = field(default_factory=list)
    observables: dict[str, dict[str, Any]] = field(default_factory=dict)
    lyapunov: list[dict[str, Any]] = field(default_factory=list)
    diagnostics: list[DiagnosticRecord] = field(default_factory=list)
    report: str = ""
    _run: Any = field(default=None, repr=False, compare=False)

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "ok": self.ok,
            "file": self.file,
            "backend": self.backend,
            "stopped": self.stopped,
            "stop": self.stop,
            "steps": self.steps,
            "watches": self.watches,
            "answers": self.answers,
            "observables": self.observables,
            "lyapunov": self.lyapunov,
            "diagnostics": [d.to_dict() for d in self.diagnostics],
            "report": self.report,
        }
        return _json_clean(payload)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


@dataclass
class PrinciplesResult:
    """Symbolic Lagrangian/Hamiltonian principles, Noether conservation checks, and active assumptions."""

    ok: bool
    file: str
    sections: dict[str, list[str]] = field(default_factory=dict)
    text: str = ""
    reason: str = ""
    diagnostics: list[DiagnosticRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return _json_clean(asdict(self))

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


@dataclass
class TheoryResult:
    """Two-axis theory-tree placement, omitted corrections, and optional adaptive handover map."""

    ok: bool
    file: str
    chosen: str = ""
    precision_m: float | None = None
    precision_basis: str = ""
    text: str = ""
    edges: list[dict[str, Any]] = field(default_factory=list)
    diagnostics: list[DiagnosticRecord] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return _json_clean(asdict(self))

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


def _summarize_action(form) -> dict[str, Any] | None:
    """Return a concise JSON-safe summary of the world's Action IR when lowered."""
    if form is None:
        return None
    made, world = language_action.through(form)
    if isinstance(world, str):
        call = next((c for c in made.calls if c.method == "add_action_system"), None)
        if call is None:
            field_call = next((c for c in made.calls if c.method == "add_field_system"), None)
            eq_call = next((c for c in made.calls if c.method == "add_equation_system"), None)
            if field_call is not None:
                return {"kind": "field_system", "detail": world}
            if eq_call is not None:
                return {"kind": "equation_system", "detail": world}
            return {"kind": "scene_calls", "calls": [c.method for c in made.calls], "note": world}
        world = language_action.decode(call.args["system"].value.args["text"].text)
    return {
        "kind": "action_world",
        "theory": world.theory,
        "axes": world.axes,
        "particles": [p.name for p in world.particles],
        "coordinates": [c[0] for c in world.coordinates],
        "anchors": [a.name for a in world.anchors],
        "terms": [{"kind": t.kind, "label": t.label, "bodies": list(t.bodies)} for t in world.terms],
        "constraints": [{"kind": c.kind, "label": c.label, "bodies": list(c.bodies)} for c in world.constraints],
        "nonvariational": [
            {"kind": n.kind, "label": n.label, "bodies": list(n.bodies)} for n in world.nonvariational
        ],
        "subsystems": [{"kind": s.kind, "label": s.label} for s in world.subsystems],
        "bends": list(world.bends),
        "integrator": world.integrator,
    }


def _serialize_value(value: Any, *, label: str = "proven") -> Any:
    """Serialize any answer payload (Quantity, Vector, Agreement, Comparison, Series, list)."""
    if isinstance(value, Quantity):
        return QuantityRecord.from_quantity(value, label=label).to_dict()
    if isinstance(value, Vector):
        return {
            "kind": "vector",
            "label": label,
            "components": [QuantityRecord.from_quantity(c, label=label).to_dict() for c in value.components],
        }
    if isinstance(value, language_answers.Agreement):
        return {"kind": "compare", "verdict": value.verdict, "gap": float(value.gap)}
    if isinstance(value, data_mod.Comparison):
        meas = value.measurement
        meas_payload = (
            {
                "label": meas.label,
                "kind": "upper_limit",
                "limit": QuantityRecord.from_quantity(meas.limit, label="measured").to_dict(),
                "source": meas.source.citation,
            }
            if isinstance(meas, UpperLimit)
            else {
                "label": meas.label,
                "kind": "measurement",
                "value": QuantityRecord.from_quantity(meas.value, label="measured").to_dict(),
                "sigma": None
                if meas.sigma is None
                else QuantityRecord.from_quantity(meas.sigma, label="measured").to_dict(),
                "source": meas.source.citation,
            }
        )
        return {
            "kind": "evidence",
            "theory": value.theory,
            "verdict": value.verdict,
            "separation_sigma": value.separation,
            "least_separation_sigma": value.least,
            "prediction": _serialize_value(value.prediction, label=label),
            "measurement": meas_payload,
            "model_error": None
            if value.model_error is None
            else {
                "size": QuantityRecord.from_quantity(value.model_error.size, label="model_error").to_dict(),
                "basis": value.model_error.basis,
                "source": value.model_error.source,
            },
            "combined_sigma": None
            if value.combined is None
            else QuantityRecord.from_quantity(value.combined, label="combined").to_dict(),
        }
    if isinstance(value, language_answers.Series):
        return {
            "kind": "series",
            "title": value.title,
            "unit": value.unit,
            "points": len(value.times),
            "t_start": float(value.times[0]) if value.times else None,
            "t_end": float(value.times[-1]) if value.times else None,
            "v_start": float(value.values[0]) if value.values else None,
            "v_end": float(value.values[-1]) if value.values else None,
        }
    if isinstance(value, (list, tuple)):
        return [_serialize_value(v, label=label) for v in value]
    return value


def _serialize_watches(result, form=None) -> dict[str, list[dict[str, Any]]]:
    """Extract watch occurrence windows from a completed reference `Run`."""
    watches: dict[str, list[dict[str, Any]]] = {}
    labels: list[str] = []
    if form is not None:
        labels = [w.label for w in getattr(form, "watches", ())]
    if not labels:
        labels = [label for kind, label in result.names if kind == "watch"]
    for label in labels:
        events: list[dict[str, Any]] = []
        idx = 1
        while True:
            ans = language_answers.answer(result, language_answers.window(label, idx))
            if ans.error is not None:
                break
            events.append({"time": _serialize_value(ans.value, label=ans.label)})
            idx += 1
        watches[label] = events
    return watches


def compile_scene(source: str, *, file: str = "<inline>.scene", folder: str | Path | None = None) -> CompileResult:
    """Lex, parse, link, dimension/unit/assumption-check, and lower a `.scene` program."""
    use_folder = Path(folder) if folder is not None else (Path(file).parent if Path(file).exists() else WORLDS_DIR)
    checked = language_pipeline.check(source, file=file, folder=use_folder)
    diagnostics = [DiagnosticRecord.from_error(e) for e in checked.errors]
    if checked.errors or checked.form is None:
        return CompileResult(
            ok=False,
            file=file,
            diagnostics=diagnostics,
            report=language_pipeline.report_text(checked) if checked.errors else checked.lowering,
            lowering_reason=checked.lowering,
            _checked=checked,
        )
    form = checked.form
    title = form.header["title"].text if "title" in form.header else ""
    emittable = False
    emit_method = None
    emit_reason = ""
    try:
        made = language_emit.emit_form(form, Path(file).stem or "world")
        emittable = True
        emit_method = made.method
    except language_emit.NotEmitted as waiting:
        emit_reason = str(waiting)
    return CompileResult(
        ok=True,
        file=file,
        title=title,
        tier_stated=form.tier.stated,
        tier_needed=form.tier.needed,
        axes=int(form.axes),
        diagnostics=[],
        report="",
        lowering_reason="",
        action_summary=_summarize_action(form),
        emittable=emittable,
        emit_method=emit_method,
        emit_reason=emit_reason,
        _checked=checked,
    )


def compile_file(path: str | Path) -> CompileResult:
    """Read and compile a `.scene` file on disk."""
    p = Path(path)
    return compile_scene(p.read_text(encoding="utf-8"), file=str(p), folder=p.parent)


def emit_scene(
    source: str,
    *,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
    target: str = "python",
) -> EmitResult:
    """Compile a `.scene` program to straight-line code (`python`, `c`, `c-omp`, `c-mpi`, `wgsl`, `metal`, or `cuda`)."""
    aliases = {
        "python": "emitted-py",
        "emitted-py": "emitted-py",
        "c": "c99",
        "c99": "c99",
        "c-omp": "c99-omp",
        "c99-omp": "c99-omp",
        "c-mpi": "c-mpi",
        "mpi": "c-mpi",
        "wgsl": "wgsl",
        "metal": "metal",
        "cuda": "cuda",
    }
    backend_key = aliases.get(target)
    if backend_key is None:
        raise ValueError(f"target must be 'python', 'c', 'c-omp', 'c-mpi', 'wgsl', 'metal', or 'cuda', got {target!r}")
    use_openmp = backend_key == "c99-omp"
    compiled = compile_scene(source, file=file, folder=folder)
    if not compiled.ok:
        return EmitResult(
            ok=False,
            file=file,
            backend=backend_key,
            reason=compiled.report or compiled.lowering_reason,
            diagnostics=compiled.diagnostics,
        )
    if backend_key == "c-mpi":
        from simulation.language.codegen import pde_gpu_emitter

        mpi = pde_gpu_emitter.emit_pde_mpi_from_form(compiled._checked.form)
        if mpi is not None:
            return EmitResult(
                ok=True,
                file=file,
                backend="c-mpi",
                method=mpi.method,
                step_size_s=float(mpi.dt),
                state_names=[f"{mpi.name}({mpi.nx}x{mpi.ny})"],
                observable_names=["energy"],
                source_code=mpi.source_code,
            )
        return EmitResult(
            ok=False,
            file=file,
            backend="c-mpi",
            reason="no supported PDE block for --target c-mpi",
        )
    if backend_key in ("metal", "cuda"):
        from simulation.language.codegen import pde_gpu_emitter

        gpu = pde_gpu_emitter.emit_pde_gpu_from_form(compiled._checked.form, target=backend_key)
        if gpu is not None:
            return EmitResult(
                ok=True,
                file=file,
                backend=backend_key,
                method=gpu.method,
                step_size_s=float(gpu.dt),
                state_names=[f"{gpu.name}({gpu.nx}x{gpu.ny})"],
                observable_names=["field_a", "field_b"],
                source_code=gpu.source_code,
            )
        return EmitResult(
            ok=False,
            file=file,
            backend=backend_key,
            reason=f"no supported PDE block for --target {backend_key}",
        )
    try:
        made = language_emit.emit_form(compiled._checked.form, Path(file).stem or "world")
    except language_emit.NotEmitted as waiting:
        if backend_key in ("c99", "c99-omp"):
            from simulation.language.codegen import pde_c_emitter

            pde_c = pde_c_emitter.emit_pde_c_from_form(compiled._checked.form, openmp=use_openmp)
            if pde_c is not None:
                return EmitResult(
                    ok=True,
                    file=file,
                    backend=backend_key,
                    method=f"{pde_c.method}+omp" if use_openmp else pde_c.method,
                    step_size_s=float(pde_c.dt),
                    state_names=[f"{pde_c.name}({pde_c.nx}x{pde_c.ny})"],
                    observable_names=["energy", "metric"],
                    instruction_count=pde_c.steps,
                    source_code=pde_c.source_code,
                )
        return EmitResult(ok=False, file=file, backend=backend_key, reason=str(waiting))
    if backend_key in ("c99", "c99-omp"):
        src_text = language_emit_targets.c_source(made)
    elif backend_key == "wgsl":
        src_text = language_emit_targets.wgsl_source(made)
    else:
        source_fn, _runner_cls = language_emit_targets.BACKENDS[backend_key]
        src_text = source_fn(made)
    prog = made.step if made.step is not None else made.field
    op_count = len(prog.code) if prog is not None else 0
    return EmitResult(
        ok=True,
        file=file,
        backend=backend_key,
        method=made.method,
        step_size_s=float(made.h),
        state_names=list(made.state),
        observable_names=list(made.observables),
        instruction_count=op_count,
        source_code=src_text,
    )


def run_scene(
    source: str,
    *,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
    backend: str = "reference",
) -> RunResult:
    """Compile and run a `.scene` program on `reference` or `emitted-py`."""
    if backend not in ("reference", "emitted-py"):
        raise ValueError(f"backend must be 'reference' or 'emitted-py', got {backend!r}")
    compiled = compile_scene(source, file=file, folder=folder)
    if not compiled.ok:
        return RunResult(
            ok=False,
            file=file,
            backend=backend,
            diagnostics=compiled.diagnostics,
            report=compiled.report or compiled.lowering_reason,
        )
    form = compiled._checked.form
    if backend == "emitted-py":
        try:
            made = language_emit.emit_form(form, Path(file).stem or "world")
        except language_emit.NotEmitted as waiting:
            return RunResult(ok=False, file=file, backend=backend, report=f"not emitted: {waiting}")
        try:
            done = language_emit_targets.run(made, backend)
        except (ArithmeticError, RuntimeError) as err:
            return RunResult(ok=False, file=file, backend=backend, report=str(err))
        watches: dict[str, list[dict[str, Any]]] = {}
        for label, win in done.windows.items():
            watches[label] = (
                []
                if win is None
                else [
                    {
                        "time": {
                            "value": 0.5 * (float(win[0]) + float(win[1])),
                            "lower": float(win[0]),
                            "upper": float(win[1]),
                            "dimension": "s",
                            "label": "proven",
                        }
                    }
                ]
            )
        observables: dict[str, dict[str, Any]] = {}
        seen = done.seen[-1]
        if seen is not None:
            for i, name in enumerate(made.observables):
                lo, hi = float(seen[2 * i]), float(seen[2 * i + 1])
                observables[name] = {
                    "value": 0.5 * (lo + hi),
                    "lower": lo,
                    "upper": hi,
                    "radius": 0.5 * (hi - lo),
                    "label": "proven",
                }
        lyapunov = [
            {"coordinates": list(names), "rate_per_s": float(rate), "lost_at_s": None if lost is None else float(lost)}
            for names, rate, lost in done.lyapunov()
        ]
        last = done.states[-1]
        stop_text = f"stop when {done.stopped}" if done.stopped else f"stop at {float(last[-2]):.10g} s"
        return RunResult(
            ok=True,
            file=file,
            backend=backend,
            stopped=bool(done.stopped) or len(done.states) > 1,
            stop=stop_text,
            steps=max(0, len(done.states) - 1),
            watches=watches,
            observables=observables,
            lyapunov=lyapunov,
            _run=done,
        )

    ran = language_run.run(form)
    if not ran.ok:
        diags = [DiagnosticRecord.from_error(e) for e in ran.errors]
        return RunResult(
            ok=False,
            file=file,
            backend=backend,
            diagnostics=diags,
            report=language_pipeline.report_text(
                language_pipeline.Checked(file, ran.errors, compiled._checked.sources)
            ),
            _run=ran,
        )
    answered = language_answers.answer_questions(ran, form)
    ans_rows = []
    ans_errors = []
    for item in answered:
        if item.error is not None:
            diag = DiagnosticRecord.from_error(item.error)
            ans_errors.append(diag)
            ans_rows.append({"name": item.name, "ok": False, "error": diag.to_dict()})
        else:
            ans_rows.append(
                {
                    "name": item.name,
                    "ok": True,
                    "label": item.label,
                    "value": _serialize_value(item.value, label=item.label),
                }
            )
    return RunResult(
        ok=len(ans_errors) == 0,
        file=file,
        backend=backend,
        stopped=bool(ran.stopped),
        stop=str(ran.stop),
        steps=int(getattr(ran.scene, "_steps", getattr(ran.scene, "steps", 0))),
        watches=_serialize_watches(ran, form),
        answers=ans_rows,
        diagnostics=ans_errors,
        _run=ran,
    )


def run_file(path: str | Path, *, backend: str = "reference") -> RunResult:
    """Read, compile, and run a `.scene` file on disk."""
    p = Path(path)
    return run_scene(p.read_text(encoding="utf-8"), file=str(p), folder=p.parent, backend=backend)


def _with_temp_scene(source: str, file: str, folder: str | Path | None, fn):
    """Run a file-based compiler report function cleanly on inline source or an existing path."""
    existing = Path(file)
    if existing.exists() and existing.is_file() and existing.read_text(encoding="utf-8") == source:
        return fn(existing)
    base_dir = Path(folder) if folder is not None and Path(folder).is_dir() else None
    with tempfile.TemporaryDirectory(prefix="physics_sdk_") as tmp:
        target_dir = base_dir if base_dir is not None else Path(tmp)
        name = Path(file).name if file and not file.startswith("<") else "inline_world.scene"
        if not name.endswith(".scene"):
            name += ".scene"
        temp_path = Path(tmp) / name
        if base_dir is not None:
            # Copy source alongside local folder context via temp path in tmp; pipeline checks folder
            temp_path.write_text(source, encoding="utf-8")
            return fn(temp_path)
        temp_path.write_text(source, encoding="utf-8")
        return fn(temp_path)


def inspect_principles(
    source: str,
    *,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
) -> PrinciplesResult:
    """Derive action principles, Noether symmetries, conservation drift, and active assumptions."""
    compiled = compile_scene(source, file=file, folder=folder)
    if not compiled.ok:
        return PrinciplesResult(
            ok=False,
            file=file,
            reason=compiled.report or compiled.lowering_reason,
            diagnostics=compiled.diagnostics,
        )
    form = compiled._checked.form
    form, world = language_action.through(form)
    if isinstance(world, str):
        world = language_principles._rows_world(form)
    if world is None:
        return PrinciplesResult(
            ok=False,
            file=file,
            reason="the action IR holds no variational or equation representation for this program",
        )
    ran = language_run.run(form)
    if not ran.ok:
        diags = [DiagnosticRecord.from_error(e) for e in ran.errors]
        return PrinciplesResult(ok=False, file=file, reason=diags[0].message if diags else "run failed", diagnostics=diags)
    sections = language_principles.report(world, ran.scene, ran.names)
    rendered = language_principles.text(sections)
    return PrinciplesResult(
        ok=True,
        file=file,
        sections={title: list(lines) for title, lines in sections},
        text=rendered,
    )


def infer_theory(
    source: str,
    *,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
    precision: float | None = None,
    verify: bool = False,
    adaptive_map: bool = False,
) -> TheoryResult:
    """Place a `.scene` run on the two-axis theory grid and report omitted corrections."""
    if adaptive_map or verify:
        def _call(path: Path):
            return (
                language_regime.map_for_program(path)
                if adaptive_map
                else language_regime.verify_for_program(path, precision)
            )
        text_out, checked = _with_temp_scene(source, file, folder, _call)
        if checked.errors:
            return TheoryResult(
                ok=False,
                file=file,
                diagnostics=[DiagnosticRecord.from_error(e) for e in checked.errors],
                text=language_pipeline.report_text(checked),
            )
        return TheoryResult(ok=True, file=file, text=text_out)

    inference, checked = _with_temp_scene(source, file, folder, lambda p: language_regime.for_program(p, precision))
    if checked.errors or inference is None:
        return TheoryResult(
            ok=False,
            file=file,
            diagnostics=[DiagnosticRecord.from_error(e) for e in checked.errors],
            text=language_pipeline.report_text(checked) if checked.errors else "theory inference unavailable",
        )
    edges = [
        {
            "edge": row[0],
            "parameter": row[1],
            "largest": row[2],
            "correction": row[3],
            "error_m": row[4],
        }
        for row in getattr(inference, "rows", ())
    ]
    return TheoryResult(
        ok=True,
        file=file,
        chosen=str(getattr(inference, "node", "")),
        precision_m=getattr(inference, "precision", None),
        precision_basis=str(getattr(inference, "basis", "")),
        text=inference.text(),
        edges=edges,
    )


def theory_tree() -> dict[str, Any]:
    """Return the complete two-axis theory tree, coarse-graining edges, idealizations, and open gaps."""
    nodes = {}
    for key, node in theory_tree_mod.NODES.items():
        nodes[key] = {
            "key": node.key,
            "name": node.name,
            "short_name": theory_tree_mod.SHORT.get(key, key),
            "action": node.action,
            "parent": node.parent,
            "limit": node.limit,
            "rank": node.rank,
            "tiers": node.tiers,
            "stepped_by": list(node.stepped_by),
            "terms": [
                {
                    "parameter": t.parameter.symbol,
                    "meaning": t.parameter.meaning,
                    "radius": t.parameter.radius,
                    "power": t.power,
                    "coefficient": t.coefficient,
                    "exact": t.exact,
                    "omitted": t.omitted,
                    "assumption": t.assumption,
                    "source": t.source,
                }
                for t in node.terms
            ],
            "idealizations": [
                {
                    "parameter": t.parameter.symbol,
                    "omitted": t.omitted,
                    "assumption": t.assumption,
                    "source": t.source,
                }
                for t in node.idealizations
            ],
        }
    coarse = [
        {
            "from": finer,
            "to": coarser,
            "terms": [
                {
                    "parameter": t.parameter.symbol,
                    "omitted": t.omitted,
                    "source": t.source,
                }
                for t in terms
            ],
        }
        for (finer, coarser), terms in theory_grid.COARSE_EDGES.items()
    ]
    ideals = {
        key: {
            "parameter": t.parameter.symbol,
            "meaning": t.parameter.meaning,
            "power": t.power,
            "coefficient": t.coefficient,
            "exact": t.exact,
            "omitted": t.omitted,
            "source": t.source,
        }
        for key, t in theory_tree_mod.IDEAL.items()
    }
    gaps = [{"topic": topic, "description": desc, "source": src} for topic, desc, src in theory_tree_mod.GAPS]
    return _json_clean(
        {
            "root": theory_tree_mod.CORE,
            "nodes": nodes,
            "grains": list(theory_grid.GRAINS),
            "coarse_edges": coarse,
            "ideal_parts": ideals,
            "open_gaps": gaps,
        }
    )


def _assumption_dict(entry) -> dict[str, Any]:
    tier_prefix = entry.id[1:].split(".", 1)[0] if entry.id.startswith("A") else ""
    raw_bend = getattr(entry, "bend", None)
    if raw_bend is None:
        bend_info = None
    elif hasattr(raw_bend, "reason"):
        bend_info = {"bendable": False, "reason": str(raw_bend.reason)}
    else:
        bend_info = {"bendable": True, "detail": str(raw_bend)}
    raw_limit = getattr(entry, "limit", None)
    return _json_clean(
        {
            "id": entry.id,
            "tier": tier_prefix,
            "title": entry.title,
            "kind": entry.kind,
            "statement": entry.statement,
            "liftable": bool(getattr(entry, "liftable", False)),
            "bend": bend_info,
            "limit": None if raw_limit is None else str(raw_limit),
            "enforced_by": str(getattr(entry, "enforced_by", "")),
        }
    )


def list_assumptions(*, tier: str | None = None, query: str | None = None) -> list[dict[str, Any]]:
    """List registered `A<tier>.<n>` physical assumptions, filtered optionally by tier or substring."""
    q = query.lower().strip() if query else None
    tier_norm = tier.lower().strip() if tier is not None else None
    out = []
    for entry in assumption_registry.ASSUMPTIONS:
        row = _assumption_dict(entry)
        if tier_norm is not None and row["tier"].lower() != tier_norm:
            continue
        if q is not None and q not in (f"{row['id']} {row['title']} {row['statement']} {row['kind']}").lower():
            continue
        out.append(row)
    return out


def get_assumption(assumption_id: str) -> dict[str, Any]:
    """Return a single registered assumption by exact `A<tier>.<n>` identifier."""
    target = assumption_id.strip()
    for entry in assumption_registry.ASSUMPTIONS:
        if entry.id == target:
            return _assumption_dict(entry)
    raise KeyError(f"no registered assumption {assumption_id!r}")


def list_datasets(*, query: str | None = None) -> list[dict[str, Any]]:
    """List primary-source empirical datasets in `simulation/datasets/`."""
    q = query.lower().strip() if query else None
    out = []
    for ds in datasets_mod.DATASETS:
        row = {
            "key": ds.key,
            "title": ds.title,
            "source": ds.source.citation,
            "record_count": len(ds.measurements),
            "records": list(ds.measurements.keys()),
        }
        if q is not None and q not in f"{ds.key} {ds.title} {ds.source.citation} {' '.join(row['records'])}".lower():
            continue
        out.append(row)
    return out


def get_dataset(key: str) -> dict[str, Any]:
    """Return full metadata and every cited measurement in dataset `key`."""
    ds = datasets_mod.find(key)
    records = {}
    for label, rec in ds.measurements.items():
        if isinstance(rec, UpperLimit):
            records[label] = {
                "kind": "upper_limit",
                "limit": QuantityRecord.from_quantity(rec.limit, label="measured").to_dict(),
                "source": rec.source.citation,
                "note": getattr(rec, "note", ""),
            }
        else:
            records[label] = {
                "kind": "measurement",
                "value": QuantityRecord.from_quantity(rec.value, label="measured").to_dict(),
                "sigma": None
                if rec.sigma is None
                else QuantityRecord.from_quantity(rec.sigma, label="measured").to_dict(),
                "basis": getattr(rec, "basis", ""),
                "source": rec.source.citation,
                "note": getattr(rec, "note", ""),
            }
    return _json_clean(
        {
            "key": ds.key,
            "title": ds.title,
            "source": {"citation": ds.source.citation, "where": ds.source.where, "url": ds.source.url},
            "note": ds.note,
            "measurements": records,
        }
    )


def compare_with_dataset(
    prediction: Quantity,
    dataset_key: str,
    label: str,
    *,
    theory_name: str = "model",
    model_error: data_mod.ModelError | None = None,
) -> dict[str, Any]:
    """Compare a proven or estimated `Quantity` against a cited dataset record (`3 sigma` / `5 sigma`)."""
    ds = datasets_mod.find(dataset_key)
    if label not in ds.measurements:
        raise KeyError(f"dataset {dataset_key!r} has no record {label!r}; available: {list(ds.measurements)}")
    comp = data_mod.compare(theory_name, prediction, ds.measurements[label], model_error=model_error)
    return _json_clean(_serialize_value(comp))


def list_worlds(*, category: str | None = None) -> list[dict[str, Any]]:
    """Discover `.scene` programs under `worlds/`, optionally filtered by subdirectory."""
    out = []
    if not WORLDS_DIR.exists():
        return out
    for p in sorted(WORLDS_DIR.rglob("*.scene")):
        rel = p.relative_to(WORLDS_DIR)
        cat = rel.parts[0] if len(rel.parts) > 1 else "."
        if category is not None and cat != category:
            continue
        first_line = p.read_text(encoding="utf-8", errors="replace").splitlines()[0] if p.stat().st_size else ""
        out.append({"path": p.relative_to(ROOT).as_posix(), "category": cat, "header": first_line.strip()})
    return out


def stream_scene(
    source: str,
    *,
    chunk_s: float = 0.5,
    max_chunks: int = 4,
    ignore_stop: bool = False,
    file: str = "<inline>.scene",
    folder: str | Path | None = None,
):
    """Stream a `.scene` simulation in bounded-memory chunks yielding `WorldState` + SHA-256 checkpoints.

    Designed as the foundation for long-running or infinite/regenerative worlds: trims unbounded
    history buffers after each chunk while emitting exact `WorldState` snapshots and deterministic
    checkpoint hashes.
    """
    import hashlib

    from simulation.solvers.state import FieldSlot, WorldState

    if chunk_s <= 0.0:
        raise ValueError(f"chunk_s must be positive, got {chunk_s!r}")
    if max_chunks < 1:
        raise ValueError(f"max_chunks must be >= 1, got {max_chunks!r}")
    checked = language_pipeline.check(source, file=file, folder=folder)
    if checked.errors or checked.form is None:
        raise ValueError(language_pipeline.report_text(checked) or "failed to check scene for streaming")
    made = language_run.make_calls(checked.form)
    if made.failed is not None or made.scene is None:
        raise ValueError(str(made.failed or "failed to instantiate scene for streaming"))

    scene = made.scene
    if ignore_stop:
        if hasattr(scene, "_stop"):
            scene._stop = None
        if hasattr(scene, "_stop_conditions"):
            scene._stop_conditions = []
        if hasattr(scene, "_stopped"):
            scene._stopped = False
    total_steps = 0

    for chunk_idx in range(int(max_chunks)):
        t_start = float(scene.time.value)
        t_target = t_start + float(chunk_s)
        chunk_steps = 0
        while float(scene.time.value) < t_target - 1e-12 * max(1.0, abs(t_target)):
            if scene.stopped and not ignore_stop:
                break
            scene.step()
            chunk_steps += 1
            total_steps += 1

        # Build clean WorldState snapshot from current bodies + general solvers
        coords_map: dict[str, list[float]] = {}
        vels_map: dict[str, list[float]] = {}
        masses_map: dict[str, float] = {}
        for body in getattr(scene, "_bodies", ()) or ():
            bname = str(body.name)
            coords_map[bname] = [float(c.value) for c in body.position] if getattr(body, "position", None) is not None else []
            vels_map[bname] = [float(c.value) for c in body.velocity] if getattr(body, "velocity", None) is not None else []
            if getattr(body, "mass", None) is not None:
                masses_map[bname] = float(body.mass.value)

        fields_state: dict[str, FieldSlot] = {}
        gs_map = getattr(scene, "_general_solvers", None) or {}
        for sname, gs in gs_map.items():
            sol = getattr(gs, "solver", None)
            comps: dict[str, list[float]] = {}
            grid_meta: dict[str, Any] = {"kind": getattr(gs, "kind", "")}
            if sol is not None:
                if hasattr(sol, "p") and hasattr(sol, "nx") and hasattr(sol, "ny"):
                    comps["p"] = [float(x) for x in sol.p]
                    grid_meta["shape"] = [int(sol.ny), int(sol.nx)]
                elif hasattr(sol, "vorticity"):
                    comps["vorticity"] = [float(x) for x in sol.vorticity()]
                    grid_meta["shape"] = [int(sol.ny), int(sol.nx)]
                elif hasattr(sol, "ez"):
                    comps["ez"] = [float(x) for x in sol.ez]
                    grid_meta["shape"] = [int(sol.ny), int(sol.nx)]
                elif hasattr(sol, "speed_field"):
                    comps["speed"] = [float(x) for x in sol.speed_field()]
                    grid_meta["shape"] = [int(sol.ny), int(sol.nx)]
            fields_state[str(sname)] = FieldSlot(grid=grid_meta, components=comps)
            # Trim unbounded history logs on adapter to keep RAM strictly O(1) across infinite chunks
            if hasattr(gs, "field_frames") and len(gs.field_frames) > 2:
                gs.field_frames = gs.field_frames[-2:]
            if hasattr(gs, "trace") and len(gs.trace) > 4:
                gs.trace = gs.trace[-4:]

        ws = WorldState(
            t=float(scene.time.value),
            coords=coords_map,
            velocities=vels_map,
            masses=masses_map,
            fields=fields_state,
        )
        h = hashlib.sha256()
        h.update(f"{ws.t:.15g}|".encode("utf-8"))
        for bname in sorted(coords_map):
            h.update(f"{bname}:{coords_map[bname]}:{vels_map[bname]}|".encode("utf-8"))
        for fname in sorted(fields_state):
            fs = fields_state[fname]
            for cname in sorted(fs.components):
                vals = fs.components[cname]
                sample = vals[:: max(1, len(vals) // 32)] if vals else []
                h.update(f"{fname}.{cname}:{[round(v, 10) for v in sample]}|".encode("utf-8"))

        yield {
            "chunk_index": chunk_idx,
            "t_start": t_start,
            "t_end": float(scene.time.value),
            "steps": chunk_steps,
            "total_steps": total_steps,
            "stopped": bool(scene.stopped),
            "checkpoint_sha256": h.hexdigest(),
            "world_state": ws,
        }
        if scene.stopped and not ignore_stop:
            break
