### The question

A ball thrown at 20 m/s and 45° flies 40.73 m in a vacuum (LAUNCH_45). Air pushes back against it with a drag that grows as the square of the speed. How much shorter is the flight?

### The calculator's answer

The drag on a fast ball, per unit mass, is −k|v|v, pointing back along the velocity; with k = 0.005 per metre it is 2.0 m/s² at launch, against g = 9.82 m/s². Tier 1 has no forces, so this preview fixes the drag in windows of 0.25 s, each taking its value from the vacuum velocity at the window's start. The preview lands at 34.1 m, 0.16 s before the vacuum ball. The full quadratic drag at the same k gives 35.27 m: the preview overcounts the drag by 1.19 m of range, since the vacuum velocity it uses is faster than the true one.

### In the scene

The Ball leaves the origin at 20 m/s and 45° with the Earth's surface pull. Twelve scheduled accelerations, one per 0.25 s window, add the preview's drag (A0.26). Watches mark the top and the landing; the run stops at the landing. The step is 1 ms.

### Look

At t = 0 s, the drag is (−1.41, −1.41) m/s², 2.0 m/s² straight back along the velocity.

At t = 1.3342 s, the ball reaches its top, 9.23 m up and 17.7 m out: earlier and lower than the vacuum ball's 1.44 s and 10.18 m, since on the way up the drag adds to gravity.

At t = 1.5 s, the ball is falling, and the drag's vertical part now pushes up against the weight.

At t = 2.717 s, the ball lands 34.1 m out, moving at (11.0, −13.1) m/s, 0.16 s before the vacuum ball. It comes down steeper than it went up.

### What it shows

Drag along the velocity takes away both the speed that carries the ball forward and the speed that holds it up, so the flight is shorter in range and in time, and the parabola is lost: the path falls more steeply than it rose. The preview's error, 1.19 m on the range, is carried beside the result as its model error.

### Try

Set k to 0.01 per metre: the drag doubles and the flight shortens further, with a larger preview error. Shorten the windows to 0.1 s: the preview comes closer to the full drag.

### Where the model stops

The drag is a scheduled acceleration taken from the vacuum flight (A0.14); the drag that follows the ball's own velocity is Tier 9's.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("10.19", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("40.74", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the preview's drag set from the vacuum velocity",
    quoted("1.19", METRE),
    "first omitted term",
    "the windowed drag less the full quadratic drag at k = 0.005 per metre, a standard-library "
    "integration at step 1e-4 s (the sprint's figures, docs/project/stops/stop01_specs.md, T1-02)",
)
ball = scene.add_object(
    "Ball",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
)
for start, end, ax, ay in (
    ("0.00", "0.25", "-1.4142", "-1.4142"), ("0.25", "0.50", "-1.2973", "-1.0721"),
    ("0.50", "0.75", "-1.1942", "-0.7796"), ("0.75", "1.00", "-1.1089", "-0.5314"),
    ("1.00", "1.25", "-1.0457", "-0.3196"), ("1.25", "1.50", "-1.0087", "-0.1332"),
    ("1.50", "1.75", "-1.0009", "0.0416"), ("1.75", "2.00", "-1.0229", "0.2201"),
    ("2.00", "2.25", "-1.0729", "0.4171"), ("2.25", "2.50", "-1.1473", "0.6452"),
    ("2.50", "2.75", "-1.2416", "0.9138"), ("2.75", "3.00", "-1.3518", "1.2296"),
):
    scene.schedule_acceleration(
        ball.id,
        decimal(start, SECOND),
        Vector2(decimal(ax, METRE_PER_SECOND_SQUARED), decimal(ay, METRE_PER_SECOND_SQUARED)),
        until=decimal(end, SECOND),
    )
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

The drag's form, a = -k |v| v with k = 0.005 per metre, is a labelled choice: no source fixes k here, and Tier 9's datasets (a baseball's and a cannon ball's drag) will. The vacuum flight and the full quadratic drag (35.27 m) are the sprint's standard-library integration at step 1e-4 s (`docs/project/stops/stop01_specs.md`, T1-02). The model errors are `simulation/uniform_field.py` and the carried preview error of A0.40.
