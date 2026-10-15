### The question

Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and let it run off a table 828 punti high; it landed 800 to 1500 punti out. The ball rolled. If it had slid instead, with the speed a sliding fall gives, or if it had rolled, with the speed a rolling ball gives, where would it land under the Earth's real pull?

### The calculator's answer

A body that slides from a height h reaches the table's edge at v = √(2 g h). A rolling solid sphere, with its spin, reaches it at v = √(10 g h / 7). Leaving the edge horizontally, either falls H in t = √(2H/g), so it lands at d = v t: d = √(4 h H) sliding and d = √(20 h H / 7) rolling. Both g and the length of the punto cancel, so the landings are in punti and do not depend on the planet.

The g is the Earth's real pull at its surface, G M / R² = 9.8202 m/s², from the Earth's constants of Tier 5 (`engine.tier5_gravitation.units`). Here H = 828 punti = 0.77832 m, so t = √(2 × 0.77832 / 9.8202) = 0.39814 s.

The sliding predictions are 1820, 1656, 1628, 1410 and 997 punti, and the rolling ones 1538, 1400, 1376, 1191 and 842. Galileo's distances for the same heights (1000, 828, 800, 600 and 300) are 1500, 1340, 1328, 1172 and 800.

### The verdict names the cause

The sliding law disagrees with Galileo's distances at 14 to 17 sigma, and the rolling law agrees with them at 1.2 to 3.8 sigma. The sliding law is this preset's stated idealisation; the ball did not slide. Its disagreement is the rolling of the ball, which the rolling rows show. The rolling speed, v² = 10 g h / 7, is derived in Tier 6 (rotation) and Tier 8 (rolling without slipping); Tier 1 takes it as stated.

### In the scene

Ten balls, each named for its height and whether it slides or rolls, leave the table's edge (y = 0.77832 m above the Earth's surface) with the speeds above, the sliding balls first. Each carries a mass of 1 kg, so that the planet's pull acts on it (`scene.set_planet("earth")`), and each starts 0.1 m further along the table from the one before, so that their mutual pulls are defined. Each has a watch on the height y = 0 m. The scene is stepped every half millisecond and stops at 0.45 s, after the fall of 0.398 s.

### Look

Show the velocity arrows. At t = 0 s the rolling balls have slower speeds than the sliding ones from the same height, since they put a part of their energy into spin: the 1000-punti sliding ball leaves at 4.297 m/s, and the rolling one at 3.631 m/s.

At t = 0.398 s the balls reach the floor. The 300-punti sliding ball lands 0.937 m from the table's foot, and the 300-punti rolling ball 0.792 m; each landing is its prediction in punti times the punto, 0.94 mm.

### What it shows

The shape of the flight is the same for both: each landing is a parabola's point, scaled by √h. The sizes differ by the factor √(10/7) / √2 = 0.845 between the rolling and sliding speeds, and that factor is the difference between Galileo's distances and the sliding law's. The rolling ball's kinetic energy is shared between its motion and its spin, and that sharing is the coupled effect.

### Try

Set the table's height H: both landings scale as √H, so at half the height they are 0.707 of these. The ratio of the rolling to the sliding landing, 0.845, does not change with H.

### Build it yourself

```python
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier2_dynamics.units import KILOGRAM
from simulation.datasets.galileo import HEIGHTS_116V, PUNTO, TABLE_116V
BALL_MASS = decimal("1", KILOGRAM)
SPACING = decimal("0.1", METRE)
FLIGHTS = [(text, False) for text in HEIGHTS_116V] + [(text, True) for text in HEIGHTS_116V]
scene.set_axes(2)
scene.set_planet("earth")
scene.set_step_size(decimal("0.0005", SECOND))
g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
table = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
for k, (text, rolls) in enumerate(FLIGHTS):
    drop = decimal(text, DIMENSIONLESS) * PUNTO
    share = decimal("10", DIMENSIONLESS) / 7 if rolls else decimal("2", DIMENSIONLESS)
    speed = sqrt(share * g * drop)
    label = f"{'Rolls' if rolls else 'Slides'} from {text}"
    ball = scene.add_body(
        label,
        Vector2(SPACING * float(k), table),
        Vector2(speed, 0.0 * METRE_PER_SECOND),
        BALL_MASS,
    )
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("0.45", SECOND))
```

### Sources

Galileo Galilei, *Discorsi e dimostrazioni matematiche* (1638), Fourth Day, folio 116v of Ms. Gal. 72 as Drake reads it: the release heights and the five distances are Galileo's, recorded in `simulation/datasets/galileo.py` with their sigmas from the scatter about d = c √h. The table's 828 punti is Drake's reading as quoted in secondary accounts, unverified here. The punto is 0.94 mm (Drake, *Galileo: Pioneer Scientist*, 1990, p. 10). The Earth's GM and R are those of `engine.tier5_gravitation.units`. The rolling speed √(10 g h / 7) is the solid sphere's, derived in Tier 6 and Tier 8; here it is taken as stated.
