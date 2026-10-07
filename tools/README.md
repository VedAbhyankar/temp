# Tools

Scripts for working on the engine. Run each from the repository root with the project's Python, `/opt/anaconda3/envs/physics-engine/bin/python` on the machine the engine was built on; any Python 3.11 with PySide6 6.11 and pytest will do. None of them computes physics: each reads the engine and the simulation, as the sandbox does.

| Script | What it does |
|---|---|
| `test.sh` | The test suite with the settings it needs (Qt offscreen, no bytecode, Deno on the PATH). `tools/test.sh` runs everything, about 20 minutes; `tools/test.sh tests/test_tier5_fields.py -k curl` passes pytest's arguments through. |
| `run_preset.py` | Runs a preset and prints what the sandbox would show: every body's place and velocity with their ranges and the calculator's, the system's totals beside their start, the laws and their verdicts, the events and whether each was validated. `--at 0.5 1 2` prints at those times, `--every 100` every 100 steps, `--contacts` each contact as it is logged (its points, normals, impulses, velocities and the laws it kept), `--list` lists every preset. Every number an explainer, a note or a walkthrough quotes is read this way. |
| `screenshot.py` | Pictures to look at: `screenshot.py sandbox KEY 200` draws the sandbox offscreen with a preset after 200 steps; `screenshot.py guide tier5_earth` draws a guide page in headless Chrome and cuts it into readable pieces, and `screenshot.py book chapter0` a page of the book. Set `SCRATCH` to choose the folder and `CHROME` the browser. |
| `build_guide.py` | Builds every guide page in `docs/guide/` from its template: `docs/guide/template.html` (the guide to dimensions and error ranges) and each `docs/guide/pages/<name>.html`, plus `docs/guide/index.html`. Code is cut from the engine's files with line numbers, every `>>>` line is run as the page is built, drawings come from `guide_figures.py`. `--check` exits 1 if a page on disk is stale; `tests/test_guide.py` checks the same. |
| `guide_figures.py` | The guide pages' drawings, each a function returning SVG (or an HTML table) made from the engine's own numbers; a page names one with `{{svg:NAME}}`. |
| `assumptions_table.py` | Writes the table of every assumption in `docs/ASSUMPTIONS.md` from the registries. `--check` says whether it is current; `tests/test_assumptions_doc.py` checks it. Run it after adding an assumption. |
| `build_book.py` | Builds the book, [`docs/book/index.html`](../docs/book/index.html): each chapter, interlude and appendix written in `docs/book/src/` becomes a page of `docs/book/`, numbered across the book, with the contents page by parts (`index.html`), the list of figures (`figures.html`), the chronology, glossary, bibliography and two indexes from the apparatus files `docs/book/*.json` (read and checked against `docs/book/schemas/` by `book_apparatus.py`, which writes the works cited in Chicago's forms), and `numbers.json`; the plan of parts is `docs/book/src/book.md`. The Markdown is `book_markdown.py`'s, the equations `book_math.py`'s (Unicode to MathML); the guide's directives are imported from `build_guide.py`; figures come from `book_figures/chNN.py`, applets from `docs/book/applets/chNN.js`. It also numbers the lessons' figures and equations for the lessons window (`docs/tier_notes/numbers.json`). `--check` exits 1 if a page is stale; `tests/test_book.py` checks the same. How to write a chapter: [`docs/book/README.md`](../docs/book/README.md). |
| `book_figures/` | The book's drawings, one module per chapter (`ch03.py`; `inta.py` for an interlude, `appa.py` for an appendix) and the lessons' (`tier0.py`, `tier1.py`), each function returning SVG made from the engine's own numbers; a chapter names one with `{{svg:ch03.NAME}}`. `_draw.py` holds the marks they share. |
| `style.py` | `style.py scan` checks every tracked text file, the guide pages' templates and the book's applets, against the word style in `docs/STYLE.md`. It must report 0 hits before a commit. |
| `benchmark.py` | The speed baseline: `record` runs every preset to its stop and writes every reading, every float as its exact `float.hex()`, to `benchmark_reference.json.gz`; `check` reruns and compares bit for bit; `time` times ten presets and the test suite's groups. See "The speed baseline" below. |

Black formats Python with a line length of 100: `black -q -l 100 <files>`.

## The speed baseline

A change that makes the engine faster must not change one result. `tools/benchmark.py` (standard library and the project's own modules) holds the proof.

```sh
python tools/benchmark.py record [--out PATH] [--jobs N] [--timeout S] [--only KEYS]   # about 40 minutes with 4 jobs
python tools/benchmark.py check  [--ref PATH] [--jobs N] [--timeout S] [--only KEYS]   # the same time; exit 1 on any difference
python tools/benchmark.py time   [--repeat N] [--presets-only | --groups engine ...] [--json PATH] [--compare PATH]
```

- `record` runs every preset in `simulation.presets.ALL` in a process of its own (`--jobs` at once, `--timeout` seconds each) to its stop, as `run_preset.py` does, and walks what the sandbox reads of it: `readings.snapshot` (every body's place, velocity and radius, the system's quantities, the events, the stop message), the springs, strings, relativity, Lagrangian and evidence readings, the gas and system report lines, a digest of the whole history, and the snapshot again at steps 1, 100 and 1000. Every float is its `float.hex()`, a Quantity its value, radius and dimension, a vector its components; nothing is dropped, and a preset that raises or runs past the limit records that. The reference is `tools/benchmark_reference.json.gz` (a plain `.json` path works as well); a partial `--only` record updates the file it names.
- `check` reruns and prints each difference as the preset, the path, the value expected and the value got, also a preset held by one side only; it exits 1 on any. Run it before and after a change to the engine.
- `time` times ten presets, best of `--repeat` (3), and the groups of `.github/workflows/tests.yml` (engine, simulation, sandbox, docs and architecture) under pytest, in a table; `--json` saves it, and `--compare` sets a later run beside a saved one. `tools/benchmark_baseline.json` holds the timings of main when the baseline was made. Wall times in the reference are indicative only, taken with four presets at once.
