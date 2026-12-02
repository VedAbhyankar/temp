### The question

A bike rides at a steady 5 m/s. When does it reach the 100 m mark?

### The calculator's answer

With no acceleration, x = v t, so the bike passes 100 m at t = 100 m / 5 m/s = 20 s.

### In the scene

The Bike starts at 0 m at 5 m/s, with a = 0. A watch at 100 m stops the run. The step is 0.01 s.

### Look

At t = 0 s, the bike is at 0 m, moving at 5 m/s.

At t = 10 s, it is at 50 m, halfway, at the same 5 m/s.

At t = 20.01 s, the step that crosses the mark ends and the run stops, with the bike at 100.05 m. The watch places the crossing between 19.99 s and 20.01 s, around the calculator's 20 s.

### What it shows

Uniform motion: equal distances in equal times, a straight x–t line of slope 5 m/s and a flat v–t line. With the velocity unchanged through every step, the simulation and the calculator give the same place at every step.

### Try

Give the bike 0.1 m/s²: the mark moves to 17.08 s, the root of 0.05t² + 5t = 100. Set the speed to 10 m/s: 10 s.

### Where the model stops

The bike is a point at a speed that never varies (A0.13); a real rider's speed wavers with every pedal stroke.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
bike = scene.add_object(
    "Bike",
    x=0.0 * METRE,
    v=decimal("5", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.stop_when(scene.watch_position(bike.id, decimal("100", METRE)))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (velocity as the slope of x(t)); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's method is exact when the slope does not change).
