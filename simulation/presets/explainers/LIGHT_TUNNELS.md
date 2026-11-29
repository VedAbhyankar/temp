### The question

Light in glass that meets the air at more than the critical angle is reflected wholly: Snell's law gives no ray in the air, since n sin θ would exceed 1. Bring a second block of glass up to the first, with a gap of air between them. Does any light cross a gap where no ray can go, and how much, as the gap widens?

### The calculator's answer

Past the critical angle, asin(n_air/n) = 41.1067° for N-BK7 in air at 500 nm, the field in the air does not travel. It decays along the normal with the decay constant

  κ = (2π/λ) √(n² sin²θ − n_air²),

so the amplitude falls e-fold over 1/κ. At θ = 45°, n = 1.5214 and n_air = 1.000274 this is 200.96 nm ± 0.0005. A second block a distance d away takes up the decaying field, and for s-light the share crossing is

  T = 1 / (1 + ((k₁² + κ²)/(2 k₁ κ))² sinh²(κ d)),

with k₁ = (2π/λ) n cos θ the wavenumber along the normal in the glass: the formula of a particle tunnelling through a barrier. The layer matrix gives the same share by another road (A11.68). The ray model gives 0 for every gap. The call is refused short of the critical angle (A11.83).

### In the scene

One wave bench, "Frustrated reflection", with one experiment, "Two blocks of N-BK7": s-light of 500 nm at 45° inside the glass, a gap of air whose width runs from 0 to 600 nm along the plot, and three gaps read: 100, 200 and 500 nm. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop.

### Look

At t = 0 s, the curve starts at 1 where the blocks touch and falls steeply, then flattens toward zero over about 600 nm.

At t = 0.002 s, the scene stops. The shares crossing are 0.6099965 ± 3 × 10⁻⁶ at 100 nm, 0.2355887 ± 2 × 10⁻⁶ at 200 nm and 0.01162792 ± 2 × 10⁻⁷ at 500 nm by the closed form; the layer matrix gives the same figures with wider ranges, ± 2 × 10⁻⁵, ± 1 × 10⁻⁵ and ± 1 × 10⁻⁶. The ray model gives 0 at each. No evidence row stands here: the experiment compares two calculations, with no measurement beside them (the frustrated reflection of the older literature is untraced, docs/project/sources/TO_READ.md).

### What it shows

Once κ d is large the share falls as e^(−2κd): the power drops e-fold over 100.5 nm of gap. Light crosses a gap of a fifth of a wavelength with 61 percent of its power, and a gap of one wavelength with 1.2 percent. The same mathematics gives the quantum particle's passage through a barrier its energy forbids: the field in the barrier decays, and a second region within its reach takes it up.

### Try

Click the plot to place the probe. It reads 1 at 0 nm, 0.869309 at 50 nm and 0.0860838 at 300 nm. Add a gap experiment of another name at 41.5° (0.7243 rad), just past the critical angle: the field falls e-fold only over 633.95 nm ± 0.02 and 0.65382 ± 2 × 10⁻⁵ crosses a gap of 100 nm. At 60° it falls over 92.79 nm and 0.3688503 crosses 100 nm. At 30°, short of the critical angle, the call is refused: the light crosses by rays.

### Build it yourself

```python
from simulation.presets.tier11d_bench import d, m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Frustrated reflection")
scene.add_gap("Frustrated reflection", "Two blocks of N-BK7", "N-BK7", "air",
              d("0.7853981633974483"), m("500e-9"), (m("100e-9"), m("200e-9"), m("500e-9")),
              m("600e-9"))
```

### Sources

SCHOTT, N-BK7 (D11d.6). Stone and Zimmerman, NIST, the modified Edlén equation (D11d.9). MIT 8.03 (Lewin), Fall 2004, Lecture 18. J. D. Jackson, *Classical Electrodynamics*, ch. 7.
