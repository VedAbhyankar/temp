### The question

On folio 116v Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and let it run off a table 828 punti high; it landed 800 to 1500 punti out. The ball rolled. Where would it land if it slid, where if it rolled, and which agrees with his distances?

### The calculator's answer

Energy at the table's edge: a ball descending $h$ keeps its energy, part of it in spin, with $k = I/(m r²)$:

$$
m g h = ½ m v² (1 + k)
v² = 2gh / (1 + k)
$$

$k = 0$ for a sliding body, $k = 2/5$ for a rolling solid sphere, so $v² = 2gh$ or $(10/7) gh$. Leaving the edge level, it falls $H = 828 punti = 0.778 m$ in

$$ t_f = √(2H/g) = 0.398 s $$

and lands

$$
d = v t_f = √(2gh/(1 + k) × 2H/g)
  = √(4hH / (1 + k))
$$

out: $g$ and the punto cancel. At every height the rolling landing is a fixed part of the sliding one:

$$ d_{roll} / d_{slide} = √(1/(1 + 2/5)) = √(5/7) = 0.845 $$

::: figure plot
xlabel: release height h, punti
ylabel: landing distance d, punti
curve: sliding, d = √(4hH) | math.sqrt(4*x*828) | 250 | 1050
curve: rolling, d = √(4hH/(7/5)) | math.sqrt(4*x*828/1.4) | 250 | 1050 | 4 3
point: folio 116v | 300 | 800
point: folio 116v | 600 | 1172
point: folio 116v | 800 | 1328
point: folio 116v | 828 | 1340
point: folio 116v | 1000 | 1500
caption: The two laws against the release height, with H = 828 punti, and Galileo's five distances: all below both curves, nearer the rolling one, 2 to 5 % short of it.
:::

### In the scene

Ten balls, each named for its height and whether it slides or rolls, leave one table edge, 0.778 m above the ground, as Galileo's ball left his, at the speeds above, with the Earth's real pull on. Each has a watch at the ground. The step is 0.5 ms.

### Look

At $t = 0 s$, the 1000-punti sliding ball leaves at 4.30 m/s and the rolling one at 3.63 m/s: the rolling ball keeps $k/(1 + k) = 2/7$ of its energy in spin.

At $t = 0.3981 s$, all ten land together, at the fall time of 0.398 s:

| height, punti | 300 | 600 | 800 | 828 | 1000 |
|---|---|---|---|---|---|
| rolling, punti | 842 | 1191 | 1376 | 1400 | 1538 |
| sliding, punti | 997 | 1410 | 1628 | 1656 | 1820 |
| folio 116v, punti | 800 | 1172 | 1328 | 1340 | 1500 |

### What it shows

The fall time is the same for every ball; the speed at the edge sets the distance, and the rotation's share of the energy sets the speed. The folio's distances lie below both laws and nearer the rolling one, 2 to 5 % short of it.

### Try

Make the ball a hollow sphere, k = 2/3: its landing is √(3/5) = 0.775 of the sliding one, 1410 punti from 1000.

### The measurement

The folio's distances carry a standard uncertainty from their scatter about d ∝ √h. The rolling law agrees from 1000, 800 and 600 punti and is in tension from 828 and 300 punti (3.16σ and 3.77σ): the 3σ margin decides two of the five verdicts. The sliding law misses every distance by 15σ or more, but the rotation it omits is its model error, wide enough to reach the folio, so its agreement tests nothing.

### Where the model stops

A ball in a groove rolls on two edges, nearer its axis than its radius, which raises k above 2/5; the bend at the table's edge and any slipping take energy too. No source read gives the groove's width, so the rolling law carries no estimate of that model error.

### Sources

Galileo Galilei, working notes, Ms. Gal. 72, folio 116v (Biblioteca Nazionale Centrale, Florence; unpublished in his lifetime), as Drake reads it: the release heights and the five distances are Galileo's, recorded in `simulation/datasets/galileo.py` with their sigmas from the scatter about d = c √h. The table's 828 punti is Drake's reading as quoted in secondary accounts, unverified here. The punto is 0.94 mm (Drake, *Galileo: Pioneer Scientist*, 1990, p. 10). The moment of inertia I = (2/5) m r² is Tier 6's `Ball.inertia`. The Earth's GM and R are those of `physics.gravitation.units`.
