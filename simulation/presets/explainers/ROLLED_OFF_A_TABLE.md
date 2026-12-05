### The question

A ball rolls off a table 1.225 m high at 3 m/s; at the same moment another is let go from the table's edge. Which reaches the floor first?

### The calculator's answer

Both leave with no upward speed, so both fall alike:

$$
y = 1.225 − 4.910t²
t = √(2 × 1.225 m / 9.820 m/s²) = 0.4995 s
v_y = −9.820 m/s² × 0.4995 s = −4.91 m/s
$$

They reach the floor together. Along, the rolled ball lands

$$ x = 3 m/s × 0.4995 s = 1.50 m $$

out, the dropped one directly below the edge.

::: figure plot
xlabel: x, m
ylabel: y, m
path: rolled ball | 3*t | 1.225 - 4.910*t*t | 0 | 0.4995
path: dropped ball | 0*t | 1.225 - 4.910*t*t | 0 | 0.4995 | 4 3
point: at 0.25 s, one height | 0.75 | 0.918
point: at 0.25 s, one height | 0 | 0.918
point: at the floor, 0.4995 s | 1.50 | 0
point: at the floor, 0.4995 s | 0 | 0
caption: The two paths from the formulas: at 0.25 s both are 0.918 m up, and both reach the floor at 0.4995 s, the rolled ball 1.50 m out.
:::

### In the scene

The Rolled ball and the Dropped ball start at the table's edge, $(0, 1.225) m$, at $(3, 0)$ and $(0, 0) m/s$, with the Earth's surface pull. Watches mark each at the floor. The step is 0.1 ms.

### Look

At $t = 0 s$, both leave the edge, one moving out at 3 m/s.

At $t = 0.25 s$, both are at the same height, falling at 2.46 m/s; the rolled ball is 0.75 m out:

$$ y = 1.225 m − 4.910 m/s² × (0.25 s)² = 0.918 m $$

At $t = 0.4995 s$, both reach the floor together, the rolled ball 1.50 m out, and the run stops.

### What it shows

The horizontal motion has no say in the fall: the two balls share one vertical motion at every moment, and differ only in where along they are.

### Try

Roll the ball at 6 m/s: it lands 3.00 m out, at the same 0.4995 s.

### Where the model stops

The ball slides off with no spin and no air (A0.14); a rolling ball's spin plays no part in its flight until air acts on it.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (the horizontal and vertical motions of a projectile are independent).
