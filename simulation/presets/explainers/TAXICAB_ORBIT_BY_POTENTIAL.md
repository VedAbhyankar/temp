**The question.** Measure distance as a taxi drives, |Δx| + |Δy|, and let the potential energy be the fundamental thing: U = −G M m / (|Δx| + |Δy|), the force its negative gradient, F = −∇U. What does the moon do, and which laws hold?

**The calculator's answer.** The places of equal potential are no longer circles round the planet but diamonds, squares standing on a corner. The force −∇U is at right angles to the diamond's side, so it points along (±1, ±1) and misses the planet: from (6, 8) it pulls along (−1, −1), 8° off the line to the planet. A force off that line has a torque about the planet, so **angular momentum is not kept**: taxicab space looks different turned through 30°, and Noether's theorem ties angular momentum to that symmetry. But the force is still the gradient of an energy, so **energy is kept**: −1.43021 J, the kinetic 3.33716 J plus −G M m / 14 m = −4.76736 J, the taxicab distance from (6, 8) being 14 m. No calculator follows two pulling bodies (A5.9).

**In the scene.** A flat scene, Manhattan space, gravitation in the potential formulation. A 1 kg **Moon** starts at (6, 8) m, 10 m from a 10¹² kg **Planet** at the origin, moving at (−2.06677, 1.55008) m/s: 2.58347 m/s, √(G M / 10 m), at right angles to the line between them, the speed of a circle in Euclidean space. Both bodies are free and pull each other by gravitation, stepped every 5 ms under *Velocity Verlet* for 16 s, two thirds of a turn of the Euclidean circle. The run stops there to stay within two minutes of computing (decision 6 of docs/plans/decisions.md): each step carries the World's estimate of its error, and the full 73 s takes about eight minutes; Try gives what it shows.

**Look.**

*t = 0.005.* After the first step the Laws table reads angular momentum *changes, as the environment allows*, from t = 0.005 s: the first step already turned it.

*t = 6.6 to 14.5.* The moon does not circle. Its angular momentum dips to 24.9 kg m²/s at t = 6.6 s and rises to 36.4 at t = 14.5 s, as the pull swings either side of the line to the planet.

*t = 16.* Weaker here than in Euclidean space (the taxicab distance is the longer), the pull has let the moon climb to 21.0 m from the planet, at (−20.85 ± 0.048, −2.597 ± 0.018) m, and it is still climbing. The energy is −1.43317 ± 0.012 J: *kept*. The angular momentum is 32.31 ± 0.12 kg m²/s.

**What it shows.** A potential guarantees energy and nothing else. Angular momentum comes from the space being the same in every direction, and taxicab space is not.

**Try.** Set the stop to 73 s, three turns of the Euclidean circle. The moon climbs to 27.0 m from the planet at about t = 33 s, a long loop with flat sides; its angular momentum reads 21.5 kg m²/s there and 35.0 at t = 50 s. At t = 66 s it is back to 10.1 m from the planet, near its start, and out again on a loop turned from the first: the orbit does not close. At t = 73 s the energy is −1.4298 ± 0.77 J, *kept*, and the ranges have grown to 0.95 m along and 1.1 m up on the moon's position: the force jumps each time the moon crosses an axis, where |Δx| or |Δy| has a corner, and the World's estimate of its error grows there. A step exactly on an axis has no force at all and is refused with the reason (A5.17). Switch to *a force* before running: TAXICAB_ORBIT_BY_FORCE, where the laws trade places. Or choose *Chebyshev*, the largest component's size: the diamonds become squares on their sides.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_metric("manhattan")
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
scene.stop_at_time(decimal("16", SECOND))
```

**Sources.** E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen* (1918), 235–257: each symmetry of a law of motion keeps a quantity; J. R. Taylor, *Classical Mechanics* (University Science Books, 2005), §4.2 (when a force has a potential: its curl is zero) and §7.8 (conservation laws and symmetry); E. F. Krause, *Taxicab Geometry* (Dover, 1986), ch. 1; MIT 8.01 Fall 1999 (Lewin), Lecture 14 (orbits).
