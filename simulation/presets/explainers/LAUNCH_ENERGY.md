**The question.** A 1 kg ball is launched at 20 m/s, 45° above level. At the top of its flight it stops rising. Is its kinetic energy zero there?

**The calculator's answer.** No, the kinetic energy is not zero there. The ball starts with ½ × 1 × 20² = **200 J**. Its velocity is (14.1421, 14.1421) m/s. The Earth's pull, 9.82022 m/s² at the ground, changes the vertical part; the horizontal part it changes by parts in a million, as it leans back toward the Earth's centre by x/R of itself. At the top, at t = 14.1421/9.82022 = **1.44010 s**, the ball still moves along at 14.1421 m/s, so its kinetic energy is ½ m v_x² = **100 J**. Its height there, 14.1421²/(2 × 9.82022) = 10.1831 m, gives **100 J** of potential energy: at 45° the energy splits half and half. The weight works on the motion along it: (0, −m g) · (Δx, Δy) = −m g Δy. At the top the weight is square to the velocity, so its power, F · v, is zero. The ball lands at **2.88021 s** at 20 m/s, its 200 J all kinetic again.

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`). The **Ball** has a mass of 1 kg. It starts at (0, 0) m, launched by `polar(20 m/s, 45°)`. It is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.38% of its pull, at 20 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.5.* x = (7.07107, 5.84600 ± 0.0025) m, where ± 0.0025 m is a range, and v = (14.1421, 9.23203) m/s. Kinetic 142.615 J, potential 57.409 ± 0.048 J: 200.024 ± 0.048 J together. The weight's power is −90.661 W: (0, −9.82021) N · (14.1421, 9.23203) m/s, in which only the upward part of the velocity counts.

*t = 1.44.* The weight's power is down to −0.0107 W, because v_y is down to 0.00104 m/s.

*t = 1.441.* v_y = 0 is noticed, an event. The weight's power is now +0.0857 W: it has begun to give energy back. The event's window runs from 1.440 s to 1.441 s and holds 1.44010 s, so the event is **validated**: its window holds the calculator's moment for it. There the calculator's ball moves at (14.1421, 0) m/s, with ½ × 14.1421² = **100 J** of kinetic energy, and is 10.1831 m up, with **100 J** of potential energy. The readings give a kinetic energy of 99.99972 J, the pull's lean having taken 0.28 mJ from the motion along, and a potential energy of 100.070 ± 0.14 J.

*t = 2.882.* The landing is noticed. The window, 2.880 s to 2.883 s, holds 2.88021 s: **validated**. The calculator lands the ball at (14.1421, −14.1421) m/s: 20 m/s, with 200 J of kinetic energy. The scene stops.

**What it shows.** Energy has no direction, and work does. Kinetic energy, ½ m v · v, adds the squares of every component, so a ball moving level at the top still has the part of its energy that carries it along. The weight's work, F · d, counts only the displacement along the weight: the horizontal 100 J it touches only through the pull's lean toward the Earth's centre, 0.28 mJ by the top. The power F · v changes sign at the top, where the velocity is square to the weight.

**Try.** Launch at 60°: at the top, at 1.76376 s and 15.2746 m up, the kinetic energy is ½ × 10² = 50 J, a quarter of the 200 J, and the potential energy is 150 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
