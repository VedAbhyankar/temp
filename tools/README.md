# Tools

Scripts for working on the engine. Run each from the repository root with the project's Python, `/opt/anaconda3/envs/physics-engine/bin/python` on the machine the engine was built on; any Python 3.11 with PySide6 6.11 and pytest will do. None of them computes physics: each reads the engine and the simulation, as the sandbox does.

| Script | What it does |
|---|---|
| `test.sh` | The test suite with the settings it needs (Qt offscreen, no bytecode, Deno on the PATH). `tools/test.sh` runs everything, about 20 minutes; `tools/test.sh tests/test_tier5_fields.py -k curl` passes pytest's arguments through. |
| `run_preset.py` | Runs a preset and prints what the sandbox would show: every body's place and velocity with their ranges and the calculator's, the system's totals beside their start, the laws and their verdicts, the events and whether each was validated. `--at 0.5 1 2` prints at those times, `--every 100` every 100 steps, `--list` lists every preset. Every number an explainer, a note or a walkthrough quotes is read this way. |
| `screenshot.py` | Pictures to look at: `screenshot.py sandbox KEY 200` draws the sandbox offscreen with a preset after 200 steps; `screenshot.py guide tier5_earth` draws a guide page in headless Chrome and cuts it into readable pieces, and `screenshot.py book chapter0` a page of the book. Set `SCRATCH` to choose the folder and `CHROME` the browser. |
| `build_guide.py` | Builds every guide page in `docs/guide/` from its template: `docs/guide/template.html` (the guide to dimensions and error ranges) and each `docs/guide/pages/<name>.html`, plus `docs/guide/index.html`. Code is cut from the engine's files with line numbers, every `>>>` line is run as the page is built, drawings come from `guide_figures.py`. `--check` exits 1 if a page on disk is stale; `tests/test_guide.py` checks the same. |
| `guide_figures.py` | The guide pages' drawings, each a function returning SVG (or an HTML table) made from the engine's own numbers; a page names one with `{{svg:NAME}}`. |
| `assumptions_table.py` | Writes the table of every assumption in `docs/ASSUMPTIONS.md` from the registries. `--check` says whether it is current; `tests/test_assumptions_doc.py` checks it. Run it after adding an assumption. |
| `build_book.py` | Builds the book in `docs/book/`: each tier's notes, `docs/tier_notes/tierN.md`, become `chapterN.html`, with `index.html` and `numbers.json` (the figure and equation numbers the lessons window shows). The Markdown is `book_markdown.py`'s, the equations `book_math.py`'s (Unicode to MathML); the guide's directives are imported from `build_guide.py`; figures come from `book_figures/tierN.py`, applets from `docs/book/applets/tierN.js`. `--check` exits 1 if a page is stale; `tests/test_book.py` checks the same. How to write a chapter: `docs/book/README.md`. |
| `book_figures/` | The book's drawings, one module per tier, each function returning SVG made from the engine's own numbers; a chapter names one with `{{svg:tierN.NAME}}`. `_draw.py` holds the marks they share. |
| `style.py` | `style.py scan` checks every tracked text file, the guide pages' templates and the book's applets, against the word style in `docs/STYLE.md`. It must report 0 hits before a commit. |

Black formats Python with a line length of 100: `black -q -l 100 <files>`.
