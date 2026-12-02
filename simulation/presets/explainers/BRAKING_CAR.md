### The question

A car doing 30 m/s (108 km/h) brakes at a steady 6 m/s². How long does it take to stop, and how far does it travel meanwhile?

### The calculator's answer

The speed falls by 6 m/s each second, so the car stops at t = 30 / 6 = 5 s. From v² = v₀² + 2 a x with v = 0, the distance is v₀² / (2|a|) = 900 / 12 = 75 m: the square of the speed, so from 60 m/s the same brakes need 300 m.

### In the scene

The Car starts at 0 m at 30 m/s with a = −6 m/s². A watch stops the run when its velocity reaches zero. The step is 1 ms.

### Look

At t = 1 s, the car is 27 m on, doing 24 m/s.

At t = 3 s, it is 63 m on, doing 12 m/s: 60 % of the time gone, 84 % of the distance.

At t = 5 s, the velocity reaches zero 75 m from the start, and the run stops.

### What it shows

Stopping time grows with the speed, stopping distance with its square. The first half of the stop, 2.5 s, covers 56.25 m; the second half only 18.75 m.

### Try

Press "Play" after the stop: the −6 m/s² goes on acting and the car reverses. Add +6 m/s² at t = 5 s and it stays put. Brake from 15 m/s: 2.5 s and 18.75 m, a quarter of the distance.

### Where the model stops

The braking is given outright and goes on after the stop (A0.14); real brakes act through friction, which ends when the wheels stop.

### Build it yourself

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

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (v² = v₀² + 2a(x − x₀)); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (the sign of Euler's error).
