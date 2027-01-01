## The question

How does the coupled multi-entity world `BALL_FROM_A_MOVING_CART` evolve under reacting_flow laws in `worlds/tier1/BALL_FROM_A_MOVING_CART.scene`?

Converted to a dual compressible reacting flow world pairing a 1D znd wave tube with a 2D reacting circular blast chamber using HLLC fluxes, MUSCL-Hancock reconstruction, and Arrhenius chemistry.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 10, step `0.15 s`, and stop `at 1.05 s`. Its active entities are Primary (reacting_flow), Blast2D (reacting_flow).

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier1/BALL_FROM_A_MOVING_CART.scene`.
- At the end of the run (at 1.05 s), the sandbox reports these live readings:

- `detonation_speed` = 3.42187
- `cj_speed` = 4.01855
- `detonation_peak_p` = 12.0481
- `detonation_burn` = 0.354382
- `detonation_max_y` = 1
- `blast_peak_p` = 14.6015
- `blast_burn` = 0.99642
- `blast_mass` = 5.44149

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier1/BALL_FROM_A_MOVING_CART.scene --out out/BALL_FROM_A_MOVING_CART` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier1/BALL_FROM_A_MOVING_CART.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
