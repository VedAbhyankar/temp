# Project Status

Snapshot date: 2026-12-30 (Release `v0.2.0` Commercial Launch Candidate). Governing plan: `docs/project/GOAL.md`, `docs/project/ARCHITECTURE.md`, and `docs/project/DECISIONS.md`.

## Shipped Platform Matrix

| Domain | Modules & Surfaces | Status |
| --- | --- | --- |
| Pure-Python stdlib core | `mathematics/`, `physics/`, `simulation/`, `physics_engine/`, `viz/`, `figures/`, `tests/` | Zero `numpy`/`scipy`/`ctypes` and zero `.c`/`.h`/`.metal`/`.cu` files stored in core (AST-enforced in `tests/test_architecture.py`) |
| Uniform C99 / OpenMP / GPU codegen | `emit_targets.py`, `pde_c_emitter.py`, `pde_c_solvers_ext.py`, `pde_gpu_emitter.py` | `--target python\|c\|c-omp\|wgsl\|metal\|cuda` across ODEs and all 14 general solver families; `world compile --compare` measured `4.2x–102.9x` speedups (`0.00` to `1.2e-3` rel diff) |
| Industrial geometry, materials & FEM | `solvers/geometry.py`, `datasets/materials.py`, `solvers/fem2d.py` | 2D/3D CSG/SDF/STL (`obstacle_sdf`, `obstacle_stl`, `ParabolicDishSDF`, `AirfoilSDF`), 10 cited SI materials, Bowyer–Watson `DelaunayMesh2D`, and P1 Galerkin `FEMSolver2D` ($O(h^2)$ verified) |
| Turbulence, optimization, UQ & V&V | `solvers/fluid_projection.py`, `api/engineering.py`, `api/fitting.py`, `api/exporters.py` | Smagorinsky–Lilly LES (`smagorinsky_cs`), Nelder–Mead `fit`, coordinate & L-BFGS `optimize`, LHS + Saltelli Sobol `uq`, HTML `certify`, ASME V&V 20 `benchmark --vv20`, FMI 2.0 `fmu` |
| Infinite streaming & video conditioning | `api/sdk.py` (`stream_scene`), `api/video_conditioning.py` | Bounded-memory chunked streaming with SHA-256 checkpoints; multi-pass `depth.npy`, `normals.npy`, `optical_flow.npy`, `masks.npy`, `camera_extrinsics.json`, `audio.wav` |
| Cinema & unified verbose bundles | `viz/film/render3d.py`, `viz/film/mesh_cinema.py`, `api/exec_bundle.py` | OpenGL 4.1 HDR `field3d` + C99 snapshots; 32/32 `.scene` film dirs carry `00..08`, `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html` beside `film.mp4` |
| Web, desktop, Docker & MCP | `web/wasm/`, `web/workbench/`, `viz/`, `Dockerfile`, `api/server.py`, `api/mcp_server.py`, `editors/vscode-scene/` | Pyodide WASM Studio (61 worlds, live sliders, bend toggles), HTTP Workbench (`PHYSICS_API_TOKEN` + `PHYSICS_AUDIT_LOG`), PySide6 sandbox, stdio MCP server, VS Code extension |
| Graduate monograph & docs portal | `docs/book/`, `docs/site/` | 42-chapter self-contained monograph (59 HTML pages, `volume1.tex` 1,042 KB, 282 SVGs with 0 overlaps, 29 deno-clean applets, 0 subsidiary refs) + 10-page interactive portal (`tour.html`) |
| Domain AI model (`scene-coder-3b`) | `tools/language/train_mlx_scene_coder.py`, `train_rlvr_grpo.py`, `ask_model.py` | SFT 1500/1500 done (`train_loss=0.086`, `val_loss=0.710`); prompt-alignment fix lifted smoke pass@1 from `0.000` to `1.000` (2/2); post-SFT `eval-sft` -> `rlvr-grpo` -> `fuse-hf` running detached |

## Verified Repository Metrics

| Measure | Value |
| --- | --- |
| Tracked source graph (`tools/dep_graph.py`) | 1,259 files, 5,264 `A -> B` edges, 58 circled modules, 1 SCC |
| Word style gate (`tools/style.py scan`) | 0 hits |
| Monograph SVG audit (`_labelcheck`) | 0 overlaps / 0 viewBox escapes across 282 SVGs |
| Monograph applets (`deno check`) | 29 / 29 pass |
| Standalone `.scene` worlds (`judge_scenes.py`) | 1,079 worlds, 0 errors (931 PASS, 22 PASS_STATIC, 9 INTENTIONAL_WRAP, 117 SLOW at 15s cap) |
| Rendered MP4 videos | 35 MP4s total (32 `.scene` unified bundles + 3 script films); 2 new 1080p60 HDR flagships visually verified |
| Pure-Python wheel (`dist/`) | `physics_engine-0.2.0-py3-none-any.whl` (6.83 MB) |
