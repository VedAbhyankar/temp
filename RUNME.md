# RUNME — Granular Execution & Operations Guide

Exact commands to install, solve, visualize, render cinema, build packages, run verification gates, and train/run
the `.scene` language model.

## 1. Install & Build the Standalone Pure-Python Wheel

Core compilation, solving, CLI (`world`), and MCP (`physics-mcp`) require Python 3.11+ standard library only.

```bash
# Editable install (core pure-Python stdlib)
pip install -e .

# Full local dev & PySide6 visualization environment
pip install -e ".[viz,dev]"

# Build a zero-dependency distributable wheel into dist/
uv build --wheel --out-dir dist
pip install dist/physics_engine-0.2.0-py3-none-any.whl
```

## 2. Turnkey `.scene` Execution (`world` CLI)

```bash
# One-command compile + solve + CSV + mandatory phase.svg + player.html + MP4 (when Qt/ffmpeg exist)
world exec worlds/frontier/FRONTIER_LORENZ_ATTRACTOR.scene --out out/lorenz
world exec worlds/frontier/FRONTIER_NAVIER_STOKES_CAVITY.scene --out out/cavity --no-video

# Individual compiler and solver stages
world check worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene
world run worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene --json
world run worlds/action/ROD_PENDULUM.scene --backend emitted-py
world phase worlds/frontier/FRONTIER_LORENZ_ATTRACTOR.scene --out out/lorenz_phase.svg
world principles worlds/action/KEPLER_ORBIT.scene
world theory worlds/action/PROBE_PAST_POINT_THREE_C.scene --map
world emit worlds/action/ROD_PENDULUM.scene --target python
```

## 3. Sweeps, Inverse Fitting & Universe Bending

```bash
# Parameter or step-size convergence sweep with CSV export
world sweep worlds/action/DAMPED_OSCILLATOR.scene \
  --param step --values "0.004 s,0.002 s,0.001 s" --csv out/sweep.csv

# Fit `let` parameters against target observations with covariance uncertainties
world fit worlds/frontier/FRONTIER_SHOCK_ABSORBER_CRITICAL.scene \
  --param k_coil=9500:5000:15000 --target final_z=0.005:0.001 --json

# Compare Our Universe vs a Bent/Lifted Universe (initial or mid-run bends)
world compare-universe worlds/action/KEPLER_ORBIT.scene --bend A5.3=3 --json
world assumption-space --json

# Inspect registered A<tier>.<n> assumptions and 122 empirical datasets
world assumptions --id A0.7
world datasets --query hydrogen
world verify worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene --conservation
```

## 4. Python SDK (`import physics_engine as pe`)

```python
import physics_engine as pe

src = open("worlds/frontier/FRONTIER_HELIUM_HARTREE_FOCK.scene").read()
res = pe.run_scene(src)
print(res.ok, res.answers)

# Mandatory phase-space SVG (returns diagnostic fault SVG on broken input)
ph = pe.phase_svg(src)
open("out/helium_phase.svg", "w").write(ph["svg"])

# Turnkey bundle export (solution.json, trajectory.csv, phase.svg, player.html)
bundle = pe.solve_and_bundle(src, "out/helium", video=False)

# Direct general pure-Python solver calls
fluid = pe.FluidProjection2D(nx=24, ny=24, nu=0.02, boundary="cavity", lid_velocity=1.0)
fluid.advance(0.2, dt=0.01)
print("enstrophy:", fluid.enstrophy(), "div:", fluid.max_divergence())
```

## 5. Interactive UIs: Workbench, Zero-Server WebAssembly Studio, Desktop & VS Code

```bash
# Local HTTP Browser Workbench (streams binary PES1 trajectories at http://127.0.0.1:8765/)
world serve --host 127.0.0.1 --port 8765

# Zero-Server Pyodide WebAssembly Studio (loads dist/physics_engine-*.whl directly in browser)
python3 tools/build_wasm_app.py
python3 -m http.server 8080 --directory web/wasm
# Open http://127.0.0.1:8080/index.html

# PySide6 interactive desktop sandbox
python3 -m viz

# VS Code `.scene` extension (syntax highlighting + snippets)
cp -r editors/vscode-scene ~/.vscode/extensions/physics-engine-scene-0.2.0
```

## 6. Cinema & Multi-Layout Video Rendering

Requires PySide6 and `ffmpeg` (uses `/opt/anaconda3/envs/physics-engine/bin/python` on this machine).

