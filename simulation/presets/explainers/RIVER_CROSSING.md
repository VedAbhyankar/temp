### The question

A boat heads straight across a river 100 m wide at 4 m/s through the water, while the current carries the water downstream at 3 m/s. How fast does it move over the ground, how long does it take to cross, and where does it land? What does someone drifting on a float see?

### The calculator's answer

Over the ground the boat moves at its velocity through the water plus the water's:

$$
v = (0, 4) m/s + (3, 0) m/s = (3, 4) m/s
|v| = √(3² + 4²) m/s = 5 m/s
$$

Only the 4 m/s across carries it over:

$$
T = 100 m / 4 m/s = 25 s
x(T) = 3 m/s × 25 s = 75 m
$$

downstream. The float drifts with the water and sees the boat go straight across:

$$ v − w = (3, 4) m/s − (3, 0) m/s = (0, 4) m/s $$

::: figure vectors
unit: m/s
vector: through the water | 0 | 4
vector: current | 3 | 0
sum: over the ground
caption: The boat's velocity through the water, straight across, plus the current's, tip to tail: 5 m/s over the ground on a slant of 3 along for 4 across.
:::

::: figure plot
xlabel: x, downstream, m
ylabel: y, across, m
path: the boat, over the ground | 3*t | 4*t | 0 | 25
path: the float | 3*t | 0*t | 0 | 25 | 4 3
path: the far bank | 100*t | 100 + 0*t | 0 | 1 | 2 3
point: at 10 s | 30 | 40
point: at 10 s | 30 | 0
caption: The crossing from the bank: the boat on its slant to the far bank 75 m downstream, the float drifting below it, the boat straight across from the float at every moment.
:::

### In the scene

$x$ runs downstream, $y$ across. The Float drifts from the origin at $(3, 0) m/s$; the Boat leaves the origin at $(3, 4) m/s$. A watch stops the run at the far bank. The step is 10 ms.

### Look

At $t = 0 s$, boat and float leave the origin together.

At $t = 10 s$, the boat is at $(30, 40) m$ and the float at $(30, 0) m$: the boat is straight across from the float, 40 m out.

At $t = 25 s$, the boat reaches the far bank 75 m downstream, still straight across from the float, and the run stops.

### What it shows

Velocities add (A1.13): the current carries the boat and the float alike, so from the float the drift vanishes and the boat crosses straight. From the bank the same crossing runs on a slant at 5 m/s.

### Try

Double the current to 6 m/s for both: the crossing still takes 25 s, lands 150 m downstream, and the float still sees the boat go straight across at 4 m/s. To land straight across, head upstream (CROSSING_STRAIGHT_OVER).

### Where the model stops

The current is uniform from bank to bank, a given of the scene; a real river runs faster in the middle and slower at the banks.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction); Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (motion shared with a moving ship is not seen aboard it).
