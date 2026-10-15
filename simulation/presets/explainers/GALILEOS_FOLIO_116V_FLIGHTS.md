### The question

Galileo rolled a ball down a ramp from five heights, 300 to 1000 punti, and let it run off a table 828 punti high; it landed 800 to 1500 punti out. If the ball had slid, with the speed a sliding fall gives, where would it have landed?

### The calculator's answer

A ball that slides from a height h down a smooth ramp reaches the table's edge at v = √(2 g h). Leaving the edge horizontally, it falls H in t = √(2H/g), so it lands at d = v t = √(4 h H). Both g and the length of the punto cancel: in punti, d = √(4 × h × 828) for each of Galileo's five heights. The predictions are 997, 1656, 1628, 1410 and 1820 punti, against his 800, 1340, 1328, 1172 and 1500 for the same heights (300, 828, 800, 600 and 1000).

So the sliding law puts every landing beyond Galileo's distance, by an amount that is many times his scatter. The rolling law, d = √(20 h H / 7), lands within 1.2 to 3.8 sigma of his distances, as Tier 8's preset of folio 116v states, and that is the repair. Here the sliding law is run with Tier 1's constant field, labelled: the speed and the fall both use the standard g = 9.80665 m/s², and the landing does not depend on it.

### In the scene

Five balls, each named for its release height, start at the table's edge (0, 828 punti) with v = (√(2 g h), 0) and fall under (0, −g). Each has a watch on the height y = 0 m. The scene is stepped every half millisecond and stops at 0.45 s, a little after the longest fall, which takes √(2 × 0.778 m / g) = 0.399 s.

### Look

Show the velocity arrows. At t = 0 s the five balls are on the table's edge, at 0.778 m, and their speeds are ordered as their heights: the 1000-punti ball is the fastest, at √(2 g × 0.94 m) = 4.29 m/s.

At t = 0.399 s the lowest of them, the 300-punti ball, hits the floor at a horizontal distance of about 997 punti, 0.94 m, from the table's foot, and the others follow.

### What it shows

The law of the sliding ball is a parabola, and it holds its shape: each landing is the same parabola's point, scaled by √h. What fails is the size of the scaling. Galileo's distances grow as √h too, but with a smaller constant, the constant that a ball rolling down the ramp, which loses 2/7 of its energy to spinning, gives. The coupled effect is the rotation of the ball, and the disagreement of this preset is that effect, shown by its absence.

### Try

Change the table's height H: the sliding landings scale as √H, so at 0.5 m they are 0.80 of the ones above. Galileo's distances are fixed by his table, so the disagreement grows or shrinks with the same √H; the preset keeps 828 punti.

### Build it yourself

```python
from simulation.datasets.galileo import HEIGHTS_116V, PUNTO, TABLE_116V
STANDARD_G = decimal("9.80665", METRE_PER_SECOND_SQUARED)
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
table = decimal(TABLE_116V, DIMENSIONLESS) * PUNTO
for text in HEIGHTS_116V:
    drop = decimal(text, DIMENSIONLESS) * PUNTO
    speed = sqrt(decimal("2", DIMENSIONLESS) * STANDARD_G * drop)
    ball = scene.add_object(
        f"Slides from {text}",
        x=Vector2(0.0 * METRE, table),
        v=Vector2(speed, 0.0 * METRE_PER_SECOND),
        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -STANDARD_G),
    )
    scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("0.45", SECOND))
```

### Sources

Galileo Galilei, *Discorsi e dimostrazioni matematiche* (1638), Fourth Day, folio 116v of Ms. Gal. 72 as Drake reads it: the release heights and the five distances are Galileo's, recorded in `simulation/datasets/galileo.py` with their sigmas from the scatter about d = c √h. The table's 828 punti is Drake's reading as quoted in secondary accounts, unverified here. The punto is 0.94 mm (Drake, *Galileo: Pioneer Scientist*, 1990, p. 10). The standard g is the 1901 value. Galileo's rolling law, which this preset does not use, is in Tier 8's preset of the same folio.
