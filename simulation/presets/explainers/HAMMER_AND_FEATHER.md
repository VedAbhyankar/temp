**The question.** At the end of the third moonwalk of Apollo 15, on 2 August 1971, David Scott held out a geological hammer and a falcon's feather in front of the television camera and let them go together. On the Earth the feather would drift down long after the hammer had landed. On the airless Moon, which lands first? And had he dropped a 6 t elephant beside them?

**The calculator's answer.** The Moon pulls each body with a force in proportion to its mass, F = m g, where g is the Moon's pull per kilogram at its surface, G M / R² = 4.9028001 × 10¹² m³/s² / (1 737 400 m)² = **1.62422 m/s²**. Each body resists with the same mass, so its acceleration is a = F/m = g, and the mass cancels. All three fall the 1.6 m in t = √(2 × 1.6 / 1.62422) = **1.40363 s**, landing at **2.2798 m/s**. Their weights differ by a factor of two hundred thousand: 2.14396 N on the 1.32 kg hammer, 0.0487265 N on the 0.03 kg feather, 9745.3 N on the elephant.

**In the scene.** A flat scene standing on the Moon, its real pull, G M / r² toward its centre 1 737 400 m below the origin (`set_planet("moon")`, A5.27), stepped every millisecond by forward Euler. The **Hammer** (1.32 kg), the **Feather** (0.03 kg) and the **Elephant** (6000 kg) start at rest 1.6 m up, side by side. The hammer's and the feather's masses and the height are the figures of the mission's report; the elephant is the thought experiment's. A watch asks when each reaches the ground, y = 0; the scene stops at 1.5 s.

**Look.**

*t = 0.* The Inspector reads the weights: hammer (0, −2.14396) N, feather (0, −0.0487265) N, elephant (0, −9745.3) N. The feather and the elephant, off the line to the Moon's centre, are pulled very slightly toward it along x as well: 8.4 × 10⁻⁹ N and 0.017 N.

*t = 0.5.* All three read 1.39738 ± 0.00041 m up, moving at −0.812108 m/s (the calculator: 1.39697 m). The heights agree to every printed digit.

*t = 1.405.* All three landings are noticed in one step, each window from 1.403 to 1.405 s holding the calculator's 1.40363 s, each **validated**. Each body over its window lies within 0.0003 ± 0.0034 m of the ground, falling at 2.2804 ± 0.0016 m/s.

**What it shows.** Galileo's result, derived: every body falls alike because the mass that a pull acts on, its *gravitational mass*, is the mass that resists the pull, its *inertial mass* (A2.7). Nothing in Newton's laws requires the two to be equal; it is an experimental fact. The report of the mission says it plainly: "Within the accuracy of the simultaneous release, the objects were observed to undergo the same acceleration and strike the lunar surface simultaneously." The preset's evidence sets Newton's prediction beside the first test of it and the finest. Newton hung pendulums eleven feet long, one bob of gold and one of wood of the same weight, and found them to swing together; he wrote that he "could manifestly have discovered a difference of matter less than the thousandth part of the whole, had any such been". Read as η = 0 ± 0.001, his one standard uncertainty taken as the thousandth part he names, it **agrees** with the prediction: the two lie 1.4 × 10⁻¹³ of his standard uncertainty apart, since his pendulums could see a thousandth and the engine's η is zero to its rounding. In the engine the Eötvös ratio of the hammer and the feather, η = 2(a₁ − a₂)/(a₁ + a₂), worked out in the pull at the hammer's place, reads (1.4 ± 6.6) × 10⁻¹⁶ at the start and (0 ± 5.8) × 10⁻¹⁶ at 1.5 s: zero within its rounding at every moment. The MICROSCOPE satellite, comparing a titanium and a platinum mass falling together round the Earth, measured η = (−1.5 ± 2.3 ± 1.5) × 10⁻¹⁵, statistical and systematic, which is ± 2.75 × 10⁻¹⁵ as one standard uncertainty: the prediction lies 0.6 standard uncertainties away at the start, 0.55 at the end, and **agrees**, a statistical verdict (A0.40). Had the feather's gravitational mass been 1% larger than its inertial mass, it would have landed 7 ms before the hammer.

**Try.** Give the feather a named force of (0, −0.000487) N, 1% of its weight, as if its gravitational mass were 1% larger: it lands at 1.39667 s by the calculator, noticed at 1.398 s, 7 ms before the hammer. Move the scene to the Earth with `scene.set_planet("earth")` in place of the Moon: all three land together again, at 0.57084 s.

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

**Sources.** J. P. Allen, "Summary of Scientific Results", in NASA SP-289, *Apollo 15 Preliminary Science Report*, p. 2-11: "a 1.32-kg aluminum geological hammer", "a 0.03-kg falcon feather", "released simultaneously from approximately the same height (approximately 1.6 m)", quoted by NASA NSSDC, "The Apollo 15 Hammer-Feather Drop" (nssdc.gsfc.nasa.gov/planetary/lunar/apollo_15_feather_drop.html), which notes that 0.03 kg is too high for a feather and may be a misprint; the scene keeps the report's figure. The date: the Apollo 15 Lunar Surface Journal, ed. E. M. Jones, "The Hammer and the Feather". P. Touboul et al. (MICROSCOPE Collaboration), *Physical Review Letters* 129, 121102 (2022), the abstract. MIT 8.01 Fall 1999 (Lewin), Lecture 6 (the gravitational force m g, ten times larger on ten times the mass); *Principia* (1687), Definition I (mass known by weight, by experiments on pendulums) and Book III, Proposition VI (the pendulums of gold, silver, lead, glass, sand, common salt, wood, water and wheat).
