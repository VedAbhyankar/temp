**The question.** Can fixed charges hold another charge in a stable trap?

**The calculator's answer.** No (Earnshaw, 1842). In empty space φ obeys Laplace's equation, ∇²φ = 0, so φ has no minimum: wherever it curves up along one direction it curves down along another. At the centre of a square of four like charges, the symmetry of the square makes the curvatures along x and y equal, so φ_xx = φ_yy = −φ_zz/2. A positive probe moved in the plane returns; moved across it, it leaves, pushed twice as hard per metre. With +1 μC at (±0.1, ±0.1, 0) m and a probe of +1 nC, the stiffness in the plane is 6.354 × 10⁻³ N/m: a 1 g probe oscillates with ω = 2.5207 rad/s. Across the plane it grows as cosh(3.5650 t).

**In the scene.** A scene in space. Four fixed **Corners** of +1 μC. **Probe moved along x** starts at (1, 0, 0) mm and **Probe moved along z** at (0, 0, 1) mm, each 1 g and +1 nC, at rest. The probes feel the corners alone (`set_electrostatics(False)`). The step is 0.002 s; the run stops at 0.6 s.

**Look.**

*t = 0.* The first probe reads a force of 6.35413 μN toward the centre; the second, 12.7094 μN away from the plane: twice as hard, as Laplace's equation requires.

*t = 0.6.* The first probe has swung back to 0.0583 mm: the calculator's 1 mm × cos(2.5207 × 0.6) = 0.0584 mm. The second has left to 4.304 mm: 1 mm × cosh(3.5650 × 0.6) = 4.304 mm.

**What it shows.** A charge among fixed charges sits at a saddle at best. Matter is stable for reasons this tier lacks: charges in motion, and quantum mechanics. In a flat scene the saddle's falling direction is the one the plane hides, which is why this preset is in space; in the plane the trap seems to hold.

**Try.** Make the corners −1 μC: the in-plane probe now leaves and the cross-plane one returns.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_electrostatics(False)  # the two probes feel the corners alone
for n, (x, y) in enumerate((("0.1", "0.1"), ("-0.1", "0.1"), ("-0.1", "-0.1"),
                            ("0.1", "-0.1"))):  # fmt: skip
    scene.add_point_charge(f"Corner {n + 1}, +1 μC", _place(x, y, "0"),
                           decimal("1e-6", COULOMB))  # fmt: skip
along = scene.add_body("Probe moved along x", _place("0.001", "0", "0"),
                       _speed("0", "0", "0"), decimal("0.001", KILOGRAM))  # fmt: skip
across = scene.add_body("Probe moved along z", _place("0", "0", "0.001"),
                        _speed("0", "0", "0"), decimal("0.001", KILOGRAM))  # fmt: skip
scene.set_charge(along.id, decimal("1e-9", COULOMB))
scene.set_charge(across.id, decimal("1e-9", COULOMB))
scene.stop_at_time(decimal("0.6", SECOND))
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
