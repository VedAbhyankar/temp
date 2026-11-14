# Layout audit of the built book

Step 9, first half, of `docs/book/REWORK.md`: every page of `docs/book/*.html`, rendered and looked at. This file lists what was wrong, where, and what was done about it. The shared causes were repaired in `docs/book/book.css`, `tools/build_book.py` and `docs/book/applets/kit.js` (Section 3); what a chapter's own figure script, applet or text must change is listed under each page (Section 6) for the chapter tasks.

## 1. How the pages were looked at

- Browser: Chrome for Testing 153 (Playwright 1.63, Python), headless, device scale 1, no touch emulation. A page is opened from its file, given 1.5 s for the applets to draw, then measured and photographed.
- Widths: 1280 × 900 (the sidebar beside the text, margin notes in the margin) and 390 × 844 (one column). Phone emulation with a mobile viewport was avoided: it widens the layout viewport to fit what overflows and hides the overflow it should report.
- Every page in `docs/book/*.html` (27 pages, 128 figures with a drawing or an applet) at both widths: 54 renderings, each photographed full length in tiles 1800 px tall, then each drawing again on a contact sheet (two columns at 1280, one at 390).
- Measured on each page: the document's scroll width against the window; every element's and every text run's right edge against the window (a text run that does not break reaches past its element's box, so boxes alone miss it); every box that scrolls inside itself (tables, listings, display equations, panels); every drawing's label sizes after scaling (smallest rendered font size), label boxes that overlap, labels outside the drawing's frame; applets' controls inside their box, narrow controls, buttons under 30 px; margin notes against figures, equations, tables and headings; the sidebar against the text; text under 11.5 px; contrast of every text run against its background (WCAG, 4.5:1 below 24 px); console errors (none on any page).
- Fonts. The machine has none of the first choices in the style sheet's font stacks. Body text fell to Liberation Serif, headings and the sidebar to Inter, code to DejaVu Sans Mono, and mathematics to the browser's fallback (no STIX Two Math), so line breaks and equation widths here differ a little from a reader's with Iowan Old Style, Palatino or STIX Two Math. Every stack ends in a generic family, so no text is left without a font. This audit cannot see what a reader's machine does; the widths it reports are of the fallback fonts.
- Screenshot names below are working files kept outside the repository (the session's scratch folder, `booklayout/`): `before/` is the build of `origin/main` at `89f04003`, `after/` is this branch, `sheets/` holds the contact sheets of the drawings. A name `after/03-space_390_t05.png` is the sixth 1800 px tile of the 390 px rendering. Ten small before and after pictures of the worst defects are kept in `docs/book/layout/` (Section 5).

## 2. What was found, in numbers

Counts are of pages, equations, drawings or applets, found on `origin/main` and after the repairs of Section 3.

| Defect | 1280, found | 1280, now | 390, found | 390, now |
|---|---|---|---|---|
| Pages that scroll sideways | 0 | 0 | bibliography, appendix-c-data-and-its-uncertainty | 0 |
| Display equations cut off and scrolling in their box | 10 | 4 | 51 | 51 |
| Drawings with labels under 9 px | 0 | 0 | 102 | 0 |
| Drawings with overlapping labels | 10 | 10 | 10 | 45 |
| Drawings with a label past their frame | 22 | 22 | 23 | 68 |
| Margin notes crossing a heading's rule | 2 | 0 | 0 | 0 |
| Kinds of text under the contrast limit | 2 | 1 | 2 | 1 |
| Kinds of text under 11.5 px, summed over pages | 109 | 4 | 94 | 4 |
| Applets with a control under 30 px | 0 | 0 | 4 | 0 |
| Listings and tables scrolling in their box | 4 | 6 | 26 | 25 |

Three of the rows need reading. The 390 px count of overlapping labels rises because the repair enlarges labels that were too small to read, and larger labels meet where small ones did not; the drawings in question are listed under their pages. The count of labels past a frame is of labels outside the drawing's own box; at 1280 the panel round the drawing is wider than the drawing and shows them, at 390 the panel scrolls. The equations that scroll at 390 are wider than the 358 px column: no way of breaking a MathML equation across lines exists in the browser, so they scroll with a shadow at the edge; a chapter can set a long equation in two lines.

One text defect turned up while looking: plain subscripts (`x_n`, `v_x`) written in prose without `$…$` print as an underscore. About 663 in 18 documents (Section 4, N1).

## 3. Shared causes, repaired

### S1. A long unbroken string runs past the column

Found: At 390 the web addresses of Appendix C's Further reading and of the bibliography are wider than the column, and the page scrolls sideways (to 597, 674 px). The same cause made Chapter 1 scroll to 488 px at an earlier build, on the 57-digit decimal of 0.1.

Repaired: `overflow-wrap: break-word` on the body (`book.css`).

Seen on: appendix-c, bibliography.

### S2. Drawing labels are 5.5 to 7.6 px on a phone

Found: A drawing is laid out in its own units, 500 to 800 wide, and scales to the column; at 358 px its 11-unit labels print at 5.5 to 7.6 px. 102 of the 105 drawings were affected.

Repaired: `tools/build_book.py` writes each drawing's width as `--vb` on its panel; `book.css` grows labels up to 1.4 times on a phone and keeps a drawing at least 0.7 of its width, so a drawing wider than the column scrolls sideways inside its own panel, with a shadow on the side that has more. No label is under 10 px at 358 px wide.

Seen on: every page with a drawing, at 390.

### S3. A display equation is cut at the text column

Found: An equation wider than the 42 rem text column (but narrower than the 54 rem figures) was cut at the column and scrolled in a box with no sign it did (10 equations at 1280).

Repaired: `.equation` is as wide as its content, between the column and the figures' width; 6 of them now fit. 4 are still wider (`eq-boris` of Chapter 17, `eq-rk4` and `eq-boris` of Appendix B, Problem `prob-einstein-relation` of Chapter 22) and scroll with a shadow. At 390 the 51 that exceed 358 px scroll with a shadow (Section 4, N3).

Seen on: most chapters, Appendix B, Interludes B and E.

### S4. A margin note crosses the rule of the heading below it

Found: At 1280 a note floated to the margin ran on past the end of the paragraph it belongs to and was crossed by the next heading's rule (Chapter 2 §2.2 and Appendix A §A.2).

Repaired: `h2, h3 { clear: right }`.

Seen on: 02-falling, appendix-a.

### S5. The sidebar fills the first screen of a phone

Found: Below 1100 px the sidebar sits above the text and its open chapter contents were 429 to 1399 px tall (a screen is 844): the first page of every chapter was a list of links.

Repaired: `tools/build_book.py` ends each document with a three-line script that folds the sidebar's boxes below 1100 px; they stay open beside the text. The sidebar is 167 px.

Seen on: every document, at 390.

### S6. A figure's stray mark paints over the text

Found: Figure 11.1's floor is two polygons 1786 × 464 px in a 775 × 363 px drawing, and with the drawing's overflow visible they covered the caption, the next paragraph and the sidebar's column in grey. Figure 5.1's second bar rises 138 px above its frame, Figure 5.3's band 97 px, Appendix B's Figure B.1 curve 1110 px.

Repaired: `overflow: clip` with `overflow-clip-margin: 3rem` on the panel round a drawing: a mark more than 3 rem outside the panel is cut, a label that runs a little past the drawing still shows. On a phone the panel scrolls sideways and clips vertically. The scripts that draw past their frames are listed under their pages.

Seen on: 05, 07, 10, 11, appendix-b, interlude-e.

### S7. The chronology's table runs off a phone

Found: At 390 the three columns are 582 px wide in 358 px and the Source column is cut off.

Repaired: Below 560 px each event is a card: date, event, sources one under another (`book.css`, `table.chronology`).

Seen on: chronology.

### S8. Controls too small to touch

Found: At 390 the applets' buttons are 29 px tall (Chapter 3 and 10, Interlude E).

Repaired: At 390 buttons, selects and number boxes are at least 2.6 rem, sliders 1.8 rem and checkboxes' rows 2.2 rem.

Seen on: 03-space, 10-rotation, interlude-e.

### S9. Text under 11.5 px

Found: Preset kickers (10.6 px), the Interactive tag, problem kinds, footnote marks (8.8 to 10.4 px), the contents page's section numbers (10.9 px) and code in a listing (10.8 px: the block's 0.8 rem times the 0.84 em that `code` sets again inside `pre`).

Repaired: Raised to 11.5 px or more; `pre code` takes the block's size.

Seen on: every page.

### S10. An applet's units print with carets

Found: Chapter 10's applet reads kg m^2/s^2 and 1/s^2 where the book writes kg m²/s² and 1/s².

Repaired: `kit.unit(dimension)`, used by `kit.range` and `kit.ends`.

Seen on: 10-rotation (applet 10.3).

### S11. Amber text under 4.5:1

Found: The series amber, #b06d00, is 4.17:1 on white; as the colour of a drawing's labels (Figures IE.5, IE.6) it is under the limit.

Repaired: A label whose fill is that amber takes the refusal ink, #8a5a00, 5.9:1 (`book.css`); lines keep the series amber.

Seen on: interlude-e.

## 4. Shared causes not repaired, and why

- N1. Plain subscripts print as an underscore. `d_N`, `v_x`, `F_{ij}` written in prose, outside `$…$`, reach the page as written: 663 occurrences in 18 documents (the largest: interlude-a-how-a-computer-adds 129, 19-maxwells-equations-and-light 109, 22-entropy-and-times-arrow 71, 10-rotation 55, appendix-b-numerical-methods-a-compendium 45; the per-page counts are below). The cause is shared, `tools/book_markdown.py`, but a repair changes what the build does to text (a name such as `a_low`, `n_k` or a file name is also an underscore), and the README's rule is to write a formula in `$…$`: the chapter tasks should write their formulas in `$…$`. Not edited: outside this task's files.
- N2. A unit after a bracket is set as a variable. In `(3, 0) m + (0, 4) m = (3, 4) m` and in every equation that ends a quantity with a unit after a bracket, `m` is math italic where the README's rule (a number, a space, a unit) sets it upright. `tools/book_math.py` does not reach it. Not edited: outside this task's files.
- N3. Long equations on a phone. MathML in the browsers has no line breaking, so an equation wider than 358 px scrolls inside its box (51 of them at 390). The shadow shows that it does. A chapter can split an equation across two display lines (two spaces set two equations apart on one line, and one line per step stacks).
- N4. Wide drawings on a phone. A drawing wider than about 550 units scrolls sideways inside its panel at 390 (96 of 105), so a legend placed to the right of the plot is off screen until the reader scrolls. A shared repair would have been to shrink the labels again, which is what S2 removes; the chapters' figure scripts can place a legend under the plot, or the book can accept a scrolled drawing. A decision for the owner.
- N5. The `size` argument of the label helpers (`tools/guide_figures.py` `_text`, `book_figures/_draw.py` `label`, `ch0_marks.py` `text`) has no effect: `svg text { font-size: 11px }` in `book.css` outranks the attribute they write. Every label is 11 px, as drawn. Keeping the rule is right (the 10 px keys would be smaller still); the argument is dead and the scripts that pass `size=10` are not doing what they say. Not edited.
- N6. Fonts. Section 1: the audit sees fallback fonts only.
- N7. Listings that scroll. `.session` and `pre` blocks wider than the column (up to 993 px in 860 at 1280) scroll in their box, as code does, with a shadow now. Nothing to repair.

## 5. Pictures kept in the repository

`docs/book/layout/`, before on `origin/main` and after this branch:

