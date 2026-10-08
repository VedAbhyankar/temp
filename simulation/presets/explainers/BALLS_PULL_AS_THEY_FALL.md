**The question.** Two 1-tonne lead balls 1 m apart are dropped 20 m on the Earth. They pull each other too. By how much does that change their fall?

**The calculator's answer.** Each pulls the other with G m²/d² = 6.6743 × 10⁻¹¹ × 10⁶ = **6.674 × 10⁻⁵ N**, an acceleration of 6.674 × 10⁻⁸ m/s² toward the other: 7 parts in a billion of g. In the 2.02 s of the fall each moves ½ a t² = **1.4 × 10⁻⁷ m**, a seventh of a micrometre, toward the other, and arrives moving sideways at 1.35 × 10⁻⁷ m/s. The Earth draws them together more strongly. Its pull on each points to its centre, 6371 km below the origin, and so leans inward by x/R of itself: 0.5 m/6371 km × 9.82 m/s² = **7.71 × 10⁻⁷ m/s²**, eleven times the balls' own pull. The fall itself is the Earth's, 20 m in **2.0182 s**. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus the Earth's potential plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** A flat scene, x along and y up, standing on the Earth (`set_planet("earth")`), stepped every 0.01 s, under *Velocity Verlet*, with gravitation. The **Left ball** and the **Right ball**, 1000 kg each, at rest at (∓0.5, 20) m. The right ball's arrival at y = 0 stops the scene. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* Each ball moves sideways at 8.374 × 10⁻⁷ m/s toward the other: 6.674 × 10⁻⁸ m/s from their own pull and 7.71 × 10⁻⁷ m/s from the Earth's lean. Its ranges, a few times 10⁻¹² m, resolve the motion easily.

*t = 2.02.* The balls reach y = 0 in the step from 2.01 s to 2.02 s, around the Earth's 2.0182 s, each moving at (±1.692 × 10⁻⁶, −19.837) m/s and 1.709 × 10⁻⁶ m closer to the other than it began. The system's energy, 392 807.70 J of potential energy at the start, reads 392 807.70 ± 0.0095 J and agrees with its start. The momentum along x is zero: the balls' own pulls are equal and opposite, and the Earth's two leans mirror each other about the origin.

**What it shows.** Gravitation between ordinary objects is real and tiny: Cavendish measured G in 1798 by twisting a fibre with exactly this pull between lead balls. The engine keeps it, because its ranges are far smaller than the effect. Beside it the Earth's own convergence is eleven times larger: two balls dropped side by side both fall toward one point, the Earth's centre, and close on each other as they fall.

**Try.** Untick gravitation before running: the balls still close on each other, by the Earth's lean alone, 1.572 × 10⁻⁶ m by the ground, moving sideways at 1.557 × 10⁻⁶ m/s. The difference, 1.37 × 10⁻⁷ m and 1.35 × 10⁻⁷ m/s, is their own pull. Without gravitation the calculator follows each ball again, and the landing is validated at 2.01823 s.

Measured. The Evidence panel sets Newton's law beside Cavendish's torsion balance. Cavendish found the Earth's mean density "5.48 times greater than that of water" and judged that his extreme results "do not differ from the mean by more than ,38" (*Philosophical Transactions* 88, 1798, pp. 521 to 522), read as a bound: σ = 0.38/√3 = 0.219. The law with CODATA's G, the Earth's measured G M and its mean radius gives 3 G M / (4π G R³) over water's density. His paper prints no temperature for water; the room's thermometer reads 53.1 to 62.5 degrees where the tables and the text print it, and water between 0 and 40 degrees Celsius has a density between 992.22 and 999.97 kg/m³ by Tanaka and others' formula (*Metrologia* 38, 301, 2001, coefficients read in an implementation of it). With that range the Earth's mean density, 5513.39 kg/m³, is 5.513 to 5.557 times water's, held as 5.535 ± 0.022, which stands 0.25σ from Cavendish's 5.48 at the nominal values and 0.15σ from the nearest value the range allows: agrees. Water's whole range moves the prediction by 0.8 percent, and Cavendish's σ is 4 percent. Maskelyne's 4½ from the hill Schehallien has no printed uncertainty, and its row reads undecided.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.set_planet("earth")
for name, x in (("Left ball", "-0.5"), ("Right ball", "0.5")):
    ball = scene.add_body(
        name,
        x=Vector2(decimal(x, METRE), decimal("20", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1000", KILOGRAM),
    )
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
