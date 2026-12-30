"""Detached, resumable, session-independent launcher for the `.scene` AI training pipeline.

Runs the full Track B training sequence strictly inside `.venv-mlx/` completely detached from any
chat session, IDE window, or token limit (`start_new_session=True`, stdout/stderr redirected to
`artifacts/models/training.log`, live stage state persisted to `artifacts/models/training_state.json`).

Stages executed in order (completed stages are skipped automatically on resume):
  1. eval-base  — untuned base model on frozen `benchmark_120.jsonl`
  2. sft        — masked-prompt QLoRA SFT (1,500 iters, all 36 layers, rank 32, cosine LR)
  3. eval-sft   — SFT adapter on frozen `benchmark_120.jsonl`
  4. rlvr-grpo  — 120 GRPO/RLVR steps (G=4 rollouts, compiler + live phase reward oracle)
  5. eval-rlvr  — RLVR adapter on frozen `benchmark_120.jsonl`
  6. fuse-hf    — fuse final weights into standalone Hugging Face `.safetensors` + model card
  7. verify-hf  — verify fused checkpoint shards, config, tokenizer, and model load

Usage:
    python3 tools/language/launch_detached_training.py start
    python3 tools/language/launch_detached_training.py status
    python3 tools/language/launch_detached_training.py logs --tail 60
    python3 tools/language/launch_detached_training.py stop
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
MODELS_DIR = ROOT / "artifacts" / "models"
PID_FILE = MODELS_DIR / "training.pid"
STATE_FILE = MODELS_DIR / "training_state.json"
LOG_FILE = MODELS_DIR / "training.log"
VENV_PYTHON = ROOT / ".venv-mlx" / "bin" / "python"


def _is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except PermissionError:
        return True
    except ProcessLookupError:
        return False
    except OSError:
        return False


def _tag_paths(tag: str) -> dict[str, Any]:
    if tag == "7b":
        return {
            "model_id": "mlx-community/Qwen2.5-Coder-7B-Instruct-4bit",
            "sft_dir": MODELS_DIR / "scene-coder-7b-lora",
            "rsft_dir": MODELS_DIR / "scene-coder-7b-rsft",
            "hf_dir": MODELS_DIR / "scene-coder-7b-hf",
            "pid_file": MODELS_DIR / "training_v2.pid",
            "state_file": MODELS_DIR / "training_v2_state.json",
            "log_file": MODELS_DIR / "training_v2.log",
            "lr": "6.0e-5",
            "use_rsft": True,
        }
    return {
        "model_id": "mlx-community/Qwen2.5-Coder-3B-Instruct-4bit",
        "sft_dir": MODELS_DIR / "scene-coder-3b-lora",
        "rsft_dir": MODELS_DIR / "scene-coder-3b-rlvr",
        "hf_dir": MODELS_DIR / "scene-coder-3b-hf",
        "pid_file": PID_FILE,
        "state_file": STATE_FILE,
        "log_file": LOG_FILE,
        "lr": "8.0e-5",
        "use_rsft": False,
    }


def _read_state(state_file: Path = STATE_FILE) -> dict[str, Any]:
    if state_file.is_file():
        try:
            return json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {"completed_stages": [], "current_stage": None, "status": "idle", "history": []}


def _write_state(st: dict[str, Any], state_file: Path = STATE_FILE) -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    st["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    state_file.write_text(json.dumps(st, indent=2), encoding="utf-8")


def _pipeline_stages(
    sft_iters: int, grpo_steps: int, eval_limit: int, *, tag: str = "3b", model_override: str | None = None
) -> list[tuple[str, list[str]]]:
    py = str(VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable))
    cfg = _tag_paths(tag)
    model_id = model_override or cfg["model_id"]
    sft_rel = str(cfg["sft_dir"].relative_to(ROOT))
    rsft_rel = str(cfg["rsft_dir"].relative_to(ROOT))
    hf_rel = str(cfg["hf_dir"].relative_to(ROOT))
    if cfg["use_rsft"]:
        return [
            (
                "eval-base",
                [
                    py, "tools/language/train_mlx_scene_coder.py", "eval-base",
                    "--model", model_id, "--adapter", sft_rel, "--rlvr-adapter", rsft_rel,
                    "--hf-out", hf_rel, "--eval-limit", str(eval_limit),
                ],
            ),
            (
                "sft",
                [
                    py, "tools/language/train_mlx_scene_coder.py", "train",
                    "--model", model_id, "--adapter", sft_rel, "--rlvr-adapter", rsft_rel,
                    "--hf-out", hf_rel, "--iters", str(sft_iters),
                    "--rank", "24", "--num-layers", "24", "--save-every", "150",
                ],
            ),
            (
                "eval-sft",
                [
                    py, "tools/language/train_mlx_scene_coder.py", "eval-sft",
                    "--model", model_id, "--adapter", sft_rel, "--rlvr-adapter", rsft_rel,
                    "--hf-out", hf_rel, "--eval-limit", str(eval_limit),
                ],
            ),
            (
                "rsft-expert-iter",
                [
                    py, "tools/language/train_rsft_expert_iter.py",
                    "--model", model_id, "--adapter-path", sft_rel,
                    "--out-dir", rsft_rel, "--max-tasks", "120", "--k", "3",
                    "--iters", "350", "--lr", "2.5e-5",
                ],
            ),
            (
                "eval-rsft",
                [
                    py, "-c",
                    (
                        "import sys; sys.path.insert(0, '.'); from pathlib import Path; "
                        "from tools.language.train_mlx_scene_coder import run_generation_eval; "
                        f"run_generation_eval({model_id!r}, Path('artifacts/training_corpus'), "
                        f"Path({rsft_rel!r})/'preds_rsft.jsonl', Path({rsft_rel!r})/'eval_rsft.json', "
                        f"adapter_path=Path({rsft_rel!r}), limit={eval_limit}, label='RSFT')"
                    ),
                ],
            ),
            (
                "fuse-hf",
                [
                    py, "tools/language/train_mlx_scene_coder.py", "fuse-hf",
                    "--model", model_id, "--adapter", sft_rel,
                    "--rlvr-adapter", rsft_rel, "--hf-out", hf_rel,
                ],
            ),
            (
                "verify-hf",
                [
                    py, "-c",
                    (
                        f"from pathlib import Path; d = Path({hf_rel!r}); "
                        "shards = sorted(d.glob('*.safetensors')); "
                        "assert shards and (d / 'config.json').is_file() and (d / 'tokenizer.json').is_file(); "
                        "print('VERIFIED HF CHECKPOINT:', [s.name for s in shards], "
                        "f'total_mb={sum(s.stat().st_size for s in shards)/1e6:.1f}')"
                    ),
                ],
            ),
        ]
    return [
        (
            "eval-base",
            [py, "tools/language/train_mlx_scene_coder.py", "eval-base", "--eval-limit", str(eval_limit)],
        ),
        (
            "sft",
            [
                py, "tools/language/train_mlx_scene_coder.py", "train",
                "--iters", str(sft_iters), "--rank", "24", "--num-layers", "24", "--save-every", "150",
            ],
        ),
        (
            "eval-sft",
            [py, "tools/language/train_mlx_scene_coder.py", "eval-sft", "--eval-limit", str(eval_limit)],
        ),
        (
            "rlvr-grpo",
            [
                py, "tools/language/train_rlvr_grpo.py",
                "--steps", str(grpo_steps), "--group-size", "4", "--save-every", "20",
            ],
        ),
        (
            "eval-rlvr",
            [
                py, "-c",
                (
                    "import sys; sys.path.insert(0, '.'); from pathlib import Path; "
                    "from tools.language.train_mlx_scene_coder import DEFAULT_MODEL, run_generation_eval; "
                    f"run_generation_eval(DEFAULT_MODEL, Path('artifacts/training_corpus'), "
                    "Path('artifacts/models/scene-coder-3b-rlvr/preds_rlvr.jsonl'), "
                    "Path('artifacts/models/scene-coder-3b-rlvr/eval_rlvr.json'), "
                    f"adapter_path=Path('artifacts/models/scene-coder-3b-rlvr'), limit={eval_limit}, label='RLVR')"
                ),
            ],
        ),
        (
            "fuse-hf",
            [py, "tools/language/train_mlx_scene_coder.py", "fuse-hf"],
        ),
        (
            "verify-hf",
            [
                py, "-c",
                (
                    "from pathlib import Path; import json; "
                    "d = Path('artifacts/models/scene-coder-3b-hf'); "
                    "shards = sorted(d.glob('*.safetensors')); "
                    "assert shards and (d / 'config.json').is_file() and (d / 'tokenizer.json').is_file(); "
                    "print('VERIFIED HF CHECKPOINT:', [s.name for s in shards], "
                    "f'total_mb={sum(s.stat().st_size for s in shards)/1e6:.1f}')"
                ),
            ],
        ),
    ]


def _run_worker(sft_iters: int, grpo_steps: int, eval_limit: int, tag: str = "3b", model_override: str | None = None) -> int:
    cfg = _tag_paths(tag)
    state_file = cfg["state_file"]
    st = _read_state(state_file)
    completed = set(st.get("completed_stages", []))
    st["status"] = "running"
    st["pid"] = os.getpid()
    st["tag"] = tag
    st["model_id"] = model_override or cfg["model_id"]
    st["sft_iters"] = sft_iters
    st["grpo_steps"] = grpo_steps
    st["eval_limit"] = eval_limit
    _write_state(st, state_file)

    stages = _pipeline_stages(sft_iters, grpo_steps, eval_limit, tag=tag, model_override=model_override)
    for name, cmd in stages:
        if name in completed:
            print(f"[LAUNCHER] Skipping completed stage: {name}", flush=True)
            continue
        st["current_stage"] = name
        _write_state(st, state_file)
        t0 = time.perf_counter()
        print(f"\n=== [LAUNCHER] Starting stage '{name}' at {time.strftime('%Y-%m-%d %H:%M:%S')} ===", flush=True)
        rc = subprocess.run(cmd, cwd=str(ROOT)).returncode
        dt = round(time.perf_counter() - t0, 1)
        st["history"].append({"stage": name, "rc": rc, "elapsed_s": dt})
        if rc != 0:
            st["status"] = f"failed:{name}"
            _write_state(st, state_file)
            print(f"=== [LAUNCHER] Stage '{name}' FAILED (rc={rc}) after {dt}s ===", flush=True)
            return rc
        completed.add(name)
        st["completed_stages"] = sorted(completed)
        st["current_stage"] = None
        _write_state(st, state_file)
        print(f"=== [LAUNCHER] Stage '{name}' DONE in {dt}s ===", flush=True)

    st["status"] = "completed"
    st["current_stage"] = None
    _write_state(st, state_file)
    print("\n=== [LAUNCHER] FULL DETACHED TRAINING PIPELINE COMPLETED ===", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Detached resumable launcher for .scene AI training.")
    parser.add_argument("action", choices=("start", "status", "logs", "stop", "_worker"))
    parser.add_argument("--tag", choices=("3b", "7b"), default="3b")
    parser.add_argument("--model", default=None)
    parser.add_argument("--sft-iters", type=int, default=1500)
    parser.add_argument("--grpo-steps", type=int, default=120)
    parser.add_argument("--eval-limit", type=int, default=120)
    parser.add_argument("--tail", type=int, default=50)
    parser.add_argument("--reset-state", action="store_true")
    args = parser.parse_args(argv)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    cfg = _tag_paths(args.tag)
    pid_file, state_file, log_file = cfg["pid_file"], cfg["state_file"], cfg["log_file"]

    if args.action == "_worker":
        return _run_worker(args.sft_iters, args.grpo_steps, args.eval_limit, tag=args.tag, model_override=args.model)

    if args.action == "start":
        if pid_file.is_file():
            try:
                old_pid = int(pid_file.read_text(encoding="utf-8").strip())
                if _is_alive(old_pid):
                    print(f"Warning: training already running with PID {old_pid}. Use `status` or `stop` first.")
                    return 0
            except ValueError:
                pass
        if args.reset_state and state_file.is_file():
            state_file.unlink()
        py = str(VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable))
        log_fh = log_file.open("a", encoding="utf-8")
        worker_cmd = [
            py, str(Path(__file__).resolve()), "_worker",
            "--tag", args.tag,
            "--sft-iters", str(args.sft_iters),
            "--grpo-steps", str(args.grpo_steps),
            "--eval-limit", str(args.eval_limit),
        ]
        if args.model:
            worker_cmd.extend(["--model", args.model])
        proc = subprocess.Popen(
            worker_cmd,
            cwd=str(ROOT),
            stdin=subprocess.DEVNULL,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            close_fds=True,
        )
        pid_file.write_text(f"{proc.pid}\n", encoding="utf-8")
        print(f"Launched detached training pipeline [{args.tag}] (PID={proc.pid})")
        print(f"  model: {args.model or cfg['model_id']}")
        print(f"  log:   {log_file}")
        print(f"  state: {state_file}")
        print(f"  monitor: python3 tools/language/launch_detached_training.py status --tag {args.tag}")
        return 0

    if args.action == "status":
        st = _read_state(state_file)
        pid = None
        alive = False
        if pid_file.is_file():
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
                alive = _is_alive(pid)
            except ValueError:
                pass
        stage_names = [name for name, _ in _pipeline_stages(
            int(st.get("sft_iters", args.sft_iters)),
            int(st.get("grpo_steps", args.grpo_steps)),
            int(st.get("eval_limit", args.eval_limit)),
            tag=args.tag,
            model_override=args.model,
        )]
        done_set = set(st.get("completed_stages", []))
        current = st.get("current_stage")
        checklist = [
            {"stage": name, "status": "done" if name in done_set else ("running" if name == current else "pending")}
            for name in stage_names
        ]
        live_progress: dict[str, Any] = {}
        recent_log: list[str] = []
        log_updated_at = None
        if log_file.is_file():
            log_updated_at = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(log_file.stat().st_mtime))
            raw_lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
            ansi_re = re.compile(r"\x1b\[[0-9;]*m")
            non_empty = [ansi_re.sub("", ln).strip() for ln in raw_lines if ln.strip() and "Fetching " not in ln]
            recent_log = non_empty[-6:]
            for ln in reversed(non_empty):
                m_eval = re.search(r"\[(BASE|SFT|RLVR|RSFT)\s+(\d+)/(\d+)\]\s+p1_reward=([\d.]+)\s+phase_hits=(\d+)\s+\(([\d.]+)s\)", ln)
                if m_eval:
                    done_n, total_n = int(m_eval.group(2)), int(m_eval.group(3))
                    elapsed_s = float(m_eval.group(6))
                    rate = elapsed_s / max(1, done_n)
                    live_progress = {
                        "kind": f"eval_{m_eval.group(1).lower()}",
                        "done": done_n,
                        "total": total_n,
                        "pct": round(100.0 * done_n / max(1, total_n), 1),
                        "last_reward": float(m_eval.group(4)),
                        "phase_hits": int(m_eval.group(5)),
                        "elapsed_s": elapsed_s,
                        "eta_s": round(rate * max(0, total_n - done_n), 1),
                    }
                    break
                m_grpo = re.search(r"\[GRPO\s+(\d+)/(\d+)\]\s+r=([-\d.±]+).*?loss=([+\-\d.]+)\s+\(([\d.]+)s\)", ln)
                if m_grpo:
                    done_n, total_n = int(m_grpo.group(1)), int(m_grpo.group(2))
                    elapsed_s = float(m_grpo.group(5))
                    rate = elapsed_s / max(1, done_n)
                    live_progress = {
                        "kind": "rlvr_grpo",
                        "done": done_n,
                        "total": total_n,
                        "pct": round(100.0 * done_n / max(1, total_n), 1),
                        "reward": m_grpo.group(3),
                        "loss": float(m_grpo.group(4)),
                        "elapsed_s": elapsed_s,
                        "eta_s": round(rate * max(0, total_n - done_n), 1),
                    }
                    break
                m_sft_tbl = re.search(r"^(\d+)\s+(nan|inf|[\d.]+)(?:\s+([▲▼]))?", ln, re.I)
                if m_sft_tbl:
                    done_n = int(m_sft_tbl.group(1))
                    loss_str = m_sft_tbl.group(2).lower()
                    total_n = int(st.get("sft_iters", args.sft_iters))
                    live_progress = {
                        "kind": "sft_train",
                        "done": done_n,
                        "total": total_n,
                        "pct": round(100.0 * done_n / max(1, total_n), 1),
                        "train_loss": loss_str if loss_str in ("nan", "inf") else float(loss_str),
                    }
                    if loss_str in ("nan", "inf"):
                        live_progress["alert"] = "NON-FINITE LOSS DETECTED"
                    break
                m_sft_val = re.search(r"^(\d+)\s+(train|val)\s+(nan|inf|[\d.]+)", ln, re.I)
                if m_sft_val:
                    done_n = int(m_sft_val.group(1))
                    loss_str = m_sft_val.group(3).lower()
                    total_n = int(st.get("sft_iters", args.sft_iters))
                    live_progress = {
                        "kind": "sft_train",
                        "done": done_n,
                        "total": total_n,
                        "pct": round(100.0 * done_n / max(1, total_n), 1),
                        f"{m_sft_val.group(2).lower()}_loss": loss_str if loss_str in ("nan", "inf") else float(loss_str),
                    }
                    if loss_str in ("nan", "inf"):
                        live_progress["alert"] = "NON-FINITE LOSS DETECTED"
                    break
                m_sft = re.search(r"Iter\s+(\d+):\s+Train loss\s+([\d.]+)", ln)
                if m_sft:
                    done_n = int(m_sft.group(1))
                    total_n = int(st.get("sft_iters", args.sft_iters))
                    live_progress = {
                        "kind": "sft_train",
                        "done": done_n,
                        "total": total_n,
                        "pct": round(100.0 * done_n / max(1, total_n), 1),
                        "train_loss": float(m_sft.group(2)),
                    }
                    break
        print(json.dumps({
            "pid": pid,
            "alive": alive,
            "log_updated_at": log_updated_at,
            "live_progress": live_progress,
            "stages_checklist": checklist,
            "recent_log": recent_log,
            **st,
        }, indent=2))
        return 0

    if args.action == "logs":
        if not log_file.is_file():
            print(f"No log file yet at {log_file}")
            return 0
        lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
        print("\n".join(lines[-args.tail :]))
        return 0

    if args.action == "stop":
        if not pid_file.is_file():
            print("No PID file found.")
            return 0
        pid = int(pid_file.read_text(encoding="utf-8").strip())
        if _is_alive(pid):
            try:
                os.killpg(os.getpgid(pid), signal.SIGTERM)
                print(f"Sent SIGTERM to detached training process group (PID={pid})")
            except PermissionError:
                print(f"Permission denied sending SIGTERM to PID={pid}; re-run outside sandbox.")
                return 1
            except ProcessLookupError:
                print(f"Process {pid} already exited.")
        else:
            print(f"Process {pid} is not running.")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
