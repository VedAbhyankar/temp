**The question.** A 1 kg ball is thrown straight up at 14.7 m/s. Where does its energy go on the way up, and where is it at the top?

**The calculator's answer.** The ball starts with ½ × 1 × 14.7² = **108.045 J** of kinetic energy and, on the ground at the origin, no potential energy. The Earth's pull there is 9.82022 m/s², so the ball stops rising at t = 14.7/9.82022 = **1.49691 s**, at 14.7²/(2 × 9.82022) = **11.0023 m**. There its kinetic energy is zero and its potential energy, m G M (1/R − 1/(R + h)), is **108.045 J**: all of it. On the way up the weight does negative work, −108.045 J by the top; on the way down it gives it back. The ball is back at y = 0 at **2.99382 s**, at 14.7 m/s, with its 108.045 J of kinetic energy, and the weight's work over the round trip is zero. The calculator keeps the pull at the ground for the whole flight. At the top the real pull is weaker by 2h/R of itself, 3.5 parts in a million, and the calculator carries what that leaves out as a bounded error, 14 µs on the landing's moment (A5.28).

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`): its real pull, G M / r² toward its centre below the origin. The **Ball** has a mass of 1 kg. It starts at (0, 0) m, thrown at (0, 14.7) m/s. It is stepped every 1 ms. Two watches ask when v_y reaches 0, the top, and when y reaches 0; the scene stops at the second. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.036 m/s² to a body's acceleration, 0.37% of its pull, at 14.7 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.5.* y = 6.12493 ± 0.0025 m, rising at 9.78989 m/s. Kinetic 47.921 J, potential 60.148 ± 0.048 J: 108.069 ± 0.048 J together. The weight has done −60.148 ± 0.048 J of work. It takes energy away while the ball rises against it, at a rate F · v of −96.139 W.

*t = 1.497.* v_y = 0 is noticed, an event. Its window runs from 1.496 s to 1.497 s and holds the calculator's 1.49691 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the ball is between 11.00231 and 11.01702 m up, which holds 11.0023 m. Its kinetic energy is 3.5 × 10⁻⁷ J, the ball 0.84 mm/s past its top. Its potential energy is 108.117 ± 0.14 J, which holds the 108.045 J it was thrown with. The weight's power is +0.0083 W: just past the top, the weight has begun to give energy back.

*t = 2.5.* y = 6.07415 ± 0.012 m, falling at 9.85050 m/s, with 48.516 J of kinetic energy. The top came at 1.4969 s, so 2.5 s lies 6 ms past the mirror image of 0.5 s, and the ball is 5 cm lower than it was then. The weight now gives energy at 96.734 W.

*t = 2.995.* The landing is noticed. The window, 2.993 s to 2.996 s, holds 2.99382 s: **validated**. The calculator has the ball arriving at 14.7 m/s, its 108.045 J all kinetic. Euler's ball is back at y = 0 one step late, at −0.0025 ± 0.015 m. The weight's work over the round trip reads 0.025 ± 0.29 J: zero. The scene stops.

**What it shows.** Kinetic energy turned into potential energy and back, by the weight's work. The Earth's pull is conservative: the work it does depends only on where the ball starts and ends, so over a round trip it is zero, and the potential energy keeps account of it. Kinetic plus potential holds 108.045 J within its range at every step.

**Try.** Throw it twice as fast, at 29.4 m/s: four times the energy, 432.18 J, carries it four times as high. It tops out 44.0092 m up at 2.99382 s and is back at 5.98764 s, falling at 29.4 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
