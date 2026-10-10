**The question.** A 6 kg bowling ball at 5 m/s strikes a 1.5 kg pin at rest. How fast does each go afterwards?

**The calculator's answer.** For an elastic collision with the second body at rest, v₁' = (m₁ − m₂)/(m₁ + m₂) · v₁ and v₂' = 2m₁/(m₁ + m₂) · v₁. Here (6 − 1.5)/7.5 × 5 = **3 m/s** for the ball and 12/7.5 × 5 = **8 m/s** for the pin. Momentum: 6 × 5 = 30 kg m/s before, 6 × 3 + 1.5 × 8 = 30 kg m/s after. Kinetic energy: ½ × 6 × 25 = 75 J before, 27 + 48 = 75 J after. The ball (radius 0.11 m) and the pin (0.06 m) touch when the centres are 0.17 m apart, after the ball has rolled 0.83 m, at **t = 0.166 s**. The pin then covers the metre to x = 2 m in 0.125 s, by **0.291 s**.

**In the scene.** A lane seen from above, stepped every 0.1 ms, collisions elastic. The **Bowling ball**, 6 kg, at (0, 0) m moving at (5, 0) m/s; the **Pin**, 1.5 kg, at (1, 0) m at rest. A watch asks when the pin reaches x = 2 m; the scene stops at 0.5 s.

**Look.**

*t = 0.1661.* The collision: (5, 0) and (0, 0) m/s before, (3, 0) and (8, 0) m/s after. Momentum 30 kg m/s and kinetic energy 75 J: **kept**.

*t = 0.2912.* The pin reaches 2 m: **validated**.

*t = 0.5.* The ball at 1.8322 m, still rolling at 3 m/s; the pin at 3.6712 m at 8 m/s.

**What it shows.** A heavy body striking a light one goes on, slowed, and the light one leaves faster than the striker came: up to twice as fast, in the limit of a very heavy striker. The heavier the striker, the less it slows.

**Try.** Make the pin 6 kg in the Inspector before running: equal masses, and the ball stops dead.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
scene.add_body(
    "Bowling ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("6", KILOGRAM),
    radius=decimal("0.11", METRE),
)
pin = scene.add_body(
    "Pin",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1.5", KILOGRAM),
    radius=decimal("0.06", METRE),
)
scene.watch_position(pin.id, decimal("2", METRE), axis=0)
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
