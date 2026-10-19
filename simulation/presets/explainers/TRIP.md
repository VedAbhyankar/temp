### The question

A car accelerates from rest at 2 m/s² for 10 s, cruises at the speed it has reached for 20 s, then brakes at 4 m/s² until it stops. How far does it go in all, and when does it stop?

### The calculator's answer

Accelerating: 20 m/s and 100 m at t = 10 s. Cruising: 20 m/s × 20 s = 400 m, to 500 m at t = 30 s. Braking: 20/4 = 5 s and 20²/(2 × 4) = 50 m, so it stops at t = 35 s, 550 m from the start. That is the area under the velocity graph, a trapezoid: ½ × 10 × 20 + 20 × 20 + ½ × 5 × 20 = 550 m.

### In the scene

The Car at x = 0 m, at rest, a = 2 m/s², stepped every 0.01 s. A change adds −2 m/s² at t = 10 s, which takes its acceleration to 0, and a change adds −4 m/s² at t = 30 s, which takes it to −4 m/s²: each change adds to what the car has. A watch asks when v = 0, and the scene stops there. Starting at rest is no stop, since an answer to a watch is an event and an event is a crossing.

### Look

At t = 10 s, x = 99.900 m ± 0.11 m, its range (calculator: 100 m). v = 20 m/s. Euler lagged by ½ × 2 × 10 × 0.01 = 0.1 m while accelerating.

At t = 20 s, x = 299.900 m ± 0.11 m, against 300 m. Cruising adds no error: the lag is the same 0.1 m.

At t = 30 s, x = 499.900 m ± 0.11 m, and the brakes go on.

At t = 35 s, the car stops at the step ending at 35.00 s. The stop is an event, and its window runs from 34.989 s to 35.011 s and holds 35 s. At the noticed step the car is at 550 ± 0.21 m, which holds 550 m, so the event is validated: its window holds the calculator's moment for it. The simulated position comes out at 550 m, ± 0.21 m: braking, Euler ran ahead by the same 0.1 m it lagged while accelerating, and the two errors cancelled. The declared error, what Euler leaves out of each step, is still ±0.21 m: bounds add whatever signs the errors have, and adding them is the only safe way to keep them.

### What it shows

Distance is the area under the velocity graph, its integral, just as velocity is the slope of the position graph, its derivative. Piecewise constant acceleration gives a piecewise straight velocity graph, and a position graph of parabolas and straight lines joined without corners.

### Try

Shorten the cruise by moving the braking to t = 20 s: it stops at 25 s, 350 m on. Brake at 2 m/s² in place of 4: the stop comes at 40 s, 600 m on.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
car = scene.add_object(
    "Car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("2", METRE_PER_SECOND_SQUARED),
)
scene.schedule_acceleration(
    car.id, decimal("10", SECOND), decimal("-2", METRE_PER_SECOND_SQUARED)
)
scene.schedule_acceleration(
    car.id, decimal("30", SECOND), decimal("-4", METRE_PER_SECOND_SQUARED)
)
scene.stop_when(scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1 (the derivative), with the integral as the area under a curve.
