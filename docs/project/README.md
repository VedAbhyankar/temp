# docs/project

> The goal (2026-12-25, the owner's word): a general physics world simulator and solver from first principles,
> evolved to include numerical methods; not replicating known experiments or implementing just enough for known
> phenomena. It binds this file and every plan: `docs/project/GOAL.md`. The engine is mapped onto it in
> `docs/project/plans/general_solver_rework.md`. Where this file differs, the goal wins.

This folder tells how the project runs: its plans, its stops, its sources and the reference style guides.

- `plans/`: the plans, `status.md` (the state of each tier and the open work), `decisions.md` and the owner's notes
  (`owner_notes_<date>.md`). `plans/README.md` is the index. `plans/archive/` keeps the finished plans and the
  reviews, with their text as written.
- `depth.md` and `stop.md`: what "finished" means for each kind of work, and the procedure of a stop.
- `stops/`: the worklist, the specs and the review notes of each stop.
- `mathematics_map.md`: each mathematical object of the book, the module that builds it and its proof.
- `sources/`: `TO_READ.md`, the figures still to read, and `UNVERIFIED.md`, the claims with no checked source.
  `tools/unverified_sources.py` writes `UNVERIFIED.md`.
- `reference/`: the owner's reference style guides, quoted as given.

Read `GOAL.md` first, then `plans/status.md`, then `plans/roadmap.md`, then the plan of the work in hand.

- A plan tells what to build. The lesson of a tier in `docs/notes/tier_notes/` tells what the tier does.
- When a plan is finished, move it to `plans/archive/`.
- Read a source in full before a claim cites it (`docs/guides/research-guide.md`).
