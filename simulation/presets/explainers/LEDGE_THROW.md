**The question.** From a ledge 9.8 m up, a ball is thrown upward at 4.9 m/s. When does it reach the ground below, and what does the quadratic's other root mean?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Solve 0 = 9.8 + 4.9t − 4.9t², that is t² − t − 2 = 0, giving t = **2 s** or t = **−1 s**. The ball lands at 2 s, moving at 4.9 − 9.8 × 2 = **−14.7 m/s**. The root at −1 s is when a ball on the very same arc would have left the ground. Thrown up from x = 0 at 14.7 m/s, it would pass the ledge going up at 4.9 m/s exactly when this one is thrown. The top comes at t = 0.5 s, 11.025 m up.

**In the scene.** The **Ball** at x = 9.8 m, thrown at 4.9 m/s, a = −9.8 m/s², stepped every 1 ms (dt = 1 ms, one advance of the clock). Two watches, questions the scene asks as it runs, ask when v = 0 and when x = 0, and the scene stops at the second.

**Look.**

*t = 0.5.* The top is noticed at 0.501 s, an event. Its window, the stretch of time it surely lies in, runs from 0.499 s to 0.501 s and holds 0.5 s, and the height over it, 11.0250 m to 11.0299 m, holds 11.025 m, so the event is **validated**: its window holds the calculator's moment for it. The same top as the ball thrown up at 14.7 m/s from the ground: the same arc.

*t = 1.* x = 9.8049 m ± 0.0049 m, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (calculator: 9.8 m). v = −4.9 m/s: back at the ledge, as fast as it was thrown, falling.

*t = 2.001.* The landing is noticed. The window, 1.999 s to 2.002 s, holds 2 s, and the velocity over it, −14.7196 to −14.6902 m/s, holds −14.7 m/s: validated.

**What it shows.** A quadratic's two roots belong to one parabola. The motion that x(t) describes runs before t = 0 as well as after, and the negative root is a real moment of that motion, outside the part this scene runs. The calculator returns both roots and the scene watches forward in time, so only the landing at 2 s is an event here.

**Try.** Add a second ball at x = 0 thrown up at 14.7 m/s: it is the same arc one second ahead. It passes the ledge's 9.8 m going up at 4.9 m/s at t = 1 s, as the ledge ball did at t = 0, and lands at 3 s, one second after it. Or throw the ledge ball down at 4.9 m/s instead: it lands at 1 s.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
ball = scene.add_object(
    "Ball",
    x=decimal("9.8", METRE),
    v=decimal("4.9", METRE_PER_SECOND),
    a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1.
