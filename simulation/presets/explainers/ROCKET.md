### The question

A rocket rises from the pad at a steady 20 m/s² for 10 s, then its engine cuts out and it coasts under −9.82 m/s². How high does it get, when, and when does it come back down?

### The calculator's answer

At burnout, t = 10 s, it is doing 200 m/s at 1000 m. Coasting, it rises another 200²/(2 × 9.820223) = 2036.61 m, for 200/9.820223 = 20.3661 s: the top is 3036.61 m at t = 30.3661 s. From there it falls for √(2 × 3036.61 / 9.820223) = 24.8687 s, so it is back at x = 0 at t = 55.2346 s, moving at −244.21 m/s.

### In the scene

The Rocket at x = 0 m, at rest, with no given acceleration, stepped every 0.01 s. A change adds 20 m/s² from t = 0 until t = 10 s, the burn, and a change adds −9.820223 m/s² from t = 10 s, the coast, the Earth's pull at its surface, one object: the sum in force is 20 m/s² up to 10 s and −9.820223 m/s² after. Two watches ask when the rocket reaches the top (v = 0) and when it returns (x = 0), and the scene stops at the return. Neither answer comes at t = 0, since an event is a crossing.

### Look

At t = 10 s, x = 999 m ± 1.1 m, its range (calculator: 1000 m). v = 200 m/s. The scheduled change takes effect at this step, and the calculator starts its second stretch of closed form here, from its own exact state.

At t = 20 s, x = 2508.48 m ± 1.5 m (calculator: 2508.99 m), v = 101.8 m/s. Coasting, Euler now runs ahead, the reverse of the burn, and the declared range keeps growing whichever way the error goes.

At t = 30.4 s, the rocket is at x = 3036.61 m ± 2.1 m (calculator: 3036.61 m), v = −0.33 m/s, just past the top. The top is an event, its window running from 30.360 s to 30.370 s: it holds the calculator's 30.3661 s, so the event is validated: its window holds the calculator's moment for it.

At t = 55.24 s, the return is noticed. The window, 55.219 s to 55.261 s, holds the calculator's 55.2346 s, so the event is validated; the rocket is moving at −244.27 m/s there, the calculator's −244.21 m/s less g times the 0.0054 s the step has passed the landing. The scene stops.

### What it shows

A motion in two stretches of constant acceleration, joined where position and velocity carry over unchanged and only the acceleration jumps. The velocity graph is two straight lines meeting at a corner at 10 s; the position graph is two parabolas joined smoothly there. Most of the height is gained after the engine stops.

### Try

Move the cutout to 5 s: the top falls to 759.2 m. Or double the burn to 40 m/s² for 5 s, the same 200 m/s at burnout: it is lower at burnout (500 m), and peaks at 2536.6 m.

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
