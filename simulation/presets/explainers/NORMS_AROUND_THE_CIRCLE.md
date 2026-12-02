### The question

Seven bodies leave the origin at 10 m/s on headings from 0° to 90°. Where are they at 1 s, and how long is each velocity? A norm, the length of a vector, can be chosen. Does the choice change the answer?

### The calculator's answer

With v = 10 (cos θ, sin θ) m/s and no acceleration, each body is 10 m from the origin on its heading at 1 s. Its speed in Euclid's norm, √(v · v), is 10 m/s at every heading (A1.26). The taxicab norm, |v_x| + |v_y|, reads 10 (|cos θ| + |sin θ|): 10 m/s on the axes, 14.14 m/s at 45°. The max norm, max(|v_x|, |v_y|), reads 7.07 m/s at 45°.

### In the scene

Seven bodies at the origin, launched by `polar(10 m/s, θ)` at 0°, 15°, …, 90°, in our universe's Euclidean norm. The run stops at 1 s. The step is 10 ms.

### Look

At t = 0 s, seven arrows of one length fan out from one point in steps of 15°.

At t = 1 s, the bodies stand on one circle of radius 10 m: (10, 0), (9.66, 2.59), (8.66, 5.00), (7.07, 7.07), (5.00, 8.66), (2.59, 9.66) and (0, 10) m. Each reads a speed of 10.000 m/s.

### What it shows

Plotted against heading, Euclid's speed is a circle; the taxicab speed would be a diamond, the max speed a square: each is the unit circle of its norm, scaled by 10. Euclid's norm is the one the dot product gives, so the kinetic energy ½m v · v of a body that turns at steady speed is kept only under it (Tier 2).

### Try

Bend A1.26 to manhattan: the speeds read 14.14 m/s at 45° and 10 m/s on the axes, while the places stay on the circle, since distances keep Euclid's metric (A1.3). Bend it to chebyshev: 7.07 m/s at 45°.

### Where the model stops

Our universe is Euclidean at these scales (A1.26); TAXICAB_CIRCLE and TWO_NORMS_AT_ONCE run the bent worlds.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
for heading in ("0", "15", "30", "45", "60", "75", "90"):
    scene.add_object(
        f"Heading {heading}",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=polar(decimal("10", METRE_PER_SECOND), degrees(decimal(heading, DIMENSIONLESS))),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
    )
scene.stop_at_time(decimal("1", SECOND))
```

### Sources

The norms are the metrics of A1.26 (`simulation/bends.py`, registered with the choices euclidean, manhattan and chebyshev); the places keep A1.3's Euclidean distances. The work-energy statement is the energy passage of `docs/notes/tier_notes/tier1.md`.
