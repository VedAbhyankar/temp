---
name: book-and-figures
description: >-
  Use this skill when drafting, rewriting, reviewing, or building chapters, interludes, SVG figures,
  JS applets, or bibliographic dossiers in docs/book/ and tools/book_figures/.
---

# Authoring and Building the Physics Book

Produce publication-grade historical physics exposition matching `docs/book/MODELS.md` and `docs/book/STYLE.md`, backed by live engine calculations and clean geometry-led SVG figures.

## Steps

1. Read the reference specs before writing:
   - Check the chapter plan, paper ids, and required worlds in `docs/book/OUTLINE.md` and `docs/book/papers.json`.
   - Read the matching voice, opening, proof, example, and citation guidance in `docs/book/MODELS.md` and `docs/book/STYLE.md`.
   - Check `docs/book/notation.md` so every symbol and term stays consistent across chapters.
2. Draft or edit chapter Markdown under `docs/book/src/`:
   - Keep the main text as a pure physics book: zero narration of the engine, sandbox, tiers, or assumption ids outside collapsed `::: sim` blocks.
   - Let history set the order of the argument without writing "historically, ..." commentary; derive results with the mathematics of the period and place modern transcriptions in `::: forms` / `::: modern` blocks.
   - Include concrete worked `::: example` blocks, end-of-chapter problems, and traced primary-source notes (`[@paper_id]`). Mark any unread source explicitly in `docs/book/dossiers/`. Avoid fabricating historical numbers or page locators.
   - Check `{{ref:...}}` targets carefully against `docs/book/src/book.md` so new chapter numbers never collide with legacy chapters.
3. Build figures and applets from computed geometry and runs:
   - Place shared SVG primitives in `tools/figlib/` and chapter figures in `tools/book_figures/`. Keep figures crisp, plain, and journal-styled (no gradients, glows, or stock bitmaps).
   - Ensure every quoted simulation number comes from a CPython run (or `{{eval:...}}` / saved run JSON) with matching units.
   - If updating JS ports or applets under `docs/book/applets/` or `docs/book/port/`, run Deno differential tests via `tools/test.sh tests/test_book.py`.
4. Build and inspect visually:
   - Rebuild incrementally with `python3 tools/build_book.py --jobs 8 --cache` and verify cleanliness with `python3 tools/build_book.py --check --jobs 8 --cache`.
   - Verify zero leaked `$` signs in generated HTML.
   - Check SVG label overlaps and responsive layout at both 1000 px and 390 px using `python3 tools/figlib/check.py <page>` and `QT_QPA_PLATFORM=offscreen python3 tools/screenshot.py book <slug>`.
5. Run `python3 tools/style.py scan` (must return 0 hits) and scoped `tools/test.sh tests/test_book.py tests/test_style.py`.
