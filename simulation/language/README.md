# The scene language

The scene language is a text form of a scene: a program names the tier it stands on, the bodies with their
mass, position and velocity as quantities with units, the forces, the watches and the stop. The compiler checks
the program, fills what it leaves unsaid with the Scene's own defaults (each one reported), and makes the same
public calls a preset's build function makes. It computes no physics. Its design is in `docs/project/plans/language.md`;
the reader's manual, with every statement, is `MANUAL.md`. This file is the state of the package.

## Files

| File | What it does |
|---|---|
| `lexer.py` | The text as tokens, each with its line and column; indentation as blocks. |
| `syntax.py` | `LanguageError` (file, line, column, what is wrong, the fix) and the tree's node classes. |
| `parser.py` | The recursive-descent reader of the grammar of language.md, section 4. |
| `units.py` | The unit table: each name, its dimension, its exact scale to SI (`deg` through `angles.degrees`). |
| `compile.py` | `compile(text)` gives the Scene; `compile_program(text)` also gives the tier, the axes, the defaults, the notes and the questions. `required_tier(text)` gives the tier a program needs. |
| `program.py` | `program_of(KEY)` writes a preset as a program, by a recording proxy around a Scene; `unlowered(text)` lists its `# not yet` lines. |

`tools/world.py` is the command line: `world.py open FILE.scene` compiles and opens the sandbox with the program's
Scene installed (File > Open program... and Save as program... do the same from the window); `world.py run FILE.scene` compiles, runs to the stop and prints the
readings as `tools/run_preset.py` does; `world.py check FILE.scene` prints the defaults and notes only;
`world.py write KEY` prints a preset's program. The six programs of the round trip are in `worlds/examples/`.

## What the language says now

- `electrostatics on|off` (A11.3); `surface_pull(planet)` as a value and `degrees` as a unit word.
- `scene "title"`, `tier N` (and the half tiers, `13a`), `axes N`, `step T`, `integrator explicit euler` or
  `velocity verlet`, `collisions elastic` or `contact`, `restitution e`, `planet earth|moon|none`,
  `gravitation on|off`, `laws ...` (the run watches them; not lowered yet).
- `body NAME` or `static NAME` blocks, with `mass`, `radius`, `x`, `v`, `a` and `shape disc|box|dumbbell|ring`.
  A body with `charge` (coulombs, A11.1; `set_charge` at the start) or `gm` (G M in m^3/s^2, A5.43, in place of
  its mass) takes that property. `relativity on|off` (Tier 13b, A13.19) chooses Einstein's or Newton's mechanics.
  A body with a mass is a `Scene.add_body` (or `add_rigid_body` with a shape), and an `a` on it is refused; a body
  without one is moved by its acceleration, `add_object`.
- Quantities: a number with a unit (`0.5 kg`, `9.8 m/s^2`, `1 ms`, `2358000 s`, `N`, `deg`), a range with
  `+- r` and a quoted figure with `(quoted)`. A vector is `(a, b) unit`. Arithmetic on quantities, `polar`,
  `cos`, `sin`, `sqrt`, `degrees`, with the engine's own `Dimension` algebra.
- `force NAME on BODY = vector`, with `from T` and `to T` (a force set at the start and ended at `to`).
- `watch LABEL: BODY.y reaches value`, `BODY.v.x reaches value`, `A meets B`; `stop at T` and `stop when LABEL`.
- Refusals at the line: a dimension that does not match its property (`mass 2 s`), a statement above the
  declared tier (`planet` under `tier 2`), an undeclared body, a duplicate name, a mixed count of vector
  components, a unit the table does not have.

## What it does not say yet

- Asks and comparisons (`ask`, `compare`) parse and are kept on `Compiled.questions`; the run that answers
  them is the next sprint.
- `param`, `find` (the parameter and inverse searches), `let` values used by a question, and the `watch` extremes
  (`max`, `min`).
- Datasets (`from dataset ...`), `lifetime`, `colour` properties, `metric`, gas,
  fields, joints, springs, grids, waves, conductors and screens: parsed or refused; none is lowered yet.
- Preset calls with no line yet: the truncated-theory declarations `carry_model_error` (the model errors of
  a preset) and the force pairs. The writer writes them as `# not yet:` lines; `unlowered()` lists them.

## Defaults and the tier

A program that states no `tier` stands on the greatest tier its statements need, and reports it among its defaults.
The tier a feature needs is the one the plan's examples cite (vectors in two axes, a mass, forces, a radius,
elastic collisions, contacts, the planet's pull, the Verlet integrator, shapes). That table is in `compile.py`
(`FEATURE_TIERS`) until a `physics.tiers` module exists; the plan names it as the owner of the ladder.

The tier a program states is the tier of its concept, as a preset's is. The planet's pull is the ground every tier
stands on (A5.27; the directive "near the ground use the planet's real pull"): `planet` needs no tier, and on a
planet the mass and the axes of the bodies it pulls are the environment, so `BALL_DROP` reads `tier 0`, as its
preset is labelled, and a force or a radius under `tier 0` is still refused.

Quantities are written as language.md section 4 has them, `0.17 kg +- 0.5 g`; the writer writes a range wherever
it is wider than the one its decimal literal carries by itself (the planet's pull in `LAUNCH_45`, 5.9e-8 m/s^2).

## How a program runs

```
python tools/world.py check worlds/examples/CART_AND_CAR.scene    # the tier, the axes, the defaults
python tools/world.py run worlds/examples/CART_AND_CAR.scene      # runs to the stop; prints the readings
python tools/world.py write CART_AND_CAR                          # the preset as a program
```

The round trip (`tests/test_language.py`) runs each example's preset and its program to the same stop and
checks that every body's position and velocity, and the time, have overlapping ranges.

## The writer records causes

`program_of(KEY)` and `scene_program(scene)` write what the author set: `v polar(20 m/s, 45 degrees)` and
`a (0 m/s^2, -surface_pull(earth))` for `LAUNCH_45`, where the Scene derived two components and -9.82 m/s^2. A computed value
is written as its short form only if the compiler's own evaluation of that form gives the same value to the same
ends; any other computed value is written as a number with its range. `worlds/examples/` holds a program for each
construct: bodies, a force, a collision, an orbit, a bounce, a bend, a charge, a G M, relativity, a model error
and electrostatics.
