**The question.** A proton moves among the circles of a wire's field and a uniform field across them, a field whose direction turns from place to place. Its path is twisted. Does the field speed it up or slow it down?

**The calculator's answer.** The magnetic force is q v × B, at right angles to v whatever B is (A11.6), so its power q (v × B) · v is zero at every place and every moment. Then d(½ m v²)/dt = 0 and the speed is kept, however the path turns. In the scene, at the start, B is the sum of the uniform 10 mT along x and the wire's μ₀ I/(2π d) = 2 × 10⁻⁷ × 2000/0.1 = 4 mT along y (ẑ × x̂ = ŷ): B = (0.01, 0.004, 0) T. With v = (0, 2 × 10⁴, 3 × 10⁴) m/s, v × B = (vy B_z − vz B_y, vz B_x − vx B_z, vx B_y − vy B_x) = (−120, 300, −200) m T/s, and the force is q times it: (−1.92261, 4.80653, −3.20435) × 10⁻¹⁷ N. The power is v · (v × B) = 2 × 10⁴ × 300 − 3 × 10⁴ × 200 = 0. The speed is √(2² + 3²) × 10⁴ = 36055.5128 m/s, the kinetic energy ½ m v² = 1.08720 × 10⁻¹⁸ J. The gyration at 10 mT is Ω = q B/m = 9.5788 × 10⁵ rad/s, a turn in 6.56 μs.

**In the scene.** A scene in space. The **Wire, 2000 A** runs along z from −100 m to 100 m, 1 mm thick. The field **B, 10 mT along x** is uniform. The **Proton** starts at (0.1, 0, 0) m moving at (0, 2 × 10⁴, 3 × 10⁴) m/s. The step is 50 ns, Ω dt between 0.05 and 0.07. The run stops after 1000 steps, 50 μs, about seven gyrations. The lines of B are drawn in blue from the Charges and currents layer, and they turn from the field along x far from the wire toward its circles near it.

**Look.**

*t = 0.* The magnetic force reads (−1.92261, 4.80653, −3.20435) × 10⁻¹⁷ N, with ranges below 10⁻²⁶ N: the calculator's, to the digits shown. Its power reads 0 ± 5 × 10⁻²⁸ W. The Laws table gives energy as kept.

*t = 2.5e-5.* The proton is at (0.21698, 0.076241, −0.08756) m moving at (9523, −32953, −11108) m/s, in no direction it began in. The force reads (2.92, −16.8, 52.3) × 10⁻¹⁸ N and its power 0 ± 1.8 × 10⁻¹⁴ W. The speed reads 36055.5 ± 190 m/s: its range holds the start's.

*t = 5e-5.* At (0.28036, 0.10655, −0.03892) m, moving at (−1041, 20032, −29961) m/s. The speed reads 36055.5 ± 600 m/s, the range grown to 1.7% by 1000 steps of Boris's declared error, and the energy 1.0872 × 10⁻¹⁸ J ± 1.8 × 10⁻²⁰ J, as at the start: the Laws table still reads energy kept. The nominal run's speed, the middle of the range, holds 36055.51275464 m/s to the digits shown, within 10⁻¹⁵ of its start: the rotation of Boris's step turns the velocity and changes its length by rounding alone (A11.12).

**What it shows.** A force at right angles to the velocity changes its direction and nothing else. This is why the cyclotron's period does not depend on the speed and why a magnetic field can steer a beam without heating it. It also says what the force cannot do: it cannot be the cause of a proton's gain of energy, and wherever a particle does gain energy in a magnetic field, an electric field is at work, as Faraday's induction will show (Tier 11b). The what-if [A magnetic force with a part along v](preset:MAGNETIC_FORCE_DOES_WORK) gives the force a share of 1% along the velocity: the speed grows as e^(0.01 Ω t) and the Laws table reads energy broken.

**Try.** Double the wire's current: the circles round the wire grow stronger, the path twists more, the speed reads the same. Take the uniform field away (remove_source): the path is another, and the speed reads the same. Bend A11.6 to 1% in the Universe panel: the speed starts to grow at once.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("5e-8", SECOND))  # Omega dt = 0.05 to 0.07
scene.add_wire("Wire, 2000 A", _place("0", "0", "-100"), _place("0", "0", "100"),
               decimal("2000", AMPERE), decimal("0.001", M))  # fmt: skip
scene.add_uniform_magnetic_field("B, 10 mT along x", _field("0.01", "0", "0"))
proton = scene.add_body("Proton", _place("0.1", "0", "0"), _speed("0", "20000", "30000"),
                        PROTON_MASS)  # fmt: skip
scene.set_charge(proton.id, ELEMENTARY_CHARGE)
scene.stop_at_time(decimal("5e-5", SECOND))  # 1000 steps
```

**Sources.** R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29. MIT 8.02, Walter Lewin, Spring 2002: Lecture 11 (the magnetic field and the Lorentz force), Lecture 13 (moving charges in magnetic fields). J. D. Jackson, *Classical Electrodynamics*, 3rd ed., ch. 12.
