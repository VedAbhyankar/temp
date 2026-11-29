### The question

Galileo found four moons circling Jupiter in January 1610: a small solar system that anyone with a telescope could watch. Do they keep Kepler's third law, and can their motion weigh Jupiter? Newton opened the third book of the Principia with them: "their periodic times ... are in the sesquiplicate proportion of their distances from its centre", and from the outermost moon he weighed Jupiter against the Sun.

### The calculator's answer

Newton's table (Book III, Phaenomenon I) gives the four periods and each distance as four observers measured it, in semi-diameters of Jupiter:

| Moon | Period | Borelli | Townly | Cassini, telescope | Cassini, eclipses | Mean ± σ |
|---|---|---|---|---|---|---|
| Io | 1 d 18 h 27′ 34″ | 5 2/3 | 5.52 | 5 | 5 2/3 | 5.463 ± 0.158 |
| Europa | 3 d 13 h 13′ 42″ | 8 2/3 | 8.78 | 8 | 9 | 8.612 ± 0.215 |
| Ganymede | 7 d 3 h 42′ 36″ | 14 | 13.47 | 13 | 14 23/60 | 13.713 ± 0.303 |
| Callisto | 16 d 16 h 32′ 9″ | 24 2/3 | 24.72 | 23 | 25 3/10 | 24.422 ± 0.495 |

Four readings of one distance are repeated readings, so each σ is the standard deviation of their mean, s / √4 (A0.40). If the third law holds, each inner moon's distance follows from its period and Callisto's distance: a = a_Callisto (T / T_Callisto)^(2/3). Callisto's mean enters with its range of three σ, so the predictions carry 6% ranges: Io 5.470, Europa 8.704, Ganymede 13.885 semi-diameters. The table's means lie 0.04, 0.43 and 0.57 of their σ from these: the third law agrees with every row.

Under a pull falling as 1 / rⁿ a circle's radius grows as T^(2/(n+1)). In an inverse-cube universe Io would sit 7.95 semi-diameters out, 15.7 σ from the observers' 5.46: the evidence table reads disagrees for Io and Europa, and in tension for Ganymede, when A5.3 is bent to 3.

Newton's law turns the third law into a balance. A moon on a circle of radius a in period T needs the pull 4π² a / T², and G M / a² supplies it: G M = 4π² a³ / T². The same holds for the Earth about the Sun, so Jupiter's mass over the Sun's is the ratio of the two a³ / T²:

M_Jupiter / M_Sun = (a³ / T²)_moon / (a³ / T²)_Earth.

With NASA's fact sheet (Io 421 800 km, 1.769138 d; Callisto 1 882 700 km, 16.689017 d) and JPL's year and astronomical unit, each moon gives:

| Moon | M_Jupiter / M_Sun |
|---|---|
| Io | 1/1046.6 |
| Europa | 1/1047.0 |
| Ganymede | 1/1047.4 |
| Callisto | 1/1047.4 |

DE440's G M of Jupiter's system over the Sun's is 1/1047.35. Newton found 1/1067 (Book III, Prop. VIII, Cor. 1). The fact sheet and Newton print no uncertainty, so these rows are undecided; the differences have causes the explainer can name.

### In the scene

Jupiter, 1.898125 × 10²⁷ kg (DE440's G M of the system over G, less the moons' masses from the fact sheet), and the four moons on circles at the fact sheet's distances, each at √(G (M + m) / a), set a quarter turn apart: Io at 0°, Europa 90°, Ganymede 180°, Callisto 270°. Jupiter moves at (−0.1175, 0.0338) m/s, so the system's centre stands nearly still. Gravitation between every pair, velocity Verlet every 900 s, stop at 618 300 s, 7.156 days, one turn of Ganymede.

### Look

At t = 76 500 s (0.885 day). Io has turned 180.01° about Jupiter, Europa 89.74°, Ganymede 44.55°, Callisto 19.10°: each angle near half the one inside it, the 1 : 2 : 4 of the three inner periods.

At t = 153 000 s. Io is back where it began, 359.985° round, 421 815 km from Jupiter: one turn of 1.7699 days on a circle about a point Jupiter. Europa is at 179.51°, halfway.

At t = 306 000 s. Io has gone round twice (359.996°), Europa once less 1.14° (358.86°), Ganymede halfway (178.19°).

At t = 618 300 s. Ganymede is back at its start, 359.983° round, 1 070 376 km out. Callisto has turned 154.39°, which gives its period as 360 / 154.39 × 618 300 s = 16.686 days. The system's energy, −3.03341 × 10³¹ J, and its angular momentum, 4.4829 × 10³⁶ kg m²/s, are kept within their ranges. The ranges on Io's place are ± 1.7 × 10⁶ m in x and ± 6.2 × 10⁶ m in y now, Io 15° past its start, so y lies near its path.

#### Io's range, and what sets it

After one turn of Io, at t = 153 000 s, its place along its path (the y axis there) carries a range of ± 1.57 × 10⁶ m at the scene's step of 900 s, ± 6.6 × 10⁵ m at 450 s and ± 4.3 × 10⁵ m at 225 s (each read from a run, the last two with the step changed beside the preset). Halving the step cuts it by 2.4, then by 1.5. Velocity Verlet's error falls as dt², which would cut it by 4 each time, so a second term sits in the range. It holds two:

