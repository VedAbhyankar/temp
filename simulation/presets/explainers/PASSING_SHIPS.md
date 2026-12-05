### The question

Two ships steam at 6 m/s on parallel, opposite courses 30 m apart: Ship A from $(0, 0) m$ along $+x$, Ship B from $(120, 30) m$ along $−x$. When are they level, and how close do they come?

### The calculator's answer

They are level along $x$ when

$$
6t = 120 − 6t
t = 10 s,   x_A = x_B = 60 m
$$

30 m apart across. Seen from A, B moves at

$$
v_B − v_A = (−6, 0) m/s − (6, 0) m/s = (−12, 0) m/s
r_B − r_A = (120 − 12t, 30) m
$$

Its along part shrinks to zero at 10 s while the across part stays 30 m, so 10 s is also the closest moment.

::: figure plot
xlabel: x, m
ylabel: y, m
path: Ship A | 120*t | 0*t | 0 | 1
path: Ship B | 120 - 120*t | 30 + 0*t | 0 | 1
path: the line between them at 5 s | 30 + 60*t | 30*t | 0 | 1 | 4 3
path: level at 10 s | 60 + 0*t | 30*t | 0 | 1 | 2 3
point: at 5 s | 30 | 0
point: at 5 s | 90 | 30
caption: The two courses over 20 s. At 5 s the line from A to B, dashed, is slanted, 67.1 m long; at 10 s it stands across the courses, dotted, 30 m long: level and closest at once.
:::

### In the scene

Ship A and Ship B on their courses, neither accelerating. A watch asks when they meet along $x$; the run goes on to 20 s. The step is 10 ms.

### Look

At $t = 5 s$, A is at $(30, 0) m$ and B at $(90, 30) m$; from A, B moves at 12 m/s along $−x$. The distance and its rate of change, the part of the relative velocity along the line from A to B:

$$
|r_B − r_A| = √(60² + 30²) m = 67.1 m
d|r_B − r_A|/dt = (−12 × 60 + 0 × 30)/67.1 m/s = −10.7 m/s
$$

At $t = 10 s$, the ships are level at $x = 60 m$, 30 m apart: the closest they come.

At $t = 20 s$, they have changed places, A at $(120, 0) m$ and B at $(0, 30) m$, as far apart as at the start:

$$ √(120² + 30²) m = 123.7 m $$

### What it shows

A watch along one axis asks about one component: level along x says nothing of y, and these ships never share a place. Here the relative velocity lies along x, so level and closest coincide; in general the closest moment comes when the relative velocity is square to the line between them, which needs the dot product (A1.6, Tier 3).

### Try

Turn Ship B toward A's course, at (−6, −1) m/s: they are still level at 10 s, 20 m apart, but the closest moment is later, about 10.14 s, at 19.93 m.

### Where the model stops

The ships are points on straight courses (A0.13); real ships passing close feel each other's bow waves.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction; the dot product, shown there and deliberately not built here).
