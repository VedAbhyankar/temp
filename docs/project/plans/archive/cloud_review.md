# Review of the cloud branches (2026-12-14)

Cloud sessions continued the work on their own branches while the local session was stopped. This file gives the
verdict on each branch, commit by commit where the commits differ. The merge is on the local branch `merge/cloud`.

Verdicts:

- KEEP: merged as it is.
- MERGE WITH FIXES: merged; the fixes are stated.
- REDO: not merged; the reason and the work for the redo are stated.

Checks on each branch: rigour (proven ranges, no fudge factors), the architecture (`tests/test_architecture.py`),
general rows and not rows for one world, re-openings with the logged message of CLAUDE.md rule 6, the docs in
ASD-STE100, and films looked at.

## cloud/ideal-parts (idealized parts, steps 4 to 9, and `theory --verify`)

| Commit | Subject | Verdict | Notes |
|---|---|---|---|
| d9aa8c993 | step 4, the spring | KEEP | General parts in `worlds/parts/ideal/`. The edge estimate and the measured error are both given. |
| 8255a6111 | step 5, the rod pendulum | KEEP | |
| d9222c796 | step 6, the box | KEEP | The estimate (0.38 m) is far above the measured error (0.00032 m). The plan states it as an order of magnitude (I7). |
| 9068bd06d | step 7, the chain | KEEP | Decisions I8 to I14. |
| 7342499c8 | step 8, the table and pulley | KEEP | |
| 2401d8666 | step 9, the movable pulley | KEEP | |
| 238d81082, ff068d541, 6f63cfceb, 70f68ff64 | decisions and measurements | KEEP | |
| b738979bb | `theory --verify` warns where the resolved run diverges | KEEP | A warning, not a refusal; the measured figure stays in the report. |

Merge: the plan's sections conflicted. The decisions I8 to I17 continue section 8, so they come before section 9.
All 14 worlds of `worlds/ideal/` build. `tests/test_language_action.py` and `tests/test_architecture.py`: 47 passed.

## cloud/program-check (the sandbox's program sweep)

| Commit | Subject | Verdict | Notes |
|---|---|---|---|
| a36d21368 | a reset makes the World from every fresh particle | KEEP | Main had a narrower fix of the same defect (A0.24) in 6e0e2c4ab. This form replaces it. |
| e22071624, c6d056439 | the speed fitted to the run | MERGE WITH FIXES | Main has the same feature (`Clock.choose_speed`, `paced_speed`). Main's copy is kept, and this copy (`fitting_speed`, `_fit_speed`) is removed. Its fix "1x until the run's length is known" is kept as `choose_speed(known=False)`. Its test now reads `paced_speed`. |
| 8f329027c | a line's track fitted to the whole preview | KEEP | Joined with main's `preview_limit`. |
| 7b0c60fe0 | a preview of a scene no longer shown is cancelled | KEEP | Joined with main's `preview_limit`. |
| 3e6da60bf | the step's box shows 1.04397e-10 | KEEP | |
| 6ba277868 | a fitted view's least span | KEEP | Main's `track_view` form is kept (the same rule). |
| 0f267858e, 650a874a5, a4a40c305, 6ae67e062, 60f8c7353 | systems, readings, sweep | KEEP | |

Tests: the touched tests pass. Six tests of `tests/test_viz_sandbox.py` fail, the same six on `origin/main`. They
are older than this merge.

## cloud/emit and lang/emit-2 (the emit stage)

Main and cloud/emit each wrote an emit stage from the same start. Main has Lohner's frame and the implicit midpoint
rule. cloud/emit has the Scene's own bodies, scheduled forces, the Rayleigh function under RK4 and the coverage.

