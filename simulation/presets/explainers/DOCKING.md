### The question

A 1000 kg spacecraft, at rest far from anything, fires its 500 N thruster for 10 s, coasts for 20 s, then turns the thruster round and fires it for 10 s more. How fast does it go, and where does it come to rest?

### The calculator's answer

Here $a = 500 N / 1000 kg = 0.5 m/s²$, so after 10 s:

$$
\begin{aligned}
v &= a t = 0.5 m/s² × 10 s = 5 m/s\\
x &= ½ a t² = ½ × 0.5 m/s² × (10 s)² = 25 m
\end{aligned}
$$

Coasting with no force, it keeps 5 m/s and passes 100 m at $t = 25 s$, reaching 125 m at 30 s. The reversed thruster gives $−0.5 m/s²$, which takes the 5 m/s away in 10 s, in another 25 m: the craft comes to rest 150 m on at $t = 40 s$.

::: figure run
quantity: velocity
mark: 10 | t = 10 s: 5 m/s
mark: 40 | t = 40 s: 0 m/s
caption: The craft's velocity against time, read from the run: up the slope $a = 0.5 m/s²$ to 5 m/s, flat while it coasts, and down the reversed slope to rest.
::: It moves at 2.5 m/s twice: at 5 s speeding up and at 35 s slowing down.

### In the scene

A flat scene seen from above, stepped every 2 ms by Störmer–Verlet on the action, with no field. The Spacecraft, 1000 kg, a body with a mass (its acceleration is the net force over its mass), starts at rest at (0, 0) m, with a force "thruster" of (500, 0) N. Three changes of that one force are scheduled: it ends at 10 s, becomes (−500, 0) N at 30 s, and ends again at 40 s. Two watches ask when the craft reaches x = 100 m and v_x = 2.5 m/s. The scene stops at t = 40 s.

### Look

At t = 0 s, the acceleration reads (0.5, 0) m/s².

At t = 5 s, the first 2.5 m/s is noticed, an event. Its window runs from 4.998 s to 5.002 s and holds the calculator's 5 s, so the event is validated: its window holds the calculator's moment for it. Over it the craft is between 6.245 and 6.255 m along, which holds 6.25 m.

At t = 10 s, the thruster stops. The craft is at 25 m, the calculator's, moving at 5 m/s.

At t = 25 s, the 100 m is noticed. The window, 24.998 s to 25.002 s, holds 25 s: validated. The craft moves at 5 m/s all through it, with no force on it.

At t = 30 s, the thruster fires the other way, (−500, 0) N. The craft is at 125 m, the calculator's.

At t = 35 s, the second 2.5 m/s is noticed, in the step ending at 35 s. The window, 34.998 s to 35.002 s, holds 35 s: validated. Over it the craft is between 143.745 and 143.755 m along, which holds 143.75 m.

At t = 40 s, the thruster stops. The craft is at rest, 150 m on, the calculator's, its ranges rounding only, below $10^{-9} m$. The action's step is exact for a force constant over each step, so the two burns leave no lag to cancel. The scene stops.

### What it shows

A force that changes: one named force set, ended, set the other way and ended again, each change a scheduled change (A2.12) and each a new stretch for the calculator (A2.13). Speeding up and slowing down are the same law with the force reversed, and in between, with no force, the craft coasts at constant velocity: the first law, far from any field. To stop, a body needs a force as much as to start.

### Try

Coast twice as long: schedule the reversed burn from 50 s to 60 s and stop the scene at 60 s. The craft comes to rest 250 m on at 60 s, passing 2.5 m/s the second time at 55 s.

### Sources

Newton, *Principia* (1687), Law I and Law II (Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
