### The question

A car pulls away from a standstill, gaining 2 m/s of speed every second. How fast is it going after 10 s, and how far has it gone?

### The calculator's answer

From rest at a = 2 m/s²: v = a t = 20 m/s and x = ½ a t² = 100 m at 10 s, the area of the triangle under the velocity line, ½ × 10 s × 20 m/s.

### In the scene

The Car starts at 0 m, at rest, with a = 2 m/s². The run stops at 10 s. The step is 1 ms.

### Look

At t = 0 s, the car stands at 0 m.

At t = 1 s, it has gone 1 m and is doing 2 m/s.

At t = 5 s, it has gone 25 m at 10 m/s: five times the time, twenty-five times the distance.

At t = 10 s, it has gone 100 m at 20 m/s, and the run stops. The simulation reads 99.99 m: each 1 ms step moves the car at the speed the step began with, and the shortfall sums to 1 cm.

### What it shows

Constant acceleration: the velocity graph is a straight line of slope 2 m/s², the position graph a parabola. Doubling the time doubles the speed and quadruples the distance.

### Try

Set the acceleration to 4 m/s²: 40 m/s and 200 m at 10 s.

### Where the model stops

The acceleration is given outright and holds at every speed (A0.14); a real car's falls as its speed rises.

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
