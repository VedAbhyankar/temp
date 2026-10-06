**The question.** On the Moon a 10 kg crate weighs a sixth of what it weighs on Earth. Is it any easier to get moving? Push it level with 50 N while it drops from 5 m, beside a crate that is only dropped. There is no ground in Tier 2 to rest it on, so both fall as they go.

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The Moon's field is 1.62 m/s² (NASA's Moon fact sheet), so the crate's weight is 10 × 1.62 = **16.2 N**, against 98 N on Earth. Its mass is 10 kg on both. The push acts on the mass, and the weight plays no part in it: a_x = 50/10 = **5 m/s²**, as on Earth, so the crate reaches 5 m/s along at **t = 1 s**. Down, a_y = 16.2/10 = 1.62 m/s², and from 5 m both crates land at t = √(2 × 5/1.62) = **2.484520 s**, the pushed one ½ × 5 × t² = **15.432 m** along, moving at (12.4226, −4.0249) m/s.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock), with the Moon's field, (0, −1.62) m/s². The **Pushed crate**, 10 kg, starts at rest at (0, 5) m, with a force "push" of (50, 0) N that lasts through the whole run; the **Dropped crate**, 10 kg, at rest beside it, has no named force. Each is a body with a mass, whose acceleration is the net force over its mass. Three watches, questions the scene asks as it runs, ask when the pushed crate reaches v_x = 5 m/s and when each reaches y = 0; the scene stops at the dropped crate's landing.

**Look.**

*t = 0.* Each crate's weight reads (0, −16.2) N. The pushed crate's net force is (50, −16.2) N and its acceleration (5, −1.62) m/s²; the dropped crate's acceleration is (0, −1.62) m/s².

*t = 1.001.* The pushed crate's 5 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 0.999 s to 1.001 s and holds the calculator's 1 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the crate is between 2.49 and 2.505 m along and between 4.1884 and 4.1932 m up, which holds (2.5, 4.19) m.

*t = 2.* Both crates are at 1.7616 ± 0.0016 m up, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), against the calculator's 1.76 m: the push along changes nothing in the fall. The pushed one is at 9.995 ± 0.005 m along, the calculator's 10 m, moving at 10 m/s along.

*t = 2.486.* Both landings are noticed in the same step. Each window, 2.484 s to 2.486 s, holds 2.484520 s: **validated**. Over it the pushed crate is between 15.4132 and 15.4505 m along, which holds 15.432 m. The scene stops.

**What it shows.** Mass is not weight. Weight is the pull of a field on a mass, m g, and changes from world to world; mass is how hard the body is to speed up, and goes wherever the body goes. The Moon makes the crate lighter to hold up but no easier to get moving: the same push gives the same 5 m/s² along. (In MIT 8.01's Lecture 7, "weight" is what a scale reads, the push of the floor; Tier 2 has no floor, so here weight means the field's pull, m g.)

**Try.** Set the field to Earth's, (0, −9.8) m/s²: the crate now weighs 98 N and both land at 1.010153 s, the pushed one 2.551 m along, and still it reaches 5 m/s along at 1 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-1.62", METRE_PER_SECOND_SQUARED))
)
pushed = scene.add_body(
    "Pushed crate",
    x=Vector2(0.0 * METRE, decimal("5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("10", KILOGRAM),
)
scene.set_force(pushed.id, "push", Vector2(decimal("50", NEWTON), 0.0 * NEWTON))
dropped = scene.add_body(
    "Dropped crate",
    x=Vector2(0.0 * METRE, decimal("5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("10", KILOGRAM),
)
scene.watch_velocity(pushed.id, decimal("5", METRE_PER_SECOND), axis=0)
scene.watch_position(pushed.id, 0.0 * METRE, axis=1)
scene.stop_when(scene.watch_position(dropped.id, 0.0 * METRE, axis=1))
```

**Sources.** NASA NSSDC, *Moon Fact Sheet* (nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html: surface gravity 1.62 m/s²); MIT 8.01 Fall 1999 (Lewin), Lecture 7, "Weight, Perceived Gravity, and Weightlessness"; Shiffman, *The Nature of Code*, Chapter 2, "Forces" ("Weight vs. Mass": weight "is technically the force of gravity on an object").
