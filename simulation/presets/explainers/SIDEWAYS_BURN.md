**The question.** A probe glides along at 10 m/s. From t = 2 s to t = 7 s it is given an acceleration of 2 m/s² sideways, then nothing again. When is it moving sideways at 5 m/s, and where is it at 12 s?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The motion has three stretches of constant acceleration, each in closed form. Until 2 s: straight along, to (20, 0) m. From 2 s: v_y = 2(t − 2) and y = (t − 2)², while x = 10t still. So v_y = 5 m/s at **t = 4.5 s**, at (45, 6.25) m. At 7 s it is at (70, 25) m moving at (10, 10) m/s. After that it goes straight on at (10, 10) m/s, to **(120, 75) m** at 12 s.

**In the scene.** A flat scene. The **Probe** starts at (0, 0) m, moving at (10, 0) m/s, with a = (0, 0). Two changes are scheduled: a = (0, 2) m/s² at 2 s and (0, 0) at 7 s. A watch, a question the scene asks as it runs, asks when v_y reaches 5 m/s. The scene stops at t = 12 s and is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock).

**Look.**

*t = 2.* (20, 0) m exactly, moving at (10, 0) m/s; the burn begins.

*t = 3.* (30, 0.99 ± 0.01) m, where ± 0.01 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included; the calculator's is (30, 1) m, v = (10, 2) m/s. Euler lags behind the acceleration by ½ × 2 × 1 × 0.01 = 0.01 m, exactly the error it declares.

*t = 4.51.* v_y = 5 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 4.49 s to 4.51 s and holds 4.5 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the probe is between 44.9 and 45.1 m along and between 6.1503 and 6.3001 m across, which holds (45, 6.25) m.

*t = 7.* (70, 24.95 ± 0.05) m against (70, 25) m; v = (10, 10) m/s, a speed of 14.1421 m/s. The burn ends.

*t = 12.* (120, 74.95 ± 0.05) m against the calculator's (120, 75) m, still moving at (10, 10) m/s. Euler's 0.05 m was all made during the burn; with no acceleration it adds nothing, and the declared error stays 0.05 m. The scene stops.

**What it shows.** A path of a straight line, a parabola and a straight line, joined without a corner: the velocity changes only while there is an acceleration, and its direction turns from along to 45°. The calculator follows each scheduled change with a new closed-form stretch (S0.11), on every axis.

**Try.** Move the second change to 12 s, so the burn lasts 10 s: the probe ends at (120, 100) m, moving at (10, 20) m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
probe = scene.add_object(
    "Probe",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.schedule_acceleration(
    probe.id,
    decimal("2", SECOND),
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("2", METRE_PER_SECOND_SQUARED)),
)
scene.schedule_acceleration(
    probe.id,
    decimal("7", SECOND),
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.watch_velocity(probe.id, decimal("5", METRE_PER_SECOND), axis=1)
scene.stop_at_time(decimal("12", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (rates of change).
