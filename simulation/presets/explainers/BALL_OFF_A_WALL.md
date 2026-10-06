### The question

Two 0.2 kg balls of radius 0.1 m slide on a plane with no field toward a wall at 2 m/s, 30° from the wall's normal. The wall gives one back all its speed across the wall, e = 1, and the other half, e = 0.5. At what angle does each leave, and how fast?

### The calculator's answer

A frictionless wall pushes along its normal alone (A7.5), so each ball's velocity splits in two: across the wall, u_n = 2 cos 30° = 1.73205 m/s, and along it, u_t = 2 sin 30° = 1 m/s. The push turns u_n into e u_n, reversed, and leaves u_t as it was. The elastic ball leaves at (−1.73205, 1) m/s, 2 m/s at 30° from the normal: the angle of incidence. The soft ball leaves at (−0.866025, 1) m/s, 1.32288 m/s at atan(1 / 0.866025) = 49.1° from the normal, leaning toward the wall. The impulses are (1 + e) m u_n: 0.69282 N s and 0.519615 N s. The soft ball loses (1 − e²) ½ m u_n² = 0.225 J of its 0.4 J, all of it from the motion across the wall. Each centre reaches x = 0.9 m, a radius from the wall's face, at 0.9 / 1.73205 = 0.51962 s.

### In the scene

A flat scene with no field, stepped every 0.1 ms. The Wall is a static body, a box 0.5 m wide and 4 m tall with its face at x = 1 m. The Elastic ball starts at (0, 0.6) m and the Soft ball at (0, −0.6) m, each moving at 2 m/s, 30° above the x axis. The scene's bodies meet by contact with e = 1, and the pair of the Soft ball and the Wall with e = 0.5 (A7.14). The scene stops at 1 s.

### Look

At t = 0.5197 s, both contacts, in the Contacts panel, in the step that ends here, each found 0.15 mm into the wall. The elastic ball's impulse reads 0.69282 N s and turns its velocity to (−1.73205, 1) m/s; its kinetic energy reads 0.4 J before and after: kept. The soft ball's reads 0.519615 N s and turns its velocity to (−0.866025, 1) m/s; its energy goes from 0.4 J to 0.175 J. The v_y of each, 1 m/s, is untouched.

At t = 0.5198 s, the soft ball is logged again, still 0.06 mm into the wall, with j = 0: it is already moving away, and a contact only pushes bodies that close (A7.6).

At t = 1 s, the elastic ball is at (0.0682428 ± 0.00035, 1.6) m and the soft ball at (0.484195 ± 0.00026, 0.4) m; each range holds the calculator's place. The system's mechanical energy reads 0.575 J of the 0.8 J at the start, the 0.225 J the soft contact took. The wall is outside the system, so the momentum changes, from (0.69282, 0.4) to (−0.519615, 0.4) kg m/s: its x part alone.

### What it shows

A wall without friction acts on the part of the velocity across it and on no other: the part along it passes through the contact unchanged. The angle of reflection equals the angle of incidence only at e = 1; below it the ball leaves flatter, closer to the wall, by tan θ_out = tan θ_in / e. Light off a mirror and a billiard ball off a cushion follow the first; a ball of putty, the second.

### Try

Set the pair's restitution to 0 before running: the soft ball keeps only its 1 m/s along the wall and slides up it. Set the scene's restitution to 0.5 as well: both balls leave at 49.1°. Halve the step: each contact is found nearer the wall's face, and each end range narrows.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
wall = scene.add_static_body(
    "Wall",
    x=Vector2(decimal("1.25", METRE), 0.0 * METRE),
    shape=shapes.Box(decimal("0.5", METRE), decimal("4", METRE)),
)
scene.add_rigid_body(
    "Elastic ball",
    x=Vector2(0.0 * METRE, decimal("0.6", METRE)),
    v=angles.polar(decimal("2", METRE_PER_SECOND), angles.degrees(decimal("30", DIMENSIONLESS))),
    mass=decimal("0.2", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
soft = scene.add_rigid_body(
    "Soft ball",
    x=Vector2(0.0 * METRE, decimal("-0.6", METRE)),
    v=angles.polar(decimal("2", METRE_PER_SECOND), angles.degrees(decimal("30", DIMENSIONLESS))),
    mass=decimal("0.2", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.set_pair_restitution(soft.id, wall.id, decimal("0.5", DIMENSIONLESS))
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006): the impulse along the contact normal; MIT 8.01 Fall 1999 (Lewin), Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference".
