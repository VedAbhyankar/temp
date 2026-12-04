# The cutover of Tiers 0 and 1 to the action IR

Milestone A1 of `docs/project/plans/action_language.md`: every program of the presets of Tiers 0 and 1 lowers
through the action IR (`simulation/language/action.py`). The pipeline runs each program's form through
`action.through`, which reads its calls into an ActionWorld and makes the Scene calls from the world's parts.

## How each call of Tiers 0 and 1 enters the action

| call | in the action |
|---|---|
| `add_object` | a particle per unit mass, and a uniform-field term L = 1/2 \|v\|^2 + a . x (the closed form steps it exactly) |
| `add_body` | a particle of its mass, pulled by the planet's term where the scene has one |
| `set_planet` | a field term, U = the planet's pull on each body with a mass (A5.27) |
| `schedule_acceleration` | a scheduled field term: L holds t, so the time shift is broken at the switch |
| `add_path`, `add_curve` | a prescribed path, a holonomic constraint that leaves the body no degree of freedom |
| `add_rate_object` | non-variational: a first-order law v = k x with no Lagrangian of the form T - U |
| `rest_when` | non-variational: a perfectly inelastic impact at the watch |
| settings, watches, stops, model errors, clocks, bends | the run's apparatus, carried as they stand |

## The record (2026-12-04)

- 94 programs (42 of Tier 0, 52 of Tier 1): all 94 lower through the IR, and the IR makes the same calls bit for bit
  (`action.calls(world) == form.calls` for each, families included).
- `python tools/language_parity.py --tier T --action` in five batches: 83 equal, 11 "readings differ". The 11 are
  GALILEOS_CHORDS, CATCH_ON_A_TRAIN, GALILEOS_FOLIO_116V_FLIGHTS, A_WORLD_WHERE_THE_AXES_TALK, AIR_PREVIEW,
  RAIN_AND_CAR, PROJECTILE_DECOMPOSED, NEWTONS_POLYGON, HUYGENS_CENTRIFUGA, HUYGENS_THEOREMS_ON_CIRCLES and
  SPEEDS_THAT_DO_NOT_ADD, all of Tier 1; each gives the same verdict on today's path without `--action` (a
  preset's call the program does not make yet, add_curve against add_path, a body's x or a), so the difference is the
  program's against its preset and not the IR's.
- At the start of every one of the 94 runs the Euler-Lagrange accelerations of each group, by nested duals in the
  proven arithmetic, agree with the Scene's acceleration within their ranges.
- `python tools/world.py principles FILE` reports on each of the 94; no program is left on today's path.

## What does not fit yet

Nothing of Tiers 0 and 1. The later tiers lower as before (`action.through` gives the reason: "A1 lowers Tiers 0 and 1"),
and follow tier by tier.
