# Physics Engine From Scratch

A physics compiler, solver suite, cinema engine, graduate monograph, and AI platform written in pure Python 3.11+.

Every scalar carries an SI dimension and an outward-rounded binary64 interval (`A0.7`) or an explicit estimate label. Every physical simplification declares a registered `A<tier>.<n>` assumption (`A0.49`). The core packages carry zero third-party numeric dependencies (`numpy`, `scipy`) and zero C or `ctypes` runtime requirements.

The release builds as a self-contained pure-Python wheel (`dist/physics_engine-0.2.0-py3-none-any.whl`, `8.4 MB`, bundling `worlds/`, `web/workbench/index.html`, and `viz/`), a standalone executable archive (`dist/physics_engine_showcase.pyz`, `6.8 MB`), a C++17 native SDK demo (`dist/cpp_sdk_demo/`), and compiled FMI 2.0/3.0 archives (`dist/RodPendulum_v2.fmu`, `dist/RodPendulum_v3.fmu`). See [Commercial Deliverables Catalog](docs/project/DELIVERABLES.md) and live head-to-head Apple M1 Pro results in [Live Head-to-Head Peer Benchmarks](docs/site/benchmarks.html) and [COMMERCIAL_BENCHMARKS.md](docs/project/COMMERCIAL_BENCHMARKS.md).

## Start Here by Role