- `11-1_floor_before.png`, `11-1_floor_after.png`: Figure 11.1 at 1280: the floor painted over the caption and the paragraph below (S6).
- `1-9_phone_before.png`, `1-9_phone_after.png`: Figure 1.9 at 390: labels at 7 px, then about 10 px (S2).
- `eq-6-elastic_1280_before.png`, `eq-6-elastic_1280_after.png`: The equation `eq-elastic-laws` of Chapter 6 at 1280: cut at the text column, then whole (S3).
- `chronology_phone_before.png`, `chronology_phone_after.png`: The chronology at 390: the Source column cut off, then a card (S7).
- `sidebar_phone_before.png`, `sidebar_phone_after.png`: The sidebar of Chapter 3 at 390: 547 px of links before the text, then 167 px (S5).

## 6. Every page

Where a defect is on a drawing, the picture is its contact sheet; for a defect found and repaired the `before/` tile that shows it is named. FIXED names a repair of Section 3; LEFT is for the chapter task that owns the page. Kinds: OVER, labels over marks or over each other; PAST, a label past the drawing's frame; BLEED, a mark past its frame; RAW, notation printed as written; MISC.

### index.html (Motion, Measured)

Holds text only.

At 1280 px: 6 485 px tall, `before/index_1280_t00 to t03.png` and `after/index_1280_t00 to t03.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: span.secno 10.9 px (×158); span.in-preparation 11.2 px (×15).

At 390 px: 9 642 px tall, `before/index_390_t00 to t05.png` and `after/index_390_t00 to t05.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: span.secno 10.9 px (×158); span.in-preparation 11.2 px (×15).


### 01-numbers.html (Chapter 1. Numbers that know their own error)

Holds 18 figures, 17 svgs, 1 tables, 42 math, 2 applets, 19 problems, 2 examples, 48 footnotes.

At 1280 px: 34 916 px tall, `before/01-numbers_1280_t00 to t19.png` and `after/01-numbers_1280_t00 to t19.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×47); span.fig-tag 10.9 px (×2); p.preset-kicker 10.6 px (×1); code 10.9 px (×1); span.problem-kind 11.2 px (×19).

Left for the chapter task:

- LEFT OVER, Figure 1.1 (Section 1.1, A clock that ran slow): the label 55 m sits on the x axis and its dot; 687 m touches the plot's right edge; `sheets/01-numbers_1280_0.png`, `after/01-numbers_1280_t00.png`.
- LEFT OVER, Figure 1.4 (Section 1.2, The number line, its ticks and its scales): the tick label 10⁻² is crossed by the dashed leader line to the magnified scale; `sheets/01-numbers_1280_0.png`, `after/01-numbers_1280_t02.png`.
- LEFT OVER, Figure 1.10 (Section 1.5, Why IEEE 754 binary64): the label ± 4.5 × 10⁻¹¹ s is crossed by the edge of the blue band; the legend rows sit over gridlines; `sheets/01-numbers_1280_1.png`, `after/01-numbers_1280_t06.png`.
- LEFT OVER, Figure 1.12 (Section 1.6, Ranges from Eudoxus to Dedekind): the labels 3 10/71 to 3 1/7, the 96-gons' ratios and π = 3.14159… are crossed by the dashed line; `sheets/01-numbers_1280_1.png`, `after/01-numbers_1280_t08.png`.
- LEFT OVER, Figure 1.15 (Section 1.7, Interval arithmetic): the value labels 8.9 × 10⁻¹⁶, 8.1 × 10⁻¹⁶ and 6.2 × 10⁻¹⁶ lie on the bars they name; `sheets/01-numbers_1280_2.png`, `after/01-numbers_1280_t11.png`.
- LEFT PAST, Figure 1.17 (Section 1.9, Dimensions): the end labels 226 km and 150 to 170 km reach the frame's right edge; the row labels at the left start at the frame's left edge; `sheets/01-numbers_1280_2.png`, `after/01-numbers_1280_t13.png`.
- LEFT OVER, Figure 1.18 (Section 1.10, Measured numbers): the labels agrees: least 0.5σ and in tension: least 3.4σ are crossed by the dashed zero line; `sheets/01-numbers_1280_2.png`, `after/01-numbers_1280_t14.png`.
- LEFT RAW, 8 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 47 745 px tall, `before/01-numbers_390_t00 to t26.png` and `after/01-numbers_390_t00 to t26.png`.

Found and repaired in the shared styling:

- FIXED S2, labels under 9 px in 16 drawings, smallest size in brackets: Figures 1.1 (7 px), 1.2 (7 px), 1.3 (7 px), 1.4 (7 px), 1.5 (7 px), 1.6 (7 px), 1.7 (7 px), 1.8 (7 px), 1.9 (7 px), 1.10 (7.3 px), 1.12 (7 px), 1.13 (7 px) and 4 more; contact sheet `sheets/01-numbers_390_0.png` shows them after the repair.
- FIXED S5, sidebar 660 px tall before the text, now 167 px; `before/01-numbers_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×47); span.fig-tag 10.9 px (×2); p.preset-kicker 10.6 px (×1); span.problem-kind 11.2 px (×19).

Left for the chapter task:

- LEFT OVER, Figure 1.1 (Section 1.1, A clock that ran slow), 390 only, the larger labels meet: 'beyond about 20 h th' / 'falls outside the ra'; `sheets/01-numbers_390_0.png`, `after/01-numbers_390_t01.png`.
- LEFT OVER, Figure 1.2 (Section 1.2, The number line, its ticks and its scales), 390 only, the larger labels meet: '1.4145' / '√2 = 1.4142135624…'; `sheets/01-numbers_390_0.png`, `after/01-numbers_390_t02.png`.
- LEFT OVER, Figure 1.8 (Section 1.4, One number in four forms), 390 only, the larger labels meet: 'binary64 below' / '−23.53'; 'fl(9.80665)' / '−5.77'; 'binary64 above' / '+11.99'; `sheets/01-numbers_390_1.png`, `after/01-numbers_390_t06.png`.
- LEFT OVER, Figure 1.9 (Section 1.5, Why IEEE 754 binary64), 390 only, the larger labels meet: 'next below' / '−8.33'; '0.1 as stored' / '+5.55'; 'next above' / '+19.43'; `sheets/01-numbers_390_2.png`, `after/01-numbers_390_t08.png`.
- LEFT OVER, Figure 1.10 (Section 1.5, Why IEEE 754 binary64), 390 only, the larger labels meet: '1.2 × 10⁻⁵ s' / 'n x 0.1 as a quantit'; `sheets/01-numbers_390_2.png`, `after/01-numbers_390_t09.png`.
- LEFT OVER, Figure 1.12 (Section 1.6, Ranges from Eudoxus to Dedekind), 390 only, the larger labels meet: 'perimeter ÷ diameter' / '3 inside,'; '3 inside,' / '2√3 = 3.46 outside'; `sheets/01-numbers_390_2.png`, `after/01-numbers_390_t11.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 1.1 (392 px), 1.2 (392 px), 1.3 (392 px), 1.4 (392 px), 1.5 (392 px), 1.6 (392 px), 1.7 (392 px), 1.8 (392 px), 1.9 (392 px), 1.10 (378 px), 1.12 (392 px), 1.13 (392 px), 1.14 (392 px), 1.15 (392 px), 1.17 (392 px), 1.18 (392 px); `sheets/01-numbers_390_0.png`.


### 02-falling.html (Chapter 2. Falling)

Holds 6 figures, 6 svgs, 1 tables, 16 math, 1 applets, 1 notes, 11 problems, 20 footnotes.

At 1280 px: 17 459 px tall, `before/02-falling_1280_t00 to t09.png` and `after/02-falling_1280_t00 to t09.png`.

Found and repaired in the shared styling:

- FIXED S4, margin note beside Section 2.1, Eight distances on folio 107v crosses h2#sec-squares-test (176x58); `before/02-falling_1280_t00.png`.
- FIXED S9, text under 11.5 px: a 11 px (×15); a 8.8 px (×2); p.preset-kicker 10.6 px (×5); code 10.9 px (×5); span.fig-tag 10.9 px (×1).

Left for the chapter task:

- LEFT PAST, Figure 2.1 (Section 2.2, The law of squares tested against the folio): the right panel's legend, first read 33, ± σ of the scatter, runs past the frame; `sheets/02-falling_1280_0.png`, `after/02-falling_1280_t01.png`.
- LEFT OVER, Figure 2.2 (Section 2.3, Equal increments of speed in equal times): the label 1 × 4.9 in the first strip sits on the x axis; `sheets/02-falling_1280_0.png`, `after/02-falling_1280_t02.png`.
- LEFT PAST, Figure 2.3 (Section 2.6, Forward Euler and the error it declares): the legend line Euler, dt = 0.25 s, ± its declared error runs past the frame; 2.85 ± 2.45 m touches its edge; `sheets/02-falling_1280_0.png`, `after/02-falling_1280_t04.png`.
- LEFT OVER, Figure 2.4 (Section 2.7, Halving the step, and the landing's window): the legend rows cross the dashed line and the gridline at 1; `sheets/02-falling_1280_0.png`, `after/02-falling_1280_t05.png`.
- LEFT PAST, Figure 2.5 (Section 2.7, Halving the step, and the landing's window): the legend entry t*, the end of Euler's fall runs past the frame; the label 2.0203 s lies on the first window's bar; `sheets/02-falling_1280_0.png`, `after/02-falling_1280_t06.png`.

At 390 px: 25 294 px tall, `before/02-falling_390_t00 to t14.png` and `after/02-falling_390_t00 to t13.png`.

Found and repaired in the shared styling:

- FIXED S3, 4 equations wider than the 358 px column (eq-quadratic, eq-landing, eq-euler-lag, eq-zeno); they still scroll, with a shadow (N3); first at `before/02-falling_390_t06.png`.
- FIXED S2, labels under 9 px in 5 drawings, smallest size in brackets: Figures 2.1 (6.1 px), 2.2 (7.9 px), 2.3 (7.7 px), 2.4 (7.9 px), 2.5 (7.7 px); contact sheet `sheets/02-falling_390_0.png` shows them after the repair.
- FIXED S5, sidebar 561 px tall before the text, now 167 px; `before/02-falling_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×15); a 8.8 px (×2); p.preset-kicker 10.6 px (×5); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×11).

Left for the chapter task:

- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 2.1 (455 px); `sheets/02-falling_390_0.png`.


### 03-space.html (Chapter 3. Space)

Holds 7 figures, 8 svgs, 8 math, 2 applets, 11 problems, 9 footnotes.

