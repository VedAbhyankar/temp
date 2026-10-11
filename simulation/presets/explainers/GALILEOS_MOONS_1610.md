### The question

On 7 January 1610, in the first hour after sunset at Padua, Galileo saw three small stars in a line with Jupiter, two to the east and one to the west. On the 8th all three stood to the west. By the 13th he had seen four, and he wrote in the *Sidereus nuncius* that they move about Jupiter "as Venus and Mercury round the Sun". From the 12th he measured their distances from the planet in minutes of arc, "within an error of one or two minutes". Two years later, in the *Discorso* on floating bodies, he printed their periods: 1 d 18½ h, 3 d 13⅓ h, 7 d 4 h and 16 d 18 h. Does Newton's law, run from where the moons stood on the first night, put them where he saw them on the nights after? Which period did he measure? And how heavy do his periods make Jupiter?

### The calculator's answer

The places. Each moon moves on a circle about Jupiter, and the Earth sees the circle edge on: a moon at distance a and angle θ shows at a cos θ from the planet along the line of the sky, and a / Δ is its greatest elongation, Δ the Earth's distance from Jupiter (4.28 au in January 1610, 2.3′ for Io, 10.1′ for Callisto). JPL's Horizons gives each moon's offset on the first night; the run starts every moon there and lets Jupiter's pull carry it.

The period. Galileo counted the returns of like configurations, and a configuration is seen along the line of sight, which turns once round with Jupiter in its 11.86-year orbit. The count gives the synodic period, 1/T_syn = 1/T_sid − 1/T_J: 42.477, 85.298, 171.993 and 402.085 h from NASA's sidereal periods. Its uncertainty has two parts: the grain he states ("quasi meza", "un terzo", "prossimamente" to the hour), read as a maximum of half the grain, and the timing of a configuration, σ_t = σ_x T / (2πA), the dot's error over its fastest speed, divided over the N = B / T turns counted between the first night and April 1611 (B = 449 days, an estimate): σ_T = √2 σ_x T² / (2πA B). The periods are 42.50 ± 0.15 h, 85.33 ± 0.11 h, 172.00 ± 0.33 h and 402.0 ± 0.55 h.

The weight. Turned sidereal, each period with JPL's radius gives Jupiter's G M by the third law, n² a³ = G (M + m)(1 + 3/2 J2 (R/a)²) plus the other moons' mean pulls, each taken as a ring.

### In the scene

The plane of the orbits seen from Jupiter's north, the Earth straight down the page: east on the sky is to the left. Jupiter at the centre with JPL's G M, 126 686 531.9 km³/s²; Io, Europa, Ganymede and Callisto on circles of JPL's radii, 421 800 to 1 882 700 km, at the speeds of NASA's sidereal periods, started at sunset + 1 h on 7 January (16 h 48 min UT). The step is an hour; velocity Verlet's phase error over Io's 5.8 turns is about 0.08′, a fifteenth of Galileo's σ. The run lasts to 17 January, 21 h UT.

### Look

#### 7 January, the start

Io and Europa stand 2.24′ and 2.31′ east, close enough to show as one dot; Callisto 9.1′ east; Ganymede 5.4′ west. Galileo drew two dots east and one west.

#### 8 January

Io, Europa and Ganymede all west, 1.9′, 3.1′ and 4.8′, nearly equal steps, as he drew them. Callisto stands 10.0′ east, and his drawing has nothing there.

#### 17 January, five hours after sunset

Europa and Ganymede, 3.49′ and 3.86′ east, have drawn apart by 0.37′: he saw a third moon "emerge" 20″ from the eastern one.

The evidence table:

| Theory | Prediction | Beside | Verdict |
|---|---|---|---|
| The synodic period | 42.477, 85.298, 171.993, 402.085 h | Galileo's 42.50, 85.33, 172.0, 402.0 h | agrees, 0.16, 0.31, 0.02, 0.15σ |
| The sidereal period | 42.459, 85.228, 171.709, 400.536 h | the same | agrees, 0.28, 0.93, 0.89, 2.66σ |
| JPL's G M of Jupiter | 1.266865 × 10¹⁷ m³/s² | G M from each of Galileo's periods | agrees, 0.04 to 0.24σ |
| The third law today, with J2 and the moons | each moon's G M, within its radius's 100 km | JPL's G M | agrees, all four |
| The synodic period of Callisto | 16.75 d | the *Sidereus*'s "half a month" | undecided |

His dots, east positive, the run's offset over his hour ± ½ h beside the minutes he printed (σ = 1.15′ on each interval he measured, √k × 1.15′ on a distance he gives as a sum of k), all agreeing:

