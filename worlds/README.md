# worlds

Each `.scene` file is one world, written in the scene language (`docs/language/`). A world is data, not code. The
compiler is `simulation/language/`. The command line is `tools/world.py`.

| Folder | Contents |
|---|---|
| `tier0/` to `tier7/` | The programs of the presets of Tiers 0 to 7. `tools/language_parity.py` compares each program with its preset, call by call and reading by reading. |
| `examples/` | Examples of the language, such as `BALL_DROP.scene` and `LAUNCH_45.scene`. |
| `action/` | Worlds written as an action (`docs/project/plans/action_language.md`): a rod pendulum, a bead on a turning hoop, a Kepler orbit, a damped oscillator, and alternate universes. `world.py principles FILE` reports what each conserves. |
| `films/` | Programs with a film. `world.py render FILE --out DIR` renders them. |
| `parts/` | Parts that programs include. `scene.lock` holds the hash of each part. Run `world.py pin` after you change a part. |

Each program must pass `python tools/world.py build --no-write FILE`. The plan of the worlds is
`docs/project/plans/worlds.md`.
