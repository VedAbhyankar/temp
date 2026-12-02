### The question

A car sets off from rest at 2 m/s², and the scene steps it every 0.1 s, a step chosen large on purpose. How far is forward Euler's car from the true one, and how does the gap change with the step?

### The calculator's answer

The true car is at x = t², moving at 2t m/s. Forward Euler moves the car through each step at the velocity the step began with, then adds a dt to the velocity. Its velocity stays exact; its position after n steps is a dt² (0 + 1 + … + (n − 1)) = ½ a t (t − dt), behind the true one by ½ a t dt. At dt = 0.1 s that is 0.1 m at 1 s and 1 m at 10 s: proportional to the time and to the step.

### In the scene

The Car starts at 0 m at rest with a = 2 m/s², stepped every 0.1 s. A watch asks when it reaches 25 m; the run stops at 10 s. The Error tab draws the simulated position less the calculator's at every step; Compare runs the scene at 0.1, 0.05, 0.01 and 0.001 s.

### Look

At t = 1 s, the car reads 0.9 m against the true 1 m, and 2 m/s, exact. The Error tab reads −0.1 m.

At t = 5.1 s, the 25 m mark is noticed one step late: at 5 s Euler's car is still 0.5 m short, at 24.5 m.

At t = 10 s, the car reads 99 m against the true 100 m, at exactly 20 m/s. The error line has fallen straight to −1 m, and the band the engine declares for each step's error has its edge on the zero line throughout: the declared error is the error itself (A0.16).

### What it shows

Under a constant acceleration Euler's error is a straight line in time, −½ a t dt. Compare shows it at the end: 1, 0.5, 0.1 and 0.01 m at steps of 0.1, 0.05, 0.01 and 0.001 s, a hundredth of the step for a hundredth of the error. The other presets step every millisecond or less for this reason.

### Try

Set the step to 0.001 s: the 25 m mark is noticed at 5.001 s, and at 10 s the car reads 99.99 m.

### Where the model stops

The acceleration is constant within each step (A0.15); where it varies, the error takes other shapes, met from Tier 5 on.

### Build it yourself

```python
scene.set_step_size(decimal("0.1", SECOND))
car = scene.add_object(
    "Car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("2", METRE_PER_SECOND_SQUARED),
)
scene.watch_position(car.id, decimal("25", METRE))
scene.stop_at_time(decimal("10", SECOND))
```

### Sources

MIT 18.03 Spring 2010 (Mattuck), Lecture 2, "Euler's Numerical Method for y'=f(x,y)" (the error of Euler's method, in proportion to the step); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion under a constant acceleration).
