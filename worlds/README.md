# worlds

The worlds written in the scene format. Each `.scene` file is one world: its bodies, its laws and its controls, read by the scene language in `simulation/language/`.

Holds:

- `tier0/`, `tier1/`: the programs of the presets of Tiers 0 and 1, migrated to language 1 (the corpus of `tests/language/corpus/`, checked against each preset by `tools/language_parity.py`).
- `examples/`: the examples of the language, such as `BALL_DROP.scene` and `LAUNCH_45.scene`. An example of a tier whose constructs are not built yet is refused by the checker with the code of the missing construct.
- `action/`: worlds written with the action's rows (docs/project/plans/action_language.md, milestone A1): a pendulum made by a rod constraint, a bead on a turning hoop (the Jacobi integral kept, not E), a Kepler orbit, two masses on a spring in space, a damped oscillator, and two alternate universes (a negative mass, an inverse-cube pull). `python tools/world.py principles FILE` reports what each keeps.
- `parts/`: the parts that programs include; `scene.lock` pins each part's hash (`python tools/world.py pin`).

The plan of the worlds is `docs/project/plans/worlds.md`.

Ideas the folder rests on:

- A world is a file of data. It is not code.
- An example world is read by the same language as any world written later.
