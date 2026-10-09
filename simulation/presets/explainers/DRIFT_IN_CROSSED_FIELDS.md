**The question.** An electron is released from rest where an electric field of 1000 V/m points along +y and a magnetic field of 0.01 T points out of the page. Where does it go?

**The calculator's answer.** In a frame moving at u = E × B/B² the electric field is E + u × B = 0, and only B remains: there every charge circles. So every charge, whatever its sign and mass, drifts at u = **10⁵ m/s** along +x, and circles about the moving frame at Ω = |q| B/m. Released from rest, the electron runs cycloids of height 2 m E/(|q| B²) = **0.1137 mm**, touching rest at each cusp, a period 2π m/(|q| B) = **3.5724 ns** apart. A proton in the same fields drifts the same way at the same speed on cycloids 0.2088 m high.

**In the scene.** A flat scene with the **Plates**, E = (0, 1000) V/m, and **B** = 0.01 T. The step is 2.8428 × 10⁻¹¹ s, Ω dt = 0.05 for the electron. The run stops after 377 steps, three cycloids, at 10.7174 ns.

**Look.**

*t = 0.* The electric force reads (0, −1.60218 × 10⁻¹⁶) N: the electron's charge is negative, so it starts toward −y. The magnetic force is zero at rest.

*t = 1.07174e-8.* The electron is at (1.07194 mm, −0.00036 μm), at rest within its range at the third cusp. The drift's u t = 10⁵ m/s × 10.7174 ns = 1.07174 mm; the 0.2 μm beyond it is Boris's phase lag over three turns at Ω dt = 0.05. The magnetic power reads 0 W throughout.

**What it shows.** The drift is blind to the charge and the mass: a frame moving at E/B sees no electric field. The electron's energy changes along each cycloid as it falls through the potential and climbs back, and the total, kinetic plus q φ, reads zero at each cusp.

**Try.** Make the charge +e and the mass the proton's, with the step 100 times longer: the cycloid grows to 0.2088 m and the drift stays 10⁵ m/s along +x.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("2.8428e-11", SECOND))  # Omega dt = 0.05 for the electron
electron = scene.add_body("Electron", _place("0", "0"), _speed("0", "0"), ELECTRON_MASS)
scene.set_charge(electron.id, -ELEMENTARY_CHARGE)
scene.add_uniform_electric_field(
    "Plates", Vector2(decimal("0", VOLT_PER_METRE), decimal("1000", VOLT_PER_METRE))
)
scene.add_uniform_magnetic_field("B", decimal("0.01", TESLA))
scene.stop_at_time(decimal("1.0716e-8", SECOND))  # three turns
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
