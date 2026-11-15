### The question

The same square at a Reynolds number of 1000, so the viscosity is ν = 0.001 m²/s, a tenth of that at Re 100. Does a 24 by 24 grid produce the strong vortex of this flow, or does its own error take its place?

### The calculator's answer

The physical flow at Re 1000 has a thin lid boundary layer and a strong core vortex, with a centreline minimum below that at Re 400 (Ghia, Ghia and Shin 1982, Table I, Re = 1000, to read). The grid's first-order upwind advection adds the numerical viscosity |u| h / 2, labelled estimate, about 0.02 m²/s at the lid's speed. That is twenty times the physical ν. The scheme's error sets the flow the grid computes: the effective Reynolds number is near 50.

The breakdown is the grid's, and the run shows it. The record GHIA_1982_RE_400 holds the Re 400 column and no Re 1000 column; the Re 1000 table is to read as well.

### In the scene

A walled 24 by 24 grid, staggered as at Re 100, with the projection of A13a.2.2. The step is 0.9 of the explicit bound of 0.0199 s at this Re, 0.01789 s, so the run takes 3353 steps to its time limit of 60 s, the cavity's MAX_TIME. The steady criterion is a rate of change of a face velocity at or below 10⁻³ m/s².

2D/3D: two axes, as at Re 400. In a cube the lid's flow is no longer two-dimensional at Re 1000 (end walls and corner eddies), so a third axis changes the physics as well as the grid; tier 13a builds no three-axis flow.

### Look

Every figure below is read from the run with `tools/run_preset.py LID_DRIVEN_CAVITY_RE_1000 --at 20 40 60 --line x=0.5`, the line at the twelfth place, x = 0.5208.

At t = 20.0 s the least u along that line is −0.14669 at y = 0.4375, and the rate of change is 1.3 × 10⁻³ m/s², just above the criterion.

At t = 40.0 s the least u is −0.14828 at y = 0.4375, and the rate is 6.1 × 10⁻⁵ m/s², so the criterion is met. The largest speed is 0.654 m/s at x = 0.771, y = 0.979.

At t = 60.0 s the least u is −0.14834 at y = 0.3958, the rate is 3.5 × 10⁻⁶ m/s², and the largest divergence is 7.6 × 10⁻⁷ s⁻¹.

The Re 100 run on the same grid, read at t = 7.69 s, has its least u at −0.19149. At Re 1000 the minimum is 22.5 % weaker, and the Re 400 run gives −0.17474.

### What it shows

The grid reaches a steady state at Re 1000, so the run does not fail on its own terms: the steady criterion is met, the divergence is at the projection's residual, and the scheme is stable at its bound. Its answer is wrong for the physical flow. The minimum decreases in magnitude as the Reynolds number rises from 100 to 400 to 1000, the opposite of the physical trend, because the numerical viscosity grows with the lid's speed while the physical viscosity falls. The grid is too coarse for this Re: a finer grid, or a second-order advection (not built here), would be needed to reach the physical minimum. Its value is the record's to read.

### Try

[The lid-driven cavity at Re = 100](preset:LID_DRIVEN_CAVITY); [the same square at Re = 400](preset:LID_DRIVEN_CAVITY_RE_400).

### Build it yourself

```python
scene.add_flow("Lid-driven cavity, Re = 1000", kind="cavity", n=24, Re=1000.0,
               lid=decimal("1", METRE_PER_SECOND))
scene.stop_at_time(decimal("60", SECOND))
```

### Sources

Ghia, U., Ghia, K. N. and Shin, C. T. (1982), Journal of Computational Physics 48, 387–411, Table I, Re = 1000 (to read). Harlow, F. H. and Welch, J. E. (1965), Physics of Fluids 8, 2182, the staggered grid. Chorin, A. J. (1968), Mathematics of Computation 22, 745–762, the projection method.
