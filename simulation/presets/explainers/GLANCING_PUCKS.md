**The question.** A 0.3 kg puck at 5 m/s strikes a 0.1 kg puck at rest off centre. How do they leave, and do they still part at a right angle?

**The calculator's answer.** At contact the line of centres is (0.8, 0.6). The heavy puck's velocity along it is 5 × 0.8 = 4 m/s. Along that line the collision is one-dimensional: the light puck leaves along it at 2m₁/(m₁ + m₂) × 4 = 1.5 × 4 = **6 m/s**, that is (4.8, 3.6) m/s; the heavy puck loses 2m₂/(m₁ + m₂) × 4 = 2 m/s along the line and leaves at (5, 0) − 2 × (0.8, 0.6) = **(3.4, −1.2) m/s**. The angle between the two is about 56°, less than a right angle: the right angle belongs to equal masses. The pucks, radius 0.05 m, touch when the heavy one's centre is at (0.25, 0), at **t = 0.05 s**.

**In the scene.** An air table seen from above, stepped every 10 µs, collisions elastic. The **Heavy puck**, 0.3 kg, at (0, 0) m moving at (5, 0) m/s; the **Light puck**, 0.1 kg, at (0.33, 0.06) m at rest. The scene stops at 0.15 s.

**Look.**

*t = 0.05001.* The collision, one step after the first touch: (3.4007, −1.2002) and (4.7978, 3.6006) m/s after. Momentum (1.5, 0) kg m/s and kinetic energy 3.75 J are **kept** exactly, within ranges of 10⁻¹¹. The velocities differ from the first-touch answer, (3.4, −1.2) and (4.8, 3.6) m/s, by about 0.002 m/s: in the 10 µs step the pucks closed by 0.05 mm, which turned the line of centres by about 0.03°. Tier 4 resolves a contact where the step finds it (S4.2); finding the moment of first touch is Tier 7's.

*t = 0.15.* The heavy puck at (0.590, −0.120) m, the light one at (0.810, 0.420) m.

**What it shows.** Off-centre collisions are one-dimensional along the line of centres and leave the components across it untouched. With unequal masses the parting angle depends on the masses: under 90° when the striker is heavier, over 90° when it is lighter.

**Try.** Swap the masses before running (0.1 kg striking 0.3 kg): the light puck now bounces off to the right at more than 90° from the heavy one's path.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.00001", SECOND))
scene.set_collisions("elastic")
scene.add_body(
    "Heavy puck",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("5", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.3", KILOGRAM),
    radius=decimal("0.05", METRE),
)
scene.add_body(
    "Light puck",
    x=Vector2(decimal("0.33", METRE), decimal("0.06", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("0.1", KILOGRAM),
    radius=decimal("0.05", METRE),
)
scene.stop_at_time(decimal("0.15", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum and its conservation) and Lecture 16 (elastic and inelastic collisions).
