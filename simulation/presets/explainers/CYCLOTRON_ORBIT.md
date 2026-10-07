**The question.** A proton crosses a uniform magnetic field of 1 T at 10⁶ m/s. What path does it take, how long does a turn last, and how well does the Boris step follow it?

**The calculator's answer.** The magnetic force q v × B is at right angles to v, so it turns the velocity and keeps its size (A11.6). A constant turning force of size q v B is a circle's: m v²/r = q v B, so r = m v/(q B) = **1.04397 cm**. The angular frequency Ω = q B/m = 9.57883 × 10⁷ rad/s and the period 2π m/(q B) = **65.5945 ns** do not depend on the speed. The Boris step turns the velocity by 2 atan(Ω dt/2) a step, in place of Ω dt (A11.12). At Ω dt = 0.01 its orbit is a polygon on a circle larger by √(1 + (Ω dt/2)²) = 1 + **1.25 × 10⁻⁵**, and it falls behind by Ω dt − 2 atan(Ω dt/2) a step: **5.23592 × 10⁻⁵ rad** a turn. Relativity makes the true period longer by γ: the Newtonian phase is short by 2π (1 − 1/γ) = **3.4955 × 10⁻⁵ rad** a turn at β = 0.00333564 (A11.14).

**In the scene.** A flat scene; ẑ points out of the page (A1.10). The **Proton** starts at the origin moving along +x, in the uniform field B = 1 T along +z. The step is 1.04397 × 10⁻¹⁰ s, so Ω dt = 0.01. The run stops after 629 steps, 65.6657 ns, a turn and a hundredth of a step's worth past it.

**Look.**

*t = 0.* The magnetic force reads (0, −1.60218 × 10⁻¹³) N: q v B toward −y, the centre of the circle at (0, −1.04397 cm). Its power reads 0 W.

*t = 6.56657e-8.* The proton is back near the origin, at (70.69, −0.24) μm, moving at (999977 ± 0.36, −6771 ± 52) m/s. In 629 steps Boris has turned the velocity by 629 × 2 atan(0.005) = 6.289947 rad, 6.7646 × 10⁻³ rad past a full turn; the exact circle's 629 × 0.01 = 6.29 rad would put it 6.8147 × 10⁻³ rad past. The difference, 5.0 × 10⁻⁵ rad, is 52 m/s at 10⁶ m/s: the range the scene's estimate puts on v_y. The speed reads 10⁶ ± 1.4 m/s and the energy 8.36311 × 10⁻¹⁶ J, unchanged.

**What it shows.** A magnetic field does no work: the speed is kept to the step's rounding, and the Laws table promises energy, naming the force at right angles to the velocity. The period is blind to the speed, which is why Lawrence's cyclotron could kick a proton across one gap at a fixed frequency. Boris's two errors are known in closed form. Its phase lag, 5.24 × 10⁻⁵ rad a turn, is 1.5 times the 3.50 × 10⁻⁵ rad Newton's mechanics leaves out at this speed.

**Try.** Halve the step: Boris's phase lag falls fourfold, to 1.3 × 10⁻⁵ rad a turn, below the Newtonian bound. Speed the proton to 10⁷ m/s: the circle grows to 10.44 cm in the same 65.59 ns, and the charges panel flags β = 0.0334 past the Newtonian limit (A11.14).

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("1.04397e-10", SECOND))  # Omega dt = 0.01
proton = scene.add_body("Proton", _place("0", "0"), _speed("1e6", "0"), PROTON_MASS)
scene.set_charge(proton.id, ELEMENTARY_CHARGE)
scene.add_uniform_magnetic_field("B", decimal("1", TESLA))
scene.stop_at_time(decimal("6.5665e-8", SECOND))  # 629 steps, one turn and a little
```

**Sources.** MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
