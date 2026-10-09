**The question.** Two coaxial coils make a magnetic field that is weak between them and strong at each coil. A proton launched at the middle with a pitch angle of 45° to the axis and another at 25°, each at 10⁵ m/s: which is held, which leaks out through a coil, and what stays the same along the way?

**The calculator's answer.** Two coils of radius a = 0.5 m carrying I = 150 kA, their centres 2 × 0.8577 m = 2 × 1.7154 a apart, make on the axis B(z) = (μ₀ I a²/2) [(a² + (z − d)²)^(−3/2) + (a² + (z + d)²)^(−3/2)], d = 0.8577 m (A11.9, A11.10). At the middle B₀ = 0.0481568 T; in the plane of a coil B = 0.192626 T, and the axis's greatest field, B_max = 0.192636 T, lies 3 mm inside that plane, at z = ±0.8547 m, where the far coil's field still falls toward the near one. The mirror ratio B_max/B₀ is 4.00018, close to 4 by the choice of d. A charge whose gyration is fast beside the field's change keeps μ = m v⊥²/(2B) (Jackson ch. 12), and v is kept (A11.6), so v⊥² = v² B/B₀ sin²α₀ at every place: v⊥ grows with B until it equals v, where v∥ = 0 and the charge turns back at B = B₀/sin²α₀ (closed_form.mirror_turning_field). For 45° that is 2 B₀, at z = 0.44992 m on the axis. A charge reaches the coil only if sin²α₀ < B₀/B_max = 1/4.00018, that is α₀ below the loss cone asin(√(B₀/B_max)) = 29.9993° (closed_form.loss_cone). So 45° is trapped and 25° leaks. The gyroradius at the middle is m v⊥/(q B₀) = 1.5329 cm for the first and 0.9162 cm for the second, against a = 50 cm: 3.1% and 1.8% of the coil, the smallness the invariance asks. The proton circles at Ω = q B₀/m = 4.61286 × 10⁶ rad/s, a turn in 1.3621 μs. The step is 10 ns, Ω dt = 0.0461 at the middle (A11.12).

**In the scene.** A scene in space (a loop in a flat scene is refused its axis, A11.7). Two **Coil** loops with their axes along z, the field of each by the elliptic integrals K and E (A11.10). Two protons start in the plane z = 0 a gyroradius to the left of the axis, so their guiding centres lie on it, each moving along +y with v⊥ and along +z with v∥: **Trapped, 45°** at (−1.5329 cm, 0, 0) with (0, 70710.7, 70710.7) m/s and **Leaking, 25°** at (−0.91617 cm, 0, 0) with (0, 42261.8, 90630.8) m/s. Their Coulomb push is off (the two pass 2 cm apart, a source of noise beside what the scene shows). The run stops after 1900 steps, 19 μs.

**Look.**

*t = 0.* Both speeds read 100000 m/s. The field at the first proton's place is 0.048133 T (0.05% under B₀, because it sits 1.5 cm off the axis). Its μ = 8.68745 × 10⁻¹⁷ J/T; the second's is 3.10229 × 10⁻¹⁷ J/T.

*t = 1e-5.* The trapped proton is at z = 0.44923 m with v∥ = −3994 m/s: it has turned, at the z where the axis field is 2 B₀ (0.44992 m), where v⊥ = 99920 m/s, within 0.1% of v. Its μ reads 8.68545 × 10⁻¹⁷ J/T, 2.3 × 10⁻⁴ under its start. The leaking proton is at z = 0.7767 m, still moving along +z at 55674 m/s, and B at its place is 0.1860 T.

*t = 1.9e-5.* The trapped proton is back at z = 0.0254 m moving along −z at 70615 m/s: one half of a bounce, 19 μs, there and back to the middle. The leaking proton has passed the coil plane (z = 0.8577 m, near 11.5 μs) and is at z = 1.369 m with v∥ = 86816 m/s, drawn out through the neck. μ over the whole run stays within 2.4 × 10⁻⁴ of its start for the first (8.68545 to 8.68750 × 10⁻¹⁷ J/T) and within 1.2 × 10⁻⁴ for the second (3.10193 to 3.10229 × 10⁻¹⁷ J/T). The positions' ranges read 4 × 10⁻⁷ m at the end, the proven error of the step (A11.12).

**What it shows.** A charge is not pushed along the field but turned about it, and where the field strengthens it is turned more, its motion across the field growing at the expense of its motion along it: a magnetic mirror. The mirror needs only the field's shape and the invariance of μ, and the loss cone is a number of the geometry alone, 30°, whatever the speed or the mass. The same bottle held the plasma of early fusion experiments, and the same field shape holds the protons and electrons of the Earth's radiation belts. The invariance is adiabatic: μ is not exactly conserved, and its wobble, 2.4 × 10⁻⁴, is the ratio of the gyroradius to the length over which B changes. The Laws table promises energy: no magnetic force does work (A11.6).

**Try.** Launch at 30° (v⊥ = 50000 m/s): it sits 0.0007° outside the loss cone's edge, 29.9993°, inside the invariance's wobble of 2.4 × 10⁻⁴, and the theory does not say whether it leaves. Halve the current: B and Ω halve, the gyroradii double, and the guiding centres, now off the axis by half a gyroradius, still turn at z = 0.4499 m, the field's shape being the same. Bring the coils to 0.25 m either side of the middle (Helmholtz's separation, a): the field at a coil is 0.946 of the middle's, the mirror ratio is below 1, and there is no bottle.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("1e-8", SECOND))  # Omega dt = 0.0461 at the middle
scene.set_electrostatics(False)  # the two protons pass one at a time
for name, z in (("Coil 1", "-0.8577"), ("Coil 2", "0.8577")):  # 1.7154 a either side
    scene.add_loop(name, _place("0", "0", z), decimal("0.5", M), decimal("150000", AMPERE),
                   _place("0", "0", "1"))  # fmt: skip
trapped = scene.add_body("Trapped, 45°", _place("-0.015329", "0", "0"),
                         _speed("0", "70710.678", "70710.678"), PROTON_MASS)  # fmt: skip
leaking = scene.add_body("Leaking, 25°", _place("-0.0091617", "0", "0"),
                         _speed("0", "42261.826", "90630.779"), PROTON_MASS)  # fmt: skip
scene.set_charge(trapped.id, ELEMENTARY_CHARGE)
scene.set_charge(leaking.id, ELEMENTARY_CHARGE)
scene.stop_at_time(decimal("1.9e-5", SECOND))  # 1900 steps
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 13 (moving charges in magnetic fields), Lecture 19 (the aurora borealis). J. D. Jackson, *Classical Electrodynamics*, 3rd ed., ch. 12 (motion in slowly varying fields, the adiabatic invariant and the magnetic mirror). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29. M. Abramowitz and I. A. Stegun, *Handbook of Mathematical Functions* (1964), §17.6 (K and E).
