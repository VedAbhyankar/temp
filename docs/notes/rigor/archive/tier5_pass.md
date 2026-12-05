# Tier 5: pass 1 of the window

Written 2026-10-15 by the window's pass lane (`docs/project/plans/archive/window.md`, item 100). This file holds the pass in place of
an appendix to either of Tier 5's audits: `tier5_calculus_audit.md` reads the calculus (the dual numbers, the
integrators, the stated truncations) and `tier5_lohner_audit.md` the enclosure machinery, and both number their
sprints (S1 to S15, L1s to L8s). The pass reads the rest of the tier (the physics, the data, the presets, the lessons,
the sandbox), and its sprints are numbered P1 onward so that the three lists stay apart.

## Pass 1 (2026-10-15)

The pass was made against the owner's notes of 2026-10-07 to 2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`,
`discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`. It read `physics/gravitation/` (fourteen
modules, 3979 lines), the eleven preset modules `simulation/presets/tier5*.py` (64 presets), `docs/notes/tier_notes/tier5.md`
(1322 lines), `docs/lab/walkthrough/tier5.md`, the guide pages `tier5_calculus.html`, `tier5_earth.html`,
`tier5_phase_space.html` and `tier5_world.html`, `historical_presets.md` (rows 107 to 125) and both audits, on `main`
at 4c8532e8. Checks run: `tools/run_preset.py MERCURYS_PERIHELION` (Newton's prediction 530.12″ a century against
574.095 ± 0.647″, 68.01σ, "disagrees", with no model error beside it); a script over the 64 keys (every preset has an
explainer and a link from the notes; 36 are absent from the walkthrough); counts of long literals per preset module
(31 in `tier5.py`, 50 in `tier5_newton.py`); a search of `viz/` for each Tier 5 Scene call; a search for a
model-error reading (only `simulation/transport_readings.py`, Tier 12, has one).

What the two audits did not cover and the standard asks for:

- A model error has no place to stand. `simulation.data.compare(theory, prediction, measurement)` (`data.py:160`)
  takes no model error, against `docs/guides/data.md` ("a comparison with data combines the model error and the measured σ
  in quadrature"), and the scene has no reading for model errors. Tier 0's Pass 1, sprints P15 and P16, builds both;
  every model-error sprint below waits for them.
- Newton's law (A5.3) and instant action (A5.1) are truncated theories: their first omitted terms, of relative size
  G M/(r c²) and v²/c², are carried by no run, and Mercury's 68σ stands with no model error beside it (item 72).
- Measured constants in engine code: `units.py` holds G, the G M of the Earth, the Moon and the Sun, J2, a_E and the
  sidereal rates as Quantities with three-σ radii; `EARTH_RADIUS = 6371008.8` and `MOON_RADIUS = 1737400.0` carry no
  source and no uncertainty; the sidereal rates' radii (1e-11, 1e-10 rad/s) name no derivation. Rule 3 asks for
  dataset records (item 95, Tier 11a (1), gives the engine-side record module in Tier 0).
- Literals in presets: `tier5.py` gives the Earth as `mass=decimal("5.972e24")` and `radius=decimal("6371000")` (lines
  78 to 227, at least six times), the Sun as 1.989e30 kg and 695 700 000 m, Mercury as 3.301e23 kg at 4.6e10 m, with
  no source; A5.43 says a pull is given by its G M where G M is what is measured, and the mass literal carries G's
  2.2e-5 relative σ unstated.
- The degree-2 field (A5.46) names its left-out terms (J3 = −2.53e-6, J4 = −1.62e-6, `assumptions.py:634-636`) and no
  run carries them as model error.
- The equilibrium tide (A5.42) is a model whose error is no truncation; no run carries its sourced estimate.
- Newton's mountain: the upward pull is "a bounded double integral by midpoint sums (agreeing to 2 parts in 10⁵ at
  200 and 400 points a side)" (`tier5.md:730`), an agreement with no bound; the owner's item 28 asks for the
  quadrature error bounded and the granularity's effect bounded. Maskelyne's 1′ 18″ stands "undecided, no
  uncertainty printed".
- Discrete passages unnamed: the drag's heat as Σ b v·v dt standing for ∫ b v·v dt (`tier5.md:895`) has no stated
  bound; the mountain's cubes (above).
- Capture (owner notes 2026-10-08, item 3): tidal circularization with its time scale is "left for later"
  (`tier5.md:897-899`), and no historical capture (2020 CD3, Triton) has a preset.
- Refusals: the sweep lists an "ids on every refusal" sprint for Tiers 1, 2 to 4, 6, 7, 8 and 9 and none for Tier 5
  (`rigor_sweep.md`, section 4); Tier 5's refusals have no kind and no classification (C14).
