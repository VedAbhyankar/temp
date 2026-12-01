### The question

Is the pull that holds the Moon in its orbit the same pull that drops a stone? Newton put it to a test in Book III, Proposition IV of the *Principia* (1687; Motte's translation, 1729). He needed four figures, and took each from the measurers of his day. The Moon's mean distance, in semi-diameters of the Earth, "is, according to Ptolemy and most astronomers, 59; according to Vendelin and Huygens, 60; to Copernicus, 60⅓; to Street, 60⅖; and to Tycho, 56½", and Tycho's figure, he adds, comes from refraction tables that overstate the Moon's parallax by "a twelfth or fifteenth part"; corrected, it is "about 60½". The Moon's revolution among the fixed stars is "27ᵈ.7ʰ.43′, as astronomers have determined". The Earth's circumference is "123249600 Paris feet, as the French have found by mensuration": Picard's degree of 1669 to 1670, 57 060 toises, times 360, at 6 feet to the toise. And the fall of a stone comes from Huygens's seconds pendulum at Paris, "3 Paris feet, and 8 lines ½".

### The calculator's answer

The Moon's side. In one minute the Moon moves along its circle by the angle θ = 2π t / T, and falls away from the straight line it would otherwise follow by the versed sine r (1 − cos θ) = r θ² / 2 − r θ⁴ / 24 + ..., the next term below the first by θ² / 12, under 10⁻⁹. With r = 60 semi-diameters, the semi-diameter 123 249 600 / 2π Paris feet, and T = 2 360 580 s, the fall is 2π² r t² / T² = 15.0090 Paris feet, 4.87551 m in the royal foot of 1799, 4500/13853 m. Newton printed "15 feet, 1 inch, and 1 line 4/9", 4.90292 m. The two meet when the first is raised by the Sun: in Proposition III Newton finds the Sun's pull drawing the Moon from the Earth to be 1/178 29/40 of the Earth's, and his Corollary restores the Earth's own pull "in the proportion of 177 29/40 to 178 29/40". 4.87551 m × 178.725 / 177.725 = 4.90295 m, 0.027 mm above the printed figure: the printed fall is the versed sine with the Sun's share put back.

The stone's side. Huygens showed that a body falls in one second π² / 2 of the length of the seconds pendulum, so π² L / 2 with L = 3 feet 8½ lines = 0.99369 m gives 4.90368 m, and Newton printed "15 Paris feet, 1 inch, 1 line 7/9", 4.90367 m. The pull at the Moon is the surface pull divided by 60², so a stone dropped at the Moon's distance falls in a minute what it falls at the ground in a second. Newton's two falls differ by 3/9 of a line, 0.75 mm in 4.9 m: 1.5 parts in 10⁴.

The test turned into a measurement. Newton's own g, R and T fix the distance the law needs: a circle of radius r in time T needs the pull 4π² r / T², the law gives g R² / r², and so (r / R)³ = g T² / (4π² R). With g = π² L = 9.80735 m/s² that is 60.115 semi-diameters (60.228 with the Sun's share). The five astronomers' distances, read as five readings of one quantity, have the mean 59.247 and the standard deviation of the mean 0.731: the law's 60.115 lies 1.19σ away and agrees. With Tycho's figure as Newton corrects it, 60½, the mean is 60.047 ± 0.275, and the law lies 0.25σ away.

