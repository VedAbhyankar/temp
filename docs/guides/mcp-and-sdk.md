# Python SDK, CLI, and MCP server

The package exposes the verified compiler, general solvers, assumption registry, empirical datasets,
scientific exporters, parameter sweeps, and RLVR candidate verifier through four entry points:

- `physics_engine`: top-level Python facade (`import physics_engine as pe`);
- `simulation.api.sdk`, `sweep`, `exporters`, `verifier`: programmatic Python APIs returning plain records and `WorldState` snapshots;
- `world` (`simulation.api.cli`): command-line compiler, runner, emitter, sweep driver, RLVR grader, and registry query tool;
- `physics-mcp` (`simulation.api.mcp_server`): zero-dependency JSON-RPC 2.0 MCP server over stdio.

## Installation

Install the package in editable mode inside the project environment:

```bash
pip install -e .
```

The solver core, SDK, CLI, and MCP server use the Python standard library alone. Optional extras
install the desktop sandbox (`pip install -e ".[viz]"`) or developer tools (`pip install -e ".[dev]"`),
or both (`pip install -e ".[all]"`).

## Python facade and SDK

Compile, execute, sweep, export, verify, or emit native code from any `.scene` source string or file path:

```python
import physics_engine as pe

src = """scene "Harmonic Oscillator"
  no_evidence "analytic cosine check: x(t) = cos(t)"

tier 10
axes 1
step 0.04 s
theory newtonian
  integrator yoshida4

body Bob
  mass 1 kg
  place 1 m
  velocity 0 m/s

potential spring = 0.5 * (1 N/m) * Bob.x^2
stop at 1 s
ask Bob.x at 1 s as "x_end"
"""

result = pe.run_scene(src, backend="reference")
print(result.ok, result.answers)

report = pe.sweep_scene(src, "step", ["0.08 s", "0.04 s", "0.02 s"])
print("Richardson order:", report.convergence_order())

score = pe.score_scene_candidate(src, require_principles=True, require_conservation=True)
print("RLVR reward:", score.reward, score.stages)
```

Exported SDK functions:

- `sdk.compile_scene(source, file="<memory>.scene")` and `sdk.compile_file(path)` validate and lower a `.scene` program.
- `sdk.run_scene(source, backend="reference" | "emitted-c" | "emitted-py")` and `sdk.run_file(path, backend=...)` execute a program and return outward-rounded binary64 answers, watches, and verdicts.
- `sdk.emit_scene(source, target="c" | "python" | "wasm")` generates standalone code for outward-rounded intervals.
- `sdk.inspect_principles(source)` derives symbolic Euler-Lagrange or Hamilton equations, Noether symmetries, and active assumptions.
- `sdk.infer_theory(source, precision=None, verify=False, adaptive_map=False)` and `sdk.theory_tree()` inspect two-axis theory placement and adaptive handover boundaries.
- `sdk.list_assumptions(tier=None, query=None)` and `sdk.get_assumption(aid)` query all 500 registered `A<tier>.<n>` assumptions and bends.
- `sdk.list_datasets(query=None)`, `sdk.get_dataset(key)`, and `sdk.compare_with_dataset(value, key)` evaluate empirical agreement in combined standard uncertainties (`3σ` agrees, `5σ` disagrees) across all 112 empirical datasets.
- `sdk.list_worlds(category=None)` enumerates `.scene` programs in `worlds/`.
- `pe.sweep_scene(source, parameter, values, backend=...)` varies `step`, `let <name>`, or `{name}` placeholders, computes empirical Richardson convergence order, and exports CSV.
- `pe.export_csv`, `pe.export_npy` / `pe.load_npy` (NumPy `.npy` v1.0), and `pe.export_vtk` (VTK Legacy `STRUCTURED_POINTS`) export trajectories and 1D/2D/3D solver grids with zero third-party packages.
- `pe.score_scene_candidate(source, ...)` grades `.scene` candidates deterministically on `[0.0, 1.0]` with structured `repair_feedback` for RLVR/GRPO training and MCP self-repair.
- `sdk.WorldState`, `sdk.WorldRunner`, `sdk.FieldSlot`, and the solver `Term` adapters compose multi-physics worlds directly from Python.

## Command-line interface

```bash
world check worlds/action/ROD_PENDULUM.scene --json
world run worlds/action/ROD_PENDULUM.scene --backend emitted-c --json
world emit worlds/action/ROD_PENDULUM.scene --target wasm --json
world sweep worlds/action/DAMPED_OSCILLATOR.scene --param step --values "0.004 s,0.002 s,0.001 s" --csv out.csv
world verify worlds/action/ROD_PENDULUM.scene --conservation --json
world principles worlds/action/ROD_PENDULUM.scene --json
world theory worlds/action/ROD_PENDULUM.scene --json
world assumptions --tier 0 --json
world datasets --json
world tree --json
world worlds --category book --json
world mcp
world serve --host 127.0.0.1 --port 8765
```

Every subcommand accepts `--json` for machine-readable output.

## MCP server

The `physics-mcp` entry point speaks both newline-delimited JSON-RPC 2.0 and `Content-Length` framed
stdio transport. It exposes 10 tools (`physics_check`, `physics_run`, `physics_principles`,
`physics_theory`, `physics_emit`, `physics_sweep`, `physics_verify_candidate`, `physics_assumptions`,
`physics_datasets`, `physics_theory_tree`) and 2 resources (`physics://theory-tree`,
`physics://language-grammar`).

Configure an MCP client with the installed executable:

```json
{
  "mcpServers": {
    "physics-engine": {
      "command": "physics-mcp",
      "args": []
    }
  }
}
```

To run without installing into `PATH`, set `"command"` to the Python interpreter and `"args"` to
`["-m", "simulation.api.mcp_server"]` with working directory set to the repository root.

## Local Web Workbench and PES1 Binary Stream

`WorldState.to_binary()` and `WorldState.from_binary()` in `simulation/solvers/state.py` serialize
outward-rounded body states and field snapshots into `PES1` binary frames for external renderers.

Run the zero-dependency local browser workbench (single-threaded stdlib HTTP server, `A0.49`
compliant):

```bash
world serve --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765/` to browse all `.scene` worlds, run reference or C99 emitted
simulations, inspect proven interval bounds, Noether principles, theory-tree placement, C99/WASM
emitted code, and scrub live `PES1` binary trajectories decoded directly in browser JavaScript.
