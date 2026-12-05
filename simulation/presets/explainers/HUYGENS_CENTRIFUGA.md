### The question

In 1659 Huygens compared a body whirled on a circle with a body let fall. In *De vi centrifuga* (published 1703) he found that a body going round a circle with the speed it gains falling through a quarter of the diameter strains outward exactly as hard as its weight pulls it down. What does that say in modern form?

### The calculator's answer

A quarter of the diameter is half the radius. Falling from rest through $r/2$:

$$
v² = 2g (r/2) = gr
v²/r = g
$$

The acceleration toward the centre equals the acceleration of fall. Huygens's "centrifugal tendency" is $v²/r$ read in the body's own turning frame; his rule that it grows as the square of the speed over the radius is $v²/r$ itself. With $r = 1 m$ and Huygens's own $g = 9.809 m/s²$:

$$
v = √(gr) = √(9.809 m/s² × 1 m) = 3.132 m/s
t = √(2 × 0.5 m / 9.809 m/s²) = 0.319 s
θ = vt / r = 3.132 × 0.319 rad = 1.0 rad
$$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the circle, r = 1 m | math.cos(t) | 1 + math.sin(t) | 0 | 6.2832 | 4 3
path: the ball's 1 rad in 0.319 s | math.cos(t) | 1 + math.sin(t) | 0 | 1.0
path: half a radius, the stone's fall | 1.3 + 0*t | 1.5 - 0.5*t | 0 | 1
point: the ball, start and end | 1 | 1
point: the ball, start and end | 0.540 | 1.841
caption: The circle standing on the ground and the arc the ball covers, 1 rad, while a stone beside it falls half a radius, 0.5 m: both end at 3.13 m/s, and the ball's acceleration toward the centre equals the stone's.
:::

### In the scene

The Ball on the circle, a prescribed path of radius 1 m at 3.132 m/s, and the Stone let fall from 0.5 m with Huygens's $g$. A watch marks the stone's arrival 0.5 m down. The run stops when the stone arrives. The step is 1 ms.

### Look

At $t = 0 s$, the ball is at $(1, 1) m$, level with the centre of a circle that stands on the ground, moving at 3.13 m/s; its acceleration, 9.809 m/s², points at the centre.

At $t = 0.32 s$, the stone arrives half a radius down, moving at 3.13 m/s, the ball's speed, and the run stops. The ball has gone 1 rad round, and its acceleration toward the centre is the stone's 9.809 m/s².

### What it shows

Huygens's rule is $v²/r$, found by comparing a fall and a turn, two decades before Newton's *Principia*. His centrifugal force belongs to a frame turning with the body; seen from the ground the same number is the acceleration toward the centre.

### Try

Make the circle 4 m and the fall 2 m: $v = √(9.809 × 4) m/s = 6.26 m/s$, and $v²/r$ is again 9.809 m/s².

### The measurement

Huygens prints, in Proposition V of the same work, the height a body falls in one second: 15 Rhineland feet 7½ inches (*Œuvres complètes*, vol. XVI, pp. 279 to 280), worked from his pendulum. At 0.3139 m to the foot:

$$
h = (15 + 7.5/12) × 0.3139 m = 4.905 m
g = 2h / (1 s)² = 9.809 ± 0.015 m/s²
$$

the ± from his printed half inch and the foot's length. The modern standard gravity, 9.80665 m/s², lies within that range, 0.003 m/s² below his figure.

### Where the model stops

The circle is prescribed (A1.20): what holds the ball on it, a string's tension, is Tier 2's.

### Sources

Christiaan Huygens, *De vi centrifuga* (written 1659, published in his *Opuscula postuma*, Leiden, 1703), Propositions I to V; in *Œuvres complètes*, vol. XVI (Société hollandaise des sciences, 1929), pp. 279 to 280, read at the DBNL edition. The Rhineland foot is 0.3139 m by the NAHC encyclopedia, a secondary source with no primary standard read; its least count of 10⁻⁴ m is taken either side. Huygens's second is the second of his own clock, unverified here. The proposition is given here in translation and paraphrase. MIT 8.01 Fall 1999 (Lewin), Lecture 5 (unverified in this session).
