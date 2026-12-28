---
trigger: glob
globs: "**/docs/**/*.md, **/docs/**/*.html, **/docs/**/*.js, **/simulation/presets/explainers/**/*.md"
---

# Prose, Word Style, Book, and Explainers

## Mandatory Word Style (`tools/style.py scan`)

Every tracked `.py`, `.md`, `.txt`, `.toml`, guide template, and book applet outside `SKIP` in `tools/style.py` must pass `python3 tools/style.py scan` with 0 hits (`tests/test_style.py`).

- Follow the banned-phrase list in `docs/guides/project-style.md`: state positive facts directly without negative definitions, intensifiers, foils, staged framing, or closing back-references.
- Avoid typographic emphasis in prose: zero `**bold**` or `__bold__` outside headings and code blocks (tables included), zero `<strong>`/`<b>` in guide templates or applets, zero callout prefixes (`Note:`, `Important:`, `Warning:`, `Tip:`, `Caution:`, `Key point`), zero run-in italic labels, zero emoji, and zero exclamation marks.
- Italics belong only to a term at its definition, book or paper titles, and inline math symbols.
- Put assumption ids (`A0.29`, `A5.4`) in parentheses after the claim they support; use them as references only.

## Simplified Technical English (Non-Book Markdown)

- Every Markdown document outside `docs/book/` (except `archive/`, owner notes, and verbatim `docs/project/reference/`) follows ASD-STE100 (`docs/guides/project-style.md`).
- Keep procedural sentences to 20 words or fewer, descriptive sentences to 25 words or fewer, paragraphs to 6 sentences or fewer, active voice, and at most 3 stacked nouns.
- Check edited files with `python3 tools/style.py ste <paths>` and fix flagged sentences.

## The Book (`docs/book/`)

- `docs/book/` is exempt from `tools/style.py`'s technical-doc regexes so prose keeps natural scholarly cadence.
- Write at a self-contained graduate+ monograph level after `docs/book/MODELS.md` (Arnold, Weinberg, Landau-Lifshitz, MTW, Shankar, Tao, Stein-Shakarchi, Nahin). Derive the mathematical machinery rigorously from first principles without freshman filler.
- Keep the main text as an independent physics book: zero narration of the engine, sandbox, tiers, or assumption ids outside collapsed `::: sim` blocks, and zero synthetic simulation-run busywork in main prose.
- Include rigorous worked `::: example` blocks, non-trivial graduate problems, and traced primary-source notes (`[@paper_id]`). Mark unread sources explicitly in `docs/book/dossiers/`.
- Rebuild and verify with `python3 tools/build_book.py --check --jobs 8 --cache`, ensuring zero leaked `$` signs and clean SVG figures at 1000 px and 390 px via `python3 tools/figlib/check.py`.

## Explainers and Numbers

- Keep preset explainers focused on what happens in that world and the physics behind it, without duplicating textbook chapters (owner note 166).
- Read every quoted preset number from CPython via `python3 tools/run_preset.py <KEY> --at ...`, and match the exact moment times and units from the run.
- Verify guide pages and JS port harnesses with `python3 tools/build_guide.py --check` and Deno via `tools/test.sh tests/test_guide.py`.
