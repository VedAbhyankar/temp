### The question

The same channel on a grid of 16 places across, the finest of the three in the sweep: how close does its steady profile come to the continuum parabola, and how quickly does it settle?

### The calculator's answer

The discrete parabola lies (h/H)² = 1/256 of the centre speed from the continuum one at every row, a uniform offset G h²/(8 ν): 0.00098 m/s against 0.25 m/s, 0.39 %. Its flux is 2/256 = 0.78 % above the continuum flux, 0.16797 m²/s against 0.16667 m²/s (A13a.3.3).

### In the scene

The channel is two metres long on 32 by 16 cells of side 0.0625 m. The step is 0.0009765625 s, half the explicit diffusion bound h²/(4 ν). The run takes 1536 steps to reach 1.5 s.

### Look

At t = 0.109 s, after 112 steps, the centre speed is 0.24878 m/s and the rate is 0.061 m/s².

At t = 0.250 s, after 256 steps, the rate is 2.4 × 10⁻⁴ m/s².

At t = 0.340 s, after 348 steps, the rate first falls to the steady criterion.

At t = 1.500 s, after 1536 steps, the fluxes in and out are both 0.16797 m²/s, the centre speed 0.25 m/s.

### What it shows

Halving h three times, from CHANNEL_POISEUILLE_COARSE through CHANNEL_POISEUILLE to here, cuts the difference from the continuum parabola from 6.25 % to 1.56 % to 0.39 %, each time by four. The discrete scheme converges to Poiseuille's parabola at second order, and its flux converges with it. The fluid crossing the outflow balances the inflow at every grid. The largest divergence of the faces over the whole run is below 1 × 10⁻⁶ s⁻¹, at the solver's residual.

### Try

[The channel on 4 places across](preset:CHANNEL_POISEUILLE_COARSE); [the channel on 8 places across](preset:CHANNEL_POISEUILLE).

### Build it yourself

```python
scene.add_flow("Channel, 16 places across", kind="channel", n=16, nu=0.5)
scene.stop_at_time(decimal("1.5", SECOND))
```
