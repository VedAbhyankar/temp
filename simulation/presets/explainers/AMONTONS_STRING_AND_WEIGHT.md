### The question

In December 1699 Guillaume Amontons read to the Académie Royale des Sciences that the force that just starts a greased block is about a third of its load, whatever the area of contact. He loaded his blocks and measured the pull with springs. The scene sets his law in the later classroom form, a block on a table pulled by a string over a wheel to a hanging weight. What weight starts a 1 kg block on greased iron?

### The calculator's answer

With the block's load m g and friction μ m g, the block starts when the hanger's pull equals the friction: W_th = μ m = (1/3) × 1 kg = 0.33333 kg. Above it, the block slides with a = g (W − μ m) / (m + W): at W = 0.34 kg, a = 9.82022 × (0.34 − 1/3) / 1.34 = 0.048857 m/s². The wheel is ideal here, so it adds no inertia.

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0. The Table is a static box 2 m by 1 m, its top at y = 0, its edge at x = 0. The Block is 1 kg, 0.2 m by 0.1 m, its centre at (−0.3, 0.05) m, its right face at x = −0.2 m. The String runs horizontally at y = 0.05 m from the block's right face to the wheel's leftmost point, the wheel being a 5 cm radius at (0.05, 0.05) m, and down from its rightmost point to the Hanger, a 2 cm disc of W kg at (0.1, −0.45) m, beside the table's edge. Both surfaces are "greased iron", and the pair's row holds Amontons's one third for both coefficients, the dataset's figure of 1699 for greased metals and wood. The scene stops at 1 s.

The string's first leg leaves the block horizontally, and the model takes its direction along the leg: the model's legs run from the wheel's tangent points, and its arc is absorbed in the length. The leg's direction is exact for the model; the string's touching point on a real wheel differs from the leftmost point by a constant length, which the model absorbs.

### Look

At t = 1 s, with W = 0.34 kg, the block moves at 0.0488576 ± 0.000021 m/s toward the wheel, the Hanger falls at the same speed; at 0.5 s the block's speed is 0.0244288 m/s and its slide 0.0061 m. The calculator's a = 0.048857 m/s² gives 0.0488571 m/s after 1 s, the run's figure to its printed digits.

At t = 0.5 s, with W = 0.332 kg, the block holds: its speed stays below 10⁻³ m/s over 0.5 s. At t = 0.5 s, with W = 0.335 kg, a = 0.012259 m/s², and after 0.5 s the block moves at 0.0061303 m/s against the calculator's 0.0061300 m/s.

### What it shows

Amontons's third in a run, and its independence of the contact's area: the threshold is the same for a block 0.2 m wide and for one 0.05 m wide, the two areas being 0.02 m² and 0.005 m², four times apart. The engine takes friction as μ times the normal force, so the independence is written into the friction law; the run shows the law's bookkeeping, and what Amontons measured is that the law holds for real surfaces, which the engine does not test.

### Try

Set the hanger's weight to 0.3333 kg, a hair under the threshold: the block holds. Put the block's width at 0.05 m: the threshold does not move.

### Build it yourself

`amontons_string_and_weight(scene, width, weight, stop)` in simulation/presets/tier8_history.py: the table, the block, the hanger, `scene.add_pulley(...)` with the wheel at (0.05, 0.05) m, the surfaces and the friction row.

```python
width = decimal("0.2", METRE)
weight = decimal("0.34", KILOGRAM)
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
third = FRICTION["Amontons 1699, greased metals and wood, friction over load"]
table = scene.add_static_body(
    "Table",
    x=Vector2(decimal("-1", METRE), decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("2", METRE), decimal("1", METRE)),
)
block = scene.add_rigid_body(
    "Block",
    x=Vector2(decimal("-0.2", METRE) - width / 2, decimal("0.05", METRE)),
    v=STILL,
    mass=decimal("1", KILOGRAM),
    shape=shapes.Box(width, decimal("0.1", METRE)),
)
hanger = scene.add_rigid_body(
    "Hanger",
    x=Vector2(decimal("0.1", METRE), decimal("-0.45", METRE)),
    v=STILL,
    mass=weight,
    shape=shapes.Disc(AMONTONS_WEIGHT_RIM),
)
scene.add_pulley(
    "String",
    block.id,
    Vector2(decimal("-0.2", METRE), decimal("0.05", METRE)),
    hanger.id,
    Vector2(decimal("0.1", METRE), decimal("-0.45", METRE)),
    Vector2(decimal("0.05", METRE), decimal("0.05", METRE)),
    AMONTONS_WHEEL_RADIUS,
)
scene.set_surface(table.id, "greased iron")
scene.set_surface(block.id, "greased iron")
scene.set_friction("greased iron", "greased iron", third, third)
scene.set_position_correction("projection")
scene.stop_at_time(decimal("1", SECOND))
```
