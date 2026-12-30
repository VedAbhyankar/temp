# docs

Single router for all documentation inside `docs/`.

## Start Here

- [site/tour.html](site/tour.html) — Interactive Product Tour (Scratch-style block anatomy, live gravity-bending Canvas, 4-persona walkthrough, architecture map).
- [site/index.html](site/index.html) — Graphical HTML portal (`site/codebase.html#tab=labs` hosts 7 offline interactive engine labs).
- [book/index.html](book/index.html) — Self-contained 42-chapter graduate physics monograph (Volume I HTML + `latex/volume1.tex`).

## Directory Map

- `site/` — Generated 10-page HTML portal built by `tools/build_docs.py`.
- `book/` — Main 42-chapter monograph (source in `book/src/`, Applets in `book/applets/`).
- `book_qm/` — Companion Quantum Mechanics booklet (source in `book_qm/src/`).
- `language/` — `.scene` tutorial, formal specification (`specification.md`), reference tables, and pipeline diagram.
- `project/` — Governing `GOAL.md`, `ARCHITECTURE.md`, `STATUS.md`, `DECISIONS.md`, `dependency_graph.html`, `reference/tiered_build_spec.md`, and `plans/` (unreferenced historical drafts live in `plans/archive/`).
- `guides/` — Binding operational guides (`project-style.md`, `data.md`, `mcp-and-sdk.md`, `agent-operations.md`).
- `lab/` — Sandbox guide (`sandbox.md`), walkthroughs, coverage reports, and benchmarks.
- `notes/` — Tier engineering record (`tier_notes/`), generated assumption tables (`assumptions/`), and rigor audits (`rigor/`).
- `assets/` — Generated phase-space SVG gallery (`assets/phase/`).

Generated outputs rebuild cleanly via `python3 tools/build_docs.py`, `python3 tools/build_book.py`, and `python3 tools/dep_graph.py`. Each supports `--check`.
