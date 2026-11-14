### The question

Throw a tennis racket up spinning about the axis that lies across its strings, its face toward you, and catch it: the face comes down turned away, every time. Spun about its handle, or about the axis through its face, it comes down as it went up. Nothing pushes on it in the air. What turns it over?

### The calculator's answer

The racket is a solid ellipsoid of 0.3 kg with semi-axes 0.34 m along the handle, 0.14 m across the strings and 0.012 m through the face (chosen figures). Its principal moments, m (b² + c²)/5 and its kin (A6.15), are

I₁ = 0.00118464, I₂ = 0.00694464, I₃ = 0.008112 kg m²,

least about the handle, greatest through the face, and the axis across the strings in the middle. With no torque Euler's equations, I ω̇ = −ω × (I ω), keep two things (A6.16): the angular momentum L in space and the energy ½ ω · I ω. Seen from the racket, the tip of L runs on the sphere |L| = const and the energy's ellipsoid at once, along their curve of meeting, the polhode. Jacobi solved the equations with elliptic functions; ω₂ ∝ sn(p t, k), which changes sign every half period, and the period is

T = 4 K(k) / p = 2π / (p M(1, k′)),

where M is the arithmetic-geometric mean of 1 and k′ (A6.20). For the spin of 2 turns a second, 12.5664 rad/s about the middle axis, with 0.125664 rad/s about the handle as the hand's slip, the calculator gives T = 2.27758713 ± 1.1 × 10⁻¹³ s. A slip about the middle axis grows at first as e^{λt}, λ = Ω √((I₂ − I₁)(I₃ − I₂)/(I₁ I₃)) = 10.5115 s⁻¹.

### In the scene

One body in space, its centre fixed, stepped by Runge and Kutta every 1 ms (A6.18), sampled every 10 ms. Its angular momentum and energy are checked against their start after every step (A6.21).

At t = 0.569 s, the spin about the strings' axis passes through zero, at 0.56939 ± 0.01 s by the line between two samples. The sample at 0.57 s reads ω = (12.4903, −0.0797, −10.6020) rad/s: the racket turns about an axis between its handle and the normal to its face, and L = I ω keeps its size, 0.087269 kg m²/s, now carried mostly about the face's normal, I₃ ω₃.

At t = 1.14 s, ω = (0.125674, −12.5664, 0.00135) rad/s: the spin about the strings' axis has the same size and the opposite sign. The face has turned over. Half the calculator's period is 1.13879 s.

At t = 4 s, the spin has changed sign four times, at 0.5694, 1.7082, 2.8470 and 3.9858 s. Their spacing gives the period 2.27758743 ± 0.013 s, beside the calculator's 2.27758713 s. L reads (0.000148866273, 0.08726892, −3.6 × 10⁻¹¹) kg m²/s against (0.000148866253, 0.08726892, 0) at the start; the energy 0.54833615 J, unchanged.

### What it shows

The flip is free motion. The angular momentum stays fixed in space while the racket turns over around it, because the polhode through the middle axis runs to the far side of the body before it returns. About the least and the greatest axes the polhodes are small loops, and a slip stays small ([Poinsot's polhodes](preset:POINSOT_CONSTRUCTION)).

### Try

Load the preset and change the slip about the handle from 1 % to 0.1 %: the flips come later and farther apart, since the period grows as the log of 1/k′. Put the whole spin on the handle or on the face's axis: the spin stays put.

### Build it yourself

```python
def tennis_racket_flip(scene):
    scene.set_step_size(decimal("0.01", SECOND))
    turns = decimal("2", DIMENSIONLESS) * 2.0 * math.pi  # two turns a second, in rad
    scene.add_body_in_space(
        "Racket", decimal("0.3", KILOGRAM), None, _spin(turns * 0.01, turns, 0.0 * turns),
        decimal("0.001", SECOND), shape=_racket_shape(), watch="flip")
    scene.stop_at_time(decimal("4", SECOND))
```

### Sources

L. Euler, "Du mouvement de rotation des corps solides autour d'un axe variable", *Mémoires de l'Académie des sciences de Berlin* 14, 154-193 (1765). L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed., §37, the asymmetrical top. The racket's sizes are chosen.
