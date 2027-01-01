## The question

How does the coupled multi-entity world `NEWTONS_PENDULUM_COLLISIONS` evolve under acoustic_box, adaptive_fem3d, microphone laws in `worlds/tier4/NEWTONS_PENDULUM_COLLISIONS.scene`?

Converted to a 3D adaptive CSG CAD tetrahedral P1 FEM solve (box) with gradient-driven Rivara longest-edge bisection paired with an acoustic_box cavity and virtual microphone.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 10, step `0.01 s`, and stop `at 0.2 s`. Its active entities are Solid (adaptive_fem3d), Cavity (acoustic_box), Mic (microphone).

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier4/NEWTONS_PENDULUM_COLLISIONS.scene`.
- At the end of the run (at 0.2 s), the sandbox reports these live readings:

- `initial_tets` = 162
- `final_tets` = 264
- `splits` = 17
- `nodes` = 81
- `conforming` = 1
- `min_dihedral_deg` = 15.6422
- `volume` = 0.227407
- `u_peak` = 0.0658396
- `energy` = 0.00027275
- `mic_rms` = 0.140095

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier4/NEWTONS_PENDULUM_COLLISIONS.scene --out out/NEWTONS_PENDULUM_COLLISIONS` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier4/NEWTONS_PENDULUM_COLLISIONS.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
