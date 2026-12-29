"""Parameter sweep and step-size convergence driver for .scene world programs.

Runs a `.scene` program across a sequence of values for a named parameter (either `step`, a
`let <name> = ...` binding, a `{name}` placeholder, or a named numeric body/field slot), returning
structured results with proven intervals, Richardson convergence order, and CSV/JSON export.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
import re
from typing import Any, Sequence

from simulation.api import exporters, sdk


def _substitute_parameter(source: str, parameter: str, value: str) -> str:
    """Substitute `parameter` in `.scene` source via `{param}`, `step ...`, or `let param = ...`."""
    token = "{" + parameter + "}"
    if token in source:
        return source.replace(token, value)
    if parameter == "step":
        updated, count = re.subn(
            r"^([ \t]*step[ \t]+)[^\n#]+",
            rf"\g<1>{value}",
            source,
            count=1,
            flags=re.M,
        )
        if count:
            return updated
    let_pat = re.compile(
        rf"^([ \t]*let[ \t]+{re.escape(parameter)}[ \t]*=[ \t]*)[^\n#]+",
        re.M,
    )
    updated, count = let_pat.subn(rf"\g<1>{value}", source, count=1)
    if count:
        return updated
    slot_pat = re.compile(
        rf"^([ \t]*{re.escape(parameter)}[ \t]+)[^\n#]+",
        re.M,
    )
    updated, count = slot_pat.subn(rf"\g<1>{value}", source, count=1)
    if count:
        return updated
    raise ValueError(
        f"parameter {parameter!r} not found in .scene source (expected '{{{parameter}}}', "
        f"'let {parameter} = ...', 'step ...', or '{parameter} ...')"
    )


def _extract_scalar(value: Any) -> tuple[float | None, float | None, str]:
    """Extract (nominal, radius, dimension) from a serialized answer, watch, or observable payload."""
    if not isinstance(value, dict):
        return (float(value), 0.0, "") if isinstance(value, (int, float)) else (None, None, "")
    if "value" in value and isinstance(value["value"], (int, float)):
        dim = str(value.get("dimension", value.get("unit", "")))
        return float(value["value"]), float(value.get("radius", 0.0)), dim
    if value.get("kind") == "series" and value.get("v_end") is not None:
        return float(value["v_end"]), 0.0, str(value.get("unit", ""))
    if value.get("kind") == "vector":
        comps = value.get("components") or []
        if comps:
            mag = math.sqrt(sum(float(c["value"]) ** 2 for c in comps))
            rad = math.sqrt(sum(float(c.get("radius", 0.0)) ** 2 for c in comps))
            return mag, rad, str(comps[0].get("dimension", comps[0].get("unit", "")))
    if value.get("kind") == "evidence" and isinstance(value.get("prediction"), dict):
        return _extract_scalar(value["prediction"])
    return None, None, ""


@dataclass(frozen=True)
class SweepPoint:
    """Result of one run in a parameter sweep."""

    parameter_value: str
    ok: bool
    backend: str
    stop: str
    steps: int
    answers: tuple[dict[str, Any], ...]
    watches: dict[str, list[dict[str, Any]]]
    observables: dict[str, dict[str, Any]]
    diagnostics: tuple[dict[str, Any], ...]

    def answer_scalar(self, index: int = 0) -> float | None:
        if 0 <= index < len(self.answers):
            val, _, _ = _extract_scalar(self.answers[index].get("value"))
            return val
        if self.observables and 0 <= index < len(self.observables):
            obs = list(self.observables.values())[index]
            val, _, _ = _extract_scalar(obs)
            return val
        return None

    def to_dict(self) -> dict[str, Any]:
        return {
            "parameter_value": self.parameter_value,
            "ok": self.ok,
            "backend": self.backend,
            "stop": self.stop,
            "steps": self.steps,
            "answers": list(self.answers),
            "watches": self.watches,
            "observables": self.observables,
            "diagnostics": list(self.diagnostics),
        }


@dataclass(frozen=True)
class SweepReport:
    """Structured output of a `.scene` parameter or step-size sweep."""

    parameter: str
    backend: str
    points: tuple[SweepPoint, ...]

    @property
    def ok(self) -> bool:
        return all(p.ok for p in self.points)

    def convergence_order(self, answer_index: int = 0) -> float | None:
        """Observed Richardson order log2(|y0 - y1| / |y1 - y2|) from the first three sweep points."""
        if len(self.points) < 3:
            return None
        vals = [self.points[i].answer_scalar(answer_index) for i in range(3)]
        if any(v is None for v in vals):
            return None
        d01 = abs(vals[0] - vals[1])
        d12 = abs(vals[1] - vals[2])
        if d01 == 0.0 or d12 == 0.0:
            return None
        return math.log2(d01 / d12)

    def to_dict(self) -> dict[str, Any]:
        return {
            "parameter": self.parameter,
            "backend": self.backend,
            "ok": self.ok,
            "convergence_order": self.convergence_order(),
            "points": [p.to_dict() for p in self.points],
        }

    def to_csv(self, path: str | Path) -> Path:
        """Write sweep summary (parameter, ok, steps, and each answer's nominal/radius) to CSV."""
        max_answers = max((len(p.answers) for p in self.points), default=0)
        headers = [self.parameter, "ok", "backend", "steps", "stop"]
        for idx in range(max_answers):
            headers.extend([f"answer_{idx}_value", f"answer_{idx}_radius", f"answer_{idx}_dim"])
        rows = []
        for point in self.points:
            row: list[Any] = [point.parameter_value, point.ok, point.backend, point.steps, point.stop]
            for idx in range(max_answers):
                if idx < len(point.answers):
                    v, r, d = _extract_scalar(point.answers[idx].get("value"))
                    row.extend([v, r, d])
                else:
                    row.extend(["", "", ""])
            rows.append(row)
        return exporters.export_csv(path, headers, rows)


def sweep_scene(
    source: str,
    parameter: str,
    values: Sequence[str],
    *,
    backend: str = "reference",
    file: str = "<sweep>.scene",
    folder: str | Path | None = None,
) -> SweepReport:
    """Run a `.scene` program across every value in `values` for `parameter`."""
    points: list[SweepPoint] = []
    for raw_val in values:
        val_text = str(raw_val)
        variant = _substitute_parameter(source, parameter, val_text)
        result = sdk.run_scene(variant, file=file, folder=folder, backend=backend)
        points.append(
            SweepPoint(
                parameter_value=val_text,
                ok=result.ok,
                backend=result.backend,
                stop=result.stop,
                steps=result.steps,
                answers=tuple(result.answers),
                watches=dict(result.watches),
                observables=dict(result.observables),
                diagnostics=tuple(d.to_dict() for d in result.diagnostics),
            )
        )
    return SweepReport(parameter=parameter, backend=backend, points=tuple(points))
