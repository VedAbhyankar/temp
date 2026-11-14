### The question

The same channel as CHANNEL_POISEUILLE, one metre high and driven at 1 m/s², on a grid of 4 places across: how far does its steady profile lie from the continuum parabola, and does the outflow still carry the flux in?

### The calculator's answer

The discrete parabola lies (h/H)² = 1/16 of the centre speed from the continuum one at every row, a uniform offset G h²/(8 ν): 0.0156 m/s against a centre speed of 0.25 m/s, 6.25 %. Its flux is 2/16 = 12.5 % above the continuum flux, 0.1875 m²/s against 0.166667 m²/s (A13a.3.3). Both are the closed form of the one-dimensional scheme; the sandbox reads them from the run.

### In the scene

The channel is two metres long on 8 by 4 cells of side 0.25 m. The step is 0.015625 s, half the explicit diffusion bound h²/(4 ν) = 0.03125 s. The inflow carries the discrete profile, the outflow holds zero pressure, and the walls have no slip.

### Look

At t = 0.109 s, after 7 steps, the centre speed is 0.24631 m/s and the rate is 0.270 m/s².

At t = 0.250 s, after 16 steps, the centre speed is 0.24995 m/s and the rate is 0.0070 m/s².

At t = 0.500 s, after 32 steps, the rate falls to 7 × 10⁻⁶ m/s², and the steady flag is on. The first steady time is 0.5 s, the time step's granularity; the fine grid's is 0.34 s.

At t = 1.500 s, after 96 steps, the fluxes in and out are both 0.1875 m²/s.

### What it shows

On four places the walled scheme is a coarse one: its centreline differs from the continuum parabola by a sixteenth of the centre speed, and its flux by an eighth. The error is second order, so halving h cuts both by four: the comparison with CHANNEL_POISEUILLE and CHANNEL_POISEUILLE_FINE gives the observed order 2 exactly. The outflow still carries the flux in, to 10⁻⁷ of it. The largest divergence of the faces over the whole run is below 1 × 10⁻⁶ s⁻¹, at the solver's residual.

### Try

[The channel on 8 places across](preset:CHANNEL_POISEUILLE); [the channel on 16 places across](preset:CHANNEL_POISEUILLE_FINE).

### Build it yourself

```python
scene.add_flow("Channel, 4 places across", kind="channel", n=4, nu=0.5)
scene.stop_at_time(decimal("1.5", SECOND))
```
