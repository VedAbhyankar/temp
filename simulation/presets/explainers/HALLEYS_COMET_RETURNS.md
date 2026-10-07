### The question

In 1705 Edmond Halley set the comets of 1531, 1607 and 1682 side by side, found their orbits alike, and wrote in the Synopsis: "Unde ausim ejusdem reditum fidenter praedicere, anno scil. 1758", whence I dare predict its return with confidence, in the year 1758. The periods had run 76 and 75 years by turns, and Jupiter's pull, he reckoned later, would hold the comet back "to the latter end of the year 1758, or the beginning of 1759" (Maskelyne's account, Phil. Trans. 76, 1786). Alexis Clairaut, with Lalande and Lepaute, worked Jupiter's and Saturn's pulls along the whole orbit and named the middle of April 1759 for the perihelion; the comet "came about the middle of March, only a month sooner" (the same account). When would Newton's law, worked in full, have brought it back?

### The calculator's answer

Under the Sun alone the comet runs Kepler's ellipse, and its return follows from one state. From the comet's place and velocity relative to the Sun at the start, 1682 Aug 31.0 TDB, vis viva gives the semi-major axis, 1/a = 2/r − v²/(G M), a = 18.1689 AU, and the third law the period, T = 2π √(a³ / G M) = 28 287.21 days, 77.447 years. From the perihelion of 1682 Sep 15.28 that puts the next one at 1760 Feb 26.49, 350 days after the comet came. The planets have no closed form here: the answer with them is a run.

### In the scene

The Sun, Jupiter, Saturn and the comet in three axes, each placed and moving as JPL's Horizons gives them at 1682 Aug 31.0 TDB in the ecliptic of J2000: the planets from DE441, the comet from the orbit fitted to the 1682 observations (record 90000026, "SAO/1682"). Each planet's mass is its G M from Park et al. (2021), Table 2, over G's middle, so the product stays as measured. The comet weighs a tonne, a stand-in: its pull on the Sun is 10⁻²⁷ of the Sun's on it. A World steps them every quarter of a day under velocity Verlet and stops after 40 days, through the perihelion of 1682.

The 77 years to the return are the long runs (`simulation/predictions.py`, A5.29): the same law and integrator in floats, at a sixteenth and a thirty-second of a day, precomputed by `tools/long_runs.py halley` with their seed and re-run by a slow test. Four runs differ in what pulls: the Sun alone (the comet set relative to it, as the calculator has it), the Sun with Jupiter and Saturn, the Sun with the six planets known in 1759, and the Sun with all eight.

### Look

At t = 0.25 days. The comet is 0.66 AU from the Sun and falling in at 50.9 km/s; the Sun moves at 14.7 m/s, its wobble about the centre of mass, mostly Jupiter's.

At t = 15.25 days, 1682 Sep 15.25. The comet is 8.716 × 10¹⁰ m from the Sun, 0.5826 AU, its least distance, and moves at 54.74 km/s relative to the Sun: the perihelion the 1682 orbit puts at Sep 15.28 (0.58262 AU). The World declares the comet's place to ± 1.2 × 10⁶ m.

At t = 40 days. The comet has swung round and is 0.789 AU out, going away. The momentum, the energy and the laws are kept within their ranges; angular momentum is undecided, its range wide in three axes. The scene flags A5.1: light takes 4694 s to cross from Saturn to Jupiter, 0.0019 of the time in which the bodies move, past the 0.001 the engine allows. The pulls in this scene act at once, and the flag says how far that idealization stands from a pull that travels at c.

The long runs. Each perihelion of 1682 lands at Sep 15.2794, the orbit's own. The return:

