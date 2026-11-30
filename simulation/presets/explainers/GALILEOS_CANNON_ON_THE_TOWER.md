### The question

Galileo's Second Day (Dialogo, 1632, p. 148): a levelled gun on a tower fires shots parallel to the horizon, and the shots fall 1000, 4000, 6000 and 10 000 braccia away. Sagredo says each takes the same time as a stone dropped straight down from the muzzle. Is that so?

### The calculator's answer

Let the muzzle be at height H = 50 m. A stone dropped from it falls in t_f = sqrt(2 H / g), with g = 9.82022 m/s^2 the Earth's pull at its surface (`surface_pull(earth)`): t_f = 3.19109 s. A horizontal shot leaves the muzzle at speed v_x and moves along x at that speed; its height follows the fall alone, y = H - g t^2 / 2. Along x nothing acts, so the horizontal motion does not change the fall. A shot of n braccia lands n braccia away when v_x = n braccio / t_f. With the braccio of 0.5506 to 0.5836 m (its midpoint 0.5671 m, half-width 0.0165 m), the four shots leave at 177.71, 710.85, 1066.28 and 1777.13 m/s, each with a range of 5.2 to 52 m/s. Each lands at the same moment, t_f = 3.19109 s, and at the place n braccio from the foot of the tower.

### In the scene

A plane of two axes, stepped every millisecond. Four Bodies start at (0, 50) m, each with v = (n braccio / t_f, 0) m/s and a = (0, -surface_pull(earth)). The braccio is a labelled range, 0.5671 ± 0.0165 m, so each speed carries its range. Two model errors are carried: the uniform field over the 50 m fall (1.5e-4 m/s^2, 2 g_R dh / R), and the field's turning over the far shot's 5836 m (9.0e-3 m/s^2, g_R d / R). The scene stops at the last of four watches, each asking when the body reaches y = 0.

### Look

At t = 0 the four balls leave the muzzle at 178, 711, 1066 and 1777 m/s. Their arrows differ in length by a factor of ten, and they start from one point.

At t = 1.6 s the four balls are at one height, 37.43 m above the ground: 12.57 m below the muzzle, which is ½ g (1.6 s)^2. Look at the one vertical column they make at every instant: the horizontal spread grows, and the height does not.

At t = 3.192 s the four watches fire together. The window for each is 3.192 ± 0.001 s and holds the calculator's moment, 3.19109 s, and each is validated. At the stop the readings are: the 1000-braccia ball at x = 567.3 ± 16.5 m, the 4000 at 2269.0 ± 66 m, the 6000 at 3403.6 ± 99 m and the 10 000 at 5672.6 ± 165 m. These places are 0.9 ms past the landing; at the landing itself the places are 1000, 4000, 6000 and 10 000 braccia, 567.1, 2268.4, 3402.6 and 5671.0 m, each with its range from the braccio.

### What it shows

The fall fixes the time, and the shot fixes the place: the four balls share one vertical motion and differ only in their horizontal speed. The range of a level shot is proportional to its speed and to the fall's time, and the braccio enters the range alone, so the four ranges are in the ratio of their braccia whatever the braccio is. The uncertainty of the braccio (2.9 %) is the uncertainty of each range, and it appears in every reading.

The Second Day's claim that no air and no turning of the field would change this is a claim about the model. Here the model's own errors are carried: the uniform field's error over the 50 m fall is far below the braccio's uncertainty, and the turning over the far shot is 9.0e-3 m/s^2, under a tenth of a percent of g. Both are carried, so the readings hold the true motion.

### Try

Set the tower to 200 m: the fall takes 6.38 s and each shot's speed falls by the factor 3.19 / 6.38 = 0.5, so the 10 000-braccia shot leaves at 888.6 m/s and lands at the same 5671 m.

Set the 4000-braccia shot to be fired upward at 45 degrees from the same muzzle: its time of flight changes, and the claim of equal times holds only for the level shots.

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
