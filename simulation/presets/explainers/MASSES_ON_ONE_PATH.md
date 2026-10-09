**The question.** A 0.1 kg ball and a 10 kg ball are launched together at 20 m/s and 45° on the Earth, with no air. The heavy one weighs a hundred times as much. Does it follow a lower path?

**The calculator's answer.** In the Earth's real pull, 9.82022 m/s² at the ground, their weights are (0, −0.982022) N and (0, −98.2022) N; their accelerations are each weight over its mass, (0, −9.82022) m/s², the same. So each flies Tier 1's launch at 45°: y = x − g x²/400, up 10.183 m at 1.44010 s, and down **40.732 m** away at **t = 2.88021 s**. Over the flight the pull weakens with height and, 40 m along, leans back toward the Earth's centre by x/R of itself; the calculator keeps the pull at the launch and carries what that leaves out as a bounded error, 0.09 mm on the landing place and 12 µs on its moment (A5.28).

**In the scene.** A flat scene, x along and y up, stepped every 1 ms, standing on the Earth: its real pull, G M / r² toward its centre below the origin. The **0.1 kg ball** and the **10 kg ball** both start at (0, 0) m with `polar(20 m/s, 45°)`, and no named forces. A watch asks when each reaches y = 0; the scene stops at the 10 kg ball's. They are drawn one over the other the whole way. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.38% of its pull, at 20 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* The weights read (0, −0.982022) N and (0, −98.2022) N, and both accelerations (0, −9.82022) m/s².

*t = 1.* Both are at (14.1421, 9.23694 ± 0.0049) m, where ± 0.0049 m is its range, against the calculator's (14.1421, 9.23202) m, moving at (14.1421, 4.32193) m/s. Along, their positions are the same binary64 numbers at every step; their heights differ by 10⁻¹⁶ m at most, the rounding of each m g/m.

*t = 2.882.* Both landings are events, noticed in the same step. The window of each runs from 2.880 s to 2.883 s and holds the calculator's 2.88021 s, so both events are **validated**. Over it each ball is between 40.7293 and 40.7717 m along, which holds 40.7323 m. The scene stops.

**What it shows.** Galileo's result in two axes: the path of a thrown body does not depend on its mass, because the Earth's pull grows with the mass exactly as the resistance to it does (A2.7). This is Tier 1's launched ball, its fall now caused by a weight in place of being given.

**Try.** Launch both at 60°: they land together, 35.275 m away, at 3.52752 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
for name, mass in (("0.1 kg ball", "0.1"), ("10 kg ball", "10")):
    ball = scene.add_body(
        name,
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
        mass=decimal(mass, KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the gravitational force m g) and Lecture 4, "The Motion of Projectiles"; Shiffman, *The Nature of Code*, Chapter 2, "Forces" (gravity scaled by mass); G. Petit and B. Luzum (eds.), IERS Conventions (2010), table 1.1 (the Earth's G M).
