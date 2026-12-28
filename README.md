# Physics engine from scratch

This project builds a physics engine in Python, one tier at a time. Each tier starts with a scenario that the tier
before it cannot do. The tiers go from motion on a line to quantum fields, cosmology and the stars.

Every number in the engine has a unit and a range. The range holds each value that the inputs allow, with the
rounding. Each assumption has an id, and the code that enforces it cites that id. A test checks each assumption.

Read these documents first:

- `AGENTS.md`: the rules of the project.
- `Physics Engine From Scratch — Tiered Build Specification.md`: the scope of each tier.
- `HANDOVER.md`: the ideas to know, the open work, and how the owner works.
- `docs/project/plans/status.md`: the status of each tier and the work that is open.

## The layout

```
mathematics/      what is true of numbers, vectors and functions, whatever they measure
physics/          the laws, by subject; each module declares the tier that adds it
simulation/       the Scene, the World, the readings, the presets, the datasets and the scene language
viz/              the sandbox (PySide6): it reads the simulation and computes no physics
tests/            one module per tier and scenario; test_architecture.py checks the imports
tools/            the builders, the audits and the checks; tools/README.md lists them
worlds/           the worlds written in the scene language
docs/             the book, the lab, the notes, the project and the guides; docs/README.md is the map
```

Each package has a README: [mathematics/README.md](mathematics/README.md), [physics/README.md](physics/README.md),
[simulation/README.md](simulation/README.md), [viz/README.md](viz/README.md), [tests/README.md](tests/README.md) and
[worlds/README.md](worlds/README.md).

## Running it

The engine and the simulation use Python 3.11 or later and the standard library. The tests use pytest, and the
sandbox uses PySide6. `pyproject.toml` gives the versions.

```
pip install pytest pyside6
python3 -m viz                             # the sandbox
python3 -m viz --preset BALL_DROP          # the sandbox with a preset
python3 -m viz.lessons                     # the lesson of each tier beside a live scene
python3 tools/world.py run FILE.scene      # a world in the scene language
python3 -m pytest tests/test_tier0_ball_drop.py   # the tests of one file
```

Run the tests of the files that you change. `tools/README.md` tells how to run the full suite.

## Where to read more

- The lesson of each tier: `docs/notes/tier_notes/tierN.md`.
- The sandbox's controls and the tests of each tier: `docs/lab/sandbox.md`.
- The scene language: `docs/language/README.md`.
- The book: `docs/book/index.html`.
- The guide pages: `docs/lab/guide/index.html`.
- The plans, the decisions and the owner's notes: `docs/project/plans/README.md`.
