"""Export `.scene` worlds and explainers into SFT (ChatML) and RLVR/GRPO JSONL training corpora.

Harvests standalone `.scene` programs from `worlds/` (excluding reusable `parts/` fragments),
pairs each program with natural-language physics prompts built from its header (`scene`,
`description`), matching preset explainer (`simulation/presets/explainers/<KEY>.md`), and
structural metadata (tier, axes, theory, constructs, cited datasets), and attaches deterministic
verifier arguments compatible with `simulation.api.verifier.score_scene_candidate` and the MCP
`physics_verify_candidate` tool.

Usage:
    python3 tools/language/export_training_data.py --stats
    python3 tools/language/export_training_data.py --out /tmp/scene_corpus --validate
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import sdk, verifier

WORLDS_DIR = ROOT / "worlds"
EXPLAINERS_DIR = ROOT / "simulation" / "presets" / "explainers"
GRAMMAR_PATH = ROOT / "simulation" / "language" / "tables" / "grammar.ebnf"
UNITS_PATH = ROOT / "simulation" / "language" / "tables" / "units.toml"

_SCENE_TITLE = re.compile(r'^\s*scene\s+"([^"]+)"', re.M)
_SCENE_DESC = re.compile(r'^\s*description\s+"([^"]+)"', re.M)
_TIER_RE = re.compile(r"^\s*tier\s+([0-9a-z]+)", re.M)
_AXES_RE = re.compile(r"^\s*axes\s+(\d+)", re.M)
_THEORY_RE = re.compile(r"^\s*theory\s+([a-zA-Z0-9_-]+)", re.M)
_DATASET_RE = re.compile(r"\bdataset\s+([A-Z0-9_]+)")
_CONSTRUCT_KEYS = (
    "potential",
    "lagrangian",
    "hamiltonian",
    "dissipation",
    "constraint",
    "field",
    "density",
    "equation",
    "euclidean",
    "gauge",
    "bend",
    "evidence",
    "integrator",
    "body",
    "anchor",
    "watch",
    "ask",
)


def build_system_prompt() -> str:
    """Build a compact authoritative system prompt from the live EBNF grammar and SI unit table."""
    grammar_lines: list[str] = []
    if GRAMMAR_PATH.exists():
        for line in GRAMMAR_PATH.read_text(encoding="utf-8").splitlines():
            st = line.strip()
            if st and not st.startswith("(*"):
                grammar_lines.append(line)
    grammar_excerpt = "\n".join(grammar_lines[:60])
    return (
        "You are a first-principles physics programmer writing verified `.scene` world programs.\n"
        "Output a complete, syntactically valid `.scene` program with exact SI units on every "
        "dimensional literal, explicit `tier`, `axes`, `step`, `stop`, and either `evidence` "
        "against a cited dataset or `no_evidence` with a reason.\n"
        "Core grammar rules:\n"
        "```ebnf\n"
        f"{grammar_excerpt}\n"
        "```\n"
        "Rules: declare bodies with `body Name` (with `mass`, `place`, `velocity`), anchors with "
        "`anchor Name`, variational terms with `potential name = ...`, `lagrangian ...`, "
        "`hamiltonian ...`, `dissipation name = ...`, `constraint name ...`, fields with `grid` + "
        "`field` + `density`/`equation`, integrators under `theory` via `integrator verlet|yoshida4|rk45`, "
        "and observables via `watch` and `ask`."
    )


def _extract_explainer_question(stem: str) -> str:
    """Extract the 'The question' paragraph from `simulation/presets/explainers/<STEM>.md`."""
    path = EXPLAINERS_DIR / f"{stem}.md"
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"###\s+The question\s*\n+(.*?)(?:\n###\s+|\Z)", text, re.S)
    if not m:
        return ""
    block = m.group(1).strip()
    # Keep concise plain prose (drop large Markdown tables when very long).
    lines = [ln.strip() for ln in block.splitlines() if not ln.strip().startswith("|")]
    joined = " ".join(ln for ln in lines if ln)
    return joined[:700].strip()


def _extract_metadata(path: Path, source: str) -> dict[str, Any]:
    rel = path.relative_to(WORLDS_DIR).as_posix()
    category = path.relative_to(WORLDS_DIR).parts[0]
    title_m = _SCENE_TITLE.search(source)
    desc_m = _SCENE_DESC.search(source)
    tier_m = _TIER_RE.search(source)
    axes_m = _AXES_RE.search(source)
    theory_m = _THEORY_RE.search(source)
    datasets = sorted(set(_DATASET_RE.findall(source)))
    present_constructs = [
        kw for kw in _CONSTRUCT_KEYS if re.search(rf"^\s*{re.escape(kw)}\b", source, re.M)
    ]
    return {
        "rel_path": f"worlds/{rel}",
        "stem": path.stem,
        "category": category,
        "title": title_m.group(1).strip() if title_m else path.stem.replace("_", " ").title(),
        "description": desc_m.group(1).strip() if desc_m else "",
        "tier": tier_m.group(1) if tier_m else "",
        "axes": int(axes_m.group(1)) if axes_m else None,
        "theory": theory_m.group(1) if theory_m else "",
        "datasets": datasets,
        "constructs": present_constructs,
    }


def _build_user_prompt(meta: dict[str, Any], explainer_q: str) -> str:
    """Synthesize a clean natural-language physics specification prompt for one world."""
    parts = [f"Write a `.scene` physics program for: {meta['title']}."]
    if meta["description"]:
        parts.append(meta["description"])
    if explainer_q:
        parts.append(f"Physical context: {explainer_q}")
    specs: list[str] = []
    if meta["tier"]:
        specs.append(f"tier {meta['tier']}")
    if meta["axes"] is not None:
        specs.append(f"{meta['axes']} spatial axis" + ("es" if meta["axes"] != 1 else ""))
    if meta["theory"]:
        specs.append(f"theory `{meta['theory']}`")
    if meta["constructs"]:
        key_c = [c for c in meta["constructs"] if c not in ("body", "ask", "watch")][:5]
        if key_c:
            specs.append("using " + ", ".join(f"`{c}`" for c in key_c))
    if meta["datasets"]:
        specs.append("comparing evidence against dataset " + ", ".join(meta["datasets"]))
    if specs:
        parts.append("Requirements: " + "; ".join(specs) + ".")
    return "\n\n".join(parts)


def _deterministic_split(rel_path: str, val_fraction: float = 0.10) -> str:
    digest = hashlib.sha256(rel_path.encode("utf-8")).digest()
    bucket = int.from_bytes(digest[:4], "big") / float(2**32)
    return "val" if bucket < val_fraction else "train"


def collect_records(
    *,
    validate: bool = False,
    verify_run: bool = False,
    limit: int | None = None,
    val_fraction: float = 0.10,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Harvest standalone `.scene` worlds into structured SFT and RLVR sample dicts."""
    system_prompt = build_system_prompt()
    paths = [
        p
        for p in sorted(WORLDS_DIR.rglob("*.scene"))
        if p.relative_to(WORLDS_DIR).parts[0] != "parts"
    ]
    if limit is not None:
        paths = paths[: max(0, int(limit))]

    records: list[dict[str, Any]] = []
    skipped_compile = 0
    explainer_hits = 0
    emittable_count = 0
    categories: dict[str, int] = {}

    for path in paths:
        source = path.read_text(encoding="utf-8")
        meta = _extract_metadata(path, source)
        emittable = False
        if validate or verify_run:
            compiled = sdk.compile_scene(source, file=str(path), folder=path.parent)
            if not compiled.ok:
                skipped_compile += 1
                continue
            emittable = compiled.emittable
            if emittable:
                emittable_count += 1
            if verify_run:
                sc = verifier.score_scene_candidate(source, file=str(path), folder=path.parent)
                if not sc.ok:
                    skipped_compile += 1
                    continue

        explainer_q = _extract_explainer_question(path.stem)
        if explainer_q:
            explainer_hits += 1
        user_prompt = _build_user_prompt(meta, explainer_q)
        split = _deterministic_split(meta["rel_path"], val_fraction=val_fraction)
        categories[meta["category"]] = categories.get(meta["category"], 0) + 1

        expected_kw = [c for c in meta["constructs"] if c in ("potential", "lagrangian", "hamiltonian", "dissipation", "constraint", "field", "density", "equation", "euclidean", "gauge", "bend", "integrator")]
        verifier_args = {
            "expected_keywords": expected_kw,
            "expected_dataset": meta["datasets"][0] if meta["datasets"] else None,
            "require_run": True,
            "require_emittable": emittable,
        }
        records.append(
            {
                "id": meta["rel_path"],
                "split": split,
                "meta": meta,
                "sft": {
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                        {"role": "assistant", "content": source},
                    ],
                    "meta": meta,
                },
                "rlvr": {
                    "id": meta["rel_path"],
                    "split": split,
                    "system": system_prompt,
                    "prompt": user_prompt,
                    "reference_scene": source,
                    "verifier_args": verifier_args,
                },
            }
        )

    stats = {
        "scanned": len(paths),
        "exported": len(records),
        "skipped_compile": skipped_compile,
        "train": sum(1 for r in records if r["split"] == "train"),
        "val": sum(1 for r in records if r["split"] == "val"),
        "with_explainer": explainer_hits,
        "emittable": emittable_count,
        "categories": dict(sorted(categories.items())),
    }
    return records, stats


