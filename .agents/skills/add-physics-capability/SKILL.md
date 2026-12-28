---
name: add-physics-capability
description: >-
  Use this skill when adding a new physical theory, solver capability, general language law row,
  assumption, bend, dataset, or world program to physics-engine under docs/project/GOAL.md.
---

# Adding a Physics Capability

Follow `docs/project/GOAL.md` and `docs/project/plans/general_solver_rework.md`: every theory enters the general solver as a law evolved numerically for arbitrary worlds, with closed forms and presets serving as checks and opt-in granular limits.

## Steps

1. Start from an arbitrary world the solver cannot yet compute:
   - Write the problem down as a `.scene` program (preferring general rows: `lagrangian`, `hamiltonian`, `density`, `euclidean`, `gauge`, `equation`, `constraint`, `dissipation`) or a concrete initial-value / boundary-value problem.
   - Confirm whether an existing general engine (`action_world.py`, `field_world.py`, `field_equation.py`, `equation_world.py`, `field_ensemble.py`, `gauge_ensemble.py`, `numrel/`) can be extended cleanly, avoiding new hardcoded one-off `Scene` methods or `_at_rest` calculator stubs.
2. Design the mathematics and physics modules:
   - Place domain-independent math in `mathematics/` (`math` + `mathematics` imports only) and physical laws in `physics/<domain>/` (`math` + `mathematics` + `physics` imports only).
   - Add top-level `TIER = (number, "letter")` matching `physics/tiers.py`, check for later-tier imports or identifier leaks (`tests/test_architecture.py`), and log any re-opening of a closed tier in `docs/notes/tier_notes/tier<N>.md` and `REOPENED` if needed.
   - Keep `Quantity`, `Vector`, `decide()`, and `enforce()` intact throughout; preserve strict IEEE 754 flags (`-frounding-math -fno-fast-math -ffp-contract=off`) in any emitted C99 code.
3. Register assumptions and bends:
   - Check the next free `A<tier>.<n>` id with `python3 tools/assumptions_table.py`.
   - Add each assumption to `physics/assumptions/tier<N>.py` (or `simulation/tier_assumptions/`), cite its id on the line of its `enforce()` check, and register any alternate-universe bend in `simulation/bends.py`.
   - Regenerate assumption tables with `python3 tools/assumptions_table.py`.
4. Add traced empirical data when checking against experiment (`docs/guides/data.md`):
   - Add a record in `simulation/datasets/` with full source citation, raw printed units converted in code, and standard uncertainty (`measured`, `upper_limit`, `scatter_estimated`, or `stated`).
   - Attach model error for any truncated theory and verify the `3σ` / `5σ` comparison verdict.
5. Wire the `.scene` world and verify directly:
   - Add or update the `.scene` program in `worlds/` (mandatory for `CUT_OVER` tiers `0` through `7`), run `python3 tools/world.py stage check`, `lint`, and `run`, and inspect `python3 tools/run_preset.py <KEY>` on CPython if linked to a preset.
   - Write lean, physics-focused tests checking laws, conservation, convergence order, assumption refusals, and empirical agreement. Mark tests taking more than a few seconds with `@pytest.mark.slow`.
6. Run the `physics-verification` skill (scoped tests, `test_architecture.py`, `test_style.py`, `tools/style.py scan`, and `--check` builders) and format modified Python with `black -q -l 100`.
