### The question

Two rods of 1 kg, 1 m long and 5 cm thick, lie at rest on a plane with no field. A puck of 1 kg at 1 m/s strikes the first at its centre and an equal puck strikes the second 0.45 m from its centre, each with e = 1. How does each rod move, and what is left to each puck?

### The calculator's answer

A frictionless push acts along the normal, here x, at the contact point (A7.5). A blow at the centre has no lever: the rod takes it as a point mass would, and with equal masses at e = 1 the puck stops and the rod slides off at 1 m/s. Off centre the blow also turns the rod. The rod's moment of inertia is I = m (w² + L²) / 12 = (0.0025 + 1) / 12 = 0.0835417 kg m². The contact point on the rod moves at v + ω d, so the closing speed falls off faster than at the centre, and the impulse is

j = (1 + e) u / (1/m_puck + 1/m_rod + d²/I) = 2 / (1 + 1 + 0.2025 / 0.0835417) = 0.452086 N s.

The rod slides at j / m = 0.452086 m/s and turns at j d / I = 2.43517 rad/s, clockwise; the puck goes on at 1 − 0.452086 = 0.547914 m/s. The kinetic energy is shared three ways, ½ (0.547914)² + ½ (0.452086)² + ½ I ω² = 0.150105 + 0.102191 + 0.247704 = 0.5 J, all of the puck's 0.5 J. Each puck's front is 0.3 m from its rod's face, so each blow falls at 0.3 s.

### In the scene

A flat scene with no field, stepped every 0.1 ms. The Rod struck at its centre lies upright with its centre at (0, 1) m, the Rod struck off centre at (0, −1) m, each a box 0.05 m by 1 m. The Puck at the centre starts at (−0.375, 1) m, the Puck off centre at (−0.375, −0.55) m, 0.45 m above its rod's centre; each is a disc of radius 5 cm moving at 1 m/s along x. The bodies meet by contact with e = 1. The scene stops at 1 s.

### Look

At t = 0.3001 s, both blows, in the Contacts panel, found 0.1 mm deep at the step's end. At the centre j reads 1 N s; the puck reads (0 ± 6e-8, 0) m/s and the rod (1 ± 6e-8, 0) m/s, its ω 0 ± 0.0012 rad/s. Off centre j reads 0.452086 N s; the rod moves at (0.452086 ± 0.00011, 0) m/s and turns at −2.43517 ± 0.0011 rad/s, and the puck goes on at 0.547914 ± 0.00011 m/s. Each contact keeps the pair's momentum, its angular momentum about the origin, 0.55 kg m²/s for the off-centre pair, and its energy, 0.5 J: the three kept, as two free bodies meeting must keep them.

At t = 0.3002 s, the off-centre pair is logged again, the two outlines touching to within the ranges, with j = 0: the struck end of the rod moves away at 0.452086 + 2.43517 × 0.45 = 1.548 m/s, faster than the puck, and a contact only pushes bodies that close (A7.6).

At t = 1 s, the off-centre rod's centre is at (0.316415 ± 0.00012, −1) m, 0.452086 × 0.6999 m on from where it was struck, and it has turned 1.704 rad, 97.7°, to lie nearly along x. Its puck, at 0.308585 m, has drawn level with the rod's centre but sits 0.45 m above the rod's line, clear of it.

### What it shows

The same blow, moved off the centre, gives the rod less speed and some spin, and leaves the puck more: the lever d makes the struck point yield, and the rod's own inertia I sets how much. The energy is kept at e = 1 in both, shared between sliding and turning off centre. The centre of mass still moves as if the whole impulse had acted there: Newton's second law for the system holds wherever the blow lands.

### Try

Move the off-centre puck to y = −0.6, 0.4 m from the rod's centre: d²/I falls to 1.91521, j rises to 0.510828 N s, the rod slides at 0.510828 m/s and turns at 2.44586 rad/s. Set the restitution to 0: j halves to 0.226043 N s, the rod slides at 0.226043 m/s and turns at 1.21759 rad/s, and the struck point leaves with the puck, both at 0.773957 m/s. Move the off-centre puck to y = −1: it strikes the centre, and the two rods move alike.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
for name, y in (("Rod struck at its centre", "1"), ("Rod struck off centre", "-1")):
    scene.add_rigid_body(
        name,
        x=Vector2(0.0 * METRE, decimal(y, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Box(decimal("0.05", METRE), decimal("1", METRE)),
    )
for name, y in (("Puck at the centre", "1"), ("Puck off centre", "-0.55")):
    scene.add_rigid_body(
        name,
        x=Vector2(decimal("-0.375", METRE), decimal(y, METRE)),
        v=Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.Disc(decimal("0.05", METRE)),
    )
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic collisions) and Lecture 20 (angular momentum); Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006), the impulse at a contact point with its effective mass.
