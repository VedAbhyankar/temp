**The question.** A ball leaves a 44.1 m tower moving level at 10 m/s. What path does it trace, and where does it land?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Along, the ball covers 10 m each second: 10, 20, 30 m at 1, 2, 3 s. Down, it falls from rest: 4.9, 19.6, 44.1 m at 1, 2, 3 s, as the squares of the times, 1 : 4 : 9. So the distance fallen is as the square of the distance along: y = 44.1 − 0.049x², half of a parabola with its vertex at the launch. It lands at **t = 3 s**, **30 m** out, moving at (10, −29.4) m/s.

**In the scene.** A flat scene. The **Ball** starts at (0, 44.1) m, moving at (10, 0) m/s, with a = (0, −9.8) m/s², and is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when y = 0, and the scene stops there. The strobe marks the ball once a second.

**Look.**

*t = 1.* x = (10, 39.2049 ± 0.0049) m, where ± 0.0049 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The calculator says (10, 39.2) m: 10 m along, 4.9 m down.

*t = 2.* x = (20, 24.5098 ± 0.0098) m against the calculator's (20, 24.5) m: twice as far along, four times as far down.

*t = 3.001.* The landing is noticed. The landing is an event, and its window, the stretch of time it surely lies in, runs from 2.999 s to 3.002 s. It holds 3 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 29.99 and 30.02 m along, which holds 30 m. The scene stops.

**What it shows.** Galileo's first theorem of projectile motion: a uniform motion along combined with a naturally accelerated motion down traces a semi-parabola. The strobe marks are equally spaced along and spaced as 1, 3, 5 down: Tier 0's odd numbers, now drawn sideways.

**Try.** Launch it at 20 m/s: the fall still takes 3 s, and it lands 60 m out, on a parabola twice as wide.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("44.1", METRE)),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED)),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** Galileo, *Two New Sciences*, Fourth Day, Theorem I, Proposition I (the path of a projectile is a semi-parabola); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
