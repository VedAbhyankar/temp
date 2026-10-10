**The question.** A basketball and a softball are thrown at each other from 10 m apart, both at 5 m/s along and 5 m/s up, on the Earth. They collide in the air. What does each do, and is momentum kept?

**The calculator's answer.** Both rise and fall alike in the Earth's real pull, 9.82022 m/s² at the ground, y = 2 + 5t − ½ × 9.82022 × t², so they meet at one height, head on along x. Their centres close at 10 m/s, and the balls (radii 0.12 m and 0.048 m) touch when the 10 m gap has closed to 0.168 m, at **t = 0.9832 s**, at 2.17 m up and falling at 4.66 m/s. Along x it is a one-dimensional elastic collision: v₁' = ((0.6 − 0.2) × 5 + 2 × 0.2 × (−5))/0.8 = **0** for the basketball and v₂' = ((0.2 − 0.6) × (−5) + 2 × 0.6 × 5)/0.8 = **10 m/s** for the softball. Their vertical velocities are untouched. Both land at the same moment, when y = 0: **t = 1.32559 s**.

The momentum is kept in the collision. Between collisions the Earth's pull changes it: the weight, 0.8 × 9.82022 = 7.856 N, gives the pair an impulse of −7.856 N s each second, so the total momentum's y component falls from 4 kg m/s to 4 − 7.856 × 1.32559 = −6.414 kg m/s at landing. Its x component stays 2 kg m/s, to a part in a million: the pull leans each ball toward the Earth's centre by x/R of itself, and on unequal masses the two leans leave 10⁻⁶ kg m/s.

**In the scene.** A flat scene, x along and y up, stepped every 0.1 ms, standing on the Earth (`set_planet("earth")`), collisions elastic. The **Basketball**, 0.6 kg, radius 0.12 m, at (−5, 2) m thrown at (5, 5) m/s; the **Softball**, 0.2 kg, radius 0.048 m, at (5, 2) m thrown at (−5, 5) m/s. Watches ask when each reaches y = 0; the basketball's stops the scene. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0358 m/s² to a body's acceleration, 0.36% of its pull, at 12.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.9832.* The collision: (5, −4.6552) and (−5, −4.6552) m/s before; (0 ± 0.00017, −4.6552 ± 0.029) and (10 ± 0.0005, −4.6552 ± 0.086) m/s after. Momentum **kept** and kinetic energy **kept**. The ranges after the collision are wider than in the free collisions: each ball's position carries Euler's declared error under the pull, ½ g t dt ≈ 0.5 mm, and that much uncertainty in where the centres are leaves the line of centres uncertain by a few thousandths of a radian.

*t = 1.3257.* Both balls land together: **validated**, each window holding the calculator's 1.32559 s. The softball's calculator carries ± 5 ms, from the ± 0.086 m/s of its vertical velocity after the collision. The basketball lands at x = −0.0840 m, having fallen straight down from where it was struck; the softball at 3.509 m. The system's momentum reads (2.000001 ± 0.0002, −6.41493 ± 0.034) kg m/s.

**What it shows.** Momentum is kept by the collision, an internal event. A pull acting from outside changes the total, by its impulse, at a steady rate. Conservation of momentum holds for the system in the instant of the collision, which is what the Collisions tab checks.

**Try.** Choose *Bodies pass through* before running: each ball flies the other's mirror path and lands at the other's side, 5 × 1.32559 = 6.628 m along from its start, at x = ±1.628 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_planet("earth")
scene.set_collisions("elastic")
basketball = scene.add_body(
    "Basketball",
    x=Vector2(decimal("-5", METRE), decimal("2", METRE)),
    v=Vector2(decimal("5", METRE_PER_SECOND), decimal("5", METRE_PER_SECOND)),
    mass=decimal("0.6", KILOGRAM),
    radius=decimal("0.12", METRE),
)
softball = scene.add_body(
    "Softball",
    x=Vector2(decimal("5", METRE), decimal("2", METRE)),
    v=Vector2(decimal("-5", METRE_PER_SECOND), decimal("5", METRE_PER_SECOND)),
    mass=decimal("0.2", KILOGRAM),
    radius=decimal("0.048", METRE),
)
scene.watch_position(softball.id, 0.0 * METRE, axis=1)
scene.stop_when(scene.watch_position(basketball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
