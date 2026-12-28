---
trigger: glob
globs: "**/viz/**/*.py, **/viz/**/*.qml, **/viz/**/*.vert, **/viz/**/*.frag, **/figures/**/*.py"
---

# Visualization, Sandbox, and Figures

## Strict Read-Only Boundary

- `viz/` and `figures/` read state from `simulation` (chiefly `simulation.readings`) and compute zero physics.
- `tests/test_architecture.py` fails on any import of `mathematics` or `physics` inside `viz/` or `figures/`, and fails on any appearance of the identifier `particle` inside `viz/`.
- Every scene choice stays a `Scene` method exposed through `viz/scene_calls.py`, so sandbox controls invoke the same API as presets and programs.

## Visual Standard and Headless Execution

- Keep text dark ink on a white or pale-paper background, reading tokens from `viz/theme.py` (`docs/project/plans/sandbox_look.md`).
- Visuals come from raw physics geometry and state readings without decorative glows, stock art, or tacky props (owner notes 176, 177).
- Always set `QT_QPA_PLATFORM=offscreen` when running Qt tests or `tools/screenshot.py` without a display.
- `viz/gpu3d/` (Qt Quick 3D) renders on screen only; offscreen Qt Quick 3D tests skip or fail without a live display surface.

## Memory and Performance Guardrails

- Creating `SandboxWindow` instances in tests leaks 30 to 70 MB per window unless closed, `deleteLater()`ed, flushed via `DeferredDelete`, and garbage-collected (`tests/conftest.py` handles this automatically for top-level windows).
- Avoid blocking the Qt play loop with unbounded synchronous step counts; respect frame time budgets and keep heavy computation out of `refresh()`.
- Avoid adding new tier-specific `QWidget` panels, bespoke one-off `viz/film/` renderers, or new mixin classes onto `SandboxWindow` without an explicit architectural decision.
