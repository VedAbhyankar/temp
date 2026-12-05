### The question

Huygens printed five theorems on the force that keeps a body on a circle (*Horologium Oscillatorium*, 1673, Part V). For an acceleration, the first three say how it depends on the radius, the speed and the period; the fifth pairs it with a fall. What do eleven circles and a falling body show of them?

### The calculator's answer

On a circle the acceleration is v²/r = ω²r, with ω = v/r and period T = 2π/ω. Three sweeps follow:

- one speed, 3 m/s, on radii 1, 2 and 4 m: 9, 4.5 and 2.25 m/s², falling as the radius grows (Theorem II);
- one radius, 2 m, at speeds 1, 2, 3 and 4 m/s: 0.5, 2, 4.5 and 8 m/s², the square of the speed (Theorem III);
- one period, 2π s, on radii 1, 2 and 4 m: 1, 2 and 4 m/s², growing with the radius (Theorem I).

The fall: a body falling from rest at 18 m/s² through h = 1 m, half the radius of a 2 m circle, reaches v = √(2 × 18 × 1) = 6 m/s in 1/3 s. A ball on that circle at 3 rad/s moves at 6 m/s with v²/r = 18 m/s², the faller's own acceleration (Theorem V).

### In the scene

Eleven prescribed circles about one centre, (0, 4) m, the largest standing on the ground, the three sweeps and the Ball of Theorem V (2 m at 3 rad/s), and the Faller at (5.5, 5) m, level with the Ball's circle's top, with (0, −18) m/s². Watches mark the Faller at 6 m/s and 1 m down; the run stops at the second. The step is 1 ms.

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
