**The question.** The same two skaters, 50 kg and 100 kg, stand 10 m apart on frictionless ice holding a rope, and pull it in with a steady 30 N. Where do they meet, and when?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The rope pulls each toward the other with 30 N, an equal and opposite pair. The light skater accelerates at 30/50 = **0.6 m/s²**, the heavy one at 30/100 = **0.3 m/s²**, so the gap closes at 0.9 m/s²: ½ × 0.9 × t² = 10 m at **t = √(200/9) = 4.714045 s**. By then the light skater has moved ½ × 0.6 × t² = **6.667 m** and the heavy one 3.333 m: they meet two thirds of the way across, at 6.667 m from where the light skater started, moving at 2.8284 and 1.4142 m/s.

**In the scene.** A flat scene seen from above, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), with no field. The **Light skater**, 50 kg, starts at rest at (0, 0) m and the **Heavy skater**, 100 kg, at rest at (10, 0) m; each is a body with a mass, whose acceleration is the net force over its mass. One pair of forces, "rope": (30, 0) N on the light skater and (−30, 0) N on the heavy one, from the start to the end of the run. A watch, a question the scene asks as it runs, asks when the two are level along x, and the scene stops there.

**Look.**

*t = 0.* The light skater reads (30, 0) N and (0.6, 0) m/s², the heavy one (−30, 0) N and (−0.3, 0) m/s².

*t = 2.* The light skater is at 1.194 ± 0.006 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), the calculator's 1.2 m, moving at 1.2 m/s; the heavy one at 9.403 ± 0.003 m, the calculator's 9.4 m, moving at −0.6 m/s. The light one has covered twice the heavy one's distance, as it will all the way.

*t = 4.72.* The meeting is noticed, an event. Its window, the stretch of time it surely lies in, runs from 4.71 s to 4.73 s and holds the calculator's 4.714045 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the light skater is between 6.6270 and 6.7119 m and the heavy one between 6.6441 and 6.6865 m, and both ranges hold 6.667 m. The light one moves at 2.826 to 2.838 m/s, holding 2.8284 m/s, the heavy one at −1.419 to −1.413 m/s, holding −1.4142 m/s. The scene stops; run on, they would pass through each other, since nothing in Tier 2 makes them touch (S0.10).

**What it shows.** The third law with a meeting: the rope's pull is one pair of forces, so the lighter body does twice the moving. The meeting point divides the gap in the inverse ratio of the masses, 50 × 6.667 = 100 × 3.333: the point that does not move while they pull, which Tier 4 names the centre of mass.

**Try.** Make both skaters 75 kg: they meet halfway, at 5 m, after exactly 5 s, each moving at 2 m/s.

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
    x=Vector2(decimal("10", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
)
scene.set_force_pair(light.id, heavy.id, "rope", Vector2(decimal("30", NEWTON), 0.0 * NEWTON))
scene.stop_when(scene.watch_meeting(light.id, heavy.id, axis=0))
```

**Sources.** Newton, *Principia* (1687), Law III ("the mutual actions of two bodies upon each other are always equal, and directed to contrary parts", Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
