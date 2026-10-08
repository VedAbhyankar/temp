### The question

A surface of glass reflects 4.2 percent of the light that meets it at normal incidence, and a camera lens or a telescope has a dozen surfaces. A thin layer on the glass can cancel the reflection at one wavelength. How thick must it be, and what index must it have?

### The calculator's answer

A layer of index n_c on glass of index n_g, in air, reflects at its two faces with amplitudes r₁ = (1 − n_c)/(1 + n_c) and r₂ = (n_c − n_g)/(n_c + n_g), both negative, since each face leads to a denser medium. The second wave travels the layer twice, a phase 2δ with δ = 2π n_c t/λ. A quarter-wave layer, t = λ/(4 n_c), has 2δ = π, so the second wave arrives opposite to the first and the two cancel when they have equal size, r₁ = r₂, which gives

  n_c = √(n_air n_g).

For N-BK7 at 589.3 nm, with n_g = 1.516728 and air's 1.000273, that is 1.231723 ± 2 × 10⁻⁷: the scene types 1.2316, a chosen index labelled so, and a layer 119.6208 nm thick. The layer matrix gives the reflectance (A11.68). Magnesium fluoride, n = 1.377712 at 589.3 nm by Dodge's equation (D11d.11), is the common single layer: with n_c² = 1.8981, the reflectance left is ((n_c² − n_g)/(n_c² + n_g))², 0.0125 with air's index taken as 1 and 0.0124 with the scene's air.

### In the scene

One wave bench, "Coated glass", with two experiments: "Ideal coating, n = 1.2316" and "Magnesium fluoride", each a quarter-wave layer on N-BK7 thick for 589.3 nm, each plotted against the vacuum wavelength from 400 to 700 nm beside the bare glass. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop.

### Look

At t = 0 s, in both plots the bare glass lies near 0.042. The ideal layer's curve dips to zero at 589.3 nm and rises toward each side; the magnesium fluoride's dips to 0.0124 and rises less steeply.

At t = 0.002 s, the scene stops. The ideal layer reflects 9.926318 × 10⁻⁹ ± 2 × 10⁻¹¹ at 589.3 nm, against the bare glass's 0.04210164 ± 5 × 10⁻⁸; at 400 nm it reflects 0.02062843 and at 700 nm 0.002619923. Magnesium fluoride, with a layer 106.9346 nm thick, reflects 0.0124421 ± 3 × 10⁻⁸ at 589.3 nm, 0.02742778 at 400 nm and 0.01428439 at 700 nm. No evidence row stands here: the dataset holds Dodge's formula, with no measured reflectance beside it.

### What it shows

One layer cancels one wavelength exactly and trims the rest: the ideal layer cuts the reflection by a factor of four million at its wavelength, and still halves it at 400 nm and reduces it sixteen-fold at 700 nm. A real layer has the index its material has: magnesium fluoride cuts the reflection to under a third at the design wavelength and stays under two thirds across the visible band. Several layers of different index widen the band.

### Try

Click a plot to place the probe. On the magnesium fluoride it reads 0.0274278 coated and 0.0439399 bare at 400 nm, 0.0124421 and 0.0421016 at 589.3 nm, 0.0142844 and 0.0416278 at 700 nm. Add a third experiment of another name with a coating of typed index 1.5: it reflects 0.03784577 at 589.3 nm, nearly the bare glass's 0.04210164.

### Build it yourself

```python
from simulation.presets.tier11d_bench import d, m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Coated glass")
scene.add_coating("Coated glass", "Ideal coating, n = 1.2316", d("1.2316"), "N-BK7",
                  m("589.3e-9"), m("400e-9"), m("700e-9"))
scene.add_coating("Coated glass", "Magnesium fluoride", "MgF2", "N-BK7", m("589.3e-9"),
                  m("400e-9"), m("700e-9"))
```

### Sources

M. J. Dodge, *Appl. Opt.* 23, 1980 (1984), Table I (D11d.11). SCHOTT, N-BK7 (D11d.6). Stone and Zimmerman, NIST, the modified Edlén equation (D11d.9). MIT 8.03 (Lewin), Fall 2004, Lecture 20.
