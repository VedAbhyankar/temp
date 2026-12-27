# Cloud handover: the book and the language (cloud lanes, from 2026-12-26)

Each cloud lane keeps its own section here, current after each piece, so that the Mac session can merge its branches
into `main` without repeating work. The cloud lanes never push to `main`.

## Book chapters 13 to 16 and Interlude C (cloud lane, started 2026-12-26 23:45 UTC)

Picks up the Mac's two lanes "book chapters 13–14" and "book chapters 15–16 with Interlude C", which had pushed
nothing to `main` when the Mac's limit stopped it at 21:40 UTC on 2026-12-26. Anything those lanes left uncommitted on
the Mac overlaps this work; compare before merging.

Branches, each off `origin/main`, merged into one another in this order:

| Branch | Holds | State |
|---|---|---|
| `cloud/book-ch13-16-base` | the plan makes room: old Chapters 13 to 16 (oscillators, waves, Lagrange, Hamilton) and their dossiers move to `docs/book/earlier/`; Part II of `book.md` holds Chapters 13, 14, 15, Interlude C and 16; Parts IV and V of the old plan go, Part VI keeps Interlude D; the references into the moved chapters become words | pushed |
| `cloud/book-ch13-16-ch13` | Chapter 13, Vis viva and work (`src/13-vis-viva-and-work.md`, worlds incl. `GRAVESANDE_CLAY`, `part2_energy*.py`, dossier `ch13.md`) | first draft and worlds pushed; figures, sources and revision in progress |
| `cloud/book-ch13-16-ch14` | Chapter 14, Rigid bodies (`src/14-rigid-bodies.md`, bodies as lumps placed by three angles, `part2_rigid*.py`) | first draft and worlds pushed; in progress |
| `cloud/book-ch13-16-ch15` | Chapter 15, Contact, impact and friction (`src/15-contact-impact-and-friction.md`, `COULOMB_SLED`, `COULOMB_TILTING_PLANE`, `GLASS_BALL_BOUNCES`, `part2_contact*.py`, dossier `ch15.md`) | first draft and worlds pushed; in progress |
| `cloud/book-ch13-16-intc` | Interlude C rewritten in place (old text in `earlier/`); worlds of cradles, dominoes and stacks by `intc_worlds.py`; `intc_runs.py`, `intc.py` | draft, worlds and runs pushed; in progress |
| `cloud/book-ch13-16-ch16` | Chapter 16, Fluids (`src/16-fluids.md`, worlds `TORRICELLI_TANK`, `BERNOULLI_TUBE_1738`, `DALEMBERT_CYLINDER`, `DALEMBERT_EGG`, `POISEUILLE_TUBE_1846`, `SILL_IN_A_STREAM`, `UPWIND_PULSE`, `CENTRED_PULSE`, `part2_fluids*.py`); the move of old Chapter 30 to `earlier/` comes last | first draft and worlds pushed; in progress |

Commits titled "wip: … as left when the usage limit stopped the lane" (2026-12-27 02:05 UTC) hold work saved mid-piece; later commits on the same branch finish it.

Notes for the merge:

- `index.html`, the contents and the apparatus pages were not rebuilt on the base branch; a full
  `python tools/build_book.py` after the merge rebuilds them.
- The math check reports faults on `21`, `24`, `31` and Appendix B that are on `main` already; none is on a page this
  lane writes.
- The old Chapter 30, Flow, stays in the plan until Chapter 16 lands; the mapping sends it to Chapter 16.
