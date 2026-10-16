### The question

The Taylor–Green vortex, u = sin x cos y and v = −cos x sin y, has zero divergence, ∇·u = ∂u/∂x + ∂v/∂y = 0, at every point. Carried by its own velocity for one step, does it keep that property on a grid, and if not, how far does the pressure projection bring it back?

### The calculator's answer

The vortex is divergence-free in the continuum. On a periodic grid of spacing h, the central divergence of the initial field is zero to rounding: at N = 32 it is 2.8 × 10⁻¹⁵ s⁻¹. A step of the self-advection, each component carried by the velocity with the first-order upwind difference (A13a.1.1), is not a divergence-free map. Its divergence is of the order of the advected velocity's gradient times the step, so it is not zero, and the projection of Chorin (1968) removes its gradient part: the pressure p solves ∇²p = ∇·u* and the velocity becomes u* − ∇p. The divergence left after the projection is the solver's residual, held to 10⁻¹² s⁻¹.

### In the scene

The vortex is a flow of 32 by 32 places on the box [0, 2π]² m, with spacing h = 2π/32 = 0.196 m, and a peak speed of 1 m/s (A13a.2.1). Its step is 0.098 s, half a spacing over the peak speed, a Courant number of one half (A13a.1.1). Each tick is the engine's own step: the self-advection, the divergence before the projection, the projection, and the divergence after it. The Scene's readings give the velocity at each place as a vector, the largest divergence after the step and the largest before the projection.

### Look

Every figure below is read from the run, computed in floats, and is an estimate; the divergences after the projection are the solver's residual, held below its tolerance of 10⁻¹² s⁻¹.

At t = 0.098 s, after one step, the self-advection leaves a divergence of 0.190 s⁻¹, and the projection brings it to 9.4 × 10⁻¹³ s⁻¹.

At t = 0.491 s, after five steps, the divergence before the projection is 0.186 s⁻¹, and after it 9.4 × 10⁻¹³ s⁻¹.

At t = 0.982 s, after ten steps, the divergence before the projection is 0.180 s⁻¹, and after it 9.3 × 10⁻¹³ s⁻¹.

At t = 1.964 s, after twenty steps, the divergence before the projection is 0.166 s⁻¹, and after it 9.4 × 10⁻¹³ s⁻¹. The largest divergence of the initial field, 2.8 × 10⁻¹⁵ s⁻¹, is the rounding of the initial velocities.

### What it shows

The self-advected vortex leaves the divergence-free set at every step, by about 0.2 s⁻¹ on this grid, a number of the size of the velocity's gradient times the step's Courant number. The projection returns it to the solver's residual, at the same level at every moment of the run, so the projected field is divergence-free to the tolerance at any time the scene is read. Without the projection the divergence is the self-advection's, 0.19 s⁻¹ after the first step; with it, the divergence is the solver's residual.

The projection does not change the scheme's error in the velocity itself. The upwind difference is first order in h, and the projected field's shape is the scheme's own; how far it lies from the continuum vortex's shape is not measured here.

### Try

[The lid-driven cavity at Re = 100](preset:LID_DRIVEN_CAVITY); [a drop of dye spreading in water](preset:DYE_SPREADS); [the same drop in a stream](preset:DYE_IN_A_STREAM).

### Build it yourself

```python
scene.add_flow("Taylor-Green vortex", kind="taylor_green", n=32)
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

Chorin, A. J. (1968), Mathematics of Computation 22, 745–762, the projection method. Taylor, G. I. and Green, A. E. (1937), Proceedings of the Royal Society A 158, 499–521, the vortex.
