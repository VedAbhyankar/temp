# Physics engine from scratch

A first-principles verified physics compiler, general numerical solver suite, and graduate-level laboratory built in
100% pure Python 3.11+ standard library.

Every computed number carries an SI dimension and an outward-rounded binary64 interval (`A0.7`) or an explicit
estimate label. Every physical precondition cites a registered `A<tier>.<n>` assumption on the line of its check
(`A0.49`).

Start here:

- Graphical documentation portal: [docs/site/index.html](docs/site/index.html) (overview, mathematics, physics,
  simulation, `.scene` language reference, packaging, MCP, and small-model training).
- Governing specification and rules: [docs/project/GOAL.md](docs/project/GOAL.md) and [AGENTS.md](AGENTS.md).
- Interactive module dependency graph (0 cycles across all tracked files):
  [docs/project/dependency_graph.html](docs/project/dependency_graph.html).
- Language specification, tutorial, and 8-stage pipeline:
  [docs/language/specification.md](docs/language/specification.md),
  [docs/language/pipeline.html](docs/language/pipeline.html), and
  [docs/language/tutorial/README.md](docs/language/tutorial/README.md).
- Volume I graduate monograph: [docs/book/index.html](docs/book/index.html).
- Lab guide pages: [docs/lab/guide/index.html](docs/lab/guide/index.html).

## Package layout

```
physics_engine/   top-level Python facade (SDK, sweeps, fit_scene, pure-Python solvers, exporters, RLVR verifier)
mathematics/      six subpackages: core, geometry, linalg, special, analysis, spectral
physics/          twenty domain packages (Tiers 0 to 19), theories/ tree, and assumptions/ registry
simulation/       Scene shell, 8-stage .scene language compiler, pure-Python solvers, numrel/, API/MCP,
                  observables, epistemic data engine, presets, and 122 cited empirical datasets
viz/              PySide6 desktop sandbox (reads simulation alone, computes zero physics)
web/workbench/    browser workbench streaming binary PES1 trajectories from `world serve`
figures/          standalone SVG figures
worlds/           489 .scene world programs and reusable parts/
tools/            builders, verification gates, corpus exporter, and CLI helpers (tools/README.md)
tests/            scoped tier, solver, compiler, API, architecture, and style test modules
docs/             site/, language/, project/, lab/, notes/, guides/, and book/ (docs/README.md)
```

Package explainers: [mathematics/README.md](mathematics/README.md), [physics/README.md](physics/README.md),
[simulation/README.md](simulation/README.md), [viz/README.md](viz/README.md),
[tests/README.md](tests/README.md), and [worlds/README.md](worlds/README.md).

## Install and run

Core solvers, the `.scene` compiler, CLI (`world`), and MCP server (`physics-mcp`) use Python 3.11+ and the
standard library with zero third-party numeric dependencies.

```bash
pip install -e .                                       # core library + `world` and `physics-mcp`
pip install -e ".[viz,dev]"                            # add PySide6 sandbox, pytest, and black

world check worlds/action/ROD_PENDULUM.scene
world run worlds/action/ROD_PENDULUM.scene --backend emitted-py
world sweep worlds/action/DAMPED_OSCILLATOR.scene --param step --values "0.004 s,0.002 s,0.001 s"
world verify worlds/action/ROD_PENDULUM.scene --conservation
world serve                                            # browser workbench at http://127.0.0.1:8765/
physics-mcp                                            # stdio JSON-RPC 2.0 MCP server
python3 -m viz                                         # PySide6 desktop sandbox
tools/test.sh tests/test_sdk_and_mcp.py tests/test_architecture.py tests/test_style.py
```
