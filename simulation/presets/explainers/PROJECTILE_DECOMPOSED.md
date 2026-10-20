### The question

A ball thrown at 20 m/s and 45° has the same acceleration everywhere, 9.8 m/s² down. Yet its path is curved, most sharply at the top. How does one constant acceleration split along a curving path, and what is the radius of curvature at the apex?

### The calculator's answer

Let θ be the velocity's angle above the level. The unit tangent is T = (cos θ, sin θ), and a = (0, −g) splits into dv/dt = a · T = −g sin θ along the path and v²/ρ = |v × a| / v = g v_x / v = g cos θ across it. At launch, θ = 45°: both are 9.8 × 0.70711 = 6.92965 m/s², the first slowing the ball, and ρ = v²/(g cos θ) = 400/6.92965 = 57.72 m. At the apex θ = 0: dv/dt = 0, v²/ρ = g, and ρ = v_x²/g = 200/9.8 = 20.408 m, the smallest on the path. Huygens's formula for the radius of curvature of y(x), ρ = (1 + y'²)^{3/2} / |y''|, gives the same: on y = x tan θ₀ − g x²/(2 v_x²), at the apex y' = 0 and y'' = −g/v_x², so ρ = v_x²/g.

### In the scene

A flat scene with one prescribed path, the Ball, the constant-acceleration path r = v₀t + ½at² with v₀ = (14.1421, 14.1421) m/s and a = (0, −9.820223) m/s², read every millisecond. The scene stops at 2.886 s, just before it lands.

### Look

At t = 1.443 s, the Ball is at about the pole r = 22.8067 ± 2.8 × 10⁻⁸ m, moving outward at r' = 12.6415 ± 5.4 × 10⁻⁸ m/s, and turning at θ' = −0.277981 ± 5.7 × 10⁻⁹ 1/s.

At t = 2.886 s, the ball is back near the ground: r = 40.8143 ± 5 × 10⁻¹⁰ m, r' = 14.1707 ± 8.7 × 10⁻⁸ m/s, θ' = −0.347196 ± 6.3 × 10⁻⁹ 1/s. The scene stops there.

### What it shows

The parts along and across the path are a change of representation of one fixed vector: g in Cartesian components is (0, −g), in the moving frame of T and N it is (−g sin θ, g cos θ), and the frame turns as the ball flies. The path bends most where the speed is least.

### Try

Throw at 60°: v_x = 10 m/s and the apex's ρ = 100/9.820223 = 10.183 m, half as large.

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
