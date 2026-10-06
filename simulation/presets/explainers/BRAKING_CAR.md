**The question.** A car doing 30 m/s (108 km/h) brakes at a steady 6 m/s². How long does it take to stop, and how far does it travel meanwhile?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The car stops when 30 − 6t = 0, at **t = 5 s**. By then it has gone 30 × 5 − 3 × 25 = **75 m**, which is also v₀²/(2|a|) = 900/12. Doubling the speed would quadruple the stopping distance.

**In the scene.** The **Car** starts at x = 0 m, moving at 30 m/s, with a = −6 m/s², and is stepped every 1 ms: dt = 1 ms is the length of one step, one advance of the clock. A watch, a question the scene asks as it runs, asks when its velocity reaches 0, and the scene stops there.

**Look.**

*t = 1.* x = 27.0030 m ± 0.0030 m (calculator: 27 m), v = 24 m/s. The ± 0.0030 m is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included. The car is slowing down, and Euler moves it through each step at the speed the step began with, a little fast, so this time the simulation (the scene stepped forward, step by step, by Euler) runs ahead of the calculator.

*t = 3.* x = 63.0090 m ± 0.0090 m (calculator: 63 m), v = 12 m/s.

*t = 5.* The velocity reaches zero at the step ending at 5.000 s. The event's window, the stretch of time it surely lies in, runs from 4.999 s to 5.001 s. It holds the calculator's 5 s, and the position over it, 75.000 m to 75.030 m, holds 75 m, so the event is **validated**: its window holds the calculator's moment for it. The scene stops.

**What it shows.** Stopping time grows as the speed, and stopping distance as its square. Euler's error changes sign with the acceleration: it lags a body speeding up and leads one slowing down, by ½·|a|·t·dt either way, and the declared range covers both.

**Try.** Press Play again after the stop. Tier 0's car does not stay stopped: a = −6 m/s² goes on acting, and the car reverses. In this tier an acceleration is given outright. Friction is what lets real brakes go when the wheels stop, and friction is a later tier's subject. To make the car stay put, schedule its acceleration to 0 at t = 5 s and run again. Or brake from 15 m/s: 2.5 s and 18.75 m, a quarter of the distance.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
car = scene.add_object(
    "Car",
    x=0.0 * METRE,
    v=decimal("30", METRE_PER_SECOND),
    a=decimal("-6", METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2 (v² = v₀² + 2a(x − x₀)); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (the sign of Euler's error).
