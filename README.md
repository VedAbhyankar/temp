# Physics Engine From Scratch

A first-principles verified physics compiler, general numerical solver suite, cinema renderer, graduate monograph,
and domain-model training platform built on a 100% pure Python 3.11+ standard-library core.

Every computed scalar carries an SI dimension and an outward-rounded binary64 interval (`A0.7`) or an explicit
estimate label. Every physical precondition checks a registered `A<tier>.<n>` assumption (`A0.49`).

## Core Invariants

- Zero third-party numeric packages (`numpy`, `scipy`) and zero C/C++/`ctypes` extensions in `mathematics/`,
  `physics/`, `simulation/`, `physics_engine/`, `viz/`, `figures/`, or `tests/`.
- Two-layer design (`docs/project/GOAL.md`): general numerical solvers lead by default; opt-in granular constructs,
  presets, and adaptive hand-offs serve pedagogy and verification.
- Mandatory Phase-Space SVG output on every `.scene` run, including diagnostic fault diagrams when compilation or
  execution fails.
- Zero cyclic dependencies across all tracked source files (`tools/dep_graph.py --check`).

## Quick Start

```bash
pip install -e .                                      # pure-stdlib core + `world` and `physics-mcp` CLIs
world exec worlds/frontier/FRONTIER_HENON_HEILES_CHAOS.scene --out out/henon --no-video
```

`world exec` compiles and solves the program and writes `solution.json`, `trajectory.csv`, `phase.svg`,
`principles.txt`, `player.html` (interactive Canvas playback + in-browser WebM capture), `README.md`, and
`film.mp4` (when PySide6 and `ffmpeg` are installed).

See [RUNME.md](RUNME.md) for granular copy-paste commands across every CLI, SDK, browser, Docker, cinema, book,
and ML workflow.

## Asset & Surface Map

| Surface | Location | Scope |
|---|---|---|
| Core Python SDK & Exporters | `physics_engine/` | `compile_scene`, `run_scene`, `solve_and_bundle`, `phase_svg`, `sweep_scene`, `fit_scene`, `compare_universes`, CSV/`.npy`/VTK/WAV exporters |
| Mathematics Kernel | [mathematics/](mathematics/README.md) | 6 subpackages: `core` (intervals, units), `geometry`, `linalg`, `special`, `analysis` (symbolic AD, Radau IIA, Lohner), `spectral` |
| Physics Theory Library | [physics/](physics/README.md) | 20 domain packages (Tiers 0–19), `theories/` tree, registered `assumptions/` |
| `.scene` Language & 23 General Solvers | [simulation/](simulation/README.md) | 8-stage compiler, interval Python emitter, all pure-Python solvers wired natively (Lagrangian/Hamiltonian, ODE/DAE, field PDEs, 2D/3D Maxwell FDTD + Drude, Navier-Stokes 2D, 2D/3D Vibro-Acoustics + virtual microphones/WAV, TDSE/GPE 1D-3D, Lindblad open QM, Dirac 1D, Elasticity 2D, MHD/Vlasov plasma, Sturm-Liouville/Hartree-Fock, QFT RG/Casimir, U(1)/Z(N)/SU(2)/SU(3) lattice gauge, Euclidean path integrals, 3+1 BSSN NumRel, Discrete-to-Continuous bridges, two-way `couple`, mid-run `bend ... at`) |
| Verified World Corpus | [worlds/](worlds/README.md) | 969 standalone `.scene` worlds (`tier0`–`tier7`, `action`, `fields`, `equations`, `frontier`, `qm_series`, `library`, `problems`, `films`, `showcase`, `book`, `ideal`, `parts`) |
| Empirical Datasets | `simulation/datasets/` | 122 cited primary-source datasets with uncertainties (`A0.40`) |
| Interactive Desktop & Web UIs | `viz/`, `web/workbench/`, `web/wasm/` | PySide6 desktop sandbox, local HTTP PES1 workbench (`world serve`), zero-server Pyodide WebAssembly Studio (53 curated worlds) |
| Cinema Engine | `viz/film/`, `films/` | 12 layouts including 3D OpenGL 4.1 HDR `field3d` (`mesh_cinema.py`), universal `field_cinema` (heatmaps, Bloch spheres, discrete-continuous splits, microphone oscilloscopes), `space`, Dirac `levels`, `heat engine`, retarded `light`, and 2D `plane` + optional physical WAV audio |
| Monographs & Docs Portal | [docs/book/index.html](docs/book/index.html), [docs/book_qm/index.html](docs/book_qm/index.html), [docs/site/index.html](docs/site/index.html) | Volume I (61 HTML pages + LaTeX `volume1.tex`), Volume II: *The Genesis of Quantum Mechanics* (18 chapters, 25 HTML pages, 18 computed SVG figures, 40 worlds, 6 1080p films), and 9-page interactive docs portal |
| Packaging, IDE & AI | `dist/`, `Dockerfile`, `editors/vscode-scene/`, `tools/language/` | Pure-Python wheel, multi-stage Docker stack, MCP server (`physics-mcp`), VS Code extension, frozen 70/30 corpus (`build_master_corpus.py`), detached resumable MLX SFT + GRPO/RLVR daemon (`launch_detached_training.py`), and production `world ask` (`--constrained`, defaults manifest, auto-MP4) |

## Key Documentation Links

- Operator commands & workflows: [RUNME.md](RUNME.md)
- Governing architecture & goals: [docs/project/GOAL.md](docs/project/GOAL.md), [AGENTS.md](AGENTS.md)
- Interactive documentation portal: [docs/site/index.html](docs/site/index.html)
- Interactive dependency graph: [docs/project/dependency_graph.html](docs/project/dependency_graph.html)
- `.scene` language specification: [docs/language/specification.md](docs/language/specification.md)
- Graduate monograph (HTML & LaTeX): [docs/book/index.html](docs/book/index.html)
