### The question

A 3 m ladder of 10 kg leans at 40° against a frictionless wall, its foot on a mild steel floor whose handbook coefficient of static friction is 0.74 (Weber, Manning and White, College Physics, as compiled in Elert's Physics Factbook; no uncertainty printed). Does it stand, and at what angle would it slip?

### The calculator's answer

The wall pushes only along its normal, so the floor's friction F alone holds the foot, and the floor's push N holds the weight: N = m g = 98.2022 N. Moments about the foot: the wall's push times the top's height, 2h sin θ, balances the weight times the centre's reach, 2h cos θ − (h cos θ + w sin θ), with h = 1.5 m the half-length and w = 0.025 m the half-thickness. So F / N = (h cos θ − w sin θ) / (2h sin θ) = 1 / (2 tan θ) − w / (2h). At 40° that is 0.58753, F = 57.6980 N, and 0.58753 lies below 0.74: it stands. It slips where 1 / (2 tan θ) − w / (2h) = 0.74: tan θ = 0.66816, θ = 33.75°, the slip angle the measured coefficient gives (33.75°, against 34.04° for a ladder of no thickness).

### In the scene

A flat scene on the Earth, stepped every 1 ms, e = 0. The Floor, a static box whose top is y = 0; the Wall, a static box whose face is x = 0; the Ladder, a box 3 m by 0.05 m of 10 kg, turned to 140°, its lowest corner on the floor at (2.29813, 0) m and its top corner on the wall at (0, 1.92836) m, at rest. The Ladder and the Floor are "mild steel", the dataset's 0.74 at rest and 0.57 sliding; the Wall has no surface, so the pair is frictionless and flagged (A8.16). The scene stops at 0.3 s.

### Look

At t = 0.1 s, the ladder stands at (1.16514, 0.983332 ± 5.2e-6) m, its calculator held at rest (A8.19). The Constraints page reads the floor's push 98.2022 N and its friction 57.6981 N toward the wall, one point, its split determined; the friction point is green, sticking, with its cone of 36.5° about the normal.

At t = 0.3 s, unchanged: 57.6981 N of the most 0.74 × 98.2022 N = 72.6696 N the floor can give, 79% of it.

### What it shows

A ladder's foot is held by friction alone where the wall is smooth, and the friction it needs grows as the ladder leans out: 1 / (2 tan θ). The slip angle is the arctangent of the reciprocal of twice the coefficient, and a measured coefficient sets it.

### Try

LADDER_SLIPS sets it at 30°, below the slip angle. Give the wall the same steel: the friction needed falls, since the wall's friction now holds part of the weight.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("40", DIMENSIONLESS))
half, thick = decimal("1.5", METRE), decimal("0.025", METRE)
centre = Vector2(half * angles.cos(tilt) + thick * angles.sin(tilt),
                 half * angles.sin(tilt) + thick * angles.cos(tilt))  # fmt: skip
floor = scene.add_static_body(
    "Floor",
    x=Vector2(decimal("1", METRE), decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("6", METRE), decimal("1", METRE)),
)
scene.add_static_body(
    "Wall",
    x=Vector2(decimal("-0.5", METRE), decimal("2", METRE)),
    shape=shapes.Box(decimal("1", METRE), decimal("4", METRE)),
)
ladder = scene.add_rigid_body(
    "Ladder",
    x=centre,
    v=STILL,
    mass=decimal("10", KILOGRAM),
    shape=shapes.Box(decimal("3", METRE), decimal("0.05", METRE)),
    orientation=angles.degrees(decimal("180", DIMENSIONLESS)) - tilt,
)
scene.set_surface(floor.id, "mild steel")
scene.set_surface(ladder.id, "mild steel")
scene.set_friction(
    "mild steel",
    "mild steel",
    FRICTION["Mild steel on mild steel, dry, static"],
    FRICTION["Mild steel on mild steel, dry, sliding"],
)
scene.stop_at_time(decimal("0.3", SECOND))
```