```bash
# Render any `.scene` film (2D plane, 3D OpenGL space, or Dirac levels)
python3 tools/world.py render worlds/films/CINEMA_3D_SOLAR_GRAVITY_WELL.scene \
  --out artifacts/films/cinema/SOLAR --size 1280x720 --fps 30

# Render advanced showcase layouts (3D magnetic mirror, Dirac alpha sweep)
python3 tools/world.py render worlds/showcase/MAGNETIC_BOTTLE.scene --out artifacts/films/cinema/MAGNETIC_BOTTLE --size 1280x720 --fps 30
python3 tools/world.py render worlds/showcase/A_CHANGED_ALPHA.scene --out artifacts/films/cinema/A_CHANGED_ALPHA --size 1280x720 --fps 30

# Render scientific dark-theme layouts (Stirling heat engine, Lienard-Wiechert retarded light)
python3 tools/figures_cli/film.py films/stirling.py --out artifacts/films/cinema/STIRLING_ENGINE
python3 tools/figures_cli/film.py films/pair_light.py --out artifacts/films/cinema/PAIR_LIGHT

# Render all 12 FLAGSHIP_*.scene worlds in parallel
python3 tools/figures_cli/render_film_gallery.py --flagship --jobs 4 --size 1280x720 --fps 30
```

## 7. Docker & MCP Server

```bash
# Build and run Browser Workbench on port 8765
docker compose up --build

# Run one-off turnkey `world exec` inside the container
docker compose --profile cli run --rm exec

# Start stdio JSON-RPC 2.0 Model Context Protocol server
physics-mcp
```

## 8. Monograph, Documentation Portal & Verification Gates

```bash
# Scoped tests (never run full pytest without scope; full suite takes 13+ CPU hours)
tools/test.sh tests/test_architecture.py tests/test_style.py tests/test_exec_and_frontier.py

# Style and dependency-graph gates (must report 0 hits and 0 SCCs)
python3 tools/style.py scan
python3 tools/dep_graph.py --check

# Exhaustive 7-stage compiler, numerical output, phase-space SVG, and MP4 video judge (all 778 worlds + 17 MP4s)
python3 tools/language/judge_scenes.py --timeout 8 --workers 8 --out artifacts/judge_report.json

# Rebuild and check 53-page HTML monograph + LaTeX Volume I + 9-page docs portal (incl. 5-tab Project Explorer)
python3 tools/build_book.py --jobs 8 --cache
python3 tools/build_book.py --check --jobs 8 --cache
python3 tools/book_latex.py
python3 tools/build_docs.py
python3 tools/build_docs.py --check
```

## 9. Domain AI Model Pipeline (Invoke, Corpus, MLX QLoRA & Hugging Face Transformers)

Model training and inference run in an isolated gitignored `.venv-mlx` (or any PyTorch `transformers` environment) so the core engine keeps zero third-party numeric deps.

```bash
# 0. Turnkey sample: ask the fused .safetensors model to generate, repair, and solve a .scene world
.venv-mlx/bin/python tools/language/ask_model.py \
  "Simulate a 1D underdamped harmonic oscillator with coordinate x, mass 1 kg, stiffness 16 N/m, damping 0.4 kg/s, initial displacement 1 m for 4 s" \
  --backend mlx --model artifacts/models/scene-coder-3b-hf \
  --out artifacts/model_demo --exec

# Same via standard PyTorch Hugging Face Transformers (.safetensors, CPU / MPS / CUDA)
python3 tools/language/ask_model.py "Simulate a simple pendulum..." \
  --backend hf --model artifacts/models/scene-coder-3b-hf \
  --out artifacts/hf_demo --exec

# 1. Regenerate 220+ synthetic library worlds and build compiler-verified SFT + self-repair + RLVR corpus
python3 tools/language/generate_massive_scenes.py
python3 tools/language/augment_training_data.py --out artifacts/training_corpus --mutations 3
python3 tools/language/train_mlx_scene_coder.py prepare

# 2. Install MLX into isolated .venv-mlx (Apple Silicon GPU)
uv venv .venv-mlx
uv pip install --python .venv-mlx/bin/python mlx-lm

# 3. Evaluate untuned baseline -> Train QLoRA -> Evaluate pass@1 + 2-turn compiler self-repair
.venv-mlx/bin/python tools/language/train_mlx_scene_coder.py eval-base --eval-limit 12
.venv-mlx/bin/python tools/language/train_mlx_scene_coder.py train --iters 300
.venv-mlx/bin/python tools/language/train_mlx_scene_coder.py eval-tuned --eval-limit 12

# 4. Fuse adapter into a standalone standard Hugging Face Transformers `.safetensors` model
.venv-mlx/bin/python tools/language/train_mlx_scene_coder.py fuse-hf
```

Load the fused `.safetensors` model directly from standard Hugging Face `transformers`:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_dir = "artifacts/models/scene-coder-3b-hf"
tok = AutoTokenizer.from_pretrained(model_dir)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto")
```
