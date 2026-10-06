**The question.** A 1 kg ball is let go 490 m up, high enough to fall for 10 s. It is stepped by forward Euler at dt = 0.1 s. Nothing but its weight acts on it, so its mechanical energy ought to stay at the 4802 J it starts with. Does the simulation keep it?

**The calculator's answer.** In the exact motion, y = 490 − 4.9t² and v = −9.8t, and ½ m v² + m g y = 4802 J at every moment. The ball reaches y = 0 at exactly 10 s, moving at 98 m/s. Forward Euler moves the position at the velocity each step begins with. Under a constant g its velocity is exact, vₙ = −g tₙ. But its position is yₙ = h − ½ g tₙ(tₙ − dt), which is above the true one by ½ g t dt. So its kinetic energy is exact, and its potential energy is too large by m g × ½ g t dt. Its energy therefore climbs by **½ m g² t dt**: 48.02 J after 10 s at dt = 0.1 s, and 0.4802 J at dt = 0.001 s.

**In the scene.** A flat scene in a uniform field, (0, −9.8) m/s², typed as an idealisation of the Earth's pull (A2.14). The scene keeps it because its subject is forward Euler's drift, which Tier 3's notes and its guide page derive exactly for a constant g. On the Earth's real pull (`set_planet("earth")`, A5.27) the same drop starts with 4811.54 J, the pull 490 m up being 9.81871 m/s², and gains 48.2035 J by 10 s: ½ m g² t dt with that pull, to 3 parts in a million. Its range there, ± 97 J, still holds the start. The uniform field is the limit of that pull near the ground: over the 490 m it leaves out at most g h²/R = 0.37 J of the ball's potential energy (A5.21). The **Ball** has a mass of 1 kg. It starts at (0, 490) m and at rest. It is stepped every 0.1 s, and the scene stops at t = 10 s. Its Compare runs it at 0.1 s and at 1 ms.

**Look.**

*t = 0.1.* The first step moved the ball at the velocity it began with, which was none. So it is still at y = 490 m, with a range of ±0.049 m that reaches the true 489.951 m. It now falls at 0.98 m/s, so it has 0.4802 J of kinetic energy, while its potential energy is still 4802 ± 0.48 J. The energy's nominal value is already 4802.4802 J.

*t = 1.* y = 485.59 ± 0.49 m, against the calculator's 485.1 m; v = 9.8 m/s, exactly. Kinetic 48.02 J, potential 4758.782 ± 4.8 J: 4806.802 ± 4.8 J together. That is 4.802 J above the start, ½ × 1 × 9.8² × 1 × 0.1.

*t = 5.* y = 369.95 ± 2.5 m against 367.5 m, falling at 49 m/s. The energy reads 4826.01 ± 24 J, 24.01 J above the start.

*t = 10.* The calculator's ball is at the ground. Euler's is still 4.9 ± 4.9 m up, falling at exactly 98 m/s. Its kinetic energy is 4802 J, all of the start's, and on top of that it still has 48.02 ± 48.02 J of potential energy that it should no longer have. The energy reads **4850.02 ± 48.02 J**: **48.02 J** over the 4802 J it started with, which the range holds at its lower end. At 1 ms steps, the Compare's second run, the ball is 0.049 ± 0.049 m up at 10 s and its energy has climbed by **0.4802 J**: a step a hundred times smaller, a drift a hundred times smaller. The scene stops.

**What it shows.** The energy diagnostic catching the integrator. The drift does not come from the physics. It shrinks in proportion to dt: 48.02 J, 24.01 J, 4.802 J and 0.4802 J at steps of 0.1, 0.05, 0.01 and 0.001 s. It also grows in proportion to t. The engine declares it: Euler's ½ g t dt goes into the position's range, and the energy's range always holds 4802 J. Reading the energy changes nothing, because it is worked out after each step and nothing in a step uses it. But an integrator that kept the energy would not need to admit an error at all. That is the spec's trigger to leave Tier 3, recorded in `tests/test_tier3_energy_drift.py`. The cure, a symplectic integrator, is Tier 5's.

**Try.** Halve the step to 0.05 s: at 10 s the drift is halved too, to 24.01 J. Or keep 0.1 s and stop at 20 s instead: the drift doubles, to 96.04 J. By then the ball is 1460.2 m below the origin, since nothing stops it at y = 0.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.1", SECOND))
scene.set_gravity(
    Vector2(0.0 * METRE_PER_SECOND_SQUARED, decimal("-9.8", METRE_PER_SECOND_SQUARED))
)
scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("490", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("10", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (conservation of mechanical energy); MIT 18.03 Spring 2010 (Mattuck), Lecture 2, "Euler's Numerical Method for y'=f(x,y)" (forward Euler's first-order error).
