### The question

A 1 kg block at rest on a frictionless surface is pushed with a steady 5 N. How fast is it going after 2 s, and how far has it gone? Beside it, a second 1 kg block is pushed twice as hard.

### The calculator's answer

Here $a = F/m = 5 N / 1 kg = 5 m/s²$, so $v = at$ and $x = ½at²$:

$$
\begin{aligned}
v &= 5 m/s² × 2 s = 10 m/s\\
x &= ½ × 5 m/s² × (2 s)² = 10 m
\end{aligned}
$$

at $t = 2 s$. Twice the force on the same mass gives twice the acceleration, $10 m/s²$: the second block reaches 10 m/s at $t = 1 s$, 5 m on, and moves at 20 m/s, 20 m on, at 2 s.

::: figure run
quantity: velocity
mark: 1 | t = 1 s: 10 m/s
mark: 2 | t = 2 s: 20 m/s
caption: Each block's velocity against time, read from the run: lines of slope $a = 5 m/s²$ and $10 m/s²$.
:::

### In the scene

A flat scene seen from above, stepped every 1 ms by Störmer–Verlet on the action, with no field. The Block, 1 kg, starts at (0, 0) m with a force "push" of (5, 0) N, and the Block pushed twice as hard, 1 kg, at (0, 2) m with a "push" of (10, 0) N. Each is a body with a mass: its acceleration is the net force over its mass. Both start at rest, and the pushes last through the whole run. Two watches ask when each reaches v_x = 10 m/s. The scene stops at t = 2 s.

### Look

At t = 0.001 s, after one step the velocities are 0.005 and 0.01 m/s, $a dt$ exactly. The positions are 2.5 × 10⁻⁶ m and 5 × 10⁻⁶ m, $½ a dt²$, the calculator's: the action's step moves each block through the step at the mean of the velocities at its two ends, where forward Euler moved it at the velocity the step began with. The ranges are rounding, below $10^{-20} m$.

At t = 1 s, the second block's 10 m/s is noticed in the step ending at 1 s, an event. Its window runs from 0.999 s to 1.001 s and holds the calculator's 1 s, so the event is validated: its window holds the calculator's moment for it. The first block is at 2.5 m, the calculator's, moving at 5 m/s.

At t = 2 s, the first block's 10 m/s is noticed in the step ending at 2 s. The window, 1.999 s to 2.001 s, holds 2 s: validated. Now the block is at 10 m and the second at 20 m, the calculator's, moving at 20 m/s. The scene stops.

### What it shows

Newton's second law at its plainest, the spec's first Tier 2 scenario. A steady force gives a steady acceleration, so the velocity grows in proportion to the time and the distance as its square, Tier 0's motion, now with a cause. At one mass the acceleration is in proportion to the force: double the push, double the acceleration.

### Try

Make the second block 2 kg: twice the force on twice the mass gives 5 m/s² again, and it reaches 10 m/s at 2 s alongside the first, at 10 m.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (F = ma; the unit of force, kilograms times metres per second squared); Newton, *Principia* (1687), Law II; Shiffman, *The Nature of Code*, Chapter 2, "Forces" ("Factoring In Mass").
