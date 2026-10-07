**The question.** Perrin saw his grains through a microscope, in a plane. The grains themselves wander in space. What changes with the third axis, and what stays?

**The calculator's answer.** Each axis walks on its own, with mean square 2 D t (A12.86, A12.87); the three add, so ⟨r²⟩ = 6 D t. With D = 5.851 × 10⁻¹³ m²/s, the 0.367 µm grain in water at 293.15 K, ⟨r²⟩ = 105.3 µm² at 30 s. The length r has the distribution of Maxwell's speeds: its share within R is P(3/2, R²/2σ²), σ² = 2 D t, and its mean is √(8/3π) = 0.9213 of its root mean square, where a plane's is √π/2 = 0.8862 and a line's √(2/π) = 0.7979. More axes push the lengths outward from the origin: in space few displacements are short, since the room within a small sphere grows as R³.

**In the scene.** 1000 grains in space, marked every 30 s for 300 s (A12.89). The sandbox draws their projection on the plane of x and y; the readings are of all three axes.

**Look.**

*t = 30 s.* The mean square distance is 103.97 µm² against 105.3; each axis's mean square 34.66 ± 0.85 µm² against 35.10, 0.53 standard errors, agrees. The rings, each a quarter of √3 σ wide, hold 16, 113, 240, 237, 197, 131, 45, 18 and 3 against 20.4, 118.2, 221.7, 248.1, 195.5, 115.9, 53.4, 19.5 and 7.4: chi-squared 9.23 on 8 degrees, agrees. Few lengths are short: the first ring holds 2 percent of them, where in a plane it holds 6.

*t = 300 s.* 10 000 displacements: each axis's mean square 35.20 ± 0.29 µm², 0.32 standard errors from 35.10; N_A = 6.007 ± 0.049 × 10²³ against 6.022; the rings' chi-squared 2.20 on 8 degrees.

**What it shows.** Einstein's relation is a law of each axis: the count of atoms read from a line, a plane or space is the same. What the number of axes changes is the shape of the distance's distribution, the same shape Maxwell's speeds take in that many axes. A microscope's projection on a plane loses one axis and keeps the law, which is why Perrin's plane drawings counted the atoms of a three-axis world.

**Try.** [Perrin's grains in the plane](preset:PERRINS_RINGS); [on a line](preset:CHAUDESAIGUES_ON_A_LINE).

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(INTERVAL)
scene.add_brownian_grains("Gamboge in space", 1000, decimal("0.367e-6", METRE),
                          decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                          INTERVAL, axes=3, seed=3)
scene.stop_at_time(decimal("300", SECOND))
```

with `INTERVAL = decimal("30", SECOND)`.

**Sources.** A. Einstein, *Annalen der Physik* 17, 549 (1905). J. Perrin, *Atoms*, translated by D. Ll. Hammick (1916), §73. Feynman, *Lectures on Physics* I, ch. 6 (the random walk) and ch. 41.
