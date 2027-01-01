# Commercial Deliverables Catalog (v0.2.0)

Every artifact below was built, executed, and verified live on Apple M1 Pro (`arm64`, macOS 26.2)
with pure Python stdlib core packages (`mathematics/`, `physics/`, `simulation/`, `physics_engine/`,
`viz/`, `figures/`, `tests/`).

## 1. Shipping Artifacts under `dist/`

| Artifact | Size | Build Command | Live Verification Result |
| --- | ---: | --- | --- |
| `dist/physics_engine-0.2.0-py3-none-any.whl` (synced to `web/wasm/dist/`) | `8.4 MB` | `python3 tools/build_wheel.py` | Extracted into `/tmp` with zero repo on `sys.path`: `592` presets, `1,178` worlds, `SceneBuilder` and `emit_compiled_fmu` present (`+1,197` bundled `worlds/`, `web/workbench/index.html`, and `viz/` files). |
| `dist/physics_engine_showcase.pyz` | `6.8 MB` | `python3 -m simulation.api.scenec worlds/general/canonical/ROD_PENDULUM.scene --bundle-pyz dist/physics_engine_showcase.pyz` | Executed standalone: `ROD_PENDULUM.scene [reference]: stop when turn (1030 steps)` (`1,646` files bundled). |
| `dist/cpp_sdk_demo/` (`librod_pendulum.a`, `librod_pendulum.dylib`, `rod_pendulum.h`, `rod_pendulum.pc`, `CMakeLists.txt`, `main.cpp`, `rod_demo`) | `432 KB` | `scenec.emit_native_library(src, "dist/cpp_sdk_demo", name="rod_pendulum")` + `clang++ -std=c++17 -O2` | Linked and ran live C++17 host executable: `rod_pendulum_100steps_theta_mid=0.476629`. |
| `dist/RodPendulum_v2.fmu` | `23 KB` | `scenec.emit_compiled_fmu(..., fmi_version=2)` | Compiled `darwin64` binary verified live in `FMPy 0.3.32`: `6` rows, `t_end=0.5`. |
| `dist/RodPendulum_v3.fmu` | `25 KB` | `scenec.emit_compiled_fmu(..., fmi_version=3)` | Compiled `aarch64-darwin` binary with pure-C99 75-symbol FMI 3.0 shim verified live in `FMPy 0.3.32`: `6` rows, `t_end=0.5`. |

## 2. Language, Compiler, SDK, Server, and Editor Surfaces

- `SceneBuilder` (`simulation/api/builder.py`, exported from `physics_engine`): fluent Python API to construct, check, run, emit, and bundle `.scene` programs across regular tiered, general law, and multi-entity coupled worlds.
- `scenec` (`simulation/api/scenec.py`): C++-style `.scene` compiler producing standalone native binaries (`-o`), C/C++17 static and shared libraries with header, `pkg-config`, and `CMakeLists.txt` (`--emit-lib`), compiled FMI 2.0 and 3.0 `.fmu` archives (`--emit-fmu`), and standalone `.pyz` bundles (`--bundle-pyz`).
- `enterprise_interop` (`simulation/api/enterprise_interop.py`, exported from `physics_engine` and `world export-artifact`): pure-stdlib binary/zlib VTK XML `.vtu` (`vtu-binary`), XDMF/raw `.xdmf` bundles (`xdmf`), and binary Gmsh v4.1 `.msh` (`gmsh-binary`).
- `serve_multiprocess` (`physics_engine/server_mp.py`, exported from `physics_engine`): multi-worker HTTP wrapper living outside `simulation/` to preserve single-threaded core enforcement (`A0.49`).
- Core architecture hardening: `simulation/solvers/_mesh_io.py` and `simulation/language/codegen/fem_fvm_c_emitter.py` remove all upward `simulation.api` and `subprocess` imports from `simulation/solvers/` (AST-enforced in `tests/test_architecture.py`). Immersed solid-mask Poisson projection in `simulation/solvers/fluid_projection.py` maintains fluid-cell divergence `1.807e-13`.
- Desktop GUI (`viz/chrome/menus.py`): CAD Studio and Sculpt Studio launch directly from the `View` menu alongside the existing 2D, 3D, and GPU 3D views.
- VS Code extension (`editors/vscode-scene/`): generated TextMate grammar (`580` keywords via `tools/language/generate_vscode_grammar.py`) and extension entry point (`extension.js`).

## 3. Live Head-to-Head Peer Benchmarks (8/8 Verticals)

