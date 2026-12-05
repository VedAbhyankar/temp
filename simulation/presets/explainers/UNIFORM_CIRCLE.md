### The question

A stone on a string goes round a 2 m circle at 3 rad/s. Its speed never changes. Does it accelerate, and by how much?

### The calculator's answer

With $ê_r = (cos ωt, sin ωt)$ and $ê_θ = (−sin ωt, cos ωt)$, so that $dê_r/dt = ω ê_θ$ and $dê_θ/dt = −ω ê_r$, differentiating the place twice:

$$
r = R ê_r
v = dr/dt = Rω ê_θ
a = dv/dt = −Rω² ê_r
$$

With $R = 2 m$ and $ω = 3 rad/s$:

$$
|v| = Rω = 2 m × 3 rad/s = 6 m/s
|a| = Rω² = v²/R = 36/2 m/s² = 18 m/s²
$$

pointing at the centre. Along the path $dv/dt = 0$; across it $v²/ρ = 18 m/s²$, with $ρ = 2 m$. One turn takes

$$ 2π/ω = 2π/3 s = 2.094 s $$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the circle, R = 2 m | 2*math.cos(t) | 2*math.sin(t) | 0 | 6.2832 | 4 3
path: v at (2, 0) m, 6 m/s drawn as 1.2 m | 2 + 0*t | 1.2*t | 0 | 1
path: a at (2, 0) m, 18 m/s² drawn as 1.2 m | 2 - 1.2*t | 0*t | 0 | 1
point: the stone at 0 s and 0.5 s | 2 | 0
point: the stone at 0 s and 0.5 s | 0.14 | 2.00
caption: The stone's circle with its velocity, along the path, and its acceleration, toward the centre, at the start; both turn with the stone and keep their lengths.
:::

### In the scene

A prescribed path, the Stone, on a circle of 2 m about the origin at 3 rad/s. The readings show $T$ and $N$, the two parts of the acceleration and the osculating circle. The run stops at 2.1 s, just past one turn. The step is 10 ms.

### Look

At $t = 0 s$, the stone is at $(2, 0) m$ moving at 6 m/s along $y$; its acceleration, $(−18, 0) m/s²$, points at the centre.

At $t = 0.5 s$, it is at $(0.14, 2.00) m$, nearly a quarter turn on: the acceleration is still 18 m/s², turned with the stone to point at the centre, and the osculating circle is the path itself.

At $t = 2.1 s$, after one turn and 0.017 rad more, every reading is as at the start:

$$ 3 rad/s × 2.1 s − 2π rad = 0.017 rad $$

### What it shows

A steady speed on a curve is an acceleration: all of it lies across the path, v²/r = ω²r, and its direction turns with the body. No acceleration fixed through a step could follow it, which is why this stone is a prescribed path.

### Try

Double ω to 6 rad/s: 12 m/s and 72 m/s², four times the acceleration. Keep 12 m/s on a 1 m circle: 144 m/s².

### Where the model stops

The circle is prescribed (A1.20): the string's pull that holds it is Tier 2's.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 5 (circular motion, a = v²/r). The radius and rate are illustrative, chosen for the scene.
