"""MLX QLoRA RSFT v4 refinement + fusion driver for `scene-coder-7b-v3-hf` -> `v4-hf`.

Runs inside `/Users/brokencryptex/Desktop/physics-engine/.venv-mlx/bin/python` on Apple Silicon
M1 Pro (32 GiB unified memory) using `grad_checkpoint=true`, `batch_size=1`, `grad_accum=4`,
`max_seq_length=2048`. Mixes live-verified Corpus v4 rows (`artifacts/training_corpus_v4/mlx_data/`)
with replay rows from `artifacts/training_corpus/mlx_data_clean/train.jsonl` to preserve general
and tiered competence while adding multi-entity, 3D continuum, and fault-repair mastery.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]


def prepare_mixed_dataset(
    corpus_v4_dir: Path,
    replay_dir: Path,
    out_dir: Path,
    *,
    replay_ratio: int = 2,
    upsample_v4: int = 1,
    seed: int = 2027,
) -> dict[str, int]:
    rng = random.Random(seed)
    v4_train = [json.loads(l) for l in (corpus_v4_dir / "train.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    v4_valid = [json.loads(l) for l in (corpus_v4_dir / "valid.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    replay_p = replay_dir / "train.jsonl"
    replay_all = [json.loads(l) for l in replay_p.read_text(encoding="utf-8").splitlines() if l.strip()] if replay_p.is_file() else []
    rng.shuffle(replay_all)
    n_replay = min(len(replay_all), max(120, len(v4_train) * replay_ratio))
    mixed_train = v4_train * max(1, upsample_v4) + replay_all[:n_replay]
    rng.shuffle(mixed_train)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "train.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in mixed_train) + "\n", encoding="utf-8")
    (out_dir / "valid.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in v4_valid) + "\n", encoding="utf-8")
    return {"v4_train": len(v4_train), "replay_train": n_replay, "mixed_train": len(mixed_train), "valid": len(v4_valid)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Train and fuse scene-coder-7b-rsft-v4 in MLX.")
    parser.add_argument("--base-model", default=str(ROOT / "artifacts" / "models" / "scene-coder-7b-v3-hf"))
    parser.add_argument("--corpus-v4", default=str(ROOT / "artifacts" / "training_corpus_v4" / "mlx_data"))
    parser.add_argument("--replay", default=str(ROOT / "artifacts" / "training_corpus" / "mlx_data_clean"))
    parser.add_argument("--adapter-out", default=str(ROOT / "artifacts" / "models" / "scene-coder-7b-rsft-v4"))
    parser.add_argument("--fused-out", default=str(ROOT / "artifacts" / "models" / "scene-coder-7b-v4-hf"))
    parser.add_argument("--iters", type=int, default=160)
    parser.add_argument("--lr", type=float, default=1.5e-5)
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--num-layers", type=int, default=16)
    parser.add_argument("--max-seq-len", type=int, default=2048)
    args = parser.parse_args(argv)

    adapter_dir = Path(args.adapter_out)
    fused_dir = Path(args.fused_out)
    mixed_dir = Path(args.corpus_v4).parent / "mlx_data_mixed"
    adapter_dir.mkdir(parents=True, exist_ok=True)
    counts = prepare_mixed_dataset(Path(args.corpus_v4), Path(args.replay), mixed_dir)
    print(f"[rsft-v4] dataset={counts}", flush=True)

    cfg_path = adapter_dir / "lora_config.yaml"
    cfg_text = "\n".join([
        f"model: {json.dumps(args.base_model)}",
        "train: true",
        "fine_tune_type: lora",
        f"data: {json.dumps(str(mixed_dir))}",
        "seed: 2027",
        f"num_layers: {args.num_layers}",
        "batch_size: 1",
        f"iters: {args.iters}",
        "val_batches: 16",
        f"learning_rate: {args.lr}",
        "steps_per_report: 10",
        "steps_per_eval: 40",
        f"save_every: {max(40, args.iters // 2)}",
        f"adapter_path: {json.dumps(str(adapter_dir))}",
        f"max_seq_length: {args.max_seq_len}",
        "grad_checkpoint: true",
        "grad_accumulation_steps: 4",
        "mask_prompt: true",
        "lora_parameters:",
        f"  rank: {args.rank}",
        "  dropout: 0.05",
        f"  scale: {float(args.rank)}",
        "lr_schedule:",
        "  name: cosine_decay",
        f"  arguments: [{args.lr}, {args.iters}, {args.lr * 0.1:.2e}]",
        "  warmup: 16",
        "",
    ])
    cfg_path.write_text(cfg_text, encoding="utf-8")

    t0 = time.perf_counter()
    rc = subprocess.run([sys.executable, "-m", "mlx_lm", "lora", "-c", str(cfg_path)]).returncode
    train_s = time.perf_counter() - t0
    if rc != 0:
        print(f"[rsft-v4] training failed rc={rc}", file=sys.stderr)
        return rc
    print(f"[rsft-v4] training finished in {train_s:.1f}s; fusing to {fused_dir} ...", flush=True)

    fuse_rc = subprocess.run([
        sys.executable, "-m", "mlx_lm", "fuse",
        "--model", args.base_model,
        "--adapter-path", str(adapter_dir),
        "--save-path", str(fused_dir),
    ]).returncode
    if fuse_rc != 0:
        print(f"[rsft-v4] fuse failed rc={fuse_rc}", file=sys.stderr)
        return fuse_rc

    meta = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "base_model": args.base_model,
        "adapter_out": str(adapter_dir),
        "fused_out": str(fused_dir),
        "dataset_counts": counts,
        "iters": args.iters,
        "lr": args.lr,
        "rank": args.rank,
        "num_layers": args.num_layers,
        "train_wall_s": round(train_s, 1),
    }
    (adapter_dir / "train_summary.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
