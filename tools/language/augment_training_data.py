"""Generate compiler-verified augmented SFT, multi-turn self-repair, and RLVR corpora for `.scene` codegen.

Expands the ~495 standalone `.scene` seed worlds in `worlds/` into thousands of strictly verified
training examples using three deterministic generators:
1. Multi-style natural-language prompt variants (specification, problem-statement, lab brief).
2. Safe numeric parameter mutations (`let` bindings, step sizes, stop times) filtered through the
   real `.scene` compiler (`simulation.api.sdk.compile_scene`).
3. Multi-turn compiler self-repair trajectories (`E1xx`-`E6xx`): injects realistic unit, tier,
   integrator, or syntax faults, captures the exact compiler diagnostic, and pairs it with the
   repaired program.

Also emits a ready-to-run Apple Silicon `mlx_lm.lora` QLoRA training configuration.

Usage:
    python3 tools/language/augment_training_data.py --out artifacts/training_corpus --max-seeds 60
    python3 tools/language/augment_training_data.py --out artifacts/training_corpus --all
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.language import pipeline as lang_pipeline
from simulation.language.frontend import errors as lang_errors
from tools.language.export_training_data import (
    WORLDS_DIR,
    _extract_explainer_question,
    _extract_metadata,
    build_system_prompt,
)

_LET_NUM_RE = re.compile(
    r"^(\s*let\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(\s+[^\n#]+)?$",
    re.M,
)
_STOP_AT_RE = re.compile(r"^(\s*stop\s+at\s+)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(\s+s)\s*$", re.M)
_TIER_LINE_RE = re.compile(r"^(\s*tier\s+)([0-9a-z]+)\s*$", re.M)
_MASS_LINE_RE = re.compile(r"^(\s*mass\s+)([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)\s+kg\s*$", re.M)


def _fast_check(source: str, file: str, folder: Path | None = None) -> tuple[bool, str]:
    sources = {file: tuple(source.splitlines())}
    try:
        linked = lang_pipeline.link_stage(source, file=file, folder=folder)
        if linked.errors:
            return False, lang_errors.format_report(linked.errors, sources)
        checked = lang_pipeline.check_stage(linked)
        if not checked.errors:
            return True, ""
        return False, lang_errors.format_report(checked.errors, sources)
    except Exception as err:  # noqa: BLE001
        return False, f"{type(err).__name__}: {err}"
def _discover_seeds() -> list[Path]:
    found = []
    for p in sorted(WORLDS_DIR.rglob("*.scene")):
        rel = p.relative_to(WORLDS_DIR)
        if rel.parts and rel.parts[0] == "parts":
            continue
        found.append(p)
    return found


def _prompt_variants(meta: dict[str, Any], question: str, mutation_note: str = "") -> list[str]:
    title = meta["title"] or meta["stem"].replace("_", " ").title()
    desc = meta["description"] or ""
    tier = meta["tier"] or "10"
    axes = meta["axes"] or "2"
    constructs = ", ".join(meta["constructs"][:8]) or "body, potential"
    ds_note = f" Cite dataset {', '.join(meta['datasets'])} in an `evidence` statement." if meta["datasets"] else ""
    extra = f" {mutation_note}" if mutation_note else ""

    v1 = (
        f"Write a verified `.scene` program for: {title}. "
        f"{desc or question} Target tier {tier} in {axes}D using {constructs}.{ds_note}{extra}"
    ).strip()
    v2 = (
        f"Physics simulation task ({meta['category']}): model '{title}' in the `.scene` language "
        f"with explicit SI units, tier {tier}, and {axes} spatial axes. "
        f"Include the relevant laws ({constructs}) and observables.{ds_note}{extra}"
    ).strip()
    v3 = (
        f"Create a runnable `.scene` world titled \"{title}\" (tier {tier}, axes {axes}). "
        f"Physical setup: {(question or desc or title)[:360]}.{ds_note}{extra}"
    ).strip()
    return [v1, v2, v3]


def _mutate_parameters(source: str, rng: random.Random, max_variants: int = 3) -> list[tuple[str, str]]:
    """Produce compiler-verified parameter mutations of `source`."""
    out: list[tuple[str, str]] = []
    let_matches = list(_LET_NUM_RE.finditer(source))
    stop_m = _STOP_AT_RE.search(source)

    scales = (0.75, 1.25, 1.5, 2.0)
    attempts = 0
    while len(out) < max_variants and attempts < max_variants * 3:
        attempts += 1
        cand = source
        notes: list[str] = []
        if let_matches:
            m = rng.choice(let_matches)
            name = m.group(2)
            val = float(m.group(3))
            if val != 0.0 and name not in ("light", "hbar", "h_planck", "big_g", "k_b", "e_charge", "alpha", "alpha0"):
                factor = rng.choice(scales)
                new_val = val * factor
                unit = m.group(4) or ""
                cand = cand[: m.start()] + f"{m.group(1)}{new_val:.6g}{unit}" + cand[m.end() :]
                notes.append(f"Set parameter `{name}` to {new_val:.6g}{(unit or '').strip()}.")
        if not notes and stop_m:
            val = float(stop_m.group(2))
            if val > 0.0:
                factor = rng.choice((0.5, 1.5, 2.0))
                new_val = val * factor
                cand = cand[: stop_m.start()] + f"{stop_m.group(1)}{new_val:.6g}{stop_m.group(3)}" + cand[stop_m.end() :]
                notes.append(f"Run until stop time {new_val:.6g} s.")
        if not notes or cand == source:
            continue
        ok, _ = _fast_check(cand, "<aug>.scene")
        if ok:
            out.append((cand, " ".join(notes)))
    return out


def _inject_fault(source: str, kind: str) -> str | None:
    """Create a realistic broken `.scene` variant for multi-turn compiler self-repair training."""
    if kind == "drop_unit":
        m = _MASS_LINE_RE.search(source)
        if m:
            return source[: m.start()] + f"{m.group(1)}{m.group(2)}" + source[m.end() :]
    if kind == "wrong_tier":
        m = _TIER_LINE_RE.search(source)
        if m and m.group(2) != "0":
            return source[: m.start()] + f"{m.group(1)}0" + source[m.end() :]
    if kind == "bad_keyword":
        if "\nbody " in source:
            return source.replace("\nbody ", "\nparticle ", 1)
    if kind == "missing_stop":
        m = _STOP_AT_RE.search(source)
        if m:
            return source[: m.start()] + source[m.end() :]
    return None


def _chatml_pair(system_prompt: str, user_prompt: str, assistant_code: str, meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
            {"role": "assistant", "content": assistant_code},
        ],
        "metadata": meta,
    }


def _repair_conversation(
    system_prompt: str,
    user_prompt: str,
    broken: str,
    compiler_report: str,
    fixed: str,
    fault_kind: str,
    seed_path: str,
) -> dict[str, Any]:
    return {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
            {"role": "assistant", "content": broken},
            {
                "role": "user",
                "content": (
                    "The `.scene` compiler rejected your program with the following diagnostic:\n"
                    f"```\n{compiler_report.strip()}\n```\n"
                    "Fix the exact error and return the complete corrected `.scene` program."
                ),
            },
            {"role": "assistant", "content": fixed},
        ],
        "metadata": {"seed": seed_path, "fault_kind": fault_kind},
    }


def generate_augmented_corpus(
    out_dir: Path,
    *,
    max_seeds: int | None = None,
    mutations_per_seed: int = 2,
    seed: int = 42,
) -> dict[str, int]:
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    system_prompt = build_system_prompt()
    (out_dir / "grammar_system_prompt.txt").write_text(system_prompt, encoding="utf-8")

    seeds = _discover_seeds()
    if max_seeds is not None:
        seeds = seeds[:max_seeds]

    sft_train: list[dict[str, Any]] = []
    sft_val: list[dict[str, Any]] = []
    repairs: list[dict[str, Any]] = []
    rlvr_tasks: list[dict[str, Any]] = []

    compiled_seeds = 0
    mutated_total = 0
    for path in seeds:
        source = path.read_text(encoding="utf-8")
        ok, _ = _fast_check(source, str(path), folder=path.parent)
        if not ok:
            continue
        compiled_seeds += 1
        meta = _extract_metadata(path, source)
        question = _extract_explainer_question(path.stem)
        is_val = int(hashlib.sha256(path.stem.encode("utf-8")).hexdigest()[:4], 16) % 10 == 0
        bucket = sft_val if is_val else sft_train

        prompts = _prompt_variants(meta, question)
        for pi, pr in enumerate(prompts):
            bucket.append(_chatml_pair(system_prompt, pr, source, {"seed": meta["rel_path"], "variant": f"p{pi}"}))

        rlvr_tasks.append(
            {
                "id": path.stem,
                "prompt": prompts[0],
                "reference_scene": source,
                "verifier_args": {
                    "expected_keywords": meta["constructs"][:4],
                    "expected_dataset": meta["datasets"][0] if meta["datasets"] else None,
                    "require_run": True,
                },
            }
        )

        # Safe compiler-verified parameter mutations
        for mi, (mut_src, note) in enumerate(_mutate_parameters(source, rng, max_variants=mutations_per_seed)):
            mutated_total += 1
            mut_prompt = _prompt_variants(meta, question, mutation_note=note)[mi % 3]
            bucket.append(
                _chatml_pair(
                    system_prompt,
                    mut_prompt,
                    mut_src,
                    {"seed": meta["rel_path"], "variant": f"mut{mi}"},
                )
            )

        # Multi-turn self-repair trajectories using exact real compiler diagnostics
        for fkind in ("drop_unit", "wrong_tier", "bad_keyword", "missing_stop"):
            broken = _inject_fault(source, fkind)
            if not broken or broken == source:
                continue
            bad_ok, bad_report = _fast_check(broken, "<repair>.scene", folder=path.parent)
            if not bad_ok and bad_report:
                repairs.append(
                    _repair_conversation(
                        system_prompt,
                        prompts[0],
                        broken,
                        bad_report,
                        source,
                        fkind,
                        meta["rel_path"],
                    )
                )

    def _write_jsonl(file_path: Path, rows: list[dict[str, Any]]) -> None:
        with file_path.open("w", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    _write_jsonl(out_dir / "sft_augmented_train.jsonl", sft_train)
    _write_jsonl(out_dir / "sft_augmented_val.jsonl", sft_val)
    _write_jsonl(out_dir / "self_repair_train.jsonl", repairs)
    _write_jsonl(out_dir / "rlvr_tasks.jsonl", rlvr_tasks)

    # Write ready-to-run Apple Silicon MLX LoRA config for 32 GB M1/M2/M3 Pro
    mlx_cfg = (
        "# Apple Silicon MLX QLoRA fine-tuning config (32 GB unified memory)\n"
        "# Run: python3 -m mlx_lm.lora --config mlx_train_config.yaml\n"
        "model: \"Qwen/Qwen2.5-Coder-3B-Instruct\"\n"
        "train: true\n"
        f"data: \"{out_dir.as_posix()}\"\n"
        "fine_tune_type: lora\n"
        "batch_size: 2\n"
        "iters: 1200\n"
        "val_batches: 25\n"
        "learning_rate: 1.5e-4\n"
        "steps_per_report: 20\n"
        "steps_per_eval: 100\n"
        "max_seq_length: 2048\n"
        "grad_checkpoint: true\n"
        "lora_parameters:\n"
        "  rank: 16\n"
        "  alpha: 32\n"
        "  dropout: 0.05\n"
        "  scale: 2.0\n"
    )
    (out_dir / "mlx_train_config.yaml").write_text(mlx_cfg, encoding="utf-8")

    return {
        "seeds_scanned": len(seeds),
        "seeds_compiled": compiled_seeds,
        "sft_train": len(sft_train),
        "sft_val": len(sft_val),
        "mutated_variants": mutated_total,
        "self_repair_trajectories": len(repairs),
        "rlvr_tasks": len(rlvr_tasks),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate augmented compiler-verified .scene training corpus.")
    parser.add_argument("--out", required=True, help="Output directory for JSONL corpora and MLX config.")
    parser.add_argument("--max-seeds", type=int, default=None, help="Optional cap on seed worlds to scan.")
    parser.add_argument("--mutations", type=int, default=2, help="Max verified parameter mutations per seed.")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    args = parser.parse_args(argv)
    stats = generate_augmented_corpus(
        Path(args.out),
        max_seeds=args.max_seeds,
        mutations_per_seed=args.mutations,
        seed=args.seed,
    )
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
