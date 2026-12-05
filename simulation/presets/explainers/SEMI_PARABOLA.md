### The question

A ball leaves a 44.1 m tower moving level at 10 m/s. What path does it trace, and where does it land?

### The calculator's answer

Along, the ball covers 10 m each second. Down, it falls from rest under $g = 9.820 m/s²$, as the squares of the times:

$$
x = 10t
44.1 − y = ½gt² = 4.91, 19.64, 44.19 m   at t = 1, 2, 3 s
$$

Eliminating $t = x/10$, the distance fallen goes as the square of the distance along:

$$
y = 44.1 − 4.910 (x/10)²
  = 44.1 − 0.0491x²
$$

half a parabola with its vertex at the launch. It lands at

$$
t = √(2 × 44.1 m / 9.820 m/s²) = 2.997 s
x = 10 m/s × 2.997 s = 29.97 m
$$

::: figure plot
xlabel: x, m
ylabel: y, m
curve: y = 44.1 − 0.0491x² | 44.1 - 0.0491*x*x | 0 | 29.97
point: the strobe, once a second | 0 | 44.1
point: the strobe, once a second | 10 | 39.19
point: the strobe, once a second | 20 | 24.46
point: the landing | 29.97 | 0
caption: The semi-parabola from its formula, with the strobe marks: equally spaced along, falling 4.9, 14.7 and 24.5 m in the successive seconds, as 1 : 3 : 5.
:::

### In the scene

The Ball leaves $(0, 44.1) m$ at $(10, 0) m/s$ with the Earth's surface pull. A watch stops the run at the ground; the strobe marks the ball once a second. The step is 1 ms.

### Look

At $t = 1 s$, the ball is 10 m along and 4.9 m down, at 39.19 m.

At $t = 2 s$, it is 20 m along and 19.64 m down, at 24.46 m: twice as far along, four times as far down.

At $t = 2.997 s$, it lands 29.97 m out, moving at $(10, −29.43) m/s$; the run stops at the next step, 2.998 s.

### What it shows

Galileo's first theorem of projectile motion (*Two New Sciences*, Fourth Day, Prop. 1): a uniform motion along combined with a naturally accelerated motion down traces a semi-parabola. The strobe marks are equally spaced along and spaced as 1 : 3 : 5 down, Tier 0's odd numbers drawn sideways.

### Try

Launch at 20 m/s: the fall still takes 2.997 s, and the ball lands 59.9 m out on a parabola twice as wide.

### Where the model stops

No air (A0.14).

### Sources

Galileo, *Two New Sciences*, Fourth Day, Theorem I, Proposition I (the path of a projectile is a semi-parabola); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4.
