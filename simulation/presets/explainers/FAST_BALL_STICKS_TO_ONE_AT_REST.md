### The question

A 1 kg ball at 0.6 c hits a 1 kg ball at rest and sticks. Newton's momentum m v reads 0.6 kg c before; what moves after, and which momentum is kept?

### The calculator's answer

Before: E/c = (1.25 + 1) kg c = 2.25 kg c and p = 0.75 kg c. The composite's rest mass is √(2.25² − 0.75²) kg = 2.12132 kg, and its velocity v = p c²/E = c/3. Its γ is 1.06066, and γ M v = 0.75 kg c: kept. Newton's M v after reads 2.12132 × c/3 = 0.707 kg c against 0.6 kg c before.

### In the scene

A relativistic scene in a plane, stepped every 0.1 ns, whose bodies stick when they meet. The moving ball starts at x = −1 m at 0.6 c, the other at rest at the origin, each of radius 0.1 m. The scene stops at 10 ns.

### Look

At t = 10 ns s, both balls move at 9.99308 × 10⁷ m/s, c/3, each of rest mass 1.06066 kg. The system's momentum is 2.24844 × 10⁸ kg m/s, 0.75 kg c, now and at the start; its energy 2.0222 × 10¹⁷ J, 2.25 c² J, now and at the start. The system's rest mass reads 2.12132 kg.

### What it shows

γ m v is the momentum that collisions keep in every frame; m v is its slow limit, which misses here by 5.7%.

### Try

Read the scene from a frame moving at c/3 (View, "Seen from a frame moving at"): the composite is at rest and the balls met at ±0.33 c. Load [Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-10", SECOND))
scene.set_relativity(True)
scene.set_collisions("stick")
one, radius = decimal("1", KILOGRAM), decimal("0.1", METRE)
scene.add_body("Moving", Vector2(decimal("-1", METRE), ZERO), speed("0.6"), one, radius=radius)
scene.add_body("Resting", Vector2(ZERO, ZERO), STILL, one, radius=radius)
scene.stop_at_time(decimal("10e-9", SECOND))
```

### Sources

G. N. Lewis and R. C. Tolman, "The principle of relativity, and non-Newtonian mechanics", Phil. Mag. 18, 510 (1909); MIT 8.20, relativistic momentum.
