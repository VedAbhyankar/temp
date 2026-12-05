### The question

Galileo's cabin at five ship speeds, 0, 2, 5, 10 and 20 m/s: a jumper leaves a mark on the deck at 2 m/s forward or aft, relative to the deck, and lands 0.8 s later. Does the jump measured on the deck depend on the ship's speed? Does the jump measured from the shore?

### The calculator's answer

Relative to the deck the jumper moves at ±2 m/s whatever the ship's speed $u$; relative to the shore at $u ± 2 m/s$. Over $T = 0.8 s$:

$$
deck: ±2 m/s × 0.8 s = ±1.6 m
shore: (u ± 2 m/s) × 0.8 s = 0.8u ± 1.6 m
$$

the first the same for every ship, the second changing with it.

### In the scene

Five ships, each a Mark at speed $u$ with two jumpers at $u + 2$ and $u − 2$ m/s, all starting at $x = 0$. The run stops at 0.8 s. The step is 1 ms.

### Look

At $t = 0.8 s$, on every ship the forward jumper stands 1.6 m ahead of its mark and the aft one 1.6 m behind. Measured from the shore:

| $u$, m/s | 0 | 2 | 5 | 10 | 20 |
|---|---|---|---|---|---|
| forward jump, m | 1.6 | 3.2 | 5.6 | 9.6 | 17.6 |
| aft jump, m | −1.6 | 0 | 2.4 | 6.4 | 14.4 |

On the ship at 2 m/s the aft jumper has stood still against the shore.

::: figure plot
xlabel: ship's speed u, m/s
ylabel: jump, m
curve: shore, forward, 0.8u + 1.6 | 0.8*x + 1.6 | 0 | 20
curve: shore, aft, 0.8u − 1.6 | 0.8*x - 1.6 | 0 | 20
curve: deck, ±1.6 m | 1.6 + 0*x | 0 | 20 | 4 3
curve: deck, aft | -1.6 + 0*x | 0 | 20 | 4 3
point: the run, from the shore | 0 | 1.6
point: the run, from the shore | 2 | 3.2
point: the run, from the shore | 5 | 5.6
point: the run, from the shore | 10 | 9.6
point: the run, from the shore | 20 | 17.6
point: the run, from the shore | 0 | -1.6
point: the run, from the shore | 2 | 0
point: the run, from the shore | 5 | 2.4
point: the run, from the shore | 10 | 6.4
point: the run, from the shore | 20 | 14.4
caption: The jumps against the ship's speed: measured on the deck, two flat lines at $±1.6 m$; measured from the shore, two parallel lines of slope 0.8 s, the aft one crossing zero at $u = 2 m/s$. The dots are the run's ten shore jumps.
:::

### What it shows

The deck is a frame moving with the ship: every velocity in it is the shore velocity less $u$, and the jump measured there is the same on all five ships. The shore sees the same jumps carried along by the ship, $0.8u$ each; the aft jump changes sign at $u = 2 m/s$, where the jumper's velocity relative to the shore is zero.

### Try

Set the jumpers' speed to 3 m/s: the deck jumps become ±2.4 m on every ship, and the shore's aft jump changes sign at $u = 3 m/s$.

### Where the model stops

The jumpers move at steady speeds on a line, with no rise and fall (A0.13); the jump through the air in a plane is Tier 1's GALILEOS_SHIP_CABIN.

### Sources

Galileo, *Dialogo* (1632), Second Day, as in GALILEOS_SHIP_CABIN. The five ship speeds are the scene's choice; a velocity on the deck is the shore velocity less u, Galilean relative motion (A1.13).
