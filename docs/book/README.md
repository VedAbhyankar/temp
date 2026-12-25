# The book

Motion, Measured is the project's textbook, written in `docs/book/src/` and built into `docs/book/` by `tools/build_book.py`. How it is written, the voice and what a chapter holds, is `docs/book/STYLE.md`; its parts, chapters and the threads that run through them are `docs/book/OUTLINE.md`. This file is the contract for writing a document of it. Open `docs/book/index.html` in a browser; everything it needs is a local file.

```sh
python tools/build_book.py           # build every page, the contents and the apparatus's pages
python tools/build_book.py --check   # exit 1 if a page on disk is stale
python tools/screenshot.py book index        # look at a page (set CHROME to the browser)
```

`tests/test_book.py` fails while the book on disk differs from a fresh build. The per-tier lessons, `docs/notes/tier_notes/tierN.md`, are no part of the book: they are the engine's reference and the lessons window's text. The build numbers their figures and equations for the lessons window (`docs/notes/tier_notes/numbers.json`) and builds nothing else from them.

## The plan and the files

`docs/book/src/book.md` is the plan: the book's title, its opening words, and its parts, each a `## Part I. Title` heading, a paragraph that opens it, and a list of what it holds:

```
## Part I. Describing motion

Where a body is, and how a computer can say so with a proof of how wrong it may be.

- Chapter 1. Numbers that know their own error
- Interlude A. How a computer adds
```

A document is written in a file of its own in `docs/book/src/`, named by what it is, and built into `docs/book/` under the same name:

| Document | Source | Its numbers | Its figures and applets |
|---|---|---|---|
| Chapter 3 | `03-space.md` | Figure 3.1, (3.1), Section 3.1 | `tools/book_figures/ch03.py`, `docs/book/applets/ch03.js` |
| Interlude A | `interlude-a-how-a-computer-adds.md` | Figure IA.1, (IA.1) | `inta.py`, `inta.js` |
| Appendix A | `appendix-a-the-engines-arithmetic.md` | Figure A.1, (A.1) | `appa.py`, `appa.js` |
| Epilogue | `epilogue-what-lies-beyond.md` | Figure Ep.1, (Ep.1) | `epilogue.py`, `epilogue.js` |

A file the plan does not hold stops the build. A document the plan holds and nobody has written yet is listed in the contents as in preparation, and a reference to it, `{{ref:ch:7}}`, is printed without a link. A document opens with its title, `# Universal gravitation`. Several authors can write at once: each document and its two module files are its own, and the shared files (`book.md`, the apparatus files below, `tools/book_figures/_draw.py`, `docs/book/applets/kit.js`, `docs/book/book.css`, `tools/build_book.py`) change by addition.

`docs/book/src/appendix-a-the-engines-arithmetic.md` is the sample: it uses every device below, citations, a written note, a block "In the simulation" and the four marks of the apparatus among them.

## Writing a document

A document is written in Markdown: headings, paragraphs, lists, pipe tables, italics (`*term*`, for a title, a symbol, or a term at its definition), `` `code` ``, links, notes (`[^1]` and `[^1]: text`). Bold is refused: the style sheet allows no emphasis markers and no bolded run-in labels. `tools/book_markdown.py` renders it, standard library only. The book adds the following.

### Sections

Each `## Title` is numbered, Section 3.1, 3.2, …, in the contents and the sidebar; `## Problems`, `## Further reading`, `## Notes`, `## Sources`, `## Summary`, and any heading ending in `{-}`, are not. `## Title {#sec:LABEL}` labels a section for `{{ref:sec:LABEL}}`. A `###` heading is listed in the sidebar, unnumbered.

### Display equations

An equation set apart, a paragraph of one line, is a display equation, numbered (3.1), (3.2), … in the order they appear. Write it in Unicode; `tools/book_math.py` lays it out as MathML. End it with `{#eq:LABEL}` to refer to it, and with the punctuation its sentence needs:

```
x(t) = x₀ + v₀t + ½at².  {#eq:position}
```

- A fraction written tight, `dx/dt` or `(u + v)/(1 + uv/c²)`, takes the symbols touching the stroke; written loose, `v² sin 2θ / g`, it takes everything back to the last `+`, `−` or `=` and on to the next. Parentheses round a whole numerator or denominator are dropped.
- Scripts in Unicode (`x₀`, `t²`, `rⁿ⁻¹`) or written `x_n`, `x_{n+1}`, `2^{k+1}`; `Σ_{k=0}^{n−1}` and `lim_{Δt→0}` set their limits below and above.
- `√(…)`, `½`, `|x|`, primes `x′`; `sin`, `cos`, `lim` and the other names in `FUNCTIONS` upright; a number, a space and a unit (`9.8 m/s²`) sets the unit upright; a space between two symbols (`a k dt`) is kept as a thin space; two spaces set two equations apart on one line. Write a mark over a letter as a letter of its own (`v_a`, `r₀`): combining accents (ā, r̃) do not lay out.
- A list item's line stays prose unless it carries a label.

