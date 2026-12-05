### The question

In our universe a vector has one length: the distance between two places (A1.3) and the length of a velocity (A1.26) are both Euclid's. Bend them apart, the distance Euclid's and a velocity's length taxicab, $|v_x| + |v_y|$. Is the closing speed of two bodies then the rate at which their gap shrinks?

### The calculator's answer

A starts at the origin at $(6, 0) m/s$; B at $(30, 40) m$ at $(0, −8) m/s$. The gap and the velocity of A relative to B:

$$
d = r_B − r_A = (30, 40) m,   |d|₂ = √(30² + 40²) m = 50 m
u = v_A − v_B = (6, 8) m/s
|u|₁ = (6 + 8) m/s = 14 m/s,   |u|₂ = √(6² + 8²) m/s = 10 m/s
$$

The Euclid distance falls at the part of $u$ along the gap, whatever norm reads the velocity:

$$ −(d/dt) |d|₂ = (d · u) / |d|₂ = (30 × 6 + 40 × 8)/50 m/s = 10 m/s $$

and the bodies meet at 5 s at $(30, 0) m$.

::: figure plot
xlabel: x, m
ylabel: y, m
path: A | 30*t | 0*t | 0 | 1
path: B | 30 + 0*t | 40 - 40*t | 0 | 1
path: the gap at 0 s, 50 m | 30*t | 40*t | 0 | 1 | 4 3
path: the gap at 2.5 s, 25 m | 15 + 15*t | 20*t | 0 | 1 | 4 3
point: the meeting at 5 s | 30 | 0
caption: The two paths and the gap at 0 s and 2.5 s: the gap keeps its direction and falls 25 m in 2.5 s, 10 m/s, while the taxicab norm reads the relative velocity as 14 m/s.
:::

### In the scene

A plane with A1.26 bent to the taxicab norm and A1.3 left Euclid's. Watches mark A at $x = 30 m$ and B at $y = 0$; the run stops at 5 s. The step is 1 ms.

### Look

At $t = 0 s$, the gap reads 50 m and the relative speed 14 m/s.

At $t = 2.5 s$, A is at $(15, 0) m$ and B at $(30, 20) m$: the gap is 25 m, fallen 25 m in 2.5 s, 10 m/s, while the relative speed still reads 14 m/s.

At $t = 5 s$, both bodies are at $(30, 0) m$.

### What it shows

The closing speed equals the rate at which the distance falls only when the velocity and the distance are read by one norm. The taxicab 14 m/s measures the velocity's length, the 10 m/s the separation's change; our universe's law makes the two agree by taking both from Euclid's.

### Try

Set A1.26 back to Euclid's: the relative speed reads 10 m/s, the rate the gap falls. Bend A1.3 to taxicab too: the gap reads 70 m at the start and falls at 14 m/s.

### Where the model stops

An alternate universe (A1.26 bent); the bodies' motion is ours, and only the readings change.

### Sources

The numbers are labelled: a 3-4-5 triangle scaled by ten, so that the gap and the speeds are whole (`[label]`). The lengths and the closing rate are worked by hand from the vector formulas (`[hand]`), and the run's readings are read at the moments above. The norms are the assumptions A1.3 (the metric) and A1.26 (the norm of a vector's length), registered in `docs/notes/tier_notes/tier1.md`, Stop 1, entry 37.
