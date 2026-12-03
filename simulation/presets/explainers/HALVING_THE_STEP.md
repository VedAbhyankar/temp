### The question

The 20 m drop of BALL_DROP, stepped every 0.1 s and every 0.05 s. Does the landing a simulation reports depend on its step?

### The calculator's answer

The ball lands at √(2h / g) = 2.018 s whatever the step. Forward Euler moves the ball through each step at the speed the step began with, so a ball speeding up lags the true one by ½ g t dt: 0.49 m at 1 s with dt = 0.1 s, a hundred times the lag of the 1 ms run. Halving dt halves the lag.

### In the scene

The Ball from 20 m, at rest, with the Earth's surface pull, −9.820 m/s², stepped every 0.1 s. A watch stops the run at the ground. Compare runs the scene again at 0.1 s and 0.05 s side by side.

### Look

At t = 1 s, the ball reads 15.58 m against the true 15.09 m: half a metre behind.

At t = 2 s, it reads 1.34 m, still in the air, where the true ball is 0.36 m up.

At t = 2.1 s, the landing is noticed, at 20.62 m/s. The watch places it between 1.99 s and 2.21 s, a window wide enough to hold the true 2.018 s. In Compare, the 0.05 s run notices it at 2.05 s.

### What it shows

Halving the step moved the noticed landing from 2.10 s to 2.05 s: Euler's error is in proportion to the step, a first-order method, and both runs land late, as Euler must for a body speeding up. However coarse the step, the window holds the true landing.

### Try

In Compare, add 0.025 s and 0.0125 s: the noticed landings close in on 2.018 s from above. Set the scene's own step to 0.5 s: the ball is noticed at 2.5 s.

### Where the model stops

Forward Euler holds the acceleration fixed through each step (A0.15, A0.16); the higher-order integrators that shrink this error faster arrive in Tier 5.

### Sources

MIT 18.03 Spring 2010 (Mattuck), Lec. 2 (Euler's numerical method and its error); MIT 8.01 Fall 1999 (Lewin), Lec. 2.
