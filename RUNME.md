# RUNME — Operator Cheat Sheet

Exact copy-paste commands for every interface, solver workflow, test profile, doc build, and AI pipeline.

## 1. Install & Build Pure-Python Wheel

```bash
pip install -e .                        # pure stdlib core + `world` and `physics-mcp` CLIs
pip install -e ".[viz,dev]"             # add PySide6, pytest, black
python3 -m pip wheel --no-deps --no-build-isolation -w dist/ .
```

## 2. Core `.scene` CLI (`world`)

Every `world run`, `world exec`, `tools/world.py run`, and `tools/world.py render` writes one unified verbose-by-default bundle (`00_source.scene` .. `08_solution.json`, `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html`, `manifest.json`, and `film.mp4` when rendered) into a single folder (`artifacts/runs/<stem>/` by default for `world run`). Pass `--quiet` to skip `01..07` stage dumps.

```bash
world run worlds/action/ROD_PENDULUM.scene --out out/rod_run
world exec worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene --out out/henon --no-video
world check worlds/flagships/CONCERT_HALL_ACOUSTIC_BAFFLES.scene
world phase worlds/frontier/FRONTIER_LORENZ_ATTRACTOR.scene --out out/lorenz_phase.svg
world principles worlds/action/KEPLER_ORBIT.scene
world emit worlds/action/ROD_PENDULUM.scene --target python   # or: c | c-omp | wgsl | metal | cuda
world compile worlds/action/ROD_PENDULUM.scene -o out/rod_native --compare
world bundle-app worlds/flagships/NAVIER_STOKES_VORTEX_CAVITY.scene -o out/cavity.pyz
world export-conditioning worlds/flagships/KARMAN_AIRFOIL_VORTEX_STREET.scene --out out/cond
world materials --category metal
world benchmark --vv20
world fmu worlds/action/ROD_PENDULUM.scene --out out/rod_fmu --name RodPendulum
```

## 3. Engineering, UQ, Certification & Classroom Grading

```bash
world sweep worlds/action/DAMPED_OSCILLATOR.scene --param step --values "0.004 s,0.002 s,0.001 s" --csv out/sweep.csv
world fit worlds/frontier/FRONTIER_SHOCK_ABSORBER_CRITICAL.scene --param k_coil=9500:5000:15000 --target final_z=0.005:0.001 --json
world optimize worlds/pilots/university_lab/LAB01_PENDULUM_SUBMISSION.scene --param k=4:1:12 --target x_half_period
world uq worlds/pilots/university_lab/LAB01_PENDULUM_SUBMISSION.scene --uncertain k=4:0.4 --method sobol --samples 16
world certify worlds/pilots/university_lab/LAB01_PENDULUM_SUBMISSION.scene --report out/cert.html --out out/cert.json
world grade worlds/pilots/university_lab/ --batch --rubric worlds/pilots/university_lab/lab01_rubric.json --csv out/grades.csv
world compare-universe worlds/action/KEPLER_ORBIT.scene --bend A5.3=3 --json
world assumptions --id A0.7
world datasets --query hydrogen
```

## 4. Interfaces: Browser Studio, Workbench, Desktop, Docker, MCP & VS Code

```bash
# Zero-Server Pyodide Browser Studio (web/wasm/index.html)
python3 tools/build_wasm_app.py
python3 -m http.server 8080 --directory .
# Open http://127.0.0.1:8080/web/wasm/index.html

# Local HTTP Workbench (streams PES1 binary + JSON API including /api/materials, /api/uq, /api/certify)
world serve --host 127.0.0.1 --port 8765

# PySide6 Desktop Sandbox
python3 -m viz

# Docker Workbench (requires Docker installed)
docker compose up --build

# Stdio JSON-RPC 2.0 MCP Server
physics-mcp

# VS Code Extension
cp -r editors/vscode-scene ~/.vscode/extensions/physics-engine-scene-0.2.0
```

## 5. Cinema Rendering

```bash
QT_QPA_PLATFORM=offscreen python3 tools/world.py render worlds/flagships/KARMAN_AIRFOIL_VORTEX_STREET.scene \
  --out artifacts/films/flagships/KARMAN_AIRFOIL_VORTEX_STREET
QT_QPA_PLATFORM=offscreen python3 tools/world.py render worlds/flagships/PARABOLIC_ACOUSTIC_BEAMFORMER.scene \
  --out artifacts/films/flagships/PARABOLIC_ACOUSTIC_BEAMFORMER
```

## 6. Test Suite Profiles & Verification Gates

```bash
tools/test.sh --smoke          # fast ~30s core, architecture, style, emit, engineering, SDK/MCP gate
tools/test.sh --e2e            # full end-to-end test of every CLI, wheel, C99 parity, FMU, HTTP, MCP, Qt, static pages
tools/test.sh --worlds         # parallel judge across all standalone .scene worlds
tools/test.sh --fast           # parallel suite skipping slow nightly sweeps

python3 tools/style.py scan
python3 tools/dep_graph.py --check
python3 tools/build_docs.py --check
python3 tools/build_book.py --check --jobs 8 --cache
```

## 7. Domain AI Model (`world ask` & Detached MLX Training)

```bash
python3 tools/language/launch_detached_training.py status
python3 tools/language/launch_detached_training.py logs --tail 40

.venv-mlx/bin/python tools/language/ask_model.py \
  "Simulate a 1 kg spring-mass oscillator" --backend mlx --constrained --csv lab.csv
# Optional opt-in HTTP API backend (still gated by compiler and verifier):
python3 tools/language/ask_model.py \
  "Simulate a 1 kg spring-mass oscillator" --backend api --api-model gpt-4o-mini --csv lab.csv
```
