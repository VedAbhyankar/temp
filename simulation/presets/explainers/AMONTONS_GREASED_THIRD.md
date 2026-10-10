**The question.** In 1699 Guillaume Amontons pulled greased blocks of iron, copper, lead and wood with springs and found that all four rubbed with about a third of their load, whatever their area. Put Amontons's third on a 30° slope. Does the block hold?

**The calculator's answer.** tan 30° = 0.577 exceeds 1/3, so no. Sliding, friction is N / 3 = 8.50456 N / 3 = 2.83485 N, and a = g (sin 30° − cos 30° / 3) = **2.07526 m/s²**: 0.415052 m/s after 0.2 s. The angle of slip of a greased third is atan(1/3) = 18.4°.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Slope**, a static box 4 m by 1 m turned 30° about the origin; the **Block**, 1 kg, 0.2 m by 0.1 m, turned 30° with it, its centre 0.55 m out along the slope's normal, at (−0.275, 0.476314) m, its bottom face on the slope's top face. Both surfaces are "greased iron", and the pair's row in the scene's table holds Amontons's one third for both coefficients, his figure of 1699 for greased metals and wood. The scene stops at 0.2 s.

**Look.**

*t = 0.001.* The block moves at (−0.00179722, −0.00103763) m/s, 0.00207526 m/s down the slope. Its two corners carry unequal pushes, 0.00496 and 0.00354 N s: friction acts at the slope's face, below the block's centre, and tips its weight toward the leading corner.

*t = 0.2.* (−0.359445, −0.207526) m/s, ±9e-9 and ±5.2e-9: 0.415052 m/s along the slope, the calculator's answer to six digits.

**What it shows.** Amontons's laws, in a run: friction proportional to the load (the push N), its coefficient one number for many metals and woods when greased. His third is a greased figure: dry steel's 0.74 holds the same block (BLOCK_HOLDS_ON_A_SLOPE).

**Try.** Tilt the slope to 18° and to 19°, either side of atan(1/3) = 18.4°. Make the block 0.4 m long: the acceleration stays 2.07526 m/s², since the area drops out of the law.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("30", DIMENSIONLESS))
across = Vector2(-angles.sin(tilt), angles.cos(tilt))  # the slope's outward normal
slope = scene.add_static_body(
    "Slope",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
    orientation=tilt,
)
block = scene.add_rigid_body(
    "Block",
    x=decimal("0.55", METRE) * across,
    v=STILL,
    mass=decimal("1", KILOGRAM),
    shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
    orientation=tilt,
)
scene.set_surface(slope.id, "greased iron")
scene.set_surface(block.id, "greased iron")
scene.set_friction("greased iron", "greased iron", FRICTION["Amontons 1699, greased metals and wood, friction over load"], FRICTION["Amontons 1699, greased metals and wood, friction over load"])
scene.stop_at_time(decimal("0.2", SECOND))
```
