### The question

The river of RIVER_CROSSING again: 100 m wide, a current of 3 m/s. A boat moving at 5 m/s through the water must land straight across from where it starts. Which way does it head, how long does it take, and what does a float drifting with the current see?

### The calculator's answer

To land straight across, its velocity over the ground must have no part along the river, so its velocity through the water $u$ cancels the current's $(3, 0) m/s$:

$$
u = (−3, u_y),   3² + u_y² = 5²
u_y = 4 m/s,   u = (−3, 4) m/s
$$

Over the ground, and across the river:

$$
v = u + w = (−3, 4) m/s + (3, 0) m/s = (0, 4) m/s
T = 100 m / 4 m/s = 25 s
$$

The float moves with the water and sees

$$ v − w = (0, 4) m/s − (3, 0) m/s = (−3, 4) m/s $$

the boat's velocity through the water.

::: figure vectors
unit: m/s
vector: through the water, u | -3 | 4
vector: current, w | 3 | 0
sum: over the ground, v
caption: The boat's velocity through the water, pointed upstream, plus the current's, tip to tail: the sum points straight across the river, 4 m/s.
:::

### In the scene

$x$ runs downstream, $y$ across. The Float drifts from the origin at $(3, 0) m/s$; the Boat leaves the origin at $(−3, 4) + (3, 0) m/s$. A watch stops the run at the far bank. The step is 10 ms.

### Look

At $t = 0 s$, the boat moves straight across at 4 m/s over the ground, heading upstream through the water.

At $t = 10 s$, the boat is at $(0, 40) m$ and the float at $(30, 0) m$. From the float the boat is at

$$ (0, 40) m − (30, 0) m = (−30, 40) m,   √(30² + 40²) m = 50 m $$

away, moving at 5 m/s.

At $t = 25 s$, the boat reaches the far bank at $(0, 100) m$, straight across, and the run stops. The float has drifted to 75 m downstream.

### What it shows

Velocities add (A1.13): the boat's ground velocity is its velocity through the water plus the water's. Heading straight across (RIVER_CROSSING) takes the same 25 s and lands 75 m downstream; heading upstream spends 3 m/s of the boat's speed on cancelling the current, and only the 4 m/s across carries it over in both.

### Try

Head upstream less, at $(−2, 4) m/s$ through the water: the crossing still takes 25 s, and the boat lands 25 m downstream.

### Where the model stops

The current is uniform across the river (A0.13); a real river runs faster in the middle than at the banks.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector addition and subtraction).
