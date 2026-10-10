**The question.** From the top of a 30 m cliff, three 1 kg balls are thrown at 15 m/s: one 30° below level, one level, and one 30° above. Which hits the ground fastest?

**The calculator's answer.** All three hit it at the same speed. Each starts with ½ × 1 × 15² = 112.5 J of kinetic energy and, 30 m up in the Earth's real pull, m g₀ h R/(R + h) = 9.82022 × 30 × (1 − 4.7 × 10⁻⁶) = 294.605 J of potential energy: 407.105 J. At the ground its potential energy is zero, so its kinetic energy is 407.105 J. Its speed is then √(2 × 407.105) = **28.5343 m/s**, whichever direction it was thrown in. Their times differ. The ball thrown down lands at **1.82338 s**, the level one at **2.47182 s** and the one thrown up at **3.35086 s**, at 23.686 m, 37.077 m and 43.529 m out.

**In the scene.** A flat scene standing on the Earth (`set_planet("earth")`). Three balls, **Thrown down**, **Thrown level** and **Thrown up**, each 1 kg at (0, 30) m, thrown by `polar(15 m/s, θ)` for θ = −30°, 0° and 30°. They are stepped every 1 ms. Each has a watch for y = 0, and the scene stops at the last landing. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0401 m/s² to a body's acceleration, 0.41% of its pull, at 42.5 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.824.* The ball thrown down lands, an event. Its window runs from 1.823 s to 1.825 s and holds 1.82338 s, so the event is **validated**: its window holds the calculator's moment for it. The calculator has it arriving at (12.9904, −25.4059) m/s: **28.5343 m/s**, with 407.104 J. The ball thrown up is then 27.3533 m up, past its top and falling at 10.4119 m/s, and the level one 13.6733 m up. Each of the three has 407.193 ± 0.18 J of mechanical energy, the ± being a range: the same to 10⁻⁶ J at every step, though the balls are far apart.

*t = 2.473.* The level ball lands. The window, 2.471 s to 2.473 s, holds 2.47182 s: **validated**. It arrives at (15, −24.2736) m/s: again **28.5343 m/s**.

*t = 3.352.* The ball thrown up lands. The window, 3.350 s to 3.353 s, holds 3.35086 s: **validated**. It arrives at (12.9904, −25.4059) m/s, **28.5343 m/s**: the same velocity as the ball thrown down, at another time and another place. The scene stops. The first two balls have fallen on below y = 0, where nothing stops them.

**What it shows.** The speed at the ground is fixed by the energy, and the energy by the speed and the height, with the direction playing no part. The weight's work from the cliff top to the ground is the potential energy lost, 294.605 J, by every path. Energy answers "how fast" without saying "when" or "where": those need the motion, which the scene steps. The balls thrown up and down land with one velocity because the one thrown up passes the cliff top again moving 30° below level at 15 m/s.

**Try.** Add a fourth ball, 1 kg at (0, 30) m, thrown straight up at 15 m/s, and stop at its landing. It lands last, at 4.43317 s, falling straight down at 28.5343 m/s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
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
