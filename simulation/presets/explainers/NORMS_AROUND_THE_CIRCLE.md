### The question

Seven bodies leave the origin at 10 m/s, each on its own heading from 0 to 90 degrees. Where are they at 1 s, and how long is each velocity? The length of a velocity is its norm, and a norm can be chosen. Does the choice change the answer?

### The calculator's answer

A body with v = 10 (cos θ, sin θ) m/s and no acceleration stands at x = 10 t (cos θ, sin θ) m. At t = 1 s it is 10 m from the origin on its heading, whatever the heading. Its speed in Euclid's norm, the square root of v · v (A1.3, A1.26), is 10 m/s for every θ. In the taxicab norm, the sum of the absolute components, the same velocity reads 10 (|cos θ| + |sin θ|) m/s: 10, 12.2474, 13.6603, 14.1421, 13.6603, 12.2474 and 10 m/s for θ = 0, 15, 30, 45, 60, 75 and 90 degrees. In the max norm, the larger absolute component, it reads 10 max(|cos θ|, |sin θ|) m/s: 10, 9.6593, 8.6603, 7.0711, 8.6603, 9.6593 and 10 m/s.

### In the scene

A plane of two axes, stepped every 10 ms. Seven bodies sit at the origin with `polar(10 m/s, θ)` and no acceleration. Each body reports its speed through the scene's norm. The scene is in our universe, where the norm is Euclid's (A1.26 at its own value), and it stops at 1 s.

### Look

At t = 0 the seven arrows start from one point, each 10 m/s long on its heading. The arrows are the same length. Look at their angles, which run from the horizontal to the vertical in 15-degree steps.

At t = 1 s the bodies stand at (10, 0), (9.659, 2.588), (8.660, 5.000), (7.071, 7.071), (5.000, 8.660), (2.588, 9.659) and (0, 10) m. Their places lie on one circle of radius 10 m: the calculator and the simulation agree to 1e-13 m.

At t = 1 s the speed of each body reads 10.000 m/s in Euclid's norm, at every heading. The length of the velocity at 45 degrees is 10.000 m/s (7.07107, 7.07107 m/s by its components). A taxicab reading of the same velocity would give 14.1421 m/s at 45 degrees, and a max reading 7.0711 m/s.

### What it shows

Plotted against the heading, the speed is a circle of radius 10 m/s under Euclid's norm, the same at every angle. Under the taxicab norm it is a diamond, reaching 14.14 m/s at 45 degrees and 10 m/s on the axes. Under the max norm it is a square, reaching only 7.07 m/s at 45 degrees. Each picture is a unit circle of its norm, scaled by 10.

The energy shows what the choice costs. The kinetic energy ½ m |v|^2 is read by the norm, so a body whose velocity turns at a steady speed changes its energy under the taxicab or max norm. The work-energy theorem, d(½ m v · v)/dt = F · v, holds for the dot product, which is Euclid's, so with Euclid's norm the energy is kept and with another norm it is not. The demonstration with a mass is Tier 2's.

### Try

Bend A1.26 to the taxicab norm (`bend A1.26 manhattan`): the readings of speed change to 14.1421 m/s at 45 degrees and 10 m/s at 0 and 90 degrees, while the places stay where they are, since distances keep Euclid's metric (A1.3).

Bend A1.26 to the max norm (`bend A1.26 chebyshev`): the 45-degree body reads 7.0711 m/s and the 15-degree body reads 9.6593 m/s.

Set the heading to 60 degrees and read the speed under each norm: 10 m/s, 13.6603 m/s and 8.6603 m/s.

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