| Commit | Subject | Verdict | Notes |
|---|---|---|---|
| cac926c5a, 11789059b | coverage of every program | KEEP | |
| 613b46729, 049a0d165 | section 9 of the plan, E1 to E6 | MERGE WITH FIXES | Main also has a section 9 (E1 to E11). This text is now section 10, with E12 to E18. A note says which decisions repeat section 9's. The references in `emit_scene.py` follow. |
| 6b52fc4a7 | the Scene's bodies | KEEP | |
| 43e22601d | planets with a radius: a guard | MERGE WITH FIXES | The `guard` operation is added to main's back ends, Python and C. |
| a61f39343 | bent power and four axes, widened by the reference's rounding (E7, now E18) | KEEP | The widening is a proven bound (Higham, lemma 3.1), not a fudge factor. |
| 465adefb0 | phases of the step | MERGE WITH FIXES | Main's back ends carry Lohner's frame. A world of more than one phase steps each phase's program on the plain box. A world of one phase keeps Lohner's frame. |
| 8cf1e2f13, d34188446, 7c4b8fbd9 | uniform field, scheduled acceleration, planet switched | KEEP | |
| 1e5f03320 | Rayleigh function under RK4 | KEEP | The RK4 momenta are compared through `observe`, and main's Jacobian is kept. |
| 37e90befe (lang/emit-2) | WIP: `emit_particles` | REDO (not needed now) | `emit_scene` does all that it does, with the guard, E18 and the phases. Only `_axis` (a watch's axis as a word) is kept. Its Jacobian for Lohner's frame is the item to redo: `emit_scene` has no Jacobian, so the Scene's bodies run on the plain box. |

Check: `tools/emit_check.py` on the four worlds of section 9 and five of cloud/emit (BRAKING_CAR,
SKATERS_PUSH_APART, PULL_SWITCHED_ON_MID_FLIGHT, EARTH_AND_MOON, DAMPED_OSCILLATOR), both back ends. 0 values are
outside the enclosures. Every watch's window holds the reference's window. DRIVEN_PENDULUM's box has no bound at 30 s,
as section 9 says. `tests/test_emit.py` and `tests/test_architecture.py`: 38 passed.

## cloud/showcase-gravity (slingshot, four axes, inverse-cube twins)

| Commit | Subject | Verdict | Notes |
|---|---|---|---|
| 246b7235e | tier10: re-opening of A10.9 | KEEP | The logged message and the tier note are present. |
| 506280e0b | tier5: re-opening of A5.3, the reach | KEEP | The logged message and the tier note are present. |
| 9941e7f99 | gravitation over particles, post-Newtonian (EIH) | KEEP, with follow-up | General rows (`gravitation on`, `reach`, the theory `post_newtonian`). Follow-up 1: with proven ranges, the Newton iteration for v stops after four steps, and v is not widened by the last correction. Follow-up 2: the model error of the 1PN truncation (the first omitted term, item 72) is not carried. |
| 8291d6036 | dataset PSR B1257+12 | KEEP | The source is cited. |
| 4912ab5a4 | `viz/film/bodies.py` | MERGE WITH FIXES | `tests/test_architecture.py` failed: a function argument was named `particle`. It is now `row`. |
| ebd58595e | the four worlds and their films | MERGE WITH FIXES | The four descriptions are still "pending: written from the run". Write them from the runs. |
| eb4a78eb9 | the hand-over log | KEEP | |

Film: SLINGSHOT_TO_LICH re-rendered to `~/Desktop/renderings/2026-12-14_slingshot_to_lich/` (55 s, 1650 frames). The
stills were looked at. The probe passes Phobetor, Poltergeist and Draugr and falls to 7.09e8 m from Lich at
720.7 km/s. It is post-Newtonian for 309 steps, from 1.20716e6 s to 1.21024e6 s. One defect: the caption at 42 s
quotes `{Probe.theory}` before the hand-over, so it reads "newtonian (margin 1.28)". Move that caption later.

## cloud/showcase-bottle (the magnetic bottle and its monopole twin)

| Commit | Subject | Verdict | Notes |
|---|---|---|---|
| 3dcdd9204, 2e342fdbc, be150aea1 | paths, guiding centre, flux term | KEEP | |
| 51b659218 | `viz/film/bodies_space.py` | MERGE WITH FIXES | `is_bodies_film` sent every program with no wire to the charges' back end, also the slingshot (an action world). It now needs a body with a charge and no action system. |
| fa2ef5e60, ad3e6f56a, b3029ca12, bc3ee3a58 | the worlds, decisions B1 to B11, films | KEEP | |

Merge: the specification and `simulation/language/film.py` keep both back ends' readings. `speed` names a particle's
or a charge's speed. `tests/test_showcase_bottle.py`, `tests/test_language_space_film.py` and
`tests/test_architecture.py`: 23 passed. The branch's films are not on this machine and were not rendered again.

## cloud/showcase-collision (two lattice blocks and a taxicab twin)

| Commit | Subject | Verdict | Notes |
|---|---|---|---|
| 48120539b, d2b57fe1c | the two worlds | KEEP | |
| e8b2ac229 | WIP tier9: bonds read the scene's metric | MERGE WITH FIXES | The logged re-opening commit is added (8afad802a), with a test, tier notes and these fixes: a zero-rest-length spring stores 1/2 k L^2 in a bent metric; the heat ledger's dashpots read the metric; the slope at a kink of the taxicab length is defined. |

Added on this branch after the merge:

- A9.33, friction at a contact (Coulomb's law with a creep speed), with a test, tier notes and the language slots
  `friction` and `creep`. Both worlds use mu = 0.4 and a creep speed of 0.1 m/s.
- A9.12's nominal push: where the distance's range holds the moment of touching, the nominal value is the law at
  the nominal compression. Before, it was the midpoint of the range. When the ranges grew to centimetres, the
  midpoint pushed particles that were apart.
- `ContactSpring.rub` gets |w| from squares. Before, w . w of ranged components went below zero at the first touch.

Runs, from the reference engine: both worlds keep the momentum (2.7, 0) kg m/s. The taxicab twin runs to 0.8 s.
Euclid's world is refused at 0.7974 s, where the ranges of its places reach 0.1 m; its stop is now 0.79 s. The
energy ledger does not close after the first touch (and before it in the taxicab twin). This is an open defect, with
its likely causes, in `worlds/collision/README.md`. Films: `~/Desktop/renderings/2026-12-14_lattice_blocks_collide/`
and `..._taxicab/`. In the stills a long caption runs over the readings column.

Redone (2026-12-15): the cause of the energy growth was measured (explicit Euler, the scene's default, on the bonds;
in the taxicab twin also the kinks of |dx| + |dy|). The worlds step by the Stormer-Verlet split (A9.34) to 0.9 s; the
ledger drifts by -4.0e-4 J (Euclid's, range +-0.025 J) and +7.1e-4 J (taxicab). 3D films by viz/film/lattice_space.py:
`~/Desktop/renderings/2026-12-15_lattice_blocks_collide_3d/`, `..._taxicab_3d/`, `..._split/`. Details in
`worlds/collision/README.md`.

