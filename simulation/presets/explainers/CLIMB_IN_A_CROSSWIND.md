### The question

A plane flies through the air at 40 m/s along $z$, climbing at 3 m/s, while the air drifts across its path at 9 m/s along $x$. How fast does the plane move over the ground, where is it when it is 300 m up, and what does a balloon drifting with the wind see?

### The calculator's answer

Over the ground the plane moves at its velocity through the air plus the air's:

$$
v = (0, 3, 40) m/s + (9, 0, 0) m/s = (9, 3, 40) m/s
|v| = √(9² + 3² + 40²) m/s = √1690 m/s = 41.11 m/s
$$

It is 300 m up when

$$
3 m/s × t = 300 m,   t = 100 s
r(100 s) = (9, 3, 40) m/s × 100 s = (900, 300, 4000) m
$$

carried 900 m sideways. The balloon moves with the air, so it sees

$$
v − v_{air} = (9, 3, 40) m/s − (9, 0, 0) m/s = (0, 3, 40) m/s
|v − v_{air}| = √(3² + 40²) m/s = 40.11 m/s
$$

the plane's velocity through the air.

::: figure vectors
unit: m/s
vector: wind, along x | 9 | 0
vector: through the air, along z | 0 | 40
sum: over the ground
components: yes
caption: The plane's velocity seen from above, in the plane of x (across) and z (ahead): the wind's 9 m/s and the plane's 40 m/s through the air, tip to tail; the 3 m/s climb points out of the page.
:::

### In the scene

Three axes: $x$ along the wind, $y$ up, $z$ along the plane's heading. The Balloon drifts from the origin at $(9, 0, 0) m/s$; the Plane leaves the origin at $(9, 3, 40) m/s$. Watches mark the plane at $z = 2000 m$ and at $y = 300 m$; the run stops at the second. The step is 0.1 s.

### Look

At $t = 50 s$, the plane is at $(450, 150, 2000) m$ and the balloon at $(450, 0, 0) m$, on the same $x$. From the balloon the plane is at $(0, 150, 2000) m$, moving at $(0, 3, 40) m/s$:

$$ √(150² + 2000²) m = 2005.6 m $$

At $t = 100 s$, the plane is 300 m up at $(900, 300, 4000) m$, moving at 41.11 m/s over the ground, and the run stops. From the balloon it is at $(0, 300, 4000) m$ and still moves at 40.11 m/s: the 900 m of drift does not show from the balloon.

### What it shows

Relative velocity in three axes is the difference of the two velocities, as in two. The wind carries the balloon and the plane alike, so from the balloon the drift vanishes and only the plane's motion through the air remains.

### Try

Double the wind to 18 m/s for both: the plane is still 300 m up at 100 s, now at $(1800, 300, 4000) m$, and the balloon still sees $(0, 3, 40) m/s$.

### Where the model stops

The wind is uniform and steady and carries the plane exactly (A0.13); real wind varies with height and gusts.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3 (vectors in three dimensions, by components) and Lec. 3–4 (relative velocity by vector subtraction).
