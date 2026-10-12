### The question

A drop of fluorescein is put into a stream at one point and carried downstream. Does the current move the drop without changing how it spreads, and what does a grid of concentrations do with the same two effects in one step?

### The calculator's answer

With the current u along the axis and a release at the origin, the concentration is the still-water Gaussian moved downstream: c = M exp(-(x - ut)² / 4Dt) / √(4πDt), with D = 4.25 × 10⁻¹⁰ m²/s for fluorescein in water at 25 °C (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); its uncertainty is not yet recorded in `docs/DATA.md`). The centre is at ut and the variance is 2Dt, so the current changes the centre and leaves the spread alone.

The speed u = 1 mm/s is illustrative. No sourced speed for a stream is recorded yet, and the explainer makes no claim about any real river.

On a grid, the upwind step carries the dye at u exactly when the Courant number C = |u| dt / dx is one, and otherwise adds a numerical diffusion u dx (1 - C) / 2 to the physical one. At dx = 20 µm and C = 1/2 that is 5.0 × 10⁻⁹ m²/s, twelve times fluorescein's D. The split step applies one advection step and then one diffusion step in each time step.

### In the scene

10 000 fluorescein walkers of radius 0.577 nm in water at 298.15 K, on one axis, each carried by the current u = 1 mm/s and each place marked every 250 s up to 1000 s (A12.89, A13a.1.1). The walkers' own step is the still-water walk of 13a.0 with the drift added. The radius is the Stokes–Einstein radius of D, a = k T / (6π η D) with η = 0.89 mPa s. The sandbox draws the walkers; the grid is not drawn, because the Scene has no field view.

### Look

The walkers' centre, from their mean place, is at 0.2500058 m at 250 s, 0.5000131 m at 500 s and 1.0000113 m at 1000 s, each within 13 µm of ut (the walkers' sampling standard error is about 9 µm). Their mean square about that centre is 2.16 × 10⁻⁷ m² at 250 s, 4.30 × 10⁻⁷ m² at 500 s and 8.47 × 10⁻⁷ m² at 1000 s, against 2Dt = 2.12, 4.25 and 8.50 × 10⁻⁷ m².

The grid's numbers come from a shorter run, three seconds at u = 1 mm/s, the same spacing of 20 µm, which keeps the profile inside the grid. Each run takes the split step as one upwind advection and one Crank–Nicolson diffusion. At C = 1 (dt = 0.02 s) the centre is off by 5 × 10⁻¹⁵ of a place and the mass by 1.4 × 10⁻¹⁴ relative, and the variance grows by 2.55 × 10⁻⁹ m², which is 2Dt. At C = 1/2 (dt = 0.01 s) the centre is off by the same 5 × 10⁻¹⁵ of a place, the mass by 6 × 10⁻¹⁵ relative, and the variance grows by 3.255 × 10⁻⁸ m², which is 2(D + D_num)t with D_num = 5.00 × 10⁻⁹ m²/s, the estimate to four figures.

### What it shows

The current moves the walkers to ut and leaves their spread at 2Dt, as the still-water preset does. A grid at C = 1 carries the same spread as the walkers. A grid at C = 1/2 spreads the dye about thirteen times faster than the walkers, and all of the extra comes from the scheme's numerical diffusion; the molecules contribute none of it.

Splitting the two effects into one advection step and one diffusion step is a first-order approximation in general, with error (dt/2) [A, B] per step, where A = -u d/dx and B = D d²/dx². Here A and B commute, so that error vanishes in the continuum, and the grid's remaining error is the truncation of each sub-step. The walkers take both effects in one move and need no splitting at all.

### Try

[Still water](preset:DYE_SPREADS).

### Build it yourself

```python
STREAM_SPEED = decimal("1e-3", METRE_PER_SECOND)
INTERVAL = decimal("250", SECOND)
scene.set_axes(1)
scene.set_step_size(INTERVAL)
scene.add_brownian_grains("Fluorescein in a stream, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                          decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                          INTERVAL, axes=1, seed=13, drift=STREAM_SPEED)
scene.stop_at_time(decimal("1000", SECOND))
```

### Sources

Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), doi 10.1016/s0039-9140(01)00602-6, for D (uncertainty not yet recorded in `docs/DATA.md`). A. Fick, *Annalen der Physik und Chemie* 170, 59 (1855), for the flux law. Strang and Hancock, MIT 18.085/18.303, for the schemes and splitting. The current's speed is illustrative; no source is recorded for it.
