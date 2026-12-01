### The question

A probe at the Moon's distance, at rest, falls straight toward the Earth. How long does it take to fall halfway, and to reach the height of the geostationary satellites?

### The calculator's answer

A radial fall is a degenerate Kepler ellipse, squashed to a line, and has a closed form: from rest at r₀, the time to fall to r is t = √(r₀³/2GM) [√(x(1 − x)) + arccos √x], x = r/r₀. With r₀ = 384 400 km, √(r₀³/2GM) = 2.669 × 10⁵ s. Halfway, x = ½: t = 343 111 s, 3.97 days. At the geostationary radius, 42 164 km: 412 602 s, 4.78 days, moving at √(2GM(1/r − 1/r₀)) = 4103 m/s. The whole fall to the Earth's centre would take 4.85 days, and most of the speed comes in the last hours. Under gravitation the scene follows no calculator: bodies pulling one another have no closed-form motion it can check each step against, so their events are undetermined, and the ranges on their positions hold two parts: the World's estimate of its truncation, from a run at half the step (A5.6), and its proven bound on how far the run its inputs' true values make, G's range among them, can be from its own (A5.23 to A5.25). What is checked is the system: its total momentum and its mechanical energy, kinetic plus every pair's −G m₁ m₂ / r, against their start, in the Readings.

### In the scene

Stepped every 2 minutes, under *Velocity Verlet*, with gravitation. The Earth at the origin, drawn at its radius of 6371 km; the Probe, 1000 kg, at rest at (384 400 km, 0). Watches ask when it passes 192 200 km and 42 164 km; the second stops the scene.

### Look

At t = 343 200 s, the probe passes halfway, noticed within a step of the closed form's 343 111 s: undetermined, the scene following no calculator. It is moving at 1440 m/s.

At t = 412 680 s, it passes the geostationary radius, within a step of 412 602 s, moving at 4120 m/s. The system's energy has held its start to 2.4 parts in 10⁴.

### What it shows

The pull grows as 1/r², so the fall is slow for days and fast at the end: the first half of the distance takes 82% of the time. The scene's step is fixed, and is only good while the probe moves a small part of its distance in a step: the run stops at the geostationary height because below it the 2-minute step would be too coarse. An integrator whose step adapts to the motion is a later tier's.

### Try

Stop the scene instead when the probe reaches 6371 km, the Earth's surface: the energy check fails by half, a fixed step's failure near the surface.

Measured. The Evidence panel sets the probe's first minute beside Newton's moon test. In Book III, Proposition IV of the Principia Newton took the Moon's distance as 60 semi-diameters of the Earth, its revolution among the stars as 27 days 7 hours 43 minutes, and the Earth's circumference as 123 249 600 Paris feet, and found that the Moon, let go, would fall "nearly 15 1/12 Paris feet" in one minute, "or more accurately 15 feet, 1 inch, and 1 line 4/9", and that a stone falls "15 Paris feet, 1 inch, 1 line 7/9" in a second at the Earth's surface, which Huygens's seconds pendulum, "3 Paris feet, and 8 lines 1/2", gave him (the 1846 edition of Motte's translation, p. 392). Taking the Paris foot as 4500/13853 m, the Moon's fall printed is 4.90292 m and the stone's 4.90367 m, 0.75 mm apart: 3/9 of a line. Newton prints no uncertainty for his figure, but his fall goes as 1/d², so it carries his distance's error: the scatter of the five astronomers' distances, about 1 per cent, sigma 0.045 m. The row therefore sets the law at Newton's own distance, 60 of Picard's radii, 4.90848 m, beside his 4.90292 m: 0.12σ, agrees. The scene's probe, at rest 384 400 km out, falls under the Earth's pull G M/r² for 60 s: between 4.85514 m and 4.85580 m, from a nominal 4.85547 m, the pull growing as it falls and G's range counted in. It is 0.97 percent below Newton's figure, and the scene's distance is the reason: Newton's 60 semi-diameters come to 382 319 km by his own circumference, and at that distance the same law, with today's G and this Earth's mass, gives 4.90848 m, 0.11 percent above his. The test is the agreement of two falls to a line; the row compares the law at his distance with his fall, and the probe's own fall stays in the sandbox, where it differs from his by the distance.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("120", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972e24", KILOGRAM),
    radius=decimal("6371000", METRE),
)
probe = scene.add_body(
    "Probe",
    x=Vector2(decimal("3.844e8", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
scene.watch_position(probe.id, decimal("1.922e8", METRE), axis=0)
scene.stop_when(scene.watch_position(probe.id, decimal("42164000", METRE), axis=0))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 11 (Newton's law of universal gravitation); Lecture 22 (Kepler's laws, elliptical orbits, change of orbits); Hairer, Lubich and Wanner, *Geometric Numerical Integration* (2nd ed., Springer, 2006), §I.1 (the symplectic Euler method and the Störmer–Verlet scheme).
