**The question.** A 1000 kg car doing 20 m/s brakes with a steady 5000 N. How far does it go before it stops, and how much work do the brakes do?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. All of the car's 200 kJ of kinetic energy must be taken away by the brakes' work. Their force is against the motion, so their work is negative: −5000 N × d = −200 kJ, and d = **40 m**. Stepping the motion gives the same: a = −5 m/s², so the car stops at **4 s**, after 20 × 4 − 2.5 × 4² = 40 m. The brakes' power, F · v, is −100 kW at first and dwindles to zero as the car slows.

**In the scene.** A flat scene with no field. The **Car**, 1000 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at (0, 0) m, moving at (20, 0) m/s, with one named force, brakes = (−5000, 0) N. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when v_x reaches 0, and the scene stops there.

**Look.**

*t = 1.* The car moves at 15 m/s, with 112.5 kJ of kinetic energy. The brakes have done −87.625 ± 0.125 kJ of work (the ± is a range: the interval, value ± radius, that holds every value the number's inputs allow, rounding included), which holds the −87.5 kJ the kinetic energy has lost, and they take energy at 75 kW.

*t = 2.* The car moves at 10 m/s, half its speed, but has a quarter of its kinetic energy, 50 kJ. Three quarters has gone already, in 30.05 ± 0.05 m.

*t = 4.* v_x = 0 is noticed, an event. Its window, the stretch of time it surely lies in, runs from 3.99 s to 4.01 s and holds 4 s, so the event is **validated**: its window holds the calculator's moment for it. The calculator's car is at 40 m. Euler's has gone 40.1 ± 0.1 m, so the brakes' work reads **−200.5 ± 0.5 kJ**, which holds −200 kJ, all the kinetic energy the car had. The scene stops there; otherwise the brakes, a given force, would push the car backward.

**What it shows.** Negative work: a force against the motion takes kinetic energy away. The stopping distance follows from the work, d = ½ m v² / F, so it grows as the square of the speed.

**Try.** Start at 40 m/s: twice the speed is four times the energy, 800 kJ, and four times the distance, 160 m, covered in 8 s. When the stop is noticed the brakes' work reads −801.0 ± 1.0 kJ.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
car = scene.add_body(
    "Car",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("20", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
scene.set_force(car.id, "brakes", Vector2(decimal("-5000", NEWTON), 0.0 * NEWTON))
scene.stop_when(scene.watch_velocity(car.id, 0.0 * METRE_PER_SECOND, axis=0))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (negative work, the work–energy theorem); Lecture 14, "Orbits and Escape Velocity" (power).
