**The question.** A ball is thrown from the ground at (5, 14.7) m/s toward a wall 10 m away. How high up the wall does it arrive, and is it still rising then?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The axis along answers when: 5t = 10 at **t = 2 s**. The axis up answers where: y = 14.7 × 2 − 4.9 × 2² = **9.8 m**, with v_y = 14.7 − 9.8 × 2 = −4.9 m/s. It is **already falling**, at v = (5, −4.9) m/s. Its top came earlier, at 1.5 s, at (7.5, 11.025) m, 2.5 m short of the wall.

**In the scene.** A flat scene. The **Ball** starts at (0, 0) m, moving at (5, 14.7) m/s, with a = (0, −9.8) m/s², and is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). The wall is a watch, a question the scene asks as it runs, for when x = 10 m; it is drawn as an upright dashed line, and the scene stops there. A second watch asks when v_y reaches 0. The wall stops no ball: the watch notices the ball there and does nothing more, since walls, like every collision, belong to Tier 7.

**Look.**

*t = 1.* (5, 9.8049 ± 0.0049) m, where ± 0.0049 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The calculator's is (5, 9.8) m; v = (5, 4.9) m/s. Along, with no acceleration, it is the calculator's to rounding.

*t = 1.5.* The top is noticed in the step ending at 1.5 s, an event. Its window, the stretch of time it surely lies in, runs from 1.499 s to 1.501 s and holds 1.5 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 7.495 and 7.505 m along and between 11.0250 and 11.0397 m up, which holds (7.5, 11.025) m.

*t = 2.* The wall is reached in the step ending at 2 s. The window, 1.999 s to 2.001 s, holds the calculator's 2 s: **validated**. Over it the ball is between 9.7951 and 9.8245 m up, which holds 9.8 m. v_y lies between −4.9098 and −4.8902 m/s: surely falling. The scene stops.

**What it shows.** Hitting a target at a given distance is two questions, one per axis. Along: when does it get there? Up: where is it then? The independence of the axes is used here as a method.

**Try.** Throw it twice as fast along, at (10, 14.7) m/s. It reaches the wall at 1 s, at the same 9.8 m up, but still rising, at 4.9 m/s. Its top would come at 1.5 s, after the scene has stopped, so the v_y watch never answers.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), decimal("14.7", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, decimal("10", METRE), axis=0))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 4, "The Motion of Projectiles" (the horizontal and vertical motions, each answered on its own).
