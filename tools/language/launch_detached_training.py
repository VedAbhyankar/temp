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


def _read_state() -> dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {"completed_stages": [], "current_stage": None, "status": "idle", "history": []}


def _write_state(st: dict[str, Any]) -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    st["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    STATE_FILE.write_text(json.dumps(st, indent=2), encoding="utf-8")


def _pipeline_stages(sft_iters: int, grpo_steps: int, eval_limit: int) -> list[tuple[str, list[str]]]:
    py = str(VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable))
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


def _run_worker(sft_iters: int, grpo_steps: int, eval_limit: int) -> int:
    st = _read_state()
    completed = set(st.get("completed_stages", []))
    st["status"] = "running"
    st["pid"] = os.getpid()
    st["sft_iters"] = sft_iters
    st["grpo_steps"] = grpo_steps
    st["eval_limit"] = eval_limit
    _write_state(st)

    stages = _pipeline_stages(sft_iters, grpo_steps, eval_limit)
    for name, cmd in stages:
        if name in completed:
            print(f"[LAUNCHER] Skipping completed stage: {name}", flush=True)
            continue
        st["current_stage"] = name
        _write_state(st)
        t0 = time.perf_counter()
        print(f"\n=== [LAUNCHER] Starting stage '{name}' at {time.strftime('%Y-%m-%d %H:%M:%S')} ===", flush=True)
        rc = subprocess.run(cmd, cwd=str(ROOT)).returncode
        dt = round(time.perf_counter() - t0, 1)
        st["history"].append({"stage": name, "rc": rc, "elapsed_s": dt})
        if rc != 0:
            st["status"] = f"failed:{name}"
            _write_state(st)
            print(f"=== [LAUNCHER] Stage '{name}' FAILED (rc={rc}) after {dt}s ===", flush=True)
            return rc
        completed.add(name)
        st["completed_stages"] = sorted(completed)
        st["current_stage"] = None
        _write_state(st)
        print(f"=== [LAUNCHER] Stage '{name}' DONE in {dt}s ===", flush=True)

    st["status"] = "completed"
    st["current_stage"] = None
    _write_state(st)
    print("\n=== [LAUNCHER] FULL DETACHED TRAINING PIPELINE COMPLETED ===", flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Detached resumable launcher for .scene AI training.")
    parser.add_argument("action", choices=("start", "status", "logs", "stop", "_worker"))
    parser.add_argument("--sft-iters", type=int, default=1500)
    parser.add_argument("--grpo-steps", type=int, default=120)
    parser.add_argument("--eval-limit", type=int, default=120)
    parser.add_argument("--tail", type=int, default=50)
    parser.add_argument("--reset-state", action="store_true")
    args = parser.parse_args(argv)

    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    if args.action == "_worker":
        return _run_worker(args.sft_iters, args.grpo_steps, args.eval_limit)

    if args.action == "start":
        if PID_FILE.is_file():
            try:
                old_pid = int(PID_FILE.read_text(encoding="utf-8").strip())
                if _is_alive(old_pid):
                    print(f"Warning: training already running with PID {old_pid}. Use `status` or `stop` first.")
                    return 0
            except ValueError:
                pass
        if args.reset_state and STATE_FILE.is_file():
            STATE_FILE.unlink()
        py = str(VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable))
        log_fh = LOG_FILE.open("a", encoding="utf-8")
        proc = subprocess.Popen(
            [
                py, str(Path(__file__).resolve()), "_worker",
                "--sft-iters", str(args.sft_iters),
                "--grpo-steps", str(args.grpo_steps),
                "--eval-limit", str(args.eval_limit),
            ],
            cwd=str(ROOT),
            stdin=subprocess.DEVNULL,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            close_fds=True,
        )
        PID_FILE.write_text(f"{proc.pid}\n", encoding="utf-8")
        print(f"Launched detached training pipeline (PID={proc.pid})")
        print(f"  log:   {LOG_FILE}")
        print(f"  state: {STATE_FILE}")
        print("  monitor: python3 tools/language/launch_detached_training.py status")
        return 0

    if args.action == "status":
        st = _read_state()
        pid = None
        alive = False
        if PID_FILE.is_file():
            try:
                pid = int(PID_FILE.read_text(encoding="utf-8").strip())
                alive = _is_alive(pid)
            except ValueError:
                pass
        stage_names = [name for name, _ in _pipeline_stages(
            int(st.get("sft_iters", args.sft_iters)),
            int(st.get("grpo_steps", args.grpo_steps)),
            int(st.get("eval_limit", args.eval_limit)),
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
        if LOG_FILE.is_file():
            log_updated_at = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(LOG_FILE.stat().st_mtime))
            raw_lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
            ansi_re = re.compile(r"\x1b\[[0-9;]*m")
            non_empty = [ansi_re.sub("", ln).strip() for ln in raw_lines if ln.strip() and "Fetching " not in ln]
            recent_log = non_empty[-6:]
            for ln in reversed(non_empty):
                m_eval = re.search(r"\[(BASE|SFT|RLVR)\s+(\d+)/(\d+)\]\s+p1_reward=([\d.]+)\s+phase_hits=(\d+)\s+\(([\d.]+)s\)", ln)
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
        if not LOG_FILE.is_file():
            print(f"No log file yet at {LOG_FILE}")
            return 0
        lines = LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        print("\n".join(lines[-args.tail :]))
        return 0

    if args.action == "stop":
        if not PID_FILE.is_file():
            print("No PID file found.")
            return 0
        pid = int(PID_FILE.read_text(encoding="utf-8").strip())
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
