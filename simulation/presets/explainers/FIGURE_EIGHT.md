**The question.** Three equal bodies pulling one another: is there any motion that repeats? Chenciner and Montgomery proved in 2000 that there is one in which all three chase one another round a single figure eight.

**The calculator's answer.** No formula gives the three-body motion; that is the fact that makes numerical integration necessary. The figure-eight solution is known numerically: with G m = 1 m³/s², the bodies start at (±0.97000436, ∓0.24308753) m and at the origin, the outer two moving at (0.466203685, 0.43236573) m/s and the middle one at twice that the other way. The period is **6.3259 s**. The total momentum is zero, and stays zero. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** A flat scene, stepped every 0.01 s, under *Velocity Verlet*, with gravitation. **Body A**, **Body B** and **Body C**, each of mass 1/G = 14 982 844 643 kg, so that G m = 1 m³/s², start as above. The scene stops at 6.33 s, one period.

**Look.**

*t = 2.11.* A third of the period: each body is where another began. Body A is at the origin, Body C's start; Body B at (0.9708, −0.2421) m, Body A's; Body C at (−0.9695, 0.2435) m, Body B's. The three follow one curve, a third of a period apart.

*t = 6.33.* All three are back where they started: Body A at (0.9719, −0.2414) m against (0.9700, −0.2431) m. The system's energy agrees with its start to 1.4 parts in 10⁸, and its momentum is zero.

**What it shows.** A gravitational three-body motion can be periodic and stable enough to compute, but only numerically: the scene's bodies follow the eight because the integrator keeps the energy and the step is small against the orbit. The momentum check holds exactly in any three-body motion; the eight's shape is the integrator's achievement.

**Try.** Set the step to 0.05 s before running: the eight still closes, Body A within 1.4 cm of its start after one period, and the energy is kept to a part in 10⁵.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name, x, y, vx, vy in (
    ("Body A", "0.97000436", "-0.24308753", "0.466203685", "0.43236573"),
    ("Body B", "-0.97000436", "0.24308753", "0.466203685", "0.43236573"),
    ("Body C", "0", "0", "-0.93240737", "-0.86473146"),
):
    scene.add_body(
        name,
        x=Vector2(decimal(x, METRE), decimal(y, METRE)),
        v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
        mass=decimal("14982844643", KILOGRAM),
    )
scene.stop_at_time(decimal("6.33", SECOND))
```

**Sources.** Chenciner and Montgomery, "A remarkable periodic solution of the three-body problem in the case of equal masses", *Annals of Mathematics* 152 (2000), 881–901; MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
