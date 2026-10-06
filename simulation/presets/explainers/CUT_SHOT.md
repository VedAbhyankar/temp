**The question.** The spec's scenario in a plane: a cue ball at 2 m/s strikes an identical ball off centre. In which directions do they leave?

**The calculator's answer.** At contact the centres are 0.057 m apart along the line of centres, here the direction (0.8, 0.6). The collision acts only along that line (A4.5): the object ball takes the cue ball's velocity component along it, 2 × 0.8 = **1.6 m/s**, and leaves at (1.28, 0.96) m/s, 36.87° to the left. The cue ball keeps the component across it and leaves at (0.72, −0.96) m/s, **1.2 m/s** at 53.13° to the right. The two directions are **at right angles**: their dot product is 0.72 × 1.28 − 0.96 × 0.96 = 0. Momentum (0.34, 0) kg m/s and kinetic energy 0.34 J are kept. The object ball sits at (0.1456, 0.0342) m, so the cue ball touches it when its centre is at (0.1, 0), at **t = 0.05 s**.

**In the scene.** A table seen from above, stepped every 10 µs, collisions elastic. The **Cue ball** at (0, 0) m moving at (2, 0) m/s; the **Object ball** at (0.1456, 0.0342) m at rest; both 0.17 kg, radius 0.0285 m. The scene stops at 0.15 s.

**Look.**

*t = 0.05.* The collision: (2, 0) and (0, 0) m/s before; (0.72, −0.96) and (1.28, 0.96) m/s after. Momentum and kinetic energy **kept**.

*t = 0.15.* The cue ball at (0.172, −0.096) m and the object ball at (0.2736, 0.1302) m: their paths since the collision make a right angle at the point of contact.

**What it shows.** Equal masses meeting off centre, one at rest, always leave at right angles: kinetic energy kept means v² = v₁'² + v₂'², momentum kept means v = v₁' + v₂', and together they force v₁' · v₂' = 0. The cut angle sets how the 2 m/s is shared.

**Try.** Move the object ball to (0.157, 0) m before running: a straight hit, and the stop shot again.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00001", SECOND))
scene.set_collisions("elastic")
scene.add_body(
    "Cue ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("2", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.add_body(
    "Object ball",
    x=Vector2(decimal("0.1456", METRE), decimal("0.0342", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
    radius=decimal("0.0285", METRE),
)
scene.stop_at_time(decimal("0.15", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
