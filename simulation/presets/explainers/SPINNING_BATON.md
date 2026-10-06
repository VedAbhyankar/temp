**The question.** A baton 0.8 m long is thrown up at (2, 9.8) m/s, spinning twice a second. How does it move?

**The calculator's answer.** The weight acts at the centre of mass and has no torque about it, so the two motions are separate. The centre runs Tier 1's parabola: it rises for 1 s, to 1.5 + 4.9 = 6.4 m, and comes back to 1.5 m at **t = 2 s**, 4 m along. The baton turns at a steady 12.566 rad/s, two turns a second: in 2 s, **25.13 rad**, four turns.

**In the scene.** A flat scene, x along and y up, in Earth's field, stepped every 1 ms under *Velocity Verlet*. The **Baton**, a rod of 0.5 kg and 0.8 m, at (0, 1.5) m, thrown at (2, 9.8) m/s, spinning at 12.566 rad/s. A watch asks when the baton's centre comes back to y = 1.5 m and stops the scene. The strobe marks its place every 0.1 s.

**Look.**

*t = 1.* The centre is at the top, (2, 6.4) m, moving at (2, 0) m/s; the baton has turned two full turns and lies as it began.

*t = 2.* The centre is back at 1.5 m, (4, 1.5) m, noticed in the step ending at 2 s and **validated**. The angle reads 25.132 rad against the calculator's 25.132 rad. Verlet is exact under the constant field and the constant spin, so both ranges are rounding alone.

**What it shows.** A rigid body's motion splits into the motion of its centre of mass, under the net force, and its turning about that centre, under the net torque about it. A uniform field gives a force and no torque about the centre: thrown things spin steadily while they fall.

**Try.** Give the baton no spin before running: the same parabola, and it lies level throughout.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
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
