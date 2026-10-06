**The question.** The Earth and the Moon pull each other. Does the Earth move, and how long is the month?

**The calculator's answer.** For two bodies the period is T = 2π √(d³ / G(M + m)), with d = 384 400 km, M = 5.972 × 10²⁴ kg and m = 7.342 × 10²² kg: **27.28 days**, the sidereal month. Here the Earth starts at rest and the Moon moves at 1024.53 m/s, the relative speed √(G(M + m)/d) of a circular orbit. The total momentum, the Moon's 7.52 × 10²⁵ kg m/s, belongs to the pair: their centre of mass moves at 7.52 × 10²⁵ / 6.045 × 10²⁴ = **12.44 m/s**, and keeps moving. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** Stepped every hour, under *Velocity Verlet*, with gravitation. The **Earth** at rest at the origin; the **Moon** at (384 400 km, 0) moving at (0, 1024.53) m/s. Each is drawn at its own radius, 6371 km and 1737 km. The scene stops at 2 358 000 s, 27.29 days.

**Look.**

*Throughout.* The Earth does not stay put: it swings around the pair's centre of mass, 4670 km from its own centre, inside the Earth, while the whole pair drifts along y at 12.44 m/s. Trace the paths: the Earth's is a wave, the Moon's a stretched loop.

*t = 27.29 days.* The Moon is back where it started relative to the Earth, 0.08° past: the month of 27.28 days. The pair has drifted 29 330 km. The distance between them has stayed between 384 400 and 384 419 km; the energy and the momentum agree with their start.

**What it shows.** Gravitation acts both ways: the Moon pulls the Earth as hard as the Earth pulls the Moon, and the Earth's wobble is 1/81 of the Moon's circle, in the inverse ratio of their masses. With no outside force the centre of mass moves in a straight line at constant speed, whatever the bodies do around it.

**Try.** Before running, give the Earth a velocity of (0, −12.44) m/s and the Moon (0, 1012.09) m/s: the same relative motion, the total momentum zero, and the pair circles a centre of mass at rest.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972e24", KILOGRAM),
    radius=decimal("6371000", METRE),
)
scene.add_body(
    "Moon",
    x=Vector2(decimal("3.844e8", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("1024.53", METRE_PER_SECOND)),
    mass=decimal("7.342e22", KILOGRAM),
    radius=decimal("1737400", METRE),
)
scene.stop_at_time(decimal("2358000", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 15 (centre of mass); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
