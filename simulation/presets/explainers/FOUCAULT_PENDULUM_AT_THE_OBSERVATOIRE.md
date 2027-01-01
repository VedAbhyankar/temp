## The question

How does the coupled multi-entity world `FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE` evolve under microphone, unified_world, world_entity laws in `worlds/tier6/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene`?

Converted to a multi-entity unified_world with blind global-BVH contact discovery: self-colliding cloth with zero obstacle lists drops onto an unknown cad_anvil, a deformable 3D tet beam, a discrete spring lattice, and a continuum 2D acoustic field monitored by a virtual microphone.

## The calculator's answer

This multi-entity program uses the numerical general solver path. The reference values come directly from stepping the discrete fields, meshes, or coupled domains forward in time.

## In the scene

The program declares Tier 10, step `0.02 s`, and stop `at 0.44 s`. Its active entities are Arena (unified_world), Drape (world_entity), Anvil (world_entity), BaseFlange (world_entity), Beam (world_entity), Lattice (world_entity), AirField (world_entity), Mic (microphone).

- At t = 0 s, the engine initializes every field grid, mesh, coupling, and sensor from `worlds/tier6/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene`.
- At the end of the run (at 0.44 s), the sandbox reports these live readings:

- `contact_count` = 87
- `first_contact_time` = 0.01
- `total_impulse` = 31.7138
- `peak_tet_deflection` = 0.00058474
- `peak_pressure` = 3.3941
- `bvh_triangles` = 2170
- `mic_peak` = 5.95546
- `mic_rms` = 1.27302

## What it shows

The sandbox plots each live field grid beside its colour bar, obstacle silhouette, and sensor markers. The coupling chips connect source and target domains inside the same run clock. Every reported value stays tied to its solver telemetry and discrete grid resolution.

## Try

Change `step` or the grid dimensions (`nx`, `ny`) to check numerical sensitivity. Switch the coupling strength or boundary condition to watch the sensor readings and phase portrait move together. Run `world exec worlds/tier6/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene --out out/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE` to inspect the full bundle (`00_source.scene` through `08_solution.json`, `phase.svg`, `player.html`, and `film.mp4`).

## The measurement

This world carries `no_evidence` because it serves as a general-solver numerical model. Compare any field or sensor output against a refined grid or a peer solver before using it in a regulated report.

## Where the model stops

Discrete grid spacing, finite time steps, and explicit float64 field kernels bound the accuracy of this run. The field and mesh adapters report labelled numerical estimates (A0.7, A0.49).

## Sources

- Program source: `worlds/tier6/FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE.scene`
- Compiler and runtime bundle: `simulation/language/pipeline.py`, `simulation/mixins/general_solvers.py`
