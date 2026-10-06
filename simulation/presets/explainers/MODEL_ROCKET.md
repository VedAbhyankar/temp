**The question.** A 2 kg rocket stands on the ground. Its motor pushes it straight up with 50 N for 2 s and then burns out. How fast and how high is it at burnout, how high does it go, and when does it come down?

**The calculator's answer.** While the motor burns, the net force is the thrust less the weight, 50 − 2 × 9.8 = **30.4 N** up, so a = 30.4/2 = **15.2 m/s²**. At burnout, **t = 2 s**, it moves at **30.4 m/s**, **30.4 m** up. After that only its weight acts: it coasts up for 30.4/9.8 = 3.102041 s more, to its top at **t = 5.102041 s**, 30.4 + 30.4²/19.6 = **77.551 m** up. It falls back past 30.4 m at **t = 8.204082 s**, as fast as it went up past it, and lands at **t = 9.080324 s**, moving down at 38.987 m/s.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms, in Earth's field, (0, −9.8) m/s². The **Rocket**, 2 kg, a body with a mass (its acceleration is the net force over its mass), starts at rest at (0, 0) m, with a force "thrust" of (0, 50) N, scheduled to end at 2 s. Three watches ask when it reaches y = 30.4 m (twice: going up and coming down), when v_y reaches 0 and when it reaches y = 0; the scene stops at the landing.

**Look.**

*t = 0.* The net force reads (0, 30.4) N, the thrust's 50 N up less the weight's 19.6 N down, and the acceleration (0, 15.2) m/s².

*t = 1.* It is at 7.5924 ± 0.0076 m, against the calculator's 7.6 m, rising at 15.2 m/s.

*t = 2.* Burnout. It is at 30.3848 ± 0.015 m against the calculator's 30.4 m, rising at 30.4 m/s. The thrust ends; the net force is now the weight alone, (0, −19.6) N, and the acceleration (0, −9.8) m/s².

*t = 2.001.* The way up past 30.4 m is noticed, an event. Its window runs from 1.999 s to 2.002 s and holds the calculator's 2 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the rocket is between 30.3392 and 30.4608 m up.

*t = 5.103.* The top is noticed. The window, 5.102 s to 5.103 s, holds 5.102041 s: **validated**. Over it the rocket is between 77.5206 and 77.5814 m up, which holds 77.551 m.

*t = 8.205.* The way down past 30.4 m: the window, 8.203 s to 8.207 s, holds 8.204082 s: **validated**. Over it it falls at 30.389 to 30.429 m/s, which holds 30.4 m/s.

*t = 9.081.* The landing is noticed. The window, 9.079 s to 9.083 s, holds 9.080324 s: **validated**. Over it it falls at 38.974 to 39.013 m/s, which holds 38.987 m/s. The scene stops.

**What it shows.** Two forces, one of them switched off. While the motor burns, the rocket's acceleration is the net of thrust and weight over its mass; after burnout it is a thrown ball, Tier 0's rocket now with a cause. A real rocket gets lighter as it burns its fuel; here its mass never changes (A2.1), so the burn is the simplest one there is. The thrust itself is the third law: the motor pushes the exhaust down and the exhaust pushes the rocket up.

**Try.** Make the rocket 4 kg: the same motor now gives only 50/4 − 9.8 = 2.7 m/s², and the rocket tops out at 6.888 m at 2.551020 s and is down again at 3.736628 s, and so stays below 30.4 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
rocket = scene.add_body(
    "Rocket",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
scene.set_force(rocket.id, "thrust", Vector2(0.0 * NEWTON, decimal("50", NEWTON)))
scene.schedule_force(rocket.id, decimal("2", SECOND), "thrust", None)
scene.watch_position(rocket.id, decimal("30.4", METRE), axis=1)
scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma; the third law's jet action, air let out of a balloon); Newton, *Principia* (1687), Law II (Motte's translation, 1729).
