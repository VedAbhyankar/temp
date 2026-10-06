**The question.** A ball rolls off a table 1.225 m high at 3 m/s; at the same moment another is let go from the table's edge. Which reaches the floor first?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Both leave with no upward speed, so both fall as y = 1.225 − 4.9t², and both reach y = 0 at **t = 0.5 s**, falling at 4.9 m/s. The rolled ball lands 3 × 0.5 = **1.5 m** out; the dropped one directly below the edge.

**In the scene.** A flat scene, the floor at y = 0. The **Rolled ball** and the **Dropped ball** at (0, 1.225) m, moving at (3, 0) and (0, 0) m/s, both with a = (0, −9.8) m/s², and are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Each has a watch, a question the scene asks as it runs, for the floor; the scene stops at the dropped ball's.

**Look.**

*t = 0.25.* Both are 0.919975 ± 0.0012 m up, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (the calculator: 0.91875 m). The rolled ball is 0.75 m out.

*t = 0.501.* Both landings are noticed in the same step. Each landing is an event, and the window of each, the stretch of time it surely lies in, runs from 0.499 s to 0.502 s. The window holds 0.5 s for each, so both events are **validated**: a window holds the calculator's moment for its event. Over it the rolled ball is between 1.497 and 1.506 m along, which holds 1.5 m; the dropped ball is at exactly 0. The scene stops.

**What it shows.** The classic demonstration of the independence of the axes: moving along does not keep a ball up. Seen from the side, the two balls are level at every moment, and their heights are the same numbers at every step.

**Try.** Roll the ball at 6 m/s: it lands 3 m out, still at 0.5 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
for name, along in (("Rolled ball", "3"), ("Dropped ball", "0")):
    ball = scene.add_object(
        name,
        x=Vector2(0.0 * METRE, decimal("1.225", METRE)),
        v=Vector2(decimal(along, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (the horizontal and vertical motions of a projectile are independent).
