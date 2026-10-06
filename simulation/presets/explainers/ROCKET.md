**The question.** A rocket rises from the pad at a steady 20 m/s² for 10 s, then its engine cuts out and it coasts under −9.8 m/s². How high does it get, when, and when does it come back down?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. At burnout, t = 10 s, it is doing 200 m/s at 1000 m. Coasting, it rises another 200²/(2 × 9.8) = 2040.8 m, for 200/9.8 = 20.408 s: the top is **3040.8 m at t = 30.408 s**. From there it falls for √(2 × 3040.8 / 9.8) = 24.911 s, so it is back at x = 0 at **t = 55.3195 s**, moving at **−244.13 m/s**.

**In the scene.** The **Rocket** at x = 0 m, at rest, a = 20 m/s², stepped every 0.01 s (dt = 0.01 s, one advance of the clock). A change to a = −9.8 m/s² is scheduled at t = 10 s. Two watches, questions the scene asks as it runs, ask when the rocket reaches the top (v = 0) and when it returns (x = 0), and the scene stops at the return. Neither answer comes at t = 0, since an event is a crossing.

**Look.**

*t = 10.* x = 999.000 m ± 1.000 m, a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included (calculator: 1000 m). v = 200 m/s. The scheduled change takes effect at this step, and the calculator starts its second stretch of closed form here, from its own exact state.

*t = 20.* x = 2509.49 m ± 1.49 m (calculator: 2510 m), v = 102 m/s. Coasting, Euler now runs ahead, the reverse of the burn, and the declared range keeps growing whichever way the error goes.

*t = 30.41.* The top is noticed, an event. Its window, the stretch of time it surely lies in, runs from 30.40 s to 30.41 s and holds 30.408 s, and the height over it, 3038.82 m to 3042.82 m, holds 3040.82 m, so the event is **validated**: its window holds the calculator's moment for it.

*t = 55.33.* The return is noticed. The window, 55.31 s to 55.34 s, holds 55.3195 s, and the velocity over it, −244.332 to −244.038 m/s, holds −244.131 m/s: validated. The scene stops.

**What it shows.** A motion in two stretches of constant acceleration, joined where position and velocity carry over unchanged and only the acceleration jumps. The velocity graph is two straight lines meeting at a corner at 10 s; the position graph is two parabolas joined smoothly there. Most of the height is gained after the engine stops.

**Try.** Move the cutout to 5 s: the top falls to 760.2 m. Or double the burn to 40 m/s² for 5 s, the same 200 m/s at burnout: it is lower at burnout (500 m), and peaks at 2540.8 m.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.01", SECOND))
rocket = scene.add_object(
    "Rocket",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("20", METRE_PER_SECOND_SQUARED),
)
scene.schedule_acceleration(
    rocket.id, decimal("10", SECOND), decimal("-9.8", METRE_PER_SECOND_SQUARED)
)
scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND)
scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion in stages of constant acceleration).
