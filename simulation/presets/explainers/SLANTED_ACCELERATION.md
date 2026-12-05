### The question

A ball leaves the origin at $(10, 14.7) m/s$ with a given acceleration of $(−5, −9.820) m/s²$, slanting back as well as down. When does it stop rising, when does it stop moving forward, and where does it come back to $y = 0$?

### The calculator's answer

Each axis is a motion of its own:

$$
x = 10t − 2.5t²,   v_x = 10 − 5t
y = 14.7t − 4.910t²,   v_y = 14.7 − 9.820t
$$

It stops rising, stops moving forward, and comes back to $y = 0$ at

$$
v_y = 0:   t = 1.497 s,   r = (9.37, 11.00) m,   v_x = 2.5 m/s
v_x = 0:   t = 2 s,   r = (10, 9.76) m
y = 0:   t = 2 × 1.497 s = 2.994 s,   x = 10 × 2.994 − 2.5 × 2.994² m = 7.53 m
$$

The farthest point along is $x = 10 m$ at 2 s, and the ball lands 2.47 m short of it.

::: figure plot
xlabel: x, m
ylabel: y, m
path: the path | 10*t - 2.5*t*t | 14.7*t - 4.910*t*t | 0 | 2.994
path: a line along a | -5*t | -9.820*t | -1 | 0 | 4 3
point: the top, 1.497 s | 9.37 | 11.00
point: farthest along, 2 s | 10 | 9.76
point: landing, 2.994 s | 7.53 | 0
caption: The path from the formulas: a parabola whose axis is tilted back along a; the dashed line through the origin shows a's slant. The top and the farthest point come at different moments, and the ball lands short of its farthest point.
:::

### In the scene

The Ball leaves the origin at $(10, 14.7) m/s$ with $a = (−5, −9.820) m/s²$. Watches mark $v_y = 0$, $v_x = 0$ and $y = 0$; the run stops at the third. The step is 1 ms.

### Look

At $t = 1 s$, the ball is at $(7.50, 9.79) m$, moving at $(5, 4.88) m/s$.

At $t = 2 s$, it has stopped moving forward at 10.0 m along, 9.76 m up, falling at 4.94 m/s; it passed its top half a second earlier.

At $t = 2.5 s$, it is at $(9.38, 6.06) m$, moving back at 2.5 m/s.

At $t = 2.995 s$, it lands 7.53 m out, moving at $(−4.98, −14.71) m/s$, and the run stops.

### What it shows

The velocity need not lie along the acceleration. Each axis still moves on its own and the path is still a parabola, but its axis is tilted back along a, so the top and the farthest point come at different moments and the ball lands short of its farthest point.

### Try

Give it a = (−10, −9.82) m/s²: the top still comes at 1.497 s, forward motion stops at 1 s, 5 m along, and the ball lands at x = −14.9 m, behind where it started.

### Where the model stops

The slanted acceleration is given outright (A0.14); a steady headwind's drag would give a backward push, but one that falls as the ball slows.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration, axis by axis).