def export_corpus(
    out_dir: str | Path,
    *,
    validate: bool = False,
    verify_run: bool = False,
    limit: int | None = None,
    val_fraction: float = 0.10,
) -> dict[str, Any]:
    """Write `sft_train.jsonl`, `sft_val.jsonl`, `rlvr_tasks.jsonl`, and `grammar_system_prompt.txt`."""
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    records, stats = collect_records(
        validate=validate,
        verify_run=verify_run,
        limit=limit,
        val_fraction=val_fraction,
    )
    (target / "grammar_system_prompt.txt").write_text(build_system_prompt() + "\n", encoding="utf-8")
    with (
        (target / "sft_train.jsonl").open("w", encoding="utf-8") as f_train,
        (target / "sft_val.jsonl").open("w", encoding="utf-8") as f_val,
        (target / "rlvr_tasks.jsonl").open("w", encoding="utf-8") as f_rlvr,
    ):
        for rec in records:
            sft_line = json.dumps(rec["sft"], ensure_ascii=False) + "\n"
            if rec["split"] == "val":
                f_val.write(sft_line)
            else:
                f_train.write(sft_line)
            f_rlvr.write(json.dumps(rec["rlvr"], ensure_ascii=False) + "\n")
    (target / "manifest.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export .scene programs and explainers to SFT ChatML and RLVR/GRPO JSONL corpora."
    )
    parser.add_argument("--out", default=None, help="Output directory for JSONL files.")
    parser.add_argument("--stats", action="store_true", help="Print corpus statistics without writing files.")
    parser.add_argument("--validate", action="store_true", help="Compile every .scene file and drop failures.")
    parser.add_argument("--verify-run", action="store_true", help="Run every .scene file through the RLVR verifier.")
    parser.add_argument("--limit", type=int, default=None, help="Optional max number of worlds to process.")
    parser.add_argument("--val-fraction", type=float, default=0.10, help="Validation split fraction (default 0.10).")
    args = parser.parse_args(argv)

    if args.out and not args.stats:
        stats = export_corpus(
            args.out,
            validate=args.validate,
            verify_run=args.verify_run,
            limit=args.limit,
            val_fraction=args.val_fraction,
        )
    else:
        _, stats = collect_records(
            validate=args.validate,
            verify_run=args.verify_run,
            limit=args.limit,
            val_fraction=args.val_fraction,
        )
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
