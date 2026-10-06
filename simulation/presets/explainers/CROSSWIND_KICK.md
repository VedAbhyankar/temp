**The question.** A 0.45 kg football is kicked at 20 m/s, 45° up, straight down the pitch, while a steady crosswind pushes it sideways with 1 N. Where does it land, compared with the same kick in still air?

**The calculator's answer.** The motion has three axes, each on its own. Up, the Earth's real pull gives 9.82022 m/s² down at the ground: the ball is back on the ground at **t = 2.88021 s**, as Tier 1's launch at 45°. Along, nothing acts: 14.1421 m/s for 2.88021 s, **40.732 m**. Across, the wind gives 1/0.45 = **2.2222 m/s²**: ½ × 2.2222 × 2.88021² = **9.2173 m** to the side, where it arrives moving sideways at 6.4005 m/s. The kick in still air lands at (40.732, 0, 0) m at the same moment.

**In the scene.** A solid scene of three axes, x along, y up and z across, stepped every 1 ms, standing on the Earth: its real pull, G M / r² toward its centre straight below the origin. The **Kick in still air** and the **Kick in a crosswind**, 0.45 kg each, each a body with a mass (its acceleration is the net force over its mass), both start at (0, 0, 0) m with `spherical(20 m/s, 45°, 0°)`: 45° up, turned 0° round. The second has a force "wind" of (0, 0, 1) N that never ends. A watch asks when each reaches y = 0; the scene stops at the second's. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0369 m/s² to a body's acceleration, 0.38% of its pull, at 21 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* The windblown ball's net force reads (0, −4.4191, 1) N, its weight and the wind, and its acceleration (0, −9.82022, 2.22222) m/s².

*t = 1.* Both balls are at (14.1421, 9.23694 ± 0.0049) m along and up, where ± 0.0049 m is its range; the windblown one is also 1.11 ± 0.0011 m across, against the calculator's 1.11111 m, moving across at 2.22222 m/s.

*t = 2.882.* Both landings are events, noticed in the same step. The window of each runs from 2.880 s to 2.883 s and holds the calculator's 2.88021 s, so both events are **validated**. Over it both balls are between 40.7293 and 40.7717 m along; the still-air kick is at 0 across, and the windblown one between 9.20959 and 9.2352 m across, which holds 9.21732 m. The scene stops.

**What it shows.** Forces in three axes add and act axis by axis: a force across moves the ball across and leaves its progress along the pitch the same binary64 numbers at every step. Its height it leaves to within 10⁻¹¹ m: 9 m across, the Earth's pull leans toward the centre, below the origin, by z/R of itself, and 3 parts in 10¹² less of it points down. The ball lands at the same moment and the same distance along as the kick in still air, displaced sideways.

**Try.** Make the windblown ball twice as heavy, 0.9 kg: the same wind gives it half the acceleration, and it lands 4.6087 m to the side.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
for name in ("Kick in still air", "Kick in a crosswind"):
    ball = scene.add_body(
        name,
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=spherical(
            decimal("20", METRE_PER_SECOND),
            degrees(decimal("45", DIMENSIONLESS)),
            degrees(decimal("0", DIMENSIONLESS)),
        ),
        mass=decimal("0.45", KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.set_force(ball.id, "wind", Vector3(0.0 * NEWTON, 0.0 * NEWTON, decimal("1", NEWTON)))
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma as a vector relationship); Shiffman, *The Nature of Code*, Chapter 2, "Forces" (a wind as a force applied every frame); G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M).