| You are a... | Open First | First Command |
|---|---|---|
| Student / Self-Learner | [Interactive Product Tour](docs/site/tour.html), [Browser Studio](web/wasm/index.html), [7 Engine Labs](docs/site/codebase.html#tab=labs), [Monograph](docs/book/index.html) | `python3 -m http.server 8080 --directory .` |
| Teacher / Course Author | [University Lab Pilot](worlds/library/university_lab/README.md) | `world grade worlds/library/university_lab/ --batch --rubric worlds/library/university_lab/lab01_rubric.json --csv grades.csv` |
| Engineer / Researcher | [Production Benchmarks](docs/site/benchmarks.html), [SDK Guide](docs/guides/mcp-and-sdk.md), [Acoustic Pilot](worlds/library/BAFFLE_ROOM_PILOT.scene) | `world certify worlds/library/BAFFLE_ROOM_PILOT.scene --report cert.html` |
| AI / RL Developer | [RL Gym Pilot](worlds/library/CART_POLE_GYM_ENV.scene), [Practical & AI Portal](docs/site/simulation-and-ai.html) | `physics-mcp` |

## 30-Second Quick Start

```bash
pip install -e .
world run worlds/general/FRONTIER_HENON_HEILES_CHAOS.scene
world exec worlds/general/FRONTIER_HENON_HEILES_CHAOS.scene --out out/henon --no-video
world exec worlds/films/MESH_3D_4D_INTERACTION.scene --duration 45 --out out/mesh_film
world export-usd worlds/general/KEPLER_ORBIT.scene --out out/kepler.usda
```

Each run command (`world run`, `world exec`, `tools/world.py run`, `tools/world.py render`) writes one unified bundle in a single directory. That bundle holds `00_source.scene` through `08_solution.json`, `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html`, `manifest.json`, and `film.mp4` when rendered. Pass `--quiet` to omit intermediate `01..07` stage files, and pass `--duration SEC` to set custom film lengths.

## Current State & Highlights

1. Compiler and solvers: the 8-stage `.scene` compiler checks SI dimensions statically (`E409`, `e0cb7cd97`) and derives symbolic Euler-Lagrange and Noether equations. It emits implicit-midpoint C99 `pe_step`, `yoshida4` C99, and full watch-triggered `stop when` loops. It also adds a structured `DelaunayMesh2D` fast path and full float64 `uq_scene` precision (`2960859a6`).
2. Deformable meshes and OpenUSD: `mesh_world` (`A10.38`) connects 2D, 3D, and 4D XPBD solvers (`ClothMesh3D`, `TetMesh3D`, `tri2d`, `Mesh4D.tesseract`) to `.scene`. Graph-colored OpenMP C99 codegen lives in `simulation/language/codegen/mesh_c_emitter.py`. `world export-usd` exports ASCII OpenUSD (`#usda 1.0`) for Blender, Unreal, and Houdini.
3. Unified worlds mirror: 1,113 standalone `.scene` worlds sit in `artifacts/worlds/` with 1,004 fresh `ffprobe`-passing MP4 renders. They span `tier0`–`tier7`, `general`, `films`, `book`, and `library`.
4. Long-form cinema suite: `artifacts/films/` holds 8 clean films. Four are 45–60 s multi-act HD films (`LONGFORM_3D_4D_MESH_INTERACTION`, `LONGFORM_FOUR_SCALES_FRONTIER_OPUS`, `LONGFORM_KARMAN_AIRFOIL_AND_GHIA_CFD`, and `LONGFORM_MULTI_DOMAIN_VIBRO_ACOUSTIC_SILENCER`).
5. Live benchmarks and deliverables: `tools/bench/peers/run_peer_benchmarks.py` runs 8/8 verticals live against Docker `dolfinx 0.12.0` (`PETSc 3.26.1`), Docker `OpenFOAM v2512` (`icoFoam` and `acousticFoam`), `QuTiP 5.3.1`, `MuJoCo 4.2.0`, `scikit-fem 13.1.0`, `SciPy 1.17.1`, `SymPy 1.14.0`, `NumPy 2.4.6`, Apple Metal 3D GPU (`4,692.14 Mcell*steps/s` on `64^3`), `clang++ -std=c++17`, `FMPy 0.3.32` (FMI 2.0 and 3.0), `PyVista/VTK`, `ParaView 6.2.1`, `Gmsh 5.0.0-git`, and `Blender 5.3.1`. `docs/site/benchmarks.html` renders directly from `artifacts/benchmarks/peer_suite_live.json`. Paid suites absent locally: COMSOL, ANSYS, MATLAB/Simulink, Mathematica, and Abaqus.
6. Fluent SDK and C++-style toolchain: `SceneBuilder` (`simulation/api/builder.py`), `scenec` (`simulation/api/scenec.py`), `enterprise_interop` (`vtu-binary`, `xdmf`, `gmsh-binary`), and `serve_multiprocess` (`physics_engine/server_mp.py`) ship from the top-level `physics_engine` facade. Solvers under `simulation/solvers/` carry zero `simulation.api` or `subprocess` imports (`tests/test_architecture.py`).

```bash
world compile worlds/general/ROD_PENDULUM.scene -o out/rod_native     # standalone Mach-O/ELF binary
world bundle-app worlds/films/NAVIER_STOKES_VORTEX_CAVITY.scene -o out/cavity.pyz && python3 out/cavity.pyz
world materials && world benchmark                                   # 10 cited SI materials & solver throughput suite
docker compose up --build                                            # air-gapped workbench + CLI container
```

## Where Everything Lives (Canonical Map)

| Folder | Role | Key Entry Points |
|---|---|---|
| `physics_engine/` | Installable zero-dependency pure-Python SDK facade (`6.6 MB` wheel) | `run_scene`, `stream_scene`, `optimize_scene`, `uq_scene`, `certify_scene`, `grade_batch`, `PhysicsGymEnv`, `export_fmu_bundle`, `export_usda_scene`, `DelaunayMesh2D`, `FEMSolver2D`, `get_material` |
| `mathematics/` | Pure math kernel (intervals, SI units, AD, ODEs, FFT) | Imports `math` and itself only |
| `physics/` | Physical laws (Tiers 0–19), theory tree, assumptions | Imports `math`, `mathematics`, and itself only |
| `simulation/` | `.scene` compiler, general solvers, 2D/3D/4D XPBD meshes, datasets, CLI, HTTP & MCP servers | `api/cli.py`, `api/engineering.py`, `api/server.py`, `api/mcp_server.py`, `solvers/mesh_dynamics.py`, `language/codegen/mesh_c_emitter.py` |
| `worlds/` | Standalone `.scene` world programs (`tier0`–`tier7`, `general`, `films`, `book`, `library`, `parts`, `numrel`) | `worlds/general/`, `worlds/films/`, `worlds/book/`, `worlds/library/` |
| `viz/` | PySide6 desktop sandbox and OpenGL 4.1 HDR cinema renderer | `python3 -m viz`, `viz/film/mesh_cinema.py`, `viz/film/render3d.py` |
| `web/` | Browser UIs: zero-server Pyodide studio & local HTTP workbench | `web/wasm/index.html`, `web/workbench/index.html` |
| `editors/` | VS Code `.scene` extension (grammar, config, snippets) | `editors/vscode-scene/` |
| `tools/` | Build, verification, cinema, docs, and ML pipeline scripts | `tools/test.sh`, `tools/build_docs.py`, `tools/language/judge_scenes.py`, `tools/figures_cli/render_longform_cinema.py`, `tools/film_scripts/` |
| `tests/` | Architecture, style, tier, preset, and end-to-end tests | `tools/test.sh --smoke`, `--e2e`, `--worlds`, `--fast` |
| `docs/` | All documentation (portal, benchmarks, tour, monographs, language spec, guides, notes) | [docs/README.md](docs/README.md), [docs/site/benchmarks.html](docs/site/benchmarks.html), [docs/site/tour.html](docs/site/tour.html) |
| `figures/` | Standalone SVG figure scripts (dark-theme film scripts live in `tools/film_scripts/`) | `tools/figures_cli/film.py`, `tools/film_scripts/` |
| `artifacts/` | Gitignored local outputs (1,113-world mirror, 8 films, model checkpoints, judge JSON) | `artifacts/worlds/`, `artifacts/films/`, `artifacts/models/`, `artifacts/judge_report.json` |

## Core Links

- Apples-to-Apples Production Benchmarks: [docs/site/benchmarks.html](docs/site/benchmarks.html)
- Interactive Product Tour: [docs/site/tour.html](docs/site/tour.html)
- Full Operator Cheat Sheet: [RUNME.md](RUNME.md)
- Documentation Router: [docs/README.md](docs/README.md)
- Dependency Graph: [docs/project/dependency_graph.html](docs/project/dependency_graph.html)
- Governing Goals & Rules: [docs/project/GOAL.md](docs/project/GOAL.md), [AGENTS.md](AGENTS.md)
- Security, License & Changelog: [SECURITY.md](SECURITY.md), [LICENSE](LICENSE), [CHANGELOG.md](CHANGELOG.md)
