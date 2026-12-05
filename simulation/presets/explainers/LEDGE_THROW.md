### The question

From a ledge 9.8 m up, a ball is thrown upward at 4.9 m/s. When does it reach the ground below, and what does the quadratic's other root mean?

### The calculator's answer

With $g = 9.820 m/s²$ the height is

$$ x(t) = 9.8 + 4.9t − 4.910t² $$

(metres, seconds), and

$$
x(t) = 0
⇔ t = 1.997 s or t = −0.999 s
$$

The ball lands at 1.997 s, moving at

$$ v = 4.9 − 9.820 × 1.997 = −14.71 m/s $$

The top is at $t = 4.9/9.820 = 0.499 s$, 11.02 m up. The negative root is a moment of the same parabola run backward: a ball thrown up from the ground at 14.71 m/s at $t = −0.999 s$ would pass the ledge rising at 4.9 m/s at $t = 0$, and follow this ball's path from then on.

::: figure plot
xlabel: time, s
xunit: s
ylabel: height, m
curve: x(t) = 9.8 + 4.9t − 4.910t² | 9.8 + 4.9*x - 4.910*x*x | -0.999 | 1.997
point: the two roots | -0.999 | 0
point: the two roots | 1.997 | 0
point: the throw, t = 0 | 0 | 9.8
point: the top | 0.499 | 11.02
caption: The calculator's parabola run over both its roots. The scene starts at $t = 0$ on the ledge; the part before it, from the root at $−0.999 s$, is the launch from the ground at 14.71 m/s that the same arc implies.
:::

### In the scene

The Ball starts at 9.8 m, thrown up at 4.9 m/s, with the Earth's surface pull, $−9.820 m/s²$. Two watches mark the top ($v = 0$) and the ground; the run stops at the ground. The step is 0.1 ms.

### Look

::: figure run
mark: 0.5 | t = 0.5 s: the top, 11.02 m
mark: 1 | t = 1 s: 9.79 m, falling
caption: The ball's height against time, read from the run: the part of the parabola after $t = 0$, from the ledge over the top to the ground at 1.9974 s.
:::

At $t = 0.5 s$, the ball is at the top, 11.02 m, its velocity passing through zero.

At $t = 1 s$, it is back near the ledge at 9.79 m, falling at 4.92 m/s, nearly the speed it was thrown at.

At $t = 1.9974 s$, it reaches the ground at 14.71 m/s, and the run stops.

### What it shows

A quadratic's two roots belong to one parabola, and the motion it describes extends to times before $t = 0$. The negative root is the launch of the same arc from the ground; the scene runs forward from $t = 0$, so only the landing is an event.

### Try

Add a second ball at the ground thrown up at 14.71 m/s: it follows the same arc one second behind, landing at 2.997 s. Throw the ledge ball down at 4.9 m/s: it lands at 0.999 s, the negative root's time with its sign changed.

### The measurement

The $t²$ term of this arc is the law of fall. Riccioli's timed drops from the towers of Bologna (1651) give the power of the time as $1.992 ± 0.059$ against the law's 2: 0.09 standard uncertainties apart, with the air's share added. They agree.

### Where the model stops

No air (A0.14): a real ball thrown up rises a little lower and lands a little later and slower.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (vertical throws, the two roots). G. B. Riccioli, *Almagestum Novum*, Bologna (1651), liber IX, sectio IV, caput XXVI, pp. 384-387.
