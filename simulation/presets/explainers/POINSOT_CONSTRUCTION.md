### The question

In 1834 Louis Poinsot read to the Académie des sciences a picture of a free body's turning that needs no equations solved: the angular momentum, seen from the body, runs along curves fixed by two kept quantities. Which spins stay near their axis, and which wander?

### The calculator's answer

Three bodies of moments 1, 2 and 3 kg m², with |L| = 1, 0.99945 and 1 kg m²/s: the middle body's start, L = (0.03, 0.999, 0) kg m²/s, sets its size at √(0.03² + 0.999²) = 0.99945. With no torque, L is fixed in space and the energy E is kept (A6.16). Seen from the body, L's tip lies on the sphere L₁² + L₂² + L₃² = |L|² and on the ellipsoid L₁²/I₁ + L₂²/I₂ + L₃²/I₃ = 2E, so it runs along their meeting, a polhode. For L²/(2E) between I₁ and I₂ the polhode loops round axis 1; between I₂ and I₃, round axis 3; at I₂ exactly it is the separatrix, through the middle axis. The period of each loop is 4 K(k)/p (A6.20):

- near the least axis, ω = (0.95, 0, 0.104083) rad/s: T = 11.5608496 ± 3.9 × 10⁻⁸ s;
- near the middle axis, ω = (0.03, 0.4995, 0) rad/s: T = 58.197261 ± 2 × 10⁻⁷ s;
- near the greatest axis, ω = (0, 0.15, 0.317980) rad/s: T = 19.4078238 ± 6.4 × 10⁻⁸ s.

### In the scene

Three bodies in space, each stepped every 50 ms and sampled every 50 ms for 70 s, each checked after every step to keep its L and its energy (A6.21).

At t = 70 s, each period read from the sign changes of ω₂ in the run: 11.5608498 ± 0.018 s, 58.1972608 ± 0.2 s and 19.4078238 ± 0.033 s, each beside the calculator's. The body near the middle axis keeps L = (0.030000004, 0.999, 3.2 × 10⁻⁹) kg m²/s against (0.03, 0.999, 0) at the start: its size stays 0.99945 to 4 × 10⁻⁹, the size its start gave it. The body near the greatest axis keeps L = (−9.2 × 10⁻¹⁰, 0.3, 0.953939202) kg m²/s against (0, 0.3, 0.953939201).

### What it shows

Near the least and the greatest axes the polhodes are small loops, and the spin keeps close to its axis. The polhode through a start near the middle axis runs to the other side of the body, and its period, 58.2 s, is five times the least axis's: near the separatrix the period grows without bound. The racket's flip is this ([A racket flips over its middle axis](preset:TENNIS_RACKET_FLIP)).

### Try

Move the middle body's start closer to its axis, ω₁ from 0.03 to 0.003 rad/s: its period grows by about 4 K(k)/p's logarithm, a few tens of seconds.

### Build it yourself

```python
def poinsot_construction(scene):
    scene.set_step_size(decimal("0.05", SECOND))
    moments = tuple(decimal(k, KILOGRAM_METRE_SQUARED) for k in ("1", "2", "3"))
    starts = {...}  # the three spins listed above
    for name, (w1, w2, w3) in starts.items():
        scene.add_body_in_space(name, decimal("1", KILOGRAM), moments,
                                _spin(Quantity(w1), Quantity(w2), Quantity(w3)),
                                decimal("0.05", SECOND), watch="flip")
    scene.stop_at_time(decimal("70", SECOND))
```

### Sources

L. Poinsot, *Théorie nouvelle de la rotation des corps* (Paris, Bachelier, 1834; read in the printing of 1851). Landau and Lifshitz, *Mechanics*, 3rd ed., §37. Goldstein, Poole and Safko, *Classical Mechanics*, 3rd ed., ch. 5.
