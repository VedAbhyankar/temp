### The question

A cart starts at 0.00 ± 0.01 m, moving at 3.00 ± 0.05 m/s and accelerating at 2.0 ± 0.1 m/s², each input known to its least count. Where is it at 5 s, and how sure is that?

### The calculator's answer

$x = x₀ + v₀t + ½at²$ grows with every input, so its extreme values come from the extreme inputs:

$$
x_{min} = −0.01 + 2.95 × 5 + ½ × 1.9 × 25 = 38.49 m
x_{max} = 0.01 + 3.05 × 5 + ½ × 2.1 × 25 = 41.51 m
$$

so $x(5 s) = 40.0 ± 1.51 m$. The speed $v₀ + at$ lies in $13.0 ± 0.55 m/s$.

### In the scene

One Cart with the three ranged inputs. The run stops at 5 s. The step is 1 ms.

### Look

::: figure run
mark: 1 | t = 1 s: 4.0 ± 0.12 m
caption: The cart's position against time, read from the run, with its band: 2 cm wide at the start, it opens like a horn to $±1.6 m$ at 5 s.
:::

At $t = 0 s$, the cart's band is 2 cm wide.

At $t = 1 s$, it is at $4.0 ± 0.12 m$, moving at $5.0 ± 0.16 m/s$.

At $t = 5 s$, it reads $39.995 ± 1.6 m$, moving at $13.0 ± 0.56 m/s$: the calculator's $40.0 ± 1.51 m$ less the step's 5 mm lag, with the step's declared error added and the radius rounded up to two figures. The band on the $x$–$t$ graph has opened like a horn.

### What it shows

The radius of the place is the sum of each input's least count times the power of $t$ it carries:

$$
r_x(t) = r₀ + r_v t + ½ r_a t²
r_x(5 s) = 0.01 + 0.05 × 5 + ½ × 0.1 × 25 = 0.01 + 0.25 + 1.25 = 1.51 m
$$

After the first second the acceleration's least count dominates: of the 1.5 m at 5 s, 1.25 m comes from the $±0.1 m/s²$. A prediction of where the cart will be is only as good as the worst-known input times the power of $t$ it carries.

### Try

Set the acceleration's least count to $±0.01 m/s²$: the half-width at 5 s falls to $0.01 + 0.25 + 0.125 = 0.385 m$, about 0.4 m.

### Where the model stops

The inputs are fixed values inside their ranges (A0.14); the cart has no watch, since a crossing inside a 3 m band has no single moment.

### Sources

The kinematic formula of Galileo's *Two New Sciences*, Third Day; the ranges are the least counts (A0.8, A0.10), labelled.
