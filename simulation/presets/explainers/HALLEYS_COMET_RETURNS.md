### The question

In 1705 Edmond Halley set the comets of 1531, 1607 and 1682 side by side, found their orbits alike, and wrote in the Synopsis: "Unde ausim ejusdem reditum fidenter praedicere, anno scil. 1758", whence I dare predict its return with confidence, in the year 1758. His table gives the orbit of 1682 as a parabola: ascending node in Taurus 21° 16′ 30″, inclination 17° 56′, perihelion in Aquarius 2° 52′ 45″, perihelion distance 58 328 parts of the Earth's mean distance (100 000), the perihelion at London on Sept. 4, 7 h 39 m of equated time (Julian calendar), retrograde. The same table puts the perihelion of 1607 on Oct. 16, 3 h 50 m (A Synopsis of the Astronomy of Comets, London, 1705, p. 7). His hours count from noon, the astronomer's day: his first example (p. 16) puts "March 1, 7 h P.M." 96 d 19 h 8 m after a perihelion at "Novemb. 24, 11 h 52 m", which holds only when both hours run from noon. By today's calendar and clock the two perihelia fall on 1682 Sept. 14, 19 h 39 m and 1607 Oct. 26, 15 h 50 m. The periods had run 76 and 75 years by turns, and he took the next as 76 years, Jupiter holding the comet back "to the latter end of the year 1758, or the beginning of 1759" (Maskelyne's account, Phil. Trans. 76, 1786). Alexis Clairaut, with Lalande and Lepaute, worked Jupiter's and Saturn's pulls along the orbit over the revolution before as well as the one to come, and named the middle of April 1759; the comet "came about the middle of March, only a month sooner" (the same account). What does Newton's law give from Halley's own data of 1705?

### The calculator's answer

Halley's parabola becomes an ellipse once a period is chosen. With his 76 years, Kepler's third law gives the semi-major axis, a³ = G M T² / (4π²), a = 17.94 AU, and with his perihelion distance, q = 0.58328 AU, the eccentricity e = 1 − q/a = 0.96749. Under the Sun alone the comet then returns exactly 76 Julian years after his perihelion of 1682 Sept. 14.82, on 1758 Sept. 15.82: Halley's 1758, by construction. With the 27 352.16 days from his perihelion of 1607 to his perihelion of 1682 as the period, a = 17.77 AU, and the Sun alone brings the comet back the same 27 352.16 days later, on 1757 Aug. 4.98. His longitudes count from the equinox of 1682; carried to J2000's by the general precession, 4.43°, his node lies at 55.70°, beside the 55.57° of the orbit fitted to the 1682 observations three centuries later.

### In the scene

The Sun, Jupiter, Saturn and the comet in three axes, at Halley's perihelion, 1682 Sept. 14, 19 h 39 m (JD 2335655.31875): the planets as JPL's Horizons gives them there (DE441), the comet placed on Halley's ellipse about the Sun. Each planet's mass is its G M from Park et al. (2021), Table 2, over G's middle. The comet weighs a tonne, a stand-in: its pull on the Sun is 10⁻²⁷ of the Sun's on it. A World steps them every quarter of a day under velocity Verlet and stops after 40 days.

The 76 years to the return are the long runs (`simulation/predictions.py`, A5.29): the same law and integrator in floats, at a sixteenth and a thirty-second of a day, precomputed by `tools/long_runs.py halley_1705 halley_clairaut` with their seeds and re-run by slow tests. Each figure from them is quoted at the finer step, its range the half-step estimate, an estimate.

### Look

At t = 0. The comet is 0.5833 AU from the Sun, Halley's perihelion distance, moving at 54.70 km/s relative to it.

At t = 10 days. It is 0.6235 AU out and slowing, 52.88 km/s. The World declares its place to ± 7.8 × 10⁵ m.

At t = 40 days. It is 1.0145 AU out, 41.22 km/s, its place declared to ± 6.8 × 10⁶ m. The momentum, the energy and the laws are kept within their ranges.

