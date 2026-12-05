### The question

Achilles runs at 10 m/s from the origin. A tortoise starts 100 m ahead at 1 m/s and gains speed at 0.1 m/s². When does Achilles catch it, and what happens after?

### The calculator's answer

The gap, tortoise less Achilles, in metres and seconds, is

$$
d(t) = 100 + t + 0.05t² − 10t = 100 − 9t + 0.05t²
d(t) = 0 ⇔ t² − 180t + 2000 = 0
⇔ t = 90 ∓ √6100 = 11.8975 or 168.1025
$$

The gap is positive before the first root, negative between them and positive after the second.

### In the scene

Achilles at the origin at 10 m/s; the Tortoise at 100 m at 1 m/s with 0.1 m/s². One meeting watch; the run stops at 200 s. The step is 1 ms.

### Look

::: figure run
mark: 11.8975 | t = 11.8975 s: first meeting
mark: 90 | t = 90 s: Achilles's widest lead
caption: The two positions against time, read from the run: Achilles's straight line and the tortoise's parabola cross twice, at 11.8975 s and 168.1025 s. Between the crossings Achilles leads, by most at 90 s, where the parabola's slope equals his 10 m/s.
:::

At $t = 10 s$, Achilles is at 100 m and the tortoise at 115 m, now at 2 m/s.

At $t = 11.8975 s$, Achilles catches it at 118.98 m, the tortoise moving at 2.19 m/s.

At $t = 100 s$, Achilles leads, at 1000 m to the tortoise's 700 m; the tortoise has passed his 10 m/s and is closing at 1 m/s.

At $t = 168.1025 s$, the tortoise, now at 17.81 m/s, passes Achilles at 1681 m.

At $t = 200 s$, the run stops: Achilles at 2000 m, the tortoise at 2300 m and 21 m/s.

### What it shows

The tortoise's acceleration bends its $x$–$t$ line into a parabola, which crosses Achilles's straight line twice. Both roots of the quadratic are meetings, and the gap is widest in Achilles's favour where its rate is zero:

$$
d′(t) = −9 + 0.1t = 0
⇔ t = 90 s
$$

where the two speeds are equal.

### Try

Set the tortoise's acceleration to 0.2 m/s²: the meetings move to the roots of

$$
0.1t² − 9t + 100 = 0
⇔ t = 12.98 s or t = 77.02 s
$$

### Where the model stops

The tortoise accelerates without limit, past 21 m/s (A0.14).

### Sources

Zeno's chase, as in ZENO_SPEED_RATIOS (Aristotle, *Physics* VI.9, 239b). The tortoise's acceleration of 0.1 m/s² is a labelled assumption, small enough that the first meeting stays near Zeno's 11 s.
