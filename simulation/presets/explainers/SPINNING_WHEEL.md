**The question.** A wheel spins at 3 rad/s with nothing turning it faster or slower. What does it do?

**The calculator's answer.** With no torque the angular acceleration is zero and the spin stays: ω = 3 rad/s, θ = 3t. A disc of 2 kg and radius 0.5 m has I = ½ m r² = **0.25 kg m²**, so its angular momentum is I ω = **0.75 kg m²/s** and its rotational kinetic energy ½ I ω² = **1.125 J**. In 5 s it turns through **15 rad**, 2.39 turns.

**In the scene.** A flat scene seen from above, stepped every 10 ms. The **Wheel**, a disc of 2 kg and radius 0.5 m, at rest at the origin and spinning at 3 rad/s (`add_rigid_body(..., omega=3 rad/s)`). The line from its centre marks its own x axis, so its turning shows. The scene stops at 5 s.

**Look.**

*t = 1.* The angle reads 3 rad (172°), the spin 3 rad/s; the calculator's angle is 3 rad. With no angular acceleration forward Euler leaves nothing out, and the ranges are rounding alone.

*t = 5.* The angle reads 15 ± 2e-13 rad against the calculator's 15 rad. The Inspector's Turning readout gives the angular momentum, 0.75 kg m²/s, and the rotational energy, 1.125 J, as at the start.

**What it shows.** Rotation has its own first law: a body turning with no torque keeps turning at the same rate. Its angular momentum, I ω, is kept, as a body's momentum is kept with no force.

**Try.** Type a spin of 6 rad/s in the Inspector before running: the angular momentum doubles to 1.5 kg m²/s and the energy quadruples to 4.5 J.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_rigid_body(
    "Wheel",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("2", KILOGRAM),
    shape=shapes.Disc(decimal("0.5", METRE)),
    omega=decimal("3", RADIAN_PER_SECOND),
)
scene.stop_at_time(decimal("5", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy); Lecture 20 (angular momentum, torques, conservation of angular momentum).
