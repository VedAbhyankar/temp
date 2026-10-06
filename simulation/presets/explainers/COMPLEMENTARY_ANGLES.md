**The question.** Five balls leave the ground together at 20 m/s, at 15°, 30°, 45°, 60° and 75°. Where does each land, and when?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. A ball launched at angle θ is in the air for T = 2v sin θ / g and lands R = v² sin 2θ / g away. Since sin 2θ = sin(180° − 2θ), the angles θ and 90° − θ land at one place:

| angle | in the air | lands at |
|---|---|---|
| 15° | 1.0564 s | 20.408 m |
| 30° | 2.0408 s | 35.348 m |
| 45° | 2.8862 s | **40.816 m**, the farthest |
| 60° | 3.5348 s | 35.348 m |
| 75° | 3.9426 s | 20.408 m |

**In the scene.** A flat scene. Five balls named by their angles, all at (0, 0) m, launched by `polar(20 m/s, θ)`, all with a = (0, −9.8) m/s², and are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Each has a watch, a question the scene asks as it runs, for its landing; the scene stops at the last, the 75° ball's.

**Look.**

*t = 1.* The 15° ball is nearly down, 0.2813 ± 0.0049 m up, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (the calculator: 0.2764 m), and 19.3185 m along; the 75° ball is 14.4234 m up but only 5.1764 m along.

*t = 1.058.* The 15° ball lands. The landing is an event, and its window, the stretch of time it surely lies in, runs from 1.056 s to 1.059 s. It holds 1.056404 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 20.4004 and 20.4583 m along, which holds 20.408 m.

*t = 2.042, 2.888, 3.536.* The 30°, 45° and 60° balls land, each window holding the calculator's moment: **validated**. The 30° ball is between 35.3338 and 35.3858 m along, the 60° ball between 35.34 and 35.37 m: one place, 1.494 s apart. The 45° ball, between 40.8142 and 40.8566 m, is the farthest.

*t = 3.944.* The 75° ball lands. The window, 3.942 s to 3.945 s, holds 3.942554 s: **validated**. It is between 20.4053 and 20.4208 m along: where the 15° ball landed, 2.886 s later. The scene stops.

**What it shows.** Galileo's result: the range is largest at 45° and equal for angles as far above 45° as below it. The steep throw spends longer in the air but moves along more slowly, and the two trade exactly. There is no ground at Tier 1: nothing stops a ball at y = 0 (collisions come at Tier 7), so each lands, is noticed, and goes on falling. When the scene stops the 15° ball is 55.79 m below its launch.

**Try.** Change 15° and 75° to 20° and 70°: both land 26.236 m away, at 1.3960 s and 3.8355 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
for angle in ("15", "30", "45", "60", "75"):
    ball = scene.add_object(
        f"{angle} degrees",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal(angle, DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** Galileo, *Two New Sciences*, Fourth Day, Proposition VIII (ranges at angles equally above and below 45° are equal); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