### Mathematics in the text

`$|v_b| > r_b$` sets a formula in the line, laid out as a display equation is; `\$` writes a dollar sign. Keep a measured number with its unit in the prose, `$r_a$ = 8.9 × 10⁻¹⁶ m/s²`.

### Figures

A figure is a fence with a label, the directives it draws, then its caption in Markdown, which stands alone (`STYLE.md`):

```
::: figure drop
{{svg:ch02.ball_drop}}
The dropped ball, stepped every 0.1 s. Left: …
:::
```

Figures are numbered Figure 3.1, 3.2, … in order. Several directives in one figure sit side by side. A figure with an applet is marked Interactive. A drawing or an applet outside a figure is refused: every figure has a caption. The list of figures, `docs/book/figures.html`, gives each one's first sentence.

### Worked examples

`::: example LABEL Title` … `:::`, numbered Example 3.1, set in a box; its parts, the strategy, the solution and what it signifies, are paragraphs in that order, each opening with a sentence that says what it does, without a label.

### Problems

`::: problem LABEL KIND` … `:::`, numbered Problem 3.1, KIND one of `conceptual`, `derivation`, `estimate`, `computational`. A line `::: shows` inside it opens what a correct answer must show, which the reader opens on a click:

```
::: problem odd-numbers derivation
Show that the distances fallen in successive seconds stand as 1 : 3 : 5 : 7.
::: shows
The distance in the n-th second, ½ g (n² − (n − 1)²) = ½ g (2n − 1), and its ratio to the first.
:::
```

### Proofs and long workings

`::: proof TITLE` … `:::` sets a proof or a long working closed, TITLE its summary (the claim, or the computation it holds); the reader opens it on a click, and it opens for print. Its body is Markdown like any block's.

### Margin notes

`::: margin` … `:::` sets a short note in the margin beside the paragraph that follows it on a wide screen, and in the column on a narrow one or in print. Fences do not nest.

### In the simulation

`::: sim` … `:::` sets, beside the passage it follows, how the simulation implements that passage: the module and function, the assumption ids it enforces, the preset that shows it and the numbers a run gives. It renders as `<details class="sim"><summary>In the simulation</summary>…</details>`, closed, a quiet band under the paragraph; a reader who never opens one reads a complete physics book. The main text never names the project (`docs/book/STYLE.md`, Voice); what the project did goes here. This is the one form of the block: the notes of 2026-10-07 write it `{{sim:...}}`, and the fence is how the build reads it.

```
The product of two doubles is rounded to the nearer double, so the error of one multiplication is at most u times the product.

::: sim
`Quantity.__mul__` in `mathematics/quantity.py` rounds the radius up (A0.8); `python tools/run_preset.py CAR_FROM_REST --at 10` shows the clock at 10 ± {{eval:radius_of_the_clock}} s. {{index:range!product of}}
:::
```

The body is Markdown like any block's: paragraphs, lists, `code`, tables, `{{code:…}}` quotations, `{{session}}`, `{{eval:…}}`, `{{ref:…}}`, `[Name](preset:KEY)` and citations. Four rules the build enforces:

- Fences do not nest: a `::: sim` inside another fence, or any fence inside a `::: sim`, stops the build, naming both lines. A sim block stands between paragraphs, after the passage it serves.
- No heading inside one (the contents list the main text), and no figure, example or problem (fences do not nest, so the lists of figures and examples never see one).
- No `{{define:TERM}}` inside one: a term is defined in the main text, and the glossary's "defined in" points there. The build stops with a message naming the term; write the mark in the passage beside the block.
- `{{index:…}}`, `{{experiment:…}}` and `{{chronology:…}}` are allowed; the index pages link to the mark, and the page opens the block that holds a target on arrival (a link into a closed block would otherwise land on nothing). A preset named in a block gets its card there if no earlier block named it.

The block opens for print. A reworked document (listed in `docs/book/reworked.txt`, see `docs/book/REWORK.md`) is also held to a test: no main-text paragraph names "the engine", "the tier", "the code" or "the simulation's code".

### References