- The lesson: `tier5.md` opens on Tier 3's and Tier 4's failures and then runs Scope, The mathematics (600 lines) and
  The physics before its runs; `worlds.md` section 6 rule 3 asks for a lesson built around its runs, the run told
  stage by stage with its figures. The walkthrough covers 28 of the 64 presets.
- `set_oblateness` (A5.46) has no sandbox control (no hit in `viz/`).
- `historical_presets.md` is stale: rows 115, 116 and 120 list Schiehallion, Newton's mountain and the tides as
  missing, and `SCHIEHALLION`, `NEWTONS_MOUNTAIN` and `SPRING_AND_NEAP_TIDES` are on `main`.

### Sprint P1: Tier 5's refusals listed with their kinds, after C1 and C2

The worker lists in this file every line of `physics/gravitation/` and `simulation/*.py` that refuses citing an
A5 id, each with its kind by `creative_mode.md` section 2 and its reason in a few words, in the table form of
`tier1_vectors_audit.md` sprint 9. The checkable result: the table, and a count of the raising lines that matches
`grep`. The review checks each kind against the criterion.

### Sprints P2 and P3: the refusals through `enforce`

The worker converts P1's lines, P2 those in `physics/gravitation/`, P3 those in `simulation/`, at most eight per
commit, in the form of `rigor_sweep.md` section 4. The test: for each id, a failing input raises with
`failure.assumption_ids` holding it; `tools/rigor_audit.py`'s R4 rows for these lines close. The review reads each
call's kind.

### Sprint P4: Tier 5's classification (C14), after P3

The worker sets each A5 id's `liftable` slot with its reason (A5.2, A5.6, A5.25 and A5.32 `HELD`: they protect proven
ranges; A5.3's power and A5.13's metric already bent, liftable with the bound item 88 (4) keeps). The test: Tier 5's
C14 registry test. The review reads each reason.

### Sprint P5: Tier 5's constants into the record module (rule 3), after item 95's Tier 0 record module

The worker moves G, the G M of the Earth, the Moon and the Sun, J2 and a_E from `units.py` into records of the Tier 0
record module, each with its source (CODATA 2022 for G; IUGG and IERS Technical Note 36 for the rest, as the
comments cite), its standard uncertainty σ (the record holds σ; the three-σ range is derived where a scene uses it,
A0.40), and its convention (the zero-tide J2). `units.py` reads them back, every reader keeping its value bit for bit.
The test: each constant's σ equals the source's; `tests/test_tier5_*.py` touched by the constants pass. The review
checks each σ against the cited table.

### Sprint P6: the radii and the sidereal rates sourced (rule 3)

The worker records `EARTH_RADIUS` (6 371 008.8 m, the mean radius R1 of the Geodetic Reference System 1980, Moritz
2000, defined from its parameters) and `MOON_RADIUS` (1 737 400 m, with its source read, or "the source prints none"
stated) and derives the sidereal rates' radii from their sources' printed digits or their σ, each derivation on its
line. The test: no Tier 5 constant lacks a source field. The review checks the Moon's source.

### Sprints P7 to P10: the presets' planets from the records (A5.43, rule 3), after P5 and P6

The worker replaces each planet's literal mass and radius by its record (a body given by its G M where G M is
measured, A5.43): P7 `tier5.py` lines 1 to 240, P8 `tier5.py` lines 240 to 691, P9 `tier5_capture.py` and
`tier5_thought.py`, P10 `tier5_newton.py` (50 long literals: modern figures to the records, historical figures to
the dataset records their sources fill, each named). A figure chosen for a thought experiment stays a literal, its
line commented "chosen". The test: per module, no literal of a planet's mass, radius or orbit remains; every
preset's run gives its explainer's figures within the new ranges. The review spot-runs two presets per module.

### Sprint P11: the Newtonian model error (A5.1, A5.3; item 72), after Tier 0's P15 and P16

The worker adds `newtonian_gravity_model_error(gm, r, v, c)` to `physics/gravitation/gravity.py`: the first
post-Newtonian terms' relative size, the greater of G M/(r c²) and |v|²/c², over the run's box, carried as a
labelled model error on each pair's pull and refused only where it reaches 1, the check citing A5.3. The run prints
it: for Mercury at perihelion about 3.2e-8 and 3.9e-8. The test: `SATELLITE_VERLET` prints a model error near 6e-10;
a pair placed inside G M/c² of each other is refused. The review derives the two terms' sizes from the
Einstein–Infeld–Hoffmann equations' leading correction.

