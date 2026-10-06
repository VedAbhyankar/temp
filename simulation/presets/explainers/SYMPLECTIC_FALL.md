**The question.** Symplectic Euler is forward Euler with the two updates in the other order: first the velocity, v + a dt, then the position with the new velocity. What does that change do to a falling ball?

**The calculator's answer.** The true ball falls 490 m in 10 s. Symplectic Euler's ball moves each step at the velocity the step ends with, so it runs ahead of the true one: after n steps it has fallen a dt² (1 + 2 + … + n) = ½ g t (t + dt), **½ g t dt** farther than the truth, the mirror image of forward Euler, which falls short by the same amount. At 10 s that is ½ × 9.8 × 10 × 0.1 = **4.9 m**, and its energy is low by ½ m g² t dt = **48.02 J**. The engine declares ½ |a| dt² per step in the position's range, so the range still holds the truth (A5.6).

**In the scene.** The ball of *Verlet keeps the ball's energy*, dropped from 490 m in a uniform field, (0, −9.8) m/s², stepped every 0.1 s, under *Symplectic Euler*. On the Earth's real pull (`set_planet("earth")`) the ball starts with 4811.54 J and ends 48.21 J low, at 4763.33 ± 96 J: the same mirror image of forward Euler. The uniform field is the limit of that pull near the ground: over the 490 m it leaves out at most g h²/R = 0.37 J of the ball's potential energy (A5.21). A watch asks when the ball reaches y = 0. The scene stops at 10 s.

**Look.**

*t = 0.1.* The ball is at 489.902 ± 0.049 m: Euler-with-the-new-velocity moved it 0.098 m, twice the true 0.049 m.

*t = 10.* The ball crosses y = 0 in the last step: the watch's window holds the calculator's 10 s, **validated**. The ball is at −4.9 ± 4.9 m, and the system's mechanical energy reads 4753.98 ± 48 J against 4802 J at the start: low by 48.02 J, inside its range.

**What it shows.** Under a constant force symplectic Euler is no better than forward Euler; its error is the same size, the other way. Its virtue shows in an orbit, where forward Euler's error compounds and symplectic Euler's does not (*A satellite under symplectic Euler*).

**Try.** Set the step to 0.01 s before running: the energy at 10 s is low by 4.802 J, a tenth as much.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.1", SECOND))
scene.set_integrator("symplectic euler")
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("490", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** MIT 18.03 Spring 2010 (Mattuck), Lecture 2 (Euler's method and its error); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
