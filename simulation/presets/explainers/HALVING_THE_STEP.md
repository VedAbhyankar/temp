### The question

The 20 m drop of BALL_DROP, stepped every 0.1 s and every 0.05 s. Does the landing a simulation reports depend on its step?

### The calculator's answer

The ball lands at $t = √(2h/g) = 2.018 s$ whatever the step. Forward Euler moves the ball through each step at the speed the step began with, so a ball speeding up lags the true one by

$$
½ g t dt = ½ × 9.820 m/s² × 1 s × 0.1 s
= 0.49 m
$$

at 1 s with $dt = 0.1 s$, a hundred times the lag of the 1 ms run. The lag is $∝ dt$: halving $dt$ halves it.

### In the scene

The Ball from 20 m, at rest, with the Earth's surface pull, $−9.820 m/s²$, stepped every 0.1 s. A watch stops the run at the ground. Compare runs the scene again at 0.1 s and 0.05 s side by side.

### Look

::: figure run
calculator: yes
mark: 1 | t = 1 s: 15.58 m, true 15.09 m
mark: 2 | t = 2 s: 1.34 m, true 0.36 m
caption: The ball's height against time at $dt = 0.1 s$, read from the run (solid), beside the calculator's $y = h − ½gt²$ (dashed). The stepped ball runs above the true one, half a metre behind at 1 s, and is still in the air at 2 s.
:::

At $t = 1 s$, the ball reads 15.58 m against the true 15.09 m: half a metre behind.

At $t = 2 s$, it reads 1.34 m, still in the air, where the true ball is 0.36 m up.

At $t = 2.1 s$, the landing is noticed, at 20.62 m/s. The watch places it in

$$ 2.0 s ≤ t ≤ 2.2 s $$

a window wide enough to hold the true 2.018 s. In Compare, the 0.05 s run notices it at 2.05 s.

::: figure ranges
unit: s
xlabel: time of landing, s
range: the 0.1 s run's window | 2.0 | 2.2
point: noticed, dt = 0.1 s | 2.1
point: noticed, dt = 0.05 s | 2.05
point: the calculator | 2.018
caption: The landing on a line of time: the 0.1 s run's window holds the calculator's 2.018 s; the noticed landings, 2.1 s and 2.05 s, both lie above it and close in as the step halves.
:::

### What it shows

Halving the step moved the noticed landing from 2.10 s to 2.05 s. Euler's error is in proportion to $dt$, a first-order method, and both runs land late, as Euler must for a body speeding up. However coarse the step, the window holds the true landing.

### Try

In Compare, add 0.025 s and 0.0125 s: the noticed landings close in on 2.018 s from above. Set the scene's own step to 0.5 s: the ball is noticed at 2.5 s.

### Where the model stops

Forward Euler holds the acceleration fixed through each step (A0.15, A0.16); the higher-order integrators that shrink this error faster arrive in Tier 5.

### Sources

MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's numerical method and its error); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
