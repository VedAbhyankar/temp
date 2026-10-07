**The question.** The same taxicab space, but now the force is the cause, given as a law: G M m / r² along the line to the planet, r the taxicab distance. What does the moon do, and which laws hold?

**The calculator's answer.** A pull along the line to the planet has no torque about it, so **angular momentum is kept**, exactly: 25.83464 kg m²/s for good. But the strength, G M m / (|Δx| + |Δy|)², depends on the direction as well as the distance: along a diagonal the taxicab distance is √2 times the straight one, and the law's unit direction, the separation over its taxicab length, is 1/√2 long, so the pull there is 1/(2√2), about a third, of its strength along an axis at the same straight distance. Round a closed loop such a force does work, so it is the gradient of no energy (its curl is not zero) and **energy is not kept**. The Readings count −G M m / (|Δx| + |Δy|) as the potential energy, the one this space would give; the force law is not its gradient, so the sum changes. At the start the separation is (−6, −8) m, 14 m by taxi, so the unit is (−6, −8)/14, 10/14 long, and the pull is G M m / 14² × 10/14 = **0.243 N** toward the planet, against 0.667 N in Euclidean space.

**In the scene.** A flat scene, Manhattan space, gravitation in the force formulation. A 1 kg **Moon** starts at (6, 8) m, 10 m from a 10¹² kg **Planet** at the origin, moving at (−2.06677, 1.55008) m/s: 2.58347 m/s, √(G M / 10 m), at right angles to the line between them, the speed of a circle in Euclidean space. Both bodies are free and pull each other by gravitation, stepped every 5 ms under *Velocity Verlet*. The live run stops at 16 s, two thirds of a turn of the Euclidean circle, to stay within the two minutes a preset may take (decision 6 of docs/plans/decisions.md): each step carries the World's estimate of its error, and the full 73 s, three turns of the Euclidean circle, takes about nine minutes. That full run was made once and saved, with its seed and the content hash of the code that made it; the Readings' Saved run page plays it, and `python tools/run_preset.py TAXICAB_ORBIT_BY_FORCE --saved` prints it. Every reading below is the saved run's.

**Look.**

*t = 2.* The energy reading has fallen from −1.43021 to −2.352 J. The angular momentum: 25.83464 kg m²/s.

*t = 16.* The energy is −0.663 J. The moon, pulled too weakly to turn round, swings out past 26.6 m.

*t = 73.* The moon is 73.9 m from the planet at (−69.6, −24.9) m, still climbing slowly, and its energy reading −0.481 J. The angular momentum is 25.83464 kg m²/s, as at the start. The Laws table: energy *changes, as the environment allows*; momentum and angular momentum *kept*.

**What it shows.** Giving the force as a law keeps what the law's direction guarantees, angular momentum, and loses energy, which needs a potential. In taxicab space no single law keeps both: in Euclidean space, the only one of the three metrics that looks the same in every direction, one law does.

**Try.** Set the stop to 73 s and run it live: the saved readings again, to the last digit, in about nine minutes. Switch back to *a potential*: the laws trade places again. Raise the moon's speed: it climbs away for good, its angular momentum still exactly kept.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_metric("manhattan")
scene.set_gravitation(True)
scene.set_formulation("gravitation", "force")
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
