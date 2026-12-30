# Physics Engine From Scratch

A first-principles verified physics compiler, general numerical solver suite, cinema engine, graduate monograph, and domain AI platform on a 100% pure Python 3.11+ standard-library core.

Every scalar carries an SI dimension and an outward-rounded binary64 interval (`A0.7`) or an explicit estimate label. Every physical simplification declares a registered `A<tier>.<n>` assumption (`A0.49`). Zero third-party numeric packages (`numpy`, `scipy`) and zero C/`ctypes` runtime dependencies exist in the core packages.

## Start Here by Role

| You are a... | Open First | First Command |
|---|---|---|
| Student / Self-Learner | [Interactive Product Tour](docs/site/tour.html), [Browser Studio](web/wasm/index.html), [7 Engine Labs](docs/site/codebase.html#tab=labs), [Monograph](docs/book/index.html) | `python3 -m http.server 8080 --directory .` |
| Teacher / Course Author | [University Lab Pilot](worlds/pilots/university_lab/README.md) | `world grade worlds/pilots/university_lab/ --batch --rubric worlds/pilots/university_lab/lab01_rubric.json --csv grades.csv` |
| Engineer / Researcher | [SDK Guide](docs/guides/mcp-and-sdk.md), [Acoustic Pilot](worlds/pilots/acoustics_vibro/README.md) | `world certify worlds/pilots/acoustics_vibro/BAFFLE_ROOM_PILOT.scene --report cert.html` |
| AI / RL Developer | [RL Gym Pilot](worlds/pilots/ai_rl_gym/README.md), [Practical & AI Portal](docs/site/simulation-and-ai.html) | `physics-mcp` |

## 30-Second Quick Start

```bash
pip install -e .
world run worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene
world exec worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene --out out/henon --no-video
```

Every `world run`, `world exec`, `tools/world.py run`, and `tools/world.py render` writes one unified verbose-by-default bundle (`00_source.scene` through `08_solution.json`, `phase.svg` including fault diagrams, `trajectory.csv`, `video_input.json`, `player.html`, `manifest.json`, and `film.mp4` when rendered) in a single directory so outputs, phase space, compiler stages, and video inputs always stay together. Pass `--quiet` to omit intermediate `01..07` stage files.

## How It Works (8 Compiler Stages + Video + Packaging)

Explore the full interactive walkthrough with live `ROD_PENDULUM.scene` stage outputs, cinema pipeline breakdown, and deployment matrix in the [Interactive Product Tour](docs/site/tour.html).

1. Compiler pipeline: `1. Lexer` -> `2. Parser` -> `3. Linker` -> `4. SI Dimension & Assumption Checker` -> `5. Symbolic Euler-Lagrange / Noether` -> `6. Lowering IR` -> `7. Codegen (Python / C99 / OpenMP / WGSL / Metal / CUDA / Binary / FMU)` -> `8. Execution, Unified Bundle & Mandatory Phase SVG`.
2. Cinema pipeline: declarative `.scene` `film` / `shot field3d` / `shot field cinema` blocks -> solver snapshots (`video_input.json`) -> OpenGL 4.1 HDR mesh or 2D heatmap/Bloch/bridge renderer -> dark cinema cards & HUD -> virtual microphone PCM WAV -> `ffmpeg` H.264/AAC MP4 -> automated contrast, motion & audio-sync audit (`tools/language/judge_scenes.py`).
3. Packaging one-liners (6 deployment modes: WASM browser studio, native C99 binary, single-file `.pyz` app, pure-Python wheel, air-gapped Docker container, and `physics-mcp` server):

```bash
world compile worlds/action/ROD_PENDULUM.scene -o out/rod_native     # standalone Mach-O/ELF binary (~78x faster, zero Python)
world bundle-app worlds/flagships/NAVIER_STOKES_VORTEX_CAVITY.scene -o out/cavity.pyz && python3 out/cavity.pyz
world materials && world benchmark                                   # 10 cited SI materials & solver throughput suite
docker compose up --build                                            # air-gapped workbench + CLI container
```

## Where Everything Lives (Canonical Map)

| Folder | Role | Key Entry Points |
|---|---|---|
| `physics_engine/` | Installable pure-Python SDK facade | `run_scene`, `stream_scene`, `optimize_scene`, `uq_scene`, `certify_scene`, `grade_batch`, `PhysicsGymEnv`, `export_fmu_bundle`, `export_video_conditioning`, `DelaunayMesh2D`, `FEMSolver2D`, `get_material`, SDF/STL geometry |
| `mathematics/` | Pure math kernel (intervals, SI units, AD, ODEs, FFT) | Imports `math` and itself only |
| `physics/` | Physical laws (Tiers 0–19), theory tree, assumptions | Imports `math`, `mathematics`, and itself only |
| `simulation/` | `.scene` compiler, 23 general solvers, datasets, materials, CLI, HTTP & MCP servers | `api/cli.py`, `api/engineering.py`, `api/server.py`, `api/mcp_server.py`, `datasets/materials.py`, `solvers/geometry.py` |
| `worlds/` | Standalone `.scene` world programs (`tier0`–`tier7`, `frontier`, `flagships`, `pilots`, `qm_series`, `action`, `fields`, `equations`) | `worlds/flagships/`, `worlds/pilots/`, `worlds/frontier/` |
| `viz/` | PySide6 desktop sandbox and OpenGL 4.1 HDR cinema renderer | `python3 -m viz`, `viz/film/mesh_cinema.py` |
| `web/` | Browser UIs: zero-server Pyodide studio & local HTTP workbench | `web/wasm/index.html`, `web/workbench/index.html` |
| `editors/` | VS Code `.scene` extension (grammar, config, snippets) | `editors/vscode-scene/` |
| `tools/` | Build, verification, cinema, docs, and ML pipeline scripts | `tools/test.sh`, `tools/build_docs.py`, `tools/language/judge_scenes.py`, `tools/language/ask_model.py` |
| `tests/` | Architecture, style, tier, preset, and end-to-end tests | `tools/test.sh --smoke`, `--e2e`, `--worlds`, `--fast` |
| `docs/` | All documentation (portal, tour, monographs, language spec, guides, notes) | [docs/README.md](docs/README.md), [docs/site/tour.html](docs/site/tour.html) |
| `figures/`, `films/` | Standalone SVG figure scripts and dark-theme film scripts | `tools/figures_cli/film.py` |
| `artifacts/` | Gitignored local outputs (model checkpoints, rendered MP4s, judge JSON) | `artifacts/models/`, `artifacts/films/`, `artifacts/judge_report.json` |

## Core Links

- Interactive Product Tour: [docs/site/tour.html](docs/site/tour.html)
- Full Operator Cheat Sheet: [RUNME.md](RUNME.md)
- Documentation Router: [docs/README.md](docs/README.md)
- Dependency Graph: [docs/project/dependency_graph.html](docs/project/dependency_graph.html)
- Governing Goals & Rules: [docs/project/GOAL.md](docs/project/GOAL.md), [AGENTS.md](AGENTS.md)
- Security, License & Changelog: [SECURITY.md](SECURITY.md), [LICENSE](LICENSE), [CHANGELOG.md](CHANGELOG.md)
