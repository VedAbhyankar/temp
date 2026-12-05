### The question

The equations of kinematics hold for a negative time step as for a positive one:

$$ x(t + h) = x + vh + ½ah² $$

for every real $h$. Does the Euler step, run backward, return a thrown ball to where it began? This world bends A0.17 ("time steps forward") to a universe whose step is negative, and runs a throw back from its end.

### The calculator's answer

Our universe's forward run throws a ball up at 20 m/s and steps it 2000 times by 1 ms, ending at $x = 20.3694 m$, $v = 0.3596 m/s$; the exact motion is at 20.3596 m at 2 s, so Euler overshot by

$$ ½gTh = ½ × 9.820 m/s² × 2 s × 0.001 s = 0.0098 m $$

Stepping back 2000 times by $−1 ms$, Euler errs by the same amount in the same direction again:

$$ x_{back} = 0.0098 m + 0.0098 m = gTh = 0.0196 m $$

missing the ground by twice one leg's error. The velocity comes back to exactly 20 m/s, since the acceleration is constant.

### In the scene

One axis with A0.17 bent backward and a step of $−1 ms$. The Ball starts at the forward run's end, 20.3694 m and 0.3596 m/s, with the Earth's surface pull. The run stops at $t = −2 s$.

### Look

::: figure run
calculator: yes
mark: -1 | t = −1 s: 15.10 m
caption: The ball's height against time, read from the backward run (solid), from $t = 0$ back to $−2 s$, beside the calculator's motion (dashed). The two parabolas end 0.0098 m apart at $−2 s$.
:::

At $t = 0 s$, the ball is at 20.37 m, moving up at 0.36 m/s, near its top.

At $t = −1 s$, it is back at 15.10 m, moving at 10.18 m/s, a second earlier along the throw.

At $t = −2 s$, the run stops with the ball at 0.0196 m and 20 m/s. The calculator's backward motion ends at 0.0098 m: the loop in the phase portrait fails to close by 2 cm.

::: figure plot
xlabel: velocity, m/s
ylabel: height, m
curve: the exact throw, x = (20² − v²)/(2g) | (400 - x*x)/(2*9.820) | 0 | 20
point: the backward run | 0.3596 | 20.3694
point: the backward run | 10.18 | 15.10
point: the backward run | 20 | 0.0196
caption: The phase portrait: height against velocity. The exact throw is one parabola from $(20 m/s, 0)$ to the top; the backward run starts on the forward run's end and comes back to 20 m/s at 0.0196 m, above the parabola's foot: the loop does not close.
:::

### What it shows

The equations are reversible; forward Euler is not. It takes the slope at the start of each step, which run backward is the other end of the forward step, so the errors of the two legs add. A method that is its own reverse, velocity Verlet (Tier 5), retraces the throw.

### Try

Halve the step to $−0.5 ms$: the return misses by 0.0098 m, half as much. Unbend A0.17: a negative step is refused, "time only steps forward".

### Where the model stops

An alternate universe (A0.17 bent); the reversibility of mechanics belongs to the equations, and Tier 12 asks why the world's processes still run one way.

### Sources

Newton, *Principia* Corollary to the Laws (the equations hold for time reversed is the later reading, Tier 5's time-reversal); forward Euler and its declared error, `docs/notes/tier_notes/tier0.md`; this bend, entry 38.
