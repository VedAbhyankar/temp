"""Build exhaustive Project Atlas, Worlds Judge, AI Model Lab, and Films metadata for `docs/site/`.

Collects a compact, fast-loading structured inventory of EVERY project asset (directories, core
packages, `.scene` worlds, judge verdicts across all 7 stages + phase diagrams + MP4 videos,
trained `.safetensors`/LoRA model locations & benchmarks, empirical datasets, monograph chapters,
packaging, WASM, Docker, MCP, and VS Code extension) so the Project Explorer makes it effortless
to find where anything lives and which script runs it.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
JUDGE_REPORT_PATH = ROOT / "artifacts" / "judge_report.json"
CORPUS_REPORT_PATH = ROOT / "artifacts" / "training_corpus" / "CORPUS_REPORT.json"
CORPUS_SUMMARY_PATH = ROOT / "artifacts" / "training_corpus" / "corpus_summary.json"
EVAL_BEFORE_PATH = ROOT / "artifacts" / "models" / "scene-coder-3b-lora" / "eval_before.json"
EVAL_AFTER_PATH = ROOT / "artifacts" / "models" / "scene-coder-3b-lora" / "eval_after.json"


def _count_files(path: Path, glob: str = "*") -> int:
    if not path.exists():
        return 0
    return sum(1 for p in path.rglob(glob) if p.is_file() and "__pycache__" not in p.parts)


def _dir_size_mb(path: Path) -> float:
    if not path.exists():
        return 0.0
    total = 0
    for p in path.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts:
            try:
                total += p.stat().st_size
            except OSError:
                pass
    return round(total / (1024 * 1024), 2)


def _read_json_safe(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def build_atlas_data() -> dict[str, Any]:
    """Assemble the complete repository & artifact atlas for the Project Explorer."""
    atlas_entries: list[dict[str, Any]] = [
        {
            "group": "Core Engine",
            "name": "Mathematics Kernel",
            "path": "mathematics/",
            "summary": "Outward-rounded binary64 Quantity intervals, 6D SI dimensions, decide() (A0.11), enforce() (A0.49), nested dual AD, symbolic trees, linear/spectral algebra, Radau IIA, Lohner QR.",
            "stats": f"{_count_files(ROOT / 'mathematics', '*.py')} .py files",
            "scripts": ["tools/test.sh tests/test_architecture.py"],
            "cmd": "python3 -c \"import mathematics.core.quantity as q; print(q.Quantity)\"",
        },
        {
            "group": "Core Engine",
            "name": "Physics Laws & Assumptions",
            "path": "physics/",
            "summary": "Stateless physical laws from Tier 0 kinematics to Tier 19 stellar structure, two-axis Theory Tree (physics/theories/), and registered A<tier>.<n> assumption catalog (physics/assumptions/).",
            "stats": f"{_count_files(ROOT / 'physics', '*.py')} .py files",
            "scripts": ["tools/assumptions_table.py"],
            "cmd": "python3 tools/assumptions_table.py --check",
        },
        {
            "group": "Core Engine",
            "name": "Simulation, Compiler & General Solvers",
            "path": "simulation/",
            "summary": "100% pure-Python general solvers wired into .scene (including 2D/3D/4D XPBD mesh dynamics via mesh_world), 8-stage .scene compiler with static SI checks (E409, e0cb7cd97), C99/OpenMP/GPU/FMU codegen (implicit-midpoint pe_step, yoshida4, full watch stop), full float64 uq_scene precision (2960859a6), 3+1 BSSN numrel, cited empirical datasets, and opt-in presets.",
            "stats": f"{_count_files(ROOT / 'simulation', '*.py')} .py files",
            "scripts": ["tools/world.py", "tools/run_preset.py"],
            "cmd": "python3 tools/world.py exec worlds/general/ROD_PENDULUM.scene --out artifacts/demo --no-video",
        },
        {
            "group": "Core Engine",
            "name": "2D/3D/4D XPBD Mesh Dynamics & OpenUSD",
            "path": "simulation/solvers/mesh_dynamics.py  |  simulation/language/codegen/mesh_c_emitter.py",
            "summary": "ClothMesh3D, TetMesh3D, tri2d, and 4D SO(4) Mesh4D.tesseract XPBD solvers wired to the .scene mesh_world construct (A10.38), graph-colored race-free OpenMP C99 emitter, and pure-ASCII OpenUSD (#usda 1.0) exporter (world export-usd) for Blender/Unreal/Houdini.",
            "stats": "2D/3D/4D XPBD + OpenMP C99 + .usda",
            "scripts": ["simulation/solvers/mesh_dynamics.py", "simulation/language/codegen/mesh_c_emitter.py", "simulation/api/exporters.py"],
            "cmd": "world export-usd worlds/general/KEPLER_ORBIT.scene --out out/kepler.usda",
        },
        {
            "group": "Core Engine",
            "name": "Public Python SDK & Wheel",
            "path": "physics_engine/  |  dist/physics_engine-0.2.0-py3-none-any.whl",
            "summary": "Zero-dependency pure-Python wheel (6.6 MB) and facade exposing run_file, sweep_scene, fit_scene, optimize_scene, uq_scene (full float64 precision), certify_scene (ASME V&V 20), export_fmu_bundle, export_usda_scene, compare_universes, assumption_space_graph, WorldState/WorldRunner, and CSV/.npy/.vtk exporters.",
            "stats": "1 facade + 6.6 MB zero-dep wheel",
            "scripts": ["pyproject.toml"],
            "cmd": "pip install dist/physics_engine-0.2.0-py3-none-any.whl",
        },
        {
            "group": "Core Engine",
            "name": "Apples-to-Apples Production Benchmarks",
            "path": "docs/site/benchmarks.html",
            "summary": "Measured Apple M1 Pro head-to-head benchmarks against Docker dolfinx 0.12.0 (PETSc 3.26.1), Docker OpenFOAM v2512 (icoFoam and acousticFoam), QuTiP 5.3.1, MuJoCo 4.2.0, scikit-fem 13.1.0, SciPy 1.17.1, and SymPy 1.14.0 across 10 verticals, plus post-0.2.0 fixes (e0cb7cd97, 2960859a6) and open gaps.",
            "stats": "10 verticals (1.22-2.02 MB C99 RSS)",
            "scripts": ["tools/docs_site/benchmarks_page.py", "tools/build_docs.py"],
            "cmd": "python3 tools/build_docs.py && python3 tools/build_docs.py --check",
        },
        {
            "group": "Worlds & Experiments",
            "name": "Declarative .scene World Library & Unified Mirror",
            "path": "worlds/  |  artifacts/worlds/",
            "summary": "1,113 standalone executable worlds mirrored in unified artifacts/worlds/ bundles (+20 part libraries) with 1,004 fresh ffprobe-passing MP4 renders across tier0..tier7, general, films, book, and library.",
            "stats": f"{_count_files(ROOT / 'worlds', '*.scene')} .scene files | 1,113 mirrored (1,004 MP4s)",
            "scripts": ["tools/scene_tools/build_all_bundles.py", "tools/language/judge_scenes.py", "tools/world.py"],
            "cmd": "python3 tools/language/judge_scenes.py --timeout 8 --workers 8",
        },
        {
            "group": "Worlds & Experiments",
            "name": "Cited Empirical Datasets",
            "path": "simulation/datasets/",
            "summary": "Primary-source experimental records with standard uncertainties (A0.40) across mechanics, astronomy, electromagnetism, optics, thermodynamics, quantum, nuclear, and cosmology (3-sigma agree / 5-sigma disagree).",
            "stats": f"{_count_files(ROOT / 'simulation' / 'datasets')} dataset files",
            "scripts": ["tools/run_preset.py"],
            "cmd": "python3 tools/run_preset.py --list | head -n 30",
        },
        {
            "group": "AI Model & Training",
            "name": "Fused Hugging Face .safetensors Model",
            "path": "artifacts/models/scene-coder-3b-hf/",
            "summary": "Standalone dequantized fp16/bf16 Qwen2.5-Coder-3B Hugging Face checkpoint (qwen2, 36 layers, 2048 hidden, 151,665 vocab) loadable in standard PyTorch transformers, vLLM, MLX, or GGUF.",
            "stats": f"{_dir_size_mb(ROOT / 'artifacts' / 'models' / 'scene-coder-3b-hf')} MB (.safetensors)",
            "scripts": ["tools/language/ask_model.py", "tools/language/train_mlx_scene_coder.py"],
            "cmd": ".venv-mlx/bin/python tools/language/ask_model.py \"Simulate a damped harmonic oscillator\" --backend mlx --model artifacts/models/scene-coder-3b-hf --out artifacts/model_demo --exec",
        },
        {
            "group": "AI Model & Training",
            "name": "Apple Silicon MLX QLoRA Adapter & Evals",
            "path": "artifacts/models/scene-coder-3b-lora/",
            "summary": "4-bit QLoRA adapter (rank 16, scale 32, 16 layers) trained on Apple Silicon GPU plus before/after stratified compiler-verified evaluation reports (eval_before.json, eval_after.json).",
            "stats": f"{_dir_size_mb(ROOT / 'artifacts' / 'models' / 'scene-coder-3b-lora')} MB",
            "scripts": ["tools/language/train_mlx_scene_coder.py", "tools/language/eval_scene_model.py"],
            "cmd": ".venv-mlx/bin/python tools/language/train_mlx_scene_coder.py --stage train --iters 2000",
        },
        {
            "group": "AI Model & Training",
            "name": "Verified SFT + Self-Repair + RLVR Corpus",
            "path": "artifacts/training_corpus/",
            "summary": "Live-verified, physics-consistent + phase-graded frozen corpus (784 live-consistent seeds, exact 70/30 general/granular split, formal/assumed-defaults/stage-scaffold/mutated SFT + 12-class compiler self-repair + 664 RLVR tasks + leakage-free 120-task benchmark, SHA-256 locked in CORPUS_REPORT.json).",
            "stats": f"{_dir_size_mb(ROOT / 'artifacts' / 'training_corpus')} MB (frozen CORPUS_REPORT.json)",
            "scripts": ["tools/language/build_master_corpus.py", "tools/language/train_mlx_scene_coder.py"],
            "cmd": "python3 tools/language/build_master_corpus.py --out artifacts/training_corpus --workers 8 --mutations 2",
        },
        {
            "group": "Films & Visualization",
            "name": "Long-Form Multi-Act HD Cinema Suite (45-60 s)",
            "path": "artifacts/films/  |  tools/film_scripts/  |  tools/figures_cli/render_longform_cinema.py  |  viz/film/",
            "summary": "8 clean films in artifacts/films/ including 45-60 s multi-act HD productions (LONGFORM_3D_4D_MESH_INTERACTION with scene.usda, LONGFORM_FOUR_SCALES_FRONTIER_OPUS 60 s / 1,800 frames, LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD 45 s / 1,350 frames, LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER 45 s with muxed PCM WAV audio, plus FALLING_SLINKY, SLINKY_WITH_WEIGHT, STIRLING_ENGINE, and MAGNETISM_IS_RELATIVITY). CLI accepts --duration SEC.",
            "stats": "8 clean films (45-60 s multi-act HD + --duration SEC)",
            "scripts": ["tools/figures_cli/render_longform_cinema.py", "tools/figures_cli/film.py", "tools/film_scripts/", "tools/scene_tools/exec.py", "tools/language/judge_scenes.py"],
            "cmd": "python3 tools/world.py exec worlds/films/MESH_3D_4D_INTERACTION.scene --duration 45 --out out/mesh_film",
        },
        {
            "group": "Films & Visualization",
            "name": "PySide6 Interactive Desktop Sandbox",
            "path": "viz/",
            "summary": "Presentation-only desktop simulator with 2D/3D OpenGL views, phase portraits, live assumption bending controls, and 60 fps film export. Zero imports from mathematics/ or physics/.",
            "stats": f"{_count_files(ROOT / 'viz', '*.py')} .py files",
            "scripts": ["viz/app.py", "tools/world.py"],
            "cmd": "/opt/anaconda3/envs/physics-engine/bin/python -m viz",
        },
        {
            "group": "Product Surfaces",
            "name": "Zero-Server WebAssembly Studio (Pyodide)",
            "path": "web/wasm/",
            "summary": "Browser-side Pyodide studio bundling the pure-Python wheel and 53 curated worlds (including 3D Maxwell, GPE, Lindblad, elasticity, MHD/Vlasov, vibro-acoustics, and discrete-continuous bridges). Compiles, solves, plots phase diagrams, and runs interactive canvas animation with zero backend server.",
            "stats": f"{_count_files(ROOT / 'web' / 'wasm')} files (53 examples)",
            "scripts": ["tools/build_wasm_app.py"],
            "cmd": "python3 tools/build_wasm_app.py && python3 -m http.server 8090 --directory web/wasm",
        },
        {
            "group": "Product Surfaces",
            "name": "Browser Workbench, REST API & Docker",
            "path": "web/workbench/  |  Dockerfile  |  docker-compose.yml",
            "summary": "Live web workbench streaming binary PES1 trajectories, stage diagnostics, and phase diagrams over local HTTP or containerized Docker Compose.",
            "stats": "Workbench HTML + Docker stack",
            "scripts": ["simulation/api/server.py"],
            "cmd": "docker compose up --build",
        },
        {
            "group": "Product Surfaces",
            "name": "MCP Server & VS Code Language Extension",
            "path": "simulation/api/mcp_server.py  |  editors/vscode-scene/",
            "summary": "Stdio JSON-RPC 2.0 Model Context Protocol server (`physics-mcp`) exposing compile, run, verify, phase, and assumption-bend tools to AI agents, plus a VS Code extension with TextMate syntax highlighting and snippets for .scene files.",
            "stats": "MCP server + 5 VS Code extension files",
            "scripts": ["simulation/api/mcp_server.py"],
            "cmd": "python3 -m simulation.api.mcp_server",
        },
        {
            "group": "Book & Documentation",
            "name": "Graduate+ Monograph (HTML + LaTeX)",
            "path": "docs/book/",
            "summary": "Self-contained graduate textbook (61 HTML pages: Prologues 1-2, Chapters 03-45 with 1:1 engine-computed SVG figures, Interludes A-F, Appendices A-C, Epilogue, Glossary, Bibliography, Index, plus docs/book/latex/volume1.tex) backed by live pure-Python solvers.",
            "stats": f"{_count_files(ROOT / 'docs' / 'book', '*.html')} HTML pages + LaTeX",
            "scripts": ["tools/build_book.py", "tools/book_latex.py"],
            "cmd": "python3 tools/build_book.py --check --jobs 8 --cache",
        },
        {
            "group": "Book & Documentation",
            "name": "Volume II: Genesis of Quantum Mechanics",
            "path": "docs/book_qm/  |  worlds/book/  |  artifacts/films/qm_series/",
            "summary": "18-chapter companion monograph distilled from 38 historical lectures (113,271 words ingested), with 47 numbered equations, 18 live solver-computed SVG figures, 40/40 verified .scene worlds, and 6 1080p OpenGL companion films.",
            "stats": f"{_count_files(ROOT / 'docs' / 'book_qm', '*.html')} HTML pages + 40 worlds + 6 films",
            "scripts": ["tools/build_book.py", "tools/book/ingest_qm_transcripts.py", "tools/scene_tools/render_qm_films.py"],
            "cmd": "python3 tools/build_book.py --src docs/book_qm/src --out docs/book_qm --check --jobs 1",
        },
        {
            "group": "Films & Visualization",
            "name": "Long-Form 3D OpenGL Flagship Cinema (1080p60 HDR)",
            "path": "worlds/films/  |  artifacts/films/flagships/  |  viz/film/mesh_cinema.py",
            "summary": "Declarative `.scene`-driven 3D OpenGL 4.1 HDR cinema rendered straight from compiled Scene objects via `world render` (`layout field3d` / `layout space`): vibro-acoustics with real muxed PCM WAV audio, Navier-Stokes vorticity cavity, split-world skyscraper TMD, 3D orbital slingshot, 3D Drude Maxwell FDTD, 2D GPE + Lindblad Bloch qubit, discrete-continuum lattice bridge, seismic P/S waves, and 3+1 BSSN black-hole lapse collapse.",
            "stats": "1920x1080@60fps (36-45 s each, zero one-off scripts)",
            "scripts": ["tools/world.py", "viz/film/mesh_cinema.py"],
            "cmd": "QT_QPA_PLATFORM=offscreen /opt/anaconda3/envs/physics-engine/bin/python tools/world.py render worlds/films/CONCERT_HALL_ACOUSTIC_BAFFLES.scene --out artifacts/films/flagships/CONCERT_HALL_ACOUSTIC_BAFFLES",
        },
        {
            "group": "AI Model & Training",
            "name": "Detached Resumable SFT + RLVR/GRPO Pipeline",
            "path": "tools/language/launch_detached_training.py  |  train_rlvr_grpo.py",
            "summary": "Session-independent Apple Silicon MLX training daemon running masked-prompt QLoRA SFT (1,500 iters, rank 32, all 36 layers, cosine LR) -> compiler+phase GRPO/RLVR (120 steps, G=4) -> standalone .safetensors fusion -> 120-task benchmark eval.",
            "stats": "start / status / logs / stop daemon",
            "scripts": ["tools/language/launch_detached_training.py", "tools/language/train_rlvr_grpo.py"],
            "cmd": "python3 tools/language/launch_detached_training.py status",
        },
        {
            "group": "Book & Documentation",
            "name": "Language Spec, Portal, Guides & Lab",
            "path": "docs/site/  |  docs/language/  |  docs/project/  |  docs/guides/  |  docs/notes/  |  docs/lab/",
            "summary": "Graphical docs portal (docs/site/), 9-chapter tutorial and formal EBNF spec (docs/language/), governing GOAL.md & 1,197-file dependency graph (docs/project/), binding guides (docs/guides/), tier notes & assumption tables (docs/notes/).",
            "stats": f"{_count_files(ROOT / 'docs')} total doc files",
            "scripts": ["tools/build_docs.py", "tools/dep_graph.py", "tools/language_stages.py", "tools/style.py"],
            "cmd": "python3 tools/build_docs.py --check && python3 tools/dep_graph.py --check && python3 tools/style.py scan",
        },
    ]

    # Compact worlds judge data (from artifacts/judge_report.json when available)
    judge = _read_json_safe(JUDGE_REPORT_PATH)
    worlds_rows: list[list[Any]] = []
    judge_summary: dict[str, Any] = {
        "available": bool(judge),
        "generated_at": judge.get("generated_at", ""),
        "scenes_total": judge.get("scenes_total", 0),
        "verdict_counts": judge.get("verdict_counts", {}),
        "phase_counts": judge.get("phase_counts", {}),
        "by_category": judge.get("by_category", {}),
        "videos_total": judge.get("videos_total", 0),
        "video_verdict_counts": judge.get("video_verdict_counts", {}),
    }
    for s in judge.get("scenes", ()):
        st = s.get("stages", {})
        stage_bits = "".join(
            "1" if st.get(k, {}).get("ok") else "0"
            for k in ("lex", "parse", "link", "check", "lower", "emit", "run")
        )
        out = s.get("outputs", {})
        ph = s.get("phase", {})
        sample_ans = ""
        ans_list = out.get("sample_answers") or []
        if ans_list:
            a0 = ans_list[0]
            val = a0.get("nominal", a0.get("text", ""))
            if isinstance(val, float):
                val = f"{val:.4g}"
            sample_ans = f"{a0.get('label', '')}={val}"[:46]
        # Compact positional array:
        # [path, category, verdict, solver_kind, stage_bits, frames, answers, phase_status, phase_panels, phase_span, elapsed_ms, sample_ans, reason]
        worlds_rows.append(
            [
                s.get("path", ""),
                s.get("category", ""),
                s.get("verdict", ""),
                out.get("solver_kind", ""),
                stage_bits,
                int(out.get("frames_count", 0)),
                int(out.get("answers_count", 0)),
                ph.get("status", "NONE"),
                int(ph.get("panels", 0)),
                float(ph.get("max_pixel_span", 0.0)),
                float(s.get("elapsed_ms", 0.0)),
                sample_ans,
                str(s.get("reason", ""))[:90],
            ]
        )

    videos = judge.get("videos", [])

    # Model & corpus metadata
    corpus = _read_json_safe(CORPUS_REPORT_PATH) or _read_json_safe(CORPUS_SUMMARY_PATH)
    eval_before = _read_json_safe(EVAL_BEFORE_PATH)
    eval_after = _read_json_safe(EVAL_AFTER_PATH)
    model_info = {
        "hf_dir": "artifacts/models/scene-coder-3b-hf/",
        "hf_size_mb": _dir_size_mb(ROOT / "artifacts" / "models" / "scene-coder-3b-hf"),
        "lora_dir": "artifacts/models/scene-coder-3b-lora/",
        "lora_size_mb": _dir_size_mb(ROOT / "artifacts" / "models" / "scene-coder-3b-lora"),
        "corpus_dir": "artifacts/training_corpus/",
        "corpus_counts": corpus.get("counts", {}),
        "eval_before": {
            "compile_at_1": eval_before.get("compile_at_1", 0.0),
            "compile_at_repair2": eval_before.get("compile_at_repair2", 0.0),
            "run_at_1": eval_before.get("run_at_1", 0.0),
            "mean_reward": eval_before.get("mean_reward", 0.0),
            "mean_reward_repair2": eval_before.get("mean_reward_repair2", 0.0),
        },
        "eval_after": {
            "compile_at_1": eval_after.get("compile_at_1", 0.0),
            "compile_at_repair2": eval_after.get("compile_at_repair2", 0.0),
            "run_at_1": eval_after.get("run_at_1", 0.0),
            "mean_reward": eval_after.get("mean_reward", 0.0),
            "mean_reward_repair2": eval_after.get("mean_reward_repair2", 0.0),
        },
        "scripts": [
            ("tools/language/ask_model.py", "Turnkey CLI & sample script: invoke MLX or HF .safetensors model with exemplar grounding + compiler self-repair + exec bundle."),
            ("tools/language/train_mlx_scene_coder.py", "End-to-end Apple Silicon QLoRA training, before/after eval, and `fuse-hf` standalone .safetensors export."),
            ("tools/language/build_training_corpus.py", "Compiles all worlds into verified SFT, parameter-mutated, self-repair, and RLVR JSONL records."),
            ("tools/language/eval_scene_model.py", "Deterministic compiler/solver oracle scorer computing pass@1, repair@2, and mean reward."),
            ("tools/language/judge_scenes.py", "Exhaustive 7-stage compiler, numerical output, phase-space SVG, and MP4 video quality judge."),
            ("tools/language/generate_massive_scenes.py", "Parametric generator for 220 live-verified cross-domain worlds in worlds/library/."),
        ],
    }

    return {
        "atlas": atlas_entries,
        "judge_summary": judge_summary,
        "worlds": worlds_rows,
        "videos": videos,
        "model": model_info,
    }
