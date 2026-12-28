# Path-to-Check Verification Matrix

Match changed paths to the commands below. Always include `python3 tools/style.py scan`, `tests/test_architecture.py`, and `tests/test_style.py`.

| Changed area | Required checks |
| --- | --- |
| `mathematics/**`, `physics/**` | `tools/test.sh tests/test_tier<N>*.py tests/test_architecture.py`; check `TIER` tags and `REOPENED`; check `tools/assumptions_table.py --check` when touching `physics/assumptions/` |
| `simulation/scene.py`, `simulation/world.py`, `simulation/*_world.py` | `tools/test.sh tests/test_simulation_*.py` (scoped to subsystem) + affected `tests/test_tier*.py` + `python3 tools/run_preset.py <KEY>` on CPython |
| `simulation/language/**`, `tools/scene_tools/**` | `tools/test.sh tests/test_language*.py tests/test_emit.py` + `python3 tools/language_stages.py --check` |
| `worlds/**/*.scene` | `python3 tools/world.py stage check <file>` + `python3 tools/world.py lint <file>` + `python3 tools/world.py run <file>`; if under `worlds/parts/`, run `python3 tools/world.py pin --check` |
| `simulation/datasets/**` | `tools/test.sh tests/test_evidence*.py` + affected preset tests; verify citations and uncertainties against `docs/guides/data.md` |
| `simulation/presets/**` | `python3 tools/run_preset.py <KEY>` on CPython + matching `tests/test_tier<N>_presets.py` |
| `viz/**`, `figures/**` | `QT_QPA_PLATFORM=offscreen tools/test.sh tests/test_viz_<area>.py tests/test_architecture.py` + `QT_QPA_PLATFORM=offscreen python3 tools/screenshot.py sandbox <KEY>` |
| `docs/book/**`, `tools/book_figures/**`, `tools/figlib/**` | `python3 tools/build_book.py --check --jobs 8 --cache` + `python3 tools/figlib/check.py <page>` + `tools/test.sh tests/test_book.py -m "not slow"` |
| `docs/lab/guide/**`, `tools/guide_figures.py` | `python3 tools/build_guide.py --check` + `tools/test.sh tests/test_guide.py` (uses Deno) |
| `docs/**/*.md` (non-book) | `python3 tools/style.py scan` + `python3 tools/style.py ste <files>` |
| `tests/conftest.py`, new or slow test files | `tools/test.sh tests/test_suite_shards.py` |
