### The question

A ray of light through a slit draws a sharp shadow: the screen behind holds light exactly where straight lines from the source pass the edges. How narrow can the slit become before the picture fails, and what does the wave theory put in its place?

### The calculator's answer

The ray model is the wave's limit at short wavelength, valid where the Fresnel number F = (a/2)²/(λ z), for a slit of width a at a distance z, is large (A11.60). Each ray carries a blur, the first dark fringe of the slit's Fraunhofer pattern, λ z/a (an estimate; the bound is unproven). With λ = 0.5 µm and z = 50 µm, that is 100 wavelengths, three slits give:

| Slit | Width | F | Blur λ z/a |
|---|---|---|---|
| 60 wavelengths | 30 µm | 9 | 0.833 µm |
| 20 wavelengths | 10 µm | 1 | 2.5 µm |
| 3 wavelengths | 1.5 µm | 0.0225 | 16.67 µm |

The wave is computed by the Rayleigh–Sommerfeld integral of the slit's opening (A11.70), exact once k z is 50 or more (A11.83); here it is 628. The slit passes a power equal to its width times the open wave's intensity, so the share of the power inside the geometric image |y| < a/2 is the integral of the intensity there over a. The integral is taken by the trapezoid rule on the curve's samples, its error estimated from the rule at every second sample.

### In the scene

One wave bench, "Slit narrowed", with three experiments, one for each slit, each with a screen reaching 100 µm either side of the axis. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop. Each plot shows the wave's intensity over the open wave's, with the ray model's sharp shadow dashed.

### Look

At t = 0 s, the 60-wavelength slit's curve fills its dashed box with fringes at the edges. The 20-wavelength curve rounds off. The 3-wavelength curve is a low hump much wider than its box.

At t = 0.002 s, the scene stops. The share of the power inside the geometric image is 0.939 ± 0.01 for the wide slit, 0.872 ± 0.05 for the middle one and 0.0896 ± 0.0003 for the narrow one, estimates from the trapezoid rule. Widened by the blur, the image holds 0.951 ± 0.004, 0.945 ± 0.03 and 0.9026 ± 0.0001. The last agrees with the Fraunhofer limit, where the first dark fringe encloses 0.9028 of the power of a slit. No evidence row stands here: the scene compares two models, with no measurement beside them.

### What it shows

At a Fresnel number of 9 the sharp shadow holds 94 percent of the light and the rays serve; at 1 it holds 87 percent and its edges are fringes; at 0.0225 it holds 9 percent, and the declared blur, 16.7 µm, is eleven times the slit's width. The blur keeps the claim honest: with it the rays' range holds 90 percent or more of the power at every width. Once the blur exceeds the slit, the range is a statement that the light went somewhere within a few slit widths, with a shadow no longer sharp.

### Try

Click the plots to place the probes. At the geometric edge the wide slit reads 0.2517, a quarter of the open wave's intensity, as a straight edge gives; the middle slit reads 0.1924 at 5 µm, and the narrow one 0.0893 at 0.75 µm. On the axis they read 1.2157, 1.5803 and 0.0899. Add a slit of one wavelength on the same bench: the geometric image holds 0.0100 of its power, and the blur, 50 µm, holds 0.880.

### Build it yourself

```python
from simulation.presets.tier11d_bench import m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Slit narrowed")
for width in ("60", "20", "3"):
    scene.add_slit("Slit narrowed", f"Slit of {width} wavelengths", m(f"{float(width) * 0.5e-6}"),
                   m("0.5e-6"), m("50e-6"), m("100e-6"))
```

### Sources

M. Born and E. Wolf, *Principles of Optics*, 7th ed., ch. 8. MIT 8.03 (Lewin), Fall 2004, Lecture 21.
