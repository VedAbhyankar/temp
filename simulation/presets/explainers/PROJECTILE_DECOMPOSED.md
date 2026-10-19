### The question

A ball thrown at 20 m/s and 45° has the same acceleration everywhere, 9.8 m/s² down. Yet its path is curved, most sharply at the top. How does one constant acceleration split along a curving path, and what is the radius of curvature at the apex?

### The calculator's answer

Let θ be the velocity's angle above the level. The unit tangent is T = (cos θ, sin θ), and a = (0, −g) splits into dv/dt = a · T = −g sin θ along the path and v²/ρ = |v × a| / v = g v_x / v = g cos θ across it. At launch, θ = 45°: both are 9.8 × 0.70711 = 6.92965 m/s², the first slowing the ball, and ρ = v²/(g cos θ) = 400/6.92965 = 57.72 m. At the apex θ = 0: dv/dt = 0, v²/ρ = g, and ρ = v_x²/g = 200/9.8 = 20.408 m, the smallest on the path. Huygens's formula for the radius of curvature of y(x), ρ = (1 + y'²)^{3/2} / |y''|, gives the same: on y = x tan θ₀ − g x²/(2 v_x²), at the apex y' = 0 and y'' = −g/v_x², so ρ = v_x²/g.

### In the scene

A flat scene with one prescribed path, the Ball, the constant-acceleration path r = v₀t + ½at² with v₀ = (14.1421, 14.1421) m/s and a = (0, −9.8) m/s², read every millisecond. The scene stops at 2.886 s, just before it lands.

### Look

Show the two parts of the acceleration and the osculating circle; watch the circle shrink to the apex and grow again.

At t = 0 s, dv/dt = −6.92965 m/s², v²/ρ = 6.92965 m/s²; the signed curvature is −0.0173241 /m (the path turns clockwise), ρ = 57.72 m.

At t = 1 s, the ball is at (14.142, 9.242) m moving at (14.142, 4.342) m/s, 14.7937 m/s. dv/dt = −2.87642 m/s² and v²/ρ = 9.36836 m/s², so cos θ = 0.95596 and sin θ = 0.29351; their squares add to 1.

At t = 1.443 s, the step nearest the apex, 1.443075 s. v = (14.1421, 0.00074) m/s. dv/dt = −0.00051 m/s², v²/ρ = 9.8 m/s², and the curvature 0.049 /m: ρ = 20.408 m = v_x²/g.

At t = 2.886 s, the ball is back near y = 0 at (40.814, 0.002) m. dv/dt = +6.92929 m/s² and v²/ρ = 6.93001 m/s²: the mirror of the launch, the ball now speeding up.

### What it shows

The parts along and across the path are a change of representation of one fixed vector: g in Cartesian components is (0, −g), in the moving frame of T and N it is (−g sin θ, g cos θ), and the frame turns as the ball flies. The path bends most where the speed is least.

### Try

Throw at 60°: v_x = 10 m/s and the apex's ρ = 100/9.8 = 10.204 m, half as large.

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

MIT 8.01 Fall 1999 (Lewin), Lectures 4 and 5. Christiaan Huygens, *Horologium oscillatorium* (1673), Part III, on evolutes and the radius of curvature. The acceleration 9.8 m/s² is given, as in every Tier 1 preset; the Earth's pull near the ground is 9.80 to 9.83 m/s² by latitude.
