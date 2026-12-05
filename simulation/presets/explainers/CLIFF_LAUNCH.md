### The question

A ball is thrown from the top of a 30 m cliff at 15 m/s, 30° above level. How high does it rise, and where does it land on the ground below?

### The calculator's answer

With $g = 9.820 m/s²$ and the cliff's foot at the origin:

$$
u = (15 cos 30°, 15 sin 30°) m/s = (12.99, 7.5) m/s
t_{top} = 7.5/9.820 s = 0.764 s
y_{top} = 30 m + 7.5²/(2 × 9.820) m = 32.86 m,   x_{top} = 12.99 × 0.764 m = 9.92 m
$$

It reaches the ground when

$$
30 + 7.5t − 4.910t² = 0
t = (7.5 ± √(7.5² + 4 × 4.910 × 30))/(2 × 4.910) s
  = 3.351 s  or  −1.823 s
$$

The positive root puts it $12.99 × 3.351 = 43.53 m$ out, moving at

$$ v = (12.99, 7.5 − 9.820 × 3.351) m/s = (12.99, −25.41) m/s $$

The negative root is where the same parabola, run backward, crosses the ground.

::: figure plot
xlabel: x, m
ylabel: y, m
path: the flight | 12.99*t | 30 + 7.5*t - 4.910*t*t | 0 | 3.351
path: the same parabola run backward | 12.99*t | 30 + 7.5*t - 4.910*t*t | -1.823 | 0 | 4 3
point: launch, top and landing | 0 | 30
point: launch, top and landing | 9.92 | 32.86
point: launch, top and landing | 43.53 | 0
caption: The path from the formulas: launched 30 m up, topping at 32.86 m, 9.92 m out, and landing 43.53 m from the foot. The dashed arc is the parabola before the throw, down to the second root at x = −23.68 m.
:::

### In the scene

The Ball starts at $(0, 30) m$, launched at 15 m/s and 30°, with the Earth's surface pull. Watches mark the top and the ground; the run stops at the ground. The step is 1 ms.

### Look

At $t = 0.765 s$, the ball is at its top, 32.87 m up and 9.94 m out.

At $t = 2 s$, it is 26.0 m out and 25.4 m up, below the cliff top, moving at $(12.99, −12.14) m/s$:

$$ |v| = √(12.99² + 12.14²) m/s = 17.78 m/s $$

of which only the vertical part has changed.

At $t = 3.352 s$, it reaches the ground 43.54 m from the foot of the cliff, moving at $(12.99, −25.42) m/s$, 28.54 m/s, and the run stops.

### What it shows

Two independent motions, as on level ground: steady along, a fall up and down. The extra 30 m of fall lengthens the flight to the larger root of the quadratic, and the horizontal motion carries the ball 12.99 m for every second of it.

### Try

Throw at 45°: the ball lands nearer, 40.07 m out at 3.78 s. At 20°: 42.98 m at 3.05 s. From a height the longest throw is flatter than 45°, here between 20° and 30°.

### Where the model stops

No air (A0.14): at 25 m/s a real ball's drag is a sizeable fraction of its weight (AIR_PREVIEW).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (projectile motion); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (the quadratic's two roots).
