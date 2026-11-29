### The question

A wave between two sheets of metal must have no electric field along either sheet, since a perfect conductor holds none. A wave with its electric field along the plates, sent between plates 10 cm apart, must fit that condition at both. Which frequencies travel along the plates, how fast, and what becomes of the others?

### The calculator's answer

The field across the gap must vanish at both plates, so it fits a whole number m of half sine waves into the width a: E ∝ sin(m π y/a). The wave's wavenumber k = 2π f/c then splits into a part across the plates, m π/a, and a part along them, k_x = √(k² − (m π/a)²). Along the plates the wave travels while k_x is real, that is above the cutoff

  f_m = m c/(2a),

which is 299 792 458 m/s / 0.2 m = 1.498962 GHz for m = 1 and a = 10 cm. Above it the wave moves along the plates at the group speed c √(1 − (f_m/f)²). Below it k_x is imaginary and the wave dies along the plates, falling e-fold in c/(2π √(f_m² − f²)).

A ray reads the same result: a plane wave bounces between the plates at an angle α to their normal with cos α = f_m/f, and its progress along them is c sin α. At the cutoff cos α is 1: the ray runs straight across the gap and goes nowhere.

### In the scene

One wave bench, "Plates", with one experiment, "Two plates 10 cm apart": a separation of 0.1 m, a plot of the lowest mode's speed along the plates from 0 to 3.5 GHz, and three frequencies read: 1, 2 and 2.5 GHz. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop.

### Look

At t = 0 s, the curve lies at zero up to the cutoff, then rises steeply and flattens toward c.

At t = 0.002 s, the scene stops. The lowest cutoff is 1.498962 GHz ± 2 × 10⁻¹⁶ and the second, 2 c/(2a), 2.997925 GHz. At 1 GHz the wave dies along the plates, e-fold in 0.04272943 m, 4.3 cm, less than the plates' separation. At 2 GHz it travels at 0.6620257 c ± 6 × 10⁻¹⁶ and at 2.5 GHz at 0.8003111 c. No evidence row stands here: the figures are the closed forms (A11.76), with no measurement beside them.

### What it shows

The plates hold light of a wavelength only if it fits, as a string holds a note. Below the cutoff the wave fails to fit and the field dies away; above it the wave travels slower than light in free space, because its zigzag between the plates takes time. A guide of this kind is a high-pass filter: plates 10 cm apart pass nothing below 1.499 GHz.

### Try

Click the plot to place the probe; its place is a frequency. It reads 0 at 1 GHz, 0.349728 at 1.6 GHz and 0.903648 at 3.5 GHz. Add a second experiment with plates 5 cm apart: the cutoff doubles to 2.997925 GHz.

### Build it yourself

```python
from simulation.presets.tier11d_bench import hz, m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Plates")
scene.add_plates("Plates", "Two plates 10 cm apart", m("0.1"),
                 (hz("1e9"), hz("2e9"), hz("2.5e9")), hz("3.5e9"))
```

### Sources

J. D. Jackson, *Classical Electrodynamics*, ch. 8. CODATA 2018, the exact c (decision 10 of docs/project/plans/decisions.md).
