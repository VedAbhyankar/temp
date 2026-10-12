### The question

A drop of fluorescein is put into still water at one point. Its concentration spreads out as a Gaussian. Can the spread be followed by tracking the dye's molecules as walkers, or does the profile need a field on a grid, and which of the two reaches one percent?

### The calculator's answer

The concentration after time t from a point release of mass M is c = M exp(-x² / 4Dt) / √(4πDt), with D = 4.25 × 10⁻¹⁰ m²/s for fluorescein in water at 25 °C (Culbertson, Jacobson and Ramsey, Talanta 56, 365 (2002); the value is taken from the brief; the Crossref record confirms the citation and carries no value to check it against). Its variance is 2Dt. At 1000 s the spread is 0.92 mm and the peak is 432.7 m⁻¹ for unit mass.

A walker's place is Gaussian with the same variance. Read as a histogram of N walkers, a bin holding the fraction p of them has relative noise about 1 / √(Np), so the profile cannot be better than that in its worst bin. A grid of concentrations has no such noise: its error is the scheme's truncation error, which is second order in the spacing.

### In the scene

10 000 fluorescein walkers of radius 0.577 nm in water at 298.15 K, on one axis, each place marked every 250 s up to 1000 s (A12.89). The radius is the Stokes–Einstein radius of D, a = k T / (6π η D) with η = 0.89 mPa s. The sandbox draws the walkers; the grid's profile is not drawn yet, because the Scene has no field view. The numbers below are the engine's, from runs of the same times.

### Look

At t = 250 s the walkers' mean square distance is 2.16 × 10⁻⁷ m², and at t = 1000 s it is 8.47 × 10⁻⁷ m². At 500 s the walkers' mean square is 4.30 × 10⁻⁷ m², against 2Dt = 4.25 × 10⁻⁷ m²; at 250 s 2Dt is 2.12 × 10⁻⁷ m², at 1000 s 8.50 × 10⁻⁷ m². The walkers' profile, binned into quarter spreads over four spreads each side, has its worst bin (of those holding a tenth of the peak) off by 17.8 %, 11.5 % and 9.7 % at 250, 500 and 1000 s. The test of tier 13a uses a different sample (seed 1, 10⁴ walkers, read at 1000 s) and its worst bin is 12.1 %.

The grid, of spacing 20 µm and time step 0.4 s (r = D dt / dx² = 0.425, under the explicit bound dx²/(2D) = 0.471 s), starts from the Gaussian at 20 s and runs to each time. Against the closed form its largest error, in units of the peak, is 2.2 × 10⁻⁴, 1.1 × 10⁻⁴ and 5.8 × 10⁻⁵ at 250, 500 and 1000 s for Crank–Nicolson, and 3.4 × 10⁻⁴, 1.8 × 10⁻⁴ and 8.9 × 10⁻⁵ for the explicit scheme. The peaks are 865.4, 611.9 and 432.7 m⁻¹. Both schemes agree with the closed form to well under one percent of the peak at each time.

### What it shows

The walkers and the grid describe the same spreading law, and the mean square of each agrees with 2Dt within its sampling noise. With ten thousand walkers the worst bin stays near ten percent, so the walkers cannot give the profile to one percent; the grid's error at 1000 s is about 170 times below one percent. Following molecules is the wrong abstraction for a profile: the profile is the field, and the field is what the grid holds.

### Try

[Perrin's grains in the plane](preset:PERRINS_RINGS); [on a line](preset:CHAUDESAIGUES_ON_A_LINE).

### Build it yourself

```python
INTERVAL = decimal("250", SECOND)
scene.set_axes(1)
scene.set_step_size(INTERVAL)
scene.add_brownian_grains("Fluorescein, 0.577 nm", 10000, decimal("0.577e-9", METRE),
                          decimal("298.15", KELVIN), decimal("0.89e-3", PASCAL_SECOND),
                          INTERVAL, axes=1, seed=13)
scene.stop_at_time(decimal("1000", SECOND))
```

### Sources

Culbertson, Jacobson and Ramsey, *Talanta* 56, 365–373 (2002), doi 10.1016/s0039-9140(01)00602-6, for D (value from the brief, uncertainty not recorded). A. Fick, *Annalen der Physik und Chemie* 170, 59 (1855), for the flux law. Strang and Hancock, MIT 18.085/18.303, for the schemes.
