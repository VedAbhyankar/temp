### The question

The same square of fluid, one metre on a side, with its lid moving at 1 m/s, now at a Reynolds number Re = U L / ν of 400. How strong is the reverse flow along the centreline when the viscosity is one quarter of that at Re 100, and does a 24 by 24 grid resolve it?

### The calculator's answer

At Re = 400 the viscosity is ν = U L / Re = 0.0025 m²/s. The physical boundary layer at the lid is thinner than the grid spacing h = 1/24 m, so the grid has to carry a velocity gradient it cannot hold. Ghia, Ghia and Shin (1982) tabulate the Re = 400 centreline in their Table I; that column is to read, and the record GHIA_1982_RE_400 (`simulation/datasets/tier13a_flows.py`) holds no figure until it is read. No comparison is made here.

The grid's own viscosity is the first-order upwind term |u| h / 2, labelled estimate, about 0.02 m²/s at the lid's speed. It is eight times the physical ν. So the run behaves like a flow at an effective Reynolds number near 50.

### In the scene

A walled grid of 24 by 24 places on a staggered (MAC) arrangement, as at Re 100 (LID_DRIVEN_CAVITY). Each step is Chorin's projection (A13a.2.2), the pressure solved to a divergence of 10⁻⁶ s⁻¹. The step is 0.9 of the explicit bound 1 / (2 U / h + 4 ν / h²), which at this Re is 0.0186 s: 0.01674 s. The run stops at 20 s, after 1194 steps of the flow, and reads the steady flag and rate at that moment.

2D/3D: two axes, the square's plane. A cube driven by one lid adds a third velocity component and a third face family to the staggered grid, and its numerical viscosity |u| h / 2 enters along each axis; tier 13a builds no three-axis flow.

### Look

Every figure below is read from the run with `tools/run_preset.py LID_DRIVEN_CAVITY_RE_400 --at 20 --line x=0.5`. The grid's places sit at the cell centres, so the nearest line to x = 0.5 is x = 0.5208, the twelfth place.

At t = 20.0 s (t = 19.989 s at the last reading, after 1194 steps of the flow) the largest speed is 0.771 m/s at x = 0.6875, y = 0.979, near the lid. The largest divergence is 9.6 × 10⁻⁷ s⁻¹, at the projection's residual. The steady flag is set, and the largest rate of change of a face velocity is 3.7 × 10⁻⁴ m/s², below the 10⁻³ m/s² of the criterion.

Along x = 0.5208 the least u is −0.17474 at y = 0.4375. The reverse flow is weaker than at Re 100 on the same grid, where the same reading is −0.19149 at y = 0.4792 at t = 7.69 s.

### What it shows

The grid's minimum at Re 400 is weaker than at Re 100. The physical flow at a higher Reynolds number has a stronger reverse flow in the core, so the trend belongs to the grid: the numerical viscosity of 0.02 m²/s is larger than the physical viscosity at Re 400, and it dominates. The steady criterion is met at 20 s, so the state is steady for this grid, and the least u at this grid does not give the Re 400 answer. The Richardson limit of Re 100 (LID_DRIVEN_CAVITY) rests on three grids. Three grids at Re 400 are not run here.

### Try

[The lid-driven cavity at Re = 100](preset:LID_DRIVEN_CAVITY); [the same square at Re = 1000, the breakdown](preset:LID_DRIVEN_CAVITY_RE_1000).

### Build it yourself

```python
scene.add_flow("Lid-driven cavity, Re = 400", kind="cavity", n=24, Re=400.0,
               lid=decimal("1", METRE_PER_SECOND))
scene.stop_at_time(decimal("20", SECOND))
```

### Sources

Ghia, U., Ghia, K. N. and Shin, C. T. (1982), Journal of Computational Physics 48, 387–411, Table I, Re = 400 (to read; the record holds no figure). Harlow, F. H. and Welch, J. E. (1965), Physics of Fluids 8, 2182, the staggered grid. Chorin, A. J. (1968), Mathematics of Computation 22, 745–762, the projection method.
