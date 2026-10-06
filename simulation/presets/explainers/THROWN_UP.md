**The question.** A ball is thrown straight up at 14.7 m/s. How high does it go, when does it turn, and how fast is it moving when it comes back to the hand?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The ball stops rising when v = v₀ + at = 0: t = 14.7 / 9.8 = **1.5 s**. Its height then is v₀²/(2g) = 216.09 / 19.6 = **11.025 m**. It is back at x = 0 when 14.7t − 4.9t² = 0: at t = 0, when it leaves, and at **t = 3 s**, moving at 14.7 − 9.8 × 3 = **−14.7 m/s**. The rise and the fall take the same time, and it comes back as fast as it left.

**In the scene.** The **Ball** at x = 0 m, thrown at 14.7 m/s, a = −9.8 m/s², stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Two watches, questions the scene asks as it runs, ask when its velocity reaches 0, the top, and when it reaches x = 0, the return; the scene stops at the return. Leaving the hand at t = 0 is no return: an answer to a watch is an event, an event is a crossing, and the ball starts on the mark.

**Look.**

*t = 1.* x = 9.8049 m ± 0.0049 m, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (calculator: 9.8 m). v = 4.9 m/s, rising.

*t = 1.5.* The velocity crosses zero at the step ending at 1.500 s. The top is an event, and its window, the stretch of time it surely lies in, runs from 1.499 s to 1.501 s. It holds the calculator's 1.5 s, so the event is **validated**: its window holds the calculator's moment for it. Over the window the height lies between 11.0250 m and 11.0397 m. The calculator's 11.025 m is at its very edge: Euler's height runs high by exactly the error it declares, ½ × 9.8 × 1.5 × 0.001 = 0.00735 m.

*t = 2.* x = 9.8098 m ± 0.0098 m, v = −4.9 m/s, falling: the same height as at 1 s, the same speed the other way.

*t = 3.001.* The return is noticed. The window, 2.999 s to 3.003 s, holds 3 s; the velocity lies between −14.7294 and −14.6902 m/s and holds −14.7 m/s: **validated**. The scene stops.

**What it shows.** The motion is symmetric about the top: equal heights at equal times before and after it, equal speeds in opposite directions. At the top the velocity is zero but the acceleration is still −9.8 m/s²: the ball is not at rest there for any length of time. The velocity graph is one straight line through zero, and the position graph one parabola.

**Try.** Throw at 29.4 m/s: up for 3 s, to 44.1 m, back at 6 s. Add a watch for x = 5 m: it fires twice, once going up and once coming down, and the calculator gives both moments.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
ball = scene.add_object(
    "Ball",
    x=0.0 * METRE,
    v=decimal("14.7", METRE_PER_SECOND),
    a=decimal("-9.8", METRE_PER_SECOND_SQUARED),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2 (vertical motion under gravity's constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1.
