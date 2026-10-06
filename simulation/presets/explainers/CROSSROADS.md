**The question.** A 1000 kg car going east at 20 m/s and a 1500 kg van going north at 10 m/s reach a crossroads together and lock. Which way, and how fast, does the wreck slide?

**The calculator's answer.** Momentum is a vector and is kept as a vector. Before: (1000 × 20, 1500 × 10) = **(20 000, 15 000) kg m/s**. After, shared by 2500 kg: **(8, 6) m/s**, a speed of 10 m/s at atan(6/8) = **36.87° north of east**. Kinetic energy: 200 kJ + 75 kJ = **275 kJ** before, ½ × 2500 × 100 = **125 kJ** after. The car starts at (−40, 0) m and the van at (0, −20) m; both would reach the centre at 2 s. Each is a disc of radius 2.25 m, so they touch when 4.5 m apart: the distance between them is √500 × (2 − t), which is 4.5 m at **t = 1.7988 s**.

**In the scene.** A crossroads seen from above, stepped every 1 ms, *Collide and stick*. The **Eastbound car**, 1000 kg, at (−40, 0) m moving at (20, 0) m/s; the **Northbound van**, 1500 kg, at (0, −20) m moving at (0, 10) m/s. The scene stops at 3 s.

**Look.**

*t = 1.799.* The collision, one step after the first touch: stick, (20, 0) and (0, 10) m/s before, (8, 6) m/s each after; momentum (20 000, 15 000) kg m/s **kept**; kinetic energy 275 kJ before, 125 kJ after, **lost**.

*t = 3.* The wreck has slid on 1.2 s at (8, 6) m/s; the car at (5.588, 7.206) m and the van at (9.608, 5.196) m, still side by side as they met.

**What it shows.** Momentum is kept component by component: the east momentum is all the car's and the north momentum all the van's, and the wreck carries both. Accident investigators run this calculation backwards, from the skid's direction to the speeds before the crash.

**Try.** Make the van 2000 kg before running: the wreck leaves at (6.67, 6.67) m/s, at 45°.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_collisions("stick")
scene.add_body(
    "Eastbound car",
    x=Vector2(decimal("-40", METRE), 0.0 * METRE),
    v=Vector2(decimal("20", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
    radius=decimal("2.25", METRE),
)
scene.add_body(
    "Northbound van",
    x=Vector2(0.0 * METRE, decimal("-20", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("10", METRE_PER_SECOND)),
    mass=decimal("1500", KILOGRAM),
    radius=decimal("2.25", METRE),
)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
