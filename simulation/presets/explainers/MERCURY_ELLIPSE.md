**The question.** Mercury is 46.0 million km from the Sun at its nearest, moving at 58.98 km/s. Where is it farthest, and how fast does it move there?

**The calculator's answer.** Kepler's second law: the line from the Sun sweeps equal areas in equal times, so at the two ends of the ellipse r v is the same. With the energy, ½ v² − GM/r, also the same, the aphelion is r_a = 69.8 million km, where v_a = r_p v_p / r_a = 46.0 × 58.98 / 69.8 = **38.9 km/s**. The ellipse's semi-major axis is (46.0 + 69.8)/2 = 57.9 million km, and Kepler's third law gives a period of **88 days**. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

**In the scene.** A flat scene seen from above, stepped every 2 hours, under *Velocity Verlet*, with gravitation. The **Sun**, 1.989 × 10³⁰ kg, at rest at the origin, drawn at its radius of 695 700 km; **Mercury**, 3.301 × 10²³ kg, at (4.6 × 10¹⁰, 0) m moving at (0, 58 980) m/s. A watch asks when Mercury crosses y = 0. The scene stops at 88 days, 7 603 200 s.

**Look.**

*t = 43.9 days.* Mercury is farthest from the Sun: 69.782 million km, moving at 38.880 km/s. 46.0 × 58.980 and 69.782 × 38.880 are both 2713 (×10¹⁵ m²/s): Kepler's second law, from Newton's.

*t = 44.0 days.* Mercury crosses y = 0, the far end of its orbit: the event is **undetermined**, with no closed form to check it against.

*t = 87.9 days.* Back at perihelion: 46.000 million km at 58.980 km/s, and the watch answers again. The system's energy has held its start to a part in a billion.

*Throughout.* The Sun moves too: Mercury pulls it round a small circle of its own, 74 km from where it began by the end. The system's momentum is kept.

**What it shows.** Newton's inverse square law gives Kepler's ellipses: the planet slows as it climbs away from the Sun and speeds up as it falls back, and the product r v at the two ends is kept (angular momentum, Tier 6's quantity). Verlet keeps the ellipse closed to the metre's precision over a full orbit.

**Try.** Raise Mercury's speed to 70 000 m/s before running: still bound, its ellipse stretches far out past the Earth's orbit; at 75 970 m/s, √(2GM/r), it would escape the Sun.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("7200", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Sun",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1.989e30", KILOGRAM),
    radius=decimal("695700000", METRE),
)
mercury = scene.add_body(
    "Mercury",
    x=Vector2(decimal("4.6e10", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("58980", METRE_PER_SECOND)),
    mass=decimal("3.301e23", KILOGRAM),
)
scene.watch_position(mercury.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("7603200", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 22 (Kepler's laws, elliptical orbits, change of orbits); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
