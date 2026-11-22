### The question

Tier 10's trigger: two protons leave one place at the same moment with opposite velocities. Under any Lagrangian L = T − U(q) the force at their shared starting place is −∇U for both, so their paths bend the same way. Can any force bend them opposite ways?

### The calculator's answer

The magnetic force q v × B depends on the velocity: reverse v and the force reverses. Each proton runs a circle of r = m v/(q B) = 1.04397 cm, and after half a turn they are 2r = 2.08794 cm from the start, on opposite sides. The force has a potential after all, one that depends on the velocity, U = q φ − q v · A: Tier 10's Euler–Lagrange equations of L = ½ m v² − q φ + q v · A return q(E + v × B) (`physics/electromagnetism/charge/lagrangian.py`).

### In the scene

A flat scene with B = 1 T along +z and the step 1.04397 × 10⁻¹⁰ s, Ω dt = 0.01. Proton going right and Proton going left start at the origin at ±10⁶ m/s along x. Coulomb's push between them is switched off (`set_electrostatics(False)`), since two charges at one place would hold an unbounded Coulomb energy. The run stops after 315 steps, half a turn.

### Look

At t = 0 s, the magnetic forces read (0, −1.60218 × 10⁻¹³) N on the first and (0, +1.60218 × 10⁻¹³) N on the second: equal in size, opposite in direction.

At t = 3.28851e-8 s, the protons are at (∓87.5 μm, ∓2.08793 cm): mirror images through the origin, each on its own circle. The total momentum reads (0 ± 7.4 × 10⁻²⁸, 0 ± 8.8 × 10⁻²⁶) kg m/s.

### What it shows

A force that depends on the velocity separates what a potential of the places alone cannot. Each proton turns clockwise about +z, and the two circles lie on opposite sides of the start. Tier 10's machinery is not wrong; its trigger lacked the vector potential A.

### Try

Give the second proton the charge −e: it turns counterclockwise, and both now bend the same way.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1.04397e-10", SECOND))
scene.set_electrostatics(False)  # two protons at one place: no Coulomb push between them
ahead = scene.add_body("Proton going right", _place("0", "0"), _speed("1e6", "0"),
                       PROTON_MASS)  # fmt: skip
behind = scene.add_body("Proton going left", _place("0", "0"), _speed("-1e6", "0"),
                        PROTON_MASS)  # fmt: skip
scene.set_charge(ahead.id, ELEMENTARY_CHARGE)
scene.set_charge(behind.id, ELEMENTARY_CHARGE)
scene.add_uniform_magnetic_field("B", decimal("1", TESLA))
scene.stop_at_time(decimal("3.2832e-8", SECOND))  # half a turn
```

### Sources

MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
