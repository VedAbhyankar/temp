### The question

A ball leaves the ground at $v = (15, 20) m/s$ under $(0, −9.82) m/s²$. Its path in the plane is a parabola that hides when the ball was where. What do $v$, $a$ and the displacement $Δr$ do along it, and what does each component do against time?

### The calculator's answer

Along $x$ nothing acts; up, it is a vertical throw:

$$
x = 15t,   v_x = 15 m/s
y = 20t − 4.910t²,   v_y = 20 − 9.820t
$$

It tops out and lands at

$$
t_{top} = 20/9.820 s = 2.037 s,   r_{top} = (30.55, 20.37) m
T = 2 t_{top} = 4.073 s,   x(T) = 61.10 m
$$

The vector binds the two components; at 1 s:

$$
v = v_x x̂ + v_y ŷ = (15 x̂ + 10.18 ŷ) m/s
|v| = √(15² + 10.18²) m/s = 18.13 m/s,   arctan(10.18/15) = 34.2°
$$

The acceleration, $(−9.82 m/s²) ŷ$, is one arrow throughout. The displacement needs no origin; from 1 s to 3 s:

$$
Δr = r(3 s) − r(1 s) = (45, 15.82) m − (15, 15.09) m = (30 x̂ + 0.73 ŷ) m
$$

::: figure plot
xlabel: time, s
ylabel: x(t) and y(t), m
curve: x(t) = 15t | 15*x | 0 | 4.073
curve: y(t) = 20t − 4.910t² | 20*x - 4.910*x*x | 0 | 4.073 | 4 3
point: the top, at 2.037 s | 2.037 | 20.37
point: the top, at 2.037 s | 2.037 | 30.55
caption: The two components against time, from the formulas: x(t) a straight line of slope 15 m/s, y(t) a parabola symmetric about 2.037 s. Read at one moment, the two give one point of the path.
:::

::: figure plot
xlabel: x, m
ylabel: y, m
path: the path | 15*t | 20*t - 4.910*t*t | 0 | 4.073
path: Δr from 1 s to 3 s | 15 + 30*t | 15.09 + 0.73*t | 0 | 1 | 4 3
path: r at 3 s | 45*t | 15.82*t | 0 | 1 | 2 3
point: the ball at 1 s and 3 s | 15 | 15.09
point: the ball at 1 s and 3 s | 45 | 15.82
caption: The path in the plane: the displacement from 1 s to 3 s, dashed, runs between the ball's two places; the position at 3 s, dotted, runs from the origin. The two arrows differ.
:::

### In the scene

The Ball leaves the origin at $(15, 20) m/s$ with the Earth's surface pull. Watches mark the top and the landing. The preset opens with $v$ and $a$ as arrows, the displacement from a start time, each arrow's components along the axes, and $x(t)$ above $y(t)$ beside the path. The step is 1 ms.

### Look

At $t = 1 s$, the ball is at $(15, 15.09) m$. The velocity arrow's components are 15 m/s along and 10.18 m/s up; $x(t)$ is a straight line and $y(t)$ a curve still rising.

At $t = 2.04 s$, the ball is at the top, $(30.6, 20.37) m$: the velocity arrow lies along $x$, its up component gone, and the slope of $y(t)$ is zero while $x(t)$ keeps its slope of 15 m/s.

At $t = 3 s$, the ball is at $(45, 15.82) m$, moving at 17.7 m/s, 32° below level. With the start at 1 s, $Δr$ runs from the ball's place then to its place now, $(30, 0.73) m$; $r$ runs from the origin to $(45, 15.8) m$.

### What it shows

The path gives the shape; the two graphs put the clock on an axis. x(t) shows equal distances in equal times, y(t) a rise and fall symmetric about 2.04 s, and read at one moment they give the one point of the path. The velocity arrow turns and changes length, the acceleration arrow stays one arrow, and the speed is least at the top, 15 m/s, where v_y vanishes.

### Try

Set the start of Δr to 2.04 s and watch the arrow shrink to nothing at that moment and grow again. Throw at (30, 20) m/s: y(t) is unchanged, x(t) twice as steep, and the ball lands at 122.2 m at the same 4.073 s.

### Where the model stops

No air (A0.14).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (vectors; projectile motion as two independent motions); Galileo, Two New Sciences, Fourth Day (the parabola as the sum of a uniform motion and a falling one).
