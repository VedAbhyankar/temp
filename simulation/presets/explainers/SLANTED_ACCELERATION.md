**The question.** A ball leaves (0, 0) m at (10, 14.7) m/s. Its acceleration is given: (−5, −9.8) m/s², slanting back as well as down. When does it stop rising, when does it stop moving forward, and where does it come back to y = 0?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Each axis is a Tier 0 motion of its own. Along, x = 10t − 2.5t² and v_x = 10 − 5t. Up, y = 14.7t − 4.9t² and v_y = 14.7 − 9.8t. It stops rising at **t = 1.5 s**, at **(9.375, 11.025) m**, still moving forward at 2.5 m/s. It stops moving forward at **t = 2 s**, at **(10, 9.8) m**, its farthest along, falling at 4.9 m/s. It is back at y = 0 at **t = 3 s**, at x = 30 − 22.5 = **7.5 m**, moving at (−5, −14.7) m/s. That is 2.5 m short of its farthest point: it has come back.

**In the scene.** A flat scene. The **Ball** starts at (0, 0) m, moving at (10, 14.7) m/s, with a = (−5, −9.8) m/s², and is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Three watches, questions the scene asks as it runs, ask when v_y reaches 0, when v_x reaches 0 and when y reaches 0; the scene stops at the third.

**Look.**

*t = 1.* (7.5025 ± 0.0025, 9.8049 ± 0.0049) m, where each ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The calculator's is (7.5, 9.8) m; v = (5, 4.9) m/s. Euler declares its error on each axis by that axis's own acceleration: ½ × 5 × 1 × 0.001 = 0.0025 m along, and ½ × 9.8 × 1 × 0.001 = 0.0049 m up.

*t = 1.5.* v_y reaches zero in the step ending at 1.5 s, an event. Its window, the stretch of time it surely lies in, runs from 1.499 s to 1.501 s and holds the calculator's 1.5 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 9.3725 and 9.3850 m along and between 11.0250 and 11.0397 m up, which holds (9.375, 11.025) m. The top comes before the farthest point along.

*t = 2.* v_x reaches zero in the step ending at 2 s. The window, 1.999 s to 2.001 s, holds 2 s: **validated**. Over it the ball is between 9.999997 and 10.010003 m along and between 9.7951 and 9.8245 m up, which holds (10, 9.8) m. For that instant it moves straight down, at 4.9 m/s.

*t = 2.5.* (9.38125 ± 0.00625, 6.13725 ± 0.01225) m, against the calculator's (9.375, 6.125) m; v = (−2.5, −9.8) m/s. It is coming back.

*t = 3.001.* y = 0 is noticed. The window, 2.999 s to 3.003 s, holds 3 s: **validated**. Over it the ball is between 7.4850 and 7.5200 m along, which holds 7.5 m, and moves between −5.015 and −4.995 m/s along. The scene stops.

**What it shows.** Here the acceleration is not along an axis, and the velocity is not along the acceleration. Each axis still moves on its own, and the path is still a parabola, but its axis lies along a, tilted back from the upright. So the top (v_y = 0) and the farthest point along (v_x = 0) come at different moments, and the ball lands nearer than its farthest point.

The independence of the axes is not special to x and y: it holds along any two perpendicular directions. Taken along a and across it, this is a launch like the 45° one: steady across, and Tier 0's thrown ball along a. But reading the motion in those tilted axes takes a projection, the dot product, which is Tier 3's (T1.3). The scene reads it in x and y, where both axes accelerate.

**Try.** Give it a = (−10, −9.8) m/s². The top still comes at 1.5 s, since nothing up has changed, now at (3.75, 11.025) m. It stops moving forward at 1 s, 5 m along. It is back at y = 0 at 3 s, at x = −15 m: behind where it started.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
    a=Vector2(
        decimal("-5", METRE_PER_SECOND_SQUARED), decimal("-9.8", METRE_PER_SECOND_SQUARED)
    ),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=0)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration, axis by axis).
