**The question.** A 0.1 kg superball of radius 0.1 m is thrown at (4, 4) m/s inside a closed box on the Earth: a floor, a ceiling 1.2 m above it and two walls 3 m apart, all static. With e = 1 every wall gives back the speed it takes. Does the ball's energy stay where it began, bounce after bounce?

**The calculator's answer.** A wall's normal is level, so its impulse reverses v_x and leaves v_y alone; the floor's and the ceiling's normals are upright, so theirs reverse v_y and leave v_x. With e = 1 each contact keeps the speed along its normal, and so the kinetic energy; between contacts the pull keeps kinetic plus potential energy. At the start: ½ × 0.1 × 32 = 1.6 J of kinetic energy, and m g h = 0.1 × 9.82 × 0.5 = 0.491 J of potential energy above the ground, **2.091 J** in all. v_x stays ±4 m/s, so the ball crosses the 2.8 m between the walls, less its diameter, in 0.7 s.

**In the scene.** A flat scene on the Earth, stepped every 0.5 ms, e = 1. **Floor**, **Ceiling**, **Left wall** and **Right wall**, static boxes enclosing the region from x = −1.5 to 1.5 m and y = 0 to 1.2 m. The **Superball** starts at (−1, 0.5) m moving at (4, 4) m/s. The scene stops at 2 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0348 m/s² to a body's acceleration, 0.36% of its pull, at 6.32 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.1985.* The ceiling: an impulse of 0.410137 N s downward, and the ball leaves at (4, −2.05069 ± 0.0098) m/s, v_y reversed, v_x untouched.

*t = 0.4875.* The floor: 0.977746 N s upward; the ball leaves at (4, 4.88873 ± 0.02) m/s.

*t = 0.6.* The right wall: 0.8 N s, 2 m |v_x|; v_x turns to −4 m/s while v_y, 3.78396 m/s, runs on.

*t = 2.* Nine contacts so far. The ball is at (1.396, 0.922625) ± 0.092 m, moving at (4, −2.79211) ± 0.069 m/s. The system's mechanical energy reads 2.09583 ± 0.2 J against 2.09101 J at the start: kept within its range. The 4.8 mJ above the start is forward Euler's drift over 2 s of flight (Tier 3).

**What it shows.** A frictionless contact acts along its normal alone: the walls change v_x, the floor and the ceiling v_y. At e = 1 a contact keeps the kinetic energy exactly, so the only drift is the integrator's, and the ranges hold the true energy throughout. The ball's momentum changes at every contact, since the box is static and stands outside the system.

**Try.** Set e = 0.9 before running: each wall keeps 0.9 of the speed along its normal, so after the two walls by 2 s v_x reads 3.24 m/s, 4 × 0.9², and the mechanical energy 1.38312 ± 0.1 J of the 2.09101 J the ball began with.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
for name, x, y, width, height in (
    ("Floor", "0", "-0.25", "3.4", "0.5"),
    ("Ceiling", "0", "1.45", "3.4", "0.5"),
    ("Left wall", "-1.75", "0.6", "0.5", "1.7"),
    ("Right wall", "1.75", "0.6", "0.5", "1.7"),
):
    scene.add_static_body(
        name,
        x=Vector2(decimal(x, METRE), decimal(y, METRE)),
        shape=shapes.Box(decimal(width, METRE), decimal(height, METRE)),
    )
scene.add_rigid_body(
    "Superball",
    x=Vector2(decimal("-1", METRE), decimal("0.5", METRE)),
    v=Vector2(decimal("4", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND)),
    mass=decimal("0.1", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.stop_at_time(decimal("2", SECOND))
```

**Sources.** Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006); MIT 8.01 Fall 1999 (Lewin), Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference".
