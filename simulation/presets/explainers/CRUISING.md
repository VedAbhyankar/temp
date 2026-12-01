### The question

A bike rides at a steady 5 m/s. When does it reach the 100 m mark, and how far wrong can a simulation get it?

### The calculator's answer

With a = 0, x = v₀t, so it passes 100 m at t = 100/5 = 20 s.

### In the scene

The Bike at x = 0 m, at 5 m/s, a = 0, stepped every 0.01 s. A watch asks when x = 100 m, and the scene stops there.

### Look

At t = 0 s, the Bike is at x = 0 m, moving at 5 m/s. The calculator gives the same place.

At t = 10 s, the Bike is at x = 50 ± 2.7 × 10⁻¹² m, where the calculator gives 50 ± 2.2 × 10⁻¹⁴ m. The range is rounding alone, from a thousand additions of 0.05 m. With no acceleration, the speed is the same throughout each step, so forward Euler's step is the exact motion, and the declared error is zero.

At t = 20.01 s, the mark is passed, and the step ending here is the one that notices it. The event's window is 20 ± 0.011 s, from 19.989 s to 20.011 s. It holds the calculator's 20 s, so the event is validated: its window holds the calculator's moment for it. At the noticed step the Bike is at 100.05 ± 1.5 × 10⁻¹¹ m, where the calculator gives 100.05 m, and the scene stops there.

### What it shows

Uniform motion, x = x₀ + vt, the simplest case of the calculator's formula. Euler's error comes from the velocity changing during a step; with no acceleration there is none, and what is left is binary rounding. Rounding alone can decide which step notices an event, and the window covers either answer.

The 2D/3D switch: the Bike is a line of one axis, the Line setting. Set to a plane or to space, the Bike keeps y = 0 and z = 0, the sandbox adds those zeros to its readings, and the x and v values stay the same.

### Try

Give the bike an acceleration of 0.1 m/s² and run again. The predicted mark is at 17.082 s, the positive root of 0.05t² + 5t = 100. The run stops at 17.09 s, and its event window, 17.085 ± 0.0051 s, holds the prediction.

Set the bike's speed to 10 m/s instead. The prediction is 100/10 = 10 s. The run stops at 10.01 s, and the window, 10 ± 0.011 s, holds 10 s.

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
