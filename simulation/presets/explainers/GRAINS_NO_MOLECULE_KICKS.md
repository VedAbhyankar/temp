### The question

A grain of gamboge holds its share of heat, ½ k T an axis, whatever the liquid does. Suppose the water's molecules passed through it: no kick and no drag. How far would the grain go, and what would Einstein's relation read from it?

### The calculator's answer

With nothing to touch it, the grain keeps its velocity forever: Newton's first law. Its velocity is drawn at T, each axis Gaussian of spread √(k T / m) (A12.90 bent). A grain of radius 0.367 µm and density 1200 kg/m³ has m = 4/3 π a³ ρ = 2.485 × 10⁻¹⁶ kg, so

    √(k T / m) = √(1.380649 × 10⁻²³ × 293.15 / 2.485 × 10⁻¹⁶) = 4.04 mm/s an axis,

and in 30 s it flies 12.1 cm an axis, root mean square. The distance grows in proportion to t, and its mean square as t².

### In the scene

Perrin's 500 grains, marked every 30 s for 300 s, in a universe whose liquid kicks nothing (A12.90 bent).

### Look

At t = 30 s, the mean square projection is 1.577 × 10¹⁰ ± 0.072 × 10¹⁰ µm², a root mean square of 12.6 cm against 12.1 predicted. Einstein's walk predicted 35.10 µm²: the run is 22 standard errors away, and disagrees. N_A read from it is 1.3 × 10¹⁵ a mole, eight orders of magnitude short. Every grain lies beyond the last ring.

At t = 90 s, the mean square distance is 9 times its value at 30 s: 3 times the time, 9 times the square.

At t = 300 s, each grain is about 1.8 m from where it started, out of any microscope's field.

### What it shows

The walk is the liquid's work. The kicks spread a grain out as the square root of time; the drag takes back each velocity within 3.6 × 10⁻⁸ s, so the grain never keeps one. Remove both and the grain flies straight like a molecule of a dilute gas. Perrin's slow wandering of a few micrometres is the signature of a liquid made of molecules.

### Try

[Perrin's grains, kicked](preset:PERRINS_RINGS); [a gas whose molecules never meet](preset:MOLECULES_NEVER_MEET).

### Build it yourself

```python
scene.bend("A12.90", False)
scene.set_step_size(decimal("30", SECOND))
scene.add_brownian_grains("Grains no molecule kicks", 500, decimal("0.367e-6", METRE),
                          decimal("293.15", KELVIN), decimal("1.0e-3", PASCAL_SECOND),
                          decimal("30", SECOND), axes=2, seed=1)
scene.stop_at_time(decimal("300", SECOND))
```

### Sources

A. Einstein, *Annalen der Physik* 17, 549 (1905). P. Langevin, *Comptes rendus* 146, 530 (1908). Feynman, *Lectures on Physics* I, ch. 41.
