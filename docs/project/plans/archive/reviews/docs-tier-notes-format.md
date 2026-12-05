# Review: docs/tier-notes-format (head 2bf4b5a9), 2026-10-19

Verdict: fail. Not merged. The same rung (clerk-high, Haiku high) with these instructions will do: every
defect is mechanical and has a check below.

## Defects, each with its fix

1. Nine notes tests fail on the branch and pass on main. Run
   `pytest -q tests/test_tier2_notes.py tests/test_tier3_notes.py tests/test_tier4_notes.py tests/test_tier7_notes.py`:
   - tier2: `test_the_notes_state_every_tier_2_assumption_by_its_id_with_its_registered_statement`,
     `test_the_reference_derives_in_full_what_the_lesson_quotes` (looks for `ω²R = 0.0339 m/s²`);
   - tier3: the assumption-statement test (A3.2) and `..._symmetry_in_time_...` (looks for `dE/dt`);
   - tier4: the assumption-statement test (A4.1), `..._newton_beside_descartes_...` (`83.1σ`),
     `..._symmetry_of_space_...` (`2.3481 × 10⁻²⁴`), `..._idealisation_...` (`γ m v`);
   - tier7: `test_the_notes_name_every_tier_7_preset_and_the_coverage_table_shows_each`.
   Fix: an assumption's statement in the notes stays word for word the registry's, so leave those lines
   out of the conversion (no `$` in them). For the figure checks, make the tests read the note through
   `viz.latex_text.convert` (the text as shown), and do not weaken any assertion.
2. Preset names were made into mathematics: 61 spans across tier0, 1, 2, 3, 4, 5, 7, 8, 10 and 11a, e.g.
   `CRASH_AS_A_FALL` became `$\mathrm{CRASH}_{\mathrm{AS}}_A_{\mathrm{FALL}}$` (tier3.md, the figure caption
   `speed-twice`). On GitHub and VS Code this is a double-subscript error, and the Lessons window shows
   `LAUNCH_45` as `LAUNCH₄5` (tier1.md). Fix: restore every preset key, assumption id and code name to its
   text on main (an identifier is never inside `$...$`). Find them with
   `grep -nE '\\mathrm\{[A-Z]{2,}\}_' docs/notes/tier_notes/*.md`; the count must be 0.
3. A pipe in a table cell breaks the table. In tier4.md's Descartes table the header cell
   `Σ m $\lvert u\rvert$, Descartes` is shown as `Σ m | u|, Descartes`, so the row has 9 cells, not 7.
   Fix: in `viz/latex_text.convert`, set `\lvert`, `\rvert` and `\vert` as `\|` when the span is in a table
   row (a line starting with `|`), and let `tests/test_latex_text.py`'s no-escaped-pipe check allow `\|`
   inside table rows. Add a test that each table row keeps its number of cells after conversion.
4. The branch conflicts with main in docs/notes/tier_notes/tier0.md, tier4.md and tier15c.md (main changed them
   after the branch: P13 and P14 in tier0, among others). Fix: merge origin/main, take main's text for
   these three notes, and run the conversion again on that text. Never take the branch's older wording.

## The check to run before reporting

For every changed note, compare main's text with `convert()` of the new text. After mapping sub- and
superscript digits to digits, ½ to 1/2 and − to -, the numbers (`\d+(?:[.,]\d+)*`) must agree as a
multiset, except where a number only splits or joins across a space. Each table must keep its row count
and its cells per row. Then run `python tools/style.py scan` (0 hits), `pytest -q tests/test_latex_text.py
tests/test_markdown_page.py tests/test_style.py tests/test_architecture.py tests/test_tier*_notes.py`, and
`QT_QPA_PLATFORM=offscreen pytest -q tests/test_lessons.py`.

## What holds

I checked tier9's remainder bound, tier16b's Dirac expansion and tier17b's a_e table: the mathematics
reads the same after conversion, and the numbers agree apart from the joins. The style scan reports
0 hits. The change to `tools/style.py`, which blanks `$...$` before the emphasis check, is sound.
