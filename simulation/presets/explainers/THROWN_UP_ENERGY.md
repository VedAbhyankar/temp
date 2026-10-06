**The question.** A 1 kg ball is thrown straight up at 14.7 m/s. Where does its energy go on the way up, and where is it at the top?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The ball starts with ½ × 1 × 14.7² = **108.045 J** of kinetic energy and, at the origin, no potential energy. It stops rising at t = 14.7/9.8 = **1.5 s**, at 14.7²/19.6 = **11.025 m**. There its kinetic energy is zero and its potential energy is m g h = 1 × 9.8 × 11.025 = **108.045 J**: all of it. On the way up the weight does negative work, −108.045 J by the top; on the way down it gives it back. The ball is back at y = 0 at **3 s**, at 14.7 m/s, with its 108.045 J of kinetic energy, and the weight's work over the round trip is zero.

**In the scene.** A flat scene with Earth's field. The **Ball**, 1 kg, is a body with a mass, whose acceleration is the net force over its mass. It starts at (0, 0) m, thrown at (0, 14.7) m/s. It is stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Two watches, questions the scene asks as it runs, ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second.

**Look.**

*t = 0.5.* y = 6.12745 ± 0.0025 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), rising at 9.8 m/s. Kinetic 48.02 J, potential 60.049 ± 0.024 J: 108.069 ± 0.024 J together. The weight has done −60.049 ± 0.024 J of work. It takes energy away while the ball rises against it, at a rate F · v of −96.04 W.

*t = 1.5.* v_y = 0 is noticed, an event. Its window, the stretch of time it surely lies in, runs from 1.499 s to 1.501 s and holds 1.5 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 11.02499 and 11.03971 m up, which holds 11.025 m. Its kinetic energy is zero to within 2 × 10⁻²⁵ J. Its potential energy is 108.117 ± 0.072 J, which holds the 108.045 J it was thrown with. The weight's power is zero to within 3 × 10⁻¹² W: at the top the weight neither takes energy nor gives it.

*t = 2.5.* y = 6.13725 ± 0.012 m, falling at 9.8 m/s. The kinetic energy is 48.02 J again, at the height the ball had at 0.5 s, and the weight now gives energy at 96.04 W.

*t = 3.001.* The landing is noticed. The window, 2.999 s to 3.003 s, holds 3 s: **validated**. The calculator has the ball arriving at 14.7 m/s, its 108.045 J all kinetic. Euler's ball is back at y = 0 one step late, at −7 × 10⁻¹³ ± 0.015 m. The weight's work over the round trip reads 7 × 10⁻¹² ± 0.144 J: zero. The scene stops.

**What it shows.** Kinetic energy turned into potential energy and back, by the weight's work. The weight is conservative: the work it does depends only on where the ball starts and ends, so over a round trip it is zero, and the potential energy keeps account of it. Kinetic plus potential holds 108.045 J within its range at every step.

**Try.** Throw it twice as fast, at 29.4 m/s: four times the energy, 432.18 J, carries it four times as high. It tops out 44.1 m up at 3 s and is back at 6 s, falling at 29.4 m/s.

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
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("14.7", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (gravitational potential energy, conservative forces, conservation of mechanical energy).
