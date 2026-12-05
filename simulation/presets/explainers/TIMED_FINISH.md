### The question

Two runners start together. A runs at 10.00 m/s and B at 10.03 m/s, each speed known to ±0.005 m/s. Who reaches 100 m first, and can the clock's step decide it?

### The calculator's answer

$t = L/v$ over each speed's range:

$$
t_A = 100 m / (10.00 ± 0.005 m/s) ∈ [9.995 s, 10.005 s]
t_B = 100 m / (10.03 ± 0.005 m/s) ∈ [9.965 s, 9.975 s]
$$

The ranges do not overlap, so B wins by 0.020 to 0.040 s. A watch can only report that verdict if its window, widened by the step, stays apart from the other's.

### In the scene

A at $10.00 ± 0.005 m/s$ and B at $10.03 ± 0.005 m/s$ start at the origin, each with a watch at 100 m; the run stops when A finishes. The step is 0.01 s.

### Look

At $t = 9.97 s$, B crosses 100 m, the watch placing it at $9.970 ± 0.011 s$.

At $t = 10.00 s$, A crosses, at $10.000 ± 0.011 s$. B's window ends at 9.980 s and A's begins at 9.990 s, 0.010 s later: B wins.

::: figure ranges
unit: s
xlabel: finish, s
range: B, step 0.01 s | 9.959 | 9.981
range: A, step 0.01 s | 9.989 | 10.011
range: B, step 0.05 s | 9.949 | 10.001
range: A, step 0.05 s | 9.949 | 10.051
caption: The two finishes on a line of time, as the watches place them: at a step of 0.01 s the windows stand 0.010 s apart and B wins; at 0.05 s they overlap and the run names no winner.
:::

### What it shows

Here the ranges decide the verdict. Each finish is a stretch of time, set by the speeds' least counts and the step, and a winner exists only while the two stretches stay apart:

| step, s | B's window, s | A's window, s | verdict |
|---|---|---|---|
| 0.001 | 9.9705 ± 0.0056 | 10.0005 ± 0.0056 | B wins |
| 0.01 | 9.970 ± 0.011 | 10.000 ± 0.011 | B wins |
| 0.05 | 9.975 ± 0.026 | 10.000 ± 0.051 | none |

### Try

Set the step to 0.05 s and read the two windows; set it back to 0.001 s and compare.

### Where the model stops

The runners keep steady speeds from the gun (A0.13); a real sprint's start and its timing at the line add their own hundredths.

### Sources

The speeds 10.00 and 10.03 m/s and their ranges are labelled assumptions: the range is the half-unit of the last digit of the speed. The 0.03 s gap between the two finishes is a chosen margin of a close race, set by hand.
