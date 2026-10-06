**The question.** Tier 3 ended on a failure: a 1 kg ball dropped from 490 m and stepped every 0.1 s by forward Euler had 48.02 J more energy after 10 s than it started with. Does a better integrator keep the energy?

**The calculator's answer.** The ball falls ½ g t² = 490 m in **10 s**, landing at 98 m/s. Its mechanical energy, m g h = 1 × 9.8 × 490 = **4802 J**, is constant: potential energy at the start, kinetic at the end. Velocity Verlet moves the body by x + v dt + ½ a dt² and then updates the velocity with the average of the old and new accelerations. Under a constant acceleration both formulas are the exact motion, so Verlet leaves nothing out and declares no truncation (A5.6). Forward Euler, by contrast, leaves out ½ a dt² every step.

**In the scene.** A flat scene, x along and y up, in a uniform field, (0, −9.8) m/s², stepped every 0.1 s, as in Tier 3's *Euler's energy drift*, with the integrator chosen in the toolbar as *Velocity Verlet* (`set_integrator("velocity verlet")`). The scene keeps a uniform field because its subject is Verlet's exactness under a constant acceleration. That field is the limit of a planet's pull near its ground: over this 490 m fall it leaves out at most g h²/R = 0.37 J of the ball's potential energy (A5.21). On the Earth's real pull (`set_planet("earth")`, A5.27), which grows by 0.015% on the way down, Verlet is no longer exact, and it still keeps the energy: 4811.53939 J at the start, 4811.53942 ± 0.00017 J at 10 s. The **Ball**, 1 kg, starts at rest at (0, 490) m. The scene stops at 10 s. Under a uniform field the calculator still follows the ball, and every step is checked against it.

**Look.**

*t = 0.1.* The ball is at 489.951 m, ½ × 9.8 × 0.01 = 0.049 m down, its range rounding alone. Euler had it still at 490 m.

*t = 5.* The ball is at 367.5 m, as the calculator says, moving at 49 m/s.

*t = 10.* The ball is at 1.5 × 10⁻¹² m: zero, to the rounding of 100 steps. The Readings' system line gives a mechanical energy of 4802 J, its range ± 6 × 10⁻¹¹ J, and the Energy graph's line is flat. Euler's had climbed to 4850.02 J.

**What it shows.** An integrator's error is a property of the integrator. Verlet's error depends on how the acceleration changes along the step, and here it does not change, so Verlet is exact and the energy is kept to rounding. Under a force that varies with position it makes an error of second order: halving the step quarters it.

**Try.** Choose *Forward Euler* in the toolbar before running: the energy at 10 s reads 4850.02 ± 48.02 J, Tier 3's drift.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.1", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("490", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** MIT 18.03 Spring 2010 (Mattuck), Lecture 2 (Euler's method and its error); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
