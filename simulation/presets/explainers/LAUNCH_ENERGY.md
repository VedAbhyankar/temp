**The question.** A 1 kg ball is launched at 20 m/s, 45° above level. At the top of its flight it stops rising. Is its kinetic energy zero there?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. No, the kinetic energy is not zero there. The ball starts with ½ × 1 × 20² = **200 J**. Its velocity is (14.1421, 14.1421) m/s, and only the vertical part changes. At the top, at t = 1.443075 s, it still moves along at 14.1421 m/s, so its kinetic energy is ½ m v_x² = **100 J**. Its height there, 10.204 m, gives m g h = **100 J** of potential energy: at 45° the energy splits half and half. The weight works only on the vertical motion: (0, −m g) · (Δx, Δy) = −m g Δy. At the top the weight is square to the velocity, so its power, F · v, is zero. The ball lands at 2.886150 s at 20 m/s, its 200 J all kinetic again.

**In the scene.** A flat scene with Earth's field. The **Ball**, 1 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at (0, 0) m, launched by `polar(20 m/s, 45°)`. It is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Two watches, questions the scene asks as it runs, ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second.

**Look.**

*t = 0.5.* x = (7.07107, 5.84852 ± 0.0025) m, where ± 0.0025 m is a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), and v = (14.1421, 9.24214) m/s, a speed of 16.894 m/s. Kinetic 142.709 J, potential 57.315 ± 0.024 J: 200.024 ± 0.024 J together. The weight's power is −90.573 W: (0, −9.8) N · (14.1421, 9.24214) m/s, in which only the upward part of the velocity counts.

*t = 1.443.* The weight's power is down to −0.0072 W, because v_y is down to 0.00074 m/s.

*t = 1.444.* v_y = 0 is noticed, an event. The weight's power is now +0.0888 W: it has begun to give energy back. The event's window, the stretch of time it surely lies in, runs from 1.443 s to 1.444 s and holds 1.443075 s, so the event is **validated**: its window holds the calculator's moment for it. There the calculator's ball moves at (14.1421, 0) m/s, with ½ × 14.1421² = **100 J** of kinetic energy, and is 10.204 m up, with **100 J** of potential energy. The readings give a kinetic energy of 100.00004 J and a potential energy of 100.069 ± 0.069 J.

*t = 2.888.* The landing is noticed. The window, 2.886 s to 2.889 s, holds 2.886150 s: **validated**. The calculator lands the ball at (14.1421, −14.1421) m/s: 20 m/s, with 200 J of kinetic energy. The scene stops.

**What it shows.** Energy has no direction, and work does. Kinetic energy, ½ m v · v, adds the squares of every component, so a ball moving level at the top still has the part of its energy that carries it along. The weight's work, F · d, counts only the displacement along the weight, so it never touches the horizontal 100 J. The power F · v changes sign at the top, where the velocity is square to the weight.

**Try.** Launch at 60°: at the top, at 1.767399 s and 15.306 m up, the kinetic energy is ½ × 10² = 50 J, a quarter of the 200 J, and the potential energy is 150 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    mass=decimal("1", KILOGRAM),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (kinetic and potential energy, conservation of mechanical energy); Lecture 3, "Vectors" (the dot product).
