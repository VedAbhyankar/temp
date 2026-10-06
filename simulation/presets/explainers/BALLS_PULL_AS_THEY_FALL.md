**The question.** Two 1-tonne lead balls 1 m apart are dropped 20 m in Earth's field. They pull each other too. By how much does that change their fall?

**The calculator's answer.** Each pulls the other with G m²/d² = 6.674 × 10⁻¹¹ × 10⁶ = **6.674 × 10⁻⁵ N**, an acceleration of 6.674 × 10⁻⁸ m/s² toward the other: a hundred-millionth of a millionth of g, nearly. In the 2.02 s of the fall each moves ½ a t² = **1.4 × 10⁻⁷ m**, a seventh of a micrometre, toward the other, and arrives moving sideways at 1.35 × 10⁻⁷ m/s. The fall itself is the field's, 20 m in √(40/9.8) = **2.0203 s**. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** A flat scene, x along and y up, in Earth's field, stepped every 0.01 s, under *Velocity Verlet*, with gravitation. The **Left ball** and the **Right ball**, 1000 kg each, at rest at (∓0.5, 20) m. The right ball's arrival at y = 0 stops the scene.

**Look.**

*t = 1.* Each ball moves sideways at 6.674 × 10⁻⁸ m/s toward the other; its ranges, a few times 10⁻¹⁴ m, resolve the motion easily.

*t = 2.03.* The balls reach y = 0, a step after the field's 2.0203 s, each moving at (±1.355 × 10⁻⁷, −19.894) m/s. The system's energy, 392 000 J of potential energy at the start, agrees with its start. The momentum along x is zero, the two sideways pulls equal and opposite.

**What it shows.** Gravitation between ordinary objects is real and tiny: Cavendish measured G in 1798 by twisting a fibre with exactly this pull between lead balls. The engine keeps it, because its ranges are far smaller than the effect.

**Try.** Untick gravitation before running: the balls fall straight down, their sideways velocity exactly zero.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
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