- The step's declared error, which falls as dt²: 1.21 × 10⁶ m at 900 s, a quarter of that, 3.0 × 10⁵ m, at 450 s, and 7.6 × 10⁴ m at 225 s.
- G's own range. The engine carries G as CODATA 2018's 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻² with three standard uncertainties, ± 6.7 × 10⁻⁵ of it (A5.2), and every pull in the scene carries that share. A moon launched from a fixed place at a fixed speed v = √(G M / r), under a G M larger by a share ε, moves on an orbit whose semi-major axis, from 1/a = 2/r − v² / (G M (1 + ε)), is smaller by ε, and whose mean motion n = √(G M / a³) is larger by ε/2 + 3ε/2 = 2ε. Its place runs ahead by 2ε n t a, a turn of Io adding 2 × 6.7 × 10⁻⁵ × 2π × 4.218 × 10⁸ m = 3.6 × 10⁵ m, whatever the step.

The two add: 1.21 × 10⁶ m + 3.6 × 10⁵ m = 1.57 × 10⁶ m at 900 s, 3.0 × 10⁵ m + 3.6 × 10⁵ m = 6.6 × 10⁵ m at 450 s, and 7.6 × 10⁴ m + 3.6 × 10⁵ m = 4.3 × 10⁵ m at 225 s. A run at 900 s with G's range set to zero (a run beside the preset, its G a decimal with no range) gives ± 1.21 × 10⁶ m at the same moment: the step's share alone. Below a step of about 450 s, G's range is the larger term, and a smaller step buys little.

Both terms grow nearly in proportion to time: at 900 s with G's range set to zero, Io's range is ± 2.42 × 10⁶ m after two turns, twice the one-turn figure. The scene's stop at 618 300 s is four turns of Io, and the ± 6.2 × 10⁶ m there is about four times 1.57 × 10⁶ m, 0.8° of Io's angle about Jupiter. Run on to Callisto's turn, 16.7 days and 9.4 turns of Io, and the range would reach about 1.5 × 10⁷ m, 3.5% of Io's distance, an estimate by the same proportion; at a step of 225 s, about 4 × 10⁶ m, most of it G's. The stop at Ganymede's turn keeps Io's angle within a degree at the scene's step.

### What it shows

The four moons keep the third law in the run, in Newton's table and in today's figures. Two differences remain, and both are physics.

Io's period about a point Jupiter is 1.76991 days in the run; the fact sheet's is 1.769138 days, 4.4 × 10⁻⁴ shorter. Jupiter turns in under ten hours and bulges at its equator, and the bulge pulls a close moon harder than a point would. Its extra pull falls off as 1 / a⁴, two powers faster than the point's 1 / a², so its share of the pull goes as 1 / a²: it matters at Io and hardly at Callisto. The fact sheet's distance, rounded to 100 km, leaves 1.8 × 10⁻⁴ of the period either way, less than half the gap. The mass Io gives, 1/1046.6, is 7.2 × 10⁻⁴ too large for the same reason; Callisto, 4.5 times farther out, feels a twentieth of the bulge's share, and gives 1/1047.4, within 2 × 10⁻⁵ of DE440's. The bulge's size, Jupiter's J2, is a figure still to read (docs/project/sources/TO_READ.md).

Newton's 1/1067 came from Callisto's greatest elongation as Pound measured it, 8′ 16″ seen from the Sun at Jupiter's mean distance. Today's distances give arctan(1 882 700 km / 5.20289 au) = 8′ 18.9″. The mass goes as the cube of that angle, and (496″ / 498.9″)³ = 0.9824 turns 1/1047.4 into 1/1066: Newton's weight of Jupiter was as good as Pound's micrometer.

### Try

Stop the run at 153 000 s and read Io's angle and its range; then halve the step to 450 s and compare: the lag the step leaves is a few hundredths of a degree a turn, and the range falls from ± 1.57 × 10⁶ m to ± 6.6 × 10⁵ m, toward the ± 3.6 × 10⁵ m that G's range leaves at any step. Bend A5.3 to 3: the evidence table now gives each inner moon's distance from T^(1/2) and rejects the inverse cube on Newton's own table.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("900", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Jupiter",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("-0.1175045", METRE_PER_SECOND), decimal("0.03383383", METRE_PER_SECOND)),
    mass=decimal("1.898125e27", KILOGRAM),
    radius=decimal("71492000", METRE),
)
scene.add_body(
    "Io",
    x=Vector2(decimal("421.8e6", METRE), 0.0 * METRE),
    v=Vector2(decimal("-0.1175045", METRE_PER_SECOND), decimal("17330.97", METRE_PER_SECOND)),
    mass=decimal("893.2e20", KILOGRAM),
)
scene.add_body(
    "Europa",
    x=Vector2(0.0 * METRE, decimal("671.1e6", METRE)),
    v=Vector2(decimal("-13739.81", METRE_PER_SECOND), decimal("0.03383383", METRE_PER_SECOND)),
    mass=decimal("480.0e20", KILOGRAM),
)
scene.add_body(
    "Ganymede",
    x=Vector2(decimal("-1070.4e6", METRE), 0.0 * METRE),
    v=Vector2(decimal("-0.1175045", METRE_PER_SECOND), decimal("-10879.47", METRE_PER_SECOND)),
    mass=decimal("1481.9e20", KILOGRAM),
)
scene.add_body(
    "Callisto",
    x=Vector2(0.0 * METRE, decimal("-1882.7e6", METRE)),
    v=Vector2(decimal("8203.152", METRE_PER_SECOND), decimal("0.03383383", METRE_PER_SECOND)),
    mass=decimal("1075.9e20", KILOGRAM),
)
scene.stop_at_time(decimal("618300", SECOND))
```

### Sources

I. Newton, Principia, Book III, Phaenomenon I and Prop. VIII, Cor. 1 (Motte's translation, 1846, pp. 386 and 398, read on Wikisource); D. R. Williams, Jovian Satellite Fact Sheet (NASA NSSDCA, 2023); JPL, Approximate Positions of the Planets, Table 1, and Astrodynamic Parameters (DE440); G. Galilei, Sidereus nuncius (1610); MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/moons.py.
