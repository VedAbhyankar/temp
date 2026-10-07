### The question

In 1705 Edmond Halley set the comets of 1531, 1607 and 1682 side by side, found their orbits alike, and wrote in the Synopsis: "Unde ausim ejusdem reditum fidenter praedicere, anno scil. 1758", whence I dare predict its return with confidence, in the year 1758. His table gives the orbit of 1682 as a parabola: ascending node in Taurus 21° 16′ 30″, inclination 17° 56′, perihelion in Aquarius 2° 52′ 45″, perihelion distance 58 328 parts of the Earth's mean distance (100 000), the perihelion at London on Sept. 4, 7 h 39 m (Julian calendar), retrograde (A Synopsis of the Astronomy of Comets, London, 1705, p. 7). The periods had run 76 and 75 years by turns, and he took the next as 76 years, Jupiter holding the comet back "to the latter end of the year 1758, or the beginning of 1759" (Maskelyne's account, Phil. Trans. 76, 1786). Alexis Clairaut, with Lalande and Lepaute, worked Jupiter's and Saturn's pulls along the whole orbit and named the middle of April 1759; the comet "came about the middle of March, only a month sooner" (the same account). What does Newton's law give from Halley's own orbit, the data of 1705?

### The calculator's answer

Halley's parabola becomes an ellipse once a period is chosen. With his 76 years, Kepler's third law gives the semi-major axis, a³ = G M T² / (4π²), a = 17.94 AU, and with his perihelion distance, q = 0.58328 AU, the eccentricity e = 1 − q/a = 0.96749. Under the Sun alone the comet then returns exactly 76 Julian years after his perihelion of 1682 Sept. 14, 7 h 39 m (Gregorian), on 1758 Sept. 15.32: Halley's 1758, by construction. His longitudes count from the equinox of 1682; carried to J2000's by the general precession, 4.43°, his node lies at 55.70°, beside the 55.57° of the orbit fitted to the 1682 observations three centuries later.

### In the scene

The Sun, Jupiter, Saturn and the comet in three axes, at Halley's perihelion, 1682 Sept. 14, 7 h 39 m (JD 2335654.81875): the planets as JPL's Horizons gives them there (DE441), the comet placed on Halley's ellipse about the Sun. Each planet's mass is its G M from Park et al. (2021), Table 2, over G's middle. The comet weighs a tonne, a stand-in: its pull on the Sun is 10⁻²⁷ of the Sun's on it. A World steps them every quarter of a day under velocity Verlet and stops after 40 days.

The 76 years to the return are the long runs (`simulation/predictions.py`, A5.29): the same law and integrator in floats, at a sixteenth and a thirty-second of a day, precomputed by `tools/long_runs.py halley_1705` with their seed and re-run by a slow test. Each figure from them is quoted at the finer step, its range the half-step estimate, an estimate.

### Look

At t = 0. The comet is 0.5833 AU from the Sun, Halley's perihelion distance, moving at 54.70 km/s relative to it.

At t = 10 days. It is 0.6235 AU out and slowing, 52.88 km/s. The World declares its place to ± 7.8 × 10⁵ m.

At t = 40 days. It is 1.0145 AU out, 41.22 km/s, its place declared to ± 6.8 × 10⁶ m. The momentum, the energy and the laws are kept within their ranges.

The long runs from Halley's orbit:

| Pulled by | Return, at h = 1/16 day | at h = 1/32 day (range estimated) | Beside 1759 Mar 13.06 |
|---|---|---|---|
| the Sun alone | 1758 Sep 17.14 | 1758 Sep 15.77 ± 0.46 | 178 days early |
| the Sun, Jupiter and Saturn | 1757 Sep 26.60 | 1757 Sep 25.26 ± 0.45 | 534 days early |
| every planet | 1757 Sep 15.87 | 1757 Sep 14.53 ± 0.44 | 545 days early |

Under the Sun alone the run returns 0.45 days after the calculator's 1758 Sept. 15.32, and the half-step estimate is 0.46 days: the check holds. A start at perihelion makes the step's error larger than a start before it, so the estimate here is four times the one below.

The same law from the orbit fitted later to the observations of 1682 to 1836 (Horizons record 90000026, "SAO/1682"), kept as a comparison and labelled hindsight, since that orbit already knows the 1759 return: under the Sun alone it returns 1760 Feb 26.62; with Jupiter and Saturn, 1759 Mar 23.64; with every planet, Mar 10.41, 2.65 days before the comet; each within an estimated 0.12 days.

That orbit's header says its epoch, 2335640.5, "may be 2335641.0 (hour ambiguous: 12h/0h)", half a day, four times the run's estimate. Placing the comet on its printed ellipse at either moment, among DE441's planets there, and running both with every planet, the returns fall on 1759 Mar 10.41 and Mar 10.36, 0.054 days apart: the ambiguity moves the result by less than the run's own estimate. The first of these, built from the printed elements, agrees with the run from Horizons' own state to 10⁻⁷ days.

Horizons prints no uncertainty for the observed perihelion, so each verdict in the evidence is undecided and the separations above are the result.

### What it shows

Run from Halley's own orbit, Newton's law with the planets brings the comet back in September 1757, a year and a half early, further from the truth than Halley's plain 76 years. The fault is in how the period was chosen, and it is the hardest point of the whole prediction. Halley's 76 years is a mean of the intervals between returns, and those intervals already hold the planets' pulls; an ellipse given that period at perihelion and then pulled by the planets counts their pull twice. The orbit the comet is on at a given moment, its osculating orbit, is a different ellipse: at the 1682 perihelion the fitted orbit's period is 77.45 years, and the planets shorten that by 354 days to the 76.48 years the comet took. Clairaut avoided the double count by working the planets' pulls over the previous revolution too, from 1607 to 1682, and comparing the two: the difference between the revolutions is what the planets change.

The fitted orbit shows what Newton's law can do once the comet's state is known: with the planets it returns within 2.65 days. The 2.65 days left lie outside the law as run: the uncertainty of the 1682 orbit, which Horizons does not print, and the push of the gas the comet sheds near the Sun, a force no planet makes.

### Try

Set the step to a whole day, 86 400 s, and run the 40 days again: near perihelion the comet turns through a degree in eight hours, a day's step cuts that corner, and the World's declared range on the comet widens with it. Over 76 years such corners add up to days on the return, which is why the long runs step at a sixteenth and a thirty-second of a day and show their difference.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("21600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name in ("Sun", "Jupiter", "Saturn"):
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_halley1705.txt", "2335654.818750000")
    scene.add_body(name, x=x, v=v, mass=horizons.gm(name) / Quantity(G.value, G.dimension))
x, v = predictions.halley_1705_state()
scene.add_body("Halley's comet", x=x, v=v, mass=decimal("1000", KILOGRAM))
scene.stop_at_time(decimal("3456000", SECOND))
```

### Sources

E. Halley, A Synopsis of the Astronomy of Comets (London, 1705; Smithsonian Libraries copy, archive.org synopsisofastron00hall), p. 7, the table of elements; E. Halley, "Astronomiae cometicae synopsis", Phil. Trans. 24, 1882 to 1899 (1705); S. P. Rigaud, Some Account of Halley's Astronomiae Cometicae Synopsis (Oxford, 1835), p. 16, his 76 years; N. Maskelyne, "Advertisement of the expected return of the comet of 1532 and 1661 in the year 1788", Phil. Trans. 76 (1786); JPL Horizons, records 90000026 and 90000027 of 1P/Halley and DE441, retrieved 2026-10-07; R. S. Park et al., AJ 161, 105 (2021), Table 2; MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws and orbits).
