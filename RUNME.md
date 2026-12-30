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
# Render any declarative `.scene` flagship film (3D OpenGL `field3d`, `space`, `split world`, or `field cinema`)
QT_QPA_PLATFORM=offscreen python3 tools/world.py render worlds/flagships/CONCERT_HALL_ACOUSTIC_BAFFLES.scene \
  --out artifacts/films/flagships/CONCERT_HALL_ACOUSTIC_BAFFLES

# Render all 6 signature 1080p Quantum Mechanics Volume II companion films
QT_QPA_PLATFORM=offscreen python3 tools/scene_tools/render_qm_films.py --out artifacts/films/qm_series

# Render any `.scene` film (2D plane, field_cinema, 3D OpenGL space/field3d, or Dirac levels)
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

# Exhaustive 7-stage compiler, numerical output, phase-space SVG, and MP4 video judge (no artificial timeout!)
python3 tools/language/judge_scenes.py --timeout 0 --workers 8 --out artifacts/judge_report.json

# Rebuild and check Volume I (61 HTML pages), Volume II QM monograph (25 HTML pages), and 9-page docs portal
python3 tools/build_book.py --jobs 8 --cache
python3 tools/build_book.py --check --jobs 8 --cache
python3 tools/build_book.py --src docs/book_qm/src --out docs/book_qm --jobs 1
python3 tools/build_book.py --src docs/book_qm/src --out docs/book_qm --check --jobs 1
python3 tools/book_latex.py
python3 tools/build_docs.py
python3 tools/build_docs.py --check
```

## 9. Domain AI Model Pipeline (Production `world ask`, Frozen Corpus & Detached MLX SFT + RLVR/GRPO)

Model training and inference run in an isolated gitignored `.venv-mlx` (or any PyTorch `transformers` environment) so the core engine keeps zero third-party numeric deps.

```bash
# 0. Turnkey production `world ask`: grammar constraints, explicit Assumed-Defaults Manifest, and auto film.mp4!
.venv-mlx/bin/python tools/language/ask_model.py \
  "Simulate a 2D elastic plate coupled to an acoustic room with a microphone" \
  --backend mlx --constrained

# Deterministically override any assumed default without re-querying the LLM
.venv-mlx/bin/python tools/language/ask_model.py \
  "Simulate a coupled elastic plate and acoustic room" \
  --from-scene artifacts/ask_runs/<slug>/generated.scene \
  --override stop_at="2.0e-3 s" --out artifacts/ask_runs/custom_run

# 1. Build & freeze the live-verified 70/30 master corpus (incl. QM lecture pairs & 120-task benchmark)
python3 tools/language/build_master_corpus.py --out artifacts/training_corpus --workers 8 --mutations 2

# 2. Launch completely detached, session-independent training (1500 SFT iters -> 120 GRPO/RLVR -> fuse .safetensors)
python3 tools/language/launch_detached_training.py start
python3 tools/language/launch_detached_training.py status
python3 tools/language/launch_detached_training.py logs --tail 60
python3 tools/language/launch_detached_training.py stop
```

Load the fused `.safetensors` model directly from standard Hugging Face `transformers`:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_dir = "artifacts/models/scene-coder-3b-hf"
tok = AutoTokenizer.from_pretrained(model_dir)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto")
```
