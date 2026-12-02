### The question

A car accelerates from rest at 2 m/s² for 10 s, cruises at the speed it has reached for 20 s, then brakes at 4 m/s² until it stops. How far does it go, and when does it stop?

### The calculator's answer

The distance is the area under the velocity graph, a trapezoid: ½ × 10 s × 20 m/s + 20 s × 20 m/s + ½ × 5 s × 20 m/s = 100 + 400 + 50 = 550 m. The braking takes 20 / 4 = 5 s, so the car stops at t = 35 s.

### In the scene

The Car starts at rest with 2 m/s². Scheduled changes add −2 m/s² at 10 s, bringing the sum to zero, and −4 m/s² at 30 s. A watch stops the run when the velocity reaches zero. The step is 0.01 s.

### Look

At t = 10 s, the car has gone 100 m and reached 20 m/s.

At t = 20 s, it has gone 300 m, cruising.

At t = 30 s, it has gone 500 m, and the brakes go on.

At t = 35 s, it stops 550 m from the start, and the run stops.

### What it shows

Distance is the integral of velocity, the area under its graph, as velocity is the slope of the position graph. Piecewise constant acceleration gives a velocity graph of straight pieces and a position graph of parabolas and a straight line joined without corners.

### Try

Brake at 20 s: the car stops at 25 s, 350 m on. Brake at 2 m/s²: it stops at 40 s, 600 m on.

### Where the model stops

The accelerations switch on and off instantly (A0.15); a real car's jerk is finite.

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
