# The book

*Physics From Scratch* is the engine's lessons as a book: each tier's notes, `docs/tier_notes/tierN.md`, are a chapter, `docs/book/chapterN.html`, with numbered equations laid out as MathML, figures drawn from the engine's own numbers, applets that run the engine's arithmetic in the browser, and a card for every preset the chapter names. Open `docs/book/index.html` in a browser; everything it needs is a local file.

```sh
python tools/build_book.py           # build every chapter, the index and docs/book/numbers.json
python tools/build_book.py --check   # exit 1 if a page on disk is stale
python tools/screenshot.py book chapter0    # look at a chapter (set CHROME to the browser)
```

The notes are the single source. The same file is the chapter, the lesson in the lessons window (`python -m viz.lessons`, which shows each figure's number and caption and points to the book), and the text the notes' tests read. Edit the notes, then rebuild the book; `tests/test_book.py` fails while the book on disk differs from a fresh build.

## Writing a chapter

A chapter is written in the Markdown the notes already use: headings, paragraphs, lists, pipe tables, `**bold**`, `*italic*`, `` `code` ``, links, footnotes (`[^1]` and `[^1]: text`). `tools/book_markdown.py` renders it, standard library only. The book adds the following.

**Sections.** `## 1. Title` is section N.1 of chapter N and is numbered in the contents. `## Reference` opens the reference part, and each `###` under it is listed in the contents and the index.

**Display equations.** An equation set apart, a paragraph of one line, is a display equation, numbered (N.1), (N.2), … in the order they appear. Write it in Unicode, as the notes write mathematics; `tools/book_math.py` lays it out as MathML:

```
x(t) = x₀ + v₀t + ½at².  {#eq:position}
```

- End the line with `{#eq:NAME}` to refer to it, and to make a line display that would otherwise read as prose (`½ a dt²  {#eq:truncation}` has no relation in it).
- A fraction written tight, `dx/dt` or `(u + v)/(1 + uv/c²)`, takes the symbols touching the stroke; written loose, `v² sin 2θ / g`, it takes everything back to the last `+`, `−` or `=` and on to the next. Parentheses round a whole numerator or denominator are dropped.
- Scripts in Unicode (`x₀`, `t²`, `rⁿ⁻¹`) or written `x_n`, `x_{n+1}`, `2^{k+1}`; `Σ_{k=0}^{n−1}` and `lim_{Δt→0}` set their limits below and above.
- `√(…)`, `½`, `|x|`, primes `x′`; `sin`, `cos`, `lim` and the other names in `FUNCTIONS` upright; a number, a space and a unit (`9.8 m/s²`) sets the unit upright; a space between two symbols (`a k dt`) is kept as a thin space; two spaces set two equations apart on one line.
- A list item's line stays prose unless it carries a label.

**Figures.** A figure is a fence with a label, the directives it draws, then its caption in Markdown:

```
::: figure drop
{{svg:tier0.ball_drop_euler}}
The dropped ball, stepped every 0.1 s. Left: …
:::
```

Figures are numbered Figure N.1, N.2, … in order. Several directives in one figure sit side by side. A figure with an applet is marked *Interactive*. A drawing or an applet outside a figure is refused: every figure has a caption.

**References.** `{{ref:eq:position}}` writes "(0.7)" linked to the equation, `{{ref:fig:drop}}` "Figure 0.5"; `{{ref:fig:1/projectile}}` names one in Chapter 1. A label used twice, or a reference to no label, stops the build.

**Presets.** `[Ball dropped from 20 m](preset:BALL_DROP)` links the preset. The first block that names a preset gets its card, with the sandbox's command, `python -m viz --preset BALL_DROP`: beside the paragraph on a wide screen, after it on a narrow one. A key that names no preset stops the build.

**Assumption ids.** An id written in the text, A0.16, links to its row in the assumptions table of the chapter whose table lists it.

**The guide's directives.** `{{code:FILE:NAME}}` on a line of its own quotes the engine's code by name, with its line numbers; `{{session}}` … `{{/session}}` runs lines of Python (each after `>>> `) as the chapter is built and prints what the interpreter prints; `{{eval:EXPR}}` and `{{repr:EXPR}}` put a value into the text; `{{assumption:ID}}` an assumption's statement. They are `tools/build_guide.py`'s own, imported from it, with one namespace per chapter.

## Figures: `tools/book_figures/tierN.py`

`{{svg:tierN.NAME}}` calls `NAME()` in `tools/book_figures/tierN.py`, which returns one `<svg>` element as text. `{{svg:guide.NAME}}` uses one of the guide's drawings, `tools/guide_figures.py`.

- **Every number drawn is the engine's**, worked out as the chapter is built: the calculator (`closed_form`), a particle stepped, a preset's scene run (`simulation.presets.load`), each with its range. The figure places the numbers; it computes no physics. A caption quotes the numbers the figure draws.
- **Marks** come from `tools/book_figures/_draw.py`: `Frame` (data to pixels, linear or logarithmic, with axes), `line`, `band` (a range over time), `bar` (an error bar), `dots`, `shade`, `label`, `legend`, `clipped` (marks cut to a frame), `svg` (the element itself). Colours by name: `"range"` blue for a range the engine computed, `"truth"` pink for the exact value or the calculator, `SERIES` for several bodies.
- **Ids are unique on a page.** A `clipped` frame takes a name; begin it with the figure's own (`"drop-zoom"`).
- **Fast.** The whole book builds in seconds; a figure that runs a preset runs it once.

## Applets: `docs/book/applets/tierN.js`

`{{applet:tierN.NAME}}` places an empty panel in a figure. `docs/book/applets/tierN.js` defines it:

```js
const kit = globalThis.BookApplets;
kit.define("tier0.euler_dt", (root) => {
  const step = kit.slider(root, { name: "dt", label: "step size dt =", values: ["0.1", "0.01"] });
  // build the controls and drawings in root; every number from kit.Q, the port
});
```

- **The arithmetic is the engine's, ported.** `kit.Q` is `docs/guide/quantity.js`, the port of Tier 0's arithmetic (`Quantity`, `decimal`, `Particle1D`, `positionAt`, `realRoots`, `agrees`, …), which `tests/test_guide.py` holds to the engine bit for bit. A later tier's arithmetic is ported in `docs/book/port/tierN.js` and checked the same way: `tests/book_port_harness.js` runs the port under Deno and `tests/test_book.py` compares every value and radius with the engine's. An applet shows a number with its range (`kit.range(q)`).
- **The kit** (`docs/book/applets/kit.js`): controls (`slider`, `check`, `choice`, `button`, `controls`), each with an id made from the panel's; `readout`, `verdict`, `refusal`; charts (`chart`, `path`, `band`, `dot`, `label`, `legend`), redrawn on resize with `onResize`; `animate` for a play button.
- A chapter's page loads the port, the kit, and the applet files of the tiers it places applets from.

## Working on several chapters at once

Each tier's figures and applets are files of its own, `tools/book_figures/tierN.py` and `docs/book/applets/tierN.js`, so chapters can be written side by side. The shared files, `_draw.py`, `kit.js`, `book.css`, `build_book.py`, change by addition. After any change: `python tools/build_book.py`, `python tools/style.py scan` (0 hits), and `tests/test_book.py`.
