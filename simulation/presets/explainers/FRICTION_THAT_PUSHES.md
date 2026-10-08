### The question

In our universe sliding friction acts against the sliding, so a shoved block slows and stops. A universe whose rule of friction is bent lets a kinetic coefficient fall below zero (A0.43 bends A8.3). What does a shoved block do there?

### The calculator's answer

Sliding, the block feels μ_k N along the floor, and with μ_k = −0.2 the force points along its motion: a = 0.2 g = 1.96404 m/s², with g = 9.82022 m/s². From 1 m/s it reaches 1 + 1.96404 × 1 = 2.96404 m/s after a second. Its kinetic energy grows from 0.5 J to ½ × 2.96404² = 4.39277 J: friction does +3.89277 J of work, and the heat it leaves, the work with its sign turned, is −3.89277 J. The static coefficient, 0.3, is at least zero, as A8.3 still asks of every rule: a ceiling below zero would hold nothing.

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0, the universe bent with scene.bend("A8.3", "friction that pushes"). The Floor, a static box 8 m by 1 m whose top face is the line y = 0; the Block, 1 kg, 0.2 m by 0.1 m, resting on it at x = −3 m and shoved at 1 m/s along +x. Both surfaces are "pushing": μ_s = 0.3, μ_k = −0.2, chosen numbers, since no surface of ours does this. The scene stops at 1 s.

### Look

At t = 0.001 s, the block moves at (1.00196 ± 0.002, 0 ± 0.0098) m/s: a step at 1.96 m/s² along its motion.

At t = 0.5 s, (1.98202 ± 0.0039, 0) m/s, the law's 1 + 1.96404 × 0.5 = 1.98202 m/s.

At t = 1 s, at (−1.01896 ± 0.0088, 0.05) m, moving at (2.96405 ± 0.0039, 0) m/s. The constraint ledger books −3.89278 ± 0.0039 J of heat: the block's kinetic energy came from the floor's friction, from nowhere. The Laws table reads energy "changes" from 0.003 s. The two corners carry 1.08 N and 0.884 N of the 1.964 N push: the push along the floor tips the block forward, and the front corner presses harder.

### What it shows

A sliding force that pushes is a perpetual motion machine on a flat floor: any shove grows without end, and the floor pays. Coulomb's sign, friction against the sliding, makes friction a one-way door: at a rubbing contact motion turns into heat, as the second law of thermodynamics asks.

### Try

Set the shove to 0: the block stays, since a point at rest sticks (μ_s = 0.3 ≥ 0) and nothing starts it. Put it on a 10° slope: it creeps off at g (sin 10° + 0.2 cos 10°) = 3.639 m/s² once it moves.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
scene.bend("A8.3", "friction that pushes")
floor = scene.add_static_body(
    "Floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("8", METRE), decimal("1", METRE)),
)
block = scene.add_rigid_body(
    "Block",
    x=Vector2(decimal("-3", METRE), decimal("0.05", METRE)),
    v=Vector2(decimal("1", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
    shape=shapes.Box(decimal("0.2", METRE), decimal("0.1", METRE)),
)
scene.set_surface(floor.id, "pushing")
scene.set_surface(block.id, "pushing")
scene.set_friction(
    "pushing", "pushing", decimal("0.3", DIMENSIONLESS), decimal("-0.2", DIMENSIONLESS)
)
scene.stop_at_time(decimal("1", SECOND))
```
