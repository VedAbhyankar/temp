**The question.** A baton 0.8 m long is thrown up at (2, 9.8) m/s on the Earth, spinning twice a second. How does it move?

**The calculator's answer.** The engine applies the Earth's pull at the centre of mass, so it has no torque about it, and the two motions are separate. (Across the 0.8 m rod the real pull varies by parts in 10⁷, a torque of at most 6 × 10⁻⁸ N m, which the scene leaves out.) The centre runs Tier 1's parabola in the pull at the ground, 9.82022 m/s²: it rises for 9.8/9.82022 = 0.99794 s, to 1.5 + 9.8²/(2 × 9.82022) = 6.3899 m, and comes back to 1.5 m at **t = 1.99588 s**, 3.9918 m along. The baton turns at a steady 12.566 rad/s, two turns a second: by then **25.080 rad**, just short of four turns.

**In the scene.** A flat scene, x along and y up, standing on the Earth (`set_planet("earth")`), stepped every 1 ms under *Velocity Verlet*. The **Baton**, a rod of 0.5 kg and 0.8 m, at (0, 1.5) m, thrown at (2, 9.8) m/s, spinning at 12.566 rad/s. A watch asks when the baton's centre comes back to y = 1.5 m and stops the scene. The strobe marks its place every 0.1 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0353 m/s² to a body's acceleration, 0.36% of its pull, at 10 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* The centre is just past its top, at (2, 6.3899) m, moving at (2, −0.0202) m/s; the baton has turned two full turns and lies as it began.

*t = 1.996.* The centre is back at 1.5 m, at (3.992, 1.4989) m, noticed in the step ending at 1.996 s: its window, 1.995 s to 1.996 s, holds the calculator's 1.99588 s, so the event is **validated**. The angle reads 25.081736 rad against the calculator's 25.081736 rad, 12.566 × 1.996. The spin is constant, so the angle's range is rounding alone, 6 × 10⁻¹³ rad. The centre's range, 1.2 × 10⁻⁷ m on the height, is the World's estimate of Verlet's error: the Earth's pull weakens by 1.5 parts in a million over the 4.9 m rise, 2 h/R, and under a pull that varies Verlet is no longer exact.

**What it shows.** A rigid body's motion splits into the motion of its centre of mass, under the net force, and its turning about that centre, under the net torque about it. A pull applied at the centre gives a force and no torque about it: thrown things spin steadily while they fall.

**Try.** Give the baton no spin before running: the same parabola, and it lies level throughout.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
baton = scene.add_rigid_body(
    "Baton",
    x=Vector2(0.0 * METRE, decimal("1.5", METRE)),
    v=Vector2(decimal("2", METRE_PER_SECOND), decimal("9.8", METRE_PER_SECOND)),
    mass=decimal("0.5", KILOGRAM),
    shape=shapes.Box(decimal("0.8", METRE), 0.0 * METRE),
    omega=decimal("12.566", RADIAN_PER_SECOND),
)
scene.stop_when(scene.watch_position(baton.id, decimal("1.5", METRE), axis=1))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy); Lecture 20 (angular momentum, torques, conservation of angular momentum).
