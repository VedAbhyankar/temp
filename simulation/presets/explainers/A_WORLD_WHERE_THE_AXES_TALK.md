### The question

A thrown ball follows a parabola because its two axes are independent (A1.5): Huygens's third hypothesis, the two motions "considered separately, neither being impeded by the other" (*Horologium Oscillatorium*, Part II). What does a flight look like where the horizontal axis responds to the vertical velocity?

### The calculator's answer

Couple the axes by a rate $k$: $a_x = −k v_y$. The vertical motion is untouched, $v_y = v_{y0} − gt$, so the flight still lasts $2v_{y0}/g = 2.880 s$ and tops out at 10.18 m. Integrating,

$$
v_x = v_{x0} − k(v_{y0} t − ½gt²)
x = v_{x0} t − k(½v_{y0} t² − gt³/6)
$$

a cubic in $t$. At 20 m/s and 45° the range is

$$ R(k) = 40.73 − 19.56k m $$

38.78 m at $k = 0.1$ per second.

### In the scene

A plane with A1.5 bent to $k = 0.1$ per second. The Ball leaves the origin at 20 m/s and 45° with the Earth's surface pull; a watch stops the run at the ground. The step is 1 ms.

### Look

At $t = 1.44 s$, the ball is at its top, 10.19 m up and 19.39 m out, its horizontal speed down from 14.14 to 13.12 m/s: while the ball rises, $v_y > 0$ pushes it back. The height is our universe's 10.18 m to within the 7 mm of the step's error.

At $t = 2.882 s$, the ball is just past the landing, which the watch places at $2.8815 ± 0.0015 s$ around the calculator's 2.8802 s. On the way down the push reversed and gave back the horizontal speed: the ball lands at 14.14 m/s across, its launch value, 38.80 m out. The calculator's range at 2.880 s is 38.78 m, 1.95 m short of our universe's 40.73 m.

::: figure plot
xlabel: x, m
ylabel: y, m
path: ours, k = 0 | 14.142*t | 14.142*t - 4.910*t*t | 0 | 2.8802 | 4 3
path: k = 0.1 per second | 14.142*t - 0.1*(7.071*t*t - 9.820*t**3/6) | 14.142*t - 4.910*t*t | 0 | 2.8802
point: the run's top and landing | 19.39 | 10.19
point: the run's top and landing | 38.80 | 0
caption: The two paths in the plane from the calculator's formulas: ours, the dashed parabola, landing at 40.73 m; the coupled world's, the same heights at the same times but drawn back while the ball rises, landing at 38.78 m. The dots are the run's top and landing.
:::

### What it shows

The coupling bends only the horizontal motion: the height and the time of flight are ours, the range is shorter, and the path is no longer a parabola. In matrix form the velocity changes by a matrix acting on the velocity,

$$ dv/dt = [[0, −k], [0, 0]] v + (0, −g) $$

and Galileo's and Huygens's parabola says that matrix is zero.

### Try

Set $k$ to $−0.1$ per second: the range grows to 42.69 m. Set it to 0.2: 36.82 m. Set $k$ to 0, ours: 40.73 m, and a call that couples the axes is refused.

### Where the model stops

An alternate universe (A1.5 bent); in ours the axes couple only through forces that depend on the velocity, such as drag (AIR_PREVIEW).

### Sources

Huygens, *Horologium Oscillatorium* (1673), Part II, the third hypothesis (the dossier's text); Galileo, Two New Sciences, Fourth Day (the parabola); the bend is logged in `docs/notes/tier_notes/tier1.md`, entry 36.
