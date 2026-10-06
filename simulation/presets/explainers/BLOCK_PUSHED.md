**The question.** A 1 kg block at rest on a frictionless surface is pushed with a steady 5 N. How fast is it going after 2 s, and how far has it gone? Beside it, a second 1 kg block is pushed twice as hard.

**The calculator's answer.** Here a = F/m = 5/1 = **5 m/s²**, so v = 5t and x = 2.5t²: at **t = 2 s** the block moves at **10 m/s**, **10 m** from where it started. Twice the force on the same mass gives twice the acceleration, 10 m/s²: the second block reaches 10 m/s at **t = 1 s**, 5 m on, and moves at 20 m/s, 20 m on, at 2 s.

**In the scene.** A flat scene seen from above, stepped every 1 ms, with no field. The **Block**, 1 kg, starts at (0, 0) m with a force "push" of (5, 0) N, and the **Block pushed twice as hard**, 1 kg, at (0, 2) m with a "push" of (10, 0) N. Each is a body with a mass: its acceleration is the net force over its mass. Both start at rest, and the pushes last through the whole run. Two watches ask when each reaches v_x = 10 m/s. The scene stops at t = 2 s.

**Look.**

*t = 0.001.* After one step the velocities are 0.005 and 0.01 m/s, a·dt exactly. The positions are still 0 ± 2.5 × 10⁻⁶ m and 0 ± 5 × 10⁻⁶ m: in its first step Euler moved each block at the velocity the step began with, none. The calculator's 2.5 × 10⁻⁶ and 5 × 10⁻⁶ m are the edges of those ranges: the error Euler declares is the gap.

*t = 1.* The block is at 2.4975 ± 0.0025 m, the calculator's 2.5 m, moving at 5 m/s.

*t = 1.001.* The second block's 10 m/s is noticed, an event. Its window runs from 0.999 s to 1.001 s and holds the calculator's 1 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the block is between 4.9800 and 5.0100 m along, which holds 5 m.

*t = 2.* The first block's 10 m/s is noticed in the step ending at 2 s. The window, 1.999 s to 2.001 s, holds 2 s: **validated**. Over it the block is between 9.9800 and 10.0100 m along, which holds the calculator's 10 m. Now the block is at 9.995 ± 0.005 m and the second at 19.99 ± 0.01 m, the calculator's 20 m, moving at 20 m/s. The scene stops.

**What it shows.** Newton's second law at its plainest, the spec's first Tier 2 scenario. A steady force gives a steady acceleration, so the velocity grows in proportion to the time and the distance as its square, Tier 0's motion, now with a cause. At one mass the acceleration is in proportion to the force: double the push, double the acceleration.

**Try.** Make the second block 2 kg: twice the force on twice the mass gives 5 m/s² again, and it reaches 10 m/s at 2 s alongside the first, at 9.995 ± 0.005 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
block = scene.add_body(
    "Block",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
harder = scene.add_body(
    "Block pushed twice as hard",
    x=Vector2(0.0 * METRE, decimal("2", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(harder.id, "push", Vector2(decimal("10", NEWTON), 0.0 * NEWTON))
scene.watch_velocity(harder.id, decimal("10", METRE_PER_SECOND), axis=0)
scene.watch_velocity(block.id, decimal("10", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma; the unit of force, kilograms times metres per second squared); Newton, *Principia* (1687), Law II; Shiffman, *The Nature of Code*, Chapter 2, "Forces" ("Factoring In Mass").
