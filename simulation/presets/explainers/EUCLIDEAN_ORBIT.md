**The question.** A moon is set circling a planet 10 m out. Before the same moon is put in a space whose distance is measured another way, what does it do in ordinary space?

**The calculator's answer.** In Euclidean space the force law, G M m / r² toward the planet, and the gradient of the potential energy, −∇(−G M m / r), are the same force: F = −∇U. At 10 m, G M / r² = 0.66743 m/s², and a speed of √(G M / r) = **2.58347 m/s** keeps the moon on a circle, once every 2π r / v = **24.32 s**. The moon's energy is ½ m v² − G M m / r = 3.33716 − 6.67430 = **−3.33716 J**; its angular momentum about the origin, r m v = **25.8346 kg m²/s**. Both are kept: the potential depends on the distance alone, so turning the whole scene changes nothing (angular momentum), and nothing in the law changes with time (energy). Under gravitation the scene follows no calculator; the ranges are the World's estimates (A5.6), and the Environment panel's Laws table checks the three totals at every step (A5.16).

**In the scene.** A flat scene, Euclidean space, gravitation in the potential formulation. A 1 kg **Moon** starts at (6, 8) m, 10 m from a 10¹² kg **Planet** at the origin, moving at (−2.06677, 1.55008) m/s: 2.58347 m/s, √(G M / 10 m), at right angles to the line between them, the speed of a circle in Euclidean space. Both bodies are free and pull each other by gravitation, stepped every 5 ms under *Velocity Verlet* for 12.16 s, half a turn of the circle. The run stops there to stay within two minutes of computing (decision 6 of docs/plans/decisions.md): each step carries the World's estimate of its error, and the full 73 s takes about thirteen minutes; Try gives what it shows.

**Look.**

*Throughout.* The moon stays between 9.9996 and 10.0005 m from the origin: a circle. The planet sways by less than a nanometre.

*t = 12.16.* Half a turn, the moon at (−6.00072 ± 0.0042, −7.99942 ± 0.0015) m, opposite its start. The energy is −3.33716 ± 0.0084 J and the angular momentum 25.8346 ± 0.021 kg m²/s, each within its range of its start. The Laws table reads *kept* three times.

**What it shows.** In Euclidean space it makes no difference whether the force is the cause or the gradient of a potential: they are the same force, and every law holds. The next two presets change one thing, the metric, and the two formulations part.

**Try.** Set the stop to 73 s: three turns, closed every 24.32 s, the moon at (5.92, 8.06) m, the energy −3.33716 J and the angular momentum 25.83464 kg m²/s, each within its range of its start. In the Environment panel switch gravitation to *a force* before running: the run is the same to the last digit shown. Then choose *Manhattan* under Space: see the two presets that follow.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.set_formulation("gravitation", "potential")
scene.add_body(
    "Planet",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1e12", KILOGRAM),
)
scene.add_body(
    "Moon",
    x=Vector2(decimal("6", METRE), decimal("8", METRE)),
    v=Vector2(decimal("-2.06677", METRE_PER_SECOND), decimal("1.55008", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("12.16", SECOND))
```

**Sources.** E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen* (1918), 235–257: each symmetry of a law of motion keeps a quantity; J. R. Taylor, *Classical Mechanics* (University Science Books, 2005), §4.2 (when a force has a potential: its curl is zero) and §7.8 (conservation laws and symmetry); E. F. Krause, *Taxicab Geometry* (Dover, 1986), ch. 1; MIT 8.01 Fall 1999 (Lewin), Lecture 14 (orbits).
