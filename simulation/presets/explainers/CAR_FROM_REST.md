### The question

A car pulls away from a standstill, gaining 2 m/s of speed every second. How fast is it going after 10 s, and how far has it gone?

### The calculator's answer

From rest at $a = 2 m/s²$, at $t = 10 s$:

$$
v = at = 20 m/s
$$

$$
x = ½at² = 100 m
$$

the area of the triangle under the velocity line, $½ × 10 s × 20 m/s$.

::: figure run
quantity: velocity
mark: 10 | t = 10 s: 20 m/s
caption: The car's velocity against time, read from the run: a straight line of slope $a = 2 m/s²$. The triangle under it, base 10 s and height 20 m/s, has the area $½ × 10 s × 20 m/s = 100 m$, the distance gone.
:::

### In the scene

The Car starts at $x = 0$, at rest, with $a = 2 m/s²$. The run stops at 10 s. The step is 1 ms.

### Look

::: figure run
mark: 1 | t = 1 s: 1 m
mark: 5 | t = 5 s: 25 m
caption: The car's position against time, read from the run: the parabola $x = ½at²$, through 1 m at 1 s, 25 m at 5 s and 100 m at 10 s.
:::

At $t = 0 s$, the car stands at $x = 0$.

At $t = 1 s$, $x = 1 m$ and $v = 2 m/s$.

At $t = 5 s$, $x = 25 m$ and $v = 10 m/s$: five times the time, twenty-five times the distance.

At $t = 10 s$, $x = 100 m$ and $v = 20 m/s$, and the run stops. The simulation reads 99.99 m: each 1 ms step moves the car at the speed the step began with, and the shortfall sums to

$$ ½ a t dt = ½ × 2 m/s² × 10 s × 0.001 s = 1 cm $$

### What it shows

Constant acceleration: the velocity graph is a straight line of slope 2 m/s², the position graph a parabola. With $v ∝ t$ and $x ∝ t²$, doubling the time doubles the speed and quadruples the distance.

### Try

Set the acceleration to 4 m/s²: 40 m/s and 200 m at 10 s.

### Where the model stops

The acceleration is given outright and holds at every speed (A0.14); a real car's falls as its speed rises.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (one-dimensional kinematics, motion under constant acceleration); MIT 18.01 Fall 2006 (Jerison), Lec. 1.
