"""Assumption-Space Explorer graph and Our-Universe vs Bent/Lifted-Universe comparator.

Provides:
- `assumption_space_graph()`: structured graph of all 500 registered `A<tier>.<n>` assumptions,
  enriched with all 42 registered `universe.BENDS`, mid-run bendability, liftability, and
  explicit `A`-ID dependency edges parsed from statements and limits.
- `compare_universes(...)`: executes any `.scene` world in Our Universe beside an altered
  universe configured with initial `bends`, mid-run `scheduled_bends`, and/or creative-mode
  `lifts`, returning both trajectories, answer deltas, withheld conservation laws, mid-run
  transition events, and lifted ledger entries.

Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

import math
from pathlib import Path
import re
from typing import Any, Mapping, Sequence

from simulation.api import sdk
from simulation.epistemic import bends as bends_mod, registry as registry_mod, universe as universe_mod
from simulation.language import pipeline as language_pipeline
from simulation.language.analysis import answers as language_answers, run as language_run

_AID_REF = re.compile(r"\bA\d+[a-z]?\.\d+(?:\.\d+)?\b")


def assumption_space_graph() -> dict[str, Any]:
    """Return the complete engine + simulation assumption graph with all 42 bends and edges."""
    registered_bends = bends_mod.register_all()
    raw_rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for reg in registry_mod.registries():
        for entry in reg.assumptions:
            if entry.id in seen_ids:
                continue
            seen_ids.add(entry.id)
            row = sdk._assumption_dict(entry)
            row["layer"] = reg.layer
            raw_rows.append(row)
    all_ids = {r["id"] for r in raw_rows}

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, str]] = []
    by_tier: dict[str, int] = {}

    for row in raw_rows:
        aid = row["id"]
        tier = str(row.get("tier") or "")
        by_tier[tier] = by_tier.get(tier, 0) + 1
        bend_obj = registered_bends.get(aid)
        text_blob = f"{row.get('statement') or ''} {row.get('limit') or ''}"
        refs = sorted({ref for ref in _AID_REF.findall(text_blob) if ref != aid and ref in all_ids})
        for ref in refs:
            edges.append({"from": ref, "to": aid})

        bend_meta = None
        if bend_obj is not None:
            bend_meta = {
                "parameter": bend_obj.parameter,
                "kind": bend_obj.kind,
                "choices": list(bend_obj.choices),
                "ours_value": bend_obj.shown(bend_obj.ours_value),
                "allowed": bend_obj.allowed,
                "when": bend_obj.when,
                "mid_run_supported": aid != "A1.14",
                "meaning": bend_obj.meaning,
            }

        nodes.append(
            {
                "id": aid,
                "layer": row.get("layer") or "engine",
                "tier": tier,
                "title": row.get("title") or "",
                "kind": row.get("kind") or "principle",
                "statement": row.get("statement") or "",
                "liftable": bool(row.get("liftable", False)),
                "bendable": bend_obj is not None,
                "bend": bend_meta,
                "limit": row.get("limit"),
                "enforced_by": row.get("enforced_by") or "",
                "depends_on": refs,
            }
        )

    return sdk._json_clean(
        {
            "counts": {
                "total": len(nodes),
                "bendable": sum(1 for n in nodes if n["bendable"]),
                "mid_run_bendable": sum(1 for n in nodes if n["bend"] and n["bend"]["mid_run_supported"]),
                "at_any_moment": sum(
                    1 for n in nodes if n["bend"] and n["bend"]["when"] == universe_mod.AT_ANY_MOMENT
                ),
                "liftable": sum(1 for n in nodes if n["liftable"]),
                "edges": len(edges),
            },
            "by_tier": dict(sorted(by_tier.items())),
            "nodes": nodes,
            "edges": edges,
        }
    )


def _parse_bend_val(bend_obj, raw_val):
    if isinstance(raw_val, str):
        return bend_obj.parse(raw_val)
    return raw_val


def _sample_trace(scene, max_points: int = 80) -> dict[str, list[dict[str, Any]]]:
    """Extract compact time-series snapshots of moving bodies or coordinates from `scene`."""
    out: dict[str, list[dict[str, Any]]] = {}
    traces = getattr(scene, "_traces", {})
    if traces:
        for oid, tr in traces.items():
            n = len(tr.time)
            if n == 0:
                continue
            stride = max(1, n // max_points)
            pts = []
            for k in range(0, n, stride):
                pts.append(
                    {
                        "t": float(tr.time[k]),
                        "x": [float(tr.column("x", a)[k]) for a in range(int(tr.axes))],
                        "v": [float(tr.column("v", a)[k]) for a in range(int(tr.axes))],
                    }
                )
            if (n - 1) % stride != 0:
                k = n - 1
                pts.append(
                    {
                        "t": float(tr.time[k]),
                        "x": [float(tr.column("x", a)[k]) for a in range(int(tr.axes))],
                        "v": [float(tr.column("v", a)[k]) for a in range(int(tr.axes))],
                    }
                )
            name = getattr(scene._objects.get(oid), "name", oid) if hasattr(scene, "_objects") else oid
            out[name] = pts
        return out

    lagr = getattr(scene, "_lagrangian", None)
    records = getattr(lagr, "records", {}) if lagr is not None else {}
    for rname, rec in records.items():
        hist = getattr(rec, "history", ())
        n = len(hist)
        if n == 0:
            continue
        stride = max(1, n // max_points)
        pts = []
        for k in range(0, n, stride):
            t_i, phase, energy = hist[k]
            pts.append(
                {
                    "t": float(t_i),
                    "q": [float(getattr(c, "value", c)) for c in phase.q],
                    "p": [float(getattr(c, "value", c)) for c in phase.p],
                    "H": None if energy is None or not math.isfinite(float(energy)) else float(energy),
                }
            )
        out[rname] = pts
    return out


def _run_configured(
    form,
    *,
    bends: Mapping[str, Any] | None = None,
    scheduled_bends: Sequence[tuple[float, str, Any]] = (),
    lifts: Sequence[str] = (),
) -> dict[str, Any]:
    """Build a Scene from `form`, apply bends/scheduled bends/lifts, run to stop, and report."""
    reg = bends_mod.register_all()
    made = language_run.make_calls(form)
    if made.failed is not None:
        return {
            "ok": False,
            "error": "; ".join(f"{e.code}: {e.message}" for e in made.failed.errors),
            "steps": 0,
        }
    scene = made.scene
    try:
        for aid in lifts:
            scene.lift(aid)
        if bends:
            for aid, raw_val in bends.items():
                b_obj = reg[aid] if aid in reg else universe_mod.bend_of(aid)
                scene.bend(aid, _parse_bend_val(b_obj, raw_val))
        for at_t, aid, raw_val in scheduled_bends:
            b_obj = reg[aid] if aid in reg else universe_mod.bend_of(aid)
            scene.schedule_bend(float(at_t), aid, _parse_bend_val(b_obj, raw_val))
        stopped = bool(scene.run())
    except Exception as err:  # noqa: BLE001
        return {
            "ok": False,
            "error": f"{type(err).__name__}: {err}",
            "steps": int(getattr(scene, "_steps", 0)),
            "events": scene.assumption_events(),
            "ledger": scene.assumption_ledger.to_dict() if scene.assumption_ledger else None,
        }

    run_obj = language_run.Run(scene, made.names, made.returned, stopped, (), "")
    answered = language_answers.answer_questions(run_obj, form)
    ans_list = []
    for item in answered:
        if item.error is not None:
            ans_list.append({"name": item.name, "ok": False, "error": item.error.message})
        else:
            ans_list.append({"name": item.name, "ok": True, "value": sdk._serialize_value(item.value, label=item.label)})
    watches = sdk._serialize_watches(run_obj, form)
    withheld = {
        law: [{"id": aid, "reason": rsn} for aid, rsn in items]
        for law, items in scene.universe.withheld(scene).items()
    }
    return {
        "ok": True,
        "stopped": stopped,
        "steps": int(getattr(scene, "_steps", 0)),
        "time_s": float(scene.time.value),
        "bends": {k: universe_mod.bend_of(k).shown(v) for k, v in scene.bends().items()},
        "withheld": withheld,
        "events": scene.assumption_events(),
        "ledger": scene.assumption_ledger.to_dict() if scene.assumption_ledger else None,
        "watches": watches,
        "answers": ans_list,
        "trajectories": _sample_trace(scene),
    }


def compare_universes(
    source: str,
    *,
    file: str = "<compare>.scene",
    folder: str | Path | None = None,
    bends: Mapping[str, Any] | None = None,
    scheduled_bends: Sequence[tuple[float, str, Any]] = (),
    lifts: Sequence[str] = (),
) -> dict[str, Any]:
    """Run a `.scene` program in Our Universe beside a Bent/Lifted Universe and compute deltas."""
    use_folder = Path(folder) if folder is not None else (Path(file).parent if Path(file).exists() else sdk.WORLDS_DIR)
    checked = language_pipeline.check(source, file=file, folder=use_folder)
    if checked.errors or checked.form is None:
        return sdk._json_clean(
            {
                "ok": False,
                "error": language_pipeline.report_text(checked) if checked.errors else checked.lowering,
            }
        )
    form = checked.form
    ours = _run_configured(form)
    altered = _run_configured(form, bends=bends, scheduled_bends=scheduled_bends, lifts=lifts)

    deltas: list[dict[str, Any]] = []
    if ours.get("ok") and altered.get("ok"):
        for a, b in zip(ours.get("answers", []), altered.get("answers", [])):
            va, vb = a.get("value"), b.get("value")
            if isinstance(va, dict) and isinstance(vb, dict) and "value" in va and "value" in vb:
                diff = float(vb["value"]) - float(va["value"])
                deltas.append(
                    {
                        "name": a.get("name") or "",
                        "ours": float(va["value"]),
                        "altered": float(vb["value"]),
                        "delta": diff,
                        "dimension": va.get("dimension", ""),
                    }
                )
    return sdk._json_clean(
        {
            "ok": bool(ours.get("ok") and altered.get("ok")),
            "file": file,
            "ours": ours,
            "altered": altered,
            "answer_deltas": deltas,
        }
    )
