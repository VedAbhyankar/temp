**The question.** Two gliders, 1 kg and 2 kg, sit together at rest on an air track. A push between them acts for 0.1 s with 60 N. How do they move off, and what is their total momentum?

**The calculator's answer.** The push is a pair: 60 N on the heavy glider, −60 N on the light one. The impulses are equal and opposite, ±6 N s, so the light glider leaves at −6/1 = **−6 m/s** and the heavy one at 6/2 = **3 m/s**. The total momentum was zero and stays zero: 1 × (−6) + 2 × 3 = 0. Each reaches half its final speed halfway through the push, at **0.05 s**.

**In the scene.** An air track, stepped every 0.1 ms, collisions elastic. The **Light glider**, 1 kg, at (0, 0) m and the **Heavy glider**, 2 kg, at (0.1, 0) m, both at rest, radius 0.05 m: touching, and parting, so they do not collide. A pair "push" of (60, 0) N on the heavy glider and its opposite on the light one ends at 0.1 s. Two watches ask when the light glider reaches −3 m/s and the heavy one 1.5 m/s. The scene stops at 0.5 s.

**Look.**

*t = 0.0501.* Both watches answer: **validated**.

*t = 0.1.* The push ends: velocities −6 and 3 m/s, momenta −6 and 6 kg m/s, the system's momentum (0, 0).

*t = 0.5.* The light glider at −2.6997 m, the heavy one at 1.44985 m. The system's momentum is still zero: **kept**.

**What it shows.** An internal force cannot change a system's momentum, because it comes as an equal and opposite pair. An explosion is this preset: the pieces fly apart with momenta that add to the momentum before. The lighter piece moves faster, in the inverse ratio of the masses.

**Try.** Make both gliders 1 kg: each leaves at 6 m/s, in opposite directions.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
light = scene.add_body(
    "Light glider",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    radius=decimal("0.05", METRE),
)
heavy = scene.add_body(
    "Heavy glider",
    x=Vector2(decimal("0.1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
    radius=decimal("0.05", METRE),
)
scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("60", NEWTON), 0.0 * NEWTON))
scene.schedule_force_pair(heavy.id, light.id, decimal("0.1", SECOND), "push", None)
scene.watch_velocity(light.id, decimal("-3", METRE_PER_SECOND), axis=0)
scene.watch_velocity(heavy.id, decimal("1.5", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("0.5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 17 (impulse) and Lecture 15 (momentum and its conservation).
