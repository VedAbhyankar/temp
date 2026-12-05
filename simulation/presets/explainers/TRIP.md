### The question

A car accelerates from rest at 2 m/s² for 10 s, cruises at the speed it has reached for 20 s, then brakes at 4 m/s² until it stops. How far does it go, and when does it stop?

### The calculator's answer

The cruising speed is $2 × 10 = 20 m/s$, and the braking takes $20/4 = 5 s$, so the car stops at $t = 35 s$. The distance is the area under the velocity graph, a trapezoid:

$$
x = ½ × 10 s × 20 m/s + 20 s × 20 m/s + ½ × 5 s × 20 m/s
= 100 m + 400 m + 50 m
= 550 m
$$

::: figure run
quantity: velocity
mark: 10 | t = 10 s: cruising begins
mark: 30 | t = 30 s: the brakes go on
caption: The car's velocity against time, read from the run: a trapezoid, rising for 10 s, flat at 20 m/s for 20 s, falling to zero at 35 s. Its three pieces have the areas 100, 400 and 50 m.
:::

### In the scene

The Car starts at rest with 2 m/s². Scheduled changes add $−2 m/s²$ at 10 s, bringing the sum to zero, and $−4 m/s²$ at 30 s. A watch stops the run when the velocity reaches zero. The step is 0.01 s.

### Look

::: figure run
mark: 10 | t = 10 s: 100 m
mark: 20 | t = 20 s: 300 m
mark: 30 | t = 30 s: 500 m
caption: The car's position against time, read from the run: a parabola, a straight line of slope 20 m/s and a second parabola, joined without corners, ending at 550 m.
:::

At $t = 10 s$, the car has gone 100 m and reached 20 m/s.

At $t = 20 s$, it has gone 300 m, cruising.

At $t = 30 s$, it has gone 500 m, and the brakes go on.

At $t = 35 s$, it stops 550 m from the start, and the run stops.

### What it shows

Distance is the integral of velocity, the area under its graph, as velocity is the slope of the position graph:

$$ x(t) = ∫₀ᵗ v(s) ds,  v = dx/dt $$

Piecewise constant acceleration gives a velocity graph of straight pieces and a position graph of parabolas and a straight line joined without corners.

### Try

Brake at 20 s: the car stops at 25 s, 350 m on. Brake at 2 m/s²: it stops at 40 s, 600 m on.

### Where the model stops

The accelerations switch on and off instantly (A0.15); a real car's jerk is finite.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1 (the derivative), with the integral as the area under a curve.
