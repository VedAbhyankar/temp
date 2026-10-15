### The question

Two bodies of 1 kg, each carrying +1 μC, sit 1 m apart at rest. How hard do they push each other, and how fast are they moving once they have parted?

### The calculator's answer

Coulomb's law gives each a push of F = k q²/r² along the line between them, k = 8.98755178618 × 10⁹ N m²/C² (A11.2, from μ₀ of CODATA 2022): F = 8.98755 × 10⁻³ N = 8.98755 mN, equal and opposite (A11.3). Their Coulomb energy is k q²/r = 8.98755 mJ. Nothing else acts, so momentum stays zero and the energy stays 8.98755 mJ. Far apart, the energy is all kinetic, shared equally: ½ m v² = 4.49378 mJ each, v = 9.4803 cm/s. At a separation r, each moves at v(r) = √(k q² (1/r₀ − 1/r)/m), r₀ = 1 m.

### In the scene

A flat scene stepped by Boris every 0.01 s (A11.12); no magnetic field acts, so each step is a leapfrog kick, drift and kick. The two bodies are Left, +1 μC at (−0.5, 0) m and Right, +1 μC at (0.5, 0) m. The run stops at 10 s.

### Look

At t = 0 s, the charges panel reads the push on the right body as (8.98755 ± 4.1 × 10⁻¹²) mN along +x, and on the left the same along −x. The energy reads 8.98755 mJ, all of it Coulomb energy.

At t = 0.01 s, each body moves at 8.98754 × 10⁻⁵ m/s: the push over the mass, times the step.

At t = 10 s, the bodies are at ±0.864246 m, 1.728492 m apart, each moving at 6.1546 cm/s. The calculator's v(1.728492 m) is √(8.98755 × 10⁻³ × (1 − 0.578539)) = 6.1546 cm/s. The kinetic energy, 2 × ½ × 1 × 0.061546² = 3.7879 mJ, and the Coulomb energy, 8.98755 mJ/1.728492 = 5.1997 mJ, sum to 8.98755 mJ, as the scene's energy reads (± 1.3 × 10⁻⁹ J). The momentum reads (0 ± 1.3 × 10⁻⁸) kg m/s.

### What it shows

Coulomb's push is gravitation's pull with the sign turned: two equal and opposite forces along one line, falling as 1/r², from an energy k q₁ q₂/r. The pair keeps its momentum and its energy, the energy moving from the field's account to the bodies' motion. The parting slows as the push weakens: at 10 s the bodies have reached 65% of their final speed.

### Try

Make the right body's charge −1 μC (`scene.set_charge(right.id, decimal("-1e-6", COULOMB))`): the force reads 8.98755 mN again, now pulling, equal and opposite to rounding. The universe where like charges attract is [Like charges attract](preset:LIKE_CHARGES_ATTRACT).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
left = scene.add_body("Left, +1 μC", _place("-0.5", "0"), _speed("0", "0"),
                      decimal("1", KILOGRAM))  # fmt: skip
right = scene.add_body("Right, +1 μC", _place("0.5", "0"), _speed("0", "0"),
                       decimal("1", KILOGRAM))  # fmt: skip
scene.set_charge(left.id, decimal("1e-6", COULOMB))
scene.set_charge(right.id, decimal("1e-6", COULOMB))
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
