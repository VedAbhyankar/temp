**The question.** A tennis ball at 10 m/s strikes a basketball at rest. Which way does each go?

**The calculator's answer.** The same closed form as the bowling ball, with the masses the other way round: v₁' = (0.06 − 0.54)/0.6 × 10 = **−8 m/s** and v₂' = 0.12/0.6 × 10 = **2 m/s**. The light ball bounces back. Momentum is 0.6 kg m/s before (0.06 × 10) and after (0.06 × (−8) + 0.54 × 2 = −0.48 + 1.08); kinetic energy is 3 J before and 1.92 + 1.08 = 3 J after. The balls (radii 0.033 m and 0.116 m) touch when 0.149 m apart, at **t = 0.0851 s**; the tennis ball, then at 0.851 m, is back at x = 0 after 0.851/8 = 0.1064 s, at **0.1915 s**.

**In the scene.** Stepped every 0.1 ms, collisions elastic. The **Tennis ball**, 0.06 kg, at (0, 0) m moving at (10, 0) m/s; the **Basketball**, 0.54 kg, at (1, 0) m at rest. A watch asks when the tennis ball is back at x = 0. The scene stops at 0.3 s.

**Look.**

*t = 0.0851.* The collision: (10, 0) and (0, 0) m/s before, (−8, 0) and (2, 0) m/s after; momentum 0.6 kg m/s and kinetic energy 3 J **kept**.

*t = 0.1915.* The tennis ball is back at x = 0: **validated**.

*t = 0.3.* The tennis ball at −0.8682 m, the basketball at 1.4298 m.

**What it shows.** A light body striking a heavy one comes back, and the heavy one takes off slowly with most of the momentum: the basketball carries 1.08 kg m/s, more than all the tennis ball brought, because the tennis ball's momentum changed sign. Against a body of infinite mass the light one would come back at the speed it came: a bounce off a wall.

**Try.** Raise the basketball's mass to 6 kg before running: the tennis ball comes back at nearly 9.8 m/s, and the basketball barely moves.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
tennis = scene.add_body(
    "Tennis ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.06", KILOGRAM),
    radius=decimal("0.033", METRE),
)
scene.add_body(
    "Basketball",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.54", KILOGRAM),
    radius=decimal("0.116", METRE),
)
scene.watch_position(tennis.id, 0.0 * METRE, axis=0)
scene.stop_at_time(decimal("0.3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
