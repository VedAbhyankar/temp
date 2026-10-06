**The question.** A bike rides at a steady 5 m/s. When does it reach the 100 m mark, and how far wrong can a simulation get it?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. With a = 0, x = v₀t, so it passes 100 m at t = 100/5 = **20 s**.

**In the scene.** The **Bike** at x = 0 m, at 5 m/s, a = 0, stepped every 0.01 s (dt = 0.01 s, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when x = 100 m, and the scene stops there.

**Look.**

*t = 10.* x = 50.0000 m, with a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included) only a few times 10⁻¹⁴ m wide: the rounding of a thousand additions, and nothing else. With no acceleration, the speed at the start of a step is the speed throughout it, so forward Euler's step is the exact motion, and the declared error, what Euler leaves out of a step, is exactly zero.

*t = 20.01.* The mark is passed. At 20.00 s the bike's position came out a hair below 100 m after two thousand roundings, so the step ending at 20.01 s is the one that notices it. The event's window, the stretch of time it surely lies in, runs from 19.99 s to 20.01 s. It holds the calculator's 20 s, so the event is **validated**: its window holds the calculator's moment for it.

**What it shows.** Uniform motion, x = x₀ + vt, the simplest case of the calculator's formula. Euler's error comes only from the velocity changing during a step; with no acceleration there is none, and what is left is binary rounding. Rounding alone can decide which step notices an event, and the window covers either answer.

**Try.** Give the bike an acceleration of 0.1 m/s² and run again. The range now grows as ½ × 0.1 × t × 0.01, and the mark comes at 17.08 s, the positive root of 0.05t² + 5t = 100.

**Build it yourself.**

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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lec. 2 (velocity as the slope of x(t)); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's method is exact when the slope does not change).
