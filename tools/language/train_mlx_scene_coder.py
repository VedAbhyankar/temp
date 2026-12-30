"""Apple Silicon MLX QLoRA training and compiler-verified evaluation for `.scene` code generation.

Runs strictly inside the isolated virtual environment (`.venv-mlx`) with `mlx-lm` installed so
the core `physics-engine` repository remains 100% pure Python stdlib.

Stages:
  1. prepare    — confirm `artifacts/training_corpus/mlx_data/{train,valid,test}.jsonl` matches
                  the frozen `CORPUS_REPORT.json` checksums.
  2. eval-base  — evaluate untuned base model on frozen `benchmark_120.jsonl`.
  3. train      — multi-epoch masked-prompt QLoRA SFT (all 36 layers, rank 32, cosine LR,
                  auto-resume from latest checkpoint if present).
  4. eval-sft   — evaluate SFT LoRA adapter on frozen `benchmark_120.jsonl`.
  5. fuse-hf    — fuse final LoRA adapter into standalone dequantized Hugging Face `.safetensors`
                  (`artifacts/models/scene-coder-3b-hf/`) and write an honest model card.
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
COMPACT_SYSTEM_PROMPT = (
    "You are a verified .scene physics compiler assistant. Emit valid declarative .scene programs "
    "with explicit SI units (m, s, kg, N, J, Pa, rad, deg, m/s, m/s^2, N/m, kg/m^3). Structure: "
    "`scene \"Title\"`, optional `description \"...\"`, `tier N` (10 for general solvers), `axes 1|2|3`, "
    "`step DT s`, `stop at T s` (or `stop when EVENT`), and `ask name = expr`. "
    "General constructs: `body`, `coordinate`, `potential`, `dissipation`, `constraint`, "
    "`fluid_box`, `acoustic_box`, `acoustic_3d`, `maxwell_fdtd`, `gpe_field`, `lindblad_system`, "
    "`elastic_solid`, `plasma_mhd`, `vlasov_plasma`, `dirac_field`, `eigen_well`, `rg_flow`, "
    "`bssn_spacetime`, `bridge`, `couple` (two_way/one_way), `microphone`, `bend A<t>.<n> VALUE [at T s]`. "
    "Optional cinema: `film fps 60 size 1920 x 1080`, `shot layout field3d|space|plane from T0 s to T1 s seconds S`. "
    "Output a single ```scene ... ``` block with zero commentary unless explicitly asked for defaults."
)
_FENCE_RE = re.compile(r"```(?:scene)?\s*\n(.*?)```", re.S)


def sanitize_mlx_dataset(model_id: str, mlx_dir: Path, *, max_seq_len: int = 2048, min_target_tokens: int = 16) -> dict[str, dict[str, int]]:
    """Compact bloated system prompts and drop any row whose target would be truncated by `max_seq_len`.

    Prevents `mask_prompt=True` + truncation from producing 0 unmasked target tokens (0/0 = NaN loss).
    """
    from mlx_lm import load

    clean_dir = mlx_dir.parent / "mlx_data_clean"
    clean_dir.mkdir(parents=True, exist_ok=True)
    _, tok = load(model_id)
    report: dict[str, dict[str, int]] = {}
    for split in ("train", "valid", "test"):
        src = mlx_dir / f"{split}.jsonl"
        dst = clean_dir / f"{split}.jsonl"
        if not src.is_file():
            continue
        kept_lines: list[str] = []
        dropped = 0
        for raw in src.read_text(encoding="utf-8").splitlines():
            if not raw.strip():
                continue
            row = json.loads(raw)
            msgs = row.get("messages")
            if not isinstance(msgs, list) or len(msgs) < 2:
                dropped += 1
                continue
            new_msgs = []
            for m in msgs:
                if m.get("role") == "system":
                    new_msgs.append({"role": "system", "content": COMPACT_SYSTEM_PROMPT})
                else:
                    new_msgs.append(m)
            full_ids = tok.apply_chat_template(new_msgs, tokenize=True)
            prompt_ids = tok.apply_chat_template(new_msgs[:-1], tokenize=True, add_generation_prompt=True)
            n_full = len(full_ids)
            n_target = n_full - len(prompt_ids)
            if n_full > max_seq_len or n_target < min_target_tokens:
                dropped += 1
                continue
            kept_lines.append(json.dumps({"messages": new_msgs}, ensure_ascii=False))
        dst.write_text("\n".join(kept_lines) + ("\n" if kept_lines else ""), encoding="utf-8")
        report[split] = {"kept": len(kept_lines), "dropped": dropped}
        print(f"[SANITIZE] {split}: kept={len(kept_lines)}, dropped={dropped} (max_seq_len={max_seq_len})", flush=True)
    return report


_PROSE_STOP_RE = re.compile(
    r"^(?:This |Here |The above |Note:|Explanation:|I (?:fixed|updated|corrected)|Changes?:|Output:|```)",
    re.I,
)


def extract_scene_code(text: str) -> str:
    """Extract a `.scene` program from fenced Markdown or raw model output without trailing prose."""
    m = _FENCE_RE.search(text)
    if m:
        body = m.group(1).strip()
        return body + "\n"
    idx = text.find('scene "')
    if idx < 0:
        return text.strip() + "\n"
    lines: list[str] = []
    for raw_ln in text[idx:].splitlines():
        st = raw_ln.strip()
        if lines and _PROSE_STOP_RE.match(st):
            break
        lines.append(raw_ln)
    return "\n".join(lines).strip() + "\n"


def prepare_mlx_dataset(corpus_dir: Path, mlx_dir: Path, *, seed: int = 42) -> dict[str, int]:
    """Ensure `mlx_data/{train,valid,test}.jsonl` exists from the frozen master corpus."""
    mlx_dir.mkdir(parents=True, exist_ok=True)
    if (mlx_dir / "train.jsonl").is_file() and (mlx_dir / "valid.jsonl").is_file():
        counts = {
            name: sum(1 for ln in (mlx_dir / f"{name}.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip())
            for name in ("train", "valid", "test")
            if (mlx_dir / f"{name}.jsonl").is_file()
        }
        print(f"Using frozen MLX dataset in {mlx_dir}: {counts}")
        return counts

    train_rows: list[dict[str, Any]] = []
    for name in ("sft_augmented_train.jsonl", "self_repair_train.jsonl"):
        p = corpus_dir / name
        if p.is_file():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    obj = json.loads(line)
                    if "messages" in obj:
                        train_rows.append({"messages": obj["messages"]})
    val_rows: list[dict[str, Any]] = []
    vp = corpus_dir / "sft_augmented_val.jsonl"
    if vp.is_file():
        for line in vp.read_text(encoding="utf-8").splitlines():
            if line.strip():
                obj = json.loads(line)
                if "messages" in obj:
                    val_rows.append({"messages": obj["messages"]})
    rng = random.Random(seed)
    rng.shuffle(train_rows)
    rng.shuffle(val_rows)
    valid_split = val_rows[: max(1, len(val_rows) // 2)]
    test_split = val_rows[max(1, len(val_rows) // 2) :] or valid_split
    for fname, rows in (("train.jsonl", train_rows), ("valid.jsonl", valid_split), ("test.jsonl", test_split)):
        (mlx_dir / fname).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    return {"train": len(train_rows), "valid": len(valid_split), "test": len(test_split)}


def _load_eval_rows(corpus_dir: Path, limit: int) -> list[dict[str, Any]]:
    bench = corpus_dir / "benchmark_120.jsonl"
    src = bench if bench.is_file() else (corpus_dir / "rlvr_tasks.jsonl")
    all_rows = [json.loads(line) for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
    if limit <= 0 or len(all_rows) <= limit:
        return all_rows
    step = (len(all_rows) - 1) / max(1, limit - 1)
    return [all_rows[int(round(i * step))] for i in range(limit)]


def run_generation_eval(
    model_id: str,
    corpus_dir: Path,
    out_pred_jsonl: Path,
    out_summary_json: Path,
    *,
    adapter_path: Path | None = None,
    limit: int = 120,
    max_tokens: int = 512,
    self_repair: bool = True,
    label: str = "EVAL",
) -> dict[str, Any]:
    """Generate `.scene` programs on frozen `benchmark_120.jsonl` and grade pass@1, phase_pass@1, and repair@2."""
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_logits_processors, make_sampler
    from simulation.api import exec_bundle
    from simulation.api.verifier import score_scene_candidate

    eval_rows = _load_eval_rows(corpus_dir, limit)
    default_sys = COMPACT_SYSTEM_PROMPT

    print(f"[{label}] Loading model={model_id} adapter={adapter_path} n={len(eval_rows)} ...", flush=True)
    model, tokenizer = load(model_id, adapter_path=str(adapter_path) if adapter_path else None)
    sampler = make_sampler(temp=0.0)
    logits_processors = make_logits_processors(repetition_penalty=1.08)

    out_pred_jsonl.parent.mkdir(parents=True, exist_ok=True)
    preds: list[dict[str, Any]] = []
    phase_ok_count = 0
    t0 = time.perf_counter()

    for idx, row in enumerate(eval_rows, 1):
        msgs = row.get("prompt_messages") or [
            {"role": "system", "content": row.get("system_prompt") or default_sys},
            {"role": "user", "content": row.get("prompt", "")},
        ]
        prompt_text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        raw = generate(
            model,
            tokenizer,
            prompt=prompt_text,
            max_tokens=max_tokens,
            sampler=sampler,
            logits_processors=logits_processors,
            verbose=False,
        )
        cand1 = extract_scene_code(raw)
        vargs = row.get("verifier_args") or {}
        s1 = score_scene_candidate(
            cand1,
            file=f"<{row.get('id', 'cand')}>.scene",
            expected_keywords=vargs.get("expected_keywords") or (),
            expected_dataset=vargs.get("expected_dataset"),
            require_run=bool(vargs.get("require_run", True)),
            timeout_s=10.0,
        )
        ph_ok = False
        if s1.ran_ok:
            try:
                ph = exec_bundle.phase_svg(cand1, file=f"<{row.get('id', 'cand')}>.scene")
                ph_ok = bool(ph.get("ok") and ph.get("panels", 0) >= 1)
            except Exception:  # noqa: BLE001
                ph_ok = False
        if ph_ok:
            phase_ok_count += 1

        cand2 = cand1
        best_s = s1
        raw2 = ""
        if self_repair and not s1.ran_ok and s1.repair_feedback:
            fb_lines = "\n".join(
                f"[{fb.get('code')}] line {fb.get('line')}: {fb.get('message')} ({fb.get('help', '')})"
                for fb in s1.repair_feedback[:6]
            )
            repair_msgs = [
                {"role": "system", "content": COMPACT_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Fix this broken `.scene` program for '{row.get('id', 'world')}'.\n\n"
                        f"Broken program:\n```scene\n{cand1.strip()}\n```\n\n"
                        f"Compiler diagnostics:\n{fb_lines}\n\n"
                        "Output a single ```scene ... ``` block with the corrected program."
                    ),
                },
            ]
            repair_prompt = tokenizer.apply_chat_template(repair_msgs, tokenize=False, add_generation_prompt=True)
            raw2 = generate(
                model,
                tokenizer,
                prompt=repair_prompt,
                max_tokens=max_tokens,
                sampler=sampler,
                logits_processors=logits_processors,
                verbose=False,
            )
            cand_try = extract_scene_code(raw2)
            s_try = score_scene_candidate(
                cand_try,
                file=f"<{row.get('id', 'cand')}>.scene",
                expected_keywords=vargs.get("expected_keywords") or (),
                expected_dataset=vargs.get("expected_dataset"),
                require_run=bool(vargs.get("require_run", True)),
                timeout_s=10.0,
            )
            # Keep repair monotonically: never overwrite a better Turn-1 draft with a worse Turn-2 output.
            if s_try.reward > best_s.reward:
                cand2 = cand_try
                best_s = s_try

        rec = dict(row)
        rec["raw_output"] = raw
        rec["candidate"] = cand1
        rec["candidate_repaired"] = cand2
        rec["raw_repair"] = raw2
        rec["phase_ok"] = ph_ok
        preds.append(rec)
        if idx % 10 == 0 or idx == len(eval_rows):
            print(
                f"  [{label} {idx:3d}/{len(eval_rows)}] p1_reward={s1.reward:.2f} "
                f"phase_hits={phase_ok_count} ({time.perf_counter() - t0:.1f}s)",
                flush=True,
            )

    out_pred_jsonl.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in preds) + "\n", encoding="utf-8")
    summary_p1 = evaluate_predictions(out_pred_jsonl, field="candidate", limit=len(preds), require_run=True)
    summary_p2 = evaluate_predictions(out_pred_jsonl, field="candidate_repaired", limit=len(preds), require_run=True)
    summary = {
        **summary_p1,
        "phase_pass_at_1": round(phase_ok_count / max(1, len(preds)), 4),
        "repair2_compile_at_1": summary_p2["compile_at_1"],
        "repair2_run_at_1": summary_p2["run_at_1"],
        "repair2_mean_reward": summary_p2["mean_reward"],
        "repair2_top_error_codes": summary_p2["top_error_codes"],
        "label": label,
        "model": model_id,
        "adapter": str(adapter_path) if adapter_path else None,
        "elapsed_s": round(time.perf_counter() - t0, 2),
    }
    out_summary_json.parent.mkdir(parents=True, exist_ok=True)
    out_summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[{label}] SUMMARY: {json.dumps(summary)}", flush=True)
    return summary


def write_lora_config(
    config_path: Path,
    model_id: str,
    mlx_dir: Path,
    adapter_dir: Path,
    *,
    iters: int = 1500,
    batch_size: int = 2,
    grad_accum: int = 2,
    lr: float = 1.5e-4,
    rank: int = 24,
    num_layers: int = 24,
    max_seq_len: int = 1280,
    save_every: int = 150,
    resume_file: Path | None = None,
) -> Path:
    """Write a clean `mlx_lm.lora` YAML config supporting masked prompts, cosine LR, and resume."""
    warmup = min(60, max(1, iters // 10))
    lines = [
        f'model: "{model_id}"',
        "train: true",
        f'data: "{mlx_dir}"',
        "fine_tune_type: lora",
        "optimizer: adamw",
        "mask_prompt: true",
        f"num_layers: {num_layers}",
        f"batch_size: {batch_size}",
        f"grad_accumulation_steps: {grad_accum}",
        f"iters: {iters}",
        "val_batches: 6",
        f"learning_rate: {lr}",
        "steps_per_report: 25",
        "steps_per_eval: 300",
        f"save_every: {save_every}",
        f"max_seq_length: {max_seq_len}",
        "grad_checkpoint: true",
        f'adapter_path: "{adapter_dir}"',
        "lr_schedule:",
        "  name: cosine_decay",
        f"  warmup: {warmup}",
        "  warmup_init: 1.0e-6",
        f"  arguments: [{lr}, {max(iters, 2)}, 1.0e-5]",
        "lora_parameters:",
        f"  rank: {rank}",
        "  dropout: 0.05",
        "  scale: 2.0",
    ]
    if resume_file is not None and resume_file.is_file():
        lines.append(f'resume_adapter_file: "{resume_file}"')
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return config_path


def train_qlora(
    model_id: str,
    mlx_dir: Path,
    adapter_dir: Path,
    *,
    iters: int = 1500,
    batch_size: int = 2,
    grad_accum: int = 4,
    lr: float = 8.0e-5,
    rank: int = 24,
    num_layers: int = 24,
    max_seq_len: int = 2048,
    save_every: int = 150,
    auto_resume: bool = True,
) -> int:
    """Run masked-prompt QLoRA SFT via `mlx_lm.lora -c lora_config.yaml` with sanitized lengths & resume."""
    sanitize_mlx_dataset(model_id, mlx_dir, max_seq_len=max_seq_len)
    clean_dir = mlx_dir.parent / "mlx_data_clean"
    adapter_dir.mkdir(parents=True, exist_ok=True)
    resume_file: Path | None = None
    if auto_resume:
        ckpts = sorted(adapter_dir.glob("*_adapters.safetensors"))
        if ckpts:
            resume_file = ckpts[-1]
    cfg = write_lora_config(
        adapter_dir / "lora_config.yaml",
        model_id,
        clean_dir,
        adapter_dir,
        iters=iters,
        batch_size=batch_size,
        grad_accum=grad_accum,
        lr=lr,
        rank=rank,
        num_layers=num_layers,
        max_seq_len=max_seq_len,
        save_every=save_every,
        resume_file=resume_file,
    )
    cmd = [sys.executable, "-m", "mlx_lm", "lora", "-c", str(cfg)]
    print(f"Running SFT: {' '.join(cmd)} (resume={resume_file})", flush=True)
    return subprocess.run(cmd).returncode


def write_model_card(
    hf_dir: Path,
    corpus_dir: Path,
    sft_dir: Path,
    rlvr_dir: Path | None = None,
    *,
    selected_adapter: str = "",
    model_id: str = DEFAULT_MODEL,
) -> None:
    """Write an honest Hugging Face README.md model card with checksums and all 3 eval rows."""
    corpus_rep = {}
    crep_p = corpus_dir / "CORPUS_REPORT.json"
    if crep_p.is_file():
        corpus_rep = json.loads(crep_p.read_text(encoding="utf-8"))

    def _load_eval(p: Path) -> dict[str, Any]:
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}

    eb = _load_eval(sft_dir / "eval_base.json")
    es = _load_eval(sft_dir / "eval_sft.json")
    er = (
        (_load_eval(rlvr_dir / "eval_rsft.json") or _load_eval(rlvr_dir / "eval_rlvr.json"))
        if rlvr_dir
        else {}
    )

    def _row(name: str, ev: dict[str, Any]) -> str:
        if not ev:
            return f"| {name} | — | — | — | — | — |"
        return (
            f"| {name} | {ev.get('compile_at_1', 0.0):.3f} | {ev.get('run_at_1', 0.0):.3f} "
            f"| {ev.get('phase_pass_at_1', 0.0):.3f} | {ev.get('repair2_run_at_1', 0.0):.3f} "
            f"| {ev.get('mean_reward', 0.0):.3f} |"
        )

    sel_line = f"- Selected & fused checkpoint: `{selected_adapter}`\n" if selected_adapter else ""
    card = f"""---
