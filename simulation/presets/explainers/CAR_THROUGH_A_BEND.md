**The question.** A car enters a bend of 120 m radius at 12 m/s and speeds up at 1.5 m/s² as it goes round. How large is its acceleration across the road, the part the tyres must provide, and how does it grow?

**The calculator's answer.** The path is an arc of the circle about (0, 120) m, the car's distance along it s = v₀t + ½a_t t², so its angle grows with θ̇ = s'/R: θ̇₀ = 12/120 = 0.1 rad/s and θ̈ = 1.5/120 = 0.0125 rad/s². The speed is v = 12 + 1.5t m/s. Split along the path, dv/dt = **1.5 m/s²** throughout, and v²/ρ = v²/120: **1.2 m/s²** at the entry, **2.7 m/s²** at 4 s (18 m/s), **5.41875 m/s²** at 9 s (25.5 m/s). The whole acceleration at 9 s is √(1.5² + 5.41875²) = 5.622 m/s², 0.57 of the standard g.

**In the scene.** A flat scene with one prescribed path, the **Car**, entering the bend at the origin heading along x, the bend's centre 120 m up. Read every 10 ms; the pole is the bend's centre. The scene stops at 9 s, when the car has turned through 0.1·9 + ½·0.0125·81 = 1.40625 rad, 80.6°.

**Look.** Show the two parts of the acceleration and the osculating circle.

*t = 0.* The car is at the origin, moving at (12, 0) m/s. a = (1.5, 1.2) m/s²: 1.5 along the road and 1.2 toward the centre. ρ = 120 m and the osculating circle is the bend.

*t = 4.* The car is at (57.531, 14.690) m doing 18 m/s. dv/dt = 1.5 m/s², v²/ρ = 2.7 m/s²: the normal part has grown by (18/12)² = 2.25 while the tangential part stayed.

*t = 9.* The car is at (118.379, 100.343) m doing 25.5 m/s. dv/dt = 1.5 m/s², v²/ρ = 5.41875 m/s²: the acceleration now points mostly across the road.

**What it shows.** On a bend of fixed radius the part across the road grows as the square of the speed. A driver who speeds up through a bend asks more of the tyres at every metre, and it is the normal part, v²/ρ, that grows.

**Try.** Enter at 25.5 m/s and brake at 1.5 m/s² (θ̇₀ = 0.2125 rad/s, θ̈ = −0.0125 rad/s²): the normal part falls from 5.42 to 1.2 m/s² over the same 9 s, and dv/dt reads −1.5 m/s².

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
centre = Vector2(0.0 * METRE, decimal("120", METRE))
car = curvilinear.circle(
    centre,
    decimal("120", METRE),
    -0.5 * PI,
    decimal("0.1", SECOND**-1),
    decimal("0.0125", SECOND**-2),
)
scene.add_path("Car", car, pole=centre)
scene.stop_at_time(decimal("9", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 5. The radius, speed and rate of speeding up are illustrative, chosen for the scene.
