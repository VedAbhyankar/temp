## The question

How does the coupled multi-entity world `HUYGENS_AND_WREN` evolve under microphone, unified_world, world_entity laws in `worlds/tier4/HUYGENS_AND_WREN.scene`?

Converted to a multi-entity unified_world with blind global-BVH contact discovery: self-colliding cloth with zero obstacle lists drops onto an unknown sculpted_ridge, a deformable 3D tet beam, a discrete spring lattice, and a continuum 2D acoustic field monitored by a virtual microphone.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 10, step `0.02 s`, and stop `at 0.44 s`. Its active entities are Arena (unified_world), Drape (world_entity), Ridge (world_entity), Flange (world_entity), Beam (world_entity), Lattice (world_entity), AirField (world_entity), Mic (microphone).

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier4/HUYGENS_AND_WREN.scene`.
- At the end of the run (at 0.44 s), the sandbox reports these live readings:

- `contact_count` = 81
- `first_contact_time` = 0.28
- `total_impulse` = 26.863
- `peak_tet_deflection` = 4.08221e-07
- `peak_pressure` = 4.17748
- `bvh_triangles` = 1306
- `mic_peak` = 8.9753
- `mic_rms` = 1.59703

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier4/HUYGENS_AND_WREN.scene --out out/HUYGENS_AND_WREN` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier4/HUYGENS_AND_WREN.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
