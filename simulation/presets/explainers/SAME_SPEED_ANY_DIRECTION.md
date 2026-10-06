**The question.** From the top of a 30 m cliff, three 1 kg balls are thrown at 15 m/s: one 30° below level, one level, and one 30° above. Which hits the ground fastest?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. All three hit it at the same speed. Each starts with ½ × 1 × 15² = 112.5 J of kinetic energy and m g h = 9.8 × 30 = 294 J of potential energy: 406.5 J. At the ground its potential energy is zero, so its kinetic energy is 406.5 J. Its speed is then √(2 × 406.5) = √(15² + 2 × 9.8 × 30) = **28.513 m/s**, whichever direction it was thrown in. Their times differ. The ball thrown down lands at **1.824702 s**, the level one at **2.474358 s** and the one thrown up at **3.355314 s**, at 23.704 m, 37.115 m and 43.587 m out.

**In the scene.** A flat scene with Earth's field. Three balls, **Thrown down**, **Thrown level** and **Thrown up**, each 1 kg (a body with a mass, whose acceleration is the net force over its mass) at (0, 30) m, thrown by `polar(15 m/s, θ)` for θ = −30°, 0° and 30°. They are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Each has a watch, a question the scene asks as it runs, for y = 0, and the scene stops at the last landing.

**Look.**

*t = 0.765.* The ball thrown up is near its top, at (9.93764, 32.8736 ± 0.0037) m, where ± 0.0037 m is a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), moving at 12.9904 m/s. It has 84.375 J of kinetic energy and 322.162 ± 0.037 J of potential energy. The ball thrown down is 21.3986 m up, moving at 19.841 m/s. Each of the three has 406.537 ± 0.037 J of mechanical energy: equal at every step, though the balls are far apart.

*t = 1.826.* The ball thrown down lands, an event. Its window, the stretch of time it surely lies in, runs from 1.824 s to 1.826 s and holds 1.824702 s, so the event is **validated**: its window holds the calculator's moment for it. The calculator has it arriving at (12.9904, −25.3821) m/s: **28.513 m/s**, with 406.5 J.

*t = 2.475.* The level ball lands. The window, 2.474 s to 2.476 s, holds 2.474358 s: **validated**. It arrives at (15, −24.2487) m/s: again **28.513 m/s**.

*t = 3.356.* The ball thrown up lands. The window, 3.355 s to 3.357 s, holds 3.355314 s: **validated**. It arrives at (12.9904, −25.3821) m/s, **28.513 m/s**: the same velocity as the ball thrown down, at another time and another place. The scene stops. The first two balls have fallen on below y = 0, where nothing stops them.

**What it shows.** The speed at the ground is fixed by the energy, and the energy by the speed and the height, with the direction playing no part. The weight's work from the cliff top to the ground is m g h, 294 J, by every path. Energy answers "how fast" without saying "when" or "where": those need the motion, which the scene steps. The balls thrown up and down land with one velocity because the one thrown up passes the cliff top again moving 30° below level at 15 m/s.

**Try.** Add a fourth ball, 1 kg at (0, 30) m, thrown straight up at 15 m/s, and stop at its landing. It lands last, at 4.440118 s, falling straight down at 28.513 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
for name, angle in (("Thrown down", "-30"), ("Thrown level", "0"), ("Thrown up", "30")):
    ball = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, decimal("30", METRE)),
        v=polar(decimal("15", METRE_PER_SECOND), degrees(decimal(angle, DIMENSIONLESS))),
        mass=decimal("1", KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (conservation of mechanical energy; the work of gravity depends only on the change of height).