Full machine-readable report: `artifacts/benchmarks/peer_suite_live.json`.
Markdown summary table: `docs/project/COMMERCIAL_BENCHMARKS.md`.
Interactive HTML page with SVG charts: `docs/site/benchmarks.html`.

All 8 verticals execute live in isolated child processes against local `scikit-fem 13.1.0`, `QuTiP 5.3.1`,
`SciPy 1.17.1`, `SymPy 1.14.0`, `MuJoCo 4.2.0`, `NumPy 2.4.6`, Apple Metal GPU (`Apple M1 Pro`),
Docker `dolfinx 0.12.0` (`PETSc 3.26.1`), Docker `OpenFOAM v2512` (`icoFoam` and `acousticFoam`),
`clang++ -std=c++17`, `FMPy 0.3.32` (FMI 2.0 and 3.0), `PyVista 0.48.4`/`VTK 9.6.2`, `ParaView 6.2.1`
`pvpython`, `Gmsh 5.0.0-git`, and `Blender 5.3.1`.

## 4. Training Corpus v4 and Showcase Bundles

Generator: `tools/language/generate_comprehensive_corpus.py`.
Report: `artifacts/training_corpus_v4/CORPUS_V4_REPORT.json`.

- Total dataset rows: `744` (`544` live-verified worlds + `200` targeted fault-injection self-repair pairs across `18` families).
- Splits: `train` `596`, `valid` `74`, `benchmark_v4` `74`, plus MLX chat JSONL under `artifacts/training_corpus_v4/mlx_data/`.
- Multi-facet showcase bundles under `worlds/library/multifacet/` and `artifacts/runs/SHOWCASE_*/`: `5/5` multi-facet showcases (`FLUID_ACOUSTIC`, `VIBRO_ACOUSTIC`, `UNIFIED_CASCADE`, `3D_FEM`, `REACTING_FLOW`) verified with `ok: true`, `phase.svg`, and `ffprobe`-passing `film.mp4`.
- Visual inspection caveat: the midpoint frame of `SHOWCASE_MULTIFACET_3D_FEM/film.mp4` shows a uniform color slab in the 2D film projection even though solved outputs (`MAX VM 1.229E+05`, `ENERGY 2186.3`, `ITERS 10`) are finite and accurate; 3D volumetric rendering for `nonlinear_fem3d` film slices remains a future renderer enhancement.

## 5. Domain AI Model (`scene-coder-7b-v4-hf` vs `scene-coder-7b-v3-hf`)

Evaluation script: `tools/language/eval_oracle_nonleaking.py` (`exclude_self=True` strict non-leaking retrieval).
RSFT v4 trainer: `tools/language/train_rsft_v4.py` (`120` iters, `lr=1.5e-5`, rank `16`, `16` layers, mixed `596` Corpus v4 + `1,192` replay rows; `val_loss` `0.616` -> `0.346` best at iter 80 -> `0.440` at iter 120; `1,556.6 s`).
Live comparison artifact: `artifacts/models/MODEL_V3_VS_V4_LIVE_EVAL.json` (`n=20` stratified held-out `benchmark_v4.jsonl`).

| Metric | `scene-coder-7b-v3-hf` | `scene-coder-7b-v4-hf` | Delta (v4 - v3) |
| --- | ---: | ---: | ---: |
| `compile@1` | `0.60` (`12/20`) | `0.60` (`12/20`) | `0.00` |
| `run@1` | `0.60` (`12/20`) | `0.60` (`12/20`) | `0.00` |
| `phase@1` | `0.60` (`12/20`) | `0.55` (`11/20`) | `-0.05` |
| `repair@2` | `0.60` (`12/20`) | `0.75` (`15/20`) | `+0.15` |
| `regular_tier_0..7` `repair@2` | `1/8` (`12.5%`) | `5/8` (`62.5%`) | `+50.0%` |
| `mean_reward` | `0.6915` | `0.6900` | `-0.0015` |
| `median_latency_s` | `37.82 s` | `29.60 s` | `-8.22 s` (`-21.7%`) |

`tools/language/ask_model.py` now prefers `scene-coder-7b-v4-hf` over `scene-coder-7b-v3-hf` based on the `+15 pp` `repair@2` gain and `-21.7%` median latency reduction under strict non-leaking evaluation. Remaining open gap: `multifacet_unified_cascade` (`0/1` on both v3 and v4) and `E502` tier mismatch (`11` hits on v4).
