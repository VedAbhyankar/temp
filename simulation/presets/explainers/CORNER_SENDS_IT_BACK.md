### The question

A 0.2 kg ball of radius 0.1 m slides at (2, −1) m/s on a plane with no field into a right-angled corner: a floor along x and a wall along y, each meeting it with e = 1. Where does it go after the two walls?

### The calculator's answer

Each wall pushes along its own normal alone (A7.5). The floor's normal is y: it reverses v_y and leaves v_x, so (2, −1) becomes (2, 1). The wall's normal is x: it reverses v_x and leaves v_y, so (2, 1) becomes (−2, 1). The two together reverse the whole velocity, whatever its direction, as long as it meets both. The ball's centre reaches the floor, y = 0.1 m, at t = 0.9 s and x = 0.8 m, with an impulse 2 m |v_y| = 0.4 N s; it reaches the wall, x = 0.9 m, at t = 0.95 s and y = 0.15 m, with 2 m |v_x| = 0.8 N s. Its speed, √5 = 2.23607 m/s, and its 0.5 J are kept at each. The path in runs along x + 2y = 1 and the path out along x + 2y = 1.2: parallel, 0.2 / √5 = 0.0894 m apart, 9 cm.

### In the scene

A flat scene with no field, stepped every 0.1 ms. The Bottom wall is a static box 3.5 m by 0.5 m with its top at y = 0; the Right wall a static box 0.5 m by 2.5 m with its face at x = 1 m. The Ball starts at (−1, 1) m moving at (2, −1) m/s. The scene's bodies meet by contact with e = 1. The scene stops at 1.6 s.

### Look

At t = 0.9001 s, the floor's contact, in the Contacts panel, found 0.1 mm deep at the step's end: j reads 0.4 N s, and the velocity turns from (2, −1) to (2, 1) m/s. The kinetic energy reads 0.5 J before and after.

At t = 0.9501 s, the wall's contact: j reads 0.8 N s, and the velocity turns to (−2, 1) m/s, the start's reversed. The system's momentum, (0.4, −0.2) kg m/s at the start, now reads (−0.4, 0.2) kg m/s: the two walls, outside the system, have given it −2 m v.

At t = 1.6 s, the ball is at (−0.3996 ± 0.0004, 0.7998 ± 0.0002) m. The calculator puts it at (−0.4, 0.8) m, on the line x + 2y = 1.2, held by the ranges. Its path out runs beside its path in, 9 cm from it.

### What it shows

A corner of two perpendicular walls sends anything back the way it came, offset by a distance that depends on where it struck. In three dimensions three mutually perpendicular faces do the same for any direction: the corner cube. The Apollo 11 crew left an array of 100 fused-silica corner cubes, each 3.8 cm across, on the Moon in 1969; laser pulses sent from the Earth return along their own path, and their round-trip time gives the distance to the Moon, measured to tens of centimetres in the first years and to millimetres today (Bender et al., Science 182, 229, 1973; Murphy, Rep. Prog. Phys. 76, 076901, 2013).

### Try

Set the restitution to 0.5: the floor halves v_y and the wall halves v_x, so the ball leaves at (−1, 0.5) m/s, still opposite to the start, at half the speed. Aim it to strike the wall first: the order of the two reversals does not matter.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("contact")
scene.set_restitution(decimal("1", DIMENSIONLESS))
scene.add_static_body(
    "Bottom wall",
    x=Vector2(decimal("-0.5", METRE), decimal("-0.25", METRE)),
    shape=shapes.Box(decimal("3.5", METRE), decimal("0.5", METRE)),
)
scene.add_static_body(
    "Right wall",
    x=Vector2(decimal("1.25", METRE), decimal("0.75", METRE)),
    shape=shapes.Box(decimal("0.5", METRE), decimal("2.5", METRE)),
)
scene.add_rigid_body(
    "Ball",
    x=Vector2(decimal("-1", METRE), decimal("1", METRE)),
    v=Vector2(decimal("2", METRE_PER_SECOND), decimal("-1", METRE_PER_SECOND)),
    mass=decimal("0.2", KILOGRAM),
    shape=shapes.Disc(decimal("0.1", METRE)),
)
scene.stop_at_time(decimal("1.6", SECOND))
```

### Sources

Erin Catto, "Fast and Simple Physics using Sequential Impulses" (GDC 2006): the impulse along the contact normal; MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic collisions); P. L. Bender et al., "The Lunar Laser Ranging Experiment", Science 182, 229 (1973); T. W. Murphy, "Lunar laser ranging: the millimeter challenge", Rep. Prog. Phys. 76, 076901 (2013).
