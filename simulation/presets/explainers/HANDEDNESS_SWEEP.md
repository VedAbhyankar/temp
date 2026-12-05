### The question

A valve on a wheel turning about an axle has velocity $ω × r$, with $ω$ along the axle. Four valves turn at +2, −2, +4 and −4 rad/s. What changes with the sense of the turning, and what stays?

### The calculator's answer

At radius $R = 0.5 m$, with $ω = (0, 0, ω)$ and $r = R(cos ωt, sin ωt, 0)$:

$$
v = ω × r = ωR(−sin ωt, cos ωt, 0),   |v| = |ω|R
a = −ω² r,   |a| = ω²R
$$

| $ω$, rad/s | ±2 | ±4 |
|---|---|---|
| speed $ωR$, m/s | 1 | 2 |
| acceleration $ω²R$, m/s², toward the hub | 2 | 8 |

The sense sits in the sign of $ω$. At $(0, 0.5, 0) m$, with $ẑ × ŷ = −x̂$:

$$
(2 ẑ) × (0.5 ŷ) = (−1 m/s) x̂
(−2 ẑ) × (0.5 ŷ) = (+1 m/s) x̂
$$

and the flat cross product carries the same sign:

$$ r × v = (0, 0, R²ω) = (±0.5 m²/s) ẑ   at ω = ±2 rad/s $$

::: figure plot
xlabel: x, m
ylabel: y, m
path: the circle, R = 0.5 m | 0.5*math.cos(t) | 0.5*math.sin(t) | 0 | 6.2832
path: +2 rad/s, an eighth of a turn | 0.5*math.cos(t) | 0.5*math.sin(t) | 0 | 0.7854 | 4 3
path: −2 rad/s, an eighth of a turn | 0.5*math.cos(t) | -0.5*math.sin(t) | 0 | 0.7854 | 4 3
point: start | 0.5 | 0
point: at 0.3927 s | 0.354 | 0.354
point: at 0.3927 s | 0.354 | -0.354
caption: The ±2 rad/s valves seen from +z: from (0.5, 0) m one goes counterclockwise, the other clockwise, and at 0.3927 s they stand mirror-wise across the x axis.
:::

### In the scene

Four paths of kind `helix` at radius 0.5 m with no climb, a circle each, at +2, −2, +4 and −4 rad/s, all starting at $(0.5, 0, 0) m$. The sandbox draws $ω$ along $+z$ for the positive rates and along $−z$ for the negative. The run stops at a quarter turn at 2 rad/s. The step is 1 ms.

### Look

At $t = 0 s$, the four valves start together at $(0.5, 0, 0) m$, moving at $(0, 1, 0)$, $(0, −1, 0)$, $(0, 2, 0)$ and $(0, −2, 0) m/s$.

At $t = 0.3927 s$, an eighth of a turn at 2 rad/s, the ±2 rad/s valves stand mirror-wise at $(0.35, ±0.35, 0) m$, their $x$ velocities equal and their $y$ velocities opposite. The ±4 rad/s valves have turned a quarter, to $(0, ±0.5, 0) m$.

At $t = 0.7854 s$, a quarter turn at 2 rad/s, the +2 valve is at $(0, 0.5, 0) m$ and the −2 valve at $(0, −0.5, 0) m$, both moving at $−1 m/s$ along $x$, both accelerating at 2 m/s² toward the hub.

### What it shows

Speed, radius of curvature and the acceleration's size are the same for both senses of turning; only the sign of ω, and of r × v, tells them apart. In a right-handed frame, ω along +z means counterclockwise seen from +z.

### Try

Bend A1.27 to the left-handed world (LEFT_HANDED_WORLD): the same +2 rad/s valve reads r × v = −0.5 m²/s. Give the helix a climb of 0.6 m/s (MIRROR_HELIX): the turning gains a drift along the axle.

### Where the model stops

The paths are prescribed (A1.20); the wheel's own spin and its angular momentum are Tier 6's.

### Sources

The right-hand rule for omega and r x v is the convention of Gibbs's vector analysis (Vector Analysis, 1901, the cross product), and the helix with no climb is the project's `physics/kinematics/helix.py` (Tier 1, A1.20). The radius of 0.5 m and the rates of 2 and 4 rad/s are `[label]`s, as in the wheel of `RIGHT_HAND_WHEEL`. The readings are the run's, with ranges as printed; the 0.7854 s stop is the step's, 0.786 s.
