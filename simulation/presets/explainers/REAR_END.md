**The question.** A 1500 kg car at 20 m/s runs into a 1000 kg car ahead doing 10 m/s, and the two lock together. How fast do they go on, and how much kinetic energy goes into the crumpled metal?

**The calculator's answer.** Together: (1500 × 20 + 1000 × 10)/2500 = 40 000/2500 = **16 m/s**. Kinetic energy before: ½ × 1500 × 400 + ½ × 1000 × 100 = 300 000 + 50 000 = **350 kJ**; after, ½ × 2500 × 256 = **320 kJ**: 30 kJ lost. Each car is drawn as a disc of radius 2.25 m, so they touch when their centres are 4.5 m apart. The gap starts at 34.5 m and closes at 10 m/s: contact at **t = 3 s**, the car behind then at 60 m. Moving together at 16 m/s, it reaches 76 m at **4 s**.

**In the scene.** A straight road seen from above, stepped every 1 ms, with *Collide and stick*. The **Car behind**, 1500 kg, at (0, 0) m at (20, 0) m/s; the **Car ahead**, 1000 kg, at (34.5, 0) m at (10, 0) m/s. A watch asks when the car behind reaches 76 m. The scene stops at 5 s.

**Look.**

*t = 3.* The collision: stick, (20, 0) and (10, 0) m/s before, (16, 0) m/s each after; momentum 40 000 kg m/s **kept**; kinetic energy 350 kJ before, 320 kJ after, **lost**.

*t = 4.* The car behind reaches 76 m: **validated**.

*t = 5.* The cars at 92 m and 96.5 m, moving at 16 m/s.

**What it shows.** In a rear-end collision the momentum is all forward, and the pair goes on near the average speed weighted by mass. Only 30 kJ of the 350 kJ is lost: the loss depends on the speed of closing, 10 m/s, and the masses, ½ × (m₁m₂/(m₁ + m₂)) × 10² = ½ × 600 × 100 = 30 kJ. The same cars meeting head on would lose far more.

**Try.** Before running, type the car ahead's velocity as −10 m/s and its position as 94.5 m: a head-on crash at 30 m/s closing, contact still at 3 s. The pair moves on at 8 m/s, and 270 kJ of the 350 kJ is lost.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_collisions("stick")
behind = scene.add_body(
    "Car behind",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("20", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1500", KILOGRAM),
    radius=decimal("2.25", METRE),
)
scene.add_body(
    "Car ahead",
    x=Vector2(decimal("34.5", METRE), 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
    radius=decimal("2.25", METRE),
)
scene.watch_position(behind.id, decimal("76", METRE), axis=0)
scene.stop_at_time(decimal("5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