| January 1610, after sunset | Moon | The run | Galileo | Separation |
|---|---|---|---|---|
| 12, +1 h | Ganymede | 3.56 ± 0.16′ | 2′ | 1.35σ |
| 12, +1 h | Europa | −3.43 ± 0.07′ | −2′ | 1.24σ |
| 13, +1 h | Europa | 1.59 ± 0.23′ | 2′ | 0.36σ |
| 13, +1 h | Ganymede | −1.14 ± 0.20′ | −1′ | 0.12σ |
| 13, +1 h | Io | −1.71 ± 0.21′ | −2′ (two intervals) | 0.18σ |
| 13, +1 h | Callisto | −2.23 ± 0.15′ | −3′ (three) | 0.39σ |
| 15, +3 h | Io | −2.10 ± 0.11′ | −2′ | 0.09σ |
| 15, +3 h | Europa | −2.98 ± 0.14′ | −4′ (two) | 0.62σ |
| 15, +3 h | Ganymede | −5.05 ± 0.09′ | −6′ (three) | 0.47σ |
| 15, +3 h | Callisto | −8.40 ± 0.08′ | −10′ (four) | 0.69σ |
| 15, +7 h | Europa | −3.40 ± 0.07′ | −3′ | 0.35σ |
| 15, +7 h | Ganymede | −4.63 ± 0.12′ | −4′ (two) | 0.38σ |
| 15, +7 h | Callisto | −8.71 ± 0.07′ | −8½′ (three) | 0.10σ |
| 16, +1 h | Io | 2.00 ± 0.14′ | 0′ 40″ | 1.15σ |
| 16, +1 h | Europa and Ganymede | −1.75 ± 0.25′ | −0′ 40″ | 0.93σ |
| 16, +1 h | Callisto | −9.67 ± 0.03′ | −8′ | 1.45σ |
| 17, +½ h | Europa and Ganymede | 3.13 ± 0.27′ | 3′ | 0.12σ |
| 17, +½ h | Callisto | −9.75 ± 0.02′ | −11′ | 1.08σ |

### What it shows

Four bodies moving about another, seen edge on, look like dots sliding along a line; the line hides the depth, and the dots cross, merge and vanish behind the planet. Galileo's minutes of arc, read with his own "one or two minutes", fit Newton's law run from one night's places for the ten nights after. His periods fit those of the configurations, the synodic ones, closest: Callisto's 16 d 18 h matches the synodic month to five minutes and lies 1 h 28 min from the sidereal one, 2.7σ. Within 3σ the sidereal periods agree too, so the figures alone do not exclude them; the reading as synodic rests on how he counted. Jupiter's parallax, which turns the Earth's line of sight 4.7° less than the Sun's over the count (an estimate), shortens the periods seen from the Earth by up to 12 min, Callisto's, a third of its σ. And the four periods weigh Jupiter within a third of a percent, seventy-seven years before Newton wrote the law that weighs it.

### Try

Start the run on 12 January and read the offsets on the 15th. Halve Jupiter's G M: the moons drift out, the dots spread past Galileo's within a night or two. Shorten the step to 600 s: the offsets move by under 0.1′.

### Build it yourself

```python
day, ut = FIRST_NIGHT, _start_ut()
delta = earth_jupiter_au(day, ut) * AU_METRES
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Jupiter",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    gm=jupiter_gm().value,
    radius=decimal("71492000", METRE),
)
for moon in MOONS:
    a = Quantity(jpl_axis(moon).value, METRE)
    east, rate = _horizons_offset(moon, day, ut)
    cosine = max(-1.0, min(1.0, -east / ARCMINUTES_PER_RADIAN * delta / a.value))
    sine = math.sqrt(1.0 - cosine * cosine) * (-1.0 if rate < 0.0 else 1.0)
    c, s = decimal(repr(cosine), DIMENSIONLESS), decimal(repr(sine), DIMENSIONLESS)
    speed = TWO * PI * a / Quantity(sidereal_period(moon).value, SECOND)
    scene.add_body(moon, x=Vector2(c * a, s * a), v=Vector2(-s * speed, c * speed),
                   mass=decimal("1", KILOGRAM))
```

### Sources

G. Galilei, [*Sidereus nuncius*](https://www.gutenberg.org/ebooks/46036) (Venice, 1610), in E. S. Carlos's translation (1880), Project Gutenberg; G. Galilei, [*Discorso intorno alle cose che stanno in su l'acqua*](https://it.wikisource.org/wiki/Discorso_intorno_alle_cose_che_stanno_in_su_l%27acqua_o_che_in_quella_si_muovono) (Florence, 1612), *Opere* IV, pp. 63 to 64, on Wikisource; JPL's [satellite mean elements](https://ssd.jpl.nasa.gov/sats/elem/sep.html), [satellite physical parameters](https://ssd.jpl.nasa.gov/sats/phys_par/sep.html) and [Horizons](https://ssd.jpl.nasa.gov/horizons/); NASA's [Jovian satellite](https://nssdc.gsfc.nasa.gov/planetary/factsheet/joviansatfact.html) and [Jupiter](https://nssdc.gsfc.nasa.gov/planetary/factsheet/jupiterfact.html) fact sheets (`simulation/datasets/galileo_moons.py`).
