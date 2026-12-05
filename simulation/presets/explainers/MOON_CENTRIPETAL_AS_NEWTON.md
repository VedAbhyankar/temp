### The question

Newton took the Moon's distance and month from the astronomers of his day and the Earth's size from Picard's survey. Taking his Moon's path as a circle, how fast does it move and how large is its acceleration toward the Earth, beside the modern figures?

### The calculator's answer

Newton computes with 60 Earth semidiameters (*Principia*, Book III, Prop. 4), each Picard's radius, his circumference of 123 249 600 Paris feet, $4.0037 × 10⁷ m$, over $2π$:

$$
R⊕ = 4.0037 × 10⁷ m / 2π = 6.3720 × 10⁶ m
a = 60 R⊕ = 3.8232 × 10⁸ m
$$

His month, 27 d 7 h 43 min, and the motion on the circle:

$$
T = 27 × 86 400 s + 7 × 3600 s + 43 × 60 s = 2 360 580 s
v = 2πa/T = 1017.62 m/s
v²/a = 4π²a/T² = 2.7086 mm/s²
$$

toward the Earth.

::: figure ranges
xlabel: acceleration toward the Earth, mm/s²
point: Newton, 60 | 2.7086
point: Newton, 60½ | 2.7312
range: modern | 2.7229 | 2.7237
caption: Newton's two figures beside the modern circle's range of MOON_CENTRIPETAL: 0.54 % low at 60 semidiameters, 0.29 % high at 60½. Newton's own figures carry no uncertainty.
:::

### In the scene

A prescribed path, the Moon, on a circle of 60 semidiameters about the Earth at the origin. The run stops at 656 h, just past Newton's month. The step is 1 h.

### Look

At $t = 0 s$, the Moon is $3.823 × 10⁸ m$ out, moving at 1017.62 m/s at right angles to the line to the Earth; its acceleration, 2.7086 mm/s², points at the Earth.

At $t = 590400 s$, one step past the quarter turn, the Moon is at the top of the circle, moving along $−x$; its acceleration has turned with it to point down at the Earth, the same 2.7086 mm/s².

At $t = 2361600 s$, 1020 s past one revolution, the Moon is $1.04 × 10⁶ m$ past its start, and the run stops:

$$ 1020 s × 1017.62 m/s = 1.04 × 10⁶ m $$

### What it shows

Newton's Moon falls from the straight line each second by

$$ ½ × 2.7086 mm/s² × (1 s)² = 1.354 mm $$

while moving sideways at 1 km/s, and the fall keeps it on the circle. His figures, without any law of gravitation, give the Moon's acceleration within 1 % of the modern one; the comparison with $g/60²$ that made it a law is Tier 5's Moon test.

### Try

Set the Moon at 60½ semidiameters, Newton's correction of Tycho (`newton_distance(TYCHO_CORRECTED)`): the acceleration rises to 2.7312 mm/s².

### The measurement

Against the modern circle of MOON_CENTRIPETAL, 2.7233 ± 0.0004 mm/s² from the NASA fact sheet's distance and period:

$$
(2.7086 − 2.7233) / 2.7233 = −0.54 %
(2.7312 − 2.7233) / 2.7233 = +0.29 %
$$

Newton lists five distances, from Tycho's 56½ to 60⅖ semidiameters, and gives none an uncertainty, so the comparison has no σ and its verdict is undecided; the spread of his own list, 7 %, is thirteen times the 0.54 % difference.

### Where the model stops

The circle is prescribed (A1.20); the real orbit's eccentricity, 0.055, swings the acceleration by about ±11 % over a month.

### Sources

The distance is the one Prop. IV of Newton's *Philosophiæ Naturalis Principia Mathematica* (1687), Book III, assumes, as the record `simulation/datasets/moon_test.py` prints it: "the mean distance of 60 diameters in the syzygies" (Motte's 1729 printing; semi-diameters is meant, as the rest of the proposition shows), beside "the distance will become about 60 1/2 semi-diameters" after Tycho's refractions are corrected. Newton's Earth is Picard's, 123 249 600 Paris feet for the circumference, and the Paris foot is the royal foot of 1799 as the record reads it. The period, 27 d 7 h 43 min, is Newton's printed figure. The figures are Newton's, as he printed them; the record gives each with its source and the ranges its printing allows. The Principia was read as the record cites it (Motte's translation, 1846 edition); it was not checked against the printed paper in this session.
