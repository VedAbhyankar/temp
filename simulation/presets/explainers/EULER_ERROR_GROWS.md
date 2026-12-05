### The question

A car sets off from rest at 2 m/s², and the scene steps it every 0.1 s, a step chosen large on purpose. How far is forward Euler's car from the true one, and how does the gap change with the step?

### The calculator's answer

The true car is at $x = t²$, moving at $v = 2t$ (metres, seconds). Forward Euler moves the car through each step at the velocity the step began with, then adds $a dt$ to the velocity. Its velocity stays exact; after $n$ steps, $t = n dt$, its position is

$$
x_n = a dt² (0 + 1 + … + (n − 1))
= ½ a dt² n (n − 1)
= ½ a t (t − dt)
$$

behind the true $½at²$ by

$$ ½at² − x_n = ½ a t dt $$

At $dt = 0.1 s$ that is 0.1 m at 1 s and 1 m at 10 s: $∝ t$ and $∝ dt$.

### In the scene

The Car starts at $x = 0$ at rest with $a = 2 m/s²$, stepped every 0.1 s. A watch asks when it reaches 25 m; the run stops at 10 s. The Error tab draws the simulated position less the calculator's at every step; Compare runs the scene at 0.1, 0.05, 0.01 and 0.001 s.

### Look

At $t = 1 s$, the car reads 0.9 m against the true 1 m, and 2 m/s, exact. The Error tab reads −0.1 m.

At $t = 5.1 s$, the 25 m mark is noticed one step late: at 5 s Euler's car is still 0.5 m short, at 24.5 m.

At $t = 10 s$, the car reads 99 m against the true 100 m, at exactly 20 m/s. The error line has fallen straight to −1 m, and the band the engine declares for each step's error has its edge on the zero line throughout: the declared error is the error itself (A0.16).

::: figure plot
xlabel: time, s
xunit: s
ylabel: simulated less true position, m
curve: −½ a t dt at dt = 0.1 s | -0.1*x | 0 | 10
curve: dt = 0.05 s | -0.05*x | 0 | 10
curve: dt = 0.01 s | -0.01*x | 0 | 10
point: the run, dt = 0.1 s | 1 | -0.1
point: the run, dt = 0.1 s | 5 | -0.5
point: the run, dt = 0.1 s | 10 | -1
caption: Euler's error against time, $−½ a t dt$ with $a = 2 m/s²$, one line for each step; the dots are the run's readings at 1, 5 and 10 s: −0.1, −0.5 and −1 m. Each line is straight, its slope $∝ dt$.
:::

### What it shows

Under a constant acceleration Euler's error is a straight line in time, $−½ a t dt$. Compare shows it at the end, $t = 10 s$:

| $dt$, s | 0.1 | 0.05 | 0.01 | 0.001 |
|---|---|---|---|---|
| error, m | 1 | 0.5 | 0.1 | 0.01 |

a hundredth of the step for a hundredth of the error. The other presets step every millisecond or less for this reason.

### Try

Set the step to 0.001 s: the 25 m mark is noticed at 5.001 s, and at 10 s the car reads 99.99 m.

### Where the model stops

The acceleration is constant within each step (A0.15); where it varies, the error takes other shapes, met from Tier 5 on.

### Sources

MIT 18.03 Spring 2010 (Mattuck), Lecture 2, "Euler's Numerical Method for y'=f(x,y)" (the error of Euler's method, in proportion to the step); MIT 8.01 Fall 1999 (Lewin), Lec. 2 (motion under a constant acceleration).
