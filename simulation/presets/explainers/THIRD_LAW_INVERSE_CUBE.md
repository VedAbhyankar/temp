### The question

Kepler's third law says the square of a planet's period goes as the cube of its distance: T² ∝ a³. Is that a fact about planets, or about the inverse square? This universe bends gravitation's power of r to 3 (A5.3): the pull between two bodies is G m₁ m₂ / r² × (1 m / r), Newton's at 1 m, weaker beyond. Two 1 kg moons circle a 10¹⁰ kg body, one 1 m out and one 1.25 m out, each launched at the speed of a circle in this universe. How do their periods compare?

### The calculator's answer

Gravitation between bodies has no closed form in the scene (A5.9), so the answer is worked by hand. On a circle of radius r the pull must supply the turning, m v² / r:

v² / r = G (M + m)(1 m) / r³, so v = √(G (M + m)(1 m)) / r.

With G (M + m)(1 m) = 6.6743 × 10⁻¹¹ × (10¹⁰ + 1) m⁴/s² = 0.66743001 m⁴/s², its root is 0.8169639 m²/s: the inner moon needs 0.8169639 m/s and the outer 0.6535711 m/s. Its period is the circle's length over that speed,

T = 2π r / v = 2π r² / √(G (M + m)(1 m)),

7.690937 s at 1 m and 12.017089 s at 1.25 m. The period grows as r², so r⁴ / T² is the same for every circle: a fourth power law where Kepler found a third. Their ratio is (1.25)² = 1.5625. Under the inverse square the same two circles would take times in the ratio (1.25)^(3/2) = 1.3975.

In general a pull falling as 1 / rⁿ gives v² ∝ r^(1−n) on a circle, and T = 2π r / v ∝ r^((n+1)/2): T² ∝ a³ for n = 2, a⁴ for n = 3, a⁵ for n = 4. The third law reads off the power of the force.

A circle in this universe has an energy of exactly zero: its kinetic energy ½ m v² equals G M m (1 m) / (2 r²), the depth of the potential energy −G M m (1 m) / (2 r²). So the system's energy starts at −1.68 × 10⁻⁹ J, the moons' small pull on each other.

### In the scene

Three bodies with gravitation between them, stepped by velocity Verlet at 10 ms; the scene bends A5.3 to 3 before the run and stops at 12.02 s, one turn of the outer moon.

### Look

At t = 0. The Universe panel shows A5.3 bent: the pull falls as 1 / r³. The inner moon starts at (1, 0) m, the outer at (−1.25, 0) m, both turning anticlockwise.

At t = 3.85 s, half the inner moon's period. The inner moon is at (−1.00008 ± 0.00042, −0.00358 ± 0.00084) m: across the circle, a hair past the far point, since 3.85 s is 4.5 ms after its half period. The outer moon is at (0.534911, −1.12978) m, 115.3° round from its start: 0.3204 of a turn, as 3.85 / 12.017 gives.

At t = 7.69 s. The inner moon is back at (1.00033 ± 0.0017, −0.00204 ± 0.0069) m, where it began, one period of 7.6909 s done.

At t = 12.02 s. The outer moon is back at (−1.25017 ± 0.0019, −0.00128 ± 0.0077) m, its period of 12.017 s done, and the inner moon has gone 1.5629 turns, to (−0.925665 ± 0.018, −0.380467 ± 0.025) m, 202.6° past its start. The periods stand in the ratio 1.5625, the square of 1.25. The system's angular momentum reads 1.63393 ± 0.041 kg m²/s, its start, and its energy 7.7 × 10⁻⁹ ± 0.054 J beside its start of −1.68 × 10⁻⁹ J: both kept, as the Laws table says. The ranges have grown from 0.0004 m at 3.85 s to 0.025 m: under 1 / r³ no circle is stable, and a small change in the start grows with each turn.

### What it shows

The evidence table sets this universe's law beside the planets: each period predicted as the Earth's times (a / a_earth)², from Kepler's own distances of 1619 and from JPL's. Saturn would take 2.854 × 10⁹ s, 90.4 years, where Kepler's table gives 10 759 days 12 sixtieths (29.46 years): 648 of the table's standard deviations away, and every planet's row disagrees. The Earth's row is the unit and is left out. Kepler's distances and periods, read through T ∝ a^((n+1)/2), say n = 2.

A universe of power 4 fails worse: T ∝ a^(5/2), and Saturn would take 101 869 days. Neither universe keeps planets at all for long: under a pull falling as 1 / r³ or faster, a moon a little slow spirals in and a little fast spirals away ([Inverse-cube gravity: the orbit spirals in](preset:INVERSE_CUBE_SPIRAL)).

### Try

Unbend A5.3 to 2. At 1 m both laws pull alike, so the inner moon still circles, now in 2π √(1 m³ / G M) = 7.691 s. The outer moon at 0.6536 m/s is slower than the inverse square's circle there, √(G M / 1.25 m) = 0.73072 m/s, and falls in on an ellipse of semi-major axis 1 / (2 / 1.25 m − v² / G M) = 1.0417 m, with a period of 2π √(a³ / G M) = 8.18 s. Bend A5.3 to 4 and set the outer moon to 0.584573 m/s, the circle's speed there, √(G M) (1 m) / r^(3/2): its period becomes 2π r^(5/2) / 0.8169639 = 13.44 s, against 12.02 s in the inverse cube and 10.75 s, 7.691 × 1.25^(3/2), in our universe.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.bend("A5.3", 3)
scene.add_body(
    "Heavy body",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e10", KILOGRAM),
)
scene.add_body(
    "Inner moon",
    x=Vector2(decimal("1", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.8169639", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.add_body(
    "Outer moon",
    x=Vector2(decimal("-1.25", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("-0.6535711", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("12.02", SECOND))
```

### Sources

J. Kepler, Harmonices mundi (1619), Book V, chapters 3 and 4; JPL, Approximate Positions of the Planets, Table 1; MIT 8.01 Fall 1999 (Lewin), Lecture 14 (Kepler's laws); P. Ehrenfest, Proc. KNAW Amsterdam 20 (1918), 200; docs/notes/UNIVERSES.md for the bend.
