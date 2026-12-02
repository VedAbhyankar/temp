### The question

In the Second Day of the *Dialogo* (1632, p. 148) a levelled gun on a tower fires shots parallel to the horizon that fall 1000, 4000, 6000 and 10 000 braccia away. Sagredo says each takes the same time as a stone dropped from the muzzle. Is that so?

### The calculator's answer

A level shot's height follows the fall alone, y = H − ½gt², whatever its horizontal speed. From a muzzle at H = 50 m every shot, and the dropped stone, lands at t = √(2H/g) = 3.191 s. A shot of n braccia must leave at n braccio / 3.191 s: 178, 711, 1066 and 1777 m/s with the braccio's midpoint, 0.5671 m.

### In the scene

Four shots leave a muzzle 50 m up, each at its own horizontal speed, with the Earth's surface pull. The braccio is carried as 0.5671 ± 0.0165 m (0.5506 to 0.5836 m, two Florentine units), so each speed carries that range. Watches mark each landing. The step is 1 ms.

### Look

At t = 0 s, the four shots leave the muzzle at 178, 711, 1066 and 1777 m/s: arrows differing tenfold from one point.

At t = 1.6 s, the four shots are at one height, 37.44 m, 12.56 m below the muzzle, ½g(1.6 s)², in one vertical column while their horizontal spread grows.

At t = 3.192 s, all four land together, at the stone's 3.191 s: at 567, 2269, 3404 and 5673 m from the tower's foot, each to ±2.9 %, the braccio's own uncertainty.

### What it shows

The fall fixes the time, the shot fixes the place: the four shots share one vertical motion and differ only in their horizontal speed. Their ranges stand in the ratio of their braccia whatever the braccio is, so the unit's uncertainty enters every place and no ratio.

### Try

Raise the tower to 200 m: the fall takes 6.38 s, twice as long, and each shot needs half the speed to land at the same place, 888.6 m/s for the 10 000 braccia.

### Where the model stops

No air (A0.14): a ball at 1777 m/s, five times the speed of sound, would lose most of its speed to drag within the 3 s; and a field held uniform over 5.7 km, whose turning, 9 × 10⁻³ m/s², is carried as the model error.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
value, radius = decimal("0.5671", METRE), decimal("0.0165", METRE)
braccio = Quantity.from_ends(value.value, (value - radius).lower, (value + radius).upper, METRE)
fall = sqrt(decimal("2", DIMENSIONLESS) * decimal("50", METRE) / surface_pull("earth"))
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("50", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the far shot",
    turning_model_error(decimal("5836", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
landing = None
for braccia in ("1000", "4000", "6000", "10000"):
    speed = decimal(braccia, DIMENSIONLESS) * braccio / fall
    ball = scene.add_object(
        f"Shot {braccia} braccia",
        x=Vector2(0.0 * METRE, decimal("50", METRE)),
        v=Vector2(speed, 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

### Sources

Galileo, *Dialogo sopra i due massimi sistemi* (Florence, 1632), Second Day, p. 148 (Sagredo; the page head reads "148 Dialogo secondo", from the archive.org OCR of the first edition, to be checked on the page image). The braccio is the project's range of 0.5506 to 0.5836 m (`simulation/presets/tier0_worlds.py`, `GALILEOS_INCLINED_PLANE`'s explainer). The uniform field's errors are `simulation/uniform_field.py`.
