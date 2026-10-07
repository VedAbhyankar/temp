**The question.** The ball of [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER), 0.5 kg and radius 0.1 m, dropped from 1 m with e = 0.5, now on the Moon. Do the heights change? Do the times?

**The calculator's answer.** The heights do not depend on the pull. h' = e² h comes from energy, ½ u² = g h falling and ½ (e u)² = g h' rising, and g cancels. So the tops are again **0.25, 0.0625 and 0.015625 m**. The times go as 1/√g: the fall takes T = √(2h/g). The Moon's pull at its surface, G M / R² = 4.9028 × 10¹² / 1 737 400² = 1.62422 m/s², against the Earth's 9.82022 m/s², makes every flight √(9.82022 / 1.62422) = **2.4589** times as long: T = 1.1097 s, and the first top at T (1 + e) = **1.6645 s**.

**In the scene.** As in [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER), on the Moon, stepped every 0.5 ms, stopped at 3 s. The Moon does not turn here (A5.27). Turning once a sidereal month, it would add at most Ω² r + 2 Ω |v| = 2.19 × 10⁻⁵ m/s² to a body's acceleration, 14 parts in a million of its pull, at 1.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.11.* The ball meets the floor at 1.80288 m/s, √(2 g h) = 1.80234 m/s and the up to 0.5 ms of fall before the contact is found; it leaves at 0.901441 ± 0.0012 m/s, half as fast. Its kinetic energy falls from 0.812595 J to 0.203149 ± 0.00055 J, a quarter.

*t = 1.665.* The first top, validated: the window 1.665 ± 0.001 s holds the calculator's 1.665 s and the ideal 1.6645 s. The ball's centre is at 0.350226 ± 0.0027 m, its lowest point 0.2502 m up, which holds 0.25 m. On the Earth the same top came at 0.6772 s: 1.665 / 0.6772 = 2.459.

*t = 2.49825* and *t = 2.9155.* The second and third tops, validated, at 0.162613 ± 0.0049 m and 0.115626 ± 0.0062 m: 0.0626 and 0.0156 m up.

**What it shows.** Restitution decides the heights; the pull decides how long the bounces take. The Earth's ball came back to 0.2503, 0.0627 and 0.0156 m at 0.6772, 1.016 and 1.186 s; the Moon's to the same heights at 1.665, 2.498 and 2.916 s: a slower world, with the same shape.

**Try.** Set e = 0.8 before running: the first top comes in the window 1.998 ± 0.001 s, which holds T (1 + e) = 1.1097 × 1.8 = 1.9975 s, its lowest point 0.6406 ± 0.0037 m up, e² of 1 m, as on the Earth at 0.8125 s.

Measured. The Evidence panel sets the ball's e = 0.5, the same on the Moon as on the Earth, beside real balls dropped on the Earth. Martin and Bruce Allen dropped a basketball from 2.05 m (the top of a door), filmed it with a phone, and read the rebound height from the frames; the coefficient of restitution is ε = √(rebound height / release height), and they give each figure's estimated uncertainty (arXiv:2202.03034v2, Tables I and II), read here as a standard uncertainty. The basketball's e is 0.407 ± 0.009 at 14.7 psi and 0.582 ± 0.012 at 15.7 psi, 10.3σ and 6.8σ from 0.5: disagrees with both. The tennis ball's is 0.447 ± 0.023 at 251 K, 2.3σ from 0.5, which agrees, and 0.621 ± 0.014 at 274 K, 8.6σ away. The measurements were made on the Earth; the preset takes the coefficient to be the ball's own and the same where the pull differs, which the heights of this scene show and no measurement on the Moon tests.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_planet("moon")
scene.set_collisions("contact")
scene.set_restitution(decimal("0.5", DIMENSIONLESS))
scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
ball = scene.add_rigid_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("1.1", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.5", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference"; the Moon's G M and radius as the engine holds them (Tier 5, `engine/tier5_gravitation/units.py`).
