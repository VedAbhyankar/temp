**The question.** The same steel block on a steel slope tilted 40°, beyond the angle of slip, atan 0.74 = 36.5°. How fast does it slide?

**The calculator's answer.** The block needs m g sin 40° = 6.31232 N of friction to stay, and the contact can give at most 0.74 × m g cos 40° = 0.74 × 7.52273 N = 5.56682 N. It slides, and sliding friction is μ_k N = 0.57 × 7.52273 N = 4.28796 N, so a = g (sin 40° − 0.57 cos 40°) = **2.02437 m/s²**: 0.404874 m/s after 0.2 s. Friction turns 4.28796 J into heat for each metre slid.

**In the scene.** A flat scene on the Earth, stepped every 1 ms, e = 0. The **Slope**, a static box 4 m by 1 m turned 40° about the origin; the **Block**, 1 kg, 0.2 m by 0.1 m, turned 40° with it, its centre 0.55 m out along the slope's normal, at (−0.353533, 0.421324) m, its bottom face on the slope's top face. Both surfaces are "mild steel", and the pair's row in the scene's table holds the handbook's 0.74 at rest and 0.57 sliding. The scene stops at 0.2 s.

**Look.**

*t = 0.001.* The block moves at (−0.00155075, −0.00130123) m/s, 0.00202437 m/s down the slope: a dt. The step began with the point sticking; its friction reached its ceiling, 0.74 times the push, with the point still moving, so the point slid from the step's start, at μ_k (A8.2).

*t = 0.1.* (−0.155075, −0.130124) m/s, 0.202437 m/s along the slope.

*t = 0.2.* (−0.31015 ± 0.0058, −0.260247 ± 0.0049) m/s: 0.404872 m/s along the slope, the law's 0.404874 m/s within the range. The Laws table reads energy "changes" from 0.008 s: friction's work leaves as heat (A8.17).

**What it shows.** Coulomb's two coefficients at work: μ_s decides whether the block moves, μ_k how fast it then goes. The slope's angle crosses atan μ_s and the block's fate changes from rest to 2.02 m/s².

**Try.** Set both coefficients to 0.57: the block still slides (tan 40° = 0.839), at the same 2.02437 m/s². Set both to 0.74: it slides at g (sin 40° − 0.74 cos 40°) = 0.744 m/s².

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("40", DIMENSIONLESS))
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
