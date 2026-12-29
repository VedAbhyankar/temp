# docs

The sitemap of `docs/`. Seven folders hold the project documentation, organized by reader.

- `site/`: graphical HTML documentation portal built by `tools/build_docs.py` (`site/index.html`,
  `site/mathematics.html`, `site/physics.html`, `site/simulation.html`, `site/language.html`,
  `site/simulation-and-ai.html`).
- `language/`: the `.scene` language tutorial (`tutorial/`), formal specification (`specification.md`),
  generated reference tables (`reference/`), and interactive 8-stage pipeline (`pipeline.html`).
- `project/`: governing `GOAL.md`, `ARCHITECTURE.md`, `STATUS.md`, `DECISIONS.md`, `mathematics_map.md`,
  `dependency_graph.html`, `plans/`, `reviews/`, and `sources/`.
- `guides/`: binding project guides (`project-style.md`, `data.md`, `mcp-and-sdk.md`, `agent-operations.md`,
  `agent-delegation.md`, `research-guide.md`, `style-guide.md`). Index: `guides/README.md`.
- `lab/`: interactive lab guides (`guide/index.html`), sandbox guide (`sandbox.md`), walkthroughs, and benchmarks.
- `notes/`: engineering record (`tier_notes/tier0.md` to `tier19.md`), generated assumption tables (`assumptions/`),
  and rigor audits (`rigor/`).
- `book/`: Volume I graduate monograph (`index.html`, `00-front.html` to `37-*.html`, `latex/volume1.tex`,
  `applets/`, `dossiers/`, `STYLE.md`).

Reading order: `site/index.html`, then `project/GOAL.md`, then `language/specification.md`, then `book/index.html`.

Generated pages come from scripts in `tools/`, and each script provides a `--check` gate that exits 1 when any
output is stale.
