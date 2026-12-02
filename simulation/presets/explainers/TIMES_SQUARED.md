### The question

Three balls are let go together from 4.9 m, 19.6 m and 44.1 m, heights as 1 : 4 : 9. When does each land?

### The calculator's answer

From rest, h = ½gt², so t = √(2h / g) with g = 9.820 m/s²: 0.999, 1.998 and 2.997 s. Heights as the squares 1 : 4 : 9 give times as 1 : 2 : 3, whatever g is: Galileo's theorem that distances fallen from rest are as the squares of the times.

### In the scene

Three balls at rest at their three heights, sharing the Earth's surface pull, −9.820 m/s². Each has a watch at the ground; the run stops when the highest lands. The strobe marks each ball every half second. The step is 1 ms.

### Look

At t = 0 s, the three balls hang at 4.9, 19.6 and 44.1 m.

At t = 1 s, the lowest ball has just landed, at 9.81 m/s; the others have fallen the same 4.91 m, to 14.69 and 39.19 m.

At t = 2 s, the middle ball has just landed, at 19.62 m/s.

At t = 2.998 s, the top ball lands at 29.43 m/s, and the run stops.

### What it shows

Distance fallen from rest grows as the square of the time, and the landing speed in proportion to the time: 9.81, 19.62 and 29.43 m/s. The three balls fall side by side, the same distance at every moment: one motion seen from three heights.

### Try

Add a ball at 78.4 m, the next square: it lands at 3.996 s. Give one ball the Moon's −1.62 m/s²: its 4.9 m drop takes 2.46 s.

### The measurement

Galileo's folio 107v gives distances in equal beats down a plane; fitted as d ∝ nᵇ they give b = 2.014 ± 0.004 against the law's 2: 3.9 standard uncertainties apart, in tension, the tension resting on the folio's first row (GALILEOS_FOLIO_107V).

### Where the model stops

No air (A0.14): over 44 m drag makes the highest ball land measurably later than √(2h/g).

### Build it yourself

```python
from simulation.uniform_field import surface_pull, uniform_field_model_error

scene.set_step_size(decimal("0.001", SECOND))
fall = -surface_pull("earth")  # the Earth's pull at its surface, one object (A0.20)
for height in ("4.9", "19.6", "44.1"):
    ball = scene.add_object(
        f"Ball from {height} m",
        x=decimal(height, METRE),
        v=0.0 * METRE_PER_SECOND,
        a=fall,
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE)
scene.carry_model_error(
    "the uniform field over the fall",
    uniform_field_model_error(decimal("44.1", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.stop_when(landing)
```

### Sources

Galileo, *Two New Sciences* (1638), Third Day, Theorem II; Ms. Gal. 72, folio 107v (`simulation/datasets/galileo.py`); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
