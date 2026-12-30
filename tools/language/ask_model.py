"""Turnkey CLI & sample script: invoke the `.scene` model to generate, repair, and solve a physics world.

Supports two backends out of the box:
  1. `hf`  — standard Hugging Face Transformers (`artifacts/models/scene-coder-3b-hf/` `.safetensors`),
             runs on PyTorch CPU, Apple Silicon MPS, or CUDA GPU without MLX.
  2. `mlx` — Apple Silicon MLX (`artifacts/models/scene-coder-3b-hf/` or base + LoRA adapter),
             fastest local inference on Apple Silicon Macs.

Retrieves 2 closest verified `.scene` exemplars from `worlds/` for exact syntax grounding, generates a
`.scene` program, runs automatic compiler-in-the-loop self-repair (`lex -> parse -> link -> check ->
lower -> run`), writes the verified program, and optionally calls `exec_bundle.solve_and_bundle` to emit
`solution.json`, `trajectory.csv`, `phase.svg`, `player.html`, and an MP4 video.

Example:
    .venv-mlx/bin/python tools/language/ask_model.py \\
        "Simulate a damped harmonic oscillator with mass 1 kg, stiffness 16 N/m, damping 0.4 N*s/m for 6 s" \\
        --backend mlx --out artifacts/model_demo --exec
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import exec_bundle
from simulation.api.verifier import score_scene_candidate

DEFAULT_HF_MODEL = ROOT / "artifacts" / "models" / "scene-coder-3b-hf"
DEFAULT_MLX_BASE = "mlx-community/Qwen2.5-Coder-3B-Instruct-4bit"
DEFAULT_MLX_ADAPTER = ROOT / "artifacts" / "models" / "scene-coder-3b-lora"
DEFAULT_SYS_PROMPT_FILE = ROOT / "artifacts" / "training_corpus" / "grammar_system_prompt.txt"
WORLDS_DIR = ROOT / "worlds"

_FENCE_RE = re.compile(r"```(?:scene)?\s*\n(.*?)```", re.S)
_WORD_RE = re.compile(r"[a-z0-9_]+")
_STOPWORDS = {
    "a", "an", "the", "with", "for", "and", "or", "in", "on", "of", "to", "by", "from", "at",
    "using", "simulate", "simulation", "model", "write", "scene", "program", "world", "physics",
}


def extract_scene_code(text: str) -> str:
    """Pull a `.scene` program out of fenced Markdown or raw model output."""
    m = _FENCE_RE.search(text)
    if m:
        return m.group(1).strip() + "\n"
    idx = text.find('scene "')
    if idx >= 0:
        return text[idx:].strip() + "\n"
    return text.strip() + "\n"


def load_system_prompt() -> str:
    if DEFAULT_SYS_PROMPT_FILE.is_file():
        return DEFAULT_SYS_PROMPT_FILE.read_text(encoding="utf-8").strip()
    return (
        "You are an expert physicist writing executable `.scene` programs for Physics Engine From Scratch. "
        "Output ONLY a valid `.scene` program starting with `scene \"...\"` and explicit SI units."
    )


def retrieve_exemplars(prompt: str, k: int = 2) -> list[tuple[str, str]]:
    """Retrieve the `k` closest verified `.scene` examples from `worlds/` for syntax grounding."""
    q_tokens = {w for w in _WORD_RE.findall(prompt.lower()) if len(w) > 2 and w not in _STOPWORDS}
    if not q_tokens:
        return []
    scored: list[tuple[float, str, str]] = []
    search_dirs = ("library", "action", "frontier", "equations", "fields", "problems", "examples")
    for dname in search_dirs:
        dpath = WORLDS_DIR / dname
        if not dpath.is_dir():
            continue
        for p in sorted(dpath.glob("*.scene")):
            try:
                text = p.read_text(encoding="utf-8")
            except OSError:
                continue
            if len(text) > 2200 or not text.lstrip().startswith('scene "'):
                continue
            head = (p.stem.replace("_", " ") + " " + " ".join(text.splitlines()[:8])).lower()
            doc_tokens = set(_WORD_RE.findall(head))
            overlap = len(q_tokens & doc_tokens)
            if overlap > 0:
                score = overlap / (1.0 + 0.05 * len(text.splitlines()))
                scored.append((score, str(p.relative_to(ROOT)), text.strip()))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [(rel, src) for _, rel, src in scored[:k]]


class _MLXGenerator:
    def __init__(self, model_path: str, adapter_path: str | None = None) -> None:
        from mlx_lm import generate, load
        from mlx_lm.sample_utils import make_logits_processors, make_sampler

        self._generate = generate
        self._make_sampler = make_sampler
        self._logits_processors = make_logits_processors(repetition_penalty=1.08)
        self.model, self.tokenizer = load(model_path, adapter_path=adapter_path)

    def complete(self, messages: list[dict[str, str]], max_tokens: int = 640, temp: float = 0.0) -> str:
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        return self._generate(
            self.model,
            self.tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            sampler=self._make_sampler(temp=temp),
            logits_processors=self._logits_processors,
            verbose=False,
        )


class _HFGenerator:
    def __init__(self, model_dir: str) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        dtype = torch.float16 if (torch.cuda.is_available() or torch.backends.mps.is_available()) else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_dir, torch_dtype=dtype, device_map="auto")
        self.model.eval()

    def complete(self, messages: list[dict[str, str]], max_tokens: int = 640, temp: float = 0.0) -> str:
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        kwargs: dict[str, Any] = {
            "max_new_tokens": max_tokens,
            "repetition_penalty": 1.08,
            "pad_token_id": self.tokenizer.eos_token_id,
        }
        if temp > 0.0:
            kwargs.update({"do_sample": True, "temperature": temp, "top_p": 0.9})
        else:
            kwargs["do_sample"] = False
        with self._torch.no_grad():
            out_ids = self.model.generate(**inputs, **kwargs)
        new_ids = out_ids[0][inputs["input_ids"].shape[1] :]
        return self.tokenizer.decode(new_ids, skip_special_tokens=True)


def generate_verified_scene(
    prompt: str,
    *,
    backend: str = "mlx",
    model_path: str | None = None,
    adapter_path: str | None = None,
    max_repairs: int = 3,
    max_tokens: int = 640,
    use_exemplars: bool = True,
) -> dict[str, Any]:
    """Generate a `.scene` program from `prompt` and self-repair with the compiler oracle."""
    t0 = time.perf_counter()
    if backend == "hf":
        resolved = model_path or str(DEFAULT_HF_MODEL)
        gen: Any = _HFGenerator(resolved)
    else:
        if model_path:
            gen = _MLXGenerator(model_path, adapter_path=adapter_path)
        elif DEFAULT_MLX_ADAPTER.is_dir():
            gen = _MLXGenerator(DEFAULT_MLX_BASE, adapter_path=str(DEFAULT_MLX_ADAPTER))
        else:
            gen = _MLXGenerator(str(DEFAULT_HF_MODEL))

    exemplars = retrieve_exemplars(prompt, k=2) if use_exemplars else []
    user_content = prompt
    if exemplars:
        ex_blocks = "\n\n".join(f"Reference verified world ({rel}):\n```scene\n{src}\n```" for rel, src in exemplars)
        user_content = (
            f"Follow the exact `.scene` syntax shown in these verified reference worlds:\n\n{ex_blocks}\n\n"
            f"Now write a complete, runnable `.scene` program for this request (output ONLY the `.scene` code):\n{prompt}"
        )

    messages = [
        {"role": "system", "content": load_system_prompt()},
        {"role": "user", "content": user_content},
    ]

    history: list[dict[str, Any]] = []
    best_code = ""
    best_score: Any = None

    for attempt in range(1, max_repairs + 2):
        temp = 0.0 if attempt == 1 else min(0.5, 0.2 * (attempt - 1))
        raw = gen.complete(messages, max_tokens=max_tokens, temp=temp)
        code = extract_scene_code(raw)
        score = score_scene_candidate(code, file="<model_generated>.scene", require_run=True)
        history.append(
            {
                "attempt": attempt,
                "reward": round(score.reward, 4),
                "compiled": bool(score.compiled_ok),
                "ran": bool(score.ran_ok),
                "diagnostics": list(score.repair_feedback[:6]),
            }
        )
        if best_score is None or score.reward > best_score.reward:
            best_score = score
            best_code = code
        if score.ran_ok:
            break
        if attempt <= max_repairs:
            target_code = best_code or code
            target_score = best_score or score
            fb_lines = "\n".join(
                f"- [{fb.get('code')}] {fb.get('message')} (hint: {fb.get('help', '')})"
                for fb in (
                    target_score.repair_feedback[:6]
                    or [{"code": "RUN", "message": "program did not finish execution", "help": "check units, step, and stop"}]
                )
            )
            ex_hint = f"\nReference valid syntax:\n```scene\n{exemplars[0][1]}\n```\n" if exemplars else ""
            # Focused repair from the highest-scoring candidate (prevents drift on 3B models)
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You repair `.scene` physics programs. Keep every existing valid line, "
                        "never replace `body` with `particle`, fix ONLY the reported compiler diagnostics "
                        "(e.g., add missing `anchor Name` with `place (0 m, 0 m)` or fix units), and output "
                        "ONLY the complete corrected `.scene` program."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"{ex_hint}"
                        f"Program to fix:\n```scene\n{target_code.strip()}\n```\n\n"
                        f"Compiler diagnostics:\n{fb_lines}\n\n"
                        "Output ONLY the corrected complete `.scene` program:"
                    ),
                },
            ]

    return {
        "prompt": prompt,
        "backend": backend,
        "exemplars": [rel for rel, _ in exemplars],
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "attempts": len(history),
        "reward": round(best_score.reward, 4) if best_score else 0.0,
        "compiled": bool(best_score and best_score.compiled_ok),
        "ran": bool(best_score and best_score.ran_ok),
        "code": best_code,
        "history": history,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Invoke the trained .scene model with compiler self-repair.")
    parser.add_argument("prompt", help="Natural-language physics task to turn into a .scene program.")
    parser.add_argument("--backend", choices=("mlx", "hf"), default="mlx", help="Inference backend (mlx or hf safetensors).")
    parser.add_argument("--model", default=None, help="Optional override model directory or HF repo ID.")
    parser.add_argument("--adapter", default=None, help="Optional LoRA adapter directory (mlx backend).")
    parser.add_argument("--max-repairs", type=int, default=3, help="Max compiler self-repair rounds.")
    parser.add_argument("--max-tokens", type=int, default=640, help="Max new tokens per generation.")
    parser.add_argument("--no-exemplars", action="store_true", help="Disable few-shot exemplar retrieval.")
    parser.add_argument("--out", type=Path, default=None, help="Output directory to save generated.scene and exec bundle.")
    parser.add_argument("--exec", dest="run_exec", action="store_true", help="Run solve_and_bundle on the generated scene.")
    parser.add_argument("--video", action="store_true", help="Also render MP4 video when --exec is set.")
    args = parser.parse_args(argv)

    res = generate_verified_scene(
        args.prompt,
        backend=args.backend,
        model_path=args.model,
        adapter_path=args.adapter,
        max_repairs=args.max_repairs,
        max_tokens=args.max_tokens,
        use_exemplars=not args.no_exemplars,
    )

    print(f"=== MODEL GENERATION ({res['backend']}, {res['elapsed_s']}s, attempts={res['attempts']}) ===")
    print(f"exemplars={res['exemplars']}  compiled={res['compiled']}  ran={res['ran']}  reward={res['reward']}")
    print("\n--- GENERATED .scene ---")
    print(res["code"])

    if args.out is not None:
        args.out.mkdir(parents=True, exist_ok=True)
        scene_file = args.out / "generated.scene"
        scene_file.write_text(res["code"], encoding="utf-8")
        (args.out / "generation_report.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(f"Saved scene to {scene_file}")
        if args.run_exec:
            bundle = exec_bundle.solve_and_bundle(
                res["code"],
                args.out / "bundle",
                file=str(scene_file),
                folder=scene_file.parent,
                video=args.video,
            )
            print(
                f"Exec bundle: ok={bundle['ok']}  rows={bundle['trajectory_rows']}  "
                f"phase_panels={bundle['phase_panels']}  dir={args.out / 'bundle'}"
            )
            answers = (bundle.get("run") or {}).get("answers") or []
            if answers:
                print("Answers:")
                for item in answers[:8]:
                    print(f"  {item.get('name') or 'ask'}: {item.get('value')} ({item.get('label', '')})")
    return 0 if res["ran"] else 1


if __name__ == "__main__":
    sys.exit(main())
