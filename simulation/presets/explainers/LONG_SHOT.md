### The question

A shot fired at 45 degrees over level ground lands R = v^2 / g away in the uniform field, where the Earth's pull is the same everywhere. How far can that model be trusted? Shots to 1, 10 and 100 km show where the uniform field stops describing the pull.

### The calculator's answer

The uniform field has the pull g_R = 9.82022 m/s^2 everywhere and pointing straight down. The true pull points to the Earth's centre, so over a ground distance d it turns by d / R, with R = 6371 km the Earth's radius. The uniform field misses it by g_R sin(d / R), whose first omitted term is g_R d / R (`turning_model_error`). Its size over the three shots: 1.54e-3, 1.54e-2 and 0.154 m/s^2, which are 1.6e-4, 1.6e-3 and 1.6e-2 of g. A shot's top also rises above the surface, by a quarter of its range for a 45-degree launch, and the field's change with height is 2 g_R dh / R, the first omitted term of the uniform field over that height (`uniform_field_model_error`): 7.7e-4, 7.7e-3 and 7.7e-2 m/s^2 for the three tops at 250 m, 2.5 km and 25 km.

For a 45-degree launch the speed that lands the shot at R is v = sqrt(R g): 99.10 m/s for 1 km, 313.37 m/s for 10 km and 990.97 m/s for 100 km. The flight takes sqrt(2) v / g: 14.27 s, 45.13 s and 142.71 s.

### In the scene

A plane of two axes, stepped every millisecond. Three Bodies start at the origin, each with v = polar(sqrt(R g), 45 degrees) and a = (0, -surface_pull(earth)). Each shot carries two model errors, its top's uniform-field error and its ground's turning error, each under its own label. A watch asks when each body reaches y = 0, and the scene stops at 150 s, after the last landing.

### Look

At t = 14.27 s, the 1 km shot lands: the calculator's place is (1000.0, 0.0) m with a range of 1e-5 m: the shot lands where the uniform field said it would. Its turning error, 1.5e-3 m/s^2, is so small that its effect on the range is below the step's own error.

At t = 45.13 s, the 10 km shot lands, and the place is (10 000.0, 0.0) m: the turning error of 0.0154 m/s^2 has not yet changed the range visibly at the ranges' precision.

At t = 142.71 s, the 100 km shot lands: the window of the watch is 142.71 ± 0.0015 s and holds the calculator's 142.70997 s. The place there is (100 000.0, 0.0) m. The window of the position is 100 000.37 ± 1.05 m. That range holds the simulation's own step error; the model errors are carried beside it, and are not in its width.

The three landings look equal in their model error: the error on the range is set by the distance, and the field's error grows by ten for each ten times the range, from 1.5e-3 to 0.15 m/s^2.

### What it shows

The uniform field gives exact landings here because the launch and the field are built together: the speed was chosen from the uniform field's own range. The question is what the true pull, pointing to the Earth's centre, would do to the same shot, and the turning error is the first measure of that. At 1 km it is below one part in 6000 of g and the shot is safe. At 100 km it is 1.6 % of g, and the true landing moves by an amount of the order of the error on the range, which the model cannot show. Tier 5 gives the shot by the planet's point-mass pull, and this member stops at the carried error.

The model's breakdown is the range at which the error is no longer small against the physics the reader wants: the error rises linearly with the distance, so the breakdown sits at a range.

### Try

The model error equals 1.6 % of g at 100 km. At what range does the turning error reach 10 % of g? Setting the error to 0.1 g: g_R d / R = 0.1 g_R, so d = 0.1 R = 637 km. Predicted outcome: a shot of that range is one a reader cannot trust in the uniform field.

Set the launch to 30 degrees at 100 km: the speed for that range is larger, the flight takes longer, and the turning error over the same ground stays the same, since it depends on d alone.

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
