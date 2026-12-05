### The question

A 1 kg box on frictionless ice is pulled by two ropes at once, 3 N east and 4 N north. Which way does it go, and how quickly does it speed up? Nearby a 1 kg ring is pulled by the same two ropes and a third, of 5 N, pulling back toward the southwest along (−3, −4).

### The calculator's answer

Forces add as vectors:

$$
\vec F = (3, 0) N + (0, 4) N = (3, 4) N, \qquad |\vec F| = \sqrt{3² + 4²} N = 5 N
$$

along the diagonal of the rectangle the two ropes make, 53.13° north of east. So $\vec a = \vec F / m = (3, 4) m/s²$, of size $5 m/s²$. From rest, $\vec v = \vec a t$ and $\vec x = ½ \vec a t²$: at 2 s the box moves at (6, 8) m/s, 10 m/s, and is at (6, 8) m, 10 m from where it started. On the ring the three forces sum to $(3, 0) + (0, 4) + (−3, −4) = (0, 0)$ N: it stays where it is.

::: figure run
quantity: position
mark: 2 | t = 2 s: box at (6, 8) m
caption: The box's position against time, read from the run: each axis a parabola $½ a_i t²$, with $a_x = 3 m/s²$ and $a_y = 4 m/s²$. The ring, at rest, stays at $x = 6 m$, $y = 0$.
:::

### In the scene

A flat scene seen from above, x east and y north, stepped every 1 ms by Störmer–Verlet on the action, with no field. The Box has a mass of 1 kg. It starts at rest at (0, 0) m, with forces "east" (3, 0) N and "north" (0, 4) N. The Ring, 1 kg, at rest at (6, 0) m, with "east", "north" and "back" (−3, −4) N. Two watches ask when the box reaches x = 6 m and when it reaches y = 8 m; the scene stops at the second.

### Look

At t = 0 s, the box's net force reads (3, 4) N and its acceleration (3, 4) m/s²; the ring's net force reads (0, 0) N exactly.

At t = 1 s, the box is at (1.5, 2) m, the calculator's, each axis within $3 × 10^{-13} m$. The box moves at (3, 4) m/s, a speed of 5 m/s. Each axis takes its own share of the force, $x_i = ½ a_i t²$, with no lag of the step.

At t = 2 s, both of the box's watches answer in the step ending at 2.001 s, two events. The window of each runs from 1.999 s to 2.001 s and holds the calculator's 2 s, so both events are validated. Over it the box is between 5.9940 and 6.0120 m east and between 7.9920 and 8.0160 m north, which holds (6, 8) m. It passes 8 m due north of the ring, which is at (6, 0) m, where it was at every step, exactly. The scene stops.

### What it shows

Forces are vectors and add as vectors (A2.4): two pulls at right angles act as one pull along the diagonal, Newton's parallelogram of forces. The box moves along that diagonal, each axis taking its own share of the force. Forces that close a triangle when laid head to tail sum to zero, and a body under them is in equilibrium: the first law again.

### Try

Take the ring's back rope away: the ring then moves exactly as the box does, and at 2 s it is 6 m east and 8 m north of where it started, at (12, 8) m.

### Sources

Newton, *Principia* (1687), Axioms, or Laws of Motion, Corollary I ("A body by two forces conjoined will describe the diagonal of a parallelogram, in the same time that it would describe the sides, by those forces apart", Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma as a vector relationship; for a body at rest the forces along x and along y each sum to zero).
