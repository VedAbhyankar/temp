# simulation

The Scene, the World and what is built on them: the bodies brought together in a scene, run on one clock, asked questions, and checked against the calculator at every step. It imports the standard library, `mathematics/`, `physics/` and itself.

Holds:

- `scene.py`: the Scene, the one place a user or a preset makes a choice.
- `world.py`: the World, the bodies stepped together under one law.
- The readings, `*_readings.py`: what a run reports, each figure with its range.
- `presets/`: one preset per scenario, with the explainers in `presets/explainers/`.
- `datasets/`: the records of measured figures, each with its source and its uncertainty.
- `language/`: the world language, the lexer, the parser, the compiler and the program. Its plan is `docs/project/plans/archive/language.md`.
- `tier_assumptions/`: the assumptions the scene enforces, by tier.

Reading order: `scene.py`, `world.py`, a preset in `presets/`, its record in `datasets/`, then `language/`.

Ideas the package rests on:

- The simulation computes no physics of its own. The laws come from `physics/`.
- Every choice is a Scene call, and the sandbox offers the same call as a control.
- A figure in a preset comes from a dataset record, with its source and uncertainty.
