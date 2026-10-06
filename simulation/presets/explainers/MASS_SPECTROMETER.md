**The question.** Two ions of neon, of 20 u and 22 u, each carrying +e, enter a field of 0.1 T at 10⁵ m/s. How far apart do they land after half a turn?

**The calculator's answer.** Each runs a circle of r = m v/(q B). With u = 1.66053906660 × 10⁻²⁷ kg (CODATA 2018), r₂₀ = 20 u × 10⁵/(1.602176634 × 10⁻¹⁹ × 0.1) = **20.729 cm** and r₂₂ = **22.802 cm**. After half a turn each lands a diameter from the start: 41.46 cm and 45.60 cm, **4.15 cm** apart. The radius is proportional to the mass, at a fixed speed and charge. The masses here are whole numbers of u, chosen; the isotopes' measured masses differ from them by under 0.05%.

**In the scene.** A flat scene with B = 0.1 T out of the page. Both ions start at the origin moving along +y; Coulomb's push between them is off, since in the instrument they pass one at a time. The step is 2.0729 × 10⁻⁸ s, Ω dt = 0.01 for neon 20. The run stops at 7.16 μs, half a turn of neon 22.

**Look.**

*t = 0.* Each ion reads a magnetic force of 1.60218 × 10⁻¹⁵ N along +x.

*t = 7.17223e-6.* **Neon 22** is at (45.6031 cm, −0.09 cm), a diameter from the start, moving along −y. **Neon 20**, whose half turn ended 0.65 μs earlier, is at (40.42, −6.49) cm, already curving back. Both speeds read 10⁵ m/s.

**What it shows.** A magnetic field sorts ions by mass over charge: J. J. Thomson's parabolas of 1913 first separated neon's isotopes, and Aston's spectrograph measured their masses. The speed must be the same for every ion, which a velocity selector, crossed E and B as in [Thomson's tube](preset:THOMSONS_TUBE), ensures.

**Try.** Give neon 20 the charge 2e: its radius halves to 10.36 cm, the sorting reads m/q.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("2.0729e-8", SECOND))  # Omega dt = 0.01 for neon 20
scene.set_electrostatics(False)  # the ions pass one at a time
for name, number in (("Neon 20", 20), ("Neon 22", 22)):
    ion = scene.add_body(name, _place("0", "0"), _speed("0", "1e5"),
                         float(number) * ATOMIC_MASS_UNIT)  # fmt: skip
    scene.set_charge(ion.id, ELEMENTARY_CHARGE)
scene.add_uniform_magnetic_field("B", decimal("0.1", TESLA))
scene.stop_at_time(decimal("7.1642e-6", SECOND))  # half a turn of neon 22
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
