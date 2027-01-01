# RUNME — Operator Cheat Sheet

Exact copy-paste commands for every interface, solver workflow, mesh export, cinema render, test profile, doc build, and AI pipeline.

## 1. Install & Build Pure-Python Wheel

```bash
pip install -e .                        # pure stdlib core + `world` and `physics-mcp` CLIs
pip install -e ".[viz,dev]"             # add PySide6, pytest, black
python3 tools/build_wheel.py
# Produces self-contained dist/physics_engine-0.2.0-py3-none-any.whl (8.4 MB, +1,197 bundled assets)
python3 -m simulation.api.scenec worlds/general/canonical/ROD_PENDULUM.scene --bundle-pyz dist/physics_engine_showcase.pyz
python3 -m simulation.api.scenec worlds/general/canonical/ROD_PENDULUM.scene --emit-lib dist/cpp_sdk_demo --name rod_pendulum
python3 -m simulation.api.scenec worlds/general/canonical/ROD_PENDULUM.scene --emit-fmu dist/RodPendulum_v3.fmu --fmi-version 3 --name RodPendulum3
```

## 2. Core `.scene` CLI (`world`)

Every `world run`, `world exec`, `tools/world.py run`, and `tools/world.py render` writes one unified verbose-by-default bundle (`00_source.scene` .. `08_solution.json`, `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html`, `manifest.json`, and `film.mp4` when rendered) into a single folder (`artifacts/runs/<stem>/` by default for `world run`). Pass `--quiet` to skip `01..07` stage dumps. Pass `--duration SEC` to override the default video duration.

```bash
world run worlds/general/ROD_PENDULUM.scene --out out/rod_run
world exec worlds/general/FRONTIER_HENON_HEILES_CHAOS.scene --out out/henon --no-video
world exec worlds/films/MESH_3D_4D_INTERACTION.scene --duration 45 --out out/mesh_film
world check worlds/films/CONCERT_HALL_ACOUSTIC_BAFFLES.scene        # includes static SI check E409
world phase worlds/general/FRONTIER_LORENZ_ATTRACTOR.scene --out out/lorenz_phase.svg
world principles worlds/general/KEPLER_ORBIT.scene
world emit worlds/general/ROD_PENDULUM.scene --target python        # or: c | c-omp | wgsl | metal | cuda
world compile worlds/general/ROD_PENDULUM.scene -o out/rod_native --compare
world export-usd worlds/general/KEPLER_ORBIT.scene --out out/kepler.usda
world bundle-app worlds/films/NAVIER_STOKES_VORTEX_CAVITY.scene -o out/cavity.pyz
world export-conditioning worlds/films/KARMAN_AIRFOIL_VORTEX_STREET.scene --out out/cond
world materials --category metal
world benchmark --vv20
world fmu worlds/general/ROD_PENDULUM.scene --out out/rod_fmu --name RodPendulum
world export-artifact worlds/general/canonical/ROD_PENDULUM.scene --format vtu-binary -o out/mesh.vtu
world export-artifact worlds/general/canonical/ROD_PENDULUM.scene --format xdmf -o out/field.xdmf
world export-artifact worlds/general/canonical/ROD_PENDULUM.scene --format gmsh-binary -o out/mesh.msh
```

## 3. Deformable Meshes (`mesh_world`), OpenMP C99 & OpenUSD

`mesh_world` supports `cloth3d`, `tet3d`, `tri2d`, and 4D `SO(4)` `tesseract4d` XPBD dynamics (`A10.38`) with graph-colored OpenMP C99 codegen (`simulation/language/codegen/mesh_c_emitter.py`). `world export-usd` writes pure-ASCII `#usda 1.0` files with animated `Xform` and `Mesh` `timeSamples` for Blender, Unreal, and Houdini.

```bash
# Run a 3D/4D mesh world and render a 45 s video
world exec worlds/films/MESH_3D_4D_INTERACTION.scene --duration 45 --out out/mesh_3d_4d

# Export animated OpenUSD scene interchange
world export-usd worlds/films/MESH_3D_4D_INTERACTION.scene --out out/mesh.usda
```

