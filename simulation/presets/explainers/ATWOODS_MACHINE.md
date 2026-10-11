### The question

In 1784 George Atwood hung two weights over a wheel to slow a fall that Galileo's inclined plane could not slow enough to measure well with the clocks of the day, and to test Newton's laws for a constant force. The weights are unequal, so the heavier falls and the wheel turns. How fast, and does the wheel's own inertia count?

### The calculator's answer

With the wheel's moment of inertia I and radius R, and the string held taut without slip, Newton's second law for each weight and the wheel's torque give

a = g (m_1 - m_2) / (m_1 + m_2 + I / R²).

For a disc of mass M, I = M R² / 2, so the wheel adds M / 2 to the mass that the force accelerates. The figures here are illustrative, not Atwood's, whose apparatus is not yet traced: m_1 = 0.51 kg, m_2 = 0.50 kg, a brass wheel of R = 0.05 m and 0.01 m thickness, M = 8500 kg/m³ × π R² × 0.01 m = 0.66759 kg, so I / R² = 0.33380 kg, and g = 9.82022 m/s² at the Earth's ground. Then a = 9.82022 × 0.01 / 1.34380 = 0.073078 m/s², and after 1 s the fall is 0.073078 m/s.

### In the scene

A flat scene on the Earth, stepped every 1 ms. The Heavy weight is a 0.51 kg disc of radius 0.02 m at (−0.05, −1.0) m; the Light weight is 0.50 kg at (+0.05, −1.0) m. The String runs from each weight up to a tangent point of the wheel, at (−0.05, 0) m and (+0.05, 0) m, so each leg hangs straight down. The wheel is a 0.66759 kg disc of radius 0.05 m at the origin, pinned there by a revolute joint. The string is held by one row per leg: the left leg's rate n_1 · v_1 − R ω and the right leg's n_2 · v_2 + R ω, ω counterclockwise, each zero. The scene stops at 2 s.

### Look

At t = 1 s the Heavy weight falls at 0.0730784 ± 0.0029 m/s and the Light weight rises at the same speed. The wheel turns at 1.46157 rad/s, so its rim moves at R ω = 0.0730785 m/s: the string does not slip. At t = 2 s the falls are 0.146157 m/s, the spin 2.92314 rad/s.

### What it shows

The wheel takes a share of the force. Without it the same weights would fall at g (0.01 / 1.01) = 0.0972 m/s², a third faster. The run's 0.073078 m/s² agrees with the closed form to the six digits printed; nothing is fitted.

### Try

Set the wheel's mass to zero by removing `wheel_mass` in the build (the pulley's ideal case): the acceleration becomes 0.0972 m/s². Set the rider to zero and the two weights equal: the wheel still holds the fall still.

### Build it yourself

`scene.add_pulley(name, first_id, anchor_first, second_id, anchor_second, axle, radius, wheel_mass=M)` adds the wheel as a disc pinned at the axle, the two rows and their block. The legs leave from the tangent points axle ∓ radius x̂ (A8.26).

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
height = decimal("-1.0", METRE)
heavy = scene.add_rigid_body(
    "Heavy weight",
    x=Vector2(-ATWOOD_R, height),
    v=STILL,
    mass=ATWOOD_HEAVY,
    shape=shapes.Disc(ATWOOD_RIM),
)
light = scene.add_rigid_body(
    "Light weight",
    x=Vector2(ATWOOD_R, height),
    v=STILL,
    mass=ATWOOD_LIGHT,
    shape=shapes.Disc(ATWOOD_RIM),
)
scene.add_pulley(
    "String",
    heavy.id,
    Vector2(-ATWOOD_R, height),
    light.id,
    Vector2(ATWOOD_R, height),
    Vector2(0.0 * METRE, 0.0 * METRE),
    ATWOOD_R,
    wheel_mass=ATWOOD_WHEEL,
)
scene.set_position_correction("projection")
scene.stop_at_time(decimal("2", SECOND))
```
