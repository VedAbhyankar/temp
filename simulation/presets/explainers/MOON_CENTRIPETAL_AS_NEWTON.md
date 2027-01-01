## The question

How does the coupled multi-entity world `MOON_CENTRIPETAL_AS_NEWTON` evolve under general solver laws in `worlds/tier1/MOON_CENTRIPETAL_AS_NEWTON.scene`?

Converted to a 6-body mutually gravitating chaotic swarm (15 pair interactions) with a mid-run power-law bend (bend A5.3 3 at 0.14 s) switching gravity from inverse-square to inverse-cube, halted by an emergent escape watch.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 5, step `0.08 s`, and stop `when escape_1`. Its active entities are general solver entities.

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier1/MOON_CENTRIPETAL_AS_NEWTON.scene`.
- At the end of the run (when escape_1), the sandbox reports these live readings:

- `t_escape` = 0.2
- `orb1_speed` = None
- `orb2_x` = None
- `orb3_y` = None

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier1/MOON_CENTRIPETAL_AS_NEWTON.scene --out out/MOON_CENTRIPETAL_AS_NEWTON` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier1/MOON_CENTRIPETAL_AS_NEWTON.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
