### The question

A ball thrown at 20 m/s and 45 degrees flies 40.73 m in our universe, where nothing but the Earth's pull acts. The air pushes against it. How much shorter does the flight get if the drag grows with the speed, and how far can Tier 1's own model of the flight be trusted?

### The calculator's answer

The vacuum flight is the one of LAUNCH_45: the top at 1.4405 s, 10.18 m up, and the landing at 2.8802 s, 40.73 m out. A drag of size k v^2 along the velocity, with k the drag per unit mass per metre, is the true law of a fast ball in air; Tier 9 owns its solution. A first-order preview takes the drag from the vacuum velocity over short windows: from each start t_0, a = -k |v_vac| v_vac, with v_vac the vacuum velocity at t_0. For k = 0.005 per metre the drag is 2.0 m/s^2 in size at the start, against g = 9.82 m/s^2. The preview's windows are piecewise constant accelerations, and the calculator's answer for them is the vacuum flight with each window's push added.

The preview lands at 34.1 m, 0.16 s before the vacuum ball. The full quadratic drag at the same k is 35.27 m, so the preview's own error on the range is about 1.19 m, 3.4 % of the true range, and the preview over-counts the drag: the vacuum velocity is larger than the true one, so each window pushes too hard.

### In the scene

A plane of two axes, stepped every millisecond. The Ball starts at the origin with v = polar(20 m/s, 45 degrees) and a = (0, -surface_pull(earth)). The drag is twelve scheduled accelerations, each from its start to the next 0.25 s later, and they add to the Ball's given acceleration (A0.26, superposition). A watch asks when the vertical velocity reaches zero, and a second asks when the ball reaches y = 0, where the run stops. Three model errors are carried: the uniform field over the flight, 3.1e-5 m/s^2, the field's turning over the 40.7 m of ground, 6.3e-5 m/s^2, and the preview's own error on the range, 1.19 m.

### Look

At t = 0 the drag is (-1.4142, -1.4142) m/s^2: it points back along the velocity, and its size is 2.0 m/s^2 against the weight's 9.82 m/s^2.

At t = 1.3342 s, the top of the preview, the vertical velocity reaches zero (the window 1.3345 ± 0.0005 s holds the calculator's moment, 1.33416 s). The drag points down the rising ball's path, so the top comes earlier: 1.33 s, against 1.44 s in the vacuum.

At t = 1.5 s the drag's vertical part changes sign: the window from 1.50 to 1.75 s pushes up by +0.0416 m/s^2 against the weight, because the ball is falling. The asymmetry of the drag shows here: it falls steeper than it rose.

At t = 2.717 s the preview lands: the window 2.7185 ± 0.0016 s holds the calculator's 2.71738 s, 0.163 s before the vacuum ball's 2.8802 s. The run stops at 2.719 s, when the Ball's place reads x = 34.107 ± 0.002 m and its velocity (11.04, -13.09) m/s.

### What it shows

The drag shortens the flight and the range together, because a drag along the velocity removes the speed that carries the ball forward and the speed that holds it up. The preview's error is the first omitted term of the drag: the vacuum velocity in place of the true one, a difference of first order in k. The carried error is a labelled figure, and the reader checks the preview against it. 
The parabola of the vacuum flight is gone. The path falls steeper than it rises. Each window's push takes its size from the vacuum velocity's y part, so the x acceleration follows the height of the flight. The engine keeps each axis's own equation (A1.5); the coupling sits in the scheduled values. The phase portrait (x, v_x) loses its flat line of constant v_x.

### Try

Set k to 0.01 per metre: the drag doubles and the flight shortens further. The true range at that k is 31.30 m and the preview's error grows to about 2.9 m (the sprint's figures; not run here).

Set the windows to 0.1 s: the predicted outcome is a smaller preview error, since each window's vacuum velocity is closer to the true one (not run).

Set the launch to 15 degrees: the predicted outcome is a shorter flight and a smaller error on the range (not run).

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
