### The question

Four pucks of different masses slide on an air table and collide with one another. Does anything stay the same through all the collisions?

### The calculator's answer

With no force from outside, the total momentum never changes. At the start it is 0.2 × (1, 0.5) + 0.1 × (−1, 0.5) + 0.1 × (1, 1) + 0.3 × (0, 0) = (0.2, 0.25) kg m/s. In elastic collisions the total kinetic energy is kept too: ½ × 0.2 × 1.25 + ½ × 0.1 × 1.25 + ½ × 0.1 × 2 = 0.2875 J. Which pucks meet, and when, has no simple closed form; the scene finds each meeting as it steps.

### In the scene

An air table seen from above, stepped every 0.1 ms, collisions elastic. Puck A, 0.2 kg, at (0.5, 0.1) m moving at (1, 0.5) m/s; Puck B, 0.1 kg, at (1, −0.2) m at (−1, 0.5) m/s; Puck C, 0.1 kg, at (0.6, −0.2) m at (1, 1) m/s; Puck D, 0.3 kg, at (1.1, 0.2) m at rest. All have radius 0.05 m. The scene stops at 2 s.

### Look

At t = 0.1765 s, B and C collide. At t = 0.3218 s, A and C collide. At t = 0.3986 s, C strikes D, which starts to move at (0.610, −0.192) m/s. At t = 0.4846 s, A and C collide again. Each row in the Collisions tab keeps its pair's momentum and kinetic energy.

At t = 2 s, the system's momentum reads (0.2, 0.25) kg m/s, kept, its range about 10⁻¹⁰ kg m/s after four collisions.

### What it shows

Conservation of momentum is a statement about the whole isolated system, whatever happens inside it: every collision moves momentum between two pucks and none is lost or made. Puck C, struck three times, ends far from where a single puck would have gone.

### Try

Choose "Collide and stick" before running: the pucks clump, the kinetic energy falls at each collision, and the total momentum is still (0.2, 0.25) kg m/s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_collisions("elastic")
for name, mass, x, y, vx, vy in (
    ("Puck A", "0.2", "0.5", "0.1", "1", "0.5"),
    ("Puck B", "0.1", "1", "-0.2", "-1", "0.5"),
    ("Puck C", "0.1", "0.6", "-0.2", "1", "1"),
    ("Puck D", "0.3", "1.1", "0.2", "0", "0"),
):
    scene.add_body(
        name,
        x=Vector2(decimal(x, METRE), decimal(y, METRE)),
        v=Vector2(decimal(vx, METRE_PER_SECOND), decimal(vy, METRE_PER_SECOND)),
        mass=decimal(mass, KILOGRAM),
        radius=decimal("0.05", METRE),
    )
scene.stop_at_time(decimal("2", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
