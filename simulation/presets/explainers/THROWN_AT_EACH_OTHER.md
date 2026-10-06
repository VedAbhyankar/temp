**The question.** A basketball and a softball are thrown at each other from 10 m apart, both at 5 m/s along and 5 m/s up, in Earth's field. They collide in the air. What does each do, and is momentum kept?

**The calculator's answer.** Both rise and fall alike, y = 2 + 5t − 4.9t², so they meet at one height, head on along x. Their centres close at 10 m/s, and the balls (radii 0.12 m and 0.048 m) touch when the 10 m gap has closed to 0.168 m, at **t = 0.9832 s**, at 2.18 m up and falling at 4.64 m/s. Along x it is a one-dimensional elastic collision: v₁' = ((0.6 − 0.2) × 5 + 2 × 0.2 × (−5))/0.8 = **0** for the basketball and v₂' = ((0.2 − 0.6) × (−5) + 2 × 0.6 × 5)/0.8 = **10 m/s** for the softball. Their vertical velocities are untouched. Both land at the same moment, when y = 0: **t = 1.3278 s**.

The momentum is kept in the collision. Between collisions the field changes it: the weight, 0.8 × 9.8 = 7.84 N, gives the pair an impulse of −7.84 N s each second, so the total momentum's y component falls from 4 kg m/s to 4 − 7.84 × 1.3278 = −6.41 kg m/s at landing, while its x component stays 2 kg m/s.

**In the scene.** A flat scene, x along and y up, stepped every 0.1 ms, in Earth's field, collisions elastic. The **Basketball**, 0.6 kg, radius 0.12 m, at (−5, 2) m thrown at (5, 5) m/s; the **Softball**, 0.2 kg, radius 0.048 m, at (5, 2) m thrown at (−5, 5) m/s. Watches ask when each reaches y = 0; the basketball's stops the scene.

**Look.**

*t = 0.9833.* The collision: (5, −4.636) and (−5, −4.636) m/s before; (0 ± 0.0002, −4.636 ± 0.03) and (10 ± 0.0005, −4.636 ± 0.09) m/s after. Momentum **kept** and kinetic energy **kept**. The ranges after the collision are wider than in the free collisions: each ball's position carries Euler's declared error under the field, ½ g t dt ≈ 0.5 mm, and that much uncertainty in where the centres are leaves the line of centres uncertain by a few thousandths of a radian.

*t = 1.3279.* Both balls land together: **validated**. The basketball at x = −0.0835 m, having fallen straight down from where it was struck; the softball at 3.53 m.

**What it shows.** Momentum is kept by the collision, an internal event. A field acting from outside changes the total, by its impulse, at a steady rate. Conservation of momentum holds for the system in the instant of the collision, which is what the Collisions tab checks.

**Try.** Choose *Bodies pass through* before running: each ball flies the other's mirror path and lands at the other's side, at x = ±1.64 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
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
