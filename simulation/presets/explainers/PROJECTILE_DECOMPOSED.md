### The question

A ball thrown at 20 m/s and 45° has the same acceleration everywhere, 9.82 m/s² down. Yet its path is curved, most sharply at the top. How does one constant acceleration split along a curving path, and what is the radius of curvature at the apex?

### The calculator's answer

Let θ be the velocity's angle above the level. The unit tangent is T = (cos θ, sin θ), and a = (0, −g) splits into dv/dt = a · T = −g sin θ along the path and v²/ρ = |v × a| / v = g v_x / v = g cos θ across it. At launch, θ = 45°: both are 9.820223 × 0.70711 = 6.94395 m/s², the first slowing the ball, and ρ = v²/(g cos θ) = 400/6.94395 = 57.604 m. At the apex θ = 0: dv/dt = 0, v²/ρ = g, and ρ = v_x²/g = 200/9.820223 = 20.366 m, the smallest on the path. Huygens's formula for the radius of curvature of y(x), ρ = (1 + y'²)^{3/2} / |y''|, gives the same: on y = x tan θ₀ − g x²/(2 v_x²), at the apex y' = 0 and y'' = −g/v_x², so ρ = v_x²/g.

### In the scene

A flat scene with one prescribed path, the Ball, the constant-acceleration path r = v₀t + ½at² with v₀ = (14.1421, 14.1421) m/s and a = (0, −9.820223) m/s², read every millisecond. The scene stops at 2.886 s, just before it lands.

### Look

At t = 0 s, the Ball leaves the ground at (14.1421, 14.1421) m/s. Its speed is 20 m/s, and its unit tangent is T = (0.707107, 0.707107), along the path. Its normal N = (0.707107, −0.707107) points down and to the right, toward the centre of the curve, at (40.7323, −40.7323) m. The run gives the tangential part of the acceleration as −6.94395 m/s² and the normal part as 6.94395 m/s², and the radius of curvature as ρ = 57.6041 m. Look at the two arrows of the acceleration: the whole of g, 9.82022 m/s² straight down, is split into these two parts, each 6.94395 m/s² in size, because the launch is at 45°. The tangential part slows the ball, and the normal part bends its path.

At t = 1.44 s, the ball is at the top of its path, at (20.3647, 10.1831) m. The calculator's apex falls at 1.44010 s, where v_y = 14.142136 − 9.820223 t reaches zero, and the run's velocity at 1.44 s has a vertical part of 0.001014 ± 8.6e-8 m/s. Its tangent is T = (1 ± 4.4e-13, 7.17e-5), so the tangent lies along x. The tangential part of the acceleration is −0.000704 m/s², at zero, and the normal part is 9.82022 ± 6e-8 m/s², all of g. The radius is ρ = 20.3661 ± 1.3e-7 m, the smallest on the path. Look at the top: the curve is tightest there, because the speed is least and the whole of gravity bends the path.

At t = 2.886 s, the run stops, and the ball is at (40.8142, −0.0821) m, back near the ground, with velocity (14.1421, −14.199) m/s. Its tangent is T = (0.705686, −0.708525), and the run gives the tangential part as 6.95787 m/s² and the normal part as 6.92999 ± 8.4e-8 m/s², with ρ = 57.9528 m. The run's speed is 20.0403 m/s, above the 20 m/s of the launch: forward Euler adds 0.2 % to the speed over this flight, and the normal part is 6.92999 m/s² with that speed. The normal direction N = (−0.708525, −0.705686) gives g's own normal part, 9.82022 × 0.705686 = 6.92958 m/s², by hand from the run's values. The difference, 0.00041 m/s², is the speed's drift.

### What it shows

Constant acceleration splits along the path into two parts, one along the tangent and one along the normal, and the split changes as the ball's direction changes. The tangent turns with the velocity, so the same vector g is written in two frames: (0, −g) in x and y, and (−g sin θ, g cos θ) in T and N. The change of frame is the rotation of the path, and the run shows it at each moment.

The 2D/3D switch: this preset is in two axes, x along and y up, the plane of the flight. Switching to 3D keeps every body in the plane z = 0 and places a new body there, as the sandbox's message says.

### Try

Throw at 60°. The horizontal speed is then 10 m/s, and the apex's radius falls to half its 45° value. The run of this change gives the apex's curvature as 0.0982022 ± 5.9e-10 1/m at 1.764 s, a radius of 10.1831 ± 6e-9 m, against 20.3661 m at 45°. The top is at 1.76385 s.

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
