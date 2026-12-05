### The question

Three balls are let go together from 4.9 m, 19.6 m and 44.1 m, heights as 1 : 4 : 9. When does each land?

### The calculator's answer

From rest, $h = ½gt²$, so with $g = 9.820 m/s²$

$$ t = √(2h/g) $$

| $h$, m | 4.9 | 19.6 | 44.1 |
|---|---|---|---|
| $t$, s | 0.999 | 1.998 | 2.997 |

Heights as the squares give times as their roots, whatever $g$ is:

$$ h₁ : h₂ : h₃ = 1 : 4 : 9  ⇔  t₁ : t₂ : t₃ = 1 : 2 : 3 $$

Galileo's theorem: distances fallen from rest are as the squares of the times.

### In the scene

Three balls at rest at their three heights, sharing the Earth's surface pull, $−9.820 m/s²$. Each has a watch at the ground; the run stops when the highest lands. The strobe marks each ball every half second. The step is 1 ms.

### Look

::: figure run
mark: 0.999 | t = 0.999 s: the lowest lands
mark: 1.998 | t = 1.998 s: the middle lands
caption: The three balls' heights against time, read from the run: three copies of one parabola, shifted up by 4.9, 19.6 and 44.1 m. Each meets the ground at a time in proportion to the root of its height, 1 : 2 : 3; the run ends as the top ball lands at 2.998 s.
:::

At $t = 0 s$, the three balls hang at 4.9, 19.6 and 44.1 m.

At $t = 1 s$, the lowest ball has just landed, at 9.81 m/s; the others have fallen the same 4.91 m, to 14.69 and 39.19 m.

At $t = 2 s$, the middle ball has just landed, at 19.62 m/s.

At $t = 2.998 s$, the top ball lands at 29.43 m/s, and the run stops.

### What it shows

Distance fallen from rest grows as $t²$, and the landing speed as $t$:

$$ v = gt = 9.81, 19.62, 29.43 m/s $$

The three balls fall side by side, the same distance at every moment: one motion seen from three heights.

### Try

Add a ball at 78.4 m, the next square: it lands at 3.996 s. Give one ball the Moon's $−1.62 m/s²$: its 4.9 m drop takes 2.46 s.

### The measurement

Galileo's folio 107v gives distances in equal beats down a plane; fitted as $d ∝ nᵇ$ they give $b = 2.014 ± 0.004$ against the law's 2:

$$ (2.014 − 2) / 0.004 = 3.9 $$

standard uncertainties apart, in tension, the tension resting on the folio's first row (GALILEOS_FOLIO_107V).

### Where the model stops

No air (A0.14): over 44 m drag makes the highest ball land measurably later than $√(2h/g)$.

### Sources

Galileo, *Two New Sciences* (1638), Third Day, Theorem II; Ms. Gal. 72, folio 107v (`simulation/datasets/galileo.py`); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
