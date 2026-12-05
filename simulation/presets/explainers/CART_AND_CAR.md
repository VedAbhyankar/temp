### The question

The same push, 200 N held for 2 s, is given to a 20 kg shopping cart and to a 1000 kg car, both at rest, with nothing else pushing or holding them. How fast is each going when the push stops, and where is each a second later? This is the scenario Tier 1 could not even state (`tests/test_tier1_pushed_cart.py`): kinematics has no word for a push or for heaviness.

### The calculator's answer

Newton's second law gives each its acceleration, $a = F/m$: the cart's is $200/20 = 10 m/s²$, the car's $200/1000 = 0.2 m/s²$. The velocity grows as $v = at$ and the position as $x = ½at²$:

$$
\begin{aligned}
\text{cart: } & v = 10 m/s² × 1 s = 10 m/s, \quad x = ½ × 10 m/s² × (1 s)² = 5 m\\
\text{car: } & v = 0.2 m/s² × 1 s = 0.2 m/s, \quad x = ½ × 0.2 m/s² × (1 s)² = 0.1 m
\end{aligned}
$$

At 2 s, when the push stops, the cart moves at 20 m/s, 20 m on, and the car at 0.4 m/s, 0.4 m on. With no force after that, each keeps its velocity: $x = x_2 + v_2 (t - 2 s)$, so at 3 s the cart is at 40 m and the car at 0.8 m.

::: figure run
quantity: velocity
mark: 2 | t = 2 s: 20 m/s
caption: The cart's velocity against time, read from the run: a line of slope $a = 10 m/s²$ until the push ends at 2 s, then flat at 20 m/s.
:::

### In the scene

A flat scene seen from above, x along the road and y across it, stepped every 0.5 ms by Störmer–Verlet on the action, which is exact for a force constant over the step. No field is set: on level ground the weights are held by the ground, and neither appears in a scene seen from above. The Cart, 20 kg, starts at (0, 0) m and the Car, 1000 kg, at (0, 4) m, both at rest. Each has a named force, "push", of (200, 0) N from the start, scheduled to end at 2 s. Two watches ask when the cart reaches v_x = 10 m/s and when the car reaches v_x = 0.2 m/s. The scene stops at t = 3 s.

### Look

At t = 0 s, before any step the readings show each body's net force, (200, 0) N, and the acceleration it gives: (10, 0) m/s² for the cart, (0.2, 0) m/s² for the car. Neither acceleration was typed in: it is read from the forces and the mass, and it cannot be set (A2.8).

At t = 0.5 s, the cart is at 1.25 m and the car at 0.025 m, the calculator's $½at²$ for each, moving at 5 m/s and 0.1 m/s. The ranges are rounding only, below $10^{-12} m$: Störmer–Verlet carries a constant force exactly, so no lag of the step shows in the position.

At t = 1 s, the cart's 10 m/s and the car's 0.2 m/s are each noticed in the step ending at 1 s, two events. Each window runs from 0.9995 s to 1.0005 s and holds the calculator's 1 s, so each event is validated: its window holds the calculator's moment for it. At 1 s the cart is at 5 m and the car at 0.1 m, the calculator's.

At t = 2 s, the push ends, by the schedule, for both at once. The cart is at 20 m with 20 m/s, the car at 0.4 m with 0.4 m/s. The net force on each is now zero, and so is each acceleration.

At t = 3 s, the cart is at 40 m against the calculator's 40 m, still at 20 m/s; the car at 0.8 m against 0.8 m, still at 0.4 m/s. The scene stops.

### What it shows

The cause of an acceleration, and what resists it. One push gives the cart fifty times the car's acceleration because the car has fifty times the mass: a = F/m. Mass is inertia, the body's resistance to a change of velocity. Mass times acceleration is the push on each, 20 × 10 = 1000 × 0.2 = 200 N. When the push stops, nothing changes the velocity any more (the first law).

### Try

Push the car with 10 000 N, fifty times the force for fifty times the mass: it keeps pace with the cart, 20 m/s and 40 m along at 3 s, and its 0.2 m/s is reached at 0.02 s.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws" (the same pull of a stretched spring on a ten times larger mass gives a ten times lower acceleration); Newton, *Principia* (1687), Axioms, or Laws of Motion, Law II, in Motte's translation (1729).
