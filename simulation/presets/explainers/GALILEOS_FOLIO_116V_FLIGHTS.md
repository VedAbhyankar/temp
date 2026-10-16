### The question

Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and let it run off a table 828 punti high; it landed 800 to 1500 punti out. The ball rolled. Where would a ball land if it slid, and where if it rolled, under the Earth's real pull, and how well does each law agree with his distances?

### The calculator's answer

Energy at the table's edge. A ball of mass m and radius r falls a height h. Without slipping its angular speed is ω = v/r, and energy is kept: m g h = ½ m v² + ½ I ω² = ½ m v² (1 + I/(m r²)). With k = I/(m r²), v² = 2 g h / (1 + k). A sliding body has no rotation, k = 0. A solid sphere has I = (2/5) m r² (Tier 6's `Ball.inertia`), so k = 0.4 and v² = (10/7) g h. The mass and the radius cancel from k.

Landings. Leaving the edge horizontally, each ball falls H in t = √(2H/g), so d = v t and d² = 4 h H/(1 + k). With g and the punto cancelled, the sliding landing is √(4 h H) and the rolling landing √(20 h H / 7), both in punti.

The pull at the surface is G M / R² = 9.8202 m/s² (`engine.tier5_gravitation.units`), and H = 828 punti = 0.77832 m, so the fall takes 0.39814 s.

### The comparison

Each row's prediction, Galileo's distance from the same height, and the comparison's verdict. The separation is the comparison's nominal number of standard deviations; the least is the least separation that the prediction's range allows, and the verdict is read from it.

The sliding law omits the rotation, so its model error is the difference between the two landings, and its range carries it. That range is wide, 18 % of the landing. Its nominal separation is 15 to 17 σ, but its least separation falls to 1.2 to 3.8 σ: the range is wide enough to reach his distance.

The rolling law's own model error is not estimated: a ball in a groove rolls on two edges, nearer its axis than its radius, which raises k above 2/5 and lowers the speed; the bend from the ramp to the table and any slipping take energy too. No source read here gives the groove's width or the bend's loss, so the rolling rows carry no model error and the estimate is open (item 72). Its separations are 1.80 σ (1000 punti), 3.16 σ (828), 2.55 σ (800), 1.18 σ (600) and 3.77 σ (300). Three rows agree and two are in tension, the verdicts the comparison gives.

### In the scene

Ten balls, each named for its height and whether it slides or rolls, leave the table's edge at y = 0.77832 m above the Earth's surface with the speeds of the energy above. Each has mass 1 kg, so the planet's pull acts on it (`scene.set_planet("earth")`), and each starts 0.1 m further along from the one before, so that their mutual pulls are defined. Each has a watch on the height y = 0 m. The scene is stepped every half millisecond and stops at 0.45 s.

### Look

Show the velocity arrows. At t = 0 s the rolling balls leave more slowly than the sliding ones from the same height, since they keep a part of their energy as spin: the 1000-punti sliding ball leaves at 4.297 m/s, and the rolling one at 3.631 m/s.

At t = 0.398 s the balls reach the floor. The 300-punti sliding ball lands 0.937 m from the table's foot, and the 300-punti rolling ball 0.792 m; each landing is its prediction in punti times the punto, 0.94 mm.

### What it shows

The two laws have one shape and differ by a factor: the rolling speed is √(10/7) / √2 = 0.845 of the sliding speed, and the landings have the ratio 0.845 too. The difference is the rotational share of the energy, 2/7 of the total for a solid sphere. The sliding law is the model that omits it; the rolling law is the model that includes it, with the groove and the slipping left out.

### Try

Change the ball's shape: a hollow sphere has I = (2/3) m r², so k = 2/3 and its rolling landing is √(4/(5/3)) = 0.775 of the sliding one. The comparison then moves the rolling row, and the verdicts with it.

### Build it yourself

```python
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier6_rotation.shapes import Ball
from simulation.datasets.galileo import HEIGHTS_116V, PUNTO, TABLE_116V
BALL_MASS = decimal("1", KILOGRAM)
BALL_RADIUS = decimal("0.01", METRE)
BALL = Ball(BALL_RADIUS)
SPACING = decimal("0.1", METRE)
k = BALL.inertia(BALL_MASS) / (BALL_MASS * BALL_RADIUS * BALL_RADIUS)
FLIGHTS = [(text, False) for text in HEIGHTS_116V] + [(text, True) for text in HEIGHTS_116V]
scene.set_axes(2)
scene.set_planet("earth")
scene.set_step_size(decimal("0.0005", SECOND))
g = EARTH_GM / (EARTH_RADIUS * EARTH_RADIUS)
table = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
for index, (text, rolls) in enumerate(FLIGHTS):
    drop = decimal(text, DIMENSIONLESS) * PUNTO
    share = decimal("2", DIMENSIONLESS) / (1.0 + k) if rolls else decimal("2", DIMENSIONLESS)
    speed = sqrt(share * g * drop)
    label = f"{'Rolls' if rolls else 'Slides'} from {text}"
    ball = scene.add_body(
        label,
        Vector2(SPACING * float(index), table),
        Vector2(speed, 0.0 * METRE_PER_SECOND),
        BALL_MASS,
    )
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("0.45", SECOND))
```

### Sources

Galileo Galilei, working notes, Ms. Gal. 72, folio 116v (Biblioteca Nazionale Centrale, Florence; unpublished in his lifetime), as Drake reads it: the release heights and the five distances are Galileo's, recorded in `simulation/datasets/galileo.py` with their sigmas from the scatter about d = c √h. The table's 828 punti is Drake's reading as quoted in secondary accounts, unverified here. The punto is 0.94 mm (Drake, *Galileo: Pioneer Scientist*, 1990, p. 10). The moment of inertia I = (2/5) m r² is Tier 6's `Ball.inertia`. The Earth's GM and R are those of `engine.tier5_gravitation.units`.
