### The question

In 1619 Kepler printed, in the fifth book of Harmonices mundi, the periods of the six planets he knew and their distances from the Sun, the distances found "per accuratissimas Tychonis Brahei observationes". In chapter 3 of that book he states the law they keep: the periods are in the sesquialter proportion of the mean distances, T ∝ a^(3/2). How well do his figures keep it, how well do today's, and what does Newton's gravitation add to Kepler's law?

### The calculator's answer

Kepler's table (Book V, chapter 4, pp. 193 and 195 of the 1619 printing), his periods in days and sixtieths of a day, his distances in parts of which the Earth's mean distance holds 1000. The mean distance a is half the sum of the extremes:

| Planet | Period, as printed | Aphelion, perihelion | a | 365.25 d × (a / 1000)^(3/2) |
|---|---|---|---|---|
| Mercury | 87 d 58 | 470, 307 | 388.5 | 88.45 d |
| Venus | 224 d 42 | 729, 719 | 724 | 225.01 d |
| the Earth | 365 d 15 | 1018, 982 | 1000 | 365.25 d |
| Mars | 686 d 59 | 1665, 1382 | 1523.5 | 686.84 d |
| Jupiter | 4332 d 37 | 5451, 4949 | 5200 | 4331.07 d |
| Saturn | 10759 d 12 | 10052, 8968 | 9510 | 10711.76 d |

The printing labels Mercury's pair of distances "Saturni", a misprint in the table's last row. The law misses Kepler's own periods by −0.54% (Mercury) to +0.44% (Saturn); the logarithmic residuals have a standard deviation of 0.32% with five degrees of freedom, the Earth's row being the unit. Kepler printed no uncertainty, so that 0.32% is the σ his figures carry here, estimated from their scatter about his law: it can test the other laws a universe might have, and cannot test his own (A0.40).

Newton derived the law and corrected it. Two bodies of masses M and m circling their common centre on an ellipse of semi-major axis a take

T = 2π √(a³ / G (M + m)).

