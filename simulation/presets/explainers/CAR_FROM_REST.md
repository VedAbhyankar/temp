### The question

A car pulls away from a standstill, gaining 2 m/s of speed every second. How fast is it going after 10 s, and how far has it gone?

### The calculator's answer

An acceleration is the rate at which the velocity changes, a = dv/dt. A constant a = 2 m/s² from rest gives a velocity that grows in step with the time,

v(t) = a t = 20 m/s at t = 10 s.

The position is the integral of the velocity, the area under the v–t line. That line runs from 0 to 20 m/s over 10 s, a triangle of area ½ × 10 s × 20 m/s = 100 m. In general,

x(t) = ½ a t²,

so the distance grows as the square of the time: 1 m after 1 s, 4 m after 2 s, 100 m after 10 s. Eliminating t gives v² = 2 a x: 400 m²/s² = 2 × 2 m/s² × 100 m.

### In the scene

The Car starts at x = 0 m, at rest, with a = 2 m/s². The run stops at t = 10 s. The step is 1 ms.

### Look

At t = 0 s, the car stands at 0 m.

At t = 1 s, it has gone 1 m and is doing 2 m/s.

At t = 5 s, it has gone 25 m and is doing 10 m/s: five times the time, twenty-five times the distance.

At t = 10 s, it has gone 100 m and is doing 20 m/s, and the run stops. The simulation reads 99.99 m: each 1 ms step moves the car at the speed the step began with, a little slow for a car that is speeding up, and the shortfall adds up to 1 cm over the 10 s.

### What it shows

Under constant acceleration the velocity graph is a straight line whose slope is the acceleration, and the position graph is a parabola whose slope at each moment is the velocity. Doubling the time doubles the speed and quadruples the distance.

### Try

Watch the velocity graph: a straight line rising 2 m/s each second. Set the car's acceleration to 4 m/s² and run: 40 m/s and 200 m at 10 s. Add a position watch at x = 100 m and stop when it fires: it fires at √(2 × 100 m / 2 m/s²) = 10 s on the original car.

### Where the model stops

The acceleration is given outright and holds forever (A0.14); a real car's acceleration falls as its speed rises, since the engine's power is limited and the air pushes back harder.

### Build it yourself

```python
scene.set_step_size(decimal("0.001", SECOND))
scene.add_object(
    "Car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("2", METRE_PER_SECOND_SQUARED),
)
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (one-dimensional kinematics, motion under constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1.
