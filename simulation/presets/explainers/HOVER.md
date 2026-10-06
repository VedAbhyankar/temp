**The question.** A 2 kg drone's rotors push up with 19.6 N, its weight's size in Earth's field. What does it do? At 2 s they push 24.6 N for 2 s, then 19.6 N again. Where is it at 6 s?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Up to 2 s the rotors' 19.6 N and the weight's 2 × 9.8 = 19.6 N cancel: no net force, no acceleration, and the drone stays at **10 m**, at rest. From 2 s the net force is 24.6 − 19.6 = 5 N up, a = 5 / 2 = **2.5 m/s²**: it reaches 2.5 m/s at **t = 3 s**, 11.25 m up, and 5 m/s at 4 s, 15 m up. Then the forces cancel again and, by the first law, it keeps its 5 m/s: **25 m** up at 6 s.

**In the scene.** A flat scene, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), Earth's field (0, −9.8) m/s². The **Drone**, 2 kg, a body with a mass (its acceleration is the net force over its mass), starts at (0, 10) m, at rest, with a named force "rotors" of (0, 19.6) N, scheduled to become (0, 24.6) N at 2 s and (0, 19.6) N again at 4 s. A watch, a question the scene asks as it runs, asks when v_y reaches 2.5 m/s. The scene stops at t = 6 s.

**Look.**

*t = 1.* The drone is at (0, 10) m, within 10⁻¹⁵ m, at rest. Its net force reads (0, 0) ± 3.6 × 10⁻¹⁵ N, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included): 19.6 N written as a decimal and 2 × 9.8 N worked out are equal as numbers but each carries its own rounding, so the sum is zero with a range on both sides of it. The calculator will not say when the velocity reaches 2.5 m/s while the acceleration may be zero (T0.7), and says so in the log.

*t = 3.01.* The 2.5 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 2.99 s to 3.01 s and holds the calculator's 3 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the drone is between 11.2004 and 11.2752 m up, which holds 11.25 m.

*t = 4.* 14.975 ± 0.025 m up against the calculator's 15 m, moving at 5 m/s: Euler lags a body that speeds up, by exactly the error it declares. The forces cancel again.

*t = 6.* 24.975 ± 0.025 m up against the calculator's 25 m, still at 5 m/s. Balanced forces added no error: with no acceleration Euler is exact. The scene stops.

**What it shows.** Hovering and climbing at a steady speed are the same thing to Newton's first law: no net force, no change of velocity, whatever the velocity is. Only during the 2 s burst, with 5 N to spare, does the velocity change. The calculator's refusal while the drone hovers is the engine declining to guess, which is no failure: it cannot tell a body that never accelerates from one that accelerates by less than its rounding.

**Try.** Make the burst 14.6 N in place of 24.6 N: the drone sinks at 2.5 m/s² for 2 s, then, the forces balanced again, goes on down at a steady 5 m/s, passing y = 0 at 5 s and 5 m below it at 6 s, with nothing to stop it until Tier 7. Its 2.5 m/s watch is never answered.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
drone = scene.add_body(
    "Drone",
    x=Vector2(0.0 * METRE, decimal("10", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
scene.set_force(drone.id, "rotors", Vector2(0.0 * NEWTON, decimal("19.6", NEWTON)))
scene.schedule_force(
    drone.id, decimal("2", SECOND), "rotors", Vector2(0.0 * NEWTON, decimal("24.6", NEWTON))
)
scene.schedule_force(
    drone.id, decimal("4", SECOND), "rotors", Vector2(0.0 * NEWTON, decimal("19.6", NEWTON))
)
scene.watch_velocity(drone.id, decimal("2.5", METRE_PER_SECOND), axis=1)
scene.stop_at_time(decimal("6", SECOND))
```

**Sources.** Newton, *Principia* (1687), Law I (Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
