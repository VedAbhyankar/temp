**The question.** A 2 kg rocket stands on the ground. Its motor pushes it straight up with 50 N for 2 s and then burns out. How fast and how high is it at burnout, how high does it go, and when does it come down?

**The calculator's answer.** The Earth's real pull is 9.82022 m/s² at the ground, so the rocket weighs 2 × 9.82022 = 19.6404 N there. While the motor burns, the net force is the thrust less the weight, 50 − 19.6404 = **30.3596 N** up, so a = 30.3596/2 = **15.1798 m/s²**. At burnout, **t = 2 s**, it moves at **30.3596 m/s**, **30.3596 m** up: at 2 s, ½·a·t² and a·t are one number. After that only its weight acts, with the pull at 30.36 m, 9.82013 m/s²: it coasts up for 30.3596/9.82013 = 3.09156 s more, to its top at **t = 5.09156 s**, 30.3596 + 30.3596²/(2 × 9.82013) = **77.289 m** up. It falls back past 30.36 m at **t = 8.18311 s**, as fast as it went up past it, and lands at **t = 9.05904 s**, moving down at 38.961 m/s. Over the coast the pull varies by 2 parts in 10⁵, weaker at the top and stronger near the ground than at 30 m; the calculator keeps the pull where the coast began and carries what that leaves out as a bounded error, 0.14 ms on the landing's moment (A5.28).

**In the scene.** A flat scene, x along and y up, stepped every 1 ms, standing on the Earth: its real pull, G M / r² toward its centre below the origin. The **Rocket**, 2 kg, a body with a mass (its acceleration is the net force over its mass), starts at rest at (0, 0) m, with a force "thrust" of (0, 50) N, scheduled to end at 2 s. Three watches ask when it reaches y = 30.36 m, its height at burnout to the centimetre (twice: going up and coming down), when v_y reaches 0 and when it reaches y = 0; the scene stops at the landing. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0396 m/s² to a body's acceleration, 0.40% of its pull, at 39 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* The net force reads (0, 30.3596) N, the thrust's 50 N up less the weight's 19.6404 N down, and the acceleration (0, 15.1798) m/s².

*t = 1.* It is at 7.5823 ± 0.0076 m, against the calculator's 7.58989 m, rising at 15.1798 m/s.

*t = 2.* Burnout. It is at 30.3444 ± 0.015 m against the calculator's 30.3596 m, rising at 30.3596 m/s. The thrust ends; the net force is now the weight alone, (0, −19.6403) N, and the acceleration (0, −9.82013) m/s².

*t = 2.001.* The way up past 30.36 m is noticed, an event. Its window runs from 2.000 s to 2.002 s and holds the calculator's 2.00001 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the rocket is between 30.3292 and 30.4203 m up.

*t = 5.092.* The top is noticed. The window, 5.091 s to 5.092 s, holds 5.09156 s: **validated**. Over it the rocket is between 77.259 and 77.3197 m up, which holds 77.2888 m.

*t = 8.184.* The way down past 30.36 m: the window, 8.182 s to 8.186 s, holds 8.18311 s: **validated**. Over it it falls at 30.3478 to 30.3871 m/s, which holds 30.3594 m/s.

*t = 9.06.* The landing is noticed. The window, 9.058 s to 9.061 s, holds 9.05904 s: **validated**. Over it it falls at 38.9503 to 38.9798 m/s, which holds 38.9612 m/s. The scene stops.

**What it shows.** Two forces, one of them switched off. While the motor burns, the rocket's acceleration is the net of thrust and weight over its mass; after burnout it is a thrown ball, Tier 0's rocket now with a cause. A real rocket gets lighter as it burns its fuel; here its mass never changes (A2.1), so the burn is the simplest one there is. The thrust itself is the third law: the motor pushes the exhaust down and the exhaust pushes the rocket up.

**Try.** Make the rocket 4 kg: the same motor now gives only 50/4 − 9.82022 = 2.67978 m/s², and the rocket tops out at 6.822 m at 2.54577 s and is down again at 3.72450 s, and so stays below 30.36 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
rocket = scene.add_body(
    "Rocket",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
scene.set_force(rocket.id, "thrust", Vector2(0.0 * NEWTON, decimal("50", NEWTON)))
scene.schedule_force(rocket.id, decimal("2", SECOND), "thrust", None)
scene.watch_position(rocket.id, decimal("30.36", METRE), axis=1)
scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma; the third law's jet action, air let out of a balloon); Newton, *Principia* (1687), Law II (Motte's translation, 1729); G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M).
