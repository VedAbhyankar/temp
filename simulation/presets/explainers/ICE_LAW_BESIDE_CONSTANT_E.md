# The speed-dependent e beside e = 0.4

### The question

Two ice spheres of the same size and mass fall from the same height, 1.27 µm, onto the same ice floor. The left one
meets the floor with the ice law (A7.23): its e rises as its impacts slow. The right one meets it with e = 0.4 at
every impact, a pair's own restitution (A7.14). Both start with a first impact of 0.50 cm/s, where the law gives
0.378, so the first bounces differ by the ratio of the squares of the two e's.

### The calculator's answer

With a constant e, each rebound height is e² times the height before, so the heights form a geometric sequence with
ratio 0.16 at every bounce (0.4² = 0.16). With the ice law the ratio is not constant: it rises from 0.14 at the first
bounce to 0.43 at the fourth, because e rises toward 1 as the impacts slow.

### In the scene

Both spheres have radius 2.75 cm and mass 0.1 kg, and start at the same drop above the floor. The scene's restitution
is `ice_law()`. The right-hand sphere's pair with the floor is given `set_pair_restitution` with 0.4. The run stops
at 1.15 ms, after the constant sphere's fourth impact.

### Look

At t = 1.146 ms the constant sphere's fourth impact, at 0.0327 cm/s, is the last the run shows. The law's fourth
impact (0.0524 cm/s, at 1.18 ms) falls after this run's stop; the table below reads it from
`ICE_SPHERES_AND_SATURNS_RINGS`, the same sphere alone.

### What it shows

Each sphere's rebound height h_n after its n-th impact is e² times the height before, so the sequence of heights is
the sequence of e's squared:

| Bounce | Constant e = 0.4: impact (cm/s) | Constant: rebound height (µm) | Constant: ratio | Law: impact (cm/s) | Law: rebound height (µm) | Law: ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.5008 | 0.2043 | 0.161 (from the drop) | 0.5008 | 0.1823 | 0.144 (from the drop) |
| 2 | 0.1994 | 0.0324 | 0.159 | 0.1879 | 0.0411 | 0.225 |
| 3 | 0.0803 | 0.0053 | 0.164 | 0.0909 | 0.0136 | 0.331 |
| 4 | 0.0327 | 0.0009 | 0.170 | 0.0524 | 0.0059 | 0.434 |

With a constant e the ratio is 0.16 at every bounce: the heights form a geometric sequence, each a fixed fraction of the
one before, and the impacts shrink by 0.4 each time. With the law the ratio rises from 0.14 to 0.43 as the impacts
slow. The sequence is not geometric: a constant ratio is what a constant e gives, and the law gives a ratio that
changes with each bounce.

The constant sphere's flights after its fourth impact last 27, 11, 4 and 2 µs, down to the step of 1 µs within four
more, and the run stops at 1.15 ms before them.

### Try

Change `STOP_BESIDE` to run past the constant sphere's fourth impact, and the flights of 27, 11, 4 and 2 µs show in
the contact log.

### Build it yourself

The scene is built by `ice_law_beside_constant_e` in `simulation/presets/tier7_ice.py`. The code below is that
function's body, with the module's constants `RADIUS`, `DROP`, `MASS`, `STEP`, `CONSTANT_E` and `STOP_BESIDE`:

```python
scene.set_axes(2)
scene.set_step_size(decimal(STEP, SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(ice_law())  # A7.23: e falls with the impact speed
floor = scene.add_static_body(
    "Ice floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
height = decimal(RADIUS, METRE) + decimal(DROP, METRE) * decimal("0.000001", DIMENSIONLESS)
scene.add_rigid_body(
    "Speed-dependent e",
    x=Vector2(decimal("-0.1", METRE), height),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal(MASS, KILOGRAM),
    shape=shapes.Disc(decimal(RADIUS, METRE)),
)
constant_ball = scene.add_rigid_body(
    "Constant e = 0.4",
    x=Vector2(decimal("0.1", METRE), height),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal(MASS, KILOGRAM),
    shape=shapes.Disc(decimal(RADIUS, METRE)),
)
scene.set_pair_restitution(constant_ball.id, floor.id, decimal(CONSTANT_E, DIMENSIONLESS))
scene.stop_at_time(decimal(STOP_BESIDE, SECOND))
```

### Sources

- Bridges, Hatzes and Lin (1984), the ice law's measurements; Hatzes, Bridges and Lin (MNRAS 231, 1091, 1988), §1,
  p. 1092, the fit e = 0.32 u^(-0.24) that the preset's law reads.
- The pair's restitution (A7.14) and the speed-dependent law (A7.23) are the assumptions the two spheres test.
