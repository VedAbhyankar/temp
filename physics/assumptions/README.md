# physics/assumptions

The assumptions registries: one module per tier (`tier0.py` to `tier19.py`). Each entry names an assumption, the code that enforces it, and the test that checks it. `__init__.py` gathers every entry into `ASSUMPTIONS`, in the order that the simulation's registry gives.

Ideas the registry rests on:

- An assumption has an id, such as A5.6. The code cites the id on the line of its check.
- The table of each tier, generated from these modules, is in `docs/notes/assumptions/`.
- An assumption that is relaxed is changed in its registry and in its check, in a logged re-opening.