At 1280 px: 15 960 px tall, `before/03-space_1280_t00 to t08.png` and `after/03-space_1280_t00 to t08.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: p.preset-kicker 10.6 px (×11); code 10.9 px (×11); a 11 px (×8); span.fig-tag 10.9 px (×2); span.problem-kind 11.2 px (×11).

Left for the chapter task:

- LEFT OVER, Figure 3.1 (Section 3.2, The two motions do not disturb each other): the first pair of marks at the top left, a hollow ring and a dot, overlap; `sheets/03-space_1280_0.png`, `after/03-space_1280_t01.png`.
- LEFT OVER, Figure 3.2 (Section 3.2, The two motions do not disturb each other): the labels 20.408 m, 35.348 m and 40.816 m lie on the curves and the axis; `sheets/03-space_1280_0.png`, `after/03-space_1280_t02.png`.
- LEFT OVER, Figure 3.4 (Section 3.3, Folio 116v: Galileo's test of the semi-parabo): the labels +22 and +11 overlap each other and the dots they name; `sheets/03-space_1280_0.png`, `after/03-space_1280_t03.png`.
- LEFT PAST, Figure 3.5 (Section 3.4, Galileo's ship): the legend entry where it would land without the ship's speed runs past the frame; `sheets/03-space_1280_0.png`, `after/03-space_1280_t04.png`.
- LEFT OVER, Figure 3.7 (Section 3.6, The metric of space, and taxicab space): the right panel's y unit, m, collides with the panel's title; `sheets/03-space_1280_0.png`, `after/03-space_1280_t06.png`.
- LEFT MISC, Equations 3.1 and 3.2: the unit m after (3, 0) and (0, 4) is set in math italic, as a variable; the same in Equation 1.18 and elsewhere (tools/book_math.py: the unit rule does not reach a unit that follows a bracket).
- LEFT MISC, Applets 3.3 and 3.6: docs/book/applets/tier1.js line 29 writes v.dimension without kit.unit, so a power would print with a caret.
- LEFT RAW, 19 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 24 003 px tall, `before/03-space_390_t00 to t13.png` and `after/03-space_390_t00 to t13.png`.

Found and repaired in the shared styling:

- FIXED S2, labels under 9 px in 5 drawings, smallest size in brackets: Figures 3.1 (7.9 px), 3.2 (7.6 px), 3.4 (7.6 px), 3.5 (6.6 px), 3.7 (6.4 px); contact sheet `sheets/03-space_390_0.png` shows them after the repair.
- FIXED S8, applet in Section 3.4, Galileo's ship (Figure 3.6): buttons 29 px tall; `before/03-space_390_t08.png`.
- FIXED S5, sidebar 514 px tall before the text, now 167 px; `before/03-space_390_t00.png`.
- FIXED S9, text under 11.5 px: p.preset-kicker 10.6 px (×11); a 10.4 px (×8); span.fig-tag 10.9 px (×2); span.problem-kind 11.2 px (×11).

Left for the chapter task:

- LEFT OVER, Figure 3.5 (Section 3.4, Galileo's ship), 390 only, the larger labels meet: '0' / '−12'; `sheets/03-space_390_0.png`, `after/03-space_390_t07.png`.
- LEFT OVER, Figure 3.7 (Section 3.6, The metric of space, and taxicab space), 390 only, the larger labels meet: 'length of a 5 m disp' / 'm'; `sheets/03-space_390_1.png`, `after/03-space_390_t09.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 3.2 (364 px), 3.4 (364 px), 3.5 (420 px), 3.7 (434 px); `sheets/03-space_390_0.png`.


### 04-force-and-mass.html (Chapter 4. Force and mass)

Holds 5 figures, 4 svgs, 14 math, 2 applets, 10 problems, 1 examples, 21 footnotes.

At 1280 px: 18 593 px tall, `before/04-force-and-mass_1280_t00 to t10.png` and `after/04-force-and-mass_1280_t00 to t10.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×20); p.preset-kicker 10.6 px (×6); code 10.9 px (×6); span.fig-tag 10.9 px (×2); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 4.1 (Section 4.2, Force and mass, defined together): each panel's title (Cart, 20 kg; Car, 1000 kg) is printed over the y unit label vₓ, m/s; `sheets/04-force-and-mass_1280_0.png`, `after/04-force-and-mass_1280_t03.png`.
- LEFT PAST, Figure 4.3 (Section 4.3, Weight, and the two masses): the labels 5 × 10⁻⁹, torsion balance and 2 × 10⁻¹³, rotating torsion balance run past the frame, and cross the dotted line; Eöt-Wash and MICROSCOPE crowd each other; `sheets/04-force-and-mass_1280_0.png`, `after/04-force-and-mass_1280_t05.png`.
- LEFT OVER, Figure 4.4 (Section 4.4, The elevator, and frames that accelerate): the category labels along the bottom (at rest, speeding up, falling freely, 0 N) overlap one another; 687.4 N at the left overlaps the 750 tick label; `sheets/04-force-and-mass_1280_0.png`, `after/04-force-and-mass_1280_t05.png`.
- LEFT RAW, 21 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 28 439 px tall, `before/04-force-and-mass_390_t00 to t15.png` and `after/04-force-and-mass_390_t00 to t15.png`.

Found and repaired in the shared styling:

- FIXED S3, 1 equations wider than the 358 px column (eq-microscope); they still scroll, with a shadow (N3); first at `before/04-force-and-mass_390_t08.png`.
- FIXED S2, labels under 9 px in 3 drawings, smallest size in brackets: Figures 4.1 (7.3 px), 4.3 (7.3 px), 4.4 (7.3 px); contact sheet `sheets/04-force-and-mass_390_0.png` shows them after the repair.
- FIXED S5, sidebar 462 px tall before the text, now 167 px; `before/04-force-and-mass_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×20); p.preset-kicker 10.6 px (×6); span.fig-tag 10.9 px (×2); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 4.3 (Section 4.3, Weight, and the two masses), 390 only, the larger labels meet: 'Newton, pendulums of' / '0.001, his own claim'; '2 × 10⁻¹³, rotating ' / 'MICROSCOPE'; `sheets/04-force-and-mass_390_0.png`, `after/04-force-and-mass_390_t08.png`.
- LEFT OVER, Figure 4.4 (Section 4.4, The elevator, and frames that accelerate), 390 only, the larger labels meet: '0' / 'at rest'; '750' / '687.4 N'; 'at rest' / 'speeding up'; `sheets/04-force-and-mass_390_0.png`, `after/04-force-and-mass_390_t09.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 4.1 (378 px), 4.3 (378 px), 4.4 (378 px); `sheets/04-force-and-mass_390_0.png`.


### 05-work-and-energy.html (Chapter 5. Work and energy)

Holds 5 figures, 5 svgs, 13 math, 1 applets, 9 problems, 10 footnotes.

At 1280 px: 15 682 px tall, `before/05-work-and-energy_1280_t00 to t08.png` and `after/05-work-and-energy_1280_t00 to t08.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×9); p.preset-kicker 10.6 px (×10); code 10.9 px (×9); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×9).

Left for the chapter task:

- LEFT BLEED, Figure 5.1 (Section 5.1, Two measures of a motion): bar B (4.44 kg m/s) rises 138 px above its frame, over the text before the figure; its value label 4.439 lies outside the drawing; the panel title is printed over the y unit. The clip leaves the part within 3 rem; `sheets/05-work-and-energy_1280_0.png`, `after/05-work-and-energy_1280_t00.png`.
- LEFT BLEED, Figure 5.3 (Section 5.5, Euler's energy drift): the shaded band of the largest step rises 97 px above the frame (the clip now cuts it at the panel); the label dt = 0.025 s: +12.01 J is crossed by its line; `sheets/05-work-and-energy_1280_0.png`, `after/05-work-and-energy_1280_t04.png`.
- LEFT OVER, Figure 5.5 (Section 5.6, Where mechanical energy goes): at 390 the point labels (water 772.692, mercury 775.352, 772.814 and 775.352) overlap; `sheets/05-work-and-energy_1280_0.png`, `after/05-work-and-energy_1280_t05.png`.
- LEFT RAW, 11 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 23 507 px tall, `before/05-work-and-energy_390_t00 to t13.png` and `after/05-work-and-energy_390_t00 to t12.png`.

Found and repaired in the shared styling:

- FIXED S3, 3 equations wider than the 358 px column (eq-potential-limit, eq-energy-kept, eq-drift); they still scroll, with a shadow (N3); first at `before/05-work-and-energy_390_t04.png`.
- FIXED S2, labels under 9 px in 4 drawings, smallest size in brackets: Figures 5.1 (7.3 px), 5.2 (7.3 px), 5.3 (7.3 px), 5.5 (7.3 px); contact sheet `sheets/05-work-and-energy_390_0.png` shows them after the repair.
- FIXED S5, sidebar 514 px tall before the text, now 167 px; `before/05-work-and-energy_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×9); p.preset-kicker 10.6 px (×10); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×9).

Left for the chapter task:

- LEFT OVER, Figure 5.1 (Section 5.1, Two measures of a motion), 390 only, the larger labels meet: 'J' / 'kinetic energy, ½ m '; `sheets/05-work-and-energy_390_0.png`, `after/05-work-and-energy_390_t01.png`.
- LEFT OVER, Figure 5.2 (Section 5.4, Energy is kept because the laws do not change), 390 only, the larger labels meet: '0' / '0.0'; `sheets/05-work-and-energy_390_0.png`, `after/05-work-and-energy_390_t05.png`.
- LEFT OVER, Figure 5.5 (Section 5.6, Where mechanical energy goes), 390 only, the larger labels meet: 'water' / '772.692'; 'mercury' / '772.814'; 'mercury' / '775.352'; `sheets/05-work-and-energy_390_0.png`, `after/05-work-and-energy_390_t09.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 5.1 (378 px), 5.2 (378 px), 5.3 (378 px), 5.5 (378 px); `sheets/05-work-and-energy_390_0.png`.


### 06-momentum.html (Chapter 6. Momentum and collisions)

Holds 5 figures, 4 svgs, 15 math, 1 applets, 10 problems, 11 footnotes.

At 1280 px: 16 030 px tall, `before/06-momentum_1280_t00 to t08.png` and `after/06-momentum_1280_t00 to t08.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-elastic-laws in Section 6.4, Elastic collisions: 688 px of mathematics in a 622 px box; now fits; `before/06-momentum_1280_t02.png`.
- FIXED S9, text under 11.5 px: a 11 px (×10); p.preset-kicker 10.6 px (×12); code 10.9 px (×12); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 6.1 (Section 6.4, Elastic collisions): each panel's title is printed over the y unit; Object ball, 2 m/s, collision at 0.222 s and Pin, 8 m/s lie on the lines and on each other; `sheets/06-momentum_1280_0.png`, `after/06-momentum_1280_t03.png`.
- LEFT OVER, Figure 6.2 (Section 6.4, Elastic collisions): the caption line product of the two velocities after: 0 m²/s², at right angles is printed over the x tick labels; the vector labels run past the frame; `sheets/06-momentum_1280_0.png`, `after/06-momentum_1280_t03.png`.
- LEFT OVER, Figure 6.3 (Section 6.5, Sticking collisions, and the energy a collisi): glass, 15/16: 0.879 is overlapped by elastic; e > 1: energy made runs to the frame's right edge; `sheets/06-momentum_1280_0.png`, `after/06-momentum_1280_t04.png`.
- LEFT OVER, Figure 6.5 (Section 6.6, Newton's experiments, read again): the three subtitles equal bodies: parting/meeting = … overlap one another and the y unit parts; the third runs past the frame; `sheets/06-momentum_1280_0.png`, `after/06-momentum_1280_t05.png`.

At 390 px: 25 083 px tall, `before/06-momentum_390_t00 to t13.png` and `after/06-momentum_390_t00 to t13.png`.

Found and repaired in the shared styling:

- FIXED S3, 2 equations wider than the 358 px column (eq-elastic-laws, eq-elastic); they still scroll, with a shadow (N3); first at `before/06-momentum_390_t04.png`.
- FIXED S2, labels under 9 px in 4 drawings, smallest size in brackets: Figures 6.1 (7.3 px), 6.2 (7.3 px), 6.3 (7.3 px), 6.5 (7.3 px); contact sheet `sheets/06-momentum_390_0.png` shows them after the repair.
- FIXED S5, sidebar 602 px tall before the text, now 167 px; `before/06-momentum_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×10); p.preset-kicker 10.6 px (×12); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 6.1 (Section 6.4, Elastic collisions), 390 only, the larger labels meet: 'Object ball, 2 m/s' / 'collision at 0.222 s'; 'collision at 0.222 s' / '9.0'; `sheets/06-momentum_390_0.png`, `after/06-momentum_390_t05.png`.
- LEFT OVER, Figure 6.2 (Section 6.4, Elastic collisions), 390 only, the larger labels meet: 'vₓ, m/s' / 'product of the two v'; `sheets/06-momentum_390_0.png`, `after/06-momentum_390_t06.png`.
- LEFT OVER, Figure 6.3 (Section 6.5, Sticking collisions, and the energy a collisi), 390 only, the larger labels meet: 'glass, 15/16: 0.879' / 'elastic'; `sheets/06-momentum_390_0.png`, `after/06-momentum_390_t07.png`.
- LEFT OVER, Figure 6.5 (Section 6.6, Newton's experiments, read again), 390 only, the larger labels meet: 'parts' / 'A strikes B at rest'; 'equal bodies: partin' / 'they meet head on'; 'they meet head on' / 'equal bodies: partin'; `sheets/06-momentum_390_0.png`, `after/06-momentum_390_t09.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 6.1 (378 px), 6.2 (378 px), 6.3 (378 px), 6.5 (378 px); `sheets/06-momentum_390_0.png`.


### 07-universal-gravitation.html (Chapter 7. Universal gravitation)

Holds 6 figures, 6 svgs, 20 math, 1 applets, 8 problems, 19 footnotes.

At 1280 px: 19 069 px tall, `before/07-universal-gravitation_1280_t00 to t10.png` and `after/07-universal-gravitation_1280_t00 to t10.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×18); p.preset-kicker 10.6 px (×7); code 10.9 px (×7); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT PAST, Figure 7.1 (Section 7.1, The Moon falls toward the Earth): the row label Vendelin, Huygens, 60 R starts left of the frame; `sheets/07-universal-gravitation_1280_0.png`, `after/07-universal-gravitation_1280_t00.png`.
- LEFT OVER, Figure 7.2 (Section 7.3, Kepler's laws, derived from Newton's): the labels +1.2 and +1.1 overlap; the legend entry the third law, a ∝ T^(2/3), the Earth's distance as the unit runs past the frame and writes the power with a caret (RAW); `sheets/07-universal-gravitation_1280_0.png`, `after/07-universal-gravitation_1280_t04.png`.
- LEFT OVER, Figure 7.3 (Section 7.3, Kepler's laws, derived from Newton's): the labels 46.0 × 10⁹ m, 58.98 km/s and 69.782 × 10⁹ m, 38.880 km/s lie across the sector edges and the circle; `sheets/07-universal-gravitation_1280_0.png`, `after/07-universal-gravitation_1280_t04.png`.
- LEFT OVER, Figure 7.5 (Section 7.4, Weighing the Earth): the label 4.88 lies on its dot; `sheets/07-universal-gravitation_1280_0.png`, `after/07-universal-gravitation_1280_t06.png`.
- LEFT BLEED, Figure 7.6 (Section 7.5, The pull at the ground, and the uniform field): the line g h runs up to and past the frame's top edge; `sheets/07-universal-gravitation_1280_0.png`, `after/07-universal-gravitation_1280_t07.png`.
- LEFT RAW, 6 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 27 617 px tall, `before/07-universal-gravitation_390_t00 to t15.png` and `after/07-universal-gravitation_390_t00 to t15.png`.

Found and repaired in the shared styling:

- FIXED S3, 2 equations wider than the 358 px column (unlabelled, eq-rise-series); they still scroll, with a shadow (N3); first at `before/07-universal-gravitation_390_t04.png`.
- FIXED S2, labels under 9 px in 5 drawings, smallest size in brackets: Figures 7.1 (7 px), 7.2 (7 px), 7.3 (7 px), 7.5 (7 px), 7.6 (7 px); contact sheet `sheets/07-universal-gravitation_390_0.png` shows them after the repair.
- FIXED S5, sidebar 513 px tall before the text, now 167 px; `before/07-universal-gravitation_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×18); p.preset-kicker 10.6 px (×7); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT OVER, Figure 7.1 (Section 7.1, The Moon falls toward the Earth), 390 only, the larger labels meet: "Huygens's pendulum" / '15.0957 ft'; `sheets/07-universal-gravitation_390_0.png`, `after/07-universal-gravitation_390_t01.png`.
- LEFT OVER, Figure 7.3 (Section 7.3, Kepler's laws, derived from Newton's), 390 only, the larger labels meet: '46.0 × 10⁹ m, 58.98 ' / '69.782 × 10⁹ m, 38.8'; `sheets/07-universal-gravitation_390_0.png`, `after/07-universal-gravitation_390_t07.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 7.1 (392 px), 7.2 (392 px), 7.3 (392 px), 7.5 (392 px), 7.6 (392 px); `sheets/07-universal-gravitation_390_0.png`.


### 08-the-long-run.html (Chapter 8. The long run)

Holds 6 figures, 7 svgs, 1 tables, 15 math, 1 applets, 8 problems, 8 footnotes.

At 1280 px: 16 306 px tall, `before/08-the-long-run_1280_t00 to t09.png` and `after/08-the-long-run_1280_t00 to t09.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-euler-energy in Section 8.1, An orbit that spirals out: 626 px of mathematics in a 622 px box; now fits; `before/08-the-long-run_1280_t00.png`.
- FIXED S9, text under 11.5 px: p.preset-kicker 10.6 px (×6); code 10.9 px (×6); a 11 px (×8); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT PAST, Figure 8.3 (Section 8.3, Halving the step): the legend entry symplectic Euler, order 1, its miss after a period falling as 1/N² here runs past the frame; `sheets/08-the-long-run_1280_0.png`, `after/08-the-long-run_1280_t03.png`.
- LEFT RAW, 3 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 23 037 px tall, `before/08-the-long-run_390_t00 to t12.png` and `after/08-the-long-run_390_t00 to t12.png`.

