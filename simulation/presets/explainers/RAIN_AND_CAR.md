**The question.** Rain falls straight down at 8 m/s. A car drives through it at 6 m/s. How does the rain look from the car?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Seen from the car, the rain's velocity is its own minus the car's: (0, −8) − (6, 0) = **(−6, −8) m/s**, a speed of √(36 + 64) = **10 m/s**, slanting back toward the car's rear by 6 m for every 8 m it falls. One drop starts at (37.5, 50) m, which is 6.25 × (6, 8): seen from the car it comes straight at it along that slant, and it reaches y = 0 at 50 / 8 = **6.25 s**, when the car has driven 6 × 6.25 = 37.5 m and is just beneath it.

**In the scene.** A flat scene. The **Car** starts at (0, 0) m, moving at (6, 0) m/s, and a **Raindrop** at (37.5, 50) m, falling at (0, −8) m/s; neither accelerates. The scene is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when the drop reaches y = 0, and the scene stops there.

**Look.**

*t = 0.* Seen from the car the drop moves at (−6, −8) m/s, 10 m/s, and is (37.5, 50) m away, 62.5 m.

*t = 3.* The car is at (18, 0) m and the drop at (37.5, 26) m. Seen from the car the drop is at (19.5, 26) m, which is 3.25 × (6, 8): on the same slanting line, coming in.

*t = 6.26.* The drop's landing is noticed, an event. Its window, the stretch of time it surely lies in, runs from 6.24 s to 6.26 s and holds 6.25 s, so the event is **validated**: its window holds the calculator's moment for it. The drop came down at exactly 37.5 m along, where the car was at 6.25 s. The scene stops with the car 0.06 m past it.

**What it shows.** The slant of rain on a side window is the car's own velocity, subtracted (T1.10). Nothing about the rain changes; only the body it is seen from does.

**Try.** Drive at 8 m/s: the rain comes at (−8, −8) m/s, 11.314 m/s, at 45°. Stop the car: it falls straight down at 8 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_object(
    "Car",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
drop = scene.add_object(
    "Raindrop",
    x=Vector2(decimal("37.5", METRE), decimal("50", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("-8", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(drop.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction).
