### The question

The spec ends Tier 12 with an electron pushed by a strong field until, in Newton's mechanics, it passes the speed of light with no warning. Give it Einstein's mechanics: a field of 1 MV/m pushes it from rest for 1 m. How fast does it leave?

### The calculator's answer

The force is e E = 1.602177 × 10⁻¹³ N, held constant. A force changes the momentum, F = dp/dt, so p = e E t grows in a straight line, and so does the proper velocity u = p/m. The speed is v = u/√(1 + u²/c²), below c at every u. After 1 m the work e E × 1 m = 1 MeV is the kinetic energy (γ − 1) m c², so γ = 1 + 1/0.51099895 = 2.95695 and v = 0.941079 c. The closed form of a constant force puts the electron at 1 m at 4.74318 ns.

### In the scene

A relativistic scene in a plane, stepped every 10 ps. The electron starts at rest; a named force "e E" of 1.602177 × 10⁻¹³ N acts along x. A watch asks when it reaches x = 1 m, and the scene stops there.

### Look

At t = 4.75 ns s, the watch's event, validated: its window holds the calculator's 4.74318 ns. The electron is at 1.00192 m with β = 0.941234, γ = 2.96072: the step ends 1.9 mm past the plate. Its own clock reads 2.98077 ns, 1.76923 ns behind the scene's.

Each step moves the electron along the exact motion of the force held through the step (A13.7), so the step adds rounding alone, and the run's ranges stay within 10⁻⁸ of the values.

### What it shows

The same push that Newton turns into 1.98 c leaves the electron at 0.941 c. The momentum grows as Newton says; the speed is the momentum divided by γ m.

### Try

Load [Galileo's universe](preset:GALILEOS_UNIVERSE) for Newton's run. Set the force ten times stronger: the electron leaves at 0.998818 c, with 10 MeV.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-11", SECOND))
scene.set_relativity(True)
electron = scene.add_body("Electron", Vector2(ZERO, ZERO), STILL, ELECTRON_MASS)
scene.set_force(
    electron.id, "e E", Vector2(ELEMENTARY_CHARGE * FIELD, 0.0 * (ELEMENTARY_CHARGE * FIELD))
)
out = scene.watch_position(electron.id, decimal("1", METRE), axis=0)
scene.stop_when(out)
```

### Sources

The spec's Tier 12 trigger; MIT 8.20, relativistic dynamics; Rindler, Relativity: Special, General and Cosmological, section 3.8 (hyperbolic motion).