Found and repaired in the shared styling:

- FIXED S3, 3 equations wider than the 358 px column (eq-euler-radius, eq-euler-energy, eq-verlet); they still scroll, with a shadow (N3); first at `before/08-the-long-run_390_t01.png`.
- FIXED S2, labels under 9 px in 5 drawings, smallest size in brackets: Figures 8.1 (7 px), 8.2 (7 px), 8.3 (7 px), 8.4 (7 px), 8.6 (7 px); contact sheet `sheets/08-the-long-run_390_0.png` shows them after the repair.
- FIXED S5, sidebar 621 px tall before the text, now 167 px; `before/08-the-long-run_390_t00.png`.
- FIXED S9, text under 11.5 px: p.preset-kicker 10.6 px (×6); a 10.4 px (×8); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 8.1 (392 px), 8.2 (392 px), 8.3 (392 px), 8.4 (392 px), 8.6 (392 px); `sheets/08-the-long-run_390_0.png`.


### 09-fields-and-potentials.html (Chapter 9. Fields and potentials)

Holds 4 figures, 3 svgs, 11 math, 1 applets, 8 problems, 7 footnotes.

At 1280 px: 12 954 px tall, `before/09-fields-and-potentials_1280_t00 to t07.png` and `after/09-fields-and-potentials_1280_t00 to t07.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×4); span.in 10.8 px (×16); span.out 10.8 px (×4); p.preset-kicker 10.6 px (×2); code 10.9 px (×2).

Left for the chapter task:

- LEFT OVER, Figure 9.4 (Section 9.5, Gauss's law): the label G M r / R³ is crossed by the blue line; `sheets/09-fields-and-potentials_1280_0.png`, `after/09-fields-and-potentials_1280_t04.png`.
- LEFT MISC, Sessions of 9.3 and 9.5: three console listings scroll inside their box (up to 987 px in 860 px at 1280, 469 to 987 px in 354 px at 390); the scroll shows a shadow now.
- LEFT MISC, listing in Section 9.5, Gauss's law: 1172 px in a 860 px box, scrolls inside it (N7); `after/09-fields-and-potentials_1280_t04.png`.
- LEFT RAW, 31 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 18 556 px tall, `before/09-fields-and-potentials_390_t00 to t10.png` and `after/09-fields-and-potentials_390_t00 to t10.png`.

Found and repaired in the shared styling:

- FIXED S3, 1 equations wider than the 358 px column (eq-gauss); they still scroll, with a shadow (N3); first at `before/09-fields-and-potentials_390_t06.png`.
- FIXED S2, labels under 9 px in 3 drawings, smallest size in brackets: Figures 9.1 (7 px), 9.2 (7 px), 9.4 (7 px); contact sheet `sheets/09-fields-and-potentials_390_0.png` shows them after the repair.
- FIXED S5, sidebar 494 px tall before the text, now 167 px; `before/09-fields-and-potentials_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×4); span.in 10.8 px (×16); span.out 10.8 px (×4); p.preset-kicker 10.6 px (×2); span.fig-tag 10.9 px (×1).

Left for the chapter task:

