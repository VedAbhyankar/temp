**The question.** Suppose surfaces gripped twice as hard as they pressed: μ_s = 2. Coulomb's law allows it (A8.3 asks only 0 ≤ μ_k ≤ μ_s). What would such a world look like on a 60° slope?

**The calculator's answer.** The block needs m g sin 60° = **8.50456 N** along the slope and presses with m g cos 60° = 4.91011 N, so static friction can give 2 × 4.91011 N = **9.82022 N**. It holds. The angle of slip is atan 2 = 63.4°.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Slope**, a static box 4 m by 1 m turned 60° about the origin; the **Block**, 1 kg, 0.2 m by 0.1 m, turned 60° with it, its centre 0.55 m out along the slope's normal, at (−0.476314, 0.275) m, its bottom face on the slope's top face. Both surfaces are "sticky", and the pair's row in the scene's table holds chosen coefficients, 2 at rest and 1.5 sliding, no surface of the Earth's. The scene stops at 0.2 s.

**Look.**

*t = 0.001.* The block stands at (−0.476314, 0.275) m.

*t = 0.2.* The same place, its velocity (−1e-20, −1.8e-20) m/s, ±3.9e-15 and ±3.7e-15.

**What it shows.** In this world a block holds on a 60° roof, where the handbook's steel lets it go at 36.5° and Amontons's greased third at 18.4°. The angle of slip is the coefficient's arctangent, so the steepness a world's surfaces can hold is a measure of its friction.

**Try.** Tilt to 63° and to 64°, either side of atan 2. Set μ_s = 0.4 and μ_k = 0.5: the scene refuses, since a sliding point would stop where it could not start (A8.3).

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("60", DIMENSIONLESS))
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
scene.set_surface(slope.id, "sticky")
scene.set_surface(block.id, "sticky")
scene.set_friction("sticky", "sticky", decimal("2", DIMENSIONLESS), decimal("1.5", DIMENSIONLESS))
scene.stop_at_time(decimal("0.2", SECOND))
```
