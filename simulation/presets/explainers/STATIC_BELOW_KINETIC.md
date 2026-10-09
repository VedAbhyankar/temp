### The question

In our universe μ_k ≤ μ_s: a surface grips a resting block at least as hard as a sliding one. Bend A8.3 so that μ_s = 0.7 and μ_k = 0.9, and put a block on a 40° slope. Does it slide?

### The calculator's answer

At rest the block needs m g sin 40° = 6.31232 N along the slope, and static friction can give at most 0.7 × m g cos 40° = 0.7 × 7.52273 N = 5.26591 N: rest cannot hold it. Sliding, friction would be 0.9 × 7.52273 N = 6.77046 N up the slope, more than the 6.31232 N pulling it down: a = g sin 40° − 0.9 g cos 40° = −0.458 m/s², a block that stops the instant it starts. Coulomb's law with these numbers gives the block no motion it can keep: it can neither rest nor slide.

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0, with scene.bend("A8.3", "static below kinetic"). The Slope, a static box 4 m by 1 m turned 40°; the Block, 1 kg, 0.2 m by 0.1 m, at rest on it. Both surfaces "inverted", μ_s = 0.7 and μ_k = 0.9, chosen. The scene stops at 0.2 s.

### Look

At t = 0.001 s, each step both points start sticking, reach the static ceiling with the block still moving, and break loose (A8.2); sliding friction then stops the block within the step. The Constraints page lists both points "slides".

At t = 0.1 s, the block stands at (−0.353533 ± 2.1e-9, 0.421324 ± 4.9e-6) m, its velocity (5.4e-9 ± 5.4e-9, −9.8e-9 ± 9.8e-9) m/s. Its friction reads 4.40469 N and 1.90763 N at its two corners, 6.31232 N together, the pull down the slope; the corners' static ceilings sum to 5.26591 N. The friction holding the block lies above the most rest can give.

### What it shows

With μ_k above μ_s the law contradicts itself: a block that cannot rest cannot slide either. The engine answers with the sliding friction stopping it each step, a block held by a force its rest could not give. In our universe the order μ_k ≤ μ_s makes the slope's two regimes meet: below atan μ_s the block rests, above it slides at a ≥ g (sin θ − μ_s cos θ) ≥ 0, and no angle is left without an answer.

### Try

Set the slope to 30° (tan 30° = 0.577 < 0.7): the block rests, as in our universe. Set it to 45° (tan 45° = 1 > 0.9): it slides at g (sin 45° − 0.9 cos 45°) = 0.694 m/s².

### Build it yourself

```python
scene.bend("A8.3", "static below kinetic")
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
scene.set_surface(slope.id, "inverted")
scene.set_surface(block.id, "inverted")
scene.set_friction("inverted", "inverted", decimal("0.7", DIMENSIONLESS), decimal("0.9", DIMENSIONLESS))
scene.stop_at_time(decimal("0.2", SECOND))
```
