"""Apple Silicon MLX QLoRA training and compiler-verified RLVR evaluation for `.scene` code generation.

Runs strictly inside an external isolated virtual environment (`.venv-mlx`) with `mlx-lm` installed so
the core `physics-engine` repository remains 100% pure Python stdlib.

Stages:
  1. prepare    — convert `artifacts/training_corpus/{sft_augmented_train,self_repair_train,sft_augmented_val}.jsonl`
                  into `mlx_lm.lora` chat format (`train.jsonl`, `valid.jsonl`, `test.jsonl`).
  2. eval-base  — generate `.scene` completions on N held-out validation prompts using the untuned base
                  model and grade every output with the deterministic `score_scene_candidate` oracle.
  3. train      — fine-tune a QLoRA adapter on Apple Silicon GPU via `mlx_lm.lora`.
  4. eval-tuned — generate `.scene` completions on the exact same held-out prompts using the fine-tuned
                  LoRA adapter and report honest BEFORE vs AFTER `compile@1`, `run@1`, and `mean_reward`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.language.eval_scene_model import evaluate_predictions

DEFAULT_MODEL = "mlx-community/Qwen2.5-Coder-3B-Instruct-4bit"
_FENCE_RE = re.compile(r"```(?:scene)?\s*\n(.*?)```", re.S)


def extract_scene_code(text: str) -> str:
    """Extract a `.scene` program from fenced Markdown or raw model output."""
    m = _FENCE_RE.search(text)
    if m:
        return m.group(1).strip() + "\n"
    idx = text.find('scene "')
    if idx >= 0:
        return text[idx:].strip() + "\n"
    return text.strip() + "\n"


def prepare_mlx_dataset(corpus_dir: Path, mlx_dir: Path, *, seed: int = 42) -> dict[str, int]:
    """Convert SFT + multi-turn self-repair JSONL files into `mlx_lm.lora` `{train,valid,test}.jsonl`."""
    mlx_dir.mkdir(parents=True, exist_ok=True)
    train_rows: list[dict[str, Any]] = []
    for name in ("sft_augmented_train.jsonl", "self_repair_train.jsonl"):
        p = corpus_dir / name
        if p.is_file():
            for line in p.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                obj = json.loads(line)
                if "messages" in obj:
                    train_rows.append({"messages": obj["messages"]})
    val_rows: list[dict[str, Any]] = []
    val_path = corpus_dir / "sft_augmented_val.jsonl"
    if val_path.is_file():
        for line in val_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            if "messages" in obj:
                val_rows.append({"messages": obj["messages"]})

    rng = random.Random(seed)
    rng.shuffle(train_rows)
    rng.shuffle(val_rows)
    valid_split = val_rows[: max(1, len(val_rows) // 2)]
    test_split = val_rows[max(1, len(val_rows) // 2) :] or valid_split

    for fname, rows in (("train.jsonl", train_rows), ("valid.jsonl", valid_split), ("test.jsonl", test_split)):
        (mlx_dir / fname).write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
    counts = {"train": len(train_rows), "valid": len(valid_split), "test": len(test_split)}
    print(f"Prepared MLX chat dataset in {mlx_dir}: {counts}")
    return counts


def run_generation_eval(
    model_id: str,
    corpus_dir: Path,
    out_pred_jsonl: Path,
    out_summary_json: Path,
    *,
    adapter_path: Path | None = None,
    limit: int = 20,
    max_tokens: int = 512,
) -> dict[str, Any]:
    """Generate `.scene` programs on held-out RLVR tasks and grade with the verified compiler oracle."""
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    rlvr_path = corpus_dir / "rlvr_tasks.jsonl"
    all_rows = [json.loads(line) for line in rlvr_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    # Prefer validation-split tasks if present, else deterministic tail sample
    val_rows = [r for r in all_rows if (r.get("metadata") or {}).get("split") == "val"]
    eval_rows = (val_rows if len(val_rows) >= limit else all_rows[-max(limit, 1) :])[:limit]

    print(f"Loading model={model_id} adapter={adapter_path} ...")
    model, tokenizer = load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    sampler = make_sampler(temp=0.0)

    out_pred_jsonl.parent.mkdir(parents=True, exist_ok=True)
    preds: list[dict[str, Any]] = []
    t0 = time.perf_counter()
    for idx, row in enumerate(eval_rows, 1):
        msgs = row.get("prompt_messages") or [
            {"role": "system", "content": row.get("system_prompt", "Write a valid Physics Engine .scene program.")},
            {"role": "user", "content": row.get("prompt", "")},
        ]
        prompt_text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        raw = generate(model, tokenizer, prompt=prompt_text, max_tokens=max_tokens, sampler=sampler, verbose=False)
        cand = extract_scene_code(raw)
        rec = dict(row)
        rec["raw_output"] = raw
        rec["candidate"] = cand
        preds.append(rec)
        print(f"  [{idx:2d}/{len(eval_rows)}] generated {len(cand):4d} chars ({time.perf_counter() - t0:.1f}s elapsed)")

    out_pred_jsonl.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in preds) + "\n", encoding="utf-8")
    summary = evaluate_predictions(out_pred_jsonl, field="candidate", limit=len(preds), require_run=True)
    summary["model"] = model_id
    summary["adapter"] = str(adapter_path) if adapter_path else None
    summary["elapsed_s"] = round(time.perf_counter() - t0, 2)
    out_summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"EVAL SUMMARY ({'TUNED' if adapter_path else 'BASE'}): {json.dumps(summary)}")
    return summary


def train_qlora(
    model_id: str,
    mlx_dir: Path,
    adapter_dir: Path,
    *,
    iters: int = 300,
    batch_size: int = 2,
    grad_accum: int = 4,
    lr: float = 1e-4,
    num_layers: int = 16,
    max_seq_len: int = 1536,
) -> int:
    """Invoke `mlx_lm.lora` to fine-tune QLoRA adapters on Apple Silicon Metal GPU."""
    adapter_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "mlx_lm",
        "lora",
        "--model",
        model_id,
        "--train",
        "--data",
        str(mlx_dir),
        "--adapter-path",
        str(adapter_dir),
        "--iters",
        str(iters),
        "--batch-size",
        str(batch_size),
        "--grad-accumulation-steps",
        str(grad_accum),
        "--learning-rate",
        str(lr),
        "--num-layers",
        str(num_layers),
        "--max-seq-length",
        str(max_seq_len),
        "--steps-per-report",
        "20",
        "--steps-per-eval",
        "100",
        "--val-batches",
        "10",
        "--save-every",
        "100",
        "--grad-checkpoint",
    ]
    print("Running:", " ".join(cmd))
    proc = subprocess.run(cmd)
    return proc.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apple Silicon MLX QLoRA pipeline for .scene code generation.")
    parser.add_argument("stage", choices=("prepare", "eval-base", "train", "eval-tuned", "all"))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--corpus", default="artifacts/training_corpus")
    parser.add_argument("--adapter", default="artifacts/models/scene-coder-3b-lora")
    parser.add_argument("--iters", type=int, default=300)
    parser.add_argument("--eval-limit", type=int, default=16)
    args = parser.parse_args(argv)

    corpus_dir = ROOT / args.corpus
    mlx_dir = corpus_dir / "mlx_data"
    adapter_dir = ROOT / args.adapter

    if args.stage in ("prepare", "all"):
        prepare_mlx_dataset(corpus_dir, mlx_dir)
    if args.stage in ("eval-base", "all"):
        run_generation_eval(
            args.model,
            corpus_dir,
            adapter_dir / "preds_before.jsonl",
            adapter_dir / "eval_before.json",
            adapter_path=None,
            limit=args.eval_limit,
        )
    if args.stage in ("train", "all"):
        rc = train_qlora(args.model, mlx_dir, adapter_dir, iters=args.iters)
        if rc != 0:
            return rc
    if args.stage in ("eval-tuned", "all"):
        run_generation_eval(
            args.model,
            corpus_dir,
            adapter_dir / "preds_after.jsonl",
            adapter_dir / "eval_after.json",
            adapter_path=adapter_dir,
            limit=args.eval_limit,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
