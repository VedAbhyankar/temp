### The question

On folio 116v Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and let it run off a table 828 punti high; it landed 800 to 1500 punti out. The ball rolled. Where would it land if it slid, where if it rolled, and which agrees with his distances?

### The calculator's answer

Energy at the table's edge: a ball descending h keeps m g h = ½ m v² (1 + k), with k = I / (m r²): k = 0 for a sliding body, k = 2/5 for a rolling solid sphere, so v² = 2gh or (10/7) gh. Leaving the edge level, it falls H = 828 punti = 0.778 m in √(2H/g) = 0.398 s and lands d = √(4hH / (1 + k)) out: g and the punto cancel. The rolling landing is √(5/7) = 0.845 of the sliding one at every height.

### In the scene

Ten balls, each named for its height and whether it slides or rolls, leave their table edges 0.778 m above the ground at the speeds above, with the Earth's real pull on. Each has a watch at the ground. The step is 0.5 ms.

### Look

At t = 0 s, the 1000-punti sliding ball leaves at 4.30 m/s and the rolling one at 3.63 m/s: the rolling ball keeps 2/7 of its energy in spin.

At t = 0.3981 s, all ten land together, at the fall time of 0.398 s. The rolling balls land 842, 1191, 1376, 1400 and 1538 punti from their tables' feet for the heights 300, 600, 800, 828 and 1000 punti; the sliding ones 997, 1410, 1628, 1656 and 1820 punti. Galileo's folio gives 800, 1172, 1328, 1340 and 1500.

### What it shows

The fall time is the same for every ball; the speed at the edge sets the distance, and the rotation's share of the energy sets the speed. The folio's distances lie below both laws and nearer the rolling one, 2 to 5 % short of it.

### Try

Make the ball a hollow sphere, k = 2/3: its landing is √(3/5) = 0.775 of the sliding one, 1410 punti from 1000.

### The measurement

The folio's distances, with a standard uncertainty from their scatter about d ∝ √h (11 to 21 punti), against each law. The rolling law agrees from 1000, 800 and 600 punti (1.80σ, 2.55σ, 1.18σ) and is in tension from 828 and 300 punti (3.16σ, 3.77σ): the margin of 3σ decides two of the five verdicts. The sliding law misses each distance by 15 to 17 standard uncertainties, but it carries the rotation it omits as its model error, a range wide enough to reach the folio, and its verdicts read 1.1σ to 1.3σ, agrees: a law with a model error that large is too loose to be tested by these data.

### Where the model stops

A ball in a groove rolls on two edges, nearer its axis than its radius, which raises k above 2/5; the bend at the table's edge and any slipping take energy too. No source read gives the groove's width, so the rolling law carries no estimate of that model error.

### Build it yourself

```python
from mathematics.units_dynamics import KILOGRAM
from physics.gravitation.units import EARTH_GM, EARTH_RADIUS
from physics.rotation.shapes import Ball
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

Galileo Galilei, working notes, Ms. Gal. 72, folio 116v (Biblioteca Nazionale Centrale, Florence; unpublished in his lifetime), as Drake reads it: the release heights and the five distances are Galileo's, recorded in `simulation/datasets/galileo.py` with their sigmas from the scatter about d = c √h. The table's 828 punti is Drake's reading as quoted in secondary accounts, unverified here. The punto is 0.94 mm (Drake, *Galileo: Pioneer Scientist*, 1990, p. 10). The moment of inertia I = (2/5) m r² is Tier 6's `Ball.inertia`. The Earth's GM and R are those of `physics.gravitation.units`.
