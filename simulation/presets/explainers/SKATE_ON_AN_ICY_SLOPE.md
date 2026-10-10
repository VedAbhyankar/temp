**The question.** A skate's steel blade on ice slides with a coefficient of 0.0046, measured during speed skating. On a 30° icy slope, how much does that friction take from the frictionless 4.91 m/s²?

**The calculator's answer.** Friction takes μ g cos 30° = 0.0046 × 8.50456 m/s² = 0.0391 m/s², leaving a = **4.87099 m/s²**: 0.974198 m/s after 0.2 s, against 0.982022 m/s without friction.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Slope**, a static box 4 m by 1 m turned 30° about the origin; the **Block**, 1 kg, 0.2 m by 0.1 m, turned 30° with it, its centre 0.55 m out along the slope's normal, at (−0.275, 0.476314) m, its bottom face on the slope's top face. Both surfaces are "ice and steel", and the pair's row in the scene's table holds 0.0046, the mean coefficient de Koning, de Groot and van Ingen Schenau measured with instrumented speed skates on the straights (1992). The scene stops at 0.2 s.

**Look.**

*t = 0.001.* The block moves at (−0.0042184, −0.00243549) m/s, 0.00487099 m/s down the slope.

*t = 0.2.* (−0.84368 ± 7.4e-5, −0.487099 ± 4.3e-5) m/s: 0.974197 m/s, the calculator's 0.974198 m/s within the range.

**What it shows.** The frictionless surface is the limit μ → 0 of Coulomb's: ice comes within 0.8% of it. Each point's friction is at most μ_s times its push, so a scene departs from its frictionless twin by at most that much a step.

**Try.** Use the curves' 0.0059 from the same dataset: a = g (sin 30° − 0.0059 cos 30°) = 4.85993 m/s². Set the coefficients to 0 and compare with BLOCK_ON_A_FRICTIONLESS_SLOPE.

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
scene.set_surface(slope.id, "ice and steel")
scene.set_surface(block.id, "ice and steel")
scene.set_friction("ice and steel", "ice and steel", FRICTION["Speed skate on ice, straights"], FRICTION["Speed skate on ice, straights"])
scene.stop_at_time(decimal("0.2", SECOND))
```
