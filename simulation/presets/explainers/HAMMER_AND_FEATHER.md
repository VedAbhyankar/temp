**The question.** On 2 August 1971, standing on the Moon at the end of the Apollo 15 mission, David Scott held out a geological hammer and a falcon's feather and let them go together. On the Earth the feather would drift down long after the hammer had landed. On the airless Moon, which lands first? And if he had dropped a 6 t elephant beside them?

**The calculator's answer.** The Moon pulls each body with a force in proportion to its mass, F = m g, where g is the Moon's pull per kilogram at its surface, G M / R² = **1.62422 m/s²** for the Moon's geocentric constant 4.9028 × 10¹² m³/s² and radius 1737.4 km. Each body resists with the same mass, so its acceleration is a = F/m = g, and the mass cancels. All three fall the 1.6 m in t = √(2 × 1.6/1.62422) = **1.40363 s**, landing at **2.2799 m/s**. Their weights differ by a factor of two hundred thousand: 2.144 N on the 1.32 kg hammer, 0.0487 N on the 0.03 kg feather, 9745 N on the elephant.

**In the scene.** A flat scene standing on the Moon, its real pull, G M / r² toward its centre 1737.4 km below the origin (`set_planet("moon")`, A5.27), stepped every millisecond by forward Euler. The **Hammer** (1.32 kg), the **Feather** (0.03 kg) and the **Elephant** (6000 kg) start at rest 1.6 m up, side by side. A watch asks when each reaches the ground, y = 0; the scene stops at 1.5 s.

**Look.**

*t = 0.* The Inspector reads the weights: hammer (0, −2.14396) N, feather (0, −0.0487265) N, elephant (0, −9745.3) N; the feather and the elephant, off the line to the Moon's centre, are pulled very slightly toward it along x as well, 8.4 × 10⁻⁹ N and 0.017 N.

*t = 0.5.* All three read 1.39738 ± 0.00041 m up, moving at −0.812108 m/s, accelerating at −1.62422 m/s² (the calculator: 1.39697 m). The heights agree to every printed digit.

*t = 1.405.* All three landings are noticed in one step, each window from 1.403 to 1.405 s holding the calculator's 1.40363 s, each **validated**; each body over its window lies within 0.0003 ± 0.0034 m of the ground, falling at 2.2804 ± 0.0016 m/s.

**What it shows.** Galileo's result, derived: every body falls alike because the mass that a pull acts on, its *gravitational mass*, is the mass that resists the pull, its *inertial mass*. Nothing in Newton's laws requires the two to be equal; it is an experimental fact, which Newton tested with pendulums of different materials and which the MICROSCOPE satellite confirmed in 2022 to about one part in 10¹⁵. Scott's drop was its most famous test. Had the feather's gravitational mass been 1% larger than its inertial mass, it would have reached the ground 0.007 s before the hammer.

**Try.** Give the feather a named force of (0, −0.000487) N, 1% of its weight, as if its gravitational mass were 1% larger: it lands at 1.39666 s, 7 ms before the hammer. Move the scene to the Earth with `scene.set_planet("earth")` in place of the Moon: all three land together again, at 0.57086 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("moon")
for name, along, mass in (
    ("Hammer", "0", "1.32"),
    ("Feather", "0.3", "0.03"),
    ("Elephant", "3", "6000"),
):
    body = scene.add_body(
        name,
        x=Vector2(decimal(along, METRE), decimal("1.6", METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal(mass, KILOGRAM),
    )
    scene.watch_position(body.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("1.5", SECOND))
```

**Sources.** NASA NSSDC, "The Apollo 15 Hammer-Feather Drop" (nssdc.gsfc.nasa.gov/planetary/lunar/apollo_15_feather_drop.html): the 1.32 kg hammer and the 0.03 kg falcon feather; NASA NSSDC, *Moon Fact Sheet*; MIT 8.01 Fall 1999 (Lewin), Lecture 6 (the gravitational force m g, ten times larger on ten times the mass); *Principia* (1687), Definition I (mass known by weight, by experiments on pendulums).
