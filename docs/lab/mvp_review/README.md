# The milestone review (owner note 169)

The milestone: Tiers 0 and 1 on the scene language (94 presets, each built from its program in `worlds/tier0/` and
`worlds/tier1/`), the sandbox, the lesson pages and walkthroughs of both tiers, the book's front matter, Chapters 1 to
3 and Interlude A, and four films. Six reviewers went item by item, each with a ledger here; a final pass (2026-12-04)
reconciled the ledgers against the later commits, swept every preset, looked at sixteen presets, the films, the lesson
pages and the book's first screens, and fixed what it found.

## The ledgers

| Ledger | What it covers | Items |
|---|---|---|
| [tier0.md](tier0.md) | the 42 presets of Tier 0, and the shared code they exposed | 63 rows |
| [tier1a.md](tier1a.md) | the first 26 presets of Tier 1, and the shared code | 25 rows and 20 shared |
| [tier1b.md](tier1b.md) | the other 26 presets of Tier 1 | 26 rows |
| [lessons_guides.md](lessons_guides.md) | the language tutorial, the lab pages, tier notes, walkthroughs, guide pages | 67 rows |
| [book_ch1_ch2.md](book_ch1_ch2.md) | Chapters 1 and 2, item by item (sections, equations, figures, simulation blocks) | 127 rows |
| [book_ch3_interA_front.md](book_ch3_interA_front.md) | the front matter, Chapter 3 and Interlude A | 78 rows |

Most rows end "fixed": the reviewers fixed what they found in the item's own files or in the shared code. The sweep of
all 94 presets is [../sandbox_sweep.md](../sandbox_sweep.md): every preset opens and plays, none leaves the view, 92
have no fault; TWO_CARS_THAT_MAY_HAVE_MET reports its refusal, which is its subject, and GALILEOS_FOLIO_116V_FLIGHTS
has two slow frames of 25.

## The final pass

- A refusal met in one preset outlived it: the next preset's stop showed it in red on the status bar. Loading a scene
  now clears it (`viz/app.py`).
- `tools/sandbox_sweep.py --part I/N` skipped the first preset (BALL_DROP); I now counts from 1.
- Stop sentences, which the Guide highlights at the stop, now stand alone: LAUNCH_45 says the run stops at the step
  past the ground and gives the calculator's landing (2.880 s, 40.73 m, 14.14 m/s); PATRIOT_CLOCK, ZENO_SPEED_RATIOS,
  CLOCK_THAT_ROUNDS, CLOCK_WITHOUT_A_LEAST_COUNT and GALILEOS_FOLIO_107V gained their verbs; S_BEND gained its stop at
  13.34 s.
- LAUNCH_45's description gives the calculator's figures (10.18 m at 1.440 s, 40.73 m at 2.880 s), so its film's title
  card agrees with its end card; the film was re-rendered.
- The Line view's axis and lanes stand a little below the canvas's middle instead of at its foot; the plane's title
  keeps clear of a "y (Mm)" axis title; a stop time is written in eight figures (2360590.6 s, not 2.36059e+06 s).
- Rows marked open and fixed by later commits are marked so with the commit.

## Open

- The language has no `colour` for a body: a preset's related bodies take unrelated colours (DECK_SPEED_SWEEP).
- A body's place cannot be tied to a clock register's lag (PATRIOT_CLOCK writes the gate's speed by hand); the gate's
  label shows twelve figures (−575.546264648 m).
- The Line view is still sparse: graphs of x(t) and v(t) beside the line would fill it.
- GALILEOS_FOLIO_116V_FLIGHTS does not draw the folio's measured distances on the floor, and its ten labels crowd the
  ground band.
- COMPLEMENTARY_ANGLES's film end card reads the rested balls at their noticed places, 35.29 and 35.28 m, 20.38 and
  20.37 m, for pairs that land at one place.
- TAXICAB_CIRCLE: the "r of Stone" chip lies under the velocity arrow at the stop.
- Speed: a first play pays the window's first paints (a stall); eleven prescribed paths cost about 55 ms a frame; a
  body without a mass under `planet earth` runs slowly; the checker's passes hold the sandbox's start at about 23 s.
- With A1.5 bent the readings' acceleration leaves out the coupling (no preset shows it).
- The book: `tools/book_math.py` sets |E_k| bars flush against an italic capital and spaces a leading minus as a
  binary one; Chapter 21's Boyle sentence states 7 to 8σ where the separations run to 26σ; NEWTONS_DROPS_FROM_ST_PAULS,
  linked from §1.3, is a Tier 9 preset with no program yet.
- The lab pages do not show the sandbox's views or free-body figures.
- `tests/test_viz_plane.py::test_the_lessons_open_a_tier_1_preset_in_its_view_and_offer_no_new_scene` fails with a
  FileNotFoundError in the lessons window under a patched root; not traced.