The long runs from Halley's orbit with his 76 years, the planets' pull counted twice:

| Pulled by | Return, at h = 1/16 day | at h = 1/32 day (range estimated) | Beside 1759 Mar 13.06 |
|---|---|---|---|
| the Sun alone | 1758 Sep 17.64 | 1758 Sep 16.27 ± 0.46 | 178 days early |
| the Sun, Jupiter and Saturn | 1757 Sep 27.96 | 1757 Sep 26.62 ± 0.44 | 532 days early |
| every planet | 1757 Sep 17.10 | 1757 Sep 15.76 ± 0.44 | 543 days early |

Under the Sun alone the run returns 0.46 days after the calculator's 1758 Sept. 15.82, and the half-step estimate is 0.46 days: the check holds. A start at perihelion makes the step's error larger than a start before it, so the estimate here is four times the one of the fitted orbit below. With every planet the run returns 366 days before the Sun alone does.

The long runs from Halley's orbit as Clairaut made it (A5.31): his elements of 1682 with the semi-major axis chosen so that the run backward among the same planets passes perihelion within 0.01 days of his perihelion of 1607; then the run forward from the same state. Each step has its own shoot:

| Pulled by | a at h, at h/2 | Return, at h = 1/16 day | at h/2 (range estimated) | Beside 1759 Mar 13.06 | Beside mid-April |
|---|---|---|---|---|---|
| the Sun alone | 17.7655, 17.7660 AU | 1757 Aug 4.98 | 1757 Aug 4.98 ± 0.00003 | 585.1 days early | 618 days early |
| the Sun, Jupiter and Saturn | 18.1441, 18.1447 AU | 1758 Dec 30.69 | 1758 Dec 30.69 ± 0.0002 | 72.4 days early | 105 days early |
| the planets known in 1759 | 18.1466, 18.1472 AU | 1758 Dec 30.84 | 1758 Dec 30.84 ± 0.0002 | 72.2 days early | 105 days early |
| every planet | 18.1458, 18.1464 AU | 1758 Dec 23.47 | 1758 Dec 23.47 ± 0.0002 | 79.6 days early | 113 days early |

Mid-April is read as April 15.0. Under the Sun alone the run forward returns within 10⁻⁶ days of the calculator's 1757 Aug. 4.98: the run backward and the run forward cover the same ellipse, and the check holds. Each shoot takes up its own step's error in the period: the semi-major axes at h and h/2 differ by 0.0006 AU, which alone would move the return 1.4 days, and the returns by 0.0006 days, against 1.34 days for the runs from the 76-year ellipse.

The same law from the orbit fitted later to the observations of 1682 to 1836 (Horizons record 90000026, "SAO/1682"), kept as a comparison and labelled hindsight, since that orbit already knows the 1759 return: under the Sun alone it returns 1760 Feb 26.62; with Jupiter and Saturn, 1759 Mar 23.64; with every planet, Mar 10.41, 2.65 days before the comet; each within an estimated 0.12 days. Run backward among every planet, the same orbit passes perihelion on 1607 Oct 26.07 ± 0.12, 1.47 days before 1607 Oct 27.54, the perihelion of the orbit fitted to the observations of 1607 to 1759 (Horizons record 90000025, "SAO/1607"), and 0.59 days before Halley's Oct 26.66.

That orbit's header says its epoch, 2335640.5, "may be 2335641.0 (hour ambiguous: 12h/0h)", half a day, four times the run's estimate. Placing the comet on its printed ellipse at either moment, among DE441's planets there, and running both with every planet, the returns fall on 1759 Mar 10.41 and Mar 10.36, 0.054 days apart: the ambiguity moves the result by less than the run's own estimate. The first of these, built from the printed elements, agrees with the run from Horizons' own state to 10⁻⁷ days.

Horizons prints no uncertainty for the observed perihelion, so each verdict in the evidence is undecided and the separations above are the result.

### What it shows

