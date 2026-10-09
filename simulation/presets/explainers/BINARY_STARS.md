**The question.** Two stars of the Sun's mass, 1 astronomical unit apart, circle their common centre. How fast, and how long is their year?

**The calculator's answer.** Each star circles the centre at r = 0.5 AU = 74.8 million km, pulled by the other from 1 AU away: m v²/r = G m² /(2r)², so v = √(Gm/4r) = **21 064 m/s**. A turn takes 2π r / v = **258 days**. Kepler's third law with the total mass gives the same: T = 2π √(d³/G(m₁ + m₂)), one year divided by √2. Their momenta are equal and opposite; the centre stays still. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** Stepped every day, 86 400 s, under *Velocity Verlet*, with gravitation. **Star A** at (−74.8, 0) million km moving at (0, −21 064) m/s, **Star B** at (74.8, 0) million km moving at (0, 21 064) m/s, each 1.989 × 10³⁰ kg. The scene stops at 259 days.

**Look.**

*t = 64.6 days.* A quarter turn: the stars on the y axis, each pulled toward the other with 1.18 × 10²⁸ N.

*t = 259 days.* Each star is back near its start, 74.8 million km from the centre. The system's energy agrees with its start to a part in 10¹¹, and the total momentum is zero.

**What it shows.** Two bodies pulling each other both move: each circles the centre of mass, and their period follows Kepler's third law with the total mass, T = 2π √(d³/G(m₁ + m₂)) for their separation d. Astronomers weigh binary stars by this law.

**Try.** Make Star B 3 × 10³⁰ kg and its speed 14 000 m/s before running: the stars no longer circle evenly, and the centre of mass drifts.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("86400", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name, side in (("Star A", "-"), ("Star B", "")):
    scene.add_body(
        name,
        x=Vector2(decimal(side + "7.48e10", METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal(side + "21064", METRE_PER_SECOND)),
        mass=decimal("1.989e30", KILOGRAM),
    )
scene.stop_at_time(decimal("22377600", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 23 (binary stars); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