- LEFT OVER, Figure 9.1 (Section 9.1, The field, summed from its sources), 390 only, the larger labels meet: 'mountain: 0.00365 m/' / 'and 0.00234 m/s² up'; 'mountain: 0.00365 m/' / 'tilt 76.6″ toward th'; `sheets/09-fields-and-potentials_390_0.png`, `after/09-fields-and-potentials_390_t01.png`.
- LEFT OVER, Figure 9.4 (Section 9.5, Gauss's law), 390 only, the larger labels meet: '0' / '0.0'; `sheets/09-fields-and-potentials_390_0.png`, `after/09-fields-and-potentials_390_t07.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 9.1 (392 px), 9.2 (392 px), 9.4 (392 px); `sheets/09-fields-and-potentials_390_0.png`.
- LEFT MISC, listing in Section 9.3, Slopes without a step: dual numbers: 555 px in a 354 px box, scrolls inside it (N7); `after/09-fields-and-potentials_390_t03.png`.
- LEFT MISC, listing in A world measured by taxi: 602 px in a 354 px box, scrolls inside it (N7); `after/09-fields-and-potentials_390_t04.png`.
- LEFT MISC, listing in Section 9.5, Gauss's law: 1172 px in a 354 px box, scrolls inside it (N7); `after/09-fields-and-potentials_390_t06.png`.


### 10-rotation.html (Chapter 10. Rotation)

Holds 5 figures, 5 svgs, 23 math, 1 applets, 10 problems, 2 examples, 14 footnotes.

At 1280 px: 19 770 px tall, `before/10-rotation_1280_t00 to t10.png` and `after/10-rotation_1280_t00 to t10.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-euler-equations in Section 10.6, Euler's equations and the intermediate axis: 716 px of mathematics in a 605 px box; now fits; `before/10-rotation_1280_t05.png`.
- FIXED S9, text under 11.5 px: a 11 px (×13); p.preset-kicker 10.6 px (×5); code 10.9 px (×5); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 10.1 (Section 10.1, The torque of a force applied off the centre): the labels centre of mass and lever arm 0.447 m overlap the body's outline; a dashed construction line leaves the frame at the top (BLEED, now cut at the panel); `sheets/10-rotation_1280_0.png`, `after/10-rotation_1280_t00.png`.
- LEFT OVER, Figure 10.4 (Section 10.6, Euler's equations and the intermediate axis): the labels axis 3, greatest I and axis 2, middle I lie over the curves; the note Each curve: |L| fixed … runs past the frame; `sheets/10-rotation_1280_0.png`, `after/10-rotation_1280_t06.png`.
- LEFT MISC, Applet 10.3: the control row: the shape select's label sits above its box while the sliders' labels sit beside theirs, so the row's baselines do not match.
- LEFT RAW, 55 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 29 458 px tall, `before/10-rotation_390_t00 to t16.png` and `after/10-rotation_390_t00 to t16.png`.

Found and repaired in the shared styling:

- FIXED S3, 5 equations wider than the 358 px column (eq-L-triple, eq-euler-equations, eq-euler-linear, eq-tidal-torque, eq-moon-free); they still scroll, with a shadow (N3); first at `before/10-rotation_390_t08.png`.
- FIXED S2, labels under 9 px in 4 drawings, smallest size in brackets: Figures 10.1 (6.6 px), 10.2 (8.4 px), 10.4 (6.8 px), 10.5 (6.2 px); contact sheet `sheets/10-rotation_390_0.png` shows them after the repair.
- FIXED S8, applet in Section 10.2, The moment of inertia (Figure 10.3): buttons 29 px tall; `before/10-rotation_390_t04.png`.
- FIXED S5, sidebar 602 px tall before the text, now 167 px; `before/10-rotation_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×13); p.preset-kicker 10.6 px (×5); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 10.2 (Section 10.2, The moment of inertia), 390 only, the larger labels meet: '4 rad/s' / 'disc of radius 0.5 m'; `sheets/10-rotation_390_0.png`, `after/10-rotation_390_t03.png`.
- LEFT OVER, Figure 10.4 (Section 10.6, Euler's equations and the intermediate axis), 390 only, the larger labels meet: 'axis 1, least I' / 'Dashed: the far side'; 'Each curve: |L| fixe' / 'L₁²/I₁ + L₂²/I₂ + L₃'; 'L₁²/I₁ + L₂²/I₂ + L₃' / 'Dashed: the far side'; `sheets/10-rotation_390_0.png`, `after/10-rotation_390_t10.png`.
- LEFT OVER, Figure 10.5 (Section 10.7, The Moon's locked face), 390 only, the larger labels meet: '15' / 'the dumbbell drawn f'; 'the orbit, seen from' / 'the dumbbell drawn f'; `sheets/10-rotation_390_0.png`, `after/10-rotation_390_t11.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 10.1 (420 px), 10.4 (406 px), 10.5 (448 px); `sheets/10-rotation_390_0.png`.


### 11-contact.html (Chapter 11. Contact)

Holds 4 figures, 4 svgs, 10 math, 1 applets, 10 problems, 1 examples, 11 footnotes.

At 1280 px: 17 092 px tall, `before/11-contact_1280_t00 to t09.png` and `after/11-contact_1280_t00 to t09.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: p.preset-kicker 10.6 px (×10); code 10.9 px (×10); a 11 px (×10); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT BLEED, Figure 11.1 (Section 11.1, Which pairs might touch, and the separating): the floor is drawn as two polygons 1786 px wide and 464 px tall, in a drawing 775 px wide and 363 px tall, the first starting 680 px left of it; they painted grey over the caption, the next paragraph and the sidebar's column. The clip cuts it 3 rem outside the panel; the script should draw the floor to the frame; `sheets/11-contact_1280_0.png`, `after/11-contact_1280_t01.png`.
- LEFT PAST, Figure 11.3 (Section 11.4, What a contact keeps): the legend entry the puck's speed, m/s and the label sums to 0.5 J run to or past the frame; `sheets/11-contact_1280_0.png`, `after/11-contact_1280_t03.png`.
- LEFT PAST, Figure 11.4 (Section 11.6, Several points at once): the note at rest: 14.73, 9.82, 4.91 a corner runs past the frame; Tier 7's ten is crossed by the dashed line; `sheets/11-contact_1280_0.png`, `after/11-contact_1280_t05.png`.
- LEFT RAW, 29 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 26 757 px tall, `before/11-contact_390_t00 to t14.png` and `after/11-contact_390_t00 to t14.png`.

Found and repaired in the shared styling:

- FIXED S3, 3 equations wider than the 358 px column (eq-point-velocity, eq-energy-loss, eq-complementarity); they still scroll, with a shadow (N3); first at `before/11-contact_390_t03.png`.
- FIXED S2, labels under 9 px in 3 drawings, smallest size in brackets: Figures 11.1 (6.4 px), 11.3 (6.2 px), 11.4 (6.2 px); contact sheet `sheets/11-contact_390_0.png` shows them after the repair.
- FIXED S5, sidebar 547 px tall before the text, now 167 px; `before/11-contact_390_t00.png`.
- FIXED S9, text under 11.5 px: p.preset-kicker 10.6 px (×10); a 10.4 px (×10); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×10).

Left for the chapter task:

- LEFT OVER, Figure 11.4 (Section 11.6, Several points at once), 390 only, the larger labels meet: 'floor, left' / '11.51'; 'floor, right' / '12.97'; 'box 1, left' / '7.256'; `sheets/11-contact_390_0.png`, `after/11-contact_390_t09.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 11.1 (434 px), 11.3 (448 px), 11.4 (448 px); `sheets/11-contact_390_0.png`.


### 17-charges-at-rest-and-in-motion.html (Chapter 17. Charges at rest and in motion)

Holds 10 figures, 10 svgs, 2 tables, 24 math, 1 applets, 13 problems, 3 examples, 28 footnotes.

At 1280 px: 31 108 px tall, `before/17-charges-at-rest-and-in-motion_1280_t00 to t17.png` and `after/17-charges-at-rest-and-in-motion_1280_t00 to t17.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-boris in Section 17.8, Cyclotron motion and Boris's step: 852 px of mathematics in a 605 px box; still scrolls (wider than the figures' column); `before/17-charges-at-rest-and-in-motion_1280_t09.png`.
- FIXED S9, text under 11.5 px: a 11 px (×26); p.preset-kicker 10.6 px (×21); code 10.9 px (×21); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×13).

Left for the chapter task:

- LEFT OVER, Figure 17.2 (Section 17.2, A contested experiment): the label objects lies under the first box's border and its arrow; `sheets/17-charges-at-rest-and-in-motion_1280_0.png`, `after/17-charges-at-rest-and-in-motion_1280_t02.png`.
- LEFT PAST, Figure 17.3 (Section 17.3, The null test: nothing inside a shell): the right panel's label 2 × 10⁻⁹ sits at the frame's edge; `sheets/17-charges-at-rest-and-in-motion_1280_0.png`, `after/17-charges-at-rest-and-in-motion_1280_t03.png`.
- LEFT PAST, Figure 17.4 (Section 17.5, Superposition and the potential): the note E at the midpoint, 1797.51 ± 8.2 × 10⁻⁷ V/m runs past the frame; `sheets/17-charges-at-rest-and-in-motion_1280_0.png`, `after/17-charges-at-rest-and-in-motion_1280_t05.png`.
- LEFT PAST, Figure 17.5 (Section 17.5, Superposition and the potential): the legend entry along z, across the plane and the note at 1 cm: +0.315 μJ in the plane run past the frame; `sheets/17-charges-at-rest-and-in-motion_1280_0.png`, `after/17-charges-at-rest-and-in-motion_1280_t06.png`.
- LEFT PAST, Figure 17.6 (Section 17.6, Currents and the magnetic field): the note at 10 m: 1.99 × 10⁻⁹ T, 0.0995 of the long wire's value runs past the frame; `sheets/17-charges-at-rest-and-in-motion_1280_0.png`, `after/17-charges-at-rest-and-in-motion_1280_t07.png`.
- LEFT PAST, Figure 17.7 (Section 17.7, The Lorentz force): the notes Proton going right, after half a turn … and Proton going left, … run past the frame; `sheets/17-charges-at-rest-and-in-motion_1280_1.png`, `after/17-charges-at-rest-and-in-motion_1280_t07.png`.
- LEFT OVER, Figure 17.8 (Section 17.8, Cyclotron motion and Boris's step): Boris's circle: 1.0770 r and exact circle: r lie across the circles; left out by Newton: 2π(1 − 1/γ) lies across the lines and dots; the bottom line runs past the frame; `sheets/17-charges-at-rest-and-in-motion_1280_1.png`, `after/17-charges-at-rest-and-in-motion_1280_t10.png`.
- LEFT OVER, Figure 17.10 (Section 17.9, Fields that sort and weigh): the label SI: 1.602177 lies across the band's edges; `sheets/17-charges-at-rest-and-in-motion_1280_1.png`, `after/17-charges-at-rest-and-in-motion_1280_t13.png`.
- LEFT MISC, Figure 17.4 (contrast tool) (Section 17.5, Superposition and the potential): the white + and − on the two charges are white on a coloured disc; the contrast tool reads them as white on white (a false hit); `sheets/17-charges-at-rest-and-in-motion_1280_0.png`, `after/17-charges-at-rest-and-in-motion_1280_t05.png`.
- LEFT MISC, contrast 1:1: '+' (Figure 17.4), a false hit if white on a disc.
- LEFT RAW, 43 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 47 581 px tall, `before/17-charges-at-rest-and-in-motion_390_t00 to t26.png` and `after/17-charges-at-rest-and-in-motion_390_t00 to t26.png`.

Found and repaired in the shared styling:

- FIXED S3, 3 equations wider than the 358 px column (eq-shell-field, eq-boris, eq-mirror-force); they still scroll, with a shadow (N3); first at `before/17-charges-at-rest-and-in-motion_390_t05.png`.
- FIXED S2, labels under 9 px in 9 drawings, smallest size in brackets: Figures 17.1 (6.2 px), 17.2 (6.2 px), 17.3 (6.2 px), 17.4 (6.2 px), 17.5 (6.2 px), 17.6 (6.2 px), 17.7 (6.2 px), 17.8 (6.2 px), 17.10 (6.2 px); contact sheet `sheets/17-charges-at-rest-and-in-motion_390_0.png` shows them after the repair.
- FIXED S5, sidebar 626 px tall before the text, now 167 px; `before/17-charges-at-rest-and-in-motion_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×26); p.preset-kicker 10.6 px (×21); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×13).

Left for the chapter task:

