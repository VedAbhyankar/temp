**The question.** A body let go from rest above the ground is not at rest among the stars: it carries the ground's eastward motion, which is larger at the height it started from than at the bottom. In 1831 and 1832 Ferdinand Reich dropped balls down a mine shaft near Freiberg, 158.5 m deep, 106 times, and found them landing east of the plumb line. In 1902 and 1903 Edwin Hall dropped balls 23 m at Harvard, 948 times, to settle a dispute over a southward drift. How far east does the theory put each ball, with no Coriolis force typed?

**The calculator's answer.** To first order a body let go at rest from a height h lands east of the plumb line by (2√2/3) Ω cos φ_a h^(3/2)/√g, equal to (1/3) Ω cos φ_a g t³ with t = √(2h/g): Coriolis's force 2 m Ω × v on a velocity that grows as g t. With Ω = 7.292115 × 10⁻⁵ rad/s and g = G M/R² = 9.8202 m/s², Freiberg at 50.92° N (cos φ_a = 0.63084, an input: the shaft's own latitude is not read) and h = 158.5 m give 27.598 mm in t = 5.6856 s. Harvard at 42.38° N (an input) and h = 23 m give 1.7876 mm in t = 2.1664 s. The planet is a sphere (A5.27, A10.12).

**In the scene.** The catalogue's eastward fall (x east, y up, z north of the point below the top, A5.30) on the turning Earth, twice: "Reich's ball" from y = 158.5 m at latitude 50.92° N, "Hall's ball" from y = 23 m at 42.38° N. The scene's planet stands at Freiberg's latitude, and Hall's system carries its own latitude in its parameters. Both are let go at rest and stepped by RK4 every 5 ms to 5.8 s. A ball's landing is the step where y passes 0, interpolated between the two steps (`landing` in `simulation/presets/tier10_history.py`). The shaft's walls, the air and the ball's size are left out: the drop is in a vacuum. The depths are the summaries' (`datasets/eastward_fall.py`); neither Reich's book nor Hall's papers were read.

**Look.**

*t = 1.* Reich's ball is at y = 153.5969 m, x = 150.26 μm east and falling at 9.80622 m/s. Hall's ball is at y = 18.0992 m, x = 175.99 μm.

*t = 2.* Reich: y = 138.8876 m, x = 1.2021 mm. Hall: y = 3.3968 m, x = 1.4079 mm. The eastward deflection grows as t³: 8 times Reich's 150.26 μm at t = 1 is 1.2021 mm.

*t = 3.* Reich: y = 114.3719 m, x = 4.0571 mm. Hall's ball has passed the ground, at y = −21.11 m: it landed at 2.1664 s.

*t = 4.* Reich: y = 80.0500 m, x = 9.6169 mm, falling at 39.2252 m/s.

*t = 5.* Reich: y = 35.9215 m, x = 18.7830 mm.

*t = 5.686.* Reich's ball reaches y = 0: x = 27.6176 mm east. The first-order value is 27.598 mm, 0.07% below the run. Hall's ball at its landing, 2.1664 s: x = 1.7893 mm; the first-order value is 1.7876 mm, 0.1% below. The closed form takes g = G M/R²; along the plumb line the pull is smaller by the centrifugal share, 0.14% at Freiberg and 0.19% at Harvard, which raises the deflection by half of that.

*Southward.* At landing z = −268.157 mm for Reich's ball: the ball falls along the plumb line, which leans from the sphere's radius by δ = 0.09693° (A10.12), h tan δ = 268.137 mm. Measured from the plumb line the ball lands 0.020 mm south of it. Hall's: z = −39.569 mm, 0.0004 mm from the plumb line.

The Evidence panel sets the east deflections beside the summaries' means: 27.6176 mm beside Reich's 28.4 mm, and 1.7893 mm beside Hall's 1.5 mm. Neither summary prints an uncertainty that can be used, so each verdict is undecided.

**What it shows.** Coriolis's force comes out of L in the ground's coordinates, and it predicts the east deflection of both falls: 27.6 mm and 1.79 mm. The summaries disagree among themselves: Reich's mean is 28.4 mm in two of them, 28.3, 27.5 and 27.4 mm in the others; Hall's is 1.5 mm in one and 1.49 ± 0.05 mm in a table that gives 1.78 mm as the predicted value, which the run reproduces. If that table's σ is a standard uncertainty, the run sits near 6σ above Hall's mean; the table's authors say the error given for Reich is probably ten times too small. Reich's 4.4 mm southward drift stands beside a run that gives 0.02 mm: the first-order theory has no cause of it, and the summaries call it unexplained. The preset sets the deflections beside the record and leaves the verdict to the sources to be read (docs/sources/TO_READ.md, D10.24).

**Try.** Set the latitude of Hall's ball to 50.92°: the deflection scales as cos φ_a, so 1.7893 mm becomes 1.7893 × 0.63084/0.73873 = 1.528 mm to first order. Let a ball go from 20 m at Paris: 1.2923 mm (`tests/test_tier10_frames.py`). Stop the Earth turning: `set_planet("earth")` refuses the eastward fall, which stands on a turning ground (A5.30).

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.005", SECOND))
scene.set_planet("earth", turning=True, latitude=decimal("0.8887216551155126", DIMENSIONLESS))
reich = ([decimal("0", METRE), decimal("158.5", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 3)
scene.add_lagrangian_system("Reich's ball", "eastward fall", reich,
                            {"latitude": decimal("0.8887216551155126", DIMENSIONLESS)})
hall = ([decimal("0", METRE), decimal("23", METRE), decimal("0", METRE)], [0.0 * METRE_PER_SECOND] * 3)
scene.add_lagrangian_system("Hall's ball", "eastward fall", hall,
                            {"latitude": decimal("0.7396705369951969", DIMENSIONLESS)})
for name in ("Reich's ball", "Hall's ball"):
    scene.set_system_integrator(name, "rk4")
scene.stop_at_time(decimal("5.8", SECOND))
```

**Sources.** F. Reich, *Fallversuche über die Umdrehung der Erde* (Freiberg, 1832), unread; E. H. Hall, "Do falling bodies move south?", Physical Review 17, 179 (1903), and "Experiments on the deviations of falling bodies", Proc. Am. Acad. 39, 339 (1904), unread; the figures are those of search summaries of encyclopaedias and a 2017 table (`datasets/eastward_fall.py`, D10.24). Newton and Hooke's debate of 1679 on the eastward displacement of a falling body is the theory's beginning. The same fall at 20 m is in `tests/test_tier10_frames.py`; the plumb line's latitude is explained in [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON).
