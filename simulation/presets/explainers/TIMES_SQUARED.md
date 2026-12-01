### The question

Three balls are let go together from 4.9 m, 19.6 m and 44.1 m. The heights are as 1 : 4 : 9. When does each land?

### The calculator's answer

From rest, h = ½gt², so t = √(2h/g), with g = 9.820223 m/s²: √(9.8/g) = 0.99897 s, √(39.2/g) = 1.99794 s and √(88.2/g) = 2.99691 s, each within 0.004 s of 1, 2 and 3 s. Heights as the squares 1 : 4 : 9 give times as 1 : 2 : 3, whatever g is. This is Galileo's theorem that the spaces fallen from rest are as the squares of the times.

### In the scene

Three balls start at rest, each with the Earth's pull at its surface, a = −9.820223 m/s² (one object, shared by the three; the uniform field's model error is carried), and are stepped every 1 ms. Each has a watch for when it reaches x = 0 m, and the scene stops when the highest lands. The strobe marks every ball's place each half second.

### Look

At t = 0 s, the three balls hang at 4.9 m, 19.6 m and 44.1 m.

At t = 1 s, the lowest ball's height is −0.0052 m ± 0.005 m, its range (calculator: −0.0101 m): it has landed a moment before 1 s. The landing is an event, and its window runs from 0.9979 s to 1.0001 s and holds the calculator's 0.99897 s, so the event is validated: its window holds the calculator's moment for it. The ball lands at 9.81 m/s. The others have fallen 4.91 m, to 14.69 m and 39.19 m: every ball falls alike, wherever it started.

At t = 2 s, the middle ball lands: its window, 1.9969 s to 1.9991 s, holds the calculator's 1.99794 s, at 19.62 m/s: validated.

At t = 3 s, the top ball lands: its window, 2.9959 s to 2.9981 s, holds the calculator's 2.99691 s, at 29.43 m/s, and the scene stops.

### What it shows

Distance fallen from rest grows as the square of the time. Each ball's velocity at landing, 9.81, 19.62 and 29.43 m/s, grows as the time. Every ball follows the same law, so all three are one motion seen from three heights; the strobe shows their spacing growing in step.

### Try

Add a fourth ball at 78.4 m: it lands at 3.996 s. Add one at 9.8 m: √(2 × 9.8 / g) = 1.413 s. Change one ball's acceleration to −1.62 m/s², the Moon's, and the 4.9 m drop takes 2.46 s.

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

Galileo, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), Third Day, "Naturally Accelerated Motion", Theorem II, Proposition II; tr. H. Crew and A. de Salvio (1914). MIT 8.01 Fall 1999 (Lewin), Lec. 2.
