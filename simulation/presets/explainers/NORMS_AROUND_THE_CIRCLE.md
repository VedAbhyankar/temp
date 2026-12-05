### The question

Seven bodies leave the origin at 10 m/s on headings from 0° to 90°. Where are they at 1 s, and how long is each velocity? A norm, the length of a vector, can be chosen. Does the choice change the answer?

### The calculator's answer

With no acceleration, each body is 10 m from the origin on its heading at 1 s:

$$
v = (10 m/s)(cos θ, sin θ)
r(1 s) = (10 m)(cos θ, sin θ)
$$

The three norms read the same velocity differently (A1.26):

$$
‖v‖₂ = √(v · v) = (10 m/s) √(cos² θ + sin² θ) = 10 m/s
‖v‖₁ = |v_x| + |v_y| = (10 m/s)(|cos θ| + |sin θ|)
‖v‖_∞ = max(|v_x|, |v_y|) = (10 m/s) max(|cos θ|, |sin θ|)
$$

| norm | on the axes | at 45° |
|---|---|---|
| Euclid's | 10 m/s | 10 m/s |
| taxicab | 10 m/s | 14.14 m/s |
| max | 10 m/s | 7.07 m/s |

::: figure plot
xlabel: v_x, m/s
ylabel: v_y, m/s
path: Euclid's norm reads 10 m/s: a circle | 10*math.cos(t) | 10*math.sin(t) | 0 | 6.2832
path: the taxicab norm reads 10 m/s: a diamond | 10*math.cos(t)/(math.fabs(math.cos(t)) + math.fabs(math.sin(t))) | 10*math.sin(t)/(math.fabs(math.cos(t)) + math.fabs(math.sin(t))) | 0 | 6.2832 | 4 3
path: the max norm reads 10 m/s: a square | 20*math.cos(t)/(math.fabs(math.cos(t)) + math.fabs(math.sin(t)) + math.fabs(math.fabs(math.cos(t)) - math.fabs(math.sin(t)))) | 20*math.sin(t)/(math.fabs(math.cos(t)) + math.fabs(math.sin(t)) + math.fabs(math.fabs(math.cos(t)) - math.fabs(math.sin(t)))) | 0 | 6.2832 | 2 3
point: the seven velocities' tips | 10 | 0
point: the seven velocities' tips | 9.66 | 2.59
point: the seven velocities' tips | 8.66 | 5.00
point: the seven velocities' tips | 7.07 | 7.07
point: the seven velocities' tips | 5.00 | 8.66
point: the seven velocities' tips | 2.59 | 9.66
point: the seven velocities' tips | 0 | 10
caption: The velocities each norm reads as 10 m/s: Euclid's circle, the taxicab diamond with its corners on the axes, the max norm's square. The seven velocities' tips lie on the circle.
:::

### In the scene

Seven bodies at the origin, launched by `polar(10 m/s, θ)` at 0°, 15°, …, 90°, in our universe's Euclidean norm. The run stops at 1 s. The step is 10 ms.

### Look

At $t = 0 s$, seven arrows of one length fan out from one point in steps of 15°.

At $t = 1 s$, the bodies stand on one circle of radius 10 m: $(10, 0)$, $(9.66, 2.59)$, $(8.66, 5.00)$, $(7.07, 7.07)$, $(5.00, 8.66)$, $(2.59, 9.66)$ and $(0, 10) m$. Each reads a speed of 10.000 m/s.

### What it shows

The tips of the seven velocities lie on a circle of radius 10 m/s: the velocities Euclid's norm reads as 10 m/s. Those the taxicab norm reads as 10 m/s lie on a diamond, those the max norm reads as 10 m/s on a square: each set is the unit circle of its norm, scaled by 10. Euclid's norm is the one the dot product gives, so the kinetic energy $½m v · v$ of a body that turns at steady speed is kept only under it (Tier 2).

### Try

Bend A1.26 to manhattan: the speeds read 14.14 m/s at 45° and 10 m/s on the axes, while the places stay on the circle, since distances keep Euclid's metric (A1.3). Bend it to chebyshev: 7.07 m/s at 45°.

### Where the model stops

Our universe is Euclidean at these scales (A1.26); TAXICAB_CIRCLE and TWO_NORMS_AT_ONCE run the bent worlds.

### Sources

The norms are the metrics of A1.26 (`simulation/bends.py`, registered with the choices euclidean, manhattan and chebyshev); the places keep A1.3's Euclidean distances. The work-energy statement is the energy passage of `docs/notes/tier_notes/tier1.md`.