## 4. Engineering, UQ, Certification & Classroom Grading

```bash
world sweep worlds/general/DAMPED_OSCILLATOR.scene --param step --values "0.004 s,0.002 s,0.001 s" --csv out/sweep.csv
world fit worlds/general/FRONTIER_SHOCK_ABSORBER_CRITICAL.scene --param k_coil=9500:5000:15000 --target final_z=0.005:0.001 --json
world optimize worlds/library/university_lab/LAB01_PENDULUM_SUBMISSION.scene --param k=4:1:12 --target x_half_period
world uq worlds/library/university_lab/LAB01_PENDULUM_SUBMISSION.scene --uncertain k=4:0.4 --method sobol --samples 16
world certify worlds/library/university_lab/LAB01_PENDULUM_SUBMISSION.scene --report out/cert.html --out out/cert.json
world grade worlds/library/university_lab/ --batch --rubric worlds/library/university_lab/lab01_rubric.json --csv out/grades.csv
world compare-universe worlds/general/KEPLER_ORBIT.scene --bend A5.3=3 --json
world assumptions --id A0.7
world datasets --query hydrogen
```

## 5. Interfaces: Browser Studio, Workbench, Desktop, Docker, MCP & VS Code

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

## 6. Long-Form HD Cinema & Unified Worlds Mirror

The local `artifacts/films/` folder holds 8 clean films, including 45–60 s multi-act HD productions (`LONGFORM_3D_4D_MESH_INTERACTION`, `LONGFORM_FOUR_SCALES_FRONTIER_OPUS`, `LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD`, and `LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER`). The local `artifacts/worlds/` mirror holds 1,113 worlds with 1,004 fresh `ffprobe`-passing MP4s.

```bash
# Long-form multi-act HD cinema renderer (45-60 s)
python3 tools/figures_cli/render_longform_cinema.py --help

# Scene-driven offscreen render with explicit duration
QT_QPA_PLATFORM=offscreen python3 tools/world.py exec worlds/films/KARMAN_AIRFOIL_VORTEX_STREET.scene \
  --duration 45 --out out/karman_45s

# Legacy dark-theme script films
python3 tools/figures_cli/film.py tools/film_scripts/stirling.py --out out/stirling

# Rebuild unified artifacts/worlds/ mirror and verify MP4s with ffprobe
python3 tools/scene_tools/build_all_bundles.py
```

## 7. Test Suite Profiles, Benchmarks & Verification Gates

```bash
tools/test.sh --smoke          # fast ~30s core, architecture, style, emit, engineering, SDK/MCP gate
tools/test.sh --e2e            # full end-to-end test of every CLI, wheel, C99 parity, FMU, HTTP, MCP, Qt, static pages
tools/test.sh --worlds         # parallel judge across all standalone .scene worlds
tools/test.sh --fast           # parallel suite skipping slow nightly sweeps

python3 tools/style.py scan
python3 tools/dep_graph.py --check
python3 tools/build_docs.py && python3 tools/build_docs.py --check
python3 tools/build_book.py --check --jobs 8 --cache
```

See [docs/site/benchmarks.html](docs/site/benchmarks.html) for measured Apple M1 Pro comparisons against Docker `dolfinx 0.12.0`, Docker `OpenFOAM v2512`, `QuTiP 5.3.1`, `MuJoCo 4.2.0`, `scikit-fem 13.1.0`, `SciPy 1.17.1`, and `SymPy 1.14.0`.

## 8. Domain AI Model (`world ask` & Detached MLX Training)

```bash
python3 tools/language/launch_detached_training.py status
python3 tools/language/launch_detached_training.py logs --tail 40

.venv-mlx/bin/python tools/language/ask_model.py \
  "Simulate a 1 kg spring-mass oscillator" --backend mlx --constrained --csv lab.csv
# Optional opt-in HTTP API backend (still gated by compiler and verifier):
python3 tools/language/ask_model.py \
  "Simulate a 1 kg spring-mass oscillator" --backend api --api-model gpt-4o-mini --csv lab.csv
```