### Sprint P12: Mercury's two rows (item 72; for the coordinator under item 94)

`MERCURYS_PERIHELION` keeps Newton's row as the historical comparison (530.12″ against 574.095 ± 0.647″, 68σ) and adds
a second row in which the prediction carries its model error, the first omitted term computed by the tier that
computes it (Einstein's 42.98″ a century, from Tier 13b or 15b's run, cited) and combined in quadrature by P11's rule.
The explainer tells the 68σ as the size of the omitted term, measured. The coordinator decides whether a Newtonian
prediction may carry a term its own theory cannot compute; the sprint builds the two rows, the second labelled. The
test: the second row's verdict reads "agrees". The review checks the citation of the computed term.

### Sprint P13: the degree-2 field's model error (A5.46)

The worker adds J3 and J4 (EGM2008, Pavlis et al. 2012, with σ) to the record of P5 and makes the oblate planet's
runs carry the left-out terms' pull, |J3| (a_E/r)³ of the central pull, as the model error of the degree-2 field
(`PARKING_ORBIT_NODE_DRIFT`, `SUN_SYNCHRONOUS_ORBIT`). The test: Apollo 11's parking orbit prints 2.3e-6 of the central
pull (`assumptions.py:636`). The review checks the bound against the zonal series.

### Sprint P14: the equilibrium tide's model error (A5.42)

The worker carries the equilibrium tide's sourced estimate of its own error, the departure of the measured ranges
from it in the notes' table ("Measured ranges beside the equilibrium tide", `tier5.md:698`), with its source, as the
model error of `SPRING_AND_NEAP_TIDES` and `TIDAL_FIELD_ROUND_THE_EARTH`; the comparisons combine it with the gauges'
σ. The test: each evidence row reads its verdict with the model error shown. The review checks the estimate is taken
from a source other than the residual being judged (`docs/guides/data.md`).

### Sprint P15: Newton's mountain by a proven quadrature (item 28), after the calculus audit's 2.2

The worker computes the hemisphere's upward pull with the named `integral` operator (calculus audit, section 2.2) and
its proven bound in place of the midpoint sums' agreement, and the notes give the bound beside 0.0023688 m/s². The
test: the pull's range holds the 400-point midpoint sum and is narrower than 2 parts in 10⁵. The review checks the
bound's hypothesis (the integrand's derivatives bounded over the domain).

### Sprint P16: the mountain from cubes and from grains (item 28; discrete_to_continuous.md section 3)

A preset family `NEWTONS_MOUNTAIN_FROM_CUBES`: the hemisphere summed from cubes of 402, 268, 201 and 100 m (the book's
chapter 9 figures), each tilt beside P15's integral, the error falling as the square of the cube's size and bounded by
the midpoint rule's bound; and the granularity's bound for a mountain of rock grains, the relative fluctuation 1/√N of
the pull for N grains, registered as a passage with its criterion. The test: each cube sum's tilt lies within its
bound of the integral. The review derives the cube sum's bound.

### Sprint P17: Maskelyne's 1′ 18″ read as a computation (DATA.md, item 17)

Maskelyne's figure is a calculation printed to the second. The worker records it with the rounding of its last digit
as a stated maximum, 0.5″, σ = 0.5″/√3, and the reasoning in the record's note; `NEWTONS_MOUNTAIN`'s second evidence
row then gives a verdict. The coordinator may rule otherwise under item 94; the sprint records the reasoning. The
test: the row's verdict differs from "undecided". The review checks the record's note.

### Sprint P18: the drag's heat as a passage (item 86)

The worker states the passage in `CAPTURE_BY_DRAG`: the heat Σ b v·v dt stands for ∫ b v·v dt, the criterion the
step against the orbit's time scale, the model error bounded by the integrator's declared error on v carried through
b v·v (the worker derives the bound), carried in the ledger's reading. The test: the ledger's heat and the
mechanical energy lost agree within the carried bound at the end of the run. The review checks the derivation.

### Sprints P19 and P20: tidal circularization (owner notes 2026-10-08, item 3)

P19: the worker adds the constant-time-lag tidal force of Hut (1981, *Astron. Astrophys.* 99, 126), a force of the
place and the velocity, as a named law in `physics/gravitation/tides.py` with a new A5 id, after reading Hut's
equations from the paper. P20: a preset `TIDAL_CIRCULARIZATION`: a bound orbit with e = 0.3 whose |e| falls under the
lag, its time scale printed beside Hut's formula, and Triton's measured |e| = 0.000016 from a dataset record with
source. The test of P20: the run's e-folding time lies within its range of Hut's time scale. The review checks the
law against the paper's equations.

