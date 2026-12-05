### The question

A hunter aims a dart straight at a monkey hanging 20 m away and 10 m up. The monkey lets go at the instant of the shot. The dart leaves at $(20, 10) m/s$, along the line of aim. Does it hit?

### The calculator's answer

Each moves as it would without gravity, less the same fall:

$$
r_{dart} = (20t, 10t) − (0, ½gt²)
r_{monkey} = (20, 10) − (0, ½gt²)
$$

The dart reaches the monkey's $x$ when $20t = 20$, at $t = 1 s$. Both have then fallen

$$ ½g (1 s)² = ½ × 9.82 m/s² × 1 s² = 4.91 m $$

below where they would have been, so both are at

$$ y = 10 m − 4.91 m = 5.09 m $$

::: figure plot
xlabel: x, m
ylabel: y, m
path: line of aim | 20*t | 10*t | 0 | 1 | 4 3
path: dart | 20*t | 10*t - 4.91*t*t | 0 | 1
path: monkey | 20 + 0*t | 10 - 4.91*t*t | 0 | 1
point: at 0.5 s | 10 | 3.77
point: at 0.5 s | 20 | 8.77
point: the meeting at 1 s | 20 | 5.09
caption: The dart's parabola and the monkey's drop, from the formulas. At 0.5 s each lies 1.23 m below its gravity-free place, and the line between them is parallel to the line of aim; at 1 s they meet 5.09 m up.
:::

### In the scene

The Dart leaves the origin at $(20, 10) m/s$; the Monkey hangs at $(20, 10) m$ and lets go. Both have the Earth's surface pull. A watch stops the run when they meet along $x$; no watch looks at the heights, which are the experiment. The step is 0.1 ms.

### Look

At $t = 0 s$, the dart leaves the origin aimed at the monkey.

At $t = 0.5 s$, the dart is at $(10, 3.77) m$ and the monkey at $(20, 8.77) m$: each has fallen 1.23 m. The gap and the monkey's velocity relative to the dart:

$$
r_{monkey} − r_{dart} = (10, 5) m,   √(10² + 5²) m = 11.18 m
v_{monkey} − v_{dart} = (−20, −10) m/s,   √(20² + 10²) m/s = 22.36 m/s
$$

The gap lies along the line of aim and the relative velocity points straight back along it: the gap shrinks without turning.

At $t = 1 s$, the dart reaches the monkey at 5.09 m up, and the run stops.

### What it shows

Seen from the monkey the dart has no acceleration, since both have the same: relative to the monkey it flies straight along the line of aim at (20, 10) m/s. Aiming at the monkey hits it at any launch speed, provided the dart arrives before the monkey reaches the ground.

### Try

Fire at (10, 5) m/s: the meeting comes at 2 s, 9.64 m below the launch, after the monkey passed the ground at 1.43 s. Aim high at (20, 12) m/s: at 1 s the dart is 2 m above the monkey, the 2 m/s its aim was off.

### Where the model stops

No air (A0.14): drag slows the dart more than the monkey, and the dart passes below it.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 4, "The Motion of Projectiles" (the monkey and the hunter, shown in the lecture hall).
