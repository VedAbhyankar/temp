**The question.** Two equal gliders on an air track meet head on, one at 3 m/s and the other at −1 m/s. How do they leave?

**The calculator's answer.** Equal masses in an elastic collision exchange velocities: the left glider leaves at **−1 m/s** and the right one at **3 m/s**. Both before and after, the momentum is 1 × 3 + 1 × (−1) = **2 kg m/s** and the kinetic energy ½ × 9 + ½ × 1 = **5 J**. The gliders, 0.05 m in radius, start 0.5 m apart and close at 4 m/s, so they touch when the gap has closed by 0.4 m, at **t = 0.1 s**. The left glider is then at 0.3 m, and moving back at 1 m/s it reaches x = 0 at **0.4 s**.

**In the scene.** An air track seen from above, stepped every 0.1 ms, with bodies that collide elastically. The **Left glider**, 1 kg, starts at (0, 0) m at (3, 0) m/s; the **Right glider**, 1 kg, at (0.5, 0) m at (−1, 0) m/s. A watch asks when the left glider is back at x = 0. The scene stops at 0.5 s.

**Look.**

*t = 0.1001.* The collision, one step after the first touch at 0.1 s: velocities (3, 0) and (−1, 0) m/s before, (−1, 0) and (3, 0) m/s after. Momentum 2 kg m/s and kinetic energy 5 J, both **kept**.

*t = 0.4005.* The left glider is back at x = 0: **validated** against the calculator's moment for the motion that began at the collision.

*t = 0.5.* The left glider is at −0.0996 m moving at −1 m/s, the right one at 1.5996 m at 3 m/s. The momentum is still 2 kg m/s.

**What it shows.** Exchange of velocities is the general rule for equal masses, whatever each was doing: here neither was at rest. Seen from the frame moving with the pair's centre of mass, at 1 m/s, the gliders approach at ±2 m/s and leave at ∓2 m/s: each bounces straight back.

**Try.** In the Inspector, before the run, type the right glider's velocity as 0: it is the stop shot again, the left glider stopping and the right leaving at 3 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
left = scene.add_body(
    "Left glider",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    radius=decimal("0.05", METRE),
)
scene.add_body(
    "Right glider",
    x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
    v=Vector2(decimal("-1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    radius=decimal("0.05", METRE),
)
scene.watch_position(left.id, 0.0 * METRE, axis=0)
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
