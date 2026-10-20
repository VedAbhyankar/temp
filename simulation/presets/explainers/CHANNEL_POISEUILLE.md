### The question

A channel one metre high, driven by a body force of 1 m/s² that stands for a pressure drop per metre, with viscosity 0.5 m²/s, starts from rest. Does it settle to the parabola of Poiseuille flow, and with an inflow and an outflow at its ends, does the fluid entering equal the fluid leaving?

### The calculator's answer

The continuum steady profile is u(y) = G y (H − y) / (2 ν), with centre speed G H² / (8 ν) = 0.25 m/s and flow rate per unit depth Q = G H³ / (12 ν) = 0.16667 m²/s. The grid does not hold that exactly. Its steady state is the discrete parabola of the one-dimensional scheme, whose largest difference from the continuum parabola is (h/H)² of the centre speed, the same at every row (a uniform offset G h²/(8 ν)): 0.0039 m/s on this grid of 8 places across, 1.6 % of the centre speed. Its flux is 2 (h/H)² above the continuum flux: 0.171875 m²/s against 0.166667 m²/s, 3.1 % high. Both are exact closed forms, checked to 10⁻¹² at 4 to 64 places (A13a.3.3).

### In the scene

The channel is two metres long and one metre high, on 16 by 8 cells of side 0.125 m. Its inflow at the left end carries the steady profile, and its outflow at the right end holds the pressure at zero. The walls at the top and bottom have no slip. Each step is the projection of Chorin (1968) on the staggered grid of Harlow and Welch (1965), with the predictor carrying the body force. The step is 0.00390625 s, half the explicit diffusion bound h²/(4 ν) (A13a.3.4).

### Look

At t = 0.109 s, after 28 steps, the centre speed is 0.24845 m/s and the rate of change of a face velocity is 0.0982 m/s², so the flow is still spinning up.

At t = 0.250 s, after 64 steps, the centre speed is 0.24999 m/s and the rate is 5.6 × 10⁻⁴ m/s².

At t = 0.359 s, after 92 steps, the rate first falls to the steady criterion of 10⁻⁵ m/s².

At t = 0.500 s, after 128 steps, the centre speed is 0.25000 m/s, and the steady flag stays on.

At t = 1.500 s, after 384 steps, the flux in at the inflow and the flux out at the outflow are both 0.171875 m²/s, equal to the discrete parabola's flux and 3.1 % above the continuum one. The divergence of the faces is 2 × 10⁻¹⁶ s⁻¹, at the solver's rounding.

### What it shows

The fluid leaves the outflow at the rate it enters the inflow, to 10⁻⁷ of the flux, and nothing reflects back from the open end: the profile at mid-channel and at the outflow agree with the discrete parabola to 10⁻⁶ m/s. The parabola is the steady state of the scheme, and its difference from the continuum parabola is a second-order error of the grid, the model error the sandbox labels; the flow itself is sound. The sweep of the grids shows its size (CHANNEL_POISEUILLE_COARSE and CHANNEL_POISEUILLE_FINE). The largest divergence of the faces over the whole run is below 1 × 10⁻⁶ s⁻¹, at the solver's residual, on the transient as well as at the steady state.

### Try

[The channel on 4 places across](preset:CHANNEL_POISEUILLE_COARSE); [the channel on 16 places across](preset:CHANNEL_POISEUILLE_FINE); [the lid-driven cavity, which has no inflow](preset:LID_DRIVEN_CAVITY).

### Build it yourself

```python
scene.add_flow("Channel, 8 places across", kind="channel", n=8, nu=0.5)
scene.stop_at_time(decimal("1.5", SECOND))
```
