**The question.** A 2 kg ball is let go from rest 20 m above the ground, and nothing but its weight acts on it. How much energy does it have at the top, how is that energy shared on the way down, and how much does the ball have when it reaches the ground?

**The calculator's answer.** Potential energy is measured from the scene's origin, the ground. At the top it is m g h = 2 × 9.8 × 20 = **392 J**, and the kinetic energy is zero. As the ball falls, its weight, (0, −19.6) N, does work on it: (0, −19.6) N · (0, −Δy) = 19.6 N × Δy, exactly the potential energy it loses. So kinetic plus potential stays 392 J. The ball reaches the ground at t = √(2h/g) = **2.020305 s**, moving at √(2gh) = **19.799 m/s**. Its kinetic energy there is ½ × 2 × 19.799² = **392 J**: all of m g h.

**In the scene.** A flat scene with Earth's field, g = (0, −9.8) m/s². The **Ball** has a mass of 2 kg. It starts at (0, 20) m, at rest, and its weight is its only force. It is stepped every 0.1 ms. A watch asks when y reaches 0, and the scene stops there. The readings work out its energies from its state after each step, and nothing in the scene reads them.

**Look.**

*t = 0.5.* The ball is at y = 18.775245 ± 0.00025 m, falling at 4.9 m/s. Its kinetic energy is 24.01 J and its potential energy 367.9948 ± 0.0048 J. Their sum, 392.0048 ± 0.0048 J, holds 392 J at the lower end of its range. The weight has done 24.0052 ± 0.0048 J of work, F · d over the simulated displacement, while the kinetic energy has grown by 24.01 J. Euler's position runs high by exactly the 0.000245 m it declares. So the weight's work runs short by 19.6 N × 0.000245 m, and the energy's nominal value runs high by the same 0.0048 J.

*t = 1.* y = 15.10049 ± 0.00049 m, falling at 9.8 m/s. Kinetic 96.04 J, potential 295.9696 ± 0.0096 J: 392.0096 ± 0.0096 J together. The weight's power, F · v, is 192.08 W, twice what it was at 0.5 s, because the ball moves twice as fast.

*t = 2.* y = 0.40098 ± 0.00098 m, falling at 19.6 m/s. Kinetic 384.16 J, potential 7.8592 ± 0.019 J: 392.0192 ± 0.019 J together.

*t = 2.0204.* The landing is noticed, an event. Its window runs from 2.0203 s to 2.0205 s and holds the calculator's 2.020305 s, so the event is **validated**: its window holds the calculator's moment for it. The calculator has the ball arriving at 19.799 m/s, and ½ × 2 × 19.799² is **392 J**, m g h. The velocity window, −19.8009 to −19.79894 m/s, gives a kinetic energy between 391.998 and 392.076 J, which holds it. One step past the ground, at y = −0.00089 ± 0.00099 m, the readings give 392.037 J of kinetic energy and −0.0174 ± 0.019 J of potential energy. Their sum, 392.0194 ± 0.019 J, still holds 392 J. The scene stops.

**What it shows.** The work–energy theorem in its simplest case: the weight's work, m g h, becomes kinetic energy, ½ m v². Kinetic plus potential, read after every one of the 20 204 steps, holds 392 J in its range. It is a diagnostic of the run, worked out after each step, and nothing in a step uses it. Its nominal value climbs, by 0.0194 J here. That is Euler's drift, ½ m g² t dt (see *Euler's energy drift*).

**Try.** Drop it from 45 m: it lands at 3.030458 s at 29.698 m/s, with ½ × 2 × 29.698² = **882 J** of kinetic energy, m g h again.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("20", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (work, kinetic and potential energy, the work–energy theorem, conservation of mechanical energy).
