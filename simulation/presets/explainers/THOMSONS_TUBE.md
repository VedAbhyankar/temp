**The question.** J. J. Thomson set an electric field and a magnetic field across a beam of cathode rays, at right angles to each other and to the beam, and adjusted them until the beam went straight. What does the balance measure?

**The calculator's answer.** The electric force −e E and the magnetic force −e v × B cancel when E = v B: the balance measures the speed, v = E/B. With E = 10⁴ V/m and B = 1 mT, v = **10⁷ m/s**. With the speed known, the deflection by E alone gives e/m: across plates of length ℓ, y = (e E/(2 m)) (ℓ/v)². CODATA 2018's e/m_e is 1.75882001076 × 10¹¹ C/kg.

**In the scene.** A flat scene with the **Plates**, E = (0, 10⁴) V/m, and the **Coils**, B = 1 mT out of the page. The **Electron** starts at the origin at 10⁷ m/s along +x. The step is 5 × 10⁻¹¹ s; the run stops at 5 ns, 5 cm down the tube.

**Look.**

*t = 0.* The electric force reads (0, −1.60218 × 10⁻¹⁵) N and the magnetic force (0, +1.60218 × 10⁻¹⁵) N: they cancel. The charges panel flags β = 0.0334, past the Newtonian limit of 0.01, with the bound 1 − 1/γ = 5.56 × 10⁻⁴ (A11.14).

*t = 5e-9.* The electron is at (5 cm, 0 ± 5 × 10⁻¹⁸ m), moving at 10⁷ m/s: straight.

**What it shows.** Two forces of different kinds balance at one speed alone. Thomson found m/e the same for every gas and every cathode metal, about a thousandth of the hydrogen ion's: the electron, a particle of every atom. His tables are to be read in the source (`docs/sources/TO_READ.md`).

**Try.** Remove the coils (`scene.remove_source("Coils")`): the electron curves toward −y, the field pushing the negative charge against E, by (e E/(2 m)) t² = 2.20 cm in 5 ns.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("5e-11", SECOND))
electron = scene.add_body("Electron", _place("0", "0"), _speed("1e7", "0"), ELECTRON_MASS)
scene.set_charge(electron.id, -ELEMENTARY_CHARGE)
scene.add_uniform_electric_field(
    "Plates", Vector2(decimal("0", VOLT_PER_METRE), decimal("1e4", VOLT_PER_METRE))
)
scene.add_uniform_magnetic_field("Coils", decimal("1e-3", TESLA))  # B = E / v
scene.stop_at_time(decimal("5e-9", SECOND))  # 5 cm of tube
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
