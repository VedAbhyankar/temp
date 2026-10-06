**The question.** A 0.17 kg puck slides over frictionless ice at 3 m/s with nothing pushing it. Beside it a 20 kg sled moves at 2 m/s, pulled forward by one rope with 40 N and held back by another with 40 N. What does each do? At 5 s the rope behind lets go.

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. On the puck there is no force; on the sled the forces sum to 40 − 40 = 0. No net force, no acceleration: the puck keeps **3 m/s** and the sled **2 m/s**, exactly. At 5 s the puck is at 15 m and the sled at 10 m. Then the sled has 40 N on it alone, a = 40/20 = **2 m/s²**: it reaches 4 m/s at **t = 6 s**, 13 m along, and at 8 s moves at 8 m/s, 25 m along, while the puck is at 24 m, still at 3 m/s.

**In the scene.** A flat scene seen from above, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), with no field. The **Puck**, 0.17 kg, at (0, 0) m moving at (3, 0) m/s, with no forces. The **Sled**, 20 kg, at (0, 2) m moving at (2, 0) m/s, with two named forces, "rope ahead" (40, 0) N and "rope behind" (−40, 0) N; the rope behind is scheduled to end at 5 s. Both are bodies with a mass: the acceleration is the net force over the mass. A watch, a question the scene asks as it runs, asks when the sled reaches v_x = 4 m/s. The scene stops at t = 8 s.

**Look.**

*t = 0.* The sled's net force reads (0, 0) N, and its acceleration (0, 0): two forces that cancel are, to the sled, no force at all.

*t = 2.5.* The puck is at 7.5 m and the sled at 5 m. Their velocities are 3 and 2 m/s exactly, each with a range of zero (a range is the interval, value ± radius, that holds every value the number's inputs allow, rounding included): with no acceleration Euler adds nothing to a velocity and declares no error, and the positions carry rounding alone, under 10⁻¹³ m.

*t = 5.* The rope behind lets go. The sled is at 10 m, the calculator's 10 m to within 10⁻¹² m, and its net force is now (40, 0) N, its acceleration (2, 0) m/s².

*t = 6.* The sled's 4 m/s is noticed in the step ending at 6 s, an event. Its window, the stretch of time it surely lies in, runs from 5.99 s to 6.01 s and holds the calculator's 6 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the sled is between 12.9403 and 13.0401 m along, which holds 13 m.

*t = 8.* The puck is at 24 m, still at exactly 3 m/s; the sled at 24.97 ± 0.03 m against the calculator's 25 m, moving at 8 m/s. The scene stops.

**What it shows.** Newton's first law: with no net force a body keeps its velocity, whether it is at rest or moving (T2.5). The puck with no force and the sled with two equal and opposite forces move alike, because only the sum of the forces acts. Mass plays no part while the sum is zero: the light puck and the heavy sled keep their velocities equally well. The law holds in a frame that is not itself accelerating, as this scene's is.

**Try.** Schedule the rope ahead to end at 5 s too: the sled coasts on at 2 m/s, 16 m along at 8 s, and its 4 m/s watch is never answered.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_body(
    "Puck",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
)
sled = scene.add_body(
    "Sled",
    x=Vector2(0.0 * METRE, decimal("2", METRE)),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("20", KILOGRAM),
)
scene.set_force(sled.id, "rope ahead", Vector2(decimal("40", NEWTON), 0.0 * NEWTON))
scene.set_force(sled.id, "rope behind", Vector2(decimal("-40", NEWTON), 0.0 * NEWTON))
scene.schedule_force(sled.id, decimal("5", SECOND), "rope behind", None)
scene.watch_velocity(sled.id, decimal("4", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("8", SECOND))
```

**Sources.** Newton, *Principia* (1687), Law I ("Every body perseveres in its state of rest, or of uniform motion in a right line, unless it is compelled to change that state by forces impress'd thereon", Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the first law, valid only in a frame that is not accelerating).
