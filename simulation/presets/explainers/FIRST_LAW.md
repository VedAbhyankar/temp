### The question

A 0.17 kg puck slides over frictionless ice at 3 m/s with nothing pushing it. Beside it a 20 kg sled moves at 2 m/s, pulled forward by one rope with 40 N and held back by another with 40 N. What does each do? At 5 s the rope behind lets go.

### The calculator's answer

On the puck there is no force; on the sled the forces sum to $40 N − 40 N = 0$. No net force, no acceleration: the puck keeps 3 m/s and the sled 2 m/s, exactly. At 5 s the puck is at 15 m and the sled at 10 m. Then the sled has 40 N on it alone, $a = 40 N / 20 kg = 2 m/s²$:

$$
\begin{aligned}
v &= 2 m/s + a (t − 5 s) = 4 m/s \;\text{at}\; t = 6 s\\
x &= 10 m + 2 m/s × 1 s + ½ × 2 m/s² × (1 s)² = 13 m
\end{aligned}
$$

At 8 s it moves at 8 m/s, 25 m along, while the puck is at 24 m, still at 3 m/s.

::: figure run
quantity: velocity
mark: 6 | t = 6 s: 4 m/s
mark: 8 | t = 8 s: 8 m/s
caption: The puck's and the sled's velocities against time, read from the run: the puck's flat at 3 m/s, the sled's flat at 2 m/s until the rope behind lets go at 5 s, then a line of slope $2 m/s²$.
:::

### In the scene

A flat scene seen from above, stepped every 1 ms by Störmer–Verlet on the action, with no field. The Puck, 0.17 kg, at (0, 0) m moving at (3, 0) m/s, with no forces. The Sled, 20 kg, at (0, 2) m moving at (2, 0) m/s, with two named forces, "rope ahead" (40, 0) N and "rope behind" (−40, 0) N; the rope behind is scheduled to end at 5 s. Both are bodies with a mass: the acceleration is the net force over the mass. A watch asks when the sled reaches v_x = 4 m/s. The scene stops at t = 8 s.

### Look

At t = 0 s, the sled's net force reads (0, 0) N, and its acceleration (0, 0): two forces that cancel are, to the sled, no force at all.

At t = 2.5 s, the puck is at 7.5 m and the sled at 5 m. Their velocities are 3 and 2 m/s exactly, each with a range of zero: with no acceleration the step adds nothing to a velocity, whose range is zero, and the positions carry rounding alone, under $10^{-11} m$.

At t = 5 s, the rope behind lets go. The sled is at 10 m, the calculator's 10 m to within $2 × 10^{-12} m$, and its net force is now (40, 0) N, its acceleration (2, 0) m/s².

At t = 6 s, the sled's 4 m/s is noticed in the step ending at 6.001 s, an event. Its window runs from 5.999 s to 6.001 s and holds the calculator's 6 s, so the event is validated: its window holds the calculator's moment for it. Over it the sled is between 12.996 and 13.004 m along, which holds 13 m.

At t = 8 s, the puck is at 24 m, still at exactly 3 m/s; the sled at 25 m, the calculator's, moving at 8 m/s. The scene stops.

### What it shows

Newton's first law: with no net force a body keeps its velocity, whether it is at rest or moving (A2.6). The puck with no force and the sled with two equal and opposite forces move alike, because only the sum of the forces acts. Mass plays no part while the sum is zero: the light puck and the heavy sled keep their velocities equally well. The law holds in a frame that is not itself accelerating, as this scene's is.

### Try

Schedule the rope ahead to end at 5 s too: the sled coasts on at 2 m/s, 16 m along at 8 s, and its 4 m/s watch is never answered.

### Sources

Newton, *Principia* (1687), Law I ("Every body perseveres in its state of rest, or of uniform motion in a right line, unless it is compelled to change that state by forces impress'd thereon", Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the first law, valid only in a frame that is not accelerating).