### Sprint P21: a historical capture, 2020 CD3 (a reading sprint with web access first)

The worker records 2020 CD3's heliocentric and geocentric elements before and after its capture from JPL Horizons
(`simulation/datasets/horizons.py`'s form, retrieved and dated) and builds `TEMPORARY_CAPTURE_2020_CD3`: the Sun, the
Earth, the Moon and the body from the record, its geocentric energy turning negative and positive again, beside
`THREE_BODY_CAPTURE`. The test: the run's geocentric energy is negative over the record's capture interval. The review
checks the retrieval note.

### Sprint P22: `set_oblateness` in the sandbox (A5.46)

The worker adds a control for `Scene.set_oblateness` (the planet's J2 on or off, and J2 bent where A5.46 allows it),
with a tooltip. The test: a `viz` test sets it and reads the planet's field back. The review loads
`PARKING_ORBIT_NODE_DRIFT` and switches J2 live.

### Sprint P23: `historical_presets.md` current for Tier 5 (a clerk)

The worker updates rows 107 to 125: `SCHIEHALLION`, `NEWTONS_MOUNTAIN` and `SPRING_AND_NEAP_TIDES` with their status
read from their explainers, and the rows the sprints above change. The checkable result: every key in the rows loads
under `tools/run_preset.py`. The review checks two rows.

### Sprint P24: the families of Tier 5 in the notes (item 69)

The worker adds to `tier5.md`, Reference, the table "Every topic and its family" (the integrators and phase space,
orbits and Kepler's laws, the predictions, the Earth's pull and the surface, the oblate Earth, the tides, capture,
force against potential), the six slots each, a preset key or "missing" with its sprint (the precession of the
equinoxes missing, for Tier 6). The checkable result: every key loads. The review checks the slots.

### Sprint P25: the lesson's order (worlds.md section 6, rule 3)

The worker moves `tier5.md`'s "Scope" and "The mathematics" after the lesson's story into the reference part (the
order of `docs/guides/project-style.md`, "The tier notes"), changing no sentence, and fixes the links the move breaks. The
checkable result: the notes build (`tools/build_book.py` or the lessons window loads the page) and the first section
after the opening is a physics section. The review diffs the move for lost text.

### Sprints P26 to P28: three sections told along their runs

The worker rewrites one section per sprint around its runs, each stage with the figure read from the run, the numbers
at that moment and what to look for (`worlds.md` section 6, rule 3): P26 "Capture into orbit" along
`FLYBY_CANNOT_CAPTURE`, `THREE_BODY_CAPTURE` and `CAPTURE_BY_DRAG`; P27 "The tides" along `TIDAL_FIELD_ROUND_THE_EARTH`
and `SPRING_AND_NEAP_TIDES`; P28 "Predictions made and tested" along `HALLEYS_COMET_RETURNS` and
`UNSEEN_PLANET_FOUND`. The checkable result: every figure in the section appears in its preset's
`tools/run_preset.py` output. The review re-runs one preset per section.

### Sprints P29 to P31: the walkthrough's missing presets

The worker adds the 36 presets absent from `docs/lab/walkthrough/tier5.md`, at the granularity of `EULER_ERROR_GROWS`: P29
the predictions and Kepler's laws (`ORBIT_IN_COMPONENTS`, and `HALLEYS_COMET_RETURNS` to `ROEMER_LIGHT_TIME`, 14), P30 Newton's world, the surface
and the oblate Earth (`GALILEOS_MOONS_1610` to `EAGLES_DESCENT_ORBIT`, 8), P31 phase space, capture and the alternate
universes (14). The checkable result: every key that `tools/run_preset.py --list` gives for tier 5 appears in the walkthrough. The review re-runs two
presets per sprint against the walkthrough's figures.

### Sprints P32 to P35: the explainers read from their runs

As Tier 0's P14, for the 64 Tier 5 presets, 16 per sprint in the order of `tools/run_preset.py --list`. The checkable
result: the list of keys, each marked checked with the count of figures read. The review re-runs three presets per
sprint.

### Sprints P36 to P38: the presets in vector notation, after Tier 1's P8

As Tier 1's P9 to P11: P36 `tier5.py`, P37 `tier5_newton.py` and `tier5_newton_2.py`, P38 the other nine modules. The
test: every preset's readings unchanged bit for bit. The review reads each changed line.

### Sprint P39: the notes' Measured rows after S10

After the calculus audit's S10 (the World's truncation proven) lands, the worker re-runs every preset named in
`tier5.md`'s "Measured and logged" and rewrites each figure from the run. The checkable result: each figure appears in
its preset's output. The review re-runs two rows.
