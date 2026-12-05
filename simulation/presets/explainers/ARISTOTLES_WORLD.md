### The question

In our universe a net force gives a mass an acceleration, F / m (A2.3). Aristotle held that a force gives a body a speed: the heavier a body, the faster it falls, and the thicker the medium, the slower (Physics IV.8, De Caelo I.6). In modern form, v = F / R, R the medium's resistance. This universe bends A2.3 to Aristotle's law with R = 10 kg/s. Two stones, of 1 kg and 2 kg, are thrown alike from 10 m above the Earth's surface, at 10 m/s across and 10 m/s up. What do they do?

### The calculator's answer

The calculator's closed form is $F = m a$, which this universe no longer keeps, so it follows neither stone; the answer is worked by hand. Each stone's net force is its weight, $m g$, toward the Earth's centre, $g = GM/r² = 9.8202 m/s²$ at 10 m up in the planet model. Under $v = F/R$ the velocity is that force over $R$ at every moment, whatever the hand gave:

$$
\begin{aligned}
v_1 &= \frac{m g}{R} = \frac{1 kg × 9.8202 m/s²}{10 kg/s} = 0.98202 m/s\\
v_2 &= \frac{2 kg × 9.8202 m/s²}{10 kg/s} = 1.96404 m/s
\end{aligned}
$$

down, for the 1 kg and the 2 kg stone.

The throw is gone at the first instant. Each stone falls straight down at its own constant speed, the heavier twice as fast, and covers equal distances in equal times: $y = 10 m − v t$. The weight changes by 3 parts in $10^7$ per metre of height, and the line to the Earth's centre leans $1 m / 6371 km$ from the vertical at $x = 1 m$, so the heavy stone drifts 0.3 μm toward $x = 0$ as it falls.

| t | light stone's height | heavy stone's height |
|---|---|---|
| 1 s | 9.01798 m | 8.03596 m |
| 2 s | 8.03596 m | 6.07192 m |
| 4 s | 6.07192 m | 2.14384 m |

In our universe both stones fly the same parabola, $y = 10 m + v_y t − ½ g t²$: up to 15.092 m, down past the start, and to the ground 27.715 m away after 2.7715 s, whatever their mass.

::: figure run
quantity: position
mark: 4 | t = 4 s: heavy stone 2.14384 m
caption: Each stone's height against time, read from the run: two straight lines, slopes $−0.98202 m/s$ and $−1.96404 m/s$, since $v = F/R$ holds each speed constant.
:::

### In the scene

Two bodies with a mass on the Earth's real pull, in a plane, stepped every 10 ms. The scene bends A2.3 to a medium of 10 kg/s before the run. The law $x' = F(x)/R$ has a first-order step, forward Euler (the action's Störmer–Verlet needs a second-order law, which this bend removes): each step moves a body by $F dt/R$, and widens its place by what the weight's change across the step leaves out (A5.28). It stops at 4 s.

### Look

At t = 0. The Universe panel shows A2.3 in purple: a net force gives a body the velocity F / R. The Laws table no longer promises energy, momentum or angular momentum, each naming A2.3. Both stones start at 10 m/s across and 10 m/s up.

At t = 1 s. The light stone is at (0, 9.01798 ± 2.8 × 10⁻⁸) m, moving at 0.98202 m/s down; the heavy stone at (1, 8.03596) m, at 1.96404 m/s down. Neither has moved across, and neither rose: the throw is gone.

At t = 2 s and 4 s. The light stone has fallen 1.96404 m, then 3.92808 m: equal distances in equal times. The heavy stone is at 2.14384 m by 4 s, its drop twice the light stone's. The system's momentum reads −4.91011 kg m/s along y, where it began at (30, 30) kg m/s.

### Set beside the measurement

Galileo let a ball roll down a gently tilted plane, its weight diluted to a constant push along the plane, and on folio 107v (about 1604) wrote the distances it covered in eight equal times: 32, 130, 298, 526, 824, 1192, 1620 and 2104 punti. Fitted as d = c t^b, the power is b = 2.01414 ± 0.00365, its σ estimated from the table's scatter about a power law. Aristotle's law gives every constant force a constant speed, so d grows as t, b = 1; the run reads b = 1 from the heavy stone's drop at 2 s and 4 s. The evidence rows set it beside the folio:

- Aristotle's v = F / R: the run's b = 1 lies 278 σ from the folio, a disagreement.
- Newton's F = m a: b = 2 lies 3.9 σ from it, in tension, a gap of 0.014 in the power that the folio's figures, read to a punto, its first distance read 32 or 33, and the ball's start may account for.

### What it shows

Aristotle's law describes a cart dragged through mud or a stone sinking in honey, where the medium's drag stands against the force and the speed settles at once. It fails wherever the medium is thin: a thrown stone keeps flying, which Aristotle had to explain by the air closing behind it and pushing, and which the medieval impetus of Philoponus and Buridan explained as a store of motion the throw puts into the stone. Galileo's planes slowed the fall until it could be timed, and the distances grow as the square of the time: the force changes the speed. A body keeps its velocity unless a force changes it, the first law, and F = m a, the second, are what a constant force pushing a ball down a plane shows.

### Try

Bend A2.3 to 1000 kg/s, a thick medium: the stones creep down at 9.8 mm/s and 19.6 mm/s. Bend it back to 0: both fly the same parabola.

### Sources

Aristotle, Physics IV.8 (215a-216a) and De Caelo I.6; Galileo Galilei, Ms. Gal. 72, folio 107v (Biblioteca Nazionale Centrale, Florence); Galileo, Two New Sciences (1638), Third Day; MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's laws); docs/notes/UNIVERSES.md for the bend.
