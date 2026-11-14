### The question

In our universe the velocity of an incompressible fluid has no divergence, and the pressure projection restores that after each step (A13a.2.1). This universe bends A13a.2.1 off: nothing projects. The periodic Taylor-Green vortex u = sin x cos y, v = −cos x sin y, on 32 by 32 places with a step of half a place's spacing over the peak speed, 0.0982 s, is carried by its own velocity alone. How large does ∇·u grow, and how soon is it as large as the vortex's own velocity gradients?

### The calculator's answer

The velocity's own transport (u·∇)u of this vortex is ½ (sin 2x, sin 2y), a pure gradient, so the pressure that cancels it is p = ¼ (cos 2x + cos 2y) and the projection removes it exactly (A13a.2.1). With no pressure, ∂u/∂t = −(u·∇)u, and the divergence obeys

∂(∇·u)/∂t = −∇·[(u·∇)u] = −(cos 2x + cos 2y) at t = 0,

whose largest size is 2 s⁻². So ∇·u grows as 2 t s⁻¹ at first: 0.393 s⁻¹ at 0.196 s, 0.98 s⁻¹ at 0.491 s. The vortex's own gradient, max |∂u/∂x| = 1 s⁻¹, is passed near t = 0.5 s. The bound stated for this run is ∇·u past 1 s⁻¹.

### In the scene

The vortex of TAYLOR_GREEN_PROJECTED with A13a.2.1 bent off before the run (`scene.bend("A13a.2.1", False)`), stopped at 1.5 s, 15 steps. Each step is the upwind step of A13a.1.1 on each component; the projection is the step the bend removes. The bend reaches the periodic vortex alone: the walled flows' pressure is their wall's, and the Scene refuses them while the bend stands (A13a.2.1, A13a.2.2). In our universe the divergence after each step is the residual, at most 1 × 10⁻¹² per second.

2D/3D: two axes, the engine's grid. In three axes the same reasoning holds with the divergence of (u·∇)u in three terms; tier 13a builds no three-axis flow.

### Look

At t = 0. The divergence is 2.827 × 10⁻¹⁵ s⁻¹, the rounding of the start, and the largest speed 1 m/s.

At t = 0.196 s. The largest divergence is 0.379 s⁻¹, the hand's 0.393 within 4%; the upwind step's own smearing is the difference (first order in h, a labelled estimate).

At t = 0.491 s. The divergence is 1.024 s⁻¹, past the stated bound of 1 s⁻¹ and the hand's 0.98 within 5%.

At t = 0.982 s. The divergence is 2.744 s⁻¹.

At t = 1.473 s, the last whole step before the stop. The divergence is 4.175 s⁻¹, the largest speed 0.916 m/s: the fluid has compressed and thinned in bands, the speeds near the start's and the divergence four times the vortex's gradient. The readings are estimates computed in floats.

### What it shows

Incompressibility is not a property that advection keeps. The transport alone (A13a.1.1) takes a divergence-free field to a field with divergence, at the rate −∇·(u·∇)u; only a pressure that adjusts at every moment, at once (the speed of sound taken as infinite, as in spec A5), keeps the fluid incompressible, and Chorin's projection (1968) does that by solving ∇²p = ∇·u*. Without it the velocity follows the two-axis Burgers equation (1948), ∂u/∂t + (u·∇)u = 0: its gradients steepen into fronts in a time of order 1 / max |∂u/∂x|, here near 1 s, and the upwind step smears them as a numerical viscosity of order u h / 2 (labelled estimate). A real fluid that does this is a gas with a finite speed of sound, and its sound carries the compression away: the infinite-speed idealization of our universe is what lets one pressure field do the work in a single step.

### Try

Bend A13a.2.1 back on: [the vortex projected](preset:TAYLOR_GREEN_PROJECTED) keeps its divergence below 10⁻¹² at every step. Add the bend to a scene holding the cavity: refused, naming A13a.2.1.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

scene.bend("A13a.2.1", False)
scene.add_flow("Taylor-Green vortex, no projection", kind="taylor_green", n=32)
scene.stop_at_time(decimal("1.5", SECOND))
```

### Sources

Chorin, Numerical solution of the Navier-Stokes equations, Mathematics of Computation 22, 745 (1968). Burgers, A mathematical model illustrating the theory of turbulence, Advances in Applied Mechanics 1, 171 (1948). The vortex, the projection and the discrete operators: docs/tier_notes/tier13a.md, 13a.2.
