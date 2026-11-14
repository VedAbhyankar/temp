### The question

A square of incompressible fluid, one metre on a side, has three walls at rest and a top wall, the lid, moving at 1 m/s. At a Reynolds number Re = U L / ν of 100, what is the horizontal velocity along the vertical centreline, and how close does a 24 by 24 grid come to the reference of Ghia, Ghia and Shin (1982)?

### The calculator's answer

The reference is the centreline's least u at Re = 100 in Ghia, Ghia and Shin's Table I: u_min = −0.21090 at y = 0.4531. That value is recorded from memory of Table I and is UNVERIFIED: the paper was not opened, so the comparison rests on it. It is held in the dataset record GHIA_1982 (`simulation/datasets/cavity_ghia.py`), least count 1e-5 in u and 1e-4 in y, with no uncertainty printed. The viscosity is ν = U L / Re = 0.01 m²/s.

The grid's error is the first-order upwind error of the advection, of order h, so the minimum of one grid is not the answer to the limit. Three grids and Richardson's extrapolation give the observed order and the limit; the limit is the value a grid of zero spacing would give under that order.

### In the scene

A walled grid of 24 by 24 places, on a staggered (MAC) arrangement: u on the vertical faces, v on the horizontal faces, the pressure at the cell centres (Harlow and Welch 1965). Each step is Chorin's projection (1968): the predictor advances u* by the upwind advection and the explicit viscous diffusion, the no-slip walls taken by ghost cells (A13a.2.2); the pressure is solved by successive over-relaxation with the Neumann condition at each wall, to a divergence of 10⁻⁶ s⁻¹; the corrector subtracts its gradient. The step is 0.01267 s, 0.9 of the explicit bound 1 / (2 U / h + 4 ν / h²). The run stops when the largest rate of change of a face velocity is at or below 10⁻³ m/s² (the steady criterion).

### Look

Every figure below is read from the run, computed in floats, and is an estimate: its error is the grid's, first order in h, near 0.02 m/s at the minimum on this grid, far above the rounding.

At t = 0.988 s, after 78 steps, the least u on the centreline is −0.1514 at y = 0.667, and the rate of change is still 0.174 m/s². The flow has not yet spun up from rest.

At t = 2.990 s, after 236 steps, the least u is −0.1791 at y = 0.530, and the rate is 0.0235 m/s².

At t = 4.992 s, after 394 steps, the least u is −0.1850 at y = 0.496, and the rate is 0.0056 m/s².

At t = 7.690 s, after 607 steps, the least u is −0.18678 at y = 0.4850, the rate is 9.5 × 10⁻⁴ m/s², which meets the steady criterion, and the largest divergence of the faces is 5.7 × 10⁻⁷ s⁻¹. In the engine's run to steady the criterion is first met at 7.63 s, after 602 steps.

The grid's minimum, −0.18678, lies 0.0241 above Ghia's −0.21090, or 11 % of the minimum. At N = 16, 24 and 32 the record gives first-order errors of the same kind, and Richardson's three-grid extrapolation of the record gives the limit −0.21369 at observed order p = 0.872, against the first-order limit −0.21066. Their difference, 0.0030, is the labelled error estimate; the limit's gap to Ghia's value is 0.0028, inside three times the estimate.

### What it shows

One grid of 24 places is about 11 % from the reference at the minimum, and the error is the scheme's: first-order upwinding of the advection, which the Richardson limit removes. The limit, extrapolated from the record, agrees with the reference within the labelled estimate, but the reference is UNVERIFIED, and the estimate is a labelled estimate: it is no measured standard uncertainty. The steady state is reached in a few seconds of simulated time, and the walls pass no fluid throughout.

### Try

[The Taylor–Green vortex, projected](preset:TAYLOR_GREEN_PROJECTED); [a drop of dye spreading in water](preset:DYE_SPREADS).

### Build it yourself

```python
scene.add_flow("Lid-driven cavity, Re = 100", kind="cavity", n=24, Re=100.0,
               lid=decimal("1", METRE_PER_SECOND))
scene.stop_at_time(decimal("7.7", SECOND))
```

### Sources

Ghia, U., Ghia, K. N. and Shin, C. T. (1982), Journal of Computational Physics 48, 387–411, Table I, Re = 100 (UNVERIFIED: not opened). Harlow, F. H. and Welch, J. E. (1965), Physics of Fluids 8, 2182, the staggered grid. Chorin, A. J. (1968), Mathematics of Computation 22, 745–762, the projection method.
