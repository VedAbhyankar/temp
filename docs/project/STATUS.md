# Project Status

Snapshot date: 2026-12-30 (Release `v0.2.0` Commercial Launch Candidate). Governing plan: `docs/project/GOAL.md`, `docs/project/ARCHITECTURE.md`, and `docs/project/DECISIONS.md`.

## Shipped Platform Matrix

| Domain | Modules & Surfaces | Status |
| --- | --- | --- |
| Pure-Python stdlib core | `mathematics/`, `physics/`, `simulation/`, `physics_engine/`, `viz/`, `figures/`, `tests/` | Zero `numpy`/`scipy`/`ctypes` and zero `.c`/`.h`/`.metal`/`.cu` files stored in core (AST-enforced in `tests/test_architecture.py`) |
| Uniform C99 / OpenMP / MPI / GPU codegen | `emit_targets.py`, `pde_c_emitter.py`, `pde_c_solvers_ext.py`, `pde_gpu_emitter.py` | `--target python\|c\|c-omp\|c-mpi\|wgsl\|metal\|cuda` across ODEs and general solvers (incl. `fem_domain` CSR Jacobi-PCG); `world compile --compare` measured `4.2x–102.9x` speedups (`0.00` to `1.2e-3` rel diff) |
| Industrial geometry, materials & FEM | `solvers/geometry.py`, `datasets/materials.py`, `solvers/fem2d.py` | 2D/3D CSG/SDF/STL (`obstacle_sdf`, `obstacle_stl`, `ParabolicDishSDF`, `AirfoilSDF`), 10 cited SI materials, native `.scene` `fem_domain` wrapping Bowyer–Watson `DelaunayMesh2D` + P1 Galerkin `FEMSolver2D` (Poisson & transient heat, C99 parity `< 1e-6`) |
| Turbulence, optimization, UQ & V&V | `solvers/fluid_projection.py`, `api/engineering.py`, `api/fitting.py`, `api/exporters.py` | Smagorinsky–Lilly LES (`smagorinsky_cs`), Nelder–Mead `fit`, coordinate & L-BFGS `optimize`, LHS + Saltelli Sobol `uq`, HTML `certify`, ASME V&V 20 `benchmark --vv20`, FMI 2.0 `fmu`, Wavefront OBJ & OpenUSD ASCII (`.usda`) export (`world export-usd`) |
| Infinite streaming & video conditioning | `api/sdk.py` (`stream_scene`), `api/video_conditioning.py` | Bounded-memory chunked streaming with SHA-256 checkpoints; multi-pass `depth.npy`, `normals.npy`, `optical_flow.npy`, `masks.npy`, `camera_extrinsics.json`, `audio.wav`, plus closed-loop `verify_video_physics` critic |
| Cinema & unified verbose bundles | `viz/film/render3d.py`, `viz/film/mesh_cinema.py`, `api/exec_bundle.py` | OpenGL 4.1 HDR `field3d` + C99 snapshots; 32/32 `.scene` film dirs carry `00..08`, `phase.svg`, `trajectory.csv`, `video_input.json`, `player.html` beside `film.mp4` |
| Web, desktop, Docker & MCP | `web/wasm/`, `web/workbench/`, `viz/`, `Dockerfile`, `api/server.py`, `api/mcp_server.py`, `editors/vscode-scene/` | Pyodide WASM Studio (61 worlds, live sliders, bend toggles), HTTP Workbench (`PHYSICS_API_TOKEN` + `PHYSICS_AUDIT_LOG`), PySide6 sandbox, stdio MCP server, VS Code extension |
| Graduate monograph & docs portal | `docs/book/`, `docs/site/` | 42-chapter self-contained monograph (59 HTML pages, `volume1.tex` 1,045 KB, 282 SVGs with 0 overlaps, 31 deno-clean applets, 0 undefined `\ref`s, 0 subsidiary refs) + 10-page interactive portal (`tour.html`) |
| Domain AI model (`scene-coder-3b`) | `tools/language/train_mlx_scene_coder.py`, `train_rlvr_grpo.py`, `ask_model.py` | All 7 detached pipeline stages complete; best-checkpoint auto-fusion selected `scene-coder-3b-lora` into `artifacts/models/scene-coder-3b-hf/` (6.17 GB `.safetensors`). Held-out `benchmark_120.jsonl`: Base `0.000/0.000`, SFT `0.375/0.300` (`reward=0.463`), RLVR `0.150/0.142`. Multi-step TF-IDF RAG + normalizer + monotonic `K=3` repair lifted 12-prompt stratified `run@K` from `3/12 (25.0%)` to `8/12 (66.7%)` |

## Verified Repository Metrics

| Measure | Value |
| --- | --- |
| Tracked source graph (`tools/dep_graph.py`) | 1,259 files, 5,271 `A -> B` edges, 58 circled modules, 1 SCC |
| Word style gate (`tools/style.py scan`) | 0 hits |
| Monograph SVG audit (`_labelcheck`) | 0 overlaps / 0 viewBox escapes across 282 SVGs |
| Monograph applets (`deno check`) | 31 / 31 pass |
| 6-shard fast suite (`tools/test.sh --fast 6`) | 10,971 passed, 0 collection errors (core/infra/path/C99-removal stale failures fixed & verified; legacy preset-explainer/Qt-panel tests remain noted) |
| Standalone `.scene` worlds (`judge_scenes.py`) | 1,079 worlds, 0 errors (931 PASS, 22 PASS_STATIC, 9 INTENTIONAL_WRAP, 117 SLOW at 15s cap) |
| Rendered MP4 videos | 35 MP4s total (32 `.scene` unified bundles + 3 script films); 2 new 1080p60 HDR flagships visually verified |
| Pure-Python wheel (`dist/`) | `physics_engine-0.2.0-py3-none-any.whl` (`8.4 MB`, `+1,197` bundled `worlds/`, `web/workbench/index.html`, and `viz/` files); see `docs/project/DELIVERABLES.md` |
| Standalone `.pyz`, C++17 SDK, FMI 2/3 | `dist/physics_engine_showcase.pyz` (`6.8 MB`), `dist/cpp_sdk_demo/` (`librod_pendulum.a/.dylib`), `dist/RodPendulum_v2.fmu` (`23 KB`), `dist/RodPendulum_v3.fmu` (`25 KB`) |
| Live 8-vertical peer benchmarks | `artifacts/benchmarks/peer_suite_live.json` -> `docs/project/COMMERCIAL_BENCHMARKS.md` and `docs/site/benchmarks.html` (all 8 verticals pass live including Docker `dolfinx`, Docker `OpenFOAM`, and Apple Metal 3D GPU) |
| Corpus v4 & showcases | `artifacts/training_corpus_v4/` (`744` rows: `544` verified worlds + `200` repair pairs across `18` families); `5/5` multi-facet showcases with `phase.svg` + `film.mp4` |
| Live `scene-coder-7b` v3 vs v4 eval | Non-leaking (`exclude_self=True`, `n=20` stratified `benchmark_v4.jsonl`): `repair@2` `0.60 -> 0.75` (`+15 pp`), `regular_tier` repair `1/8 -> 5/8`, `compile@1`/`run@1` `0.60 -> 0.60`, latency `37.82 s -> 29.60 s`; `ask_model.py` prefers `scene-coder-7b-v4-hf` |
