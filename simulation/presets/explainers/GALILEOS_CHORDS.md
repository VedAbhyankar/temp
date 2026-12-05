### The question

A vertical circle 19.6 m across has its top at $(0, 19.6) m$ and its bottom at the origin. From the top three balls are let go at once: one down the diameter, two down straight chords 30° and 60° from the vertical. The steeper the chord, the longer it is. Which ball reaches the circle first?

### The calculator's answer

Down a chord at $θ$ from the vertical, Galileo's postulate of the same speed for the same height gives the acceleration along it, $a = gh/L$:

$$ a = g cos θ $$

The angle in a semicircle is right, so the chord from the top, with the diameter $D = 19.6 m$, is

$$ L = D cos θ $$

From rest:

$$
D cos θ = ½ g cos θ t²
D = ½ g t²
t = √(2D/g) = √(2 × 19.6 m / 9.820 m/s²) = 1.998 s
$$

The $cos θ$ cancels: every chord takes 1.998 s, the diameter too.

::: figure plot
xlabel: x, m
ylabel: y, m
path: the circle | 9.8*math.sin(t) | 9.8 + 9.8*math.cos(t) | 0 | 6.2832
path: diameter | 0*t | 19.6 - 19.6*t | 0 | 1
path: chord at 30° | 8.487*t | 19.6 - 14.70*t | 0 | 1
path: chord at 60° | 8.487*t | 19.6 - 4.90*t | 0 | 1
path: where the balls are at 1 s | 2.455*math.sin(t) | 17.145 + 2.455*math.cos(t) | 0 | 6.2832 | 4 3
point: the run at 1 s | 0 | 14.69
point: the run at 1 s | 2.12 | 15.92
point: the run at 1 s | 2.12 | 18.37
caption: The circle, its diameter and the two chords from the top. At every moment the three balls lie on a smaller circle through the top, ½gt² across, dashed here at 1 s; at 1.998 s that circle is the big one.
:::

### In the scene

Three balls start at rest at the top. Down the diameter has $(0, −9.82) m/s²$; the two chord balls have $g cos θ$ along their chords, $(4.25, −7.37)$ and $(4.25, −2.46) m/s²$. The big circle, centre $(0, 9.8) m$ and radius 9.8 m, is drawn by a point that goes once round it in 2 s from the top. Watches mark each ball where its chord meets the circle; the strobe marks every half second. The step is 1 ms.

### Look

At $t = 0 s$, the three balls are together at the top, at rest.

At $t = 1 s$, the diameter ball has fallen 4.9 m; the 30° ball is at $(2.12, 15.92) m$ and the 60° ball at $(2.12, 18.37) m$. In the calculator the three lie at every moment on one circle through the top, $½gt²$ across.

At $t = 1.998 s$, all three reach the big circle together: the diameter ball at the bottom, the 30° ball at $(8.49, 4.89) m$ and the 60° ball at $(8.49, 14.70) m$, moving at

$$ v = g cos θ t = 19.6, 17.0, 9.8 m/s   for θ = 0°, 30°, 60° $$

### What it shows

Galileo's theorem of chords: descent along every chord from the top of a vertical circle takes the same time. A longer chord is steeper, and its acceleration is larger in the same proportion. Each ball, from rest under a constant acceleration, moves in a straight line along that acceleration.

### Try

Add a ball on the 45° chord, a = polar(9.82 cos 45°, −45°), watched at y = 9.8 m: it reaches the circle's widest point, (9.8, 9.8) m, at the same 1.998 s. Make the circle four times as tall: every ball takes twice as long, 3.996 s.

### Where the model stops

The balls slide on the chords with no friction and no rolling (A0.14); a rolling ball takes 5/7 of each acceleration and every time grows by √(7/5), equally on every chord.

### Sources

Galileo, *Two New Sciences*, Third Day, "Naturally Accelerated Motion": the single assumption, equal speeds down planes of equal height (Crew and de Salvio, p. 169), and Theorem VI, Proposition VI, equal times along chords from the top of a vertical circle (pp. 188–189); MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (motion in two dimensions with constant acceleration).
