### The question

A vertical circle 19.6 m across stands with its top at (0, 19.6) m and its bottom at the origin. From the top, three balls are let go from rest at once. One falls down the diameter; the other two run down straight chords to the circle, one 30° from the vertical and one 60°. The steeper the chord, the longer it is. Which ball reaches the circle first?

### The calculator's answer

Down a chord at θ from the vertical, the acceleration is g cos θ, along the chord. The scene gives this acceleration outright. Galileo builds his inclined planes on one assumption: a body reaches the same speed down planes of the same height, whatever their slope. From it, the acceleration along a plane is to free fall's as the plane's height is to its length, here cos θ: the speed gained over a length L and height h is √(2aL) = √(2gh), so a = g·h/L. Why an incline gives exactly that (the chord pushes back on the ball) is a question of cause, and causes belong to Tier 2.

The chord from the top at θ is 19.6 cos θ long, since the angle in a semicircle is a right angle. From rest the distance is ½at², so 19.6 cos θ = ½ × 9.8 cos θ × t². The cos θ cancels: t² = 2 × 19.6 / 9.8 = 4, and every chord takes t = 2 s, the diameter (θ = 0) too.

As vectors, the 30° chord's acceleration is `polar(9.8 cos 30°, −60°)` = (4.2435, −7.35) m/s², and the 60° chord's is `polar(9.8 cos 60°, −30°)` = (4.2435, −2.45) m/s². From rest, x = x₀ + ½at²: one fixed direction times a growing number, a straight line along a. The balls end at (0, 0), (8.487, 4.9) and (8.487, 14.7) m, all on the circle, moving at 19.6, 16.974 and 9.8 m/s.

### In the scene

A flat scene, x along and y up. Three balls start at (0, 19.6) m, at rest, and are stepped every 1 ms. Down the diameter has a = (0, −9.8) m/s². Chord 30 degrees from the vertical and Chord 60 degrees from the vertical have the accelerations above. Each has a watch for the height where its chord meets the circle: y = 0, 4.9 and 14.7 m. The scene stops at the last. The circle is not a body, so it is not drawn. The strobe marks every half second.

### Look

At t = 1 s, the diameter ball is at (0, 14.7049 ± 0.005) m, where ± 0.0049 m is its range. The calculator's is (0, 14.7) m. The chords' balls are at (2.1196 ± 0.0022, 15.9287 ± 0.0037) and (2.1196 ± 0.0022, 18.3762 ± 0.0013) m, the calculator's (2.1218, 15.925) and (2.1218, 18.375) m. Each has gone a quarter of its chord. Euler is behind the calculator by the same 0.1% on all three, since from rest it moves ½at(t − dt). The calculator's three points are each 2.45 m from (0, 17.15) m: the balls lie on a circle 4.9 m across, hanging from the top.

At t = 2.001 s, all three ends are events, noticed in the same step. The window of each runs from 1.999 s to 2.002 s and holds the calculator's 2 s, so all three events are validated. Over it, the diameter ball is between −0.0392 and 0.0392 m up. The 30° ball is between 8.4701 and 8.5040 m along and between 4.8706 and 4.9294 m up. The 60° ball is between 8.4701 and 8.5040 m along and between 14.6902 and 14.7098 m up. Each holds its chord's end. The scene stops.

### What it shows

Galileo's theorem of chords: the times of descent along all chords from the top of a vertical circle are equal. A steeper chord is longer, and its acceleration is larger in the same proportion. It also shows that from rest, under a constant acceleration, a body moves in a straight line along it, whatever its direction: two components, one straight path. In the calculator, at every moment the three balls lie on one circle through the top, ½gt² across. The strobe marks show it every half second.

### Try

Add a fourth ball on a chord 45° from the vertical, with a = `polar(9.8 cos 45°, −45°)`, and watch for y = 9.8 m. It reaches the circle at its widest point, (9.8, 9.8) m, also at 2 s (its window is 1.999 s to 2.002 s). Then make the circle four times as tall: the top at (0, 78.4) m, the chords' ends at y = 19.6 and 58.8 m. Every ball now takes twice as long, 4 s.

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