The planet's own mass enters. Kepler's form, T = 2π √(a³ / G M), holds only for a planet of no mass. Jupiter's mass is 1/1047 of the Sun's (DE440's G M of each), so Newton shortens Jupiter's period by a factor √(1 + 1/1047.35) = 1.000477, 2.07 days.

JPL's mean elements (Table 1, valid 1800 to 2050) give a in au and the rate of each planet's mean longitude; 360° over that rate is the sidereal period. With G M of the Sun, 1.32712440041 × 10²⁰ m³/s², and of each planet from DE440, Newton's two-body period matches JPL's to 2.3 × 10⁻⁶ (Mercury) to 3.3 × 10⁻⁵ (Saturn); that scatter, 1.97 × 10⁻⁵, is what the planets' pulls on one another do to the mean elements, and it serves as the σ of JPL's periods. Kepler's massless form then predicts:

| Planet | 2π √(a³ / G M☉) | JPL | Separation |
|---|---|---|---|
| Mercury | 87.9695 d | 87.9693 d | 0.12 σ |
| Venus | 224.703 d | 224.701 d | 0.42 σ |
| the Earth | 365.258 d | 365.256 d | 0.27 σ |
| Mars | 686.993 d | 686.980 d | 0.95 σ |
| Jupiter | 4334.76 d | 4332.82 d | 22.8 σ |
| Saturn | 10757.07 d | 10755.88 d | 5.6 σ |

Jupiter's own mass shows plainly: JPL's period is 0.045% shorter than the massless law gives, 1.94 days. Newton's mass term alone shortens it by 0.048%, 2.07 days; the 2.9 × 10⁻⁵ between them is 1.5 of the σ that the planets' pulls on one another leave. Saturn's mass, 1/3498 of the Sun's, shows just past the threshold. Kepler's figures, good to a few parts in a thousand, could not show it. The evidence table holds these six rows.

### In the scene

The Sun and the six planets, each with its mass from DE440 (G M over G), in a plane, gravitation between every pair, stepped by velocity Verlet every 6 hours. Each planet starts at its perihelion, r = a (1 − e), in the direction of its longitude of perihelion in JPL's Table 1, at the perihelion speed √(G (M + m)(1 + e) / r), at right angles to the Sun's line. The Sun moves at (6.39, −12.45) m/s, so that the system's centre of mass stands still. The scene stops at 88 days, one turn of Mercury.

### Look

At t = 0. Mercury is 46.001 million km from the Sun moving at 58 976.7 m/s relative to it; Saturn is 1349.8 million km out.

At t = 22 days (1 900 800 s). Mercury has turned 112.96° about the Sun from its start; Venus, 35.70°; the Earth, 22.40°; Jupiter, 2.02°. Mercury runs fastest near the Sun, as the second law says.

At t = 44 days (3 801 600 s). Mercury, at (−1.51283 × 10¹⁰, −6.82179 × 10¹⁰) m with the Sun at (2.56 × 10⁷, −4.65 × 10⁷) m, is 69.835 million km from the Sun, 180.01° round from its start: its aphelion, at a (1 + e) = 69.817 million km for the ellipse alone, inside the run's range of ± 7 × 10⁷ m on x. Its speed relative to the Sun is 38 848 m/s, against r_p v_p / r_a = 38 858 m/s for a pure ellipse.

At t = 88 days (7 603 200 s). Mercury is 46.0005 million km from the Sun, 0.09° past its start: one period of 87.9693 days has passed, and 0.031 day more carries it 0.20° on at its perihelion rate of 6.4° a day. The step of 6 hours leaves Mercury 0.1° behind the true motion after a turn (a run of the Sun and Mercury alone at 12 hours leaves it 0.42° behind, at 6 hours 0.105°: the lag goes as dt²); the ranges, ± 1.6 × 10⁸ m on x, hold that lag. The Earth has turned 88.65°, Jupiter 8.06°, Saturn 3.29°. The system's energy, −1.94597 × 10³⁵ J, and its angular momentum are kept within their ranges.

The Environment panel flags A5.1 in this scene. Gravitation acts at once in the engine, and light takes 4850 s to cross the scene, 0.0062 of the time in which the planets move, past the engine's tolerance of 0.001 (A11.52). The flag is the engine's warning that the idealization is pushed here: a pull that crossed the scene at the speed of light would arrive from where each planet was up to 81 minutes earlier. The run's figures are Newton's, with the pull at once.

### What it shows

Kepler's third law holds in Kepler's own table to a few parts in a thousand, and in JPL's to a few parts in a hundred thousand once each planet's mass is put beside the Sun's. The step from Kepler's form to Newton's is visible in today's data, 22.8 σ for Jupiter, and invisible in 1619's. The power 3/2 itself is a statement about the force: [The third law of an inverse-cube universe](preset:THIRD_LAW_INVERSE_CUBE) shows the planets' periods under any other power, and Kepler's table rejects them by hundreds of its standard deviations.

### Try

Raise the step to 12 hours: Mercury ends its turn 0.4° short of where the 6-hour run has it, and its ranges widen to hold the lag. Bend A5.3 to 3 before the run: the evidence table sets the inverse cube's periods, T ∝ a², beside Kepler's table and JPL's, and every row disagrees.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("21600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Sun",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("6.38847", METRE_PER_SECOND), decimal("-12.4467", METRE_PER_SECOND)),
    mass=decimal("1.988410e30", KILOGRAM),
    radius=decimal("695700000", METRE),
)
scene.add_body(
    "Mercury",
    x=Vector2(decimal("9.9895188e9", METRE), decimal("4.4903255e10", METRE)),
    v=Vector2(decimal("-57562.88", METRE_PER_SECOND), decimal("12794.85", METRE_PER_SECOND)),
    mass=decimal("3.301000e23", KILOGRAM),
)
scene.add_body(
    "Venus",
    x=Vector2(decimal("-7.1359707e10", METRE), decimal("8.0367401e10", METRE)),
    v=Vector2(decimal("-26359.03", METRE_PER_SECOND), decimal("-23422.79", METRE_PER_SECOND)),
    mass=decimal("4.867310e24", KILOGRAM),
)
scene.add_body(
    "Earth",
    x=Vector2(decimal("-3.2934004e10", METRE), decimal("1.4336408e11", METRE)),
    v=Vector2(decimal("-29511.43", METRE_PER_SECOND), decimal("-6793.363", METRE_PER_SECOND)),
    mass=decimal("6.045630e24", KILOGRAM),
)
scene.add_body(
    "Mars",
    x=Vector2(decimal("1.8887154e11", METRE), decimal("-8.3868468e10", METRE)),
    v=Vector2(decimal("10760.47", METRE_PER_SECOND), decimal("24205.72", METRE_PER_SECOND)),
    mass=decimal("6.416910e23", KILOGRAM),
)
scene.add_body(
    "Jupiter",
    x=Vector2(decimal("7.1634220e11", METRE), decimal("1.8830948e11", METRE)),
    v=Vector2(decimal("-3479.794", METRE_PER_SECOND), decimal("13249.23", METRE_PER_SECOND)),
    mass=decimal("1.898520e27", KILOGRAM),
)
scene.add_body(
    "Saturn",
    x=Vector2(decimal("-6.1205634e10", METRE), decimal("1.3484353e12", METRE)),
    v=Vector2(decimal("-10163.69", METRE_PER_SECOND), decimal("-474.0677", METRE_PER_SECOND)),
    mass=decimal("5.684580e26", KILOGRAM),
)
scene.stop_at_time(decimal("7603200", SECOND))
```

### Sources

J. Kepler, Harmonices mundi libri V (Linz, 1619), Book V, chapters 3 and 4, read from the Internet Archive's scan (leaves n284, n286); E. M. Standish and J. G. Williams, Approximate Positions of the Planets (JPL), Table 1; R. S. Park et al., AJ 161, 105 (2021), DE440; I. Newton, Principia, Book I, Prop. LIX (the two-body period) and Book III, Phaenomena; MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/third_law.py.
