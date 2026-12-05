### The question

A car doing 30 m/s (108 km/h) brakes at a steady 6 m/s². How long does it take to stop, and how far does it travel meanwhile?

### The calculator's answer

With $v₀ = 30 m/s$ and $a = −6 m/s²$, the speed falls by 6 m/s each second:

$$
v = v₀ + at = 0
⇔ t = v₀/|a| = 30/6 s = 5 s
$$

From $v² = v₀² + 2ax$ with $v = 0$:

$$
x = v₀²/(2|a|)
= (900 m²/s²)/(12 m/s²)
= 75 m
$$

The distance goes as the square of the speed: from 60 m/s the same brakes need 300 m.

### In the scene

The Car starts at $x = 0$ at 30 m/s with $a = −6 m/s²$. A watch stops the run when its velocity reaches zero. The step is 1 ms.

### Look

::: figure run
quantity: velocity
mark: 2.5 | t = 2.5 s: half the time, 15 m/s
caption: The car's velocity against time, read from the run: a straight line from 30 m/s to zero at 5 s. The area under it is the distance: the triangle's whole, $½ × 5 s × 30 m/s = 75 m$; the trapezium of the first 2.5 s, 56.25 m; the small triangle of the last 2.5 s, 18.75 m.
:::

At $t = 1 s$, the car is 27 m on, doing 24 m/s.

At $t = 3 s$, it is 63 m on, doing 12 m/s: 60 % of the time gone, 84 % of the distance.

At $t = 5 s$, the velocity reaches zero 75 m from the start, and the run stops.

### What it shows

Stopping time grows as $v₀$, stopping distance as $v₀²$. The two halves of the stop:

$$
x(2.5 s) = 30 × 2.5 − 3 × 2.5² = 56.25 m
x(5 s) − x(2.5 s) = 75 − 56.25 = 18.75 m
$$

### Try

Press "Play" after the stop: the $−6 m/s²$ goes on acting and the car reverses. Add $+6 m/s²$ at $t = 5 s$ and it stays put. Brake from 15 m/s: 2.5 s and 18.75 m, a quarter of the distance.

### Where the model stops

The braking is given outright and goes on after the stop (A0.14); real brakes act through friction, which ends when the wheels stop.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (v² = v₀² + 2a(x − x₀)); MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (the sign of Euler's error).
