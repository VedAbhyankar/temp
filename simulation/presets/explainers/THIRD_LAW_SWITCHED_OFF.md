### The question

Two pucks float in deep space, a 2 kg puck and a 1 kg puck 1 m from it, with a compressed spring between them. Released, the spring pushes them apart with 6 N for 1 s. Newton's third law says the spring pushes on both, equally and oppositely. What if it did not, and the push acted on the light puck alone? Could a pair of bodies then drive itself through space?

### The calculator's answer

With the third law, the light puck gets +6 N and the heavy one −6 N for 1 s: accelerations of +6 and −3 m/s², velocities after the push of +6 and −3 m/s. Their momenta, $1 kg × 6 m/s = +6$ and $2 kg × (−3 m/s) = −6 kg m/s$, sum to zero, as they did at rest, and their centre of mass stays at

$$
X = \frac{2 × 0 + 1 × 1}{3} m = \frac13 m
$$

all the way. With the push on the light puck alone, it reaches 6 m/s as before, the heavy puck stays at rest, and the pair's momentum grows to 6 kg m/s in 1 s with nothing pushed the other way. Its centre of mass accelerates at $6 N / 3 kg = 2 m/s²$ for the second the push lasts and then moves on at 2 m/s:

$$
X(3 s) = \frac13 m + \tfrac12 × 2 m/s² × (1 s)² + 2 m/s × 2 s = 5\tfrac13 m
$$

The pair has propelled itself.

::: figure run
quantity: position
mark: 3 | t = 3 s: light puck 16 m
caption: The pucks' positions against time, read from the run: in the honest pair the two curves part about a centre of mass that stays at $\tfrac13 m$; in the one-sided pair the heavy puck stays at rest and the light puck's line carries the centre away at 2 m/s.
:::

### In the scene

A flat scene with no field, stepped every 0.01 s by Störmer–Verlet on the action. The honest pair, a 2 kg and a 1 kg puck at (0, 2) and (1, 2) m, carries a pair of forces named *spring*: (6, 0) N on the light puck and (−6, 0) N on the heavy one, set together and scheduled to end together at 1 s (A2.15). The one-sided pair, the same pucks at (0, −2) and (1, −2) m, carries a force *spring* of (6, 0) N on the light puck alone, scheduled to end at 1 s. The scene stops at 3 s.

### Look

At t = 0.01 s, after the first step the system's momentum reads (0.06, 0) kg m/s, all of it the one-sided pair's. The Environment panel's Laws table reads momentum *changes, as the environment allows*, from 0.01 s, because named forces act besides the fields: the scene promises no conservation law while forces are given from outside, and the run shows the law failing at its first step.

At t = 1 s, the pushes end. The honest light puck is at (4, 2) m moving at 6 m/s, the honest heavy one at (−1.5, 2) m moving at −3 m/s, the calculator's 4 and −1.5 m, each within $5 × 10^{-14} m$. The one-sided light puck is at (4, −2) m at 6 m/s; its partner has not moved. The system's momentum is (6, 0) kg m/s, its kinetic energy 45 J: 27 J in the honest pair, 18 J in the other.

At t = 3 s, the honest pucks are at −7.5 m and 16 m: their centre of mass, $(2 × (−7.5) + 1 × 16)/3$, is $\tfrac13 m$, where it began. The one-sided pair's centre is at $(2 × 0 + 16)/3 = 5\tfrac13 m$, the calculator's, to rounding (16/3 m ± 1 × 10⁻¹³ m), and moving at 2 m/s.

### What it shows

Newton's third law is what forbids a self-propelled pair. A force between two bodies changes their momenta by equal and opposite amounts in every instant, so their total, and the motion of their centre of mass, cannot change from inside; a pair can only rearrange itself about a centre that stays put. Switch the law off and a closed box with a spring inside could push itself to any speed: the cartoon of a cart pulled along by a magnet held out on a stick in front of it. In this engine the third law is not registered as a law of its own. It is made by construction: `set_force_pair` builds the force on one body and exactly its negative on the other (A2.15), Tier 4's collisions give the two bodies equal and opposite impulses, and Tier 5's gravitation pulls each pair with equal and opposite forces. The momentum check catches a breach: the scene reads the system's momentum after every step against its value when the stretch began (A5.16), and the Laws table marks the first step it differs, here 0.01 s. While named forces act, the environment promises no conservation law, so the table shows the breach as a change the environment allows; under fields alone, which promise momentum, the same breach would read BROKEN, in red.

### Try

Remove the two one-sided pucks (the Objects panel's Remove) and run: the Laws table reads momentum kept and angular momentum *kept*, and only energy *changes*, by the 27 J the spring gives the honest pair. End the light puck's one-sided push at 0.5 s in place of 1 s: the pair's momentum stops at (3, 0) kg m/s, the light puck coasts at 3 m/s, and the pair's centre of mass at 1 m/s.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's third law: contact forces as pairs, the recoil of a gun); Newton, *Principia* (1687), Law III, and Corollary IV (the common centre of gravity of bodies acting on one another does not change its state of motion).
