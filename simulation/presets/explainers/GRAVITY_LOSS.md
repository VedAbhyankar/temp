### The question

Two identical rockets of 1 000 kg burn 700 kg of propellant in 70 s, the exhaust leaving at 2 500 m/s, each pointed straight up. One is far from any pull; the other climbs from the Earth's surface, with no air. How much of the engine's speed does the climbing one keep?

### The calculator's answer

With an outside force the law of a body that sheds mass, derived from momentum (docs/notes/tier_notes/tier4.md, "A body that sheds mass"), is m dv/dt = u dm/dt + m g. Divided by m and integrated over the burn, with u = −c d fixed:

  v(t_b) = v(0) + c ln(m₀/m₁) d + ∫₀^t_b g dt.

The engine's part, c ln(m₀/m₁) = 2 500 ln(1 000/300) = 3 009.93 m/s, is the same for both: the mass falls at the same rate whatever pulls on the rocket. The pull's part is the gravity loss. Under a pull of fixed size g₀ it is g₀ t_b; at the ground the Earth's pull is g₀ = 9.82022 m/s² (A5.27), and g₀ t_b = 687.42 m/s. The pull weakens with height, g(y) = g₀ R²/(R + y)², so g₀(1 − 2y/R) ≤ g(y) ≤ g₀ and the loss lies between g₀ t_b − (2 g₀/R)∫y dt and g₀ t_b. A rocket that stays near the ground loses all of g₀ t_b; one that climbs high loses less.

### In the scene

A plane, stepped every 0.05 s, with the Earth's real pull (scene.set_planet("earth")), its centre 6 371.0088 km below the origin. The rocket "In free space" is taken off the planet's register, so no field acts on it; "Against the Earth's pull" stays on it. Both start at rest at the ground, 2 km apart, thrust along +y, and burn 10 kg/s. The scene stops at 70 s, at burnout.

### Look

At t = 0.05 s, after one parcel, the free rocket moves at 1.250 m/s and the climbing one at 0.759 m/s: the pull took 0.491 m/s of the step's 1.250, g₀ h.

At t = 35 s, both weigh 650 kg; the engine has given each 1 076.62 m/s. The climbing rocket moves at 733.30 m/s at 11.46 km: the loss is 343.32 m/s against g₀ × 35 s = 343.71 m/s.

At t = 70 s, the burn ends. The free rocket moves at 3 008.47 m/s at 84.6 km; the climbing one at 2 324.81 m/s at 60.6 km. The loss is 683.66 m/s, 3.76 m/s below g₀ t_b, the pull 1.9% weaker at 60 km than at the ground. Each rocket's engine gain, 3 008.47 m/s stepped, has the bracket [3 008.47, 3 011.39] m/s that holds 3 009.93.

### What it shows

Thrust spent holding a rocket up is thrust lost: every second of burn against the pull costs g of speed, whatever the engine. A rocket that burns faster loses less, which is why launchers lift with a thrust well above their weight; here the thrust starts at 25 kN against a weight of 9.8 kN, 2.5 times it. The pull's direction is toward the Earth's centre below the origin: the climbing rocket, 1 km to the side of it, gains −0.107 m/s across, the pull's tilt of 1/6 371 of a radian. Air is left out; with it, drag would take a further loss near the ground.

### Try

Halve the burn time with twice the flow, 20 kg/s: the engine gain stays 3 009.9 m/s and the loss nearly halves, to about 343 m/s. Or point the climbing rocket's thrust 45° from the vertical: only the vertical part of the thrust fights the pull.

### Build it yourself

```python
FLOW = KILOGRAM / SECOND
REST = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
UP = Vector2(0.0 * DIMENSIONLESS, decimal("1", DIMENSIONLESS))
scene.set_axes(2)
scene.set_step_size(decimal("0.05", SECOND))
scene.set_planet("earth")
free = scene.add_rocket(
    "In free space",
    x=Vector2(decimal("-1000", METRE), 0.0 * METRE),
    v=REST,
    payload=decimal("300", KILOGRAM),
    direction=UP,
)
scene.unregister("planet", free.id)
climbing = scene.add_rocket(
    "Against the Earth's pull",
    x=Vector2(decimal("1000", METRE), 0.0 * METRE),
    v=REST,
    payload=decimal("300", KILOGRAM),
    direction=UP,
)
for rocket in (free, climbing):
    scene.add_stage(
        rocket.id,
        dry_mass=0.0 * KILOGRAM,
        propellant=decimal("700", KILOGRAM),
        flow=decimal("10", FLOW),
        exhaust_speed=decimal("2500", METRE_PER_SECOND),
    )
scene.stop_at_time(decimal("70", SECOND))
```

### Sources

The rocket is chosen. The Earth's pull: G M = 398 600.4418 km³/s² with a σ of 0.0008 km³/s² and the mean radius 6 371.0088 km, as in Tier 5's `PLANETS` (A5.27, docs/guides/data.md).
