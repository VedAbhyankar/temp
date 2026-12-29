# Python SDK, CLI, and MCP server

The package exposes the verified compiler, general solvers, assumption registry, and empirical
datasets through three entry points in `simulation/api/`:

- `simulation.api.sdk`: programmatic Python API returning plain records and `WorldState` snapshots;
- `world` (`simulation.api.cli`): command-line compiler, runner, emitter, and registry query tool;
- `physics-mcp` (`simulation.api.mcp_server`): zero-dependency JSON-RPC 2.0 MCP server over stdio.

## Installation

Install the package in editable mode inside the project environment:

```bash
pip install -e .
```

The solver core, SDK, CLI, and MCP server use the Python standard library alone. Optional extras
install the desktop sandbox (`pip install -e ".[viz]"`) or developer tools (`pip install -e ".[dev]"`).

## Python SDK

Compile, execute, inspect, or emit native code from any `.scene` source string or file path:

```python
from simulation.api import sdk

result = sdk.run_scene(
    """
world demo
  body ball mass 1 kg at (0 m, 10 m) velocity (0 m/s, 0 m/s)
  gravitation earth at (0 m, -6371008.8 m) mass 5.972168e24 kg
  ask ball.y at 1 s
""",
    backend="emitted-c",
)
print(result.ok, result.answers)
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
- `sdk.WorldState`, `sdk.WorldRunner`, `sdk.FieldSlot`, and the solver `Term` adapters compose multi-physics worlds directly from Python.

## Command-line interface

```bash
world check worlds/action/KEPLER_ORBIT.scene --json
world run worlds/action/KEPLER_ORBIT.scene --backend emitted-c --json
world emit worlds/action/KEPLER_ORBIT.scene --target wasm --json
world principles worlds/action/KEPLER_ORBIT.scene --json
world theory worlds/action/KEPLER_ORBIT.scene --json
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
stdio transport. It exposes 8 tools (`physics_check`, `physics_run`, `physics_principles`,
`physics_theory`, `physics_emit`, `physics_assumptions`, `physics_datasets`, `physics_theory_tree`)
and 2 resources (`physics://theory-tree`, `physics://language-grammar`).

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
