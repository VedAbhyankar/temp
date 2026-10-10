**The question.** A thrown ball strikes a floating ball of the same mass off centre, in three dimensions. How do they leave?

**The calculator's answer.** The thrown ball, 0.5 kg at (4.5, 0, 0) m/s, touches the floating ball when its centre is at (0.135, 0, 0) m, at **t = 0.03 s**: the centres are then 0.12 m apart along the direction (2/3, 1/3, 2/3). The velocity's component along that line is 4.5 × 2/3 = 3 m/s, and the floating ball takes it all: **(2, 1, 2) m/s**, 3 m/s along the line of centres. The thrown ball keeps the rest: **(2.5, −1, −2) m/s**. The two are at right angles: 2 × 2.5 − 1 × 1 − 2 × 2 = 0. Momentum (2.25, 0, 0) kg m/s and kinetic energy 5.0625 J are kept.

**In the scene.** A solid scene, three axes, stepped every 10 µs, collisions elastic. The **Thrown ball** at (0, 0, 0) m moving at (4.5, 0, 0) m/s; the **Floating ball** at (0.215, 0.04, 0.08) m at rest; both 0.5 kg with radius 0.06 m. The scene stops at 0.15 s. Turn the view to see the two paths leave in different planes.

**Look.**

*t = 0.03.* The collision: (4.5, 0, 0) and (0, 0, 0) m/s before, (2.5, −1, −2) and (2, 1, 2) m/s after; momentum and kinetic energy **kept**.

*t = 0.15.* The thrown ball at (0.435, −0.12, −0.24) m and the floating ball at (0.455, 0.16, 0.32) m.

**What it shows.** Nothing in the collision is special to a plane: the line of centres can point anywhere, and the same rule, the exchange of the velocity components along it, works in three axes. Equal masses still part at right angles.

**Try.** Move the floating ball to (0.215, 0, 0.08) m before running: the line of centres lies in the x–z plane, and neither ball moves along y.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.00001", SECOND))
scene.set_collisions("elastic")
scene.add_body(
    "Thrown ball",
    x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
    v=Vector3(decimal("4.5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.5", KILOGRAM),
    radius=decimal("0.06", METRE),
)
scene.add_body(
    "Floating ball",
    x=Vector3(decimal("0.215", METRE), decimal("0.04", METRE), decimal("0.08", METRE)),
    v=Vector3(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.5", KILOGRAM),
    radius=decimal("0.06", METRE),
)
scene.stop_at_time(decimal("0.15", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
