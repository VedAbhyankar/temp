### The question

A car doing 30 m/s (108 km/h) brakes at a steady 6 m/s². How long does it take to stop, and how far does it travel meanwhile?

### The calculator's answer

Braking at a steady rate takes the same 6 m/s off the speed every second: v(t) = v₀ + a t with v₀ = 30 m/s and a = −6 m/s². The car stops when v = 0, at t = v₀ / |a| = 5 s.

The distance is the area under the velocity graph, a triangle of base 5 s and height 30 m/s: ½ × 5 s × 30 m/s = 75 m. The same follows from x(t) = v₀ t + ½ a t² = 150 − 75 = 75 m, or, with the time eliminated, from v² = v₀² + 2 a x: setting v = 0,

x = v₀² / (2 |a|) = (30 m/s)² / (12 m/s²) = 75 m.

The stopping distance grows as the square of the speed: from 60 m/s the same brakes need 300 m, four times as far.

### In the scene

The Car starts at x = 0 m, moving at 30 m/s, with a = −6 m/s². A watch asks when its velocity reaches zero, and the run stops there. The step is 1 ms.

### Look

At t = 1 s, the car is 27 m on and doing 24 m/s. It covered 27 m in the first second, the average of 30 and 24 m/s.

At t = 3 s, it is 63 m on and doing 12 m/s. The last 12 m of the stop lie ahead, and two seconds to cover them: the slow end of a stop takes long and covers little.

At t = 5 s, the velocity reaches zero and the run stops, with the car 75 m from where it began braking.

### What it shows

Stopping time grows in proportion to the speed, stopping distance in proportion to its square. Half the stopping time, the first 2.5 s, covers three quarters of the distance, 56.25 m; the other half covers only 18.75 m. A driver who doubles the speed needs four times the road.

### Try

Press "Play" again after the stop. The car does not stay stopped: its acceleration is given outright, −6 m/s² goes on acting, and the car reverses. Real brakes let go when the wheels stop, through friction, a later tier's subject. To make the car stay put, add +6 m/s² to its acceleration at t = 5 s: the sum is zero, and the car stands still. Then brake from 15 m/s: 2.5 s and 18.75 m, a quarter of the distance.

### Where the model stops

The braking acceleration is given outright and goes on acting after the stop (A0.14); a real car's tyres grip the road with a friction that falls to zero once the car stands still.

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
