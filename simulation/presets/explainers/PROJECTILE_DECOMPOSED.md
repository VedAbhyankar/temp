### The question

A ball thrown at 20 m/s and 45° has the same acceleration everywhere, 9.82 m/s² down, yet its path is curved, most sharply at the top. How does one constant acceleration split along a curving path, and what is the radius of curvature at the apex?

### The calculator's answer

With θ the velocity's angle above level, T = (cos θ, sin θ), and a = (0, −g) splits into dv/dt = a · T = −g sin θ along the path and v²/ρ = g cos θ across it. At launch, θ = 45°: both parts are 6.944 m/s², and ρ = 400 / 6.944 = 57.60 m. At the apex θ = 0: dv/dt = 0, v²/ρ = g, and ρ = v_x²/g = 200 / 9.820 = 20.37 m, the smallest on the path. Huygens's ρ = (1 + y'²)^(3/2) / |y''| on the parabola gives the same.

### In the scene

A prescribed path, the Ball, r = v₀t + ½at² with v₀ = (14.14, 14.14) m/s and a = (0, −9.820) m/s². The readings show T, N, the two parts and the osculating circle. The run stops at 2.886 s. The step is 1 ms.

### Look

At t = 0 s, the ball leaves at 20 m/s. The 9.82 m/s² of gravity splits into −6.94 m/s² along the path, slowing the ball, and 6.94 m/s² across it, bending the path; ρ = 57.60 m.

At t = 1.44 s, the ball is at the top, 10.18 m up, moving level at 14.14 m/s. The along part is zero, the across part all of g, and ρ = 20.37 m: the tightest bend of the flight.

At t = 2.886 s, the ball is just past the landing, 8 cm below the ground, moving at 20.04 m/s; the along part is +6.96 m/s², now speeding it up, and ρ = 57.95 m.

### What it shows

One vector, (0, −g) in x and y, reads (−g sin θ, g cos θ) in the frame of the path, and that frame turns with the velocity. The bend is tightest at the top, where the speed is least and the whole of gravity is across the path.

### Try

Throw at 60°: the horizontal speed falls to 10 m/s and the apex's radius to 10.18 m, half the 45° value.

### Where the model stops

The path is prescribed (A1.20) with no air (A0.14).

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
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
ball = curvilinear.constant_acceleration(
    Vector2(0.0 * METRE, 0.0 * METRE),
    polar(decimal("20", METRE_PER_SECOND), degrees(decimal("45", DIMENSIONLESS))),
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.add_path("Ball", ball)
scene.stop_at_time(decimal("2.886", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lectures 4 and 5. Christiaan Huygens, *Horologium oscillatorium* (1673), Part III, on evolutes and the radius of curvature. The acceleration is the Earth's pull at the preset's place, 9.820223 m/s² (the planet record, A5.27).
