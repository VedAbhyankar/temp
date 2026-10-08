### The question

Perrin's student Chaudesaigues followed 50 gamboge grains of radius 0.212 µm in water at 17 °C, marking each every 30 s for two minutes, and measured only the projection of each displacement on one horizontal axis. A grain that moved in straight lines would go four times as far in twice the time; a grain kicked at random goes √2 times as far. Which is it, and does the size of the projection match Einstein's number?

### The calculator's answer

On one axis the mean square displacement is ⟨x²⟩ = 2 D t, D = k T / (6π η a) (A12.86). With Chaudesaigues's water, η = 0.011 poise = 1.1 × 10⁻³ Pa s, at 290.15 K:

    D = (1.380649 × 10⁻²³ × 290.15) / (6π × 1.1 × 10⁻³ × 0.212 × 10⁻⁶) = 9.113 × 10⁻¹³ m²/s,
    ⟨x²⟩ = 2 D t = 54.68 µm² at 30 s, 218.7 µm² at 120 s.

The square grows in proportion to t. The grain's memory, τ = m/ζ = 1.1 × 10⁻⁸ s, and the water's, ρ a²/η = 4 × 10⁻⁸ s, are each 10⁻⁹ of the interval, so the walk departs from Newton's law by 4 parts in 10⁵ (A12.87). The projections themselves have Gauss's spread: the share of |x| below X is erf(X/√(2⟨x²⟩)).

### In the scene

A line holds 2000 grains, each marked every 30 s up to 120 s (A12.89). The upper plot is the mean square distance from the start; it climbs as a straight line through 54.7, 109.4, 164.0 and 218.7 µm².

### Look

At t = 30 s, the mean square projection is 53.08 ± 1.7 µm² against 54.68: 0.93 standard errors, agrees. The sizes |x| in bins of 1.7 µm, Chaudesaigues's bins, hold 441, 341, 326, 270, 218, 145, 103, 71 and 85 against 394.8, 371.0, 327.6, 271.9, 212.0, 155.4, 107.0, 69.2 and 91.0: chi-squared 9.30 on 8 degrees, agrees.

At t = 120 s, the distance from the start has a mean square of 208.8 µm², 3.93 times its value at 30 s, where straight flight would give 16. All 8000 projections give ⟨x²⟩ = 53.90 ± 0.88 µm² a step, and N_A = 6.11 ± 0.10 × 10²³.

#### Chaudesaigues's grains

His first series gives ξ² = 50.2 µm² at 30 s (Perrin 1909, p. 60), from 221 projections; their mean square has a spread of √(2/221) = 9.5 percent, 4.8 µm². Einstein's 54.68 µm² lies 0.93 of it away, and agrees. His 221 projections in their bins agree with Gauss's law of their own spread: chi-squared 13.7 on 8 degrees, tail 0.09.

### What it shows

The distance grows as the square root of the time, the mark of a walk of independent steps: Einstein's prediction, which Chaudesaigues's measurements confirmed in 1908. The size of the step, set by k T, η and a with no free number, agrees with his. A line is the simplest case of the law: each axis of a plane or of space walks the same way, independently.

### Try

[Perrin's grains in the plane](preset:PERRINS_RINGS); [in space](preset:BROWNIAN_GRAINS_IN_SPACE).

### Build it yourself

```python
scene.set_axes(1)
scene.set_step_size(INTERVAL)
scene.add_brownian_grains("Gamboge, 0.212 um", 2000, decimal("0.212e-6", METRE),
                          decimal("290.15", KELVIN), decimal("1.1e-3", PASCAL_SECOND),
                          INTERVAL, axes=1, seed=2)
scene.stop_at_time(decimal("120", SECOND))
```

with `INTERVAL = decimal("30", SECOND)`.

### Sources

J. Perrin, *Annales de chimie et de physique* (8) 18, 5 (1909), translated by F. Soddy (1910), §29 and §31, pp. 60, 61 and 65. A. Einstein, *Annalen der Physik* 17, 549 (1905). Feynman, *Lectures on Physics* I, ch. 41.
