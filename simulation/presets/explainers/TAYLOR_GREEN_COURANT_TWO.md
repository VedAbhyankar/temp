### The question

The self-advection of the periodic vortex is the upwind step of A13a.1.1 on each velocity component, stable only for a Courant number |u| dt / h at most one. The base case takes a step of half a place's spacing over the peak speed, 0.0982 s, a Courant number of 0.5. What does the engine do with a step of 0.4 s?

### The calculator's answer

On 32 places the spacing is h = 2π / 32 = 0.19635 m and the vortex's peak speed is 1 m/s, so C = 1 × 0.4 / 0.19635 = 2.037. Above C = 1 the highest mode's factor |1 − 2C| = 3.07 exceeds one (A13a.1.1), and each step of the self-advection would multiply the shortest waves by it: a field of 10⁻¹⁶ rounding would reach the vortex's own size in ln(10¹⁶) / ln 3.07 = 33 steps (a labelled estimate of the growth; the run is never made).

### In the scene

The vortex of TAYLOR_GREEN_PROJECTED with the step set to 0.4 s. The Scene refuses the flow at the call, before the first step, and the message names the bound and the number:

    ValueError: the upwind step is stable only for |u| dt / h <= 1 (A13a.1.1), not 2.03718

No moment of the run exists, since the run never starts.

2D/3D: two axes. A third axis would add its own Courant term to the bound, |u| dt / hₓ + |v| dt / h_y + |w| dt / h_z.

### Look

The refusal is the whole reading: the number 2.03718 is 0.4 × 1 / 0.19635 to six figures, so the check reads the step, the peak speed and the spacing and not a stored constant.

### What it shows

The refusal is the breakdown. The pressure projection cannot rescue an unstable advection: it removes the divergence of whatever field the step returns, and a field whose shortest waves have grown a thousandfold is projected to a divergence-free field of the same wild waves. So the bound sits on the first half of the step, as for the dye in a stream, where [the same refusal](preset:DYE_IN_A_STREAM_COURANT_TWO) occurs for a scalar. The bound is a property of the scheme and not of the fluid: at C = 1 the step is an exact shift by one place, and below it the upwind step smears the vortex by the numerical viscosity u h (1 − C) / 2 (labelled estimate, A13a.1.1).

### Try

Set the step to 0.19 s: C = 0.97, the step is taken. [The base case at C = 0.5](preset:TAYLOR_GREEN_PROJECTED).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

scene.add_flow("Taylor-Green vortex, Courant two", kind="taylor_green", n=32, dt=decimal("0.4", SECOND))  # refused: C = 2.04 > 1 (A13a.1.1)
```

### Sources

Courant, Friedrichs and Lewy, Über die partiellen Differenzengleichungen der mathematischen Physik, Mathematische Annalen 100, 32 (1928). The upwind step and its factor: docs/tier_notes/tier13a.md, 13a.1 and 13a.2.
