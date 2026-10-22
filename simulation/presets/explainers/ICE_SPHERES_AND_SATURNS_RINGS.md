# Ice spheres in Saturn's rings

### The question

An ice sphere of radius 2.75 cm and mass 0.1 kg is dropped onto a fixed ice floor from a height of 1.27 µm above its
lowest point's contact. Earth's pull (9.82 m/s² at the floor) gives it the first impact at 0.50 cm/s. Its
coefficient of restitution is not a number here: at each impact the engine reads e from the impact's own normal
speed v_n, by the law of Bridges, Hatzes and Lin.

### The calculator's answer

The fit is e(u) = 0.32 u^(-0.24), with u the normal impact speed in cm/s, for u above 0.05 cm/s. At the first impact
(0.50 cm/s) it gives e = 0.378, and at the fourth (0.052 cm/s) e = 0.65. The sphere keeps 14% of its height at the
first bounce and 43% at the fourth, so the heights are not a geometric sequence.

### In the scene

A Scene with Earth's pull, contacts, the ice law as the scene's restitution (`ice_law()`), a floor box whose top lies
at zero, and one disc of radius 0.0275 m at height 0.0275 m + 1.27 µm.

### The law

Bridges, Hatzes and Lin (Nature 309, 333, 1984) swung ice spheres of 2.75 cm radius, their surface crystal
structure uncontrolled, against ice on a pendulum at about 170 K and atmospheric pressure, and measured the
coefficient of restitution against the impact speed. Their fit, as Hatzes, Bridges and Lin (MNRAS 231, 1091, 1988,
§1, p. 1092) quote it, is

    e(u) = 0.32 u^(-0.24),   u the normal impact speed in cm/s, for u above 0.05 cm/s.

Written with the critical speed v_c, the speed at which the fit reaches 1, it is e = (v/v_c)^(-p) with p = 0.24 and
v_c = 0.32^(1/0.24) = 0.00867 cm/s. Below v_c the law is 1, as an elastic contact. The fit's constants are printed
to two figures, so each is held to half a unit of its last digit (0.32 ± 0.005, 0.24 ± 0.005); the papers' scatter
about the fit is not entered (see `simulation/datasets/ice_restitution.py`). Reviews write the same law as
(v/0.0077 cm/s)^(-0.234) (Tiscareno 2013, §4.2): the same C = 0.32, with the exponent to three figures, which gives
0.645 at 0.05 cm/s where the printed pair gives 0.657. The 1988 paper finds that frost and roughness move e by 10 to 30
per cent, and that the 1984 law holds for spheres covered with frost near 200 K.

The law is stated for impacts above 0.05 cm/s. The fourth impact below falls at 0.052 cm/s, the last one this run
shows. Below the stated speeds, the engine keeps the monotone bounds only: e lies between the law at 0.05 cm/s and 1
(A7.23). That is why the run stops there.

### Look

At t = 510 µs the first impact, at 0.5008 cm/s, rebounds the sphere to 0.1823 µm. Each later impact follows at the
times in the table below, each a shorter flight than the one before.

### What it shows

The run's impacts, read from the contact log (`tools/run_preset.py`), against the law at the same v_n:

| Impact | Time (µs) | v_n (cm/s) | e read | Law at v_n | Speed after (cm/s) | Rebound height (µm) | Ratio of heights |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 510 | 0.5008 | 0.3778 | 0.3778 | 0.1892 | 0.1823 | 0.144 (from the drop, 1.27 µm) |
| 2 | 894 | 0.1879 | 0.4781 | 0.4780 | 0.0898 | 0.0411 | 0.225 |
| 3 | 1078 | 0.0909 | 0.5692 | 0.5690 | 0.0517 | 0.0136 | 0.331 |
| 4 | 1184 | 0.0524 | 0.6497 | 0.6495 | 0.0340 | 0.0059 | 0.434 |

Each e read agrees with the law at the impact's speed to 0.0003: the engine's contact step reads the law at every
impact (A7.23), and the difference is the step's rounding of the speed before the impact. The height after a bounce
is e² times the height before it, so the ratio of heights is the square of e. The ratios differ from e² by up to
1.4 per cent (0.225 against 0.478² = 0.229): a contact is found up to a step late, when the speed has grown by up to
g dt = 0.00098 cm/s. At 0.5 cm/s the sphere keeps 14% of its height at each bounce, at 0.05 cm/s 43%. So the sequence
of heights is not geometric.

The rings' particles meet gently, at speeds of order a millimetre a second (Tiscareno 2013, §4.2). At 0.05 cm/s the
law keeps 0.66 of the normal speed in the bounce, and the fraction falls as the speed rises: a faster impact loses
more of its energy. The ring's random speeds settle where the energy the collisions lose balances the energy they
draw from the rings' shear (Hatzes, Bridges and Lin 1988, §1), and the ring's thickness follows from those speeds.
Of the 1984 law the 1988 paper writes: "Applying this to Saturn's rings, we estimated the thickness of the ring to be
less than 5 m" (§1, p. 1092). The thickness is their deduction from the law; the preset gives the law's bounces.

### Try

Double the drop to 2.54 µm: the first impact becomes 0.71 cm/s, since v = sqrt(2 g h) grows by the square root of
two, and the law then reads e at that speed.

### Build it yourself

The code below is the body of `ice_spheres_and_saturns_rings` in `simulation/presets/tier7_ice.py`, with the module's
constants `RADIUS`, `DROP`, `MASS`, `STEP` and `STOP`:

```python
scene.set_axes(2)
scene.set_step_size(decimal(STEP, SECOND))
scene.set_planet("earth")
scene.set_collisions("contact")
scene.set_restitution(ice_law())  # A7.23: e falls with the impact speed
scene.add_static_body(
    "Ice floor",
    x=Vector2(0.0 * METRE, decimal("-0.5", METRE)),
    shape=shapes.Box(decimal("4", METRE), decimal("1", METRE)),
)
height = decimal(RADIUS, METRE) + decimal(DROP, METRE) * decimal("0.000001", DIMENSIONLESS)
scene.add_rigid_body(
    "Ice sphere",
    x=Vector2(decimal("0", METRE), height),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal(MASS, KILOGRAM),
    shape=shapes.Disc(decimal(RADIUS, METRE)),
)
scene.stop_at_time(decimal(STOP, SECOND))
```

### Sources

- Bridges, Hatzes and Lin (Nature 309, 333, 1984), the measurements of the coefficient against impact speed.
- Hatzes, Bridges and Lin (MNRAS 231, 1091, 1988), §1, p. 1092: the fit e = 0.32 u^(-0.24) and the ring thickness.
- Tiscareno (2013), §4.2: the same law as (v/0.0077 cm/s)^(-0.234), and the ring particles' impact speeds.
