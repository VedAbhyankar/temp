**The question.** A 1 kg drone lifts off with a thrust of (3, 14.8, 4) N, along no axis, for 2 s, then cuts out. How much work does the thrust do, and along which axes?

**The calculator's answer.** The net force, thrust plus the weight, (0, −9.82022, 0) N in the Earth's real pull at the ground, is (3, 4.97978, 4) N. From rest the drone moves in a straight line along it: at 2 s it is at (6, 9.95955, 8) m, moving at (6, 9.95955, 8) m/s, 14.1137 m/s, with 99.596 J of kinetic energy. The thrust's work is F · d = 3 × 6 + 14.8 × 9.95955 + 4 × 8 = 18 + 147.401 + 32 = **197.401 J**, along all three axes. The weight's is −9.82022 × 9.95955 = **−97.805 J**, along y alone. Then the drone coasts. It tops out at **3.01419 s**, 15.0100 m up, and lands at **4.76261 s**. There the weight's work is back to zero, and the kinetic energy is all the thrust's **197.401 J**: √394.802 = 19.8696 m/s.

**In the scene.** A solid scene of three axes standing on the Earth (`set_planet("earth")`). The **Drone** has a mass of 1 kg. It starts at the origin and at rest, with one named force, thrust = (3, 14.8, 4) N. A scheduled change ends the thrust at 2 s. It is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.38% of its pull, at 19.9 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* x = (1.4985 ± 0.0015, 2.4874 ± 0.0025, 1.998 ± 0.002) m, where each ± is a range, against the calculator's (1.5, 2.48989, 2) m, and v = (3, 4.97978, 4) m/s, with 24.899 J of kinetic energy. The thrust has done 49.301 ± 0.049 J of work and the weight −24.427 ± 0.049 J. The thrust works at 98.701 W, 3 × 3 + 14.8 × 4.97978 + 4 × 4, while the weight takes energy at 48.903 W.

*t = 2.* The thrust cuts out at (5.997 ± 0.003, 9.9546 ± 0.005, 7.996 ± 0.004) m, the drone moving at (6, 9.95957, 8) m/s with 99.596 J. The thrust has done **197.303 ± 0.099 J**, which holds 197.401 J at its upper end, and the weight −97.76 ± 0.29 J.

*t = 3.015.* v_y = 0 is noticed, an event. Its window runs from 3.014 s to 3.015 s and holds 3.01419 s, so the event is **validated**: its window holds the calculator's moment for it. At the top the calculator's drone moves at (6, 0, 8) m/s: 50 J is still kinetic, and 147.40 J is potential, at 15.0100 m. The readings give 49.9997 J and 147.40 ± 0.2 J.

*t = 4.764.* The landing is noticed. The window, 4.762 s to 4.765 s, holds 4.76261 s: **validated**. The calculator has the drone arriving at (6, −17.1698, 8) m/s, 19.8696 m/s: **197.40 J**, the thrust's work. The scene stops.

**What it shows.** The dot product sums a force's work axis by axis: in three axes, F · d = F_x d_x + F_y d_y + F_z d_z. The sideways parts of the thrust, 3 N and 4 N, did 50 J between them. The drone keeps that 50 J as its horizontal motion: at the top, ½ × (6² + 8²) = 50 J.

**Try.** Thrust straight up instead, (0, 14.8, 0) N. The thrust does 147.401 J (it reads 147.328 ± 0.074 J). The drone tops out at the same 15.0100 m at the same 3.01419 s, and lands at 4.76261 s straight down, at 17.1698 m/s with 147.40 J: the 50 J the sideways thrust gave is gone.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
drone = scene.add_body(
    "Drone",
    x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
    v=Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.set_force(
    drone.id,
    "thrust",
    Vector3(decimal("3", NEWTON), decimal("14.8", NEWTON), decimal("4", NEWTON)),
)
scene.schedule_force(drone.id, decimal("2", SECOND), "thrust", None)
scene.watch_velocity(drone.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(drone.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (work as force dot displacement, the work–energy theorem); Lecture 3, "Vectors" (the dot product, in three dimensions); Daniel Shiffman, *The Nature of Code* (2024), Chapter 5, "Autonomous Agents", section "The Dot Product".
