---
trigger: glob
globs: "**/mathematics/**/*.py, **/physics/**/*.py, **/simulation/**/*.py, **/simulation/**/*.c"
---

# Engine Rigour and Solver Architecture

## General Solver First

- Implement every physical theory in scope as an action, Lagrangian density, Hamiltonian, Euclidean action, or differential equation evolved numerically (`docs/project/GOAL.md`).
- Avoid adding new `_at_rest` marker-body presets or closed-form calculator stubs. Closed forms serve as checks beside numerical evolution or as explicit opt-in granular limits.
- Expose new solver capabilities so arbitrary initial conditions, arbitrary body or field counts, and two-way matter-field couplings work without naming any experiment.
- Where a theory approximates a deeper law, carry its model error (first omitted term or cited estimate) and declare its validity boundary in `physics/theories/`.

## Tier Discipline and Architecture Checks

- Declare `TIER = (number, "letter")` at top level in every non-`__init__.py` module of `mathematics/` and `physics/`, matching `physics/tiers.py`.
- Import only equal or earlier tiers. Keep later-tier concept names out of earlier-tier identifiers (`LATER_TIER_WORDS` and `LATER_TIER_NAMES` in `tests/test_architecture.py`).
- Extending a closed tier counts as a deliberate re-opening: log it in that tier's notes and add any unavoidable cross-tier identifier to `REOPENED` in `tests/test_architecture.py`.
- Keep `mathematics/` free of any import outside `math` and `mathematics`, and `physics/` free of any import outside `math`, `mathematics`, and `physics`.
- Keep `numpy`, `scipy`, `threading`, `concurrent`, `asyncio`, and `multiprocessing` out of `mathematics/`, `physics/`, and `simulation/` (exemptions for offline workers: `simulation/neptune.py`, `simulation/film_readings.py`).

## Quantities, Vectors, and Enforcement

- Represent dimensioned numbers with `mathematics.quantity.Quantity` in SI units (`A0.6`, `A0.7`). Do not compute on bare floats where proven enclosures apply.
- Use `Vector` operations (scalar times vector, dot product, cross product, magnitude). Avoid breaking vectors into components to reassemble them.
- Use `mathematics.enforcement.decide(a, relation, b)` for range comparisons so `UNDECIDED` raises `IndeterminateError` (`A0.11`).
- Route every refusal through `mathematics.enforcement.enforce(assumption_id, holds, message, error, lift=kind)` (`A0.49`) with the assumption id cited on the line of the check.
- Register every new assumption id (`A<tier>.<n>`, checked via `tools/assumptions_table.py`) in `physics/assumptions/tier<N>.py` or `simulation/tier_assumptions/`, then regenerate docs with `python3 tools/assumptions_table.py`.
- Use `scene.set_planet("earth")` for real planetary gravity near the surface. Avoid hardcoding `9.8` or `9.81`.
- Bendable alternate-universe assumptions register via `simulation/bends.py` so the check on that assumption's line changes with the bend (`A0.43`).

## C99 Kernels and Emitted Code

- Preserve IEEE 754 rounding discipline in `simulation/language/emit_targets.py` and `simulation/numrel/*.c`: compile interval kernels with `-O2 -std=c99 -frounding-math -fno-fast-math -ffp-contract=off -shared -fPIC`.
- Keep `-ffast-math` and FMA contraction off on outward-rounded C kernels; `fesetround(FE_UPWARD)` relies on strict IEEE 754 compliance.

## Presets and Measured Datasets

- Tiers listed in `CUT_OVER` (`simulation/presets/__init__.py`, currently `"0"` through `"7"`) must build every preset via `Preset.from_program` from `worlds/tierT/KEY.scene`.
- Store every empirical figure in `simulation/datasets/` with full source citation, raw printed units converted in code, and standard uncertainty (`docs/guides/data.md`, `A0.40`). Leave untraced figures out or mark them undecided via `simulation.data.stated()`.
- Format Python with `black -q -l 100`, keep functions concise, keep docstrings within 8 lines pointing derivations to `docs/notes/tier_notes/`, and split modules past about 600 lines.
