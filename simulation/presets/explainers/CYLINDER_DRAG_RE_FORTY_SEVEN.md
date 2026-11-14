### The question

A solid cylinder a quarter of the channel's height across, in the channel of 13a.3, at Reynolds number 47. In an unbounded flow a cylinder at this Re sheds a vortex street. Does the grid of 16 places across produce the street?

### The calculator's answer

Lamb's formula, C_D = 8 π / (Re (1/2 − γ − ln(Re / 8))), is positive only below Re of about 7.4, so it gives no value at Re 47. The street's onset near Re 47 belongs to the unbounded flow, and the formula has no term for it. This channel has walls at a blockage of 1/4, and the walls change the onset. No value is quoted from a formula here.

### In the scene

The channel is one metre high on 16 places across, and the cylinder of diameter 0.25 m is four cells wide. The viscosity follows from Re = U D / ν with U = 0.5774 m/s, so ν = 0.00307 m²/s. The explicit viscous bound is far above the step of 1/192 s = 0.0052 s, and the advection bound h / U is 0.108 s at the mean speed and 0.0089 s at the corner jet of 7.04 m/s, so the run is stable at both bounds.

2D/3D: two axes, a cylinder of infinite span. A finite cylinder sheds from its ends as well, and in three axes the street's onset moves with the span and the end conditions; tier 13a builds no three-axis flow.

### Look

Every figure below is read from the run with `tools/run_preset.py CYLINDER_DRAG_RE_FORTY_SEVEN --at 1 2 --line y=0.5`.

At t = 0.99 s the largest speed is 7.04 m/s at x = 0.594, y = 0.781, against the mean speed of 0.577 m/s. The steady flag is not set, and the rate of change is 0.166 m/s².

At t = 1.99 s (after 383 steps of the flow) the largest speed is still 7.04 m/s at the same place. The rate has fallen to 3.3 × 10⁻⁴ m/s², which is above the cylinder's steady criterion of 10⁻⁴ m/s², so the flow is not steady at the time read. The largest divergence is 9.6 × 10⁻⁷ s⁻¹, at the projection's residual.

Along y = 0.4688 the least u is −0.34114 at x = 0.781, a reverse flow in the wake about 0.6 of the mean speed.

### What it shows

The grid does not hold the street: at four cells across the cylinder and 16 across the channel, the wake has no room for the vortices, and the run is not steady at 2 s. The speed of 7.04 m/s at the cylinder's edge is twelve times the mean speed. It is a jet at the staircase's corner, the grid's error at a body it can only approximate, and no physical flow has it. So the run shows the model's breakdown: the staircase body with 16 places across cannot carry Re 47. A finer grid, or a body-fitted one, is what the next model needs, and neither is built in Tier 13a.

The steady cylinder at Re 1, 2 and 5 on the same grid (CYLINDER_DRAG and its sweep) is inside the grid's reach; Re 47 is not.

### Try

[The cylinder in the channel at Re 5](preset:CYLINDER_DRAG_RE_FIVE); [the same cylinder at blockage 1/8](preset:CYLINDER_BLOCKAGE_EIGHTH).

### Build it yourself

```python
scene.add_flow("Cylinder, Re 47, blockage 1/4", kind="cylinder", n=16, Re=47.0, diameter=0.25)
scene.stop_at_time(decimal("2.0", SECOND))
```

### Sources

Lamb, H. (1932), Hydrodynamics, 6th edition, the formula for the drag of a cylinder at small Re (section to read). Tritton, D. J. (1959), Journal of Fluid Mechanics 6, 547–567, the flow at low Re (to read; the onset of the street near Re 47 is not in that paper's range, and its source is to be checked). The grid and the momentum balance are those of A13a.5.
