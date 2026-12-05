### The question

A ball is thrown from the ground at $(5, 14.7) m/s$ toward a wall 10 m away. How high up the wall does it arrive, and is it still rising then?

### The calculator's answer

The axis along says when, the axis up says where:

$$
5t = 10,   t = 2 s
y = 14.7 × 2 − 4.910 × 2² m = 9.76 m
v_y = 14.7 − 9.820 × 2 m/s = −4.94 m/s
$$

falling. Its top came earlier, 2.5 m short of the wall:

$$
t_{top} = 14.7/9.820 s = 1.497 s
r_{top} = (5 × 1.497, 11.00) m = (7.48, 11.00) m
$$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the ball | 5*t | 14.7*t - 4.910*t*t | 0 | 2
path: the wall, x = 10 m | 10 + 0*t | 12*t | 0 | 1 | 4 3
point: the top | 7.48 | 11.00
point: at the wall, falling | 10 | 9.76
caption: The path from the formulas up to the wall: the top at 7.48 m out, 11.00 m up, and the arrival at the wall 9.76 m up, already falling.
:::

### In the scene

The Ball leaves the origin at $(5, 14.7) m/s$ with the Earth's surface pull. The wall is a watch at $x = 10 m$, drawn as a dashed upright line, and the run stops there; a second watch marks the top. The wall stops nothing: walls are collisions, Tier 7's. The step is 1 ms.

### Look

At $t = 1 s$, the ball is at $(5, 9.79) m$, still rising at 4.88 m/s.

At $t = 1.4965 s$, it passes its top, 11.00 m up and 7.48 m out.

At $t = 1.5 s$, it is just over the top, at $(7.5, 11.00) m$.

At $t = 2 s$, it reaches the wall 9.76 m up, falling at 4.94 m/s, and the run stops.

### What it shows

Hitting a target at a given distance is two questions, one per axis: along, when does the ball get there; up, where is it then. The independence of the axes is the method.

### Try

Throw at (10, 14.7) m/s: the ball reaches the wall at 1 s, 9.79 m up, still rising at 4.88 m/s, and the top watch never fires before the stop.

### Where the model stops

No air (A0.14), and a wall that stops nothing (A0.13): contact is Tier 7's.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 4, "The Motion of Projectiles" (the horizontal and vertical motions, each answered on its own).
