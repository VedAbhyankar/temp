# Figures

A figure shows one idea. Its caption says what to look at and what the figure shows, and every
mark on it is named, on the page or in the caption's key. Each figure is drawn from a run of a
preset in the sandbox, by a script in a directory of its own, and written as SVG with its
caption as an HTML page beside it.

Owner's notes 2026-10-09, items 32, 37 and 54 give the rule: the figure of Newton's mountain,
as the owner drew it, is the example of what a figure must not be (overlapping labels, an arrow
pair with no clear origin, an exaggeration stated only in a footnote).

## Layout

| Path | What it holds |
|---|---|
| `figures/lib/` | The library: the shapes and conventions below. Standard library only. |
| `figures/newtons_mountain/` | Newton's mountain, from the preset `NEWTONS_MOUNTAIN` (Tier 5). |
| `figures/forces_add/` | Forces add as vectors, from the preset `FORCES_ADD` (Tier 2). |
| `figures/<name>/make.py` | One figure's script: `build()` returns the canvas and its caption; `main()` writes the files. |
| `figures/<name>/<name>.svg`, `.html` | The output: the drawing, and the figure with its caption. |
| `tests/test_figures.py` | The shapes, the refusals and the two figures' checks. |

To make a figure, create `figures/<name>/` with an empty `__init__.py` and a `make.py`. Run it with
`python3 -m figures.<name>.make` from the repository root. The script reads every number through
`figures.lib.runs` (`start_snapshot`, `snapshots`, `body`, `field`), which calls
`simulation.readings`. A preset's constant may be read from its module, as the mountain's radius is.
The script does no physics: an angle or a drawn length is geometry on the readings.

## Conventions

Arrows and vectors
- Every arrow starts at an origin dot, the point it acts at. `marks.arrow` always draws it.
- Every arrow carries a label. An arrow without a label is refused.
- A point that several arrows act at is named once with `marks.origin_name`, called after the
  arrows are drawn, so the name is placed clear of every arrow.
- `marks.vector` draws a reading's vector with its length in page pixels: the value times a stated
  scale, and the scale appears in the figure as a scale bar.
- A vector's colour is its magnitude, from `style.Magnitudes` (a linear or a logarithmic map onto
  the magnitude ramp). `marks.colour_bar` gives the legend, with its ticks in the magnitude's unit.

Exaggeration
- A quantity drawn larger than its true size gets `marks.exaggeration`: a red ring on the drawn
  point and a note giving the factor and the true value. The factor is stated on the figure, beside
  the mark it explains.

Scale and measure
- `marks.scale_bar` gives a bar of a stated length in the figure's own units, labelled with it.
- `marks.dimension_line` marks a length with extension lines, arrowheads and its label.
- `marks.angle_arc` marks an angle at its vertex, from one direction to another, with its label.
- `marks.axes` draws the axes of a `Frame` with ticks and titles in the quantity's unit.
- `geometry.Frame` maps scene coordinates (metres, up positive) to the page, to one scale on both
  axes unless `equal=False`.

Guides and bodies
- `marks.reference_line` is a dashed guide, named on the page or in the key.
- `bodies` draws a point, a disc, a rectangle, a hemisphere, a spring, a rope and the ground. Each
  takes a name, and is named on the page beside it or in the key.

Labels
- `Canvas.label` tries places around its anchor, nearest first, and takes the first where the text
  overlaps no text and no mark, crosses no line, and stays on the page. A label moved from its
  anchor gets a leader line, which must cross no text, mark or line.
- `Canvas.overlaps` lists every label that overlaps another label, or that a mark or a line crosses.
  `Canvas.write` refuses a figure with any. The placer checks only what was drawn before a label, so
  the guard covers what is drawn after it.
- Text widths are estimates: a monospace glyph advances `style.CHAR_WIDTH` times the font size.

Captions
- `Caption(idea, look_at, shows, source, key)`: the idea is a short phrase; `look_at` is a sentence
  beginning "Look at"; `shows` gives what the figure shows with its numbers; `source` names the run,
  the readings and their ranges; `key` names each mark that the page does not label.
- `Canvas.write` refuses a figure whose caption is incomplete or whose mark is named nowhere.
- The SVG carries its caption in `<title>` and `<desc>`; the HTML page carries it in a `figcaption`.

Style
- Dark text on white. Colours and sizes come from `figures/lib/style.py`, and only from there.
- Labels and captions follow `docs/guides/project-style.md`.

Sound and motion
- `sound.write_wav` writes samples as 16-bit mono WAV, scaled to the largest value; the figure's
  text states the amplitude.
- `motion.moving_dot` animates a dot along sampled page points in SVG; `motion.frames` writes a
  frame sequence, one caption for all frames.

## Checks

`tests/test_figures.py` checks that each shape renders valid SVG, that the refusals hold, that each
figure's labels lie on the page and overlap nothing, and that each stored SVG is what its script
writes now. If a stored SVG is out of date, run the script again.
`tests/test_architecture.py` checks that the figures import only the standard library, the
simulation and themselves, and reach no module of the engine or the sandbox.

The checks read the placed boxes. They do not look at the rendered page, so a figure is also to be
read on screen before it is published.
