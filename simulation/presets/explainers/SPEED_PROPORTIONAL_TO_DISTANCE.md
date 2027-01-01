## The question

How does the coupled multi-entity world `SPEED_PROPORTIONAL_TO_DISTANCE` evolve under acoustic_box, couple, fluid_box, microphone laws in `worlds/tier0/SPEED_PROPORTIONAL_TO_DISTANCE.scene`?

Converted to a turbulent fluid_box (k_omega_sst, wall_function on) with CSG obstacle geometry, coupled with an acoustic_box chamber monitored by a virtual microphone.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 10, step `0.005 s`, and stop `at 0.04 s`. Its active entities are Cavity (fluid_box), Chamber (acoustic_box), FlowToSound (couple), Listener (microphone).

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier0/SPEED_PROPORTIONAL_TO_DISTANCE.scene`.
- At the end of the run (at 0.04 s), the sandbox reports these live readings:

- `max_nu_t` = 0.0660094
- `wall_shear` = 0.368149
- `flow_peak_pressure` = 0.758617
- `flow_energy` = 0.00109807
- `flow_div` = 0.0574064
- `acoustic_energy` = 6.42676e-13
- `mic_peak` = 0.232321
- `mic_rms` = 0.0319834

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier0/SPEED_PROPORTIONAL_TO_DISTANCE.scene --out out/SPEED_PROPORTIONAL_TO_DISTANCE` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier0/SPEED_PROPORTIONAL_TO_DISTANCE.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
