### The question

A rocket rises from the pad at a steady 20 m/s² for 10 s, then its engine cuts out and it coasts under −9.82 m/s². How high does it get, when, and when does it come back down?

### The calculator's answer

At burnout, t = 10 s, it is doing 20 × 10 = 200 m/s at ½ × 20 × 10² = 1000 m. Coasting, it rises a further v² / 2g = 200² / (2 × 9.820) = 2036.6 m in 200 / 9.820 = 20.37 s: the top is 3036.6 m at t = 30.37 s. It then falls for √(2 × 3036.6 / 9.820) = 24.87 s and is back at the pad at t = 55.23 s, moving at 244.2 m/s.

### In the scene

The Rocket starts on the pad at rest. One scheduled change adds 20 m/s² from 0 to 10 s, the burn; another adds the Earth's surface pull, −9.820 m/s², from 10 s on, the coast. Watches mark the top (v = 0) and the return to the pad; the run stops at the return. The step is 0.01 s.

### Look

At t = 10 s, the engine cuts out with the rocket 1 km up at 200 m/s.

At t = 20 s, it is at 2508 m, still climbing at 101.8 m/s.

At t = 30.4 s, it is at the top, 3037 m, its velocity just turned to −0.33 m/s; the watch places the top at 30.365 s.

At t = 55.24 s, it is back at the pad, falling at 244.3 m/s, and the run stops.

### What it shows

Two stretches of constant acceleration, joined where position and velocity carry over and only the acceleration jumps: the velocity graph is two straight lines with a corner at 10 s, the position graph two parabolas joined smoothly. Two thirds of the height, 2037 of 3037 m, is gained after the engine stops.

### Try

Move the cutout to 5 s: burnout at 100 m/s and 250 m, and the top falls to 759 m. Burn at 40 m/s² for 5 s, the same 200 m/s at burnout: lower at burnout, 500 m, and the top at 2537 m.

### Where the model stops

No air, a constant thrust and the surface pull held up to 3 km (A0.14): over 3 km the Earth's pull weakens by 0.009 m/s², the model error the scene carries.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.01", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
rocket = scene.add_object(
    "Rocket",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.schedule_acceleration(
    rocket.id,
    0.0 * SECOND,
    decimal("20", METRE_PER_SECOND_SQUARED),
    until=decimal("10", SECOND),
)
scene.schedule_acceleration(rocket.id, decimal("10", SECOND), fall)
scene.watch_velocity(rocket.id, 0.0 * METRE_PER_SECOND)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("3036.7", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(scene.watch_position(rocket.id, 0.0 * METRE))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion in stages of constant acceleration).
