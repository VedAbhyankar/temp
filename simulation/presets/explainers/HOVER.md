**The question.** A 2 kg drone's rotors push up with its weight at 10 m, in the Earth's real pull. What does it do? At 2 s they push 5 N more for 2 s, then its weight at 10 m again. Where is it at 6 s?

**The calculator's answer.** At 10 m the Earth's pull is 9.82019 m/s², so the drone weighs 2 × 9.82019 = **19.6404 N**, and its rotors are set to push exactly that, the weight read from the scene and turned round (`hold = -scene.weight(drone.id)`). Up to 2 s the rotors and the weight cancel: no net force, no acceleration, and the drone stays at **10 m**, at rest. From 2 s the net force is 5 N up, a = 5/2 = **2.5 m/s²**: it reaches 2.5 m/s at **t = 3 s**, 11.25 m up, and 5 m/s at 4 s, 15 m up. Then the rotors push its weight at 10 m again, and by the first law it keeps its 5 m/s: **25 m** up at 6 s. Up there the pull is weaker than at 10 m, by 2h/R of itself for each height h above 10 m, so the rotors push 3 × 10⁻⁵ N more than its weight at 15 m and 9 × 10⁻⁵ N more at 25 m: the drone gains 6 × 10⁻⁵ m/s in the last 2 s.

**In the scene.** A flat scene, stepped every 1 ms, standing on the Earth: its real pull, G M / r² toward its centre below the origin. The **Drone**, 2 kg, a body with a mass (its acceleration is the net force over its mass), starts at (0, 10) m, at rest, with a named force "rotors" of its weight turned round, (0, 19.6404) N, scheduled to become 5 N more at 2 s and (0, 19.6404) N again at 4 s. A watch asks when v_y reaches 2.5 m/s. The scene stops at t = 6 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0346 m/s² to a body's acceleration, 0.35% of its pull, at 5 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* The drone is at (0, 10) m, within 1.2 × 10⁻⁷ m, at rest. Its net force reads (0, 0) ± 2.4 × 10⁻⁷ N: the rotors' push and the weight are one number with opposite signs, and the weight carries the range of the Earth's G M, six parts in a billion (three standard uncertainties), so the sum is zero with a range on both sides of it. The calculator will not say when the velocity reaches 2.5 m/s while the acceleration may be zero (A0.11), and says so in the log.

*t = 3.* The 2.5 m/s is noticed, an event. Its window runs from 2.999 s to 3.000 s and holds the calculator's 3 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the drone is between 11.245 and 11.25 m up, which holds 11.25 m.

*t = 4.* 14.9975 ± 0.0025 m up against the calculator's 15 m, moving at 5.00001 m/s: Euler lags a body that speeds up, by exactly the error it declares. The rotors push its weight at 10 m again; at 15 m that leaves a net force of 3.08 × 10⁻⁵ N up.

*t = 6.* 24.9976 ± 0.0025 m up against the calculator's 25 m, at 5.00007 m/s. The net force has grown to 9.25 × 10⁻⁵ N up as the pull weakened with the climb. The scene stops.

**What it shows.** Hovering and climbing at a steady speed are the same thing to Newton's first law: no net force, no change of velocity, whatever the velocity is. Only during the 2 s burst, with 5 N to spare, does the velocity change. In the real pull a thrust that holds the drone at one height is not quite its weight at another: 15 m higher the drone weighs 5 parts in a million less, and a drone that keeps its rotors steady speeds up by 6 × 10⁻⁵ m/s in 2 s. The calculator's refusal while the drone hovers is the engine declining to guess, which is no failure: it cannot tell a body that never accelerates from one that accelerates by less than its rounding.

**Try.** Make the burst 5 N less in place of 5 N more (`hold - Vector2(0.0 * NEWTON, decimal("5", NEWTON))`): the drone sinks at 2.5 m/s² for 2 s, then, the forces balanced again, goes on down at a steady 5 m/s, passing y = 0 at 5 s and 5 m below it at 6 s, with nothing to stop it until Tier 7. Its 2.5 m/s watch is never answered.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
drone = scene.add_body(
    "Drone",
    x=Vector2(0.0 * METRE, decimal("10", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
hold = -scene.weight(drone.id)
scene.set_force(drone.id, "rotors", hold)
scene.schedule_force(
    drone.id, decimal("2", SECOND), "rotors", hold + Vector2(0.0 * NEWTON, decimal("5", NEWTON))
)
scene.schedule_force(drone.id, decimal("4", SECOND), "rotors", hold)
scene.watch_velocity(drone.id, decimal("2.5", METRE_PER_SECOND), axis=1)
scene.stop_at_time(decimal("6", SECOND))
```

**Sources.** Newton, *Principia* (1687), Law I (Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws"; G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M).
