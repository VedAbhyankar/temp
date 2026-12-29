"""Evaluate candidate `.scene` model generations using the deterministic RLVR verifier oracle.

Reads a JSONL file of model predictions (or evaluates reference answers from `rlvr_tasks.jsonl`
as a baseline sanity check), scores every candidate via `simulation.api.verifier.score_scene_candidate`,
and reports `compile@1`, `run@1`, `mean_reward`, conservation rate, and diagnostic code frequencies.

Usage:
    python3 tools/language/eval_scene_model.py artifacts/training_corpus/rlvr_tasks.jsonl --field reference_scene --limit 25
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api.verifier import score_scene_candidate


def evaluate_predictions(
    jsonl_path: Path,
    *,
    field: str = "candidate",
    limit: int | None = None,
    require_run: bool = True,
) -> dict[str, Any]:
    rows = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if limit is not None:
        rows = rows[:limit]

    total = len(rows)
    compile_ok = 0
    run_ok = 0
    reward_sum = 0.0
    error_codes: Counter[str] = Counter()

    for row in rows:
        src = str(row.get(field) or "")
        vargs = row.get("verifier_args") or {}
        score = score_scene_candidate(
            src,
            file=f"<{row.get('id', 'cand')}>.scene",
            expected_keywords=vargs.get("expected_keywords") or (),
            expected_dataset=vargs.get("expected_dataset"),
            require_run=require_run and bool(vargs.get("require_run", True)),
        )
        reward_sum += score.reward
        if score.stages.get("type_unit_check", 0.0) >= 0.3:
            compile_ok += 1
        if score.stages.get("lower_run", 0.0) >= 0.25:
            run_ok += 1
        for fb in score.repair_feedback:
            code = str(fb.get("code") or "UNKNOWN")
            error_codes[code] += 1

    denom = max(1, total)
    return {
        "total": total,
        "compile_at_1": round(compile_ok / denom, 4),
        "run_at_1": round(run_ok / denom, 4),
        "mean_reward": round(reward_sum / denom, 4),
        "top_error_codes": error_codes.most_common(10),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate .scene model completions against the compiler/RLVR oracle.")
    parser.add_argument("jsonl", help="Path to JSONL file with candidate or reference .scene programs.")
    parser.add_argument("--field", default="candidate", help="JSON field containing the .scene source text.")
    parser.add_argument("--limit", type=int, default=None, help="Evaluate at most N examples.")
    parser.add_argument("--no-run", action="store_true", help="Score compilation only without numerical execution.")
    args = parser.parse_args(argv)
    summary = evaluate_predictions(
        Path(args.jsonl),
        field=args.field,
        limit=args.limit,
        require_run=not args.no_run,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