Today's form. The Earth's and the Moon's pull together, G (M + m), and the Sun's tidal pull, whose part along the Earth-Moon line averages ½ n′² r over a turn (n′ the Earth's motion round the Sun, the mean of 3 cos² − 1 being ½). A circle then holds n² r = G (M + m) / r² − ½ n′² r, so r³ = G (M + m) / (n² + ½ n′²). With IERS's G M, GRAIL's lunar G M and NASA's month of 27.3217 days this gives 384 390 km. The terms left out, of the size of (n′ / n)³ = 4 × 10⁻⁴ of r, are an estimate, ±161 km. NASA's fact sheet gives 384 400 km. Without the Sun the law gives 384 748 km, and with the Earth alone 383 184 km.

### In the scene

A plane with gravitation, stepped every hour by velocity Verlet. The Earth stands at the origin, given by its G M from satellites, 3.986004418 × 10¹⁴ m³/s², drawn with the mean radius 6371.0088 km. Two 1 kg Moons feel its pull. Moon at 60 of Picard's radii starts at 382 318.7 km on the +x axis, at the speed Newton's month gives a circle there, 2π r / T = 1017.62 m/s. Moon at 384 400 km starts on the −x axis at the speed NASA's month gives, 1023.16 m/s. Their pull on each other, across 767 000 km, is 10⁻²⁸ m/s². The run stops after a quarter of Newton's month. The view draws each Moon's place, velocity and acceleration.

### Look

At t = 0 s, the Earth's pull at 382 318.7 km is G M / r² = 0.0027270 m/s², toward the Earth; the circular speed there is √(G M / r) = 1021.07 m/s, 3.45 m/s above Newton's Moon's speed. At 384 400 km it is 1018.30 m/s, 4.85 m/s below today's Moon's.

At t = 3600 s, Newton's Moon reads (3.82301 × 10⁸ ± 0.13, 3.66344 × 10⁶ ± 56) m: in an hour it has left the tangent by 17.7 km, 3600 times its fall in the first minute, and its velocity has turned toward the Earth by 9.82 m/s.

At t = 295 200 s, an eighth of a turn: Newton's Moon at (2.69422 × 10⁸, 2.70185 × 10⁸) m, its velocity (−725.461, 716.525) m/s, 0.27° from right angles to its place: it is falling inward.

At t = 590 400 s, the run stops. Newton's Moon reads (−3.22499 × 10⁶ ± 870, 3.79714 × 10⁸ ± 9000) m, 379 728 km from the Earth: it started too slow for a circle, so it falls inward on an ellipse whose farthest point is its start. Today's Moon reads 388 044 km from the Earth: too fast for the Earth's pull alone, it swings outward. The momentum, energy and angular momentum of the system are kept.

The evidence table:

| Theory | Prediction | Beside | Verdict |
|---|---|---|---|
| The distance Newton's g, R, T ask | 60.115 radii | five astronomers, 59.247 ± 0.731 | agrees, 1.19σ |
| the same | 60.115 radii | Tycho's corrected, 60.047 ± 0.275 | agrees, 0.25σ |
| Today's G M at 60 of Picard's radii, a minute | 4.90862 ± 0.00078 m | Newton's printed fall, 4.90292 m, σ 0.045 m | agrees, 0.13σ |
| Newton's versed sine with his Sun | 4.90295 m | Newton's printed fall, 4.90292 m, σ 0.045 m | agrees, 0.0006σ |
| G (M + m) and the Sun's mean pull, NASA's month | 384 390 ± 161 km | NASA's 384 400 km, σ 28.9 km | agrees, 0.34σ |

Newton's fall carries his distance's error, far above the least count of its fraction of a line: the fall goes as 1/d², so its sigma is 2σ_d/d, with σ_d the scatter of the five astronomers' distances (Tycho's corrected), about 1 per cent, 0.045 m. At his distance the law gives 4.90862 m, 0.13σ from his printed 4.90292 m, so the two falls agree. The probe at 384 400 km falls 0.97 per cent less, and is not the figure Newton's fall is set beside. The NASA figure, printed as 0.3844 x 10^6 km, carries the least count of its last digit, 100 km (data.md). Newton's period and his surface fall are statements, undecided.

### What it shows

The Moon falls toward the Earth by 4.9 m in a minute, as a stone falls in a second, so the pull at 60 radii is 1/60² of the pull at the ground: one force, falling as the inverse square. Newton's printed fall agrees with the stone to 1.5 parts in 10⁴ because it carries his correction for the Sun, a correction of 5.6 parts in 10³; without it his two falls would differ by that much, inside the spread of the distances he had. The real test was the distance: the astronomers' 59 to 60⅖ gave the law room of ±0.73 radii, and the law asked for 60.1. The two Moons of the scene show the other half of the story. The Moon's speed fits the Earth's pull alone only when its own mass is added, G (M + m), 1.2 % more, and the Sun's mean pull taken off; with both, the law places the Moon within 10 km of where it is.

### Try

Give Newton's Moon the circular speed there, 1021.07 m/s: it keeps its 382 318.7 km, its velocity turning with it. Give today's Moon the speed the Earth's pull alone allows at 384 400 km, 1018.30 m/s: it circles, in 27.452 days in place of NASA's 27.3217.

### Build it yourself

```python
newton_r = SIXTY * picard_radius()  # Newton's 60 semi-diameters of Picard's Earth
newton_v = TWO * PI * newton_r / newton_period()  # his sidereal month, 27 d 7 h 43 min
today_v = TWO * PI * TODAY_DISTANCE / TODAY_MONTH
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    gm=EARTH_GM,
    radius=EARTH_RADIUS,
)
scene.add_body(
    NEWTONS_MOON,
    x=Vector2(newton_r, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, newton_v),
    mass=decimal("1", KILOGRAM),
)
scene.add_body(
    TODAYS_MOON,
    x=Vector2(-TODAY_DISTANCE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, -today_v),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(newton_period() / decimal("4", DIMENSIONLESS))  # a quarter turn
```

### Sources

I. Newton, *The Mathematical Principles of Natural Philosophy*, tr. A. Motte (New York: D. Adee, 1846), Book III, Prop. III and its Corollary, Prop. IV, pp. 391 to 392, read in [Wikisource's validated transcription](https://en.wikisource.org/wiki/Page:Newton's_Principia_(1846).djvu/397) (`simulation/datasets/moon_test.py`, NEWTON_MOON and PROP_IV). The royal foot: the law of 19 frimaire an VIII. D. R. Williams, [Moon Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html), NASA NSSDCA (2024). G M of the Earth and the Sun: IERS Conventions (2010); of the Moon: the GRAIL fields on NASA's PDS (`physics/gravitation/units.py`).
