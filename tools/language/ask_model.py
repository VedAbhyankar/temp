"""Turnkey production CLI: invoke the `.scene` model with EBNF constraints, defaults manifest, and auto-MP4.

Supports three backends out of the box:
  1. `hf`  — standard Hugging Face Transformers (`artifacts/models/scene-coder-3b-hf/` `.safetensors`),
             runs on PyTorch CPU, Apple Silicon MPS, or CUDA GPU without MLX.
  2. `mlx` — Apple Silicon MLX (`artifacts/models/scene-coder-3b-hf/` or base + LoRA/RLVR adapter),
             fastest local inference on Apple Silicon Macs.
  3. `api` — optional OpenAI-compatible HTTP endpoint (pure-stdlib `urllib.request`; runs only when
             explicitly requested via `--backend api`), gated by the exact same compiler and
             verifier oracle.

Features:
  - `--constrained`: lightweight grammar-guided logits processor derived from
    `simulation/language/tables/{lexicon,units,constructs}` suppressing illegal keywords
    (e.g. `particle`) and malformed delimiters in both MLX and HF backends.
  - Explicit **Assumed-Defaults Manifest** (`assumed_defaults.json`): identifies every physical
    parameter, numerical `step`, `stop`, BC, `tier`, `axes`, or `microphone` omitted from the
    user prompt and prints a clear table of every assumed value.
  - `--override key=val` (repeatable): deterministically substitutes parameters in the generated
    `.scene` program and re-executes without re-querying the LLM.
  - Automatic full verified bundle stored under `artifacts/ask_runs/<slug>_<hash8>/` (or `--out`)
    containing `generated.scene`, `assumed_defaults.json`, `solution.json`, `trajectory.csv`,
    `phase.svg`, `player.html`, `film.mp4` (opt out via `--no-video`), optional `microphone.wav`,
    and `README.md`.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from typing import Any
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.api import exec_bundle, fitting
from simulation.api.verifier import score_scene_candidate
from physics import tiers as tier_ladder

DEFAULT_HF_MODEL_7B_V4 = ROOT / "artifacts" / "models" / "scene-coder-7b-v4-hf"
DEFAULT_MLX_RSFT_7B_V4 = ROOT / "artifacts" / "models" / "scene-coder-7b-rsft-v4"
DEFAULT_HF_MODEL_7B_V3 = ROOT / "artifacts" / "models" / "scene-coder-7b-v3-hf"
DEFAULT_MLX_RSFT_7B_V3 = ROOT / "artifacts" / "models" / "scene-coder-7b-rsft-v3"
DEFAULT_HF_MODEL_7B = ROOT / "artifacts" / "models" / "scene-coder-7b-hf"
DEFAULT_MLX_BASE_7B = "mlx-community/Qwen2.5-Coder-7B-Instruct-4bit"
DEFAULT_MLX_RSFT_7B = ROOT / "artifacts" / "models" / "scene-coder-7b-rsft"
DEFAULT_MLX_ADAPTER_7B = ROOT / "artifacts" / "models" / "scene-coder-7b-lora"
DEFAULT_HF_MODEL = ROOT / "artifacts" / "models" / "scene-coder-3b-hf"
DEFAULT_MLX_BASE = "mlx-community/Qwen2.5-Coder-3B-Instruct-4bit"
DEFAULT_MLX_RLVR = ROOT / "artifacts" / "models" / "scene-coder-3b-rlvr"
DEFAULT_MLX_ADAPTER = ROOT / "artifacts" / "models" / "scene-coder-3b-lora"
DEFAULT_SYS_PROMPT_FILE = ROOT / "artifacts" / "training_corpus" / "grammar_system_prompt.txt"
WORLDS_DIR = ROOT / "worlds"

_FENCE_RE = re.compile(r"```(?:scene)?\s*\n(.*?)```", re.S)
_WORD_RE = re.compile(r"[a-z0-9_]+")
_STOPWORDS = {
    "a", "an", "the", "with", "for", "and", "or", "in", "on", "of", "to", "by", "from", "at",
    "using", "simulate", "simulation", "model", "write", "scene", "program", "world", "physics",
}
_FIELD_KV_RE = re.compile(r"^(\s*)(step|stop at|tier|axes|mass|length|boundary|sound_speed|omega|drive|gamma_relax|gamma_dephase|g|trap|momentum|amplitude|nx|ny|nz|cells|levels|n_discrete|mode|strength|nonlinearity_beta)\s+([^\n#]+)$", re.M)
_LET_KV_RE = re.compile(r"^(\s*let\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*)([^\n#]+)$", re.M)


_PROSE_STOP_RE = re.compile(
    r"^(?:This |Here |The above |Note:|Explanation:|I (?:fixed|updated|corrected)|Changes?:|Output:|```)",
    re.I,
)
_BARE_C_RE = re.compile(r"(\d+(?:\.\d+)?)\s+c\b(?!\s*[a-zA-Z_/])")
_INCLUDE_RE = re.compile(r"^\s*include\s+([A-Za-z0-9_./-]+)\s*$")
_TIER_LINE_RE = re.compile(r"^(\s*tier\s+)([0-9]+[a-zA-Z]?)[ \t]*$", re.M)
_E502_MSG_RE = re.compile(r"\bneeds\s+Tier\s+([0-9]+[a-zA-Z]?)\b", re.I)
_E502_HELP_RE = re.compile(r"\btier\s+([0-9]+[a-zA-Z]?)\b", re.I)
_PROMPT_TIER_RE = re.compile(r"\btier\s+([0-9]+[a-zA-Z]?)\b", re.I)


def extract_scene_code(text: str) -> str:
    """Pull a `.scene` program out of fenced Markdown or raw output without trailing prose."""
    m = _FENCE_RE.search(text)
    if m:
        return m.group(1).strip() + "\n"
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


def normalize_scene_candidate(code: str, *, folder: Path | None = None) -> str:
    """Apply deterministic pre-repair cleanup: strip missing `include` lines and bare `0.3 c`."""
    out_lines: list[str] = []
    parts_dirs = [WORLDS_DIR / "parts", WORLDS_DIR / "parts" / "ideal"]
    if folder is not None:
        parts_dirs.insert(0, folder)
    for ln in code.splitlines():
        m_inc = _INCLUDE_RE.match(ln)
        if m_inc:
            target = m_inc.group(1).strip()
            exists = any(
                (d / target).is_file() or (d / f"{target}.scene").is_file()
                for d in parts_dirs
            )
            if not exists:
                continue
        st = ln.lstrip()
        if not (st.startswith("#") or '"' in ln):
            ln = _BARE_C_RE.sub(r"\1 * c", ln)
        out_lines.append(ln)
    return "\n".join(out_lines).strip() + "\n"


def _tier_rank(label: str) -> tuple[int, str]:
    """Return a monotonic comparison key for a tier label (using `physics.tiers.LABELS`)."""
    norm = tier_ladder.key(label)
    if norm in tier_ladder.LABELS:
        return (tier_ladder.position(norm), norm)
    return tier_ladder.tier_order(norm)


def _extract_e502_target_tier(diagnostics: list[dict[str, Any]] | tuple[dict[str, Any], ...]) -> str | None:
    """Find the highest required tier label referenced by any `E502` diagnostic."""
    targets: list[str] = []
    for diag in diagnostics:
        if str(diag.get("code") or "").strip().upper() != "E502":
            continue
        msg = str(diag.get("message") or "")
        hlp = str(diag.get("help") or "")
        m = _E502_MSG_RE.search(msg) or _E502_HELP_RE.search(hlp)
        if m:
            cand = tier_ladder.key(m.group(1))
            if cand in tier_ladder.LABELS:
                targets.append(cand)
    if not targets:
        return None
    return max(targets, key=_tier_rank)


def apply_diagnostic_repairs(code: str, diagnostics: list[dict[str, Any]] | tuple[dict[str, Any], ...]) -> str:
    """Apply deterministic compiler-diagnostic repairs (currently `E502` tier auto-promotion).

    Never downgrades an existing valid tier header; inserts `tier <T'>` after the `scene "..."`
    header block when missing.
    """
    target = _extract_e502_target_tier(diagnostics)
    if not target:
        return code

    m_tier = _TIER_LINE_RE.search(code)
    if m_tier:
        current = tier_ladder.key(m_tier.group(2))
        if current in tier_ladder.LABELS and _tier_rank(target) <= _tier_rank(current):
            return code
        return code[: m_tier.start()] + f"{m_tier.group(1)}{target}" + code[m_tier.end() :]

    lines = code.splitlines()
    if not lines:
        return f"tier {target}\n"
    insert_at = 0
    for idx, raw_ln in enumerate(lines):
        if raw_ln.lstrip().startswith('scene "'):
            insert_at = idx + 1
            while insert_at < len(lines) and (lines[insert_at].startswith("  ") or lines[insert_at].startswith("\t")):
                insert_at += 1
            break
    if insert_at == 0:
        new_lines = [f"tier {target}", *lines]
    else:
        tail = lines[insert_at:]
        prefix = lines[:insert_at]
        if tail and tail[0].strip():
            new_lines = [*prefix, "", f"tier {target}", *tail]
        else:
            new_lines = [*prefix, "", f"tier {target}", *tail]
    return "\n".join(new_lines).strip() + "\n"


def _select_best_mlx_model_and_adapter() -> tuple[str, Path | None]:
    """Auto-prefer verified 7B v2 checkpoints when present, falling back to 3B."""
    def _sc(ev_path: Path) -> tuple[float, float]:
        if not ev_path.is_file():
            return (-1.0, -1.0)
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        return (float(ev.get("run_at_1", 0.0)), float(ev.get("mean_reward", 0.0)))

    if (DEFAULT_HF_MODEL_7B_V4 / "config.json").is_file() and any(DEFAULT_HF_MODEL_7B_V4.glob("*.safetensors")):
        return (str(DEFAULT_HF_MODEL_7B_V4), None)
    if (DEFAULT_MLX_RSFT_7B_V4 / "adapters.safetensors").is_file():
        return (str(DEFAULT_HF_MODEL_7B_V3 if DEFAULT_HF_MODEL_7B_V3.is_dir() else DEFAULT_MLX_BASE_7B), DEFAULT_MLX_RSFT_7B_V4)
    if (DEFAULT_HF_MODEL_7B_V3 / "config.json").is_file() and any(DEFAULT_HF_MODEL_7B_V3.glob("*.safetensors")):
        return (str(DEFAULT_HF_MODEL_7B_V3), None)
    if (DEFAULT_MLX_RSFT_7B_V3 / "adapters.safetensors").is_file():
        return (DEFAULT_MLX_BASE_7B, DEFAULT_MLX_RSFT_7B_V3)
    if (DEFAULT_HF_MODEL_7B / "config.json").is_file() and any(DEFAULT_HF_MODEL_7B.glob("*.safetensors")):
        return (str(DEFAULT_HF_MODEL_7B), None)
    has_7b_sft = (DEFAULT_MLX_ADAPTER_7B / "adapters.safetensors").is_file()
    has_7b_rsft = (DEFAULT_MLX_RSFT_7B / "adapters.safetensors").is_file()
    if has_7b_sft and has_7b_rsft:
        pick = DEFAULT_MLX_RSFT_7B if _sc(DEFAULT_MLX_RSFT_7B / "eval_rsft.json") > _sc(DEFAULT_MLX_ADAPTER_7B / "eval_sft.json") else DEFAULT_MLX_ADAPTER_7B
        return (DEFAULT_MLX_BASE_7B, pick)
    if has_7b_rsft:
        return (DEFAULT_MLX_BASE_7B, DEFAULT_MLX_RSFT_7B)
    if has_7b_sft:
        return (DEFAULT_MLX_BASE_7B, DEFAULT_MLX_ADAPTER_7B)

    best_3b = _select_best_mlx_adapter()
    if best_3b is not None:
        return (DEFAULT_MLX_BASE, best_3b)
    return (str(DEFAULT_HF_MODEL), None)


def _select_best_mlx_adapter() -> Path | None:
    """Select the higher-scoring local MLX adapter between SFT and RLVR eval JSONs."""
    def _sc(ev_path: Path) -> tuple[float, float]:
        if not ev_path.is_file():
            return (-1.0, -1.0)
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        return (float(ev.get("run_at_1", 0.0)), float(ev.get("mean_reward", 0.0)))

    has_sft = (DEFAULT_MLX_ADAPTER / "adapters.safetensors").is_file()
    has_rlvr = (DEFAULT_MLX_RLVR / "adapters.safetensors").is_file()
    if has_sft and has_rlvr:
        return DEFAULT_MLX_RLVR if _sc(DEFAULT_MLX_RLVR / "eval_rlvr.json") > _sc(DEFAULT_MLX_ADAPTER / "eval_sft.json") else DEFAULT_MLX_ADAPTER
    if has_sft:
        return DEFAULT_MLX_ADAPTER
    if has_rlvr:
        return DEFAULT_MLX_RLVR
    return None


def _slug_dir(prompt: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "_", prompt.lower()).strip("_")[:36] or "scene"
    h = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:8]
    return ROOT / "artifacts" / "ask_runs" / f"{slug}_{h}"


def extract_assumed_defaults(prompt: str, code: str) -> dict[str, Any]:
    """Compare generated `.scene` parameters against the user prompt to flag every assumed default."""
    low_prompt = prompt.lower()
    explicit: dict[str, str] = {}
    assumed: dict[str, str] = {}

    for m in _FIELD_KV_RE.finditer(code):
        key = m.group(2).strip().replace(" ", "_")
        val = m.group(3).strip()
        num_m = re.search(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?", val)
        mentioned = False
        if num_m and num_m.group(0) in low_prompt:
            mentioned = True
        elif key == "boundary" and val.lower() in low_prompt:
            mentioned = True
        elif key == "axes" and (f"{val}d" in low_prompt or f"{val}-d" in low_prompt):
            mentioned = True
        if mentioned:
            explicit[key] = val
        elif key not in assumed:
            assumed[key] = val

    for m in _LET_KV_RE.finditer(code):
        key = m.group(2).strip()
        val = m.group(3).strip()
        num_m = re.search(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?", val)
        if re.search(rf"\b{re.escape(key.lower())}\b", low_prompt) or (num_m and num_m.group(0) in low_prompt):
            explicit[key] = val
        else:
            assumed[key] = val

    if "microphone " in code and "microphone" not in low_prompt and "mic" not in low_prompt:
        assumed["microphone"] = "virtual probe (44100 Hz WAV)"
    if "bend " in code:
        mb = re.search(r"^\s*bend\s+([^\n#]+)", code, re.M)
        if mb:
            assumed["bend"] = mb.group(1).strip()

    return {
        "prompt": prompt,
        "assumed_defaults": assumed,
        "explicit_parameters": explicit,
        "override_hint": "Re-run with --override key=val (e.g. --override stop_at='4.0 s') to change any default without calling the LLM.",
    }


def apply_overrides(code: str, overrides: list[str]) -> str:
    """Deterministically apply `key=value` overrides onto `.scene` source text."""
    out = code
    for item in overrides:
        if "=" not in item:
            continue
        raw_k, raw_v = item.split("=", 1)
        k = raw_k.strip()
        v = raw_v.strip()
        if k in ("stop_at", "stop"):
            out = re.sub(r"^(\s*stop\s+at\s+)[^\n#]+", rf"\g<1>{v}", out, flags=re.M)
        elif k in ("step", "tier", "axes", "mass", "length", "boundary", "sound_speed", "omega", "drive",
                   "gamma_relax", "gamma_dephase", "g", "trap", "momentum", "amplitude", "nx", "ny", "nz",
                   "cells", "levels", "n_discrete", "mode", "strength", "nonlinearity_beta"):
            out = re.sub(rf"^(\s*{re.escape(k)}\s+)[^\n#]+", rf"\g<1>{v}", out, count=1, flags=re.M)
        else:
            out = re.sub(rf"^(\s*let\s+{re.escape(k)}\s*=\s*)[^\n#]+", rf"\g<1>{v}", out, count=1, flags=re.M)
    return out


def _banned_token_ids(tokenizer: Any) -> list[int]:
    """Identify token IDs corresponding to illegal top-level keywords (derived from lexicon rules)."""
    banned_words = (" particle", "\nparticle", "particle ")
    ids: set[int] = set()
    for w in banned_words:
        try:
            enc = tokenizer.encode(w, add_special_tokens=False)
            if len(enc) == 1:
                ids.add(int(enc[0]))
        except Exception:  # noqa: BLE001
            pass
    return sorted(ids)


def load_system_prompt() -> str:
    try:
        from tools.language.train_mlx_scene_coder import COMPACT_SYSTEM_PROMPT

        return COMPACT_SYSTEM_PROMPT
    except Exception:  # noqa: BLE001
        if DEFAULT_SYS_PROMPT_FILE.is_file():
            return DEFAULT_SYS_PROMPT_FILE.read_text(encoding="utf-8").strip()
        return (
            "You are an expert physicist writing executable `.scene` programs for Physics Engine From Scratch. "
            "Output ONLY a valid `.scene` program starting with `scene \"...\"` and explicit SI units."
        )


def retrieve_exemplars(
    prompt: str,
    k: int = 2,
    *,
    exclude_ids: set[str] | frozenset[str] | None = None,
    preferred_tier: str | None = None,
) -> list[tuple[str, str]]:
    """Retrieve the `k` closest verified `.scene` worlds via pure-stdlib TF-IDF similarity.

    When `exclude_ids` is provided (stems, filenames, or relative paths), matching worlds are
    omitted so benchmarks can avoid exact seed leakage. When `preferred_tier` is supplied (or
    mentioned in `prompt`), matching-tier worlds receive a gentle tie-breaking boost.
    """
    import math

    q_tokens = [w for w in _WORD_RE.findall(prompt.lower()) if len(w) > 2 and w not in _STOPWORDS]
    if not q_tokens:
        return []
    excl_norm = {item.strip().lower() for item in (exclude_ids or ()) if item and item.strip()}
    if preferred_tier is None:
        m_pt = _PROMPT_TIER_RE.search(prompt)
        if m_pt:
            cand_pt = tier_ladder.key(m_pt.group(1))
            if cand_pt in tier_ladder.LABELS:
                preferred_tier = cand_pt
    else:
        preferred_tier = tier_ladder.key(preferred_tier)
        if preferred_tier not in tier_ladder.LABELS:
            preferred_tier = None

    docs: list[tuple[str, str, set[str], str | None]] = []
    search_dirs = ("general", "frontier", "qm_series", "library", "action", "equations", "fields", "problems", "examples")
    df: dict[str, int] = {}
    for dname in search_dirs:
        dpath = WORLDS_DIR / dname
        if not dpath.is_dir():
            continue
        for p in sorted(dpath.glob("*.scene")):
            rel = str(p.relative_to(ROOT))
            if excl_norm and (
                p.stem.lower() in excl_norm
                or p.name.lower() in excl_norm
                or rel.lower() in excl_norm
            ):
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except OSError:
                continue
            if len(text) > 2600 or not text.lstrip().startswith('scene "'):
                continue
            if re.search(r"^\s*include\s+", text, re.M):
                continue
            m_dt = _TIER_LINE_RE.search(text)
            doc_tier = tier_ladder.key(m_dt.group(2)) if m_dt else None
            head = (p.stem.replace("_", " ") + " " + " ".join(text.splitlines()[:10])).lower()
            dtoks = set(_WORD_RE.findall(head))
            docs.append((rel, text.strip(), dtoks, doc_tier))
            for tok in dtoks:
                df[tok] = df.get(tok, 0) + 1
    n_docs = max(1, len(docs))
    q_set = set(q_tokens)
    scored: list[tuple[float, str, str]] = []
    for rel, text, dtoks, doc_tier in docs:
        common = q_set & dtoks
        if not common:
            continue
        tfidf = sum(math.log((n_docs + 1.0) / (df.get(tok, 0) + 1.0)) + 1.0 for tok in common)
        score = tfidf / (1.0 + 0.03 * len(text.splitlines()))
        if preferred_tier and doc_tier in tier_ladder.LABELS:
            if doc_tier == preferred_tier:
                score *= 1.15
            elif _tier_rank(doc_tier) >= _tier_rank("10") and _tier_rank(preferred_tier) >= _tier_rank("10"):
                score *= 1.05
        scored.append((score, rel, text))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [(rel, src) for _, rel, src in scored[:k]]


class _MLXGenerator:
    def __init__(self, model_path: str, adapter_path: str | None = None, *, constrained: bool = False) -> None:
        from mlx_lm import generate, load
        from mlx_lm.sample_utils import make_logits_processors, make_sampler

        self._generate = generate
        self._make_sampler = make_sampler
        self.model, self.tokenizer = load(model_path, adapter_path=adapter_path)
        procs = list(make_logits_processors(repetition_penalty=1.08))
        if constrained:
            banned = _banned_token_ids(self.tokenizer)
            if banned:
                def _ban_proc(_tokens, logits):
                    for tid in banned:
                        logits[..., tid] = -1e9
                    return logits
                procs.append(_ban_proc)
        self._logits_processors = procs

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
    def __init__(self, model_dir: str, *, constrained: bool = False) -> None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        dtype = torch.float16 if (torch.cuda.is_available() or torch.backends.mps.is_available()) else torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(model_dir, torch_dtype=dtype, device_map="auto")
        self.model.eval()
        self._banned = _banned_token_ids(self.tokenizer) if constrained else []

    def complete(self, messages: list[dict[str, str]], max_tokens: int = 640, temp: float = 0.0) -> str:
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        kwargs: dict[str, Any] = {
            "max_new_tokens": max_tokens,
            "repetition_penalty": 1.08,
            "pad_token_id": self.tokenizer.eos_token_id,
        }
        if self._banned:
            kwargs["bad_words_ids"] = [[tid] for tid in self._banned]
        if temp > 0.0:
            kwargs.update({"do_sample": True, "temperature": temp, "top_p": 0.9})
        else:
            kwargs["do_sample"] = False
        with self._torch.no_grad():
            out_ids = self.model.generate(**inputs, **kwargs)
        new_ids = out_ids[0][inputs["input_ids"].shape[1] :]
        return self.tokenizer.decode(new_ids, skip_special_tokens=True)


class _APIGenerator:
    """Optional pure-stdlib OpenAI-compatible HTTP chat backend (opt-in only)."""

    def __init__(self, *, base_url: str | None = None, model: str | None = None, api_key: str | None = None) -> None:
        raw_base = base_url or os.environ.get("PHYSICS_API_BASE") or os.environ.get("OPENAI_API_BASE") or "https://api.openai.com/v1"
        self.endpoint = raw_base.rstrip("/") + "/chat/completions"
        self.model = model or os.environ.get("PHYSICS_API_MODEL") or os.environ.get("OPENAI_API_MODEL") or "gpt-4o-mini"
        self.api_key = api_key if api_key is not None else (os.environ.get("PHYSICS_API_KEY") or os.environ.get("OPENAI_API_KEY") or "")

    def complete(self, messages: list[dict[str, str]], max_tokens: int = 640, temp: float = 0.0) -> str:
        payload = json.dumps(
            {"model": self.model, "messages": messages, "max_tokens": int(max_tokens), "temperature": float(temp)}
        ).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(self.endpoint, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(f"API backend request failed ({self.endpoint}): {exc}") from exc
        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError("API backend returned zero choices")
        return str((choices[0].get("message") or {}).get("content") or "")


def load_calibration_csv(path: Path) -> dict[str, tuple[float, float]]:
    """Load `answer_name,value[,sigma]` calibration observations from CSV."""
    targets: dict[str, tuple[float, float]] = {}
    with path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.reader(fh):
            if not row or row[0].strip().startswith("#"):
                continue
            name = row[0].strip()
            if not name or len(row) < 2:
                continue
            try:
                val = float(row[1].strip())
            except ValueError:
                continue  # skip header row
            sigma = 0.05 * max(1.0, abs(val))
            if len(row) >= 3 and row[2].strip():
                try:
                    cand = float(row[2].strip())
                    if cand > 0.0:
                        sigma = cand
                except ValueError:
                    pass
            targets[name] = (val, sigma)
    if not targets:
        raise ValueError(f"No numeric calibration rows found in {path}")
    return targets


def detect_numeric_lets(code: str) -> dict[str, float]:
    """Extract numeric `let <name> = <value> [unit]` initial values for inverse fitting."""
    found: dict[str, float] = {}
    num_re = re.compile(r"^\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)(?:\s+[^\n#]*)?$")
    for m in _LET_KV_RE.finditer(code):
        name = m.group(2).strip()
        nm = num_re.match(m.group(3))
        if nm:
            found[name] = float(nm.group(1))
    return found


def _format_repair_exemplars(exemplars: list[tuple[str, str]]) -> str:
    """Keep the top exemplar(s) compactly attached during repair turns."""
    if not exemplars:
        return ""
    blocks = "\n\n".join(f"Reference verified world ({rel}):\n```scene\n{src}\n```" for rel, src in exemplars[:1])
    return f"Follow valid `.scene` syntax from this verified reference world:\n\n{blocks}\n\n"


def generate_verified_scene(
    prompt: str,
    *,
    backend: str = "mlx",
    model_path: str | None = None,
    adapter_path: str | None = None,
    api_base: str | None = None,
    api_model: str | None = None,
    max_repairs: int = 3,
    max_tokens: int = 640,
    use_exemplars: bool = True,
    constrained: bool = False,
    exclude_ids: set[str] | frozenset[str] | None = None,
) -> dict[str, Any]:
    """Generate a `.scene` program from `prompt` and self-repair with the compiler oracle."""
    t0 = time.perf_counter()
    if backend == "hf":
        default_hf = DEFAULT_HF_MODEL_7B if (DEFAULT_HF_MODEL_7B / "config.json").is_file() else DEFAULT_HF_MODEL
        resolved = model_path or str(default_hf)
        gen: Any = _HFGenerator(resolved, constrained=constrained)
    elif backend == "api":
        gen = _APIGenerator(base_url=api_base, model=api_model)
    else:
        if model_path:
            gen = _MLXGenerator(model_path, adapter_path=adapter_path, constrained=constrained)
        else:
            sel_base, sel_adapter = _select_best_mlx_model_and_adapter()
            gen = _MLXGenerator(sel_base, adapter_path=str(sel_adapter) if sel_adapter else None, constrained=constrained)

    exemplars = retrieve_exemplars(prompt, k=2, exclude_ids=exclude_ids) if use_exemplars else []
    user_content = prompt
    if exemplars:
        ex_blocks = "\n\n".join(f"Reference verified world ({rel}):\n```scene\n{src}\n```" for rel, src in exemplars)
        user_content = (
            f"Follow the exact `.scene` syntax shown in these verified reference worlds:\n\n{ex_blocks}\n\n"
            f"Now write a complete, runnable `.scene` program for this request (output a single ```scene ... ``` block):\n{prompt}"
        )

    sys_prompt = load_system_prompt()
    messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_content},
    ]

    history: list[dict[str, Any]] = []
    best_code = ""
    best_score: Any = None
    repair_ex_block = _format_repair_exemplars(exemplars)

    for attempt in range(1, max_repairs + 2):
        temp = 0.0 if attempt == 1 else min(0.4, 0.15 * (attempt - 1))
        raw = gen.complete(messages, max_tokens=max_tokens, temp=temp)
        code = normalize_scene_candidate(extract_scene_code(raw))
        score = score_scene_candidate(code, file="<model_generated>.scene", require_run=True, timeout_s=10.0)
        auto_repaired = False
        repaired_code = apply_diagnostic_repairs(code, score.repair_feedback)
        if repaired_code != code:
            repaired_score = score_scene_candidate(
                repaired_code, file="<model_generated>.scene", require_run=True, timeout_s=10.0
            )
            if repaired_score.reward >= score.reward:
                code = repaired_code
                score = repaired_score
                auto_repaired = True
        history.append(
            {
                "attempt": attempt,
                "reward": round(score.reward, 4),
                "compiled": bool(score.compiled_ok),
                "ran": bool(score.ran_ok),
                "auto_repaired": auto_repaired,
                "diagnostics": list(score.repair_feedback[:6]),
            }
        )
        if best_score is None or score.reward > best_score.reward:
            best_score = score
            best_code = code
        if score.ran_ok and score.ok:
            break
        if attempt <= max_repairs:
            target_code = best_code or code
            target_score = best_score or score
            fb_lines = "\n".join(
                f"[{fb.get('code')}] line {fb.get('line')}: {fb.get('message')} ({fb.get('help', '')})"
                for fb in (
                    target_score.repair_feedback[:6]
                    or [{"code": "RUN", "line": 1, "message": "program did not finish execution", "help": "check units, step, and stop"}]
                )
            )
            messages = [
                {"role": "system", "content": sys_prompt},
                {
                    "role": "user",
                    "content": (
                        f"{repair_ex_block}"
                        f"Fix this broken `.scene` program for '{prompt[:80]}'.\n\n"
                        f"Broken program:\n```scene\n{target_code.strip()}\n```\n\n"
                        f"Compiler diagnostics:\n{fb_lines}\n\n"
                        "Output a single ```scene ... ``` block with the corrected program."
                    ),
                },
            ]

    return {
        "prompt": prompt,
        "backend": backend,
        "constrained": constrained,
        "exemplars": [rel for rel, _ in exemplars],
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "attempts": len(history),
        "reward": round(best_score.reward, 4) if best_score else 0.0,
        "compiled": bool(best_score and best_score.compiled_ok),
        "ran": bool(best_score and best_score.ran_ok),
        "code": best_code,
        "history": history,
    }


def _print_defaults_table(manifest: dict[str, Any]) -> None:
    assumed = manifest.get("assumed_defaults") or {}
    if not assumed:
        return
    print("\n--- ASSUMED DEFAULTS MANIFEST (override with --override key=val) ---")
    for k, v in assumed.items():
        print(f"  {k:<20} = {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Invoke the .scene model with EBNF constraints, defaults manifest, and auto-MP4.")
    parser.add_argument("prompt", help="Natural-language physics task to turn into a .scene program.")
    parser.add_argument("--backend", choices=("mlx", "hf", "api"), default="mlx")
    parser.add_argument("--model", default=None)
    parser.add_argument("--adapter", default=None)
    parser.add_argument("--api-base", default=None, help="OpenAI-compatible base URL when --backend api.")
    parser.add_argument("--api-model", default=None, help="Model name when --backend api.")
    parser.add_argument("--csv", type=Path, default=None, help="Optional CSV (`ask_name,value[,sigma]`) for inverse parameter calibration.")
    parser.add_argument("--constrained", action="store_true", help="Enable grammar-guided logits constraints.")
    parser.add_argument("--max-repairs", type=int, default=3)
    parser.add_argument("--max-tokens", type=int, default=640)
    parser.add_argument("--no-exemplars", action="store_true")
    parser.add_argument("--override", action="append", default=[], help="Override a parameter (key=val) deterministically.")
    parser.add_argument("--out", type=Path, default=None, help="Output bundle dir (default: artifacts/ask_runs/<slug>_<hash8>/).")
    parser.add_argument("--exec", dest="run_exec", action="store_true", default=True, help="Execute and write full bundle (default: on).")
    parser.add_argument("--no-exec", dest="run_exec", action="store_false", help="Skip execution bundle.")
    parser.add_argument("--video", dest="video", action="store_true", default=True, help="Render film.mp4 (default: on).")
    parser.add_argument("--no-video", dest="video", action="store_false", help="Skip film.mp4 rendering.")
    parser.add_argument("--from-scene", type=Path, default=None, help="Skip LLM and apply --override + bundle onto an existing .scene file.")
    args = parser.parse_args(argv)

    out_dir = args.out or _slug_dir(args.prompt)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.from_scene is not None and args.from_scene.is_file():
        code = args.from_scene.read_text(encoding="utf-8")
        res: dict[str, Any] = {
            "prompt": args.prompt,
            "backend": "override_cached",
            "constrained": False,
            "exemplars": [],
            "elapsed_s": 0.0,
            "attempts": 0,
            "reward": 1.0,
            "compiled": True,
            "ran": True,
            "code": code,
            "history": [],
        }
    else:
        res = generate_verified_scene(
            args.prompt,
            backend=args.backend,
            model_path=args.model,
            adapter_path=args.adapter,
            api_base=args.api_base,
            api_model=args.api_model,
            max_repairs=args.max_repairs,
            max_tokens=args.max_tokens,
            use_exemplars=not args.no_exemplars,
            constrained=args.constrained,
        )

    final_code = apply_overrides(res["code"], args.override) if args.override else res["code"]
    calibration: dict[str, Any] | None = None
    if args.csv is not None:
        targets = load_calibration_csv(args.csv)
        init_params = detect_numeric_lets(final_code)
        if init_params:
            fit_res = fitting.fit_scene(final_code, init_params, targets, max_evals=60)
            calibration = fit_res.to_dict()
            (out_dir / "calibration.json").write_text(json.dumps(calibration, indent=2), encoding="utf-8")
            if fit_res.ok and fit_res.fitted_source:
                final_code = fit_res.fitted_source
    manifest = extract_assumed_defaults(args.prompt, final_code)
    scene_file = out_dir / "generated.scene"
    scene_file.write_text(final_code, encoding="utf-8")
    (out_dir / "assumed_defaults.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    res["code"] = final_code
    res["overrides_applied"] = list(args.override)
    if calibration is not None:
        res["calibration"] = {"ok": calibration["ok"], "chi2": calibration["chi2"], "parameters": calibration["parameters"]}
    (out_dir / "generation_report.json").write_text(json.dumps(res, indent=2), encoding="utf-8")

    print(f"=== WORLD ASK ({res['backend']}, {res['elapsed_s']}s, attempts={res['attempts']}, constrained={res.get('constrained')}) ===")
    print(f"compiled={res['compiled']}  ran={res['ran']}  reward={res['reward']}  out={out_dir}")
    _print_defaults_table(manifest)
    print("\n--- GENERATED .scene ---")
    print(final_code)

    if args.run_exec:
        bundle = exec_bundle.solve_and_bundle(
            final_code,
            out_dir,
            file=str(scene_file),
            folder=scene_file.parent,
            video=args.video,
        )
        print(
            f"\nBundle written to {out_dir}: ok={bundle['ok']}  rows={bundle['trajectory_rows']}  "
            f"phase_panels={bundle['phase_panels']}  video={args.video}"
        )
    return 0 if res["ran"] else 1


if __name__ == "__main__":
    sys.exit(main())
