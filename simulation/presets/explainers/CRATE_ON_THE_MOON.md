**The question.** On the Moon a 10 kg crate weighs a sixth of what it weighs on Earth. Is it any easier to get moving? Push it level with 50 N while it drops from 5 m, beside a crate that is only dropped. There is no ground in Tier 2 to rest it on, so both fall as they go.

**The calculator's answer.** The Moon's real pull is G M / r² toward its centre: with its G M, 4.9028001 × 10¹² m³/s², and its mean radius, 1737.4 km, it is **1.62422 m/s²** at the ground and 1.62421 m/s² 5 m up, the 1.62 m/s² of NASA's Moon fact sheet. So the crate's weight is 10 × 1.62421 = **16.2421 N**, against 98.2 N on the Earth. Its mass is 10 kg on both. The push acts on the mass, and the weight plays no part in it: a_x = 50/10 = **5 m/s²**, as on the Earth, so the crate reaches 5 m/s along at **t = 1 s**. Down, a_y = 16.2421/10 = 1.62421 m/s², and from 5 m both crates land at t = √(2 × 5/1.62421) = **2.48130 s**, the pushed one ½ × 5 × t² = **15.392 m** along, moving at (12.4065, −4.03015) m/s.

**In the scene.** A flat scene, x along and y up, stepped every 1 ms, standing on the Moon (`set_planet("moon")`): its centre 1737.4 km below the origin, so y is the height above its ground. The **Pushed crate**, 10 kg, starts at rest at (0, 5) m, with a force "push" of (50, 0) N that lasts through the whole run; the **Dropped crate**, 10 kg, at rest beside it, has no named force. Three watches ask when the pushed crate reaches v_x = 5 m/s and when each reaches y = 0; the scene stops at the dropped crate's landing. The Moon does not turn here (A5.27). Turning once a sidereal month, it would add at most Ω² r + 2 Ω |v| = 8.18 × 10⁻⁵ m/s² to a body's acceleration, 50 parts in a million of its pull, at 13 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 0.* Each crate's weight reads (0, −16.2421) N. The pushed crate's net force is (50, −16.2421) N and its acceleration (5, −1.62421) m/s²; the dropped crate's acceleration is (0, −1.62421) m/s².

*t = 1.001.* The pushed crate's 5 m/s is noticed, an event. Its window runs from 1.000 s to 1.001 s and holds the calculator's 1 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the crate is between 2.495 and 2.505 m along and between 4.18627 and 4.18952 m up, which holds (2.5, 4.1879) m.

*t = 2.* Both crates are at 1.7532 ± 0.0016 m up, against the calculator's 1.75158 m: the push along changes the fall by 4 × 10⁻¹¹ m at most over the whole run, as the pull 10 m along points down less by parts in 10¹¹. The pushed one is at 9.995 ± 0.005 m along, the calculator's 10 m, moving at 9.99999 m/s along: 10 m along, the Moon's pull leans back toward its centre by x/R of itself, 9.3 µm/s², and has taken 6 µm/s from it.

*t = 2.482.* Both landings are noticed in the same step. Each window, 2.481 s to 2.483 s, holds 2.48130 s: **validated**. Over it the pushed crate is between 15.3760 and 15.4132 m along, which holds 15.3921 m. The scene stops.

**What it shows.** Mass is not weight. Weight is the pull of a planet on a mass, m g, and changes from world to world; mass is how hard the body is to speed up, and goes wherever the body goes. The Moon makes the crate lighter to hold up but no easier to get moving: the same push gives the same 5 m/s² along. (In MIT 8.01's Lecture 7, "weight" is what a scale reads, the push of the floor; Tier 2 has no floor, so here weight means the planet's pull, m g.)

**Try.** Stand the scene on the Earth (`set_planet("earth")`): the crate now weighs 98.2021 N and both land at 1.00911 s, the pushed one 2.546 m along, and still it reaches 5 m/s along at 1 s.

Measured. The Evidence panel sets the Moon's pull in this scene beside Apollo 17's gravimeter. A gravimeter carried on the lunar rover read the change of gravity from station to station across the Taurus-Littrow valley, and tied to a known value on the Earth it gave 162 694.6 milligals at the lunar module's site, 1.626946 m/s², with "an uncertainty of ±5 mgal" ascribed to it, 5 × 10⁻⁵ m/s², read here as a standard uncertainty (Talwani and others, chapter 13 of the Apollo 17 Preliminary Science Report, NASA SP-330, 1973). The scene's pull is G M/r² for the Moon's measured G M and mean radius, 1.62421 m/s². The valley lies 2626.1 ± 4.9 m below that sphere: its floor is 1,734,773.9 m from the Moon's centre of mass at the lunar module (Haase and others, *Earth and Space Science* 6, 2019, Table 3, the radius from a terrain model tied to laser altimetry, 3σ from the paper's two stated accuracies, 1 m and 1.3 m). The report's own free-air gradient, 2 g/r = 0.19 mgal/m (the formula's value to two digits, so within half a unit of the last digit), carries the pull down: 1.62421 m/s² plus 0.19 mgal/m over 2626.1 m gives 1.62921 m/s². The range, 1.62902 to 1.62939 m/s², holds the radius's 3σ, the gradient's rounding, the terms of the inverse-square law beyond the gradient's first order (g x² (3 − 2x)/(1 − x)² for x the depth over the radius, 1.1 × 10⁻⁵ m/s²) and the planet's turning left out. The measurement lies 2.26 × 10⁻³ m/s² below the nominal pull, 45.2σ from the nominal value and at least 41.5σ from every value the range allows: disagrees. The 0.14 percent between them is what a sphere leaves out: the Moon's mass anomalies and its flattening, which the scene's single G M at a centre does not hold (A5.27). The weight in the first paragraph, 16.24 N for 10 kg, is this pull; the measured pull would make it 16.27 N.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("moon")
pushed = scene.add_body(
    "Pushed crate",
    x=Vector2(0.0 * METRE, decimal("5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("10", KILOGRAM),
)
scene.set_force(pushed.id, "push", Vector2(decimal("50", NEWTON), 0.0 * NEWTON))
dropped = scene.add_body(
    "Dropped crate",
    x=Vector2(0.0 * METRE, decimal("5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("10", KILOGRAM),
)
scene.watch_velocity(pushed.id, decimal("5", METRE_PER_SECOND), axis=0)
scene.watch_position(pushed.id, 0.0 * METRE, axis=1)
scene.stop_when(scene.watch_position(dropped.id, 0.0 * METRE, axis=1))
```

**Sources.** NASA NSSDC, *Moon Fact Sheet* (nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html: volumetric mean radius 1737.4 km, surface gravity 1.62 m/s²), the Moon's G M as measured by the GRAIL mission; MIT 8.01 Fall 1999 (Lewin), Lecture 7, "Weight, Perceived Gravity, and Weightlessness"; Shiffman, *The Nature of Code*, Chapter 2, "Forces" ("Weight vs. Mass": weight "is technically the force of gravity on an object").
