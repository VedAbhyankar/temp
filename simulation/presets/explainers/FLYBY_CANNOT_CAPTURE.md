### The question

A body arrives at the Earth from far away, the two alone in space. Can the Earth's pull catch it and keep it in orbit?

### The calculator's answer

No. With the two bodies alone, three readings stay at their start for the whole flight (A5.51). Take r and v as the visitor's place and velocity relative to the Earth, and μ = G (M + m):

- the energy per unit reduced mass, ε = v·v/2 − μ/|r|;
- the angular momentum per unit reduced mass, h = r × v (in a plane, the third-axis component of a vector at right angles to the plane);
- the eccentricity vector, e = (v × h)/μ − r/|r|.

At the start r = (−3 × 10⁸, 10⁸) m and v = (2000, 0) m/s, so ε = 2000²/2 − μ/(3.162 × 10⁸ m) = 739 515 J/kg and h = −2 × 10¹¹ m²/s. The three are tied by |e|² = 1 + 2 ε h²/μ², which gives |e| = 1.171477. A conic of eccentricity above 1 is a hyperbola: ε > 0 means the visitor still moves at least √(2ε) = 1216.2 m/s at any distance, however far, so it never turns back. Its nearest point is p/(1 + e) = 46 213 km from the Earth's centre, with p = h²/μ = 100 351 km, and its path turns through 2 arcsin(1/e) = 117.2°. The full derivation is in docs/notes/tier_notes/tier5.md, "Capture into orbit".

### In the scene

Stepped every 240 s under velocity Verlet, with gravitation between the bodies. The Earth is given by its G M, 3.986004418 × 10¹⁴ m³/s², and starts at rest at the origin; the visitor, 1000 kg, starts 3 × 10⁸ m to the left and 10⁸ m up, moving right at 2000 m/s. The scene stops at 320 000 s. The Show menu's Orbit item (the vector bar's "e, h") draws the eccentricity vector from the Earth and h at the visitor.

### Look

At the start: ε = 739 515 J/kg, |e| = 1.17148, e = (0.948683, 0.687283), pointing 35.9° above the x axis toward the nearest point.

At t = 168 000 s, past the nearest point, 110 290 km out: ε = 739 528 ± 330 J/kg, |e| = 1.17148 ± 0.00066.

At the stop, 414 432 km out and leaving: ε = 739 514 ± 120 J/kg, |e| = 1.17148 ± 0.0008, e = (0.94865, 0.68733) ± 0.00037, h = −2 × 10¹¹ m²/s. Every reading holds its start within its range: the arrow of e stands still all through the flight while the visitor swings past it. The ranges are the World's estimate of its truncation, from runs at half and a quarter of the step (A5.6).

### What it shows

Energy and angular momentum, both conserved with two bodies alone, fix the conic from the first instant: its size by ε, its shape by ε and h together, its orientation by e. A body that arrives from far away has ε ≥ 0, and keeps it, so it leaves again. A bound orbit is an ellipse from its first instant; it does not settle into one. Capture needs a third body to take up the energy (THREE_BODY_CAPTURE) or a loss to heat (CAPTURE_BY_DRAG).

### Try

Lower the visitor's start speed to 1500 m/s: ε = 1500²/2 − 1 260 485 = −135 485 J/kg, below zero. That body was never arriving from far away: it was already bound, on an ellipse of |e| < 1, and it comes back.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("240", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    gm=EARTH_GM,
    radius=EARTH_RADIUS,
)
scene.add_body(
    "Visitor",
    x=Vector2(decimal("-3e8", METRE), decimal("1e8", METRE)),
    v=Vector2(decimal("2000", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
scene.stop_at_time(decimal("320000", SECOND))
```

### Sources

H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed. (Addison-Wesley, 2002), §3.7 (the Kepler problem and its conics) and §3.9 (the Laplace–Runge–Lenz vector); MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws, elliptical orbits); J. Chazy, "Sur l'allure finale du mouvement dans le problème des trois corps", *Ann. Sci. École Norm. Sup.* 39, 29 (1922), the classification of final motions.
