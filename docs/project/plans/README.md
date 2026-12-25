# The plans

> The goal (2026-12-25, the owner's word): a general physics world simulator and solver from first principles,
> evolved to include numerical methods; not replicating known experiments or implementing just enough for known
> phenomena. It binds this file and every plan: `docs/project/GOAL.md`. The engine is mapped onto it in
> `docs/project/plans/general_solver_rework.md`. Where this file differs, the goal wins.

This file is the index of `docs/project/plans/`. Each line gives a file and its state. A live plan holds work that is
open. A record keeps what the owner said or a decision. `archive/` keeps the finished plans with their text as
written.

## The status and the order of the work

- `../GOAL.md`: the goal and its working principles (2026-12-25). Binds every plan. Record.
- `general_solver_rework.md`: the engine mapped onto the goal, what to keep, generalise and demote, and the order.
  Live.
- `status.md`: the state of each tier, the work in hand, the open work and the scoreboard. Live.
- `roadmap.md`: what the project builds, and the march of stops in the order of the book (owner note 146). Live.
- `decisions.md`: the decisions on the plans, with numbers. The code, the tests and the explainers cite them. Record.
- `papers.md`: the papers that the work of the project could become. Live.

## The owner's notes

- `owner_notes_2026-10-07.md`, `owner_notes_2026-10-08.md`, `owner_notes_2026-10-09.md`: the first notes. Record.
- `owner_notes_2026-10-11.md`: the notes from 2026-10-11 to now, with numbers that continue from the notes before.
  Record.

## The engine and its rigour

- `rigor_sweep.md`: the standard of rigour, the gate, the state of each tier (section 7) and the backlog (section 8).
  Live.
- `mathematics_advanced.md`: the mathematics of the advanced tiers as types with proofs (item 73). Live.
- `discrete_to_continuous.md`: each passage from the discrete to the continuous, with its criterion and its model
  error (item 86). Live.
- `assumptions.md`: the registry of assumptions made uniform (owner note 155). Live.
- `architecture.md`: the three engines and the stages of Phase R. Live.
- `tier15_onward.md`: Phase A, Phase R and Phase B. Live.

## The scene language

- `language_spec.md`: the specification of the language, version 1, with the build plan. The tests read its grammar.
  Live.
- `language_part3_kernel.md`, `language_part3_solving.md`, `language_part4_types.md`: the parts that extend the
  specification (the kernel, the unknowns and solving, the mathematical types). Live.
- `action_language.md`: the language of the action and its milestones (owner notes 170 and 171). Live.

## The simulation and its views

- `sandbox_look.md`: the visual system of the sandbox and its layout. Live.
- `gpu_3d_view.md`: the prototype of a 3D view on the GPU, its measurement and the decision (owner note 156). Record.
- `spacetime_views.md`: spacetime diagrams for one, two and three space axes (item 103). Live.
- `creative_mode.md`: a mode that lifts the assumptions but keeps the ranges and the dimensions (item 81). Live.
- `films.md`: the films rendered from the engine's own calls, and the list of films to make. Live.
- `roam.md`: the sandbox as a world that the reader walks through (item 115). Live.
- `worlds.md`: the presets as worlds, and the benchmark worlds (item 69). Live.
- `mission.md`: Apollo 11 from the pad to the Pacific (item 14). Live.
- `platforms.md`: where the project runs (end phase). Live.

## The book and the history

- `book_relay.md`: the changes of the rigour sweep that the book must carry. Live.
- `history_roadtree.md`: the history of physics as a road-tree (items 60 and 61). Live.

## Other

- `ci_workflow_change.md`: a change to the CI workflow that the owner applies by hand. Live until applied.

## The archive

`archive/` keeps the plans of the closed tiers (Tiers 8 to 13b) and the plans that later plans replace. Examples are
the roadmap of 2026-10-09, the two speeds, the sliding window and the first plan of the language. It also keeps the
finished audits and fixes, and the reviews of merged work (`archive/reviews/`).
