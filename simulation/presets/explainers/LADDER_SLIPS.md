### The question

The same 3 m ladder leans at 30°, below the slip angle of 33.75° its mild steel foot gives. How does it start to fall?

### The calculator's answer

At 30° it would need F / N = 1 / (2 tan 30°) − 0.025 / 3 = 0.85769, past 0.74: the foot slides, and sliding friction is 0.57 N. From rest, the foot stays on the floor and the top on the wall, so the centre's acceleration follows the ladder's turning α: a_x = α r_w,y and a_y = −α r_f,x, with r_f = (1.28654, −0.77165) m from the centre to the foot and r_w = (−1.31154, 0.72835) m to the top. Newton's laws for the centre and the turning about it, with I = m (L² + t²) / 12 = 7.50208 kg m², give α = 2.30831 rad/s², a = (1.68125, −2.96973) m/s², and a floor push of 68.505 N.

### In the scene

The ladder of LADDER_STANDS, turned to 150°, its foot at (2.59808, 0) m and its top at (0, 1.5) m, its centre at (1.31154, 0.771651) m, at rest. The scene stops at 0.1 s, before the ladder's turning widens its ranges past use.

### Look

At t = 0.001 s, the ladder's centre moves at (0.00168295 ± 3.6e-5, −0.00296279 ± 7e-6) m/s: (1.68295, −2.96279) m/s² over the step, the calculation's (1.68125, −2.96973) m/s² within the ranges' ±0.036 and ±0.007 m/s².

At t = 0.05 s, at (1.3136 ± 0.00011, 0.768001 ± 0.00019) m, moving at (0.0840477 ± 0.0017, −0.149475 ± 0.0029) m/s.

At t = 0.1 s, at (1.31986 ± 0.00071, 0.756756 ± 0.0012) m, moving at (0.167885 ± 0.014, −0.304936 ± 0.024) m/s. The floor's friction point is orange, sliding; the floor pushes 66.13 N and its friction is 37.70 N, 0.57 of it.

### What it shows

Below its slip angle the ladder cannot stand on a measured coefficient: its foot slides out and its top slides down the wall. The ranges then grow fast, since the ladder turns and its contacts move along its faces each step, and the scene stops at 0.1 s while they are small.

### Try

Set the angle to 34°, just above the slip angle: it stands, the floor at 99% of its ceiling.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(decimal("0", DIMENSIONLESS))
tilt = angles.degrees(decimal("30", DIMENSIONLESS))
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
scene.stop_at_time(decimal("0.1", SECOND))
```
