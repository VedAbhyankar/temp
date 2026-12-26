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

Notes for the merge:

- `index.html`, the contents and the apparatus pages were not rebuilt on the base branch; a full
  `python tools/build_book.py` after the merge rebuilds them.
- The math check reports faults on `21`, `24`, `31` and Appendix B that are on `main` already; none is on a page this
  lane writes.
- The old Chapter 30, Flow, stays in the plan until Chapter 16 lands; the mapping sends it to Chapter 16.
