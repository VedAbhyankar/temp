**The question.** A steady 2000 N drives a 1000 kg car from rest for 10 s along a level, frictionless road. How fast is the force working at each moment, and how much work has it done by the end?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Here a = 2 m/s², so at 10 s the car moves at v = 20 m/s and has gone d = 100 m. The work is 2000 N × 100 m = **200 kJ**, and the kinetic energy is ½ × 1000 × 20² = **200 kJ**. The power, F · v, grows with the speed: 4 kW at 1 s, 20 kW at 5 s and **40 kW** at 10 s. Its average is 200 kJ / 10 s = 20 kW, half the final power: a constant force needs more power the faster the car goes.

**In the scene.** A flat scene with no field: the road holds the car up. The **Car**, 1000 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at (0, 0) m and at rest, with one named force, drive = (2000, 0) N. It is stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock). A watch, a question the scene asks as it runs, asks when v_x reaches 10 m/s, and the scene stops at t = 10 s.

**Look.**

*t = 1.* The car moves at 2 m/s, at x = 0.99 ± 0.01 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included). Its kinetic energy is 2000 J; the drive has done 1980 ± 20 J of work, and works at 4000 W.

*t = 5.01.* v_x = 10 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 4.99 s to 5.01 s and holds 5 s, so the event is **validated**: its window holds the calculator's moment for it. At 5 s the kinetic energy is 50 kJ, a quarter of the end's at half the speed. The work reads 49.9 ± 0.1 kJ and the power 20 kW.

*t = 10.* The car is at x = 99.9 ± 0.1 m, moving at 20 m/s, with **200 kJ** of kinetic energy. The work reads **199.8 ± 0.2 kJ**, which holds 200 kJ, and the power is **40 kW**. The scene stops.

**What it shows.** Power is the rate at which a force does work, F · v, in watts: the same push delivers more power the faster the body it pushes moves. Kinetic energy grows as the square of the speed, so going from 10 to 20 m/s takes three times the work that reaching 10 m/s did.

**Try.** Make the car 2000 kg. The same 2000 N gives it 10 m/s by 10 s and 100 kJ of kinetic energy, the work reading 99.9 ± 0.1 kJ, at a power of 20 kW. Its v_x = 10 m/s comes at the stop itself, and the watch is not answered before it.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
car = scene.add_body(
    "Car",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
scene.set_force(car.id, "drive", Vector2(decimal("2000", NEWTON), 0.0 * NEWTON))
scene.watch_velocity(car.id, decimal("10", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 14, "Orbits and Escape Velocity" (power, the rate at which a force does work, in watts); Lecture 11, "Work, Energy, and Universal Gravitation" (the work–energy theorem).
