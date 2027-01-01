## The question

How does the coupled multi-entity world `SKATERS_WITHOUT_THE_THIRD_LAW` evolve under acoustic_box, couple, elastic_solid, microphone laws in `worlds/tier2/SKATERS_WITHOUT_THE_THIRD_LAW.scene`?

Converted to a two-way coupled elastic_solid (concrete) and baffled acoustic_box duct with staggered CSG baffles, dual virtual microphones, and an emergent watch/stop when threshold arrival event.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 10, step `5.0e-6 s`, and stop `when arrival`. Its active entities are Plate (elastic_solid), Duct (acoustic_box), PlateToAir (couple), MicNear (microphone), MicFar (microphone).

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier2/SKATERS_WITHOUT_THE_THIRD_LAW.scene`.
- At the end of the run (when arrival), the sandbox reports these live readings:

- `t_arrival` = 0.00126916
- `plate_energy` = 0.0145238
- `duct_energy` = 7.01367e-07
- `near_rms` = 0.605301
- `far_peak` = 0.137132

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier2/SKATERS_WITHOUT_THE_THIRD_LAW.scene --out out/SKATERS_WITHOUT_THE_THIRD_LAW` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier2/SKATERS_WITHOUT_THE_THIRD_LAW.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
