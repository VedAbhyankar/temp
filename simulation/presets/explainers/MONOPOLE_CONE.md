### The question

Every magnetic field in our universe comes from currents, so its lines close and div B = 0 (A11.9). What would a charge do near a magnetic pole, a source of B as a charge is of E?

### In the scene

A scene in space with the Pole at the origin (`add_monopole`, in a universe that bends A11.9). The Proton starts at (1, 0, 0) cm moving at 10⁵ m/s along +y. The step is 1.04397 × 10⁻¹⁰ s; the run stops after 1000 steps.

A pole of strength g makes B = (μ₀/4π) g r̂/r². Here g = 1000 A m, so B = 1 T at 1 cm. The force q v × B is at right angles to r̂, so the distance's rate of change obeys d²(r²)/dt² = 2v²: the speed is kept, and the charge moves on a cone with its apex at the pole. The quantity kept is m r × v − (q g μ₀/4π) r̂, the charge's angular momentum plus the field's. No vector potential gives such a B everywhere: div curl A = 0.

### In the scene

A scene in space with the Pole at the origin (`add_monopole`, A11.18). The Proton starts at (1, 0, 0) cm moving at 10⁵ m/s along +y. The step is 1.04397 × 10⁻¹⁰ s; the run stops after 1000 steps.

### Look

At t = 0 s, the magnetic force reads (0, 0, −1.60218 × 10⁻¹⁴) N: q v B with B = 1 T.

At t = 1.04397e-7 s, the proton is at (1.43134, 0.14959, −0.13695) cm, 1.4456 cm from the pole, moving at 10⁵ ± 1.6 m/s. The flag reads "a magnetic pole".

### What it shows

A universe with poles gives charges a new orbit, and makes the vector potential impossible: Dirac showed that a quantum theory with poles needs a string where A is singular, and then forces the product of electric and magnetic charge to be quantized. No pole has been found.

### Try

Start the proton moving straight at the pole: it comes in along the line, where v × B = 0, and passes through.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("1.04397e-10", SECOND))
scene.set_electrostatics(False)
scene.bend("A11.9", False)  # B's lines need not close: a pole may exist
scene.add_monopole("Pole", _place("0", "0", "0"), decimal("1000", AMPERE_METRE))
proton = scene.add_body("Proton", _place("0.01", "0", "0"), _speed("0", "1e5", "0"),
                        PROTON_MASS)  # fmt: skip
scene.set_charge(proton.id, ELEMENTARY_CHARGE)
scene.stop_at_time(decimal("1.04397e-7", SECOND))  # 1000 steps
```

### Sources

MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
