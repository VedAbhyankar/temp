### The question

A probe glides along at 10 m/s. From $t = 2 s$ to $t = 7 s$ it is given 2 m/s² sideways, then nothing again. When is it moving sideways at 5 m/s, and where is it at 12 s?

### The calculator's answer

Three stretches of constant acceleration, with $x = 10t$ throughout:

$$
y = 0   for 0 ≤ t ≤ 2 s
v_y = 2(t − 2),   y = (t − 2)²   for 2 ≤ t ≤ 7 s
v_y = 10 m/s,   y = 25 + 10(t − 7)   for t ≥ 7 s
$$

The probe moves sideways at 5 m/s when

$$
2(t − 2) = 5,   t = 4.5 s
r(4.5 s) = (45, 2.5²) m = (45, 6.25) m
$$

At the burn's end and at 12 s:

$$
r(7 s) = (70, 25) m,   v = (10, 10) m/s
r(12 s) = (70, 25) m + (10, 10) m/s × 5 s = (120, 75) m
$$

::: figure plot
xlabel: x, m
ylabel: y, m
path: before the burn | 20*t | 0*t | 0 | 1
path: the burn, a parabola | 10*t | (t - 2)**2 | 2 | 7
path: after the burn | 70 + 50*t | 25 + 50*t | 0 | 1
point: v_y = 5 m/s at 4.5 s | 45 | 6.25
point: the burn's start and end | 20 | 0
point: the burn's start and end | 70 | 25
caption: The probe's path from the formulas: a straight line, a parabola during the burn, and a straight line at 45°, each joined to the next without a corner.
:::

### In the scene

The Probe leaves the origin at $(10, 0) m/s$. A scheduled change adds $(0, 2) m/s²$ from 2 s until 7 s. A watch marks $v_y = 5 m/s$; the run stops at 12 s. The step is 1 ms.

### Look

At $t = 2 s$, the probe is at $(20, 0) m$; the burn begins.

At $t = 3 s$, it is at $(30, 1) m$, moving at $(10, 2) m/s$.

At $t = 4.501 s$, it is moving sideways at 5 m/s, at $(45, 6.25) m$.

At $t = 7 s$, it is at $(70, 25) m$, moving at $(10, 10) m/s$, 14.14 m/s at 45°; the burn ends.

At $t = 12 s$, it is at $(120, 75) m$, still at $(10, 10) m/s$, and the run stops.

### What it shows

A straight line, a parabola and a straight line, joined without a corner: the velocity changes only while there is an acceleration, and the burn turns its direction from along to 45° without touching the 10 m/s along.

### Try

End the burn at 12 s: the probe finishes at (120, 100) m, moving at (10, 20) m/s.

### Where the model stops

The burn switches on and off instantly and needs no fuel (A0.14); a rocket's acceleration grows as its fuel burns away.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1 (rates of change).