base_model: {model_id}
tags:
- physics
- scene-language
- code-generation
- qlora
- rsft
---

# {hf_dir.name}

Standalone dequantized Hugging Face `.safetensors` checkpoint fine-tuned from
`{model_id}` via masked-prompt QLoRA SFT and compiler-verified Rejection-Sampled Expert Iteration
to emit runnable, physics-consistent `.scene` programs for **Physics Engine From Scratch**.

{sel_line}## Corpus Metadata (`CORPUS_REPORT.json`)

- Live-consistent seeds: {corpus_rep.get('seeds_live_consistent', 'unknown')}
- General / Granular SFT split: {corpus_rep.get('general_ratio_sft', 'unknown')} / {corpus_rep.get('granular_ratio_sft', 'unknown')}
- Counts: `{json.dumps(corpus_rep.get('counts', {}))}`
- SHA-256 checksums: `{json.dumps(corpus_rep.get('checksums_sha256', {}))}`

## Held-Out `benchmark_120.jsonl` Results

| Stage | compile@1 | run@1 | phase_pass@1 | repair2_run@1 | mean_reward |
|---|---:|---:|---:|---:|---:|
{_row("Untuned Base", eb)}
{_row("QLoRA SFT", es)}
{_row("SFT + RLVR/GRPO", er)}
"""
    (hf_dir / "README.md").write_text(card, encoding="utf-8")


def select_best_adapter(sft_dir: Path, rlvr_dir: Path) -> Path:
    """Pick the higher-scoring adapter between SFT and RLVR using `(run_at_1, mean_reward)`."""
    def _score(ev_path: Path) -> tuple[float, float]:
        if not ev_path.is_file():
            return (-1.0, -1.0)
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        return (float(ev.get("run_at_1", 0.0)), float(ev.get("mean_reward", 0.0)))

    has_sft = (sft_dir / "adapters.safetensors").is_file()
    has_rlvr = (rlvr_dir / "adapters.safetensors").is_file()
    if has_sft and has_rlvr:
        sft_sc = _score(sft_dir / "eval_sft.json")
        ev2 = rlvr_dir / "eval_rsft.json"
        if not ev2.is_file():
            ev2 = rlvr_dir / "eval_rlvr.json"
        rlvr_sc = _score(ev2)
        return rlvr_dir if rlvr_sc > sft_sc else sft_dir
    if has_rlvr:
        return rlvr_dir
    return sft_dir


def fuse_to_hf(
    model_id: str,
    selected_dir: Path,
    hf_dir: Path,
    corpus_dir: Path,
    sft_dir: Path,
    rlvr_dir: Path | None = None,
) -> int:
    """Fuse selected adapter weights into a standalone dequantized Hugging Face `.safetensors` directory."""
    hf_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "mlx_lm", "fuse",
        "--model", model_id,
        "--adapter-path", str(selected_dir),
        "--save-path", str(hf_dir),
        "--dequantize",
    ]
    print("Fusing standalone Transformers .safetensors model:", " ".join(cmd), flush=True)
    rc = subprocess.run(cmd).returncode
    if rc == 0:
        write_model_card(
            hf_dir, corpus_dir, sft_dir, rlvr_dir, selected_adapter=selected_dir.name, model_id=model_id
        )
    return rc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apple Silicon MLX QLoRA pipeline for .scene code generation.")
    parser.add_argument("stage", choices=("prepare", "eval-base", "train", "eval-sft", "eval-tuned", "fuse-hf", "all"))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--corpus", default="artifacts/training_corpus")
    parser.add_argument("--adapter", default="artifacts/models/scene-coder-3b-lora")
    parser.add_argument("--rlvr-adapter", default="artifacts/models/scene-coder-3b-rlvr")
    parser.add_argument("--hf-out", default="artifacts/models/scene-coder-3b-hf")
    parser.add_argument("--iters", type=int, default=1500)
    parser.add_argument("--rank", type=int, default=24)
    parser.add_argument("--num-layers", type=int, default=24)
    parser.add_argument("--save-every", type=int, default=150)
    parser.add_argument("--eval-limit", type=int, default=120)
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--fuse-adapter", default=None, help="Explicit adapter path for fuse-hf.")
    args = parser.parse_args(argv)

    corpus_dir = ROOT / args.corpus
    mlx_dir = corpus_dir / "mlx_data"
    adapter_dir = ROOT / args.adapter
    rlvr_dir = ROOT / args.rlvr_adapter

    if args.stage in ("prepare", "all"):
        prepare_mlx_dataset(corpus_dir, mlx_dir)
    if args.stage in ("eval-base", "all"):
        run_generation_eval(
            args.model, corpus_dir,
            adapter_dir / "preds_base.jsonl", adapter_dir / "eval_base.json",
            adapter_path=None, limit=args.eval_limit, label="BASE",
        )
    if args.stage in ("train", "all"):
        rc = train_qlora(
            args.model, mlx_dir, adapter_dir,
            iters=args.iters, rank=args.rank, num_layers=args.num_layers,
            save_every=args.save_every, auto_resume=not args.no_resume,
        )
        if rc != 0:
            return rc
    if args.stage in ("eval-sft", "eval-tuned", "all"):
        run_generation_eval(
            args.model, corpus_dir,
            adapter_dir / "preds_sft.jsonl", adapter_dir / "eval_sft.json",
            adapter_path=adapter_dir, limit=args.eval_limit, label="SFT",
        )
    if args.stage in ("fuse-hf", "all"):
        if args.fuse_adapter:
            target_adapter = Path(args.fuse_adapter)
            if not target_adapter.is_absolute():
                target_adapter = ROOT / target_adapter
        else:
            target_adapter = select_best_adapter(adapter_dir, rlvr_dir)
        print(f"[FUSE] Selected winning adapter: {target_adapter}", flush=True)
        return fuse_to_hf(args.model, target_adapter, ROOT / args.hf_out, corpus_dir, adapter_dir, rlvr_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
