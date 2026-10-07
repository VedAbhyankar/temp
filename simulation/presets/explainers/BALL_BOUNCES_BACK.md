**The question.** A 0.5 kg ball of radius 0.1 m is dropped from 1 m onto a floor on the Earth, and the floor gives back every bit of the speed the ball meets it with: e = 1. Does the ball come back to 1 m, bounce after bounce?

**The calculator's answer.** The ball falls h = 1 m in the Earth's pull, 9.82022 m/s² at the ground, and meets the floor after T = √(2h/g) = **0.4513 s** at u = √(2gh) = **4.4317 m/s**. With e = 1 it leaves at 4.4317 m/s upward, and energy in the pull carries it back to 1 m at 2T = **0.9026 s**, then again every 2T. The pull is G M / r², weaker by 3 parts in 10⁷ a metre up; in its 1/r potential the rise after a bounce is h e² / (1 + (1 − e²) h / R), and at e = 1 that is h exactly. The ball's top, its centre 0.1 m above its bottom, comes back to **1.1 m**.

**In the scene.** A flat scene, x along and y up, on the Earth, stepped every 0.2 ms. The **Floor** is a static body, a box 4 m wide and 1 m deep with its top at y = 0. The **Ball**, a rigid disc of 0.5 kg and radius 0.1 m, starts at rest with its centre at (0, 1.1) m. The scene's bodies meet by contact with e = 1. A watch asks when the ball's v_y reaches 0, the top of each bounce. The scene stops at 2.3 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0345 m/s² to a body's acceleration, 0.35% of its pull, at 4.44 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.4514.* The first contact, in the Contacts panel. The ball reaches the floor at 4.43285 m/s, in the step that ends at 0.4514 s; the run finds it 0.05 mm into the floor and gives it an impulse of 4.43285 N s, which turns its velocity to (0, 4.43285 ± 0.0039) m/s. The contact is *estimated*: the ball's height carries forward Euler's declared ±0.44 mm, more than the 0.05 mm it went in, so the ranges cannot say it touched within this step. Its kinetic energy reads 4.91253 J before and 4.91253 ± 0.0087 J after: kept.

*t = 0.9028.* The first top: the event's window, 0.9028 ± 0.0006 s, holds the calculator's 0.90280 s, **validated**. The ball's centre is at 1.10089 ± 0.0044 m, which holds 1.1 m.

*t = 1.8062.* The second top, validated, at 1.10177 ± 0.012 m. The run's top creeps up 0.9 mm a bounce: forward Euler gains ½ m g² T dt = 2.2 mJ on each fall and each rise (Tier 3's drift), 4.4 mJ a bounce, which the system's mechanical energy shows, 5.40112 J at the start and 5.40548 ± 0.044 J at the first top. The declared range holds the true height throughout.

**What it shows.** At e = 1 a contact reverses the closing speed and keeps the kinetic energy: the floor's impulse, 2 m u, gives back the speed it takes. The floor is a static body, outside the system, so the ball's momentum changes at each bounce, from −2.216 to +2.216 kg m/s, as the environment allows; its energy, the pull's being a potential, is kept.

**Try.** Set the restitution to 0.5 before running ([Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER)). Set the contact mode off: the ball falls through the floor, as every body did before Tier 7. Halve the step to 0.1 ms: the creep halves, the first top reading 1.10044 ± 0.0022 m, and so does each range.

Measured. The Evidence panel sets this floor's e = 1 beside real balls. Martin and Bruce Allen dropped a basketball from 2.05 m (the top of a door), filmed it with a phone, and read the rebound height from the frames; the coefficient of restitution is ε = √(rebound height / release height), and they give each figure's estimated uncertainty (arXiv:2202.03034v2, Tables I and II), read here as a standard uncertainty. The basketball's best figure, at 27.7 psi, is 0.869 ± 0.018, and the tennis ball's, warmed to 353 K, 0.813 ± 0.004. An elastic floor, e = 1, stands 7.3σ from the first and 46.8σ from the second: it disagrees with both. A real ball loses some of its energy at every bounce, to heat and sound, and the loss shrinks as the ball gets stiffer without reaching zero. e = 1 is the limit a floor of Tier 7 can be set to, and no ball in these tables reached it.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0002", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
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
scene.stop_at_time(decimal("2.3", SECOND))
```

**Sources.** Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006): the impulse along the contact normal; MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic and inelastic collisions).
