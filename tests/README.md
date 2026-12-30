# tests

Verification checks for every layer, solver, tier, preset, compiler stage, and product interface.

## Profiles (`tools/test.sh`)

```bash
tools/test.sh --smoke      # fast core gate: architecture, style, emit, SDK/MCP, engineering, fluid/quantum, acoustics, frontier
tools/test.sh --e2e        # full end-to-end interface verification (tests/test_e2e_all_interfaces.py)
tools/test.sh --worlds     # parallel judge across all standalone .scene worlds
tools/test.sh --fast [N]   # parallel suite skipping slow nightly sweeps (default: 8 workers)
tools/test.sh tests/x.py   # run one module or selector
```

Registered pytest markers live in `pyproject.toml`: `slow`, `e2e`, `viz`, `worlds`, and `book`.

## Key Project-Wide Modules

- `test_architecture.py`: enforces one-way package imports, pure-Python stdlib core (zero `numpy`/`scipy`/`ctypes`/`.c`), single-threading (`A0.49`), and `TIER` DAG ordering.
- `test_style.py`: enforces prose and word-style rules via `tools/style.py scan`.
- `test_e2e_all_interfaces.py`: verifies isolated wheel imports, all `world` CLI subcommands, compiled C99 binary numerical parity, FMI 2.0 FMU export, SDF fluid/Maxwell/materials/Sobol/variant/Gym APIs, live HTTP Workbench (`world serve`), live `physics-mcp` stdio JSON-RPC, PySide6 offscreen sandbox, and static HTML/JS/editor/Docker/workflow integrity.
- `test_engineering_and_geometry.py`: CSG/SDF/STL geometry, C99/WGSL emitters, `optimize`, `uq`, `certify`, `grade`, and pilot pack scenes.
- `test_ask_model_hybrid.py`: defaults manifest, overrides, mocked `--backend api`, and `--csv` calibration.
- `test_fluid_and_quantum.py`: pure-Python 2D Navier-Stokes Chorin projection and 1D/2D Crank-Nicolson quantum verification.
- `test_book.py` and `test_guide.py`: generated monograph and guide freshness checks.
- `test_tier*.py`, `test_language_*.py`, `test_viz_*.py`, `test_simulation_*.py`: tier derivations, compiler stages, sandbox UI, and preset checks.

Shared helpers live in `conftest.py`, `range_checks.py`, `rigor_helpers.py`, `registry_checks.py`, `explainer_format.py`, and `fixtures/`.
