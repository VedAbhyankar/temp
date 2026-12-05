### The question

A ball leaves the ground at 20 m/s, 45° above level. How high does it go, how far does it fly, and how long is it in the air?

### The calculator's answer

It leaves at

$$ u = (20 cos 45°, 20 sin 45°) m/s = (14.14, 14.14) m/s $$

Along, nothing acts; up, it is a vertical throw under $g = 9.820 m/s²$:

$$
x = 14.14t,   y = 14.14t − 4.910t²
t_{top} = 14.14/9.820 s = 1.440 s
y_{top} = 14.14²/(2 × 9.820) m = 10.18 m
T = 2 t_{top} = 2.880 s
R = v² sin 2θ / g = 400/9.820 m = 40.73 m
$$

landing at $(14.14, −14.14) m/s$.

::: figure plot
xlabel: x, m
ylabel: y, m
path: y = x − 0.0245x² | 14.142*t | 14.142*t - 4.910*t*t | 0 | 2.880
point: the run at 0.5, 1, 1.44, 2 s and the landing | 7.07 | 5.85
point: the run at 0.5, 1, 1.44, 2 s and the landing | 14.14 | 9.24
point: the run at 0.5, 1, 1.44, 2 s and the landing | 20.4 | 10.19
point: the run at 0.5, 1, 1.44, 2 s and the landing | 28.28 | 8.65
point: the run at 0.5, 1, 1.44, 2 s and the landing | 40.76 | 0
caption: The parabola from the formulas, symmetric about its top at half the range, with the run's readings on it.
:::

### In the scene

The Ball leaves the origin at 20 m/s and 45° with the Earth's surface pull. Watches mark the top and the landing; the run stops at the landing. The step is 1 ms.

### Look

At $t = 0.5 s$, the ball is 7.07 m along and 5.85 m up, moving at 16.9 m/s.

At $t = 1 s$, it is 14.14 m along and 9.24 m up, still rising at 4.32 m/s; it has moved along at 14.14 m/s throughout.

At $t = 1.4401 s$, it is at the top, 10.19 m up and 20.4 m along, moving sideways only.

At $t = 2 s$, it is 28.28 m along and 8.65 m up, falling at 5.50 m/s.

At $t = 2.882 s$, the run stops at the step past the ground: the ball is 40.76 m along, falling at 14.16 m/s. The watch places the landing between 2.880 s and 2.883 s, around the calculator's 2.880 s at 40.73 m and 14.14 m/s.

### What it shows

Two motions at once, each on its own axis: steady along, the thrown ball of Tier 0 up and down, neither reading the other. Eliminating $t = x/14.14$ gives their sum, a parabola symmetric about the top, which comes at half the flight time and half the range:

$$
y = 14.14 (x/14.14) − 4.910 (x/14.14)²
  = x − 0.0245x²
$$

### Try

Launch at 40 m/s: four times the range, 162.9 m, and twice the time, 5.76 s.

### Where the model stops

No air (A0.14): AIR_PREVIEW shows drag cutting this range to about 35 m.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (vectors; projectile motion as two independent motions); Galileo, *Two New Sciences*, Fourth Day (the range is largest at 45°).
