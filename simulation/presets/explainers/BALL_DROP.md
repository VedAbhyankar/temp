### The question

A ball is let go from rest 20 m above the ground. When does it land, and how fast is it going then?

### The calculator's answer

Near the ground the Earth's pull is

$$ g = G M / R² = 9.820 m/s² $$

from the Earth's $G M = 3.986004418 × 10¹⁴ m³/s²$ and mean radius $R = 6 371 008.8 m$. With $g$ constant the height is $y(t) = h − ½gt²$, and the ball lands when $y = 0$:

$$
t = √(2h/g)
= √(40 m / 9.820 m/s²)
= 2.018 s
$$

$$ v = √(2gh) = 19.82 m/s $$

### In the scene

The 1 kg Ball is let go at $y = 20 m$ with the Earth's real pull on: the scene pulls it with $G M / r²$ toward the Earth's centre, $r$ its distance from the centre. A watch stops the run at the ground. The step is 1 ms.

### Look

::: figure run
mark: 1 | t = 1 s: 4.9 m fallen
mark: 2 | t = 2 s: 19.6 m fallen
caption: The ball's height against time, read from the run: the parabola $y = h − ½gt²$, ending at the landing, 2.019 s. The dots mark 1 s and 2 s; the second second's drop, 14.7 m, is three times the first's 4.9 m.
:::

At $t = 0 s$, the ball hangs at $y = 20 m$, at rest.

At $t = 1 s$, $y = 15.09 m$: it has fallen 4.9 m and moves down at 9.82 m/s.

At $t = 2 s$, $y = 0.37 m$, moving at 19.64 m/s. It fell 14.7 m in this second, three times the 4.9 m of the first.

At $t = 2.019 s$ the watch notices the landing and the run stops. The landing lies in

$$ 2.018 s ≤ t ≤ 2.020 s $$

around the calculator's 2.018 s, where the ball moves at 19.82 m/s.

### What it shows

Uniformly accelerated fall: $v ∝ t$ and the distance fallen $∝ t²$, so the distances in successive seconds go as 1 : 3. The scene's inverse-square pull weakens over the 20 m by

$$
g(h)/g(0) = R²/(R + h)²
≈ 1 − 2h/R
= 1 − 6 × 10⁻⁶
$$

too little to move the landing by a microsecond, so the constant $g$ of the calculator holds. The ball's 1 kg plays no part.

### Try

Start the ball at 80 m: it lands at 4.04 s, twice the time for four times the height. Set the planet to the Moon, $g = 1.62 m/s²$: the 20 m drop takes 4.96 s and ends at 8.06 m/s.

### The measurement

Riccioli and Grimaldi timed balls dropped from the towers of Bologna with a pendulum beating sixths of a second (*Almagestum Novum*, 1651, p. 387). Fitted as $h ∝ t^b$, their heights give $b = 1.992 ± 0.059$ (one standard uncertainty). With the air's share of their falls, 0.06 in $b$, added to the uncertainty, the distance from the law's 2 is

$$ (2 − 1.992) / √(0.059² + 0.06²) = 0.09 $$

standard uncertainties. They agree.

### Where the model stops

No air, every body falling alike (A0.14), and a still Earth: its turning, left out, would add up to 0.034 m/s² at the equator (A2.10).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 1 (units, measurement, dimensional analysis) and Lec. 2 (one-dimensional kinematics); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (velocity as the derivative of position). The Earth's G M and radius: physics/gravitation/units.py, from the sources in docs/notes/tier_notes/tier5.md. G. B. Riccioli, *Almagestum Novum*, tomus I, pars posterior, Bologna (1651), liber IX, sectio IV, caput XXVI, pp. 384-387, the table "Ordo experimentorum".