`{{ref:fig:drop}}` writes "Figure 2.5" linked to the figure, `{{ref:eq:position}}` "(2.7)", `{{ref:sec:frames}}` "Section 3.2", `{{ref:ex:LABEL}}` "Example 2.1", `{{ref:prob:LABEL}}` "Problem 2.4"; `{{ref:eq:3/path}}` names one in Chapter 3, `{{ref:fig:IA/sum}}` one in Interlude A, `{{ref:eq:A/rounding}}` one in Appendix A. `{{ref:ch:3}}` writes "Chapter 3", `{{ref:ch:IA}}` "Interlude A", `{{ref:part:II}}` "Part II", each linked. A label used twice, or a reference to no label, stops the build.

### Presets

`[Ball dropped from 20 m](preset:BALL_DROP)` links the preset. The first block that names a preset gets its card, with the sandbox's command, `python -m viz --preset BALL_DROP`: beside the paragraph on a wide screen, after it on a narrow one. A key that names no preset stops the build.

### Assumption ids

An id written in the text, A0.16, carries its statement as a tooltip; the lessons hold the tables.

### The guide's directives

`{{code:FILE:NAME}}` on a line of its own quotes the engine's code by name, with its line numbers; `{{session}}` … `{{/session}}` runs lines of Python (each after `>>> `) as the page is built and prints what the interpreter prints; `{{eval:EXPR}}` and `{{repr:EXPR}}` put a value into the text, and an error there stops the build; `{{refusal:EXPR}}` puts into the text the error EXPR raises, where the page means to show a refusal, and stops the build when EXPR raises none; `{{assumption:ID}}` an assumption's statement. They are `tools/build_guide.py`'s own, imported from it, with one namespace per document.


### Notes and citations

A citation is written `[@key, locus]`, the key a work of `docs/book/references.json`, the locus the place cited (`§4.2.2`, `236`, `chap. 2`, `1, 9, 15`); several are joined by `;`, and words before the key are kept (`[see @knuth1997, 236]`). Write it where the source applies, before the punctuation: `in 1965 [@moller1965].` The build moves the mark after the punctuation (CMOS 14.26) and sets the note at the foot of the page in Chicago's shortened form, Møller, "Quasi Double-Precision.", linked to the work's entry in the bibliography, `bibliography.html`. A note the author writes, `[^label]` with `[^label]: words` anywhere in the document, is numbered in one series with the citations. A citation inside a written note is set in parentheses where it stands, and a citation in `## Further reading` is set in the line as the full note. A key that names no work, a mark with no note or a note with no mark stops the build.

### The apparatus: marks for the glossary, the chronology and the indexes

Four marks, each in the line where its matter is treated, tie a document to the pages at the end of the book:

| Mark | Writes | Gathered into |
|---|---|---|
| `{{define:TERM}}`, `{{define:TERM\|words}}` | the term (or the words) as a definition, its glossary entry as a tooltip | the glossary's "defined in" and the general index, the section set in italics |
| `{{index:TERM}}`, `{{index:TERM!SUB}}` | nothing visible | the general index, under the term or its subentry; a glossary term's "used in" |
| `{{experiment:ID}}` | nothing visible | the index of experiments and data sets, and the general index under its name |
| `{{chronology:ID}}` | nothing visible | the chronology's "in the book" |

