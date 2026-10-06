**The question.** Two skaters stand back to back on frictionless ice, one of 50 kg and one of 100 kg. They push each other apart with 100 N for 1 s. The pushes are equal and opposite. Is the work they do on each the same?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. No. The light skater gets 100 N / 50 kg = 2 m/s², the heavy one 1 m/s². In 1 s the light skater moves 1 m and reaches 2 m/s; the heavy one moves 0.5 m and reaches 1 m/s. The push on the light skater does 100 N × 1 m = **100 J**, and the push on the heavy one 100 N × 0.5 m = **50 J**: each force acts along its own body's displacement. Their kinetic energies, ½ × 50 × 2² = 100 J and ½ × 100 × 1² = 50 J, match. Together the pair gains 150 J, although the two forces add to zero.

**In the scene.** A flat scene with no field: the ice holds the skaters up. The **Light skater**, 50 kg, starts at (−0.5, 0) m and the **Heavy skater**, 100 kg, at (0.5, 0) m, both at rest; each is a body with a mass, whose acceleration is the net force over its mass. A pair of forces named push, set together: (−100, 0) N on the light skater and its opposite, (100, 0) N, on the heavy one. Both end together at 1 s. The scene stops at t = 3 s. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock).

**Look.**

*t = 0.5.* The light skater moves at 1 m/s with 25 J, and its push works at 100 W. The heavy skater moves at 0.5 m/s with 12.5 J, and its push works at 50 W. The forces are equal but the powers are not: power is F · v, and the light skater moves twice as fast.

*t = 1.* The push ends. The light skater moves at 2 m/s with 100 J, and its push did 99 ± 1 J of work (the ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included). The heavy skater moves at 1 m/s with 50 J, and its push did 49.5 ± 0.5 J.

*t = 3.* They glide apart at constant speeds, the light skater at x = −5.49 ± 0.01 m and the heavy one at 2.995 ± 0.005 m, their energies unchanged. The scene stops.

**What it shows.** The third law makes the forces equal and opposite, and the work differs, because work follows each body's own displacement. The energy comes from the skaters' muscles, which Tier 3 does not model. In the scene the pair of forces is given, and the readings count what it does. That the two pushes add to zero shows up later, in the conservation of momentum, which is Tier 4's.

**Try.** Make the light skater 25 kg: it reaches 4 m/s with 200 J (the push's work reads 198 ± 2 J), while the heavy skater still gets 50 J. The lighter the body, the larger its share.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
light = scene.add_body(
    "Light skater",
    x=Vector2(decimal("-0.5", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("50", KILOGRAM),
)
heavy = scene.add_body(
    "Heavy skater",
    x=Vector2(decimal("0.5", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
)
scene.set_force_pair(
    light.id, heavy.id, "push", Vector2(decimal("-100", NEWTON), 0.0 * NEWTON)
)
scene.schedule_force_pair(light.id, heavy.id, decimal("1", SECOND), "push", None)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (equal and opposite forces); Lecture 11, "Work, Energy, and Universal Gravitation" (work as force dot displacement, the work–energy theorem).
