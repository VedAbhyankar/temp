# docs/notes

The engineering record: the lesson of each tier, the assumptions it rests on, and the audits that checked it.

- `tier_notes/tierN.md`: the lesson of tier N, one file per tier (0 to 19), with the derivations its presets read. `numbers.json` holds the figures the book reads; `figures/` holds drawn figures.
- `assumptions/tierN.md`: the assumptions of tier N, one table per tier, generated from the registries in `physics/assumptions/` by `tools/assumptions_table.py`.
- `rigor/`: the rigour audits of each tier, as records in `rigor/archive/`. The open findings are in `docs/project/plans/rigor_sweep.md`.
- `ASSUMPTIONS.md`: the index of every tier's assumptions. `RIGOR_AUDIT.md`: the findings of `tools/rigor_audit.py`. `UNIVERSES.md`: the alternate universes and the law each one bends.

Reading order: `tier_notes/tier0.md`, then each tier in order, with its `assumptions/` table beside it.

Ideas the record rests on:

- One lesson per tier, in the tier's order. A tier is closed when its scenarios pass, and its lesson is written with it.
- An assumption has an id, such as A5.6. The code that enforces it cites the id, and the table lists its check.
- A figure in a note is read from a run, and carries its source and its uncertainty (`docs/guides/data.md`).
