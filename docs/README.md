# docs

The sitemap of `docs/`. Five folders hold the documents, and the guides at the top are read first.

- `guides/`: the guides that bind the project: `agent-operations.md`, `agent-delegation.md`, `research-guide.md`, `style-guide.md`, `project-style.md`, `data.md`. Index: `guides/README.md`.
- `project/`: how the project is run. `plans/` holds the live plans, `status.md`, `architecture.md`, `decisions.md` and the owner's notes (`owner_notes_<date>.md`); `plans/archive/` holds the finished plans. `reviews/` holds the reviews of finished work. `sources/` holds `TO_READ.md` and `UNVERIFIED.md`. `reference/` holds the owner's style references, quoted as given. README: `project/README.md`.
- `notes/`: the engineering record. `tier_notes/` holds the lesson of each tier (`tier0.md` to `tier19.md`), with `numbers.json` and `figures/`. `assumptions/` holds one generated table per tier. `rigor/` holds one audit per tier. Loose files: `ASSUMPTIONS.md`, `RIGOR_AUDIT.md`, `UNIVERSES.md`. README: `notes/README.md`.
- `lab/`: what a reader at the sandbox uses. `walkthrough/` holds one walkthrough per tier. `guide/` holds the guide pages in `pages/`, the built `index.html` and `correctness.html`. `assets/` holds the recorded cylinder sweep and its figure. Loose files: `FEEDBACK.md`, `performance.md`, `language_coverage.md`. README: `lab/README.md`.
- `../simulation/language/MANUAL.md`: the reader's manual of the scene language: what a program is, how to run, check, write and open one, every statement, and what it cannot yet say.
- `book/`: the book. `NN-*.html` are the chapters, `src/` their sources, `STYLE.md` and `OUTLINE.md` the rules they follow, `applets/` the instruments, `dossiers/` the source dossiers, `schemas/` the data schemas. `history/` holds the road-tree of physics (`index.html`, `all.html`, `roadtree.json`). README: `book/README.md`.

Reading order: `guides/`, then `project/plans/status.md`, then `notes/tier_notes/`, then `lab/`, then `book/`.

Ideas the layout rests on:

- A folder holds one kind of document, and each kind has one reader: the book, the lab, the notes and the project.
- A built page is output. It comes from a script in `tools/`, and that script's `--check` mode reports a stale page.
- A path moves through `tools/docs_layout.py`, which holds the table of every move and rewrites each reference to it.

## The map of the mathematics

Every mathematical object and operation the book uses, the module that builds it, its proof and the stop that completes it: [docs/project/mathematics_map.md](project/mathematics_map.md).
