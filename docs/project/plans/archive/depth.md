# Depth: what "finished" means for each kind of work

Written 2026-11-29 with the plan the owner approved that day (owner note 146). The owner's recurring judgement was
that the work came out thin: presets that carry a proof's number and no world, lessons that point at a preset, figures
missing, a sandbox that lags. The cause was that "rich" was never defined, so every builder met the checks it was given
and stopped. This file defines depth for each kind of artifact, as criteria a reviewer can check. A stop of the march
is finished when every artifact in it meets its row. The golden slice (Stop 1, milestone M1) builds one of each to
these criteria, and the owner signs off on the result as the bar before the rest is built.

## A topic's worlds

Each topic of a tier is a family of presets, and each member is a world first, with the proof's minimal model inside
it as a check (owner item 69):

1. the base case, the law at work in its plainest setting;
2. the historical apparatus (next section);
3. a sweep across the parameter that matters, with the law's prediction drawn over the run's points;
4. the coupled effect the next tier adds, shown where the present model fails;
5. the breakdown: where the model's assumption stops holding, with the refusal or the disagreement shown;
6. the alternate universe: the assumption bent by a Scene switch on its id, run, and explained, so the reader sees why
   our universe's law is what it is.

Every cause in the world (a mass, a charge, a field's strength, a law, the norm) is a sandbox control, and every
member opens from its program in `worlds/`. A member that cannot be built in the tier is named in its explainer with the tier
that can build it.

## A topic's perspectives (owner note 149)

Every system is shown in each formulation the book has reached by its stop, side by side and shown to agree within the
ranges: the Newtonian (forces, the free-body diagram, the equation of motion). From Tier 10 the Lagrangian (the
generalised coordinates, the action, the Euler–Lagrange equations derived from it) and the Hamiltonian (momenta,
Hamilton's equations, the phase-space portrait and its flow, Poisson brackets, the conserved quantities from Noether's
theorem), with Hamilton–Jacobi where the stop reaches it. The state-space view throughout (the state vector, its
trajectory, the x–t graph against the path, the energy surface). And further on the formulations that grow from these:
the field Lagrangian density, the covariant form, the Schrödinger, Heisenberg and path-integral pictures. Where a
formulation reached earlier is the limit of a later one (Newton from Lagrange, Lagrange from the action, classical from
quantum), the limit is derived and run. A preset family of a mechanical topic opens in each of its formulations from the
sandbox, and the lab page and the chapter show the equivalence on the same run.

## A historical experiment

- The apparatus as built, drawn and simulated: the parts the experimenter used, at the sizes recorded.
- The numbers as recorded, from the primary paper read in full in the original or an accurate reproduction (owner notes
  144 and 148), its reading kept in `docs/lab/experiments/<KEY>.md` (what it measured, the apparatus, the key numbers
  with their pages and tables, the uncertainty as the author states it). Only a paper that cannot be reached is listed
  for the owner, with the reason, in `docs/project/sources/TO_READ.md`.
- The reduction the experimenter made, shown in its own form and then in the modern one.
- The run set beside the record in standard uncertainties, under a stated model of how each σ is formed. A correction
  fitted to the same data counts as no test (the Chapter 1 review).
- The story as it unfolded: the question of the time, what was tried, what was found, what it settled and what it
  left open, told in the explainer, the lab page and the book's chapter.

## An explainer

The run narrated stage by stage: at each moment that matters (an event, a turning point, a crossing), what the screen
shows, with the numbers read from the run at that moment and their ranges. What to look at and why. What to try, each
"try" a change the reader can make and its predicted outcome. The template's sections in order
(`docs/guides/project-style.md`, "The explainers"); no literal 9.8. The 2D/3D switch's meaning for the preset said.

## A lab page

One page per tier, built by `tools/build_lab.py` from the runs: every preset of the tier in its family, its narrative,
its figures and the interactive pieces, with no figure typed by hand. The tier's lesson prose belongs to the book. The
tier notes keep the engineering record.

## A book chapter

- The voice of `docs/book/STYLE.md` (after Griffiths): intuition first, every step with its reason, numbered worked
  examples each with its figure, "you" where the reader acts or is about to misjudge, footnotes for asides.
- Every concept introduced before it is used and derived from what came before. Every piece of mathematics proved where
  it is needed. Nothing assumed beyond the chapters before it and school arithmetic.
- The history in its own form, then mapped to the modern; physics taught in its historical development inside the
  book's conceptual divisions (owner note 144).
- A figure for every object, worked example and equation about space, time or a quantity.
- Graded problems, every numerical answer computed at build time.
- Every source read in full by locator; the dossier and the map current.
- Passes the Opus review, then the owner's read.

## A figure

Drawn by a function from computed numbers. Labels placed by the geometry (leader lines, offsets from the data) and
checked by the overlap test. Legible at desktop and at phone width. Every mark named in the caption. Matching the text
that cites it.

## A program

Written as a person would write it: the causes the author set (`polar(20 m/s, 45 degrees)`, `planet earth`), and the
values the Scene derived from them left to the run. Ranges written with `+-` no narrower than the run's. It compiles,
opens in the sandbox, and round-trips to the same scene and the same readings.

## A module

Uses the project's own mathematics (`mathematics/`'s functions and types; a bare `math` call only inside a bound the
project proves, with the proof named). A docstring of about six lines saying what it gives, takes and enforces, its
proof moved whole to the tier's notes with a pointer. Its package README current.

## The sandbox, per family

Under 16.7 ms a frame while playing (the frame budget, then the fast paths); a smooth camera. Every reading shown with
its range. Every control explained where it sits. Vectors toggled, vector and component views side by side where the
tier has vectors. The first minute in which a new reader loads a world and understands it. The finish never costs a
range: anything drawn between steps is drawing, and no figure comes from it (owner note 140).

## The reviewer's checklist

A stop's review (`docs/project/stop.md`, step 13) answers each line with yes, or no and what is missing. A no on any
line fails the stop and its notes name the artifact and the criterion.

1. Every topic of the stop's tiers has its six family members, or a named reason for each one absent, and is shown
   in every formulation the book has reached, with their agreement within the ranges.
2. Every experiment of `docs/lab/experiments.md` for these tiers is built from its primary paper, read in full, with its
   σ model stated. The unreachable ones are on the owner's list.
3. Every explainer narrates its run stage by stage with numbers read from the run.
4. The lab page builds from the runs with nothing typed by hand, and lists no lack the stop could have filled.
5. Every chapter meets "A book chapter" above; every figure meets "A figure", checked by eye at both widths.
6. Every preset of the stop is written whole in the language, as a person would write it, and opens in the sandbox.
7. No bare `math` call outside a proven bound remains in the stop's modules. Every new mathematical object is in
   `docs/project/mathematics_map.md` with its module and proof.
8. The stop's families play under the frame budget with every reading and its range; the first minute teaches.
9. The stop's backlog items and failing tests are closed at their causes.
10. `tools/compare_runs.py` shows every reading's range held or tightened; the style scan reports 0 hits.