Run from Halley's orbit with his 76 years, Newton's law with the planets brings the comet back in September 1757, 366 days before the Sun alone does and 543 days before the comet: further from the truth than Halley's plain 76 years. The 76 years are a mean of the intervals between returns, and those intervals already hold the planets' pulls. An ellipse given that period at perihelion and then pulled by the planets counts their pull twice, and the second count is the 366 days. The evidence keeps that set, labelled the double count. The orbit the comet is on at a given moment, its osculating orbit, is a different ellipse: at the 1682 perihelion the fitted orbit's period is 77.45 years (a = 18.169 AU), and the planets shorten that by 354 days to the 76.48 years the comet took.

Clairaut counted the planets once. He worked their pulls over the revolution from 1607 to 1682 as well as over the one to come, and the difference between the two revolutions is what the planets change. As an integration, the osculating semi-major axis at the 1682 perihelion is chosen so that Newton's law with the planets carries the comet back to Halley's 1607 perihelion, and the same state then runs forward. With Jupiter and Saturn, Clairaut's planets, the comet returns on 1758 Dec 30.69, 72.4 days before it came and 105 days before Clairaut's middle of April. The run and Clairaut share the law, the two planets and Halley's dates; the days between the run and his middle of April lie in his working, which summed the pulls by hand along the orbit (his method is in his Théorie du mouvement des comètes of 1760, `docs/sources/TO_READ.md`). Mercury, Venus, the Earth and Mars move the return 0.2 days later, and Uranus and Neptune, unknown in 1759, bring it 7.4 days earlier, further from the comet.

The 79.6 days left with every planet lie in Halley's elements of 1682, the shoot's starting point, and the run can show how far. From the fitted orbit of 1682, the same law with every planet runs back to within 1.5 days of the 1607 perihelion fitted to that apparition, and forward to within 2.65 days of 1759: Newton's law links the three apparitions once the comet's state is known. From Halley's elements the shoot to 1607 needs a = 18.1464 AU, 0.0225 AU short of the fitted orbit's 18.1689 AU at 1682 (q / (1 − e)), and each 0.001 AU of a moves the return by 2.26 days through Kepler's third law, Δt = (3/2) T Δa / a with T = 27 352 days: the 0.0225 AU accounts for about 51 of the 79.6 days, an estimate that leaves the planets' pull unchanged. The shoot fits one element; the other four of 1682 (q, the node, the inclination and the perihelion's place) stand as Halley fitted them to the parabola of the observations he had, and the planets' pull over 1607 to 1682 on that orbit differs from their pull on the comet's. The two perihelion dates enter much less: Halley's 1607 lies 0.88 days before the fitted orbit's, his 1682 0.46 days before, and the interval between them, 0.42 days longer than the fitted one, moves the return by about as much.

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
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_halley1705.txt", "2335655.318750000")
    scene.add_body(name, x=x, v=v, mass=horizons.gm(name) / Quantity(G.value, G.dimension))
x, v = predictions.halley_1705_state()
scene.add_body("Halley's comet", x=x, v=v, mass=decimal("1000", KILOGRAM))
scene.stop_at_time(decimal("3456000", SECOND))
```

### Sources

E. Halley, A Synopsis of the Astronomy of Comets (London, 1705; Smithsonian Libraries copy, archive.org synopsisofastron00hall), p. 7, the table of elements, its rows for 1607 and 1682, and p. 16, Example I, the hours counted from noon; E. Halley, "Astronomiae cometicae synopsis", Phil. Trans. 24, 1882 to 1899 (1705); S. P. Rigaud, Some Account of Halley's Astronomiae Cometicae Synopsis (Oxford, 1835), p. 16, his 76 years; N. Maskelyne, "Advertisement of the expected return of the comet of 1532 and 1661 in the year 1788", Phil. Trans. 76 (1786); JPL Horizons, records 90000025, 90000026 and 90000027 of 1P/Halley and DE441, retrieved 2026-10-07 and 2026-10-08; R. S. Park et al., AJ 161, 105 (2021), Table 2; J. Meeus, Astronomical Algorithms (1998), ch. 7, the Julian day; MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws and orbits).
