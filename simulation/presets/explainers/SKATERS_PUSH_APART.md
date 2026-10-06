**The question.** Two skaters stand together on frictionless ice, one of 50 kg and one of 100 kg, and push each other apart with 200 N for half a second. How fast does each move off?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Newton's third law: the light skater pushes the heavy one with 200 N, and the heavy one pushes back on the light one with 200 N the other way. One push, two ends. The light skater's acceleration is −200/50 = **−4 m/s²**, the heavy one's 200/100 = **2 m/s²**. Halfway through, at **t = 0.25 s**, they move at −1 and 0.5 m/s; after 0.5 s, at **−2 m/s** and **+1 m/s**, and they glide on so. At 2 s the light skater is at −3.5 m and the heavy one at 2.75 m.

**In the scene.** A flat scene seen from above, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), with no field. The **Light skater**, 50 kg, starts at rest at (0, 0) m and the **Heavy skater**, 100 kg, at rest at (1, 0) m; each is a body with a mass, whose acceleration is the net force over its mass. One call sets the push as a pair (`set_force_pair`): "push" of (200, 0) N on the heavy skater and its opposite, (−200, 0) N, on the light one (S2.5). Another schedules the pair's end at 0.5 s. Two watches, questions the scene asks as it runs, ask when the light skater reaches v_x = −1 m/s and when the heavy one reaches 0.5 m/s. The scene stops at t = 2 s.

**Look.**

*t = 0.* The light skater's push reads (−200, 0) N and its acceleration (−4, 0) m/s²; the heavy skater's (200, 0) N and (2, 0) m/s². Both forces carry one name, "push".

*t = 0.25.* Both watches answer in the step ending at 0.25 s, two events. The window of each, the stretch of time it surely lies in, runs from 0.24 s to 0.26 s and holds the calculator's 0.25 s, so both events are **validated**: a window holds the calculator's moment for its event. Over it the light skater is between −0.1353 and −0.1055 m, holding the calculator's −0.125 m, and the heavy one between 1.0528 and 1.0676 m, holding 1.0625 m.

*t = 0.5.* The push ends for both at once: the pair was scheduled together. The light skater is at −0.49 ± 0.01 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), moving at −2 m/s, the heavy one at 1.245 ± 0.005 m moving at 1 m/s.

*t = 2.* The light skater is at −3.49 ± 0.01 m against the calculator's −3.5 m, the heavy one at 2.745 ± 0.005 m against 2.75 m, each at its own steady speed. The scene stops.

**What it shows.** The third law: forces come in pairs, equal and opposite, one on each body, so the scene sets, schedules and ends them as one (S2.5). The same force on unequal masses gives accelerations, and so velocities, in the inverse ratio of the masses: the lighter skater moves off twice as fast. Mass times velocity comes out equal and opposite, 50 × 2 = 100 × 1 kg·m/s: a quantity Tier 4 names, momentum.

**Try.** Let them push for 1 s instead, the pair's end scheduled at 1 s: they move off at −4 and +2 m/s, and at 2 s the calculator has them at −6 m and 4 m.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
light = scene.add_body(
    "Light skater",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("50", KILOGRAM),
)
heavy = scene.add_body(
    "Heavy skater",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
)
scene.set_force_pair(heavy.id, light.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
scene.schedule_force_pair(heavy.id, light.id, decimal("0.5", SECOND), "push", None)
scene.watch_velocity(light.id, decimal("-1", METRE_PER_SECOND), axis=0)
scene.watch_velocity(heavy.id, decimal("0.5", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** Newton, *Principia* (1687), Law III ("To every Action there is always opposed an equal Reaction", Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (contact forces as pairs, equal in magnitude and opposite in direction; the recoil of a gun).
