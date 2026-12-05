### The question

Huygens printed five theorems on the force that keeps a body on a circle (*Horologium Oscillatorium*, 1673, Part V). For an acceleration, the first three say how it depends on the radius, the speed and the period; the fifth pairs it with a fall. What do eleven circles and a falling body show of them?

### The calculator's answer

On a circle, with $ω = v/r$ and period $T = 2π/ω$:

$$ a = v²/r = ω²r = 4π²r/T² $$

Three sweeps follow, each holding one quantity fixed:

| sweep | held | varied | $a$, m/s² | theorem |
|---|---|---|---|---|
| $a = v²/r$ | $v = 3 m/s$ | $r$ = 1, 2, 4 m | 9, 4.5, 2.25 | II, falls as $r$ grows |
| $a = v²/r$ | $r = 2 m$ | $v$ = 1, 2, 3, 4 m/s | 0.5, 2, 4.5, 8 | III, as $v²$ |
| $a = 4π²r/T²$ | $T = 2π s$ | $r$ = 1, 2, 4 m | 1, 2, 4 | I, grows as $r$ |

::: figure plot
xlabel: radius r, m
ylabel: acceleration a, m/s²
curve: one speed, 3 m/s: a = 9/r | 9/x | 0.9 | 4.2
curve: one period, 2π s: a = r | x | 0.9 | 4.2 | 4 3
point: the run's circles | 1 | 9
point: the run's circles | 2 | 4.5
point: the run's circles | 4 | 2.25
point: the run's circles | 1 | 1
point: the run's circles | 2 | 2
point: the run's circles | 4 | 4
caption: Theorems II and I on one pair of axes: at one speed the acceleration falls as 1/r, at one period it grows as r. The dots are the run's six circles of those sweeps.
:::

::: figure plot
xlabel: speed v, m/s
ylabel: acceleration a, m/s²
curve: r = 2 m: a = v²/2 | x*x/2 | 0 | 4.3
point: the run's circles | 1 | 0.5
point: the run's circles | 2 | 2
point: the run's circles | 3 | 4.5
point: the run's circles | 4 | 8
caption: Theorem III: on one radius, 2 m, the acceleration grows as the square of the speed, the run's four circles on the parabola.
:::

The fall: a body falling from rest at 18 m/s² through $h = 1 m$, half the radius of a 2 m circle, reaches

$$
v = √(2 × 18 m/s² × 1 m) = 6 m/s
t = v / a = 6/18 s = 1/3 s
$$

A ball on that circle at 3 rad/s moves at the same speed, with the faller's own acceleration (Theorem V):

$$
v = ωr = 3 rad/s × 2 m = 6 m/s
v²/r = 36/2 m/s² = 18 m/s²
$$

### In the scene

Eleven prescribed circles about one centre, $(0, 4) m$, the largest standing on the ground, the three sweeps and the Ball of Theorem V (2 m at 3 rad/s), and the Faller at $(5.5, 5) m$, level with the Ball's circle's top, with $(0, −18) m/s²$. Watches mark the Faller at 6 m/s and 1 m down; the run stops at the second. The step is 1 ms.

### Look

At $t = 0 s$, the readings set each circle's acceleration beside its radius and speed: 9, 4.5 and 2.25 m/s² for the first sweep; 0.5, 2, 4.5 and 8 m/s² for the second; 1, 2 and 4 m/s² for the third. On every circle the acceleration is wholly normal.

At $t = 0.334 s$, the Faller has fallen 1 m and reached 6 m/s, the Ball's speed, at the 1/3 s worked out above, and the run stops. The Ball's acceleration toward the centre reads 18 m/s², the Faller's pull.

### What it shows

Huygens's three theorems are v²/r read along three sweeps, since speed, radius and period are tied by v = ωr. The fifth gives the same quantity as a motion: a body falling through half the radius under the circle's own acceleration gains the circle's speed.

### Try

Set the Ball to 6 rad/s: 12 m/s and 72 m/s². With its pull left at 18 m/s², the Faller must fall 4 m to reach 12 m/s; give it the Ball's 72 m/s² and the fall is again 1 m, half the radius.

### Where the model stops

The circles are prescribed (A1.20); Huygens's force is the cause of the acceleration, Tier 2's subject.

### Sources

Huygens, *Horologium Oscillatorium* (1673), Part V, Theorems I to V, as the dossier `docs/lab/experiments/HUYGENS_HOROLOGIUM.md` reads them (the Latin as OCR, the statements without proof). The kinematic form a = v^2 / r is the project's, written for an acceleration (Tier 1, `docs/project/stops/stop01_specs.md` section 1.4). The sweep values are `[label]` round numbers that spread the ratios; the readings are the run's, with ranges as the sandbox prints them.
