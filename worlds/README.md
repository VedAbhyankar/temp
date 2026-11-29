# worlds

The worlds written in the scene format. Each `.scene` file is one world: its bodies, its laws and its controls, read by the world language in `simulation/language/`.

Holds:

- `examples/`: the examples of the language, such as `BALL_DROP.scene` and `LAUNCH_45.scene`.

The plan of the worlds is `docs/project/plans/worlds.md`.

Ideas the folder rests on:

- A world is a file of data. It is not code.
- An example world is read by the same language as any world written later.
