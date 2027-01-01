"""Reproducible non-leaking evaluation wrapper for `scene-coder` models (`exclude_self=True`).

Supports both:
  1. Oracle verification of reference programs in a JSONL split (default, core env).
  2. Live MLX model evaluation (`--model <path>`) runnable under `.venv-mlx/bin/python` with
     strict self-exemplar exclusion, measuring `compile@1`, `run@1`, `phase@1`, `repair@2`,
     `mean_reward`, error-code histogram, and median generation latency.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import statistics
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import exec_bundle
from simulation.api.verifier import score_scene_candidate
from tools.language import ask_model
from tools.language.train_mlx_scene_coder import COMPACT_SYSTEM_PROMPT, extract_scene_code

_ERR_CODE_RE = re.compile(r"\bE\d{3}\b")


def retrieve_nonleaking_exemplars(
    prompt: str,
    *,
    exclude_ids: set[str] | None = None,
    top_k: int = 2,
) -> list[tuple[str, str]]:
    """Retrieve exemplars with self-exclusion enforced strictly on normalized file stems."""
    excluded = {s.lower() for s in (exclude_ids or set())}
    if not hasattr(ask_model, "retrieve_exemplars"):
        return []
    raw = ask_model.retrieve_exemplars(prompt, k=top_k + 8)
    out: list[tuple[str, str]] = []
    for item in raw:
        if isinstance(item, tuple) and len(item) == 2:
            rel, src = str(item[0]), str(item[1])
        else:
            continue
        stem = Path(rel).stem.lower()
        if stem and any(ex and (stem == ex or ex in stem) for ex in excluded):
            continue
        out.append((rel, src))
        if len(out) >= top_k:
            break
    return out


def _stratified_sample(rows: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    if limit <= 0 or limit >= len(rows):
        return rows
    by_fam: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_fam.setdefault(str(r.get("family", "other")), []).append(r)
    picked: list[dict[str, Any]] = []
    idx = 0
    fams = sorted(by_fam.keys())
    while len(picked) < limit and any(by_fam.values()):
        fam = fams[idx % len(fams)]
        bucket = by_fam[fam]
        if bucket:
            picked.append(bucket.pop(0))
        idx += 1
    return picked


def eval_benchmark_jsonl(path: Path, *, limit: int = 0) -> dict[str, Any]:
    """Score reference programs in a corpus JSONL split using the live RLVR verifier."""
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = _stratified_sample(rows, limit)
    ok_compile = 0
    ok_run = 0
    rewards: list[float] = []
    for row in rows:
        src = row.get("fixed_source") or row.get("source") or ""
        sc = score_scene_candidate(src, file=f"{row.get('id', 'item')}.scene", require_run=True, timeout_s=20.0)
        ok_compile += int(sc.compiled_ok)
        ok_run += int(sc.ran_ok)
        rewards.append(float(sc.reward))
    n = max(1, len(rows))
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "mode": "oracle_reference",
        "split": str(path),
        "exclude_self": True,
        "count": len(rows),
        "compile_rate": round(ok_compile / n, 4),
        "run_rate": round(ok_run / n, 4),
        "mean_reward": round(sum(rewards) / n, 4),
    }


def eval_model_live(
    path: Path,
    model_path: str,
    *,
    adapter_path: str | None = None,
    limit: int = 20,
    max_tokens: int = 560,
    use_retrieval: bool = True,
) -> dict[str, Any]:
    """Run live non-leaking MLX generation + compiler-oracle repair evaluation."""
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_logits_processors, make_sampler

    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = _stratified_sample(rows, limit)
    model, tok = load(model_path, adapter_path=adapter_path)
    sampler = make_sampler(temp=0.0)
    rep_proc = make_logits_processors(repetition_penalty=1.05)

    compile_1 = 0
    run_1 = 0
    phase_1 = 0
    repair_2 = 0
    rewards: list[float] = []
    latencies: list[float] = []
    err_hist: Counter[str] = Counter()
    fam_stats: dict[str, list[int]] = {}
    details: list[dict[str, Any]] = []

    for idx, row in enumerate(rows, 1):
        prompt = str(row.get("prompt", ""))
        fam = str(row.get("family", "other"))
        excl = {str(row.get("id", ""))}
        if row.get("source_file"):
            excl.add(Path(str(row["source_file"])).stem)
        user_msg = prompt
        if use_retrieval and fam != "self_repair":
            ex = retrieve_nonleaking_exemplars(prompt, exclude_ids=excl, top_k=1)
            if ex:
                rel, ex_src = ex[0]
                user_msg = (
                    f"Reference `.scene` syntax ({rel}):\n```scene\n{ex_src[:1800]}\n```\n\n"
                    f"Write a standalone `.scene` program for:\n{prompt}"
                )
        msgs = [{"role": "system", "content": COMPACT_SYSTEM_PROMPT}, {"role": "user", "content": user_msg}]
        pt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        t0 = time.perf_counter()
        raw = generate(model, tok, prompt=pt, max_tokens=max_tokens, sampler=sampler, logits_processors=rep_proc, verbose=False)
        lat = time.perf_counter() - t0
        latencies.append(lat)

        code = ask_model.normalize_scene_candidate(extract_scene_code(raw))
        sc = score_scene_candidate(code, file=f"<{row.get('id', idx)}>.scene", require_run=True, timeout_s=15.0)
        c1 = bool(sc.compiled_ok)
        r1 = bool(sc.ran_ok)
        p1 = False
        if r1:
            try:
                ph = exec_bundle.phase_svg(code, file=f"<{row.get('id', idx)}>.scene")
                p1 = bool(ph.get("ok") and ph.get("panels", 0) >= 1)
            except Exception:  # noqa: BLE001
                p1 = False
        else:
            for fb in sc.repair_feedback[:3]:
                if fb.get("code"):
                    err_hist[str(fb["code"])] += 1
            if not sc.repair_feedback:
                for ec in _ERR_CODE_RE.findall(str(sc.notes or "")):
                    err_hist[ec] += 1

        rep_ok = r1
        if not r1 and sc.repair_feedback:
            fb_txt = "\n".join(f"[{f.get('code')}] line {f.get('line')}: {f.get('message')}" for f in sc.repair_feedback[:5])
            fix_msgs = [
                {"role": "system", "content": COMPACT_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Fix this `.scene` program.\n\nBroken:\n```scene\n{code.strip()}\n```\n\nDiagnostics:\n{fb_txt}\n\nReturn a single ```scene ... ``` block.",
                },
            ]
            pt2 = tok.apply_chat_template(fix_msgs, tokenize=False, add_generation_prompt=True)
            raw2 = generate(model, tok, prompt=pt2, max_tokens=max_tokens, sampler=sampler, logits_processors=rep_proc, verbose=False)
            code2 = ask_model.normalize_scene_candidate(extract_scene_code(raw2))
            sc2 = score_scene_candidate(code2, file=f"<{row.get('id', idx)}_r2>.scene", require_run=True, timeout_s=15.0)
            rep_ok = bool(sc2.ran_ok)

        compile_1 += int(c1)
        run_1 += int(r1)
        phase_1 += int(p1)
        repair_2 += int(rep_ok)
        rewards.append(float(sc.reward))
        fs = fam_stats.setdefault(fam, [0, 0, 0])
        fs[0] += 1; fs[1] += int(r1); fs[2] += int(rep_ok)
        details.append({"id": row.get("id"), "family": fam, "compile1": c1, "run1": r1, "phase1": p1, "repair2": rep_ok, "reward": round(float(sc.reward), 3), "latency_s": round(lat, 2)})
        print(f"[eval] {idx}/{len(rows)} fam={fam} c1={int(c1)} r1={int(r1)} rep2={int(rep_ok)} lat={lat:.1f}s", flush=True)

    n = max(1, len(rows))
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "mode": "live_mlx",
        "model": model_path,
        "adapter": adapter_path,
        "split": str(path),
        "exclude_self": True,
        "use_retrieval": use_retrieval,
        "count": len(rows),
        "compile_at_1": round(compile_1 / n, 4),
        "run_at_1": round(run_1 / n, 4),
        "phase_at_1": round(phase_1 / n, 4),
        "repair_at_2": round(repair_2 / n, 4),
        "mean_reward": round(sum(rewards) / n, 4),
        "median_latency_s": round(statistics.median(latencies), 2) if latencies else 0.0,
        "error_histogram": dict(err_hist.most_common()),
        "by_family": {k: {"n": v[0], "run1": v[1], "repair2": v[2]} for k, v in sorted(fam_stats.items())},
        "details": details,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Non-leaking corpus verifier & live MLX evaluator.")
    parser.add_argument("jsonl", help="Path to benchmark JSONL file")
    parser.add_argument("--model", default=None, help="Local MLX/HF model dir for live evaluation")
    parser.add_argument("--adapter-path", default=None, help="Optional LoRA adapter dir")
    parser.add_argument("--limit", type=int, default=0, help="Max rows to check (0 = all)")
    parser.add_argument("--out", default=None, help="Optional JSON output file path")
    parser.add_argument("--no-retrieval", action="store_true", help="Disable exemplar retrieval")
    args = parser.parse_args(argv)
    if args.model:
        rep = eval_model_live(
            Path(args.jsonl),
            args.model,
            adapter_path=args.adapter_path,
            limit=args.limit or 20,
            use_retrieval=not args.no_retrieval,
        )
    else:
        rep = eval_benchmark_jsonl(Path(args.jsonl), limit=args.limit)
    text = json.dumps(rep, indent=2) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
