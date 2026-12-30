"""MLX GRPO / RLVR trainer for `.scene` code generation (runs strictly inside `.venv-mlx`).

Initializes from the SFT LoRA adapter (`artifacts/models/scene-coder-3b-lora/`), writes improved
weights to `artifacts/models/scene-coder-3b-rlvr/`, and optimizes directly against the exact
deterministic compiler + solver + live `phase_svg` consistency reward oracle:
  - Samples G = 4 rollouts per prompt from `rlvr_tasks.jsonl`.
  - Grades each rollout on [0, 1] (`score_scene_candidate` + live `phase_svg` panel check;
    consistent bent/alternate-universe worlds earn full credit).
  - Computes group-normalized advantage A_i = (r_i - mean(r)) / (std(r) + 1e-4).
  - Accumulates policy gradients ONE rollout at a time (lean Apple Silicon unified memory!)
    with completion-token KL regularization (beta = 0.04) against the frozen SFT reference adapter.
  - Saves checkpoints and resumable `grpo_state.json` every `save_every` steps.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import random
import re
import shutil
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import exec_bundle
from simulation.api.verifier import score_scene_candidate

DEFAULT_MODEL = "mlx-community/Qwen2.5-Coder-3B-Instruct-4bit"
_FENCE_RE = re.compile(r"```(?:scene)?\s*\n(.*?)```", re.S)


def extract_scene_code(text: str) -> str:
    m = _FENCE_RE.search(text)
    if m:
        return m.group(1).strip() + "\n"
    idx = text.find('scene "')
    if idx >= 0:
        return text[idx:].strip() + "\n"
    return text.strip() + "\n"


def compute_reward(raw_text: str, row: dict[str, Any]) -> tuple[float, bool, bool]:
    """Return (reward in [0, 1], ran_ok, phase_ok) using compiler + live phase consistency."""
    code = extract_scene_code(raw_text)
    vargs = row.get("verifier_args") or {}
    sc = score_scene_candidate(
        code,
        file=f"<{row.get('id', 'rlvr')}>.scene",
        expected_keywords=vargs.get("expected_keywords") or (),
        expected_dataset=vargs.get("expected_dataset"),
        require_run=bool(vargs.get("require_run", True)),
    )
    reward = float(sc.reward)
    ph_ok = False
    if sc.ran_ok:
        try:
            ph = exec_bundle.phase_svg(code, file=f"<{row.get('id', 'rlvr')}>.scene")
            ph_ok = bool(ph.get("ok") and ph.get("panels", 0) >= 1)
            if ph_ok:
                reward = min(1.0, reward + 0.08)
        except Exception:  # noqa: BLE001
            ph_ok = False
    return reward, bool(sc.ran_ok), ph_ok


def _seq_token_logprobs(model, mx, nn, full_ids_list: list[int], prompt_len: int):
    """Return mean and sum log-probabilities over completion tokens [prompt_len:]."""
    ids = mx.array([full_ids_list], dtype=mx.int32)
    logits = model(ids[:, :-1])  # (1, L-1, V)
    targets = ids[:, 1:]  # (1, L-1)
    log_probs = nn.log_softmax(logits.astype(mx.float32), axis=-1)
    tok_lp = mx.take_along_axis(log_probs, targets[:, :, None], axis=-1).squeeze(-1)  # (1, L-1)
    start = max(0, prompt_len - 1)
    comp_lp = tok_lp[0, start:]
    return comp_lp


def _save_adapter(model, mx, out_dir: Path, src_cfg: Path | None = None) -> None:
    from mlx.utils import tree_flatten

    out_dir.mkdir(parents=True, exist_ok=True)
    if src_cfg is not None and src_cfg.is_file() and not (out_dir / "adapter_config.json").is_file():
        shutil.copy2(src_cfg, out_dir / "adapter_config.json")
    trainable = dict(tree_flatten(model.trainable_parameters()))
    mx.save_safetensors(str(out_dir / "adapters.safetensors"), trainable)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MLX GRPO/RLVR trainer for .scene generation.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--sft-adapter", default="artifacts/models/scene-coder-3b-lora")
    parser.add_argument("--out-adapter", default="artifacts/models/scene-coder-3b-rlvr")
    parser.add_argument("--corpus", default="artifacts/training_corpus")
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--group-size", type=int, default=4)
    parser.add_argument("--max-tokens", type=int, default=420)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--beta-kl", type=float, default=0.04)
    parser.add_argument("--temp", type=float, default=0.7)
    parser.add_argument("--save-every", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    import mlx.core as mx
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_map
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_logits_processors, make_sampler

    corpus_dir = ROOT / args.corpus
    sft_dir = ROOT / args.sft_adapter
    out_dir = ROOT / args.out_adapter
    out_dir.mkdir(parents=True, exist_ok=True)
    state_path = out_dir / "grpo_state.json"

    tasks_path = corpus_dir / "rlvr_tasks.jsonl"
    tasks = [json.loads(ln) for ln in tasks_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    sys_prompt_p = corpus_dir / "grammar_system_prompt.txt"
    default_sys = sys_prompt_p.read_text(encoding="utf-8").strip() if sys_prompt_p.is_file() else "Write a valid .scene program."

    # Resume state
    start_step = 0
    history: list[dict[str, Any]] = []
    if state_path.is_file():
        st = json.loads(state_path.read_text(encoding="utf-8"))
        start_step = int(st.get("completed_steps", 0))
        history = list(st.get("history", []))
    resume_adapter = out_dir if (out_dir / "adapters.safetensors").is_file() and start_step > 0 else sft_dir

    print(
        f"[GRPO] Loading policy={args.model} init_adapter={resume_adapter} "
        f"ref_adapter={sft_dir} start={start_step}/{args.steps} G={args.group_size} ...",
        flush=True,
    )
    policy, tokenizer = load(args.model, adapter_path=str(resume_adapter))
    ref_model, _ = load(args.model, adapter_path=str(sft_dir))
    ref_model.freeze()

    # Keep only LoRA params trainable on policy
    policy.freeze()
    for _, module in policy.named_modules():
        if hasattr(module, "lora_a") and hasattr(module, "lora_b"):
            module.unfreeze(keys=["lora_a", "lora_b"])

    optimizer = optim.AdamW(learning_rate=args.lr)
    sampler = make_sampler(temp=args.temp, top_p=0.9)
    logits_processors = make_logits_processors(repetition_penalty=1.06)

    rng = random.Random(args.seed + start_step)
    t0 = time.perf_counter()

    def _loss_one(full_ids_list: list[int], prompt_len: int, advantage: float, ref_lp_vec):
        def _inner(mdl):
            pol_lp = _seq_token_logprobs(mdl, mx, nn, full_ids_list, prompt_len)
            # Token-level clipped-ratio proxy + exact Schulman k3 KL penalty vs frozen SFT reference
            diff = pol_lp - ref_lp_vec
            ratio = mx.exp(mx.clip(diff, -8.0, 8.0))
            surr = mx.minimum(ratio * advantage, mx.clip(ratio, 0.8, 1.2) * advantage)
            kl = mx.exp(mx.clip(-diff, -8.0, 8.0)) - (-diff) - 1.0
            return -mx.mean(surr - args.beta_kl * kl)

        return nn.value_and_grad(policy, _inner)(policy)

    for step in range(start_step + 1, args.steps + 1):
        row = rng.choice(tasks)
        msgs = [
            {"role": "system", "content": default_sys},
            {"role": "user", "content": row.get("prompt", "")},
        ]
        prompt_text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        prompt_ids = tokenizer.encode(prompt_text)
        prompt_len = len(prompt_ids)

        rollouts: list[tuple[list[int], float, bool, bool]] = []
        for _ in range(args.group_size):
            out_txt = generate(
                policy,
                tokenizer,
                prompt=prompt_text,
                max_tokens=args.max_tokens,
                sampler=sampler,
                logits_processors=logits_processors,
                verbose=False,
            )
            comp_ids = tokenizer.encode(out_txt)
            if not comp_ids:
                continue
            r_val, ran_ok, ph_ok = compute_reward(out_txt, row)
            rollouts.append((prompt_ids + comp_ids[: args.max_tokens], r_val, ran_ok, ph_ok))

        if len(rollouts) < 2:
            continue

        rewards = [x[1] for x in rollouts]
        mean_r = sum(rewards) / len(rewards)
        var_r = sum((r - mean_r) ** 2 for r in rewards) / len(rewards)
        std_r = math.sqrt(var_r)

        acc_loss = 0.0
        acc_grads = None
        if std_r > 1e-4:
            for full_ids, r_val, _, _ in rollouts:
                adv = (r_val - mean_r) / (std_r + 1e-4)
                ref_lp = _seq_token_logprobs(ref_model, mx, nn, full_ids, prompt_len)
                mx.eval(ref_lp)
                loss_val, grads = _loss_one(full_ids, prompt_len, adv, ref_lp)
                mx.eval(loss_val, grads)
                acc_loss += float(loss_val.item()) / len(rollouts)
                if acc_grads is None:
                    acc_grads = grads
                else:
                    acc_grads = tree_map(lambda a, b: a + b, acc_grads, grads)

            inv_g = 1.0 / len(rollouts)
            acc_grads = tree_map(lambda g: mx.clip(g * inv_g, -1.0, 1.0), acc_grads)
            optimizer.update(policy, acc_grads)
            mx.eval(policy.parameters(), optimizer.state)

        rec = {
            "step": step,
            "mean_reward": round(mean_r, 4),
            "std_reward": round(std_r, 4),
            "run_hits": sum(1 for x in rollouts if x[2]),
            "phase_hits": sum(1 for x in rollouts if x[3]),
            "loss": round(acc_loss, 5),
            "elapsed_s": round(time.perf_counter() - t0, 1),
        }
        history.append(rec)
        print(
            f"  [GRPO {step:3d}/{args.steps}] r={mean_r:.3f}±{std_r:.3f} "
            f"run={rec['run_hits']}/{len(rollouts)} phase={rec['phase_hits']}/{len(rollouts)} "
            f"loss={acc_loss:+.4f} ({rec['elapsed_s']}s)",
            flush=True,
        )
        if step % args.save_every == 0 or step == args.steps:
            _save_adapter(policy, mx, out_dir, sft_dir / "adapter_config.json")
            state_path.write_text(
                json.dumps({"completed_steps": step, "history": history}, indent=2),
                encoding="utf-8",
            )
            print(f"  [GRPO] Checkpoint saved at step {step} -> {out_dir}", flush=True)

    _save_adapter(policy, mx, out_dir, sft_dir / "adapter_config.json")
    print(f"[GRPO] Completed {args.steps} steps in {time.perf_counter() - t0:.1f}s -> {out_dir}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
