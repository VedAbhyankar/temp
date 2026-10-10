**The question.** Tier 7 let a 1 kg block slide off a 30° slope at g sin 30° = 4.91 m/s², since its contact could only push along the normal. Give the block and the slope mild steel's coefficients, 0.74 at rest and 0.57 sliding. Does it hold?

**The calculator's answer.** With g = 9.82022 m/s² at the ground, the weight's part along the slope is m g sin 30° = **4.91011 N** and its part into the slope m g cos 30° = 8.50456 N. Static friction can give up to μ_s N = 0.74 × 8.50456 N = **6.29337 N**, more than the block needs, so it stays: the block holds on any slope up to its angle of slip, atan 0.74 = 36.5°.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Slope**, a static box 4 m by 1 m turned 30° about the origin; the **Block**, 1 kg, 0.2 m by 0.1 m, turned 30° with it, its centre 0.55 m out along the slope's normal, at (−0.275, 0.476314) m, its bottom face on the slope's top face. Both surfaces are "mild steel", and the pair's row in the scene's table holds the handbook's 0.74 at rest and 0.57 sliding, each a statement from its source (the FRICTION dataset). The scene stops at 0.2 s.

**Look.**

*t = 0.001.* The block stands at (−0.275 ± 4.4e-7, 0.476314 ± 4.9e-6) m. Its velocity reads (5.6e-8 ± 0.00088, −1.7e-7 ± 0.00051) m/s: the first step has no remembered impulse, and its ten passes from zero leave a remainder the range declares.

*t = 0.1.* It has not moved: (−0.275, 0.476314) m, its velocity (−7e-20, −4e-20) m/s, ±6.3e-15 and ±8.2e-15. Each step starts from the impulses of the step before, and the contact's force acts through the step, so the pull never moves the block first.

*t = 0.2.* The same place, ±5.3e-6 and ±7.7e-6 m: the ranges hold every place the declared errors of the first steps allow.

**What it shows.** Coulomb's law (A8.1): at rest, friction is whatever keeps the surfaces from sliding, here 4.91011 N, up to μ_s times the push. Tier 7's failure is closed: `tests/test_tier7_block_on_a_slope.py` passes, the block within 1e-5 m of its start for a second.

**Try.** Tilt the slope to 36° and to 37°, either side of atan 0.74 = 36.5°: the first holds, the second slides. Set the static coefficient to 0.5, below tan 30° = 0.577, and the block slides.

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
scene.set_surface(slope.id, "mild steel")
scene.set_surface(block.id, "mild steel")
scene.set_friction("mild steel", "mild steel", FRICTION["Mild steel on mild steel, dry, static"], FRICTION["Mild steel on mild steel, dry, sliding"])
scene.stop_at_time(decimal("0.2", SECOND))
```
