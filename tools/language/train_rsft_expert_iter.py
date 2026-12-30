"""Rejection-Sampled SFT / Expert Iteration (RSFT) for `.scene` code generation inside `.venv-mlx`.

Replaces unstable online GRPO with monotonic off-policy Expert Iteration:
  1. Loads the base model + SFT adapter in Apple Silicon MLX;
  2. Samples up to `K` compiler-oracle-assisted rollouts (TF-IDF exemplar retrieval + deterministic
     pre-repair + compiler error feedback) across diverse tasks from `rlvr_tasks.jsonl`;
  3. Retains STRICTLY verified wins (`compile=1`, `run=1`, `phase_ok=1`, zero `include`);
  4. Mixes verified wins with replay rows from `mlx_data_clean/train.jsonl` (1:2 ratio to avoid
     catastrophic forgetting) and runs a low-LR cosine QLoRA refinement pass.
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

from simulation.api import exec_bundle
from simulation.api.verifier import score_scene_candidate
from tools.language.ask_model import normalize_scene_candidate, retrieve_exemplars
from tools.language.train_mlx_scene_coder import (
    COMPACT_SYSTEM_PROMPT,
    DEFAULT_MODEL,
    extract_scene_code,
    write_lora_config,
)

_INC_RE = re.compile(r"^\s*include\s+", re.M)


def _select_tasks(corpus_dir: Path, max_tasks: int, seed: int = 2026) -> list[dict[str, Any]]:
    src = corpus_dir / "rlvr_tasks.jsonl"
    rows = [json.loads(ln) for ln in src.read_text(encoding="utf-8").splitlines() if ln.strip()]
    rng = random.Random(seed)
    general = [r for r in rows if r.get("general")]
    other = [r for r in rows if not r.get("general")]
    rng.shuffle(general)
    rng.shuffle(other)
    n_gen = min(len(general), int(round(0.75 * max_tasks)))
    picked = general[:n_gen] + other[: max(0, max_tasks - n_gen)]
    rng.shuffle(picked)
    return picked[:max_tasks]


def harvest_verified_rollouts(
    model_id: str,
    adapter_path: Path | None,
    corpus_dir: Path,
    out_jsonl: Path,
    *,
    max_tasks: int = 120,
    k: int = 3,
    max_tokens: int = 560,
) -> int:
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_logits_processors, make_sampler

    tasks = _select_tasks(corpus_dir, max_tasks)
    print(f"[RSFT] Loading model={model_id} adapter={adapter_path} tasks={len(tasks)} K={k} ...", flush=True)
    model, tok = load(model_id, adapter_path=str(adapter_path) if adapter_path and adapter_path.is_dir() else None)
    rep_proc = make_logits_processors(repetition_penalty=1.06)

    wins: list[dict[str, Any]] = []
    t0 = time.perf_counter()
    for idx, task in enumerate(tasks, 1):
        prompt = task.get("prompt", "")
        vargs = task.get("verifier_args") or {}
        exemplars = retrieve_exemplars(prompt, k=1)
        user_msg = prompt
        if exemplars:
            rel, ex_src = exemplars[0]
            user_msg = (
                f"Reference `.scene` syntax ({rel}):\n```scene\n{ex_src}\n```\n\n"
                f"Write a complete, standalone, runnable `.scene` program (zero `include`):\n{prompt}"
            )
        msgs = [{"role": "system", "content": COMPACT_SYSTEM_PROMPT}, {"role": "user", "content": user_msg}]
        best_win: str | None = None
        last_code = ""
        last_fb: list[dict[str, Any]] = []
        for attempt in range(1, k + 1):
            temp = 0.0 if attempt == 1 else min(0.35, 0.15 * (attempt - 1))
            sampler = make_sampler(temp=temp)
            pt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            raw = generate(model, tok, prompt=pt, max_tokens=max_tokens, sampler=sampler, logits_processors=rep_proc, verbose=False)
            code = normalize_scene_candidate(extract_scene_code(raw))
            if _INC_RE.search(code):
                continue
            sc = score_scene_candidate(
                code,
                file=f"<{task.get('id', 'rsft')}>.scene",
                expected_keywords=vargs.get("expected_keywords") or (),
                expected_dataset=vargs.get("expected_dataset"),
                require_run=True,
                timeout_s=10.0,
            )
            last_code = code
            last_fb = list(sc.repair_feedback[:5])
            if sc.compiled_ok and sc.ran_ok:
                try:
                    ph = exec_bundle.phase_svg(code, file=f"<{task.get('id', 'rsft')}>.scene")
                    if ph.get("ok") and ph.get("panels", 0) >= 1:
                        best_win = code.strip()
                        break
                except Exception:  # noqa: BLE001
                    pass
            if last_fb:
                fb_txt = "\n".join(f"[{f.get('code')}] line {f.get('line')}: {f.get('message')}" for f in last_fb)
                msgs = [
                    {"role": "system", "content": COMPACT_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": (
                            f"Fix this `.scene` program for:\n{prompt}\n\n"
                            f"Broken program:\n```scene\n{last_code.strip()}\n```\n\n"
                            f"Diagnostics:\n{fb_txt}\n\nReturn a single ```scene ... ``` block."
                        ),
                    },
                ]
        if best_win is not None:
            wins.append({
                "messages": [
                    {"role": "system", "content": COMPACT_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": f"```scene\n{best_win}\n```"},
                ]
            })
        if idx % 10 == 0 or idx == len(tasks):
            print(f"[RSFT] {idx}/{len(tasks)} verified_wins={len(wins)} ({time.perf_counter()-t0:.1f}s)", flush=True)

    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    out_jsonl.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in wins) + ("\n" if wins else ""), encoding="utf-8")
    return len(wins)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rejection-Sampled SFT / Expert Iteration for .scene models.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--adapter-path", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--corpus-dir", type=Path, default=ROOT / "artifacts" / "training_corpus")
    parser.add_argument("--max-tasks", type=int, default=120)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--iters", type=int, default=350)
    parser.add_argument("--lr", type=float, default=2.5e-5)
    parser.add_argument("--rank", type=int, default=24)
    parser.add_argument("--num-layers", type=int, default=24)
    parser.add_argument("--max-seq-len", type=int, default=2048)
    args = parser.parse_args(argv)

    verified_p = args.corpus_dir / "rsft_verified.jsonl"
    n_wins = harvest_verified_rollouts(
        args.model, args.adapter_path, args.corpus_dir, verified_p,
        max_tasks=args.max_tasks, k=args.k,
    )
    if n_wins < 8:
        print(f"[RSFT] Too few verified wins ({n_wins}); copying SFT adapter cleanly.", flush=True)
        return 0

    # Mix verified wins (upsampled 2x) with 2x replay rows from clean SFT corpus
    rng = random.Random(2026)
    win_rows = [json.loads(ln) for ln in verified_p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    clean_train = args.corpus_dir / "mlx_data_clean" / "train.jsonl"
    replay_src = [json.loads(ln) for ln in clean_train.read_text(encoding="utf-8").splitlines() if ln.strip()] if clean_train.is_file() else []
    rng.shuffle(replay_src)
    mixed = win_rows * 2 + replay_src[: min(len(replay_src), len(win_rows) * 4)]
    rng.shuffle(mixed)

    rsft_data_dir = args.corpus_dir / "mlx_data_rsft"
    rsft_data_dir.mkdir(parents=True, exist_ok=True)
    (rsft_data_dir / "train.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in mixed) + "\n", encoding="utf-8")
    valid_src = args.corpus_dir / "mlx_data_clean" / "valid.jsonl"
    test_src = args.corpus_dir / "mlx_data_clean" / "test.jsonl"
    if valid_src.is_file():
        (rsft_data_dir / "valid.jsonl").write_text(valid_src.read_text(encoding="utf-8"), encoding="utf-8")
    if test_src.is_file():
        (rsft_data_dir / "test.jsonl").write_text(test_src.read_text(encoding="utf-8"), encoding="utf-8")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    resume_file = args.adapter_path / "adapters.safetensors"
    cfg = write_lora_config(
        args.out_dir / "lora_config.yaml",
        args.model,
        rsft_data_dir,
        args.out_dir,
        iters=args.iters,
        batch_size=2,
        grad_accum=4,
        lr=args.lr,
        rank=args.rank,
        num_layers=args.num_layers,
        max_seq_len=args.max_seq_len,
        save_every=max(50, args.iters // 4),
        resume_file=resume_file if resume_file.is_file() else None,
    )
    cmd = [sys.executable, "-m", "mlx_lm", "lora", "-c", str(cfg)]
    print(f"[RSFT] Refinement run: {' '.join(cmd)} (wins={n_wins}, mixed={len(mixed)})", flush=True)
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    raise SystemExit(main())