A mark points to the section it stands in (1.3, IA.2, or the document's own number before its first section). A term to define must be in `glossary.json`, an id in `experiments.json` or `chronology.json`; a mark that names nothing stops the build. Place a mark after the word it marks, before the punctuation.

## The apparatus files

Each is a JSON array in `docs/book/`, checked against its schema in `docs/book/schemas/` by `tools/book_apparatus.py`, its entries in order of their key (folded case aside) so that authors adding entries at once merge cleanly. The schemas say every field; in brief:

- `references.json` (`references.schema.json`): the works cited, as CSL-JSON items, the form Zotero exports and Pandoc reads: `id` (family name and year, `knuth1997`), `type` (book, article-journal, article-magazine, chapter, paper-conference, report, standard, thesis, manuscript, speech, webpage, dataset), `author`, `title`, `title-short` (four words or fewer, needed for a longer title), `container-title`, `volume`, `issue`, `page`, `edition`, `publisher`, `publisher-place`, `issued` (`{"date-parts": [[1971]]}`), `DOI` or `URL`, `note`. Titles in headline style, as Chicago prints them.
- `glossary.json` (`glossary.schema.json`): `term` (the book's term, the controlled vocabulary of `docs/guides/project-style.md`), `definition` (a sentence or two of the book's Markdown, citations allowed), and as they apply `symbol` (Unicode), `unit` (SI, or 1), `engine` (the engine's name), `see` (related terms of the file).
- `chronology.json` (`chronology.schema.json`): `id`, `date` (`{"year": 1798}`, with `month`, `day`, `circa`; a negative year counts BCE as ISO 8601 does; a range `{"from": {...}, "to": {...}}` for a date the sources do not fix, with the positions in `note`), `event` (one sentence, present tense), `people`, `source` (a citation's text, `@dekker1971, 224`), `note`.
- `experiments.json` (`experiments.schema.json`): `id`, `name` (as the index files it), `kind` (experiment, observation, data set), `date`, `who`, `measured` (one sentence), `result` (with its standard uncertainty and unit), `source`, `data` (where the repository holds its numbers: a section of `docs/guides/data.md` or the engine's name).

The build makes from them `chronology.html`, `glossary.html`, `bibliography.html`, `experiments.html` (the index of experiments and data sets) and `general-index.html`, listed with `figures.html` as the apparatus in the contents and the sidebar.

## Figures: `tools/book_figures/chNN.py`

`{{svg:ch03.NAME}}` calls `NAME()` in `tools/book_figures/ch03.py`, which returns one `<svg>` element as text (`inta.py` for Interlude A, `appa.py` for Appendix A). `{{svg:guide.NAME}}` uses one of the guide's drawings, `tools/guide_figures.py`, and `{{svg:tier0.NAME}}` one of a lesson's, `tools/book_figures/tier0.py`, or a chapter's module can import it.

- Every number drawn is the engine's, worked out as the book is built: the calculator (`closed_form`), a particle stepped, a preset's scene run (`simulation.presets.load`), each with its range. The figure places the numbers; it computes no physics. A caption quotes the numbers the figure draws.
- Marks come from `tools/book_figures/_draw.py`: `Frame` (data to pixels, linear or logarithmic, with axes), `line`, `band` (a range over time), `bar` (an error bar), `dots`, `shade`, `label`, `legend`, `pointer` (an arrow), `clipped` (marks cut to a frame), `svg` (the element itself). Colours by name: `"range"` blue for a range the engine computed, `"truth"` pink for the exact value or the calculator, `SERIES` for several bodies.
- Ids are unique on a page. A `clipped` frame takes a name; begin it with the figure's own (`"drop-zoom"`).
- Fast. The whole book builds in seconds; a figure that runs a preset runs it once, at the coarsest step its numbers allow, and says the step in its caption.

## Applets: `docs/book/applets/chNN.js`

`{{applet:ch03.NAME}}` places an empty panel in a figure. `docs/book/applets/ch03.js` defines it:

```js
const kit = globalThis.BookApplets;
kit.define("ch03.launcher", (root) => {
  const angle = kit.slider(root, { name: "theta", label: "angle θ =", values: ["30", "45"] });
  // build the controls and drawings in root; every number from kit.Q and the ports
});
```

- The arithmetic is the engine's, ported. `kit.Q` is `docs/lab/guide/quantity.js`, the port of Tier 0's arithmetic (`Quantity`, `decimal`, `quoted`, `Particle1D`, `positionAt`, `realRoots`, `agrees`, …), which `tests/test_guide.py` holds to the engine bit for bit. Later tiers' arithmetic is ported in `docs/book/port/tierN.js` (`globalThis.PhysicsTier1`: vectors, the vector calculator, sines with ranges; `PhysicsTier7`: the impulse at a contact point) and checked the same way: `tests/book_port_harness.js` runs the ports under Deno and `tests/test_book.py` compares every value and radius with the engine's. An applet shows a number with its range (`kit.range(q)`).
- The kit (`docs/book/applets/kit.js`): controls (`slider`, `check`, `choice`, `button`, `controls`), each with an id made from the panel's; `readout`, `verdict`, `refusal`; charts (`chart`, `path`, `band`, `dot`, `label`, `legend`), redrawn on resize with `onResize`; `animate` for a play button.
- A page loads the port, the kit, and the applet files of the modules it places applets from. A lesson's applets, `tier0.js` and `tier1.js`, can be placed in a chapter by their names, `{{applet:tier0.euler_dt}}`.

## The look

Dark text on white, a column held near 70 characters, figures a little wider, margin notes and preset cards in the margin on a wide screen, a sidebar with the document's sections and the whole book. Each page prints: the sidebar and the controls are left out, figures, equations, examples and problems are kept whole, and each part of the contents starts a page. After any change: `python tools/build_book.py`, `python tools/style.py scan` (0 hits), and `tests/test_book.py`.
