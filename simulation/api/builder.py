"""Fluent Python SDK DSL (`SceneBuilder`) for authoring, checking, running, and exporting `.scene` worlds.

Supports both regular tiered/general-law worlds (`coordinate`, `body`, `potential`, `lagrangian`,
`hamiltonian`, `density`, `equation`, `bend`) and coupled multi-entity worlds (`fluid_box`,
`acoustic_box`, `unified_world`, `world_entity`, `couple`, `microphone`, `elasticity_fem3d`,
`nonlinear_fem3d`, `unstructured_cfd_3d`, `gpu_compute`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence


def _fmt_val(value: Any) -> str:
    if isinstance(value, bool):
        return "on" if value else "off"
    if isinstance(value, float):
        return f"{value:.12g}"
    if isinstance(value, (tuple, list)):
        return "(" + ", ".join(_fmt_val(v) for v in value) + ")"
    return str(value)


@dataclass
class SceneBuilder:
    """Fluent builder producing verified `.scene` programs executed directly by `physics_engine`."""

    title: str
    _description: str = ""
    _evidence: str | None = None
    _no_evidence: str = "programmatic SceneBuilder world"
    _view: str | None = None
    _tier: str = "10"
    _axes: int = 2
    _step: str = "0.01 s"
    _stop: str = "stop at 1 s"
    _planet: str | None = None
    _theory: str | None = None
    _header_lines: list[str] = field(default_factory=list)
    _blocks: list[str] = field(default_factory=list)
    _queries: list[str] = field(default_factory=list)

    def description(self, text: str) -> SceneBuilder:
        self._description = str(text).replace('"', "'")
        return self

    def no_evidence(self, reason: str) -> SceneBuilder:
        self._no_evidence = str(reason).replace('"', "'")
        self._evidence = None
        return self

    def view(self, mode: str) -> SceneBuilder:
        self._view = str(mode)
        return self

    def tier(self, tier_id: str | int) -> SceneBuilder:
        self._tier = str(tier_id)
        return self

    def axes(self, count: int) -> SceneBuilder:
        self._axes = int(count)
        return self

    def step(self, dt: str | float, unit: str = "s") -> SceneBuilder:
        self._step = f"{dt} {unit}".strip() if isinstance(dt, (int, float)) else str(dt)
        return self

    def stop_at(self, t: str | float, unit: str = "s") -> SceneBuilder:
        val = f"{t} {unit}".strip() if isinstance(t, (int, float)) else str(t)
        self._stop = f"stop at {val}"
        return self

    def stop_when(self, condition: str) -> SceneBuilder:
        self._stop = f"stop when {condition}"
        return self

    def planet(self, name: str) -> SceneBuilder:
        self._planet = str(name)
        return self

    def theory(self, name: str) -> SceneBuilder:
        self._theory = str(name)
        return self

    def let(self, name: str, value: str | float, unit: str = "") -> SceneBuilder:
        rhs = f"{value} {unit}".strip() if isinstance(value, (int, float)) else str(value)
        self._header_lines.append(f"let {name} = {rhs}")
        return self

    def bend(self, assumption_id: str, value: Any, *, at: str | None = None) -> SceneBuilder:
        suffix = f" at {at}" if at else ""
        self._header_lines.append(f"bend {assumption_id} {_fmt_val(value)}{suffix}")
        return self

    def coordinate(self, name: str, *, start: str | float = "0", rate: str | float = "0") -> SceneBuilder:
        self._blocks.append(f"coordinate {name}\n  start {_fmt_val(start)}\n  rate {_fmt_val(rate)}")
        return self

    def anchor(self, name: str, place: Sequence[Any]) -> SceneBuilder:
        coords = ", ".join(_fmt_val(p) for p in place)
        self._blocks.append(f"anchor {name}\n  place ({coords})")
        return self

    def body(
        self,
        name: str,
        *,
        mass: str | float = "1 kg",
        place: str | Sequence[Any] | None = None,
        velocity: Sequence[Any] | None = None,
        acceleration: Sequence[Any] | None = None,
        props: Mapping[str, Any] | None = None,
    ) -> SceneBuilder:
        lines = [f"body {name}", f"  mass {_fmt_val(mass)}"]
        if isinstance(place, str):
            lines.append(f"  place = {place}")
        elif place is not None:
            lines.append(f"  place ({', '.join(_fmt_val(p) for p in place)})")
        if velocity is not None:
            lines.append(f"  velocity ({', '.join(_fmt_val(v) for v in velocity)})")
        if acceleration is not None:
            lines.append(f"  acceleration ({', '.join(_fmt_val(a) for a in acceleration)})")
        for k, v in (props or {}).items():
            lines.append(f"  {k} {_fmt_val(v)}")
        self._blocks.append("\n".join(lines))
        return self

    def potential(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"potential {name} = {expr}")
        return self

    def lagrangian(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"lagrangian {name} = {expr}")
        return self

    def hamiltonian(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"hamiltonian {name} = {expr}")
        return self

    def density(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"density {name} = {expr}")
        return self

    def equation(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"equation {name} = {expr}")
        return self

    def constraint(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"constraint {name} {expr}")
        return self

    def dissipation(self, name: str, expr: str) -> SceneBuilder:
        self._blocks.append(f"dissipation {name} = {expr}")
        return self

    def block(self, _block_kind: str, _block_name: str, **fields: Any) -> SceneBuilder:
        """Append any general-solver construct block (`fluid_box`, `acoustic_box`, `unified_world`, etc.)."""
        lines = [f"{_block_kind} {_block_name}"]
        for k, v in fields.items():
            if v is None:
                continue
            if isinstance(v, str) and " " in v and not (v.startswith('"') and v.endswith('"')):
                lines.append(f'  {k} "{v}"')
            else:
                lines.append(f"  {k} {_fmt_val(v)}")
        self._blocks.append("\n".join(lines))
        return self

    def fluid_box(self, name: str, **fields: Any) -> SceneBuilder:
        return self.block("fluid_box", name, **fields)

    def acoustic_box(self, name: str, **fields: Any) -> SceneBuilder:
        return self.block("acoustic_box", name, **fields)

    def unified_world(self, name: str, **fields: Any) -> SceneBuilder:
        return self.block("unified_world", name, **fields)

    def world_entity(self, name: str, *, world: str, kind: str, **fields: Any) -> SceneBuilder:
        return self.block("world_entity", name, world=world, kind=kind, **fields)

    def couple(self, name: str, *, source: str, target: str, mode: str = "two_way", strength: float = 0.05) -> SceneBuilder:
        return self.block("couple", name, source=source, target=target, mode=mode, strength=strength)

    def microphone(self, name: str, *, target: str, x: float, y: float, sample_rate: int = 44100) -> SceneBuilder:
        return self.block("microphone", name, target=target, x=x, y=y, sample_rate=sample_rate)

    def watch(self, label: str, condition: str) -> SceneBuilder:
        self._queries.append(f"watch {label}: {condition}")
        return self

    def ask(self, name: str, expr: str) -> SceneBuilder:
        self._queries.append(f"ask {name} = {expr}")
        return self

    def raw(self, line: str) -> SceneBuilder:
        self._blocks.append(str(line))
        return self

    def to_scene(self) -> str:
        """Render the complete `.scene` source text."""
        safe_title = self.title.replace('"', "'")
        lines = [f'scene "{safe_title}"']
        if self._description:
            lines.append(f'  description "{self._description}"')
        if self._view:
            lines.append(f"  view {self._view}")
        lines.append(f'  no_evidence "{self._no_evidence}"')
        lines.append("")
        lines.append(f"tier {self._tier}")
        lines.append(f"axes {self._axes}")
        lines.append(f"step {self._step}")
        if self._planet:
            lines.append(f"planet {self._planet}")
        if self._theory:
            lines.append(f"theory {self._theory}")
        lines.extend(self._header_lines)
        lines.append(self._stop)
        if self._blocks:
            lines.append("")
            lines.append("\n\n".join(self._blocks))
        if self._queries:
            lines.append("")
            lines.extend(self._queries)
        return "\n".join(lines) + "\n"

    def write(self, path: str | Path) -> Path:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self.to_scene(), encoding="utf-8")
        return out

    def check(self, file: str = "<builder>.scene"):
        from simulation.api import sdk

        return sdk.compile_scene(self.to_scene(), file=file)

    def run(self, *, backend: str = "reference", file: str = "<builder>.scene"):
        from simulation.api import sdk

        return sdk.run_scene(self.to_scene(), file=file, backend=backend)

    def bundle(self, out_dir: str | Path, *, video: bool = False, audio: bool = False):
        from simulation.api import exec_bundle

        return exec_bundle.solve_and_bundle(self.to_scene(), str(out_dir), video=video, audio=audio)

    def emit(self, *, target: str = "python", file: str = "<builder>.scene"):
        from simulation.api import sdk

        return sdk.emit_scene(self.to_scene(), file=file, target=target)