- LEFT OVER, Figure 17.1 (Section 17.1, Coulomb's balance and his three trials), 390 only, the larger labels meet: 'trial 1: 36°' / '0.90'; `sheets/17-charges-at-rest-and-in-motion_390_0.png`, `after/17-charges-at-rest-and-in-motion_390_t02.png`.
- LEFT OVER, Figure 17.2 (Section 17.2, A contested experiment), 390 only, the larger labels meet: 'Coulomb, 1785: the i' / 'objects'; 'trials 36°, 18°, 8½°' / 'objects'; `sheets/17-charges-at-rest-and-in-motion_390_0.png`, `after/17-charges-at-rest-and-in-motion_390_t03.png`.
- LEFT OVER, Figure 17.4 (Section 17.5, Superposition and the potential), 390 only, the larger labels meet: 'E at the midpoint,' / '1797.51 ± 8.2 × 10⁻⁷'; 'lines: drawing,' / 'the midpoint rule'; `sheets/17-charges-at-rest-and-in-motion_390_0.png`, `after/17-charges-at-rest-and-in-motion_390_t08.png`.
- LEFT OVER, Figure 17.5 (Section 17.5, Superposition and the potential), 390 only, the larger labels meet: '−40' / '−0.06'; 'at 1 cm: +0.315 μJ i' / '−0.633 μJ across it'; `sheets/17-charges-at-rest-and-in-motion_390_1.png`, `after/17-charges-at-rest-and-in-motion_390_t09.png`.
- LEFT OVER, Figure 17.6 (Section 17.6, Currents and the magnetic field), 390 only, the larger labels meet: 'at 1 cm: 1.9999 × 10' / 'against 2 × 10⁻⁵ T'; 'at 10 m: 1.99 × 10⁻⁹' / '0.0995 of the long w'; `sheets/17-charges-at-rest-and-in-motion_390_1.png`, `after/17-charges-at-rest-and-in-motion_390_t11.png`.
- LEFT OVER, Figure 17.7 (Section 17.7, The Lorentz force), 390 only, the larger labels meet: 'Proton going right, ' / 'y = -2.0879 cm'; 'y = -2.0879 cm' / '± 2.6 × 10⁻⁵ cm'; 'Proton going left, a' / 'y = +2.0879 cm'; `sheets/17-charges-at-rest-and-in-motion_390_1.png`, `after/17-charges-at-rest-and-in-motion_390_t12.png`.
- LEFT OVER, Figure 17.8 (Section 17.8, Cyclotron motion and Boris's step), 390 only, the larger labels meet: "Boris's circle: 1.07" / 'exact circle: r'; 'Ω dt' / 'lag a turn at 0.8: 0'; `sheets/17-charges-at-rest-and-in-motion_390_1.png`, `after/17-charges-at-rest-and-in-motion_390_t15.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 17.1 (448 px), 17.2 (448 px), 17.3 (448 px), 17.4 (448 px), 17.5 (448 px), 17.6 (448 px), 17.7 (448 px), 17.8 (448 px), 17.10 (448 px); `sheets/17-charges-at-rest-and-in-motion_390_0.png`.
- LEFT MISC, contrast 1:1: '+' (Figure 17.4), a false hit if white on a disc.


### 19-maxwells-equations-and-light.html (Chapter 19. Maxwell&#x27;s equations and light)

Holds 10 figures, 10 svgs, 3 tables, 27 math, 1 applets, 12 problems, 5 examples, 36 footnotes.

At 1280 px: 32 104 px tall, `before/19-maxwells-equations-and-light_1280_t00 to t17.png` and `after/19-maxwells-equations-and-light_1280_t00 to t17.png`.

Found and repaired in the shared styling:

- FIXED S3, equation (unlabelled) in Section 19.5, Radiation, and the energy it carries: 647 px of mathematics in a 605 px box; now fits; `before/19-maxwells-equations-and-light_1280_t08.png`.
- FIXED S9, text under 11.5 px: a 11 px (×33); p.preset-kicker 10.6 px (×7); code 10.9 px (×7); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×12).

Left for the chapter task:

- LEFT OVER, Figure 19.1 (Section 19.1, Two measures of one charge): the right panel's Foucault, 1862 and Hertz, 1888: +6.7 % (above the scale) overlap; `sheets/19-maxwells-equations-and-light_1280_0.png`, `after/19-maxwells-equations-and-light_1280_t02.png`.
- LEFT OVER, Figure 19.2 (Section 19.1, Two measures of one charge): the event labels are struck through by the dotted year lines; `sheets/19-maxwells-equations-and-light_1280_0.png`, `after/19-maxwells-equations-and-light_1280_t02.png`.
- LEFT RAW, Figure 19.3 (Section 19.2, The current that charge conservation demands): the legend S₂ through the gap: μ₀ ε₀ dΦ_E/dt prints the subscript as _E; the legend round the wire runs past the frame; the label loop lies under the loop; `sheets/19-maxwells-equations-and-light_1280_0.png`, `after/19-maxwells-equations-and-light_1280_t03.png`.
- LEFT OVER, Figure 19.4 (A sheet's field, and the grid): the labels sheet, K = 1 A/m and far sheet, 1 m are crossed by the dashed vertical line; `sheets/19-maxwells-equations-and-light_1280_0.png`, `after/19-maxwells-equations-and-light_1280_t05.png`.
- LEFT PAST, Figure 19.5 (Section 19.4, The field is the source's past): the note charge: 1 nC at c/2 …, the labels outer circle and inner c (t − 1 ns) and the legend run past the frame; `sheets/19-maxwells-equations-and-light_1280_0.png`, `after/19-maxwells-equations-and-light_1280_t07.png`.
- LEFT PAST, Figure 19.7 (Section 19.5, Radiation, and the energy it carries): the note 1 nC m at 100 MHz … at 10 m across: 20.685 m, far zone beyond c/ω = 0. runs past the frame; `sheets/19-maxwells-equations-and-light_1280_0.png`, `after/19-maxwells-equations-and-light_1280_t09.png`.
- LEFT PAST, Figure 19.9 (Section 19.7, Every earlier force, looked back on): the legend entry carried forward: 1.00001 runs past the frame; c_g is printed with a raw subscript (RAW); `sheets/19-maxwells-equations-and-light_1280_1.png`, `after/19-maxwells-equations-and-light_1280_t11.png`.
- LEFT RAW, 109 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 47 056 px tall, `before/19-maxwells-equations-and-light_390_t00 to t26.png` and `after/19-maxwells-equations-and-light_390_t00 to t26.png`.

Found and repaired in the shared styling:

- FIXED S3, 6 equations wider than the 358 px column (eq-capacitor-field, eq-vacuum, eq-lienard-wiechert, eq-poynting, unlabelled, eq-dipole); they still scroll, with a shadow (N3); first at `before/19-maxwells-equations-and-light_390_t05.png`.
- FIXED S2, labels under 9 px in 9 drawings, smallest size in brackets: Figures 19.1 (6.2 px), 19.2 (6.2 px), 19.3 (6.2 px), 19.4 (6.2 px), 19.5 (6.2 px), 19.7 (6.2 px), 19.8 (6.2 px), 19.9 (6.2 px), 19.10 (6.2 px); contact sheet `sheets/19-maxwells-equations-and-light_390_0.png` shows them after the repair.
- FIXED S5, sidebar 611 px tall before the text, now 167 px; `before/19-maxwells-equations-and-light_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×33); p.preset-kicker 10.6 px (×7); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×12).

Left for the chapter task:

- LEFT OVER, Figure 19.1 (Section 19.1, Two measures of one charge), 390 only, the larger labels meet: 'Hertz, 1888: +6.7 %' / '(above the scale)'; `sheets/19-maxwells-equations-and-light_390_0.png`, `after/19-maxwells-equations-and-light_390_t03.png`.
- LEFT OVER, Figure 19.3 (Section 19.2, The current that charge conservation demands), 390 only, the larger labels meet: '0' / '0.00'; `sheets/19-maxwells-equations-and-light_390_0.png`, `after/19-maxwells-equations-and-light_390_t05.png`.
- LEFT OVER, Figure 19.5 (Section 19.4, The field is the source's past), 390 only, the larger labels meet: 'charge: 1 nC at c/2,' / 'stopped in 1 ns at t'; 'stopped in 1 ns at t' / 'read at t = 4 ns'; 'outer circle c t = 1' / 'inner c (t − 1 ns) ='; `sheets/19-maxwells-equations-and-light_390_1.png`, `after/19-maxwells-equations-and-light_390_t10.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 19.1 (448 px), 19.2 (448 px), 19.3 (448 px), 19.4 (448 px), 19.5 (448 px), 19.7 (448 px), 19.8 (448 px), 19.9 (448 px), 19.10 (448 px); `sheets/19-maxwells-equations-and-light_390_0.png`.


### 22-entropy-and-times-arrow.html (Chapter 22. Entropy and time&#x27;s arrow)

Holds 10 figures, 10 svgs, 2 tables, 22 math, 2 applets, 12 problems, 4 examples, 36 footnotes.

At 1280 px: 31 095 px tall, `before/22-entropy-and-times-arrow_1280_t00 to t17.png` and `after/22-entropy-and-times-arrow_1280_t00 to t17.png`.

Found and repaired in the shared styling:

- FIXED S3, equation prob-einstein-relation in Problems: 791 px of mathematics in a 575 px box; still scrolls (wider than the figures' column); `before/22-entropy-and-times-arrow_1280_t15.png`.
- FIXED S9, text under 11.5 px: a 11 px (×36); p.preset-kicker 10.6 px (×17); code 10.9 px (×17); span.fig-tag 10.9 px (×2); span.problem-kind 11.2 px (×12).

Left for the chapter task:

- LEFT OVER, Figure 22.1 (Chapter 22Entropy and time's arrow): the event labels are struck through by the dotted year lines; the 1905 label reaches the frame's edge; `sheets/22-entropy-and-times-arrow_1280_0.png`, `after/22-entropy-and-times-arrow_1280_t00.png`.
- LEFT OVER, Figure 22.2 (Einstein's solid, counted exactly): the right panel's label most arrangements, 60 lies over the data trace; peak: 264.42 lies on the curve; `sheets/22-entropy-and-times-arrow_1280_0.png`, `after/22-entropy-and-times-arrow_1280_t03.png`.
- LEFT PAST, Figure 22.4 (Every state returns): the legend entry Boltzmann's count (0.8)^t runs past the frame (and writes the power with a caret, RAW); the legend rows lie over the curve; `sheets/22-entropy-and-times-arrow_1280_0.png`, `after/22-entropy-and-times-arrow_1280_t05.png`.
- LEFT PAST, Figure 22.5 (Section 22.4, Running a gas backwards): the text of the first and last boxes runs to or past the box's border (Loschmidt 1876: … runs back); `sheets/22-entropy-and-times-arrow_1280_0.png`, `after/22-entropy-and-times-arrow_1280_t06.png`.
- LEFT RAW, Figure 22.6 (Section 22.4, Running a gas backwards): the y ticks are written 10^3, 10^-3 … with carets; the label × 1081 a collision is crossed by the dashed line; `sheets/22-entropy-and-times-arrow_1280_0.png`, `after/22-entropy-and-times-arrow_1280_t07.png`.
- LEFT OVER, Figure 22.8 (Landauer's cost of forgetting): the legend at the top right lies over the bars and the dashed unit line; `sheets/22-entropy-and-times-arrow_1280_0.png`, `after/22-entropy-and-times-arrow_1280_t10.png`.
- LEFT RAW, Figure 22.9 (Perrin's measurements): the title Avogadro's number, in units of 10^23 writes the power with a caret; `sheets/22-entropy-and-times-arrow_1280_1.png`, `after/22-entropy-and-times-arrow_1280_t12.png`.
- LEFT RAW, 71 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 43 520 px tall, `before/22-entropy-and-times-arrow_390_t00 to t24.png` and `after/22-entropy-and-times-arrow_390_t00 to t24.png`.

Found and repaired in the shared styling:

- FIXED S3, 1 equations wider than the 358 px column (prob-einstein-relation); they still scroll, with a shadow (N3); first at `before/22-entropy-and-times-arrow_390_t21.png`.
- FIXED S2, labels under 9 px in 8 drawings, smallest size in brackets: Figures 22.1 (6.2 px), 22.2 (6.2 px), 22.4 (6.2 px), 22.5 (6.2 px), 22.6 (6.2 px), 22.8 (6.2 px), 22.9 (6.2 px), 22.10 (6.2 px); contact sheet `sheets/22-entropy-and-times-arrow_390_0.png` shows them after the repair.
- FIXED S8, applet in Counting every state of a magnet (Figure 22.3): buttons 29 px tall; `before/22-entropy-and-times-arrow_390_t06.png`.
- FIXED S5, sidebar 802 px tall before the text, now 167 px; `before/22-entropy-and-times-arrow_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×36); p.preset-kicker 10.6 px (×17); span.fig-tag 10.9 px (×2); span.problem-kind 11.2 px (×12).

Left for the chapter task:

- LEFT OVER, Figure 22.6 (Section 22.4, Running a gas backwards), 390 only, the larger labels meet: 'binary64: how far th' / 'proven ranges: discs'; `sheets/22-entropy-and-times-arrow_390_1.png`, `after/22-entropy-and-times-arrow_390_t10.png`.
- LEFT OVER, Figure 22.10 (Perrin's measurements), 390 only, the larger labels meet: '0' / '0 µm'; `sheets/22-entropy-and-times-arrow_390_1.png`, `after/22-entropy-and-times-arrow_390_t19.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): 22.1 (448 px), 22.2 (448 px), 22.4 (448 px), 22.5 (448 px), 22.6 (448 px), 22.8 (448 px), 22.9 (448 px), 22.10 (448 px); `sheets/22-entropy-and-times-arrow_390_0.png`.
- LEFT MISC, table in Perrin's measurements: 453 px in a 358 px box, scrolls inside it (N7); `after/22-entropy-and-times-arrow_390_t17.png`.


### interlude-a-how-a-computer-adds.html (Interlude A. How a computer adds)

Holds 9 figures, 8 svgs, 19 math, 1 applets, 11 problems, 18 footnotes.

At 1280 px: 20 225 px tall, `before/interlude-a-how-a-computer-adds_1280_t00 to t11.png` and `after/interlude-a-how-a-computer-adds_1280_t00 to t11.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×18); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×11).

Left for the chapter task:

- LEFT PAST, Figure IA.3 (Section IA.2, Addition, bit by bit): the bottom row label s = fl(a + b) = 1.000₂ × 2² = 4 starts left of the frame; `sheets/interlude-a-how-a-computer-adds_1280_0.png`, `after/interlude-a-how-a-computer-adds_1280_t01.png`.
- LEFT RAW, 129 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 28 444 px tall, `before/interlude-a-how-a-computer-adds_390_t00 to t15.png` and `after/interlude-a-how-a-computer-adds_390_t00 to t15.png`.

Found and repaired in the shared styling:

- FIXED S3, 1 equations wider than the 358 px column (eq-two-product); they still scroll, with a shadow (N3); first at `before/interlude-a-how-a-computer-adds_390_t08.png`.
- FIXED S2, labels under 9 px in 5 drawings, smallest size in brackets: Figures IA.1 (6.3 px), IA.2 (7.6 px), IA.4 (5.5 px), IA.6 (5.8 px), IA.8 (7.6 px); contact sheet `sheets/interlude-a-how-a-computer-adds_390_0.png` shows them after the repair.
- FIXED S5, sidebar 791 px tall before the text, now 167 px; `before/interlude-a-how-a-computer-adds_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×18); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×11).

Left for the chapter task:

- LEFT OVER, Figure IA.1 (Section IA.1, A number and its fields), 390 only, the larger labels meet: 'sign' / 'exponent'; `sheets/interlude-a-how-a-computer-adds_390_0.png`, `after/interlude-a-how-a-computer-adds_390_t00.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): IA.1 (440 px), IA.2 (364 px), IA.4 (500 px), IA.6 (472 px), IA.8 (364 px); `sheets/interlude-a-how-a-computer-adds_390_0.png`.


### interlude-b-truncation-rounding-and-the-declared-error.html (Interlude B. Truncation, rounding and the declared error)

Holds 3 figures, 2 svgs, 1 tables, 12 math, 1 applets, 8 problems, 4 footnotes.

At 1280 px: 10 768 px tall, `before/interlude-b-truncation-rounding-and-the-declared-error_1280_t00 to t05.png` and `after/interlude-b-truncation-rounding-and-the-declared-error_1280_t00 to t05.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-exact-step in Section IB.2, Local error and the order of a method: 717 px of mathematics in a 613 px box; now fits; `before/interlude-b-truncation-rounding-and-the-declared-error_1280_t01.png`.
- FIXED S9, text under 11.5 px: span.fig-tag 10.9 px (×1); a 11 px (×3); a 9 px (×1); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT OVER, Figure IB.3 (Section IB.5, Stability): the label ω h = 2 is crossed by the blue curve; `sheets/interlude-b-truncation-rounding-and-the-declared-error_1280_0.png`, `after/interlude-b-truncation-rounding-and-the-declared-error_1280_t03.png`.
- LEFT RAW, 7 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 15 136 px tall, `before/interlude-b-truncation-rounding-and-the-declared-error_390_t00 to t08.png` and `after/interlude-b-truncation-rounding-and-the-declared-error_390_t00 to t08.png`.

Found and repaired in the shared styling:

- FIXED S3, 1 equations wider than the 358 px column (eq-exact-step); they still scroll, with a shadow (N3); first at `before/interlude-b-truncation-rounding-and-the-declared-error_390_t02.png`.
- FIXED S2, labels under 9 px in 2 drawings, smallest size in brackets: Figures IB.1 (7 px), IB.3 (7 px); contact sheet `sheets/interlude-b-truncation-rounding-and-the-declared-error_390_0.png` shows them after the repair.
- FIXED S5, sidebar 495 px tall before the text, now 167 px; `before/interlude-b-truncation-rounding-and-the-declared-error_390_t00.png`.
- FIXED S9, text under 11.5 px: span.fig-tag 10.9 px (×1); a 10.4 px (×3); a 9 px (×1); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): IB.1 (392 px), IB.3 (392 px); `sheets/interlude-b-truncation-rounding-and-the-declared-error_390_0.png`.


### interlude-e-fields-on-a-grid.html (Interlude E. Fields on a grid)

Holds 6 figures, 6 svgs, 1 tables, 96 math, 1 applets, 9 problems, 19 footnotes.

At 1280 px: 21 797 px tall, `before/interlude-e-fields-on-a-grid_1280_t00 to t12.png` and `after/interlude-e-fields-on-a-grid_1280_t00 to t12.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-divcurl in Section IE.5, Gauss's law, kept exactly: 637 px of mathematics in a 606 px box; now fits; `before/interlude-e-fields-on-a-grid_1280_t07.png`.
- FIXED S9, text under 11.5 px: span.in 10.8 px (×9); a 11 px (×19); span.out.err 10.8 px (×1); span.fig-tag 10.9 px (×1); span.out 10.8 px (×1).
- FIXED S11, label 'S = 0.7' in Figure IE.5: amber on white, 4.17:1.

Left for the chapter task:

- LEFT OVER, Figure IE.2 (Section IE.3, Stability: the Courant–Friedrichs–Lewy condi): the legend sits against the x label Courant number S = c dt / ds; `sheets/interlude-e-fields-on-a-grid_1280_0.png`, `after/interlude-e-fields-on-a-grid_1280_t03.png`.
- LEFT RAW, Figure IE.5 (Section IE.4, Dispersion: the speed of each wave): the right panel's labels S = 0.7 and S = 0.5 are crossed by the curves; the legend writes n_a⁴ with a raw subscript; `sheets/interlude-e-fields-on-a-grid_1280_0.png`, `after/interlude-e-fields-on-a-grid_1280_t05.png`.
- LEFT BLEED, Figure IE.6 (Section IE.4, Dispersion: the speed of each wave): in the right panel the growth lines run up to and past the frame's top edge; `sheets/interlude-e-fields-on-a-grid_1280_0.png`, `after/interlude-e-fields-on-a-grid_1280_t06.png`.
- LEFT MISC, listing in Section IE.3, Stability: the Courant–Friedrichs–Lewy condi: 1179 px in a 860 px box, scrolls inside it (N7); `after/interlude-e-fields-on-a-grid_1280_t03.png`.
- LEFT RAW, 1 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 30 463 px tall, `before/interlude-e-fields-on-a-grid_390_t00 to t16.png` and `after/interlude-e-fields-on-a-grid_390_t00 to t16.png`.

Found and repaired in the shared styling:

- FIXED S3, 6 equations wider than the 358 px column (eq-curls, eq-line-faraday, eq-central, unlabelled, eq-divcurl, eq-energy-bounds); they still scroll, with a shadow (N3); first at `before/interlude-e-fields-on-a-grid_390_t01.png`.
- FIXED S2, labels under 9 px in 5 drawings, smallest size in brackets: Figures IE.1 (5.5 px), IE.2 (6.8 px), IE.3 (5.5 px), IE.5 (5.5 px), IE.6 (5.5 px); contact sheet `sheets/interlude-e-fields-on-a-grid_390_0.png` shows them after the repair.
- FIXED S8, applet in Courant, Friedrichs and Lewy, 1928 (Figure IE.4): buttons 29 px, 29 px tall; `before/interlude-e-fields-on-a-grid_390_t07.png`.
- FIXED S5, sidebar 649 px tall before the text, now 167 px; `before/interlude-e-fields-on-a-grid_390_t00.png`.
- FIXED S9, text under 11.5 px: span.in 10.8 px (×9); a 10.4 px (×19); span.out.err 10.8 px (×1); span.fig-tag 10.9 px (×1); span.out 10.8 px (×1).
- FIXED S11, label 'S = 0.7' in Figure IE.5: amber on white, 4.17:1.

Left for the chapter task:

- LEFT OVER, Figure IE.1 (Section IE.1, The staggered grid), 390 only, the larger labels meet: 'the cell: E on the e' / 'z'; `sheets/interlude-e-fields-on-a-grid_390_0.png`, `after/interlude-e-fields-on-a-grid_390_t01.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): IE.1 (504 px), IE.2 (406 px), IE.3 (504 px), IE.5 (504 px), IE.6 (504 px); `sheets/interlude-e-fields-on-a-grid_390_0.png`.
- LEFT MISC, listing in Interlude EFields on a grid: 586 px in a 354 px box, scrolls inside it (N7); `after/interlude-e-fields-on-a-grid_390_t00.png`.
- LEFT MISC, listing in Section IE.3, Stability: the Courant–Friedrichs–Lewy condi: 1179 px in a 354 px box, scrolls inside it (N7); `after/interlude-e-fields-on-a-grid_390_t05.png`.
- LEFT MISC, listing in Section IE.5, Gauss's law, kept exactly: 810 px in a 354 px box, scrolls inside it (N7); `after/interlude-e-fields-on-a-grid_390_t10.png`.


### appendix-a-the-engines-arithmetic.html (Appendix A. The engine&#x27;s arithmetic, proved)

Holds 2 figures, 1 svgs, 40 math, 1 applets, 1 notes, 4 problems, 1 examples, 4 footnotes.

At 1280 px: 7 051 px tall, `before/appendix-a-the-engines-arithmetic_1280_t00 to t03.png` and `after/appendix-a-the-engines-arithmetic_1280_t00 to t04.png`.

Found and repaired in the shared styling:

- FIXED S4, margin note beside Section A.1, Numbers a computer can hold crosses h2#sec-two-sum (176x58); `before/appendix-a-the-engines-arithmetic_1280_t00.png`.
- FIXED S9, text under 11.5 px: a 11 px (×2); span.in 10.8 px (×6); span.out 10.8 px (×3); a 8.8 px (×2); span.t-k 10.8 px (×2).

Left for the chapter task:

- LEFT PAST, Figure A.1 (Section A.5, How tight the ranges are): the label 1: the range's edge; the … runs past the frame; at 390 the tick labels 0 and 10⁰ overlap; `sheets/appendix-a-the-engines-arithmetic_1280_0.png`, `after/appendix-a-the-engines-arithmetic_1280_t02.png`.

At 390 px: 10 319 px tall, `before/appendix-a-the-engines-arithmetic_390_t00 to t05.png` and `after/appendix-a-the-engines-arithmetic_390_t00 to t05.png`.

Found and repaired in the shared styling:

- FIXED S2, labels under 9 px in 1 drawings, smallest size in brackets: Figures A.1 (5.6 px); contact sheet `sheets/appendix-a-the-engines-arithmetic_390_0.png` shows them after the repair.
- FIXED S5, sidebar 429 px tall before the text, now 167 px; `before/appendix-a-the-engines-arithmetic_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×2); span.in 10.8 px (×6); span.out 10.8 px (×3); a 8.8 px (×2); span.t-k 10.8 px (×2).

Left for the chapter task:

- LEFT OVER, Figure A.1 (Section A.5, How tight the ranges are), 390 only, the larger labels meet: '0' / '10⁰'; `sheets/appendix-a-the-engines-arithmetic_390_0.png`, `after/appendix-a-the-engines-arithmetic_390_t03.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): A.1 (490 px); `sheets/appendix-a-the-engines-arithmetic_390_0.png`.
- LEFT MISC, listing in Section A.1, Numbers a computer can hold: 455 px in a 354 px box, scrolls inside it (N7); `after/appendix-a-the-engines-arithmetic_390_t00.png`.
- LEFT MISC, listing in Section A.2, The rounding error of a sum, exactly: 626 px in a 334 px box, scrolls inside it (N7); `after/appendix-a-the-engines-arithmetic_390_t01.png`.
- LEFT MISC, listing in Section A.3, Ranges that carry their operands' doubt: 532 px in a 315 px box, scrolls inside it (N7); `after/appendix-a-the-engines-arithmetic_390_t02.png`.


### appendix-b-numerical-methods-a-compendium.html (Appendix B. Numerical methods, a compendium)

Holds 3 figures, 3 svgs, 17 tables, 17 math, 8 problems, 24 footnotes.

At 1280 px: 24 000 px tall, `before/appendix-b-numerical-methods-a-compendium_1280_t00 to t13.png` and `after/appendix-b-numerical-methods-a-compendium_1280_t00 to t13.png`.

Found and repaired in the shared styling:

- FIXED S3, equation eq-rk4 in Classical Runge–Kutta: 969 px of mathematics in a 619 px box; still scrolls (wider than the figures' column); `before/appendix-b-numerical-methods-a-compendium_1280_t01.png`.
- FIXED S3, equation eq-boris in Section B.4, A particle pusher: Boris's step: 982 px of mathematics in a 611 px box; still scrolls (wider than the figures' column); `before/appendix-b-numerical-methods-a-compendium_1280_t04.png`.
- FIXED S9, text under 11.5 px: a 9 px (×10); a 11 px (×11); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT BLEED, Figure B.1 (Stability limits, enforced): the blue curve rises 1110 px above the frame, the purple 160 px and the brown 133 px (the clip cuts them at the panel); ω h = 2 is crossed by the blue curve; `sheets/appendix-b-numerical-methods-a-compendium_1280_0.png`, `after/appendix-b-numerical-methods-a-compendium_1280_t05.png`.
- LEFT PAST, Figure B.3 (Series with a bounded tail): the two legend entries (the radius of angles.sin, its series summed in the engine's arithmetic …) run past the frame; `sheets/appendix-b-numerical-methods-a-compendium_1280_0.png`, `after/appendix-b-numerical-methods-a-compendium_1280_t07.png`.
- LEFT MISC, Tables B.11 and B.12: at 390 the tables are 364 and 512 px wide in 358 px and scroll inside their box (the shadow now shows it).
- LEFT RAW, 45 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 38 083 px tall, `before/appendix-b-numerical-methods-a-compendium_390_t00 to t21.png` and `after/appendix-b-numerical-methods-a-compendium_390_t00 to t20.png`.

Found and repaired in the shared styling:

- FIXED S3, 7 equations wider than the 358 px column (eq-rk4, eq-verlet, eq-leapfrog, eq-yee, eq-meeting, eq-boris, eq-elliptic); they still scroll, with a shadow (N3); first at `before/appendix-b-numerical-methods-a-compendium_390_t02.png`.
- FIXED S2, labels under 9 px in 3 drawings, smallest size in brackets: Figures B.1 (7 px), B.2 (7 px), B.3 (7 px); contact sheet `sheets/appendix-b-numerical-methods-a-compendium_390_0.png` shows them after the repair.
- FIXED S5, sidebar 1399 px tall before the text, now 167 px; `before/appendix-b-numerical-methods-a-compendium_390_t00.png`.
- FIXED S9, text under 11.5 px: a 9 px (×10); a 10.4 px (×11); span.problem-kind 11.2 px (×8).

Left for the chapter task:

- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): B.1 (392 px), B.2 (392 px), B.3 (392 px); `sheets/appendix-b-numerical-methods-a-compendium_390_0.png`.
- LEFT MISC, table in Section B.11, Statistical methods: 364 px in a 358 px box, scrolls inside it (N7); `after/appendix-b-numerical-methods-a-compendium_390_t15.png`.
- LEFT MISC, table in Section B.12, The methods side by side: 512 px in a 358 px box, scrolls inside it (N7); `after/appendix-b-numerical-methods-a-compendium_390_t16.png`.


### appendix-c-data-and-its-uncertainty.html (Appendix C. Data and its uncertainty)

Holds 4 figures, 4 svgs, 12 math, 1 applets, 6 problems, 3 examples, 47 footnotes.

At 1280 px: 17 791 px tall, `before/appendix-c-data-and-its-uncertainty_1280_t00 to t09.png` and `after/appendix-c-data-and-its-uncertainty_1280_t00 to t09.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: a 11 px (×45); span.in 10.8 px (×8); span.out 10.8 px (×3); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×6).

Left for the chapter task:

- LEFT OVER, Figure C.1 (Section C.6, The coverage factor and the 3σ range): the x label distance from the mean, in standard deviations σ is printed over the first legend row; ±√3σ = ±1.732σ: 100 % lies across the y axis; `sheets/appendix-c-data-and-its-uncertainty_1280_0.png`, `after/appendix-c-data-and-its-uncertainty_1280_t04.png`.
- LEFT PAST, Figure C.2 (Section C.7, Agreement counted in standard uncertainties): the x label … (log scale) runs past the frame; the top row's label and dot are cut by the frame's top edge; `sheets/appendix-c-data-and-its-uncertainty_1280_0.png`, `after/appendix-c-data-and-its-uncertainty_1280_t05.png`.
- LEFT PAST, Figure C.4 (Section C.8, A measured range and a proven range): the labels proven: 5.5134 ± 0.0004 and 1.6σ: agrees run past the frame; `sheets/appendix-c-data-and-its-uncertainty_1280_0.png`, `after/appendix-c-data-and-its-uncertainty_1280_t06.png`.
- LEFT MISC, listing in Section C.3, Type B: what a source states: 871 px in a 860 px box, scrolls inside it (N7); `after/appendix-c-data-and-its-uncertainty_1280_t02.png`.
- LEFT RAW, 35 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 26 271 px tall, `before/appendix-c-data-and-its-uncertainty_390_t00 to t14.png` and `after/appendix-c-data-and-its-uncertainty_390_t00 to t14.png`.

Found and repaired in the shared styling:

- FIXED S1, page scrolls sideways to 597 px: the text 'https://www.bipm.org/documents/20126/2071204/JCGM_' in Further reading; `before/appendix-c-data-and-its-uncertainty_390_t12.png`.
- FIXED S1, page scrolls sideways to 597 px: the text ': the Guide itself, short and exact; Clause 8 give' in Further reading; `before/appendix-c-data-and-its-uncertainty_390_t12.png`.
- FIXED S1, page scrolls sideways to 597 px: the text 'https://www.bipm.org/documents/20126/2071204/JCGM_' in Further reading; `before/appendix-c-data-and-its-uncertainty_390_t12.png`.
- FIXED S1, 8 unbroken strings in all (addresses and a decimal) reach past the column.
- FIXED S3, 2 equations wider than the 358 px column (eq-rectangular, eq-slope); they still scroll, with a shadow (N3); first at `before/appendix-c-data-and-its-uncertainty_390_t03.png`.
- FIXED S2, labels under 9 px in 3 drawings, smallest size in brackets: Figures C.1 (7 px), C.2 (7 px), C.4 (7 px); contact sheet `sheets/appendix-c-data-and-its-uncertainty_390_0.png` shows them after the repair.
- FIXED S5, sidebar 631 px tall before the text, now 167 px; `before/appendix-c-data-and-its-uncertainty_390_t00.png`.
- FIXED S9, text under 11.5 px: a 10.4 px (×45); span.in 10.8 px (×8); span.out 10.8 px (×3); span.fig-tag 10.9 px (×1); span.problem-kind 11.2 px (×6).

Left for the chapter task:

- LEFT OVER, Figure C.1 (Section C.6, The coverage factor and the 3σ range), 390 only, the larger labels meet: '0.3' / '±√3σ = ±1.732σ: 100 '; `sheets/appendix-c-data-and-its-uncertainty_390_0.png`, `after/appendix-c-data-and-its-uncertainty_390_t06.png`.
- LEFT OVER, Figure C.4 (Section C.8, A measured range and a proven range), 390 only, the larger labels meet: 'proven: 5.5134 ± 0.0' / '1.6σ: agrees'; `sheets/appendix-c-data-and-its-uncertainty_390_0.png`, `after/appendix-c-data-and-its-uncertainty_390_t09.png`.
- LEFT MISC, drawings that scroll sideways inside their panel at 390 (N4): C.1 (392 px), C.2 (392 px), C.4 (392 px); `sheets/appendix-c-data-and-its-uncertainty_390_0.png`.
- LEFT MISC, listing in Section C.2, Type A: the scatter of repeated readings: 625 px in a 315 px box, scrolls inside it (N7); `after/appendix-c-data-and-its-uncertainty_390_t02.png`.
- LEFT MISC, listing in Section C.3, Type B: what a source states: 871 px in a 354 px box, scrolls inside it (N7); `after/appendix-c-data-and-its-uncertainty_390_t03.png`.


### bibliography.html (Bibliography)

Holds text only.

At 1280 px: 29 275 px tall, `before/bibliography_1280_t00 to t16.png` and `after/bibliography_1280_t00 to t16.png`.
No defect found.

At 390 px: 43 183 px tall, `before/bibliography_390_t00 to t23.png` and `after/bibliography_390_t00 to t24.png`.

Found and repaired in the shared styling:

- FIXED S1, page scrolls sideways to 674 px: the text 'https://web.universiteitleiden.nl/fsw/verduin/stat' in Bibliography; `before/bibliography_390_t00.png`.
- FIXED S1, page scrolls sideways to 674 px: the text '. A chronology citing Stephen M. Stigler, The Hist' in Bibliography; `before/bibliography_390_t00.png`.
- FIXED S1, page scrolls sideways to 674 px: the text '. "Nouvelle édition, revue et fort augmentée par l' in Bibliography; `before/bibliography_390_t00.png`.
- FIXED S1, 20 unbroken strings in all (addresses and a decimal) reach past the column.


### chronology.html (Chronology)

Holds 1 tables.

At 1280 px: 10 657 px tall, `before/chronology_1280_t00 to t05.png` and `after/chronology_1280_t00 to t05.png`.
No defect found.

At 390 px: 16 393 px tall, `before/chronology_390_t00 to t09.png` and `after/chronology_390_t00 to t10.png`.

Found and repaired in the shared styling:

- FIXED S7, the table is 582 px wide in a 358 px box and the Source column is cut off; `before/chronology_390_t00.png`.


### experiments.html (Index of experiments and data sets)

Holds text only.

At 1280 px: 8 965 px tall, `before/experiments_1280_t00 to t04.png` and `after/experiments_1280_t00 to t04.png`.
No defect found.

At 390 px: 11 404 px tall, `before/experiments_390_t00 to t06.png` and `after/experiments_390_t00 to t06.png`.
No defect found.


### figures.html (Figures)

Holds text only.

At 1280 px: 7 489 px tall, `before/figures_1280_t00 to t04.png` and `after/figures_1280_t00 to t04.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: span.fig-tag 10.9 px (×23).

At 390 px: 12 463 px tall, `before/figures_390_t00 to t06.png` and `after/figures_390_t00 to t06.png`.

Found and repaired in the shared styling:

- FIXED S9, text under 11.5 px: span.fig-tag 10.9 px (×23).


### general-index.html (General index)

Holds text only.

At 1280 px: 12 608 px tall, `before/general-index_1280_t00 to t07.png` and `after/general-index_1280_t00 to t07.png`.
No defect found.

At 390 px: 12 306 px tall, `before/general-index_390_t00 to t06.png` and `after/general-index_390_t00 to t06.png`.
No defect found.


### glossary.html (Glossary)

Holds 60 math.

At 1280 px: 17 574 px tall, `before/glossary_1280_t00 to t09.png` and `after/glossary_1280_t00 to t09.png`.

Left for the chapter task:

- LEFT RAW, 40 plain subscripts such as `x_n` printed with the underscore in the text (N1).

At 390 px: 26 134 px tall, `before/glossary_390_t00 to t14.png` and `after/glossary_390_t00 to t14.png`.
No defect found.

