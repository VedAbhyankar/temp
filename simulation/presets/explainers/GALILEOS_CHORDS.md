### The question

A vertical circle 19.6 m across has its top at (0, 19.6) m and its bottom at the origin. From the top three balls are let go at once: one down the diameter, two down straight chords 30° and 60° from the vertical. The steeper the chord, the longer it is. Which ball reaches the circle first?

### The calculator's answer

Down a chord at θ from the vertical the acceleration along it is g cos θ (Galileo's postulate of the same speed for the same height: a = g h/L). The chord is 19.6 cos θ m long, since the angle in a semicircle is right. From rest, 19.6 cos θ = ½ g cos θ t²: the cos θ cancels, and every chord takes t = √(2 × 19.6 / 9.820) = 1.998 s, the diameter too.

### In the scene

Three balls start at rest at the top. Down the diameter has (0, −9.82) m/s²; the two chord balls have g cos θ along their chords, (4.25, −7.37) and (4.25, −2.46) m/s². Watches mark each where its chord meets the circle; the strobe marks every half second. The step is 1 ms.

### Look

At t = 0 s, the three balls are together at the top, at rest.

At t = 1 s, the diameter ball has fallen 4.9 m; the 30° ball is at (2.12, 15.92) m and the 60° ball at (2.12, 18.37) m. In the calculator the three lie at every moment on one circle through the top, ½gt² across.

At t = 1.998 s, all three reach the big circle together: the diameter ball at the bottom, the 30° ball at (8.49, 4.89) m and the 60° ball at (8.49, 14.70) m, moving at 19.6, 17.0 and 9.8 m/s.

### What it shows

Galileo's theorem of chords: descent along every chord from the top of a vertical circle takes the same time. A longer chord is steeper, and its acceleration is larger in the same proportion. Each ball, from rest under a constant acceleration, moves in a straight line along that acceleration.

### Try

Add a ball on the 45° chord, a = polar(9.82 cos 45°, −45°), watched at y = 9.8 m: it reaches the circle's widest point, (9.8, 9.8) m, at the same 1.998 s. Make the circle four times as tall: every ball takes twice as long, 3.996 s.

### Where the model stops

The balls slide on the chords with no friction and no rolling (A0.14); a rolling ball takes 5/7 of each acceleration and every time grows by √(7/5), equally on every chord.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("19.6", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("8.5", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
g = -pull
for name, a, end in (
    (
        "Down the diameter",
        Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
        "0",
    ),
    (
        "Chord 30 degrees from the vertical",
        polar(
            g * cos(degrees(decimal("30", DIMENSIONLESS))),
            degrees(decimal("-60", DIMENSIONLESS)),
        ),
        "4.9",
    ),
    (
        "Chord 60 degrees from the vertical",
        polar(
            g * cos(degrees(decimal("60", DIMENSIONLESS))),
            degrees(decimal("-30", DIMENSIONLESS)),
        ),
        "14.7",
    ),
):
    ball = scene.add_object(
        name,
        x=Vector2(0.0 * METRE, decimal("19.6", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        a=a,
    )
    end_of_chord = scene.watch_position(ball.id, decimal(end, METRE), axis=1)
scene.stop_when(end_of_chord)
```

### Sources

Galileo, *Two New Sciences*, Third Day, "Naturally Accelerated Motion": the single assumption, equal speeds down planes of equal height (Crew and de Salvio, p. 169), and Theorem VI, Proposition VI, equal times along chords from the top of a vertical circle (pp. 188–189); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration).