| Pulled by | Return, at h = 1/16 day | at h = 1/32 day | Beside 1759 Mar 13.06 |
|---|---|---|---|
| the Sun alone | 1760 Feb 27.00 | 1760 Feb 26.62 | 350.55 days late |
| the Sun, Jupiter and Saturn | 1759 Mar 24.00 | 1759 Mar 23.64 | 10.57 days late |
| the planets known in 1759 | 1759 Mar 16.56 | 1759 Mar 16.19 | 3.13 days late |
| every planet | 1759 Mar 10.78 | 1759 Mar 10.41 | 2.65 days early |

Halving the step moves each return by 0.37 to 0.38 days, so the finer one stands within an estimated 0.12 days of the step-free answer (|r_h − r_(h/2)| / 3, A5.29), a fiftieth of the smallest gap in the table. Under the Sun alone the run returns at 1760 Feb 26.62, 0.127 days after the calculator's Feb 26.49, and the estimate is 0.127 days: the check holds. The evidence sets each run beside the observed perihelion, Horizons' "SAO/1759" orbit fitted to 718 observations of 1759 to 1911; Horizons prints no uncertainty for it, so each verdict is undecided and the separations above are the result.

### What it shows

Newton's law with the Sun alone misses by almost a year. That miss measures the giant planets' hold on the comet: the orbit that fits the comet in 1682 is the orbit of that moment, the Sun itself wobbling about the centre of mass at 15 m/s under Jupiter's pull, and the comet's long fall out to 35 AU and back runs through Jupiter's and Saturn's pull the whole way. With Jupiter and Saturn the run returns within 10.6 days; Clairaut, with the same two planets and a month's approximations, came within a month. The planets known in 1759 bring it to 3.1 days, and Uranus and Neptune, unknown to Clairaut, take another 5.8 days off, to 2.65 days early.

The 2.65 days left are no fault of the integrator, whose share is a twentieth of them. Two things outside the law remain. The 1682 orbit was fitted to 278 observations of 1682 to 1836 and carries an uncertainty Horizons does not print; and a comet is pushed by the gas its own ice sheds near the Sun, a force no planet makes. A run cannot tell these apart from here.

### Try

Set the step to a whole day, 86 400 s, and run the 40 days again. The comet ends 3.2 × 10⁷ m from where the quarter-day run left it, (−5.13326, −10.6643, 0.546403) × 10¹⁰ m against (−5.13382, −10.6612, 0.545696) × 10¹⁰ m on its three axes, and the World declares its place to ± 3.8 × 10⁷ m, which holds the difference. Near perihelion the comet turns through a degree in eight hours, and a day's step cuts that corner. Over 77 years such corners add up to days on the return, which is why the long runs step at a sixteenth and a thirty-second of a day and show their difference.

### Build it yourself

```python
scene.set_axes(3)
scene.set_step_size(decimal("21600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name in ("Sun", "Jupiter", "Saturn"):
    x, v = horizons.state(f"b{horizons.HORIZONS_ID[name]}_1682.txt", "2335640.500000000")
    scene.add_body(name, x=x, v=v, mass=horizons.gm(name) / Quantity(G.value, G.dimension))
x, v = horizons.state("halley_1682.txt", "2335640.500000000")
scene.add_body("Halley's comet", x=x, v=v, mass=decimal("1000", KILOGRAM))
scene.stop_at_time(decimal("3456000", SECOND))
```

### Sources

E. Halley, "Astronomiae cometicae synopsis", Phil. Trans. 24, 1882 to 1899 (1705); N. Maskelyne, "Advertisement of the expected return of the comet of 1532 and 1661 in the year 1788", Phil. Trans. 76 (1786); JPL Horizons, records 90000026 and 90000027 of 1P/Halley and DE441, retrieved 2026-10-07; R. S. Park et al., "The JPL Planetary and Lunar Ephemerides DE440 and DE441", AJ 161, 105 (2021), Table 2; MIT 8.01 Fall 1999 (Lewin), Lecture 22 (Kepler's laws and orbits); Hairer, Lubich and Wanner, Geometric Numerical Integration (2nd ed., Springer, 2006), §I.1.
