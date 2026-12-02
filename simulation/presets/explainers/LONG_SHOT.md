### The question

A shot at 45° over level ground lands R = v²/g away when the Earth's pull is the same everywhere. Shots to 1, 10 and 100 km: how far can that uniform field be trusted?

### The calculator's answer

For a 45° launch, v = √(Rg): 99.1, 313.4 and 991.0 m/s, in the air for √2 v/g = 14.27, 45.13 and 142.71 s. The true pull points at the Earth's centre, so over a ground distance d its direction turns by d/R⊕, R⊕ = 6371 km; the uniform field misses that by about g d/R⊕: 0.0015, 0.015 and 0.15 m/s², 0.016 %, 0.16 % and 1.6 % of g. Each shot's top, a quarter of its range up, adds the pull's weakening with height, 2g h/R⊕: 0.0008, 0.008 and 0.08 m/s².

### In the scene

Three shots leave the origin at their speeds and 45° with the Earth's surface pull, each carrying its two model errors. Watches mark the landings; the run stops at 150 s. The step is 1 ms.

### Look

At t = 14.27 s, the 1 km shot lands 1000 m out. The 10 km shot is 2.16 km up, the 100 km shot 9 km up.

At t = 45.13 s, the 10 km shot lands 10 km out. The 100 km shot is still climbing, 21.6 km up.

At t = 142.71 s, the 100 km shot lands 100 km out, falling at 991 m/s. It rose to 25 km, above three quarters of the atmosphere.

### What it shows

The model error of the uniform field grows in proportion to the distance: one part in 6000 of g over 1 km, 1.6 % over 100 km. The landings above are the uniform field's by construction, since each speed was chosen from it; the carried error says how far the true Earth's pull would move them, and at 100 km that is no longer small.

### Try

Ask at what range the turning reaches 10 % of g: g d/R⊕ = 0.1 g gives d = 637 km. Launch the 100 km shot at 30° with the speed for 100 km: the turning error over the same ground stays 0.15 m/s².

### Where the model stops

The uniform field (A0.14) and no air: a 991 m/s shell in real air loses most of its range to drag; the planet's own pull, pointing at its centre, is Tier 5's.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
for name, distance in (("1 km", "1000"), ("10 km", "10000"), ("100 km", "100000")):
    span = decimal(distance, METRE) / 4
    scene.carry_model_error(
        f"the uniform field over the {name} shot's top",
        uniform_field_model_error(span, "earth"),
        "first omitted term",
        "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
    )
    scene.carry_model_error(
        f"the field's turning over the {name} shot",
        turning_model_error(decimal(distance, METRE), "earth"),
        "first omitted term",
        "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
    )
for name, distance in (("1 km", "1000"), ("10 km", "10000"), ("100 km", "100000")):
    speed = sqrt(decimal(distance, METRE) * surface_pull("earth"))
    ball = scene.add_object(
        f"Shot to {name}",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(speed, degrees(decimal("45", DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
    )
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("150", SECOND))
```

### Sources

The turning error is g_R d / R and the height error is 2 g_R dh / R, the first omitted terms of the uniform field (`simulation/uniform_field.py`, A0.14 and A0.15). The Earth's radius and pull are the planet record's (A5.27). The ranges, 1 km, 10 km and 100 km, are choices made in the spec (`docs/project/stops/stop01_specs.md`, T1-04) and carry no measurement.
