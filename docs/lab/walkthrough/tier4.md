# Tier 4 in the sandbox: momentum, impulse and collisions

Tier 2 ended with two billiard balls that rolled into each other and passed straight through: nothing in the engine knew that two bodies cannot share a place (`tests/test_tier2_billiards.py`). Tier 3 measured the work and the energy of Tier 2's scenes and left contact as it found it; its own limit, forward Euler's drift of energy, is answered at Tier 5. Tier 4 answers Tier 2's limit. It gives a body with a mass a radius, lets the scene collide two bodies that touch while closing, and reads the quantity the collision keeps, momentum. This walkthrough takes the eighteen Tier 4 presets in order, from a head-on collision of equal balls to two balls colliding in mid-air in Earth's field, and ends by building a collision by hand. At each moment that matters it sets the number the sandbox prints beside the number worked from the formula. The physics is argued in `docs/notes/tier_notes/tier4.md`; each preset's explainer gives its own moments in more detail.

## Terms

These are the walkthroughs' fixed terms, defined in `docs/lab/walkthrough/tier0.md` and used here as there: *the simulation*, *the calculator* (the closed-form answer each body is checked against every step), *a range* (value ± radius), *agrees* (two ranges overlap), a step and *dt*, *the declared error*, *a watch*, an event and *its window*, validated. Tier 4 adds three. *Momentum* is a body's mass times its velocity, p = m v, a vector in kg m/s. *An impulse* is a force times the time it acts, J = F Δt, in N s, which is the same unit. *The system* is every body with a mass in the scene, taken together.

## Reading the numbers

Text in `code` is copied from the sandbox as it prints it, read from a run of the preset at the moment named; numbers outside code are worked by hand. The Collisions tab gives each velocity to 5 significant digits and each momentum and energy to 7, each with its range.

## The path

1. A collision, and what the sandbox shows of it: [The stop shot](preset:STOP_SHOT)
2. The same balls with collisions off: [Balls that pass through](preset:PASSING_THROUGH)
3. Equal masses, both moving: [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE)
4. Unequal masses, head on: [A bowling ball and a pin](preset:BOWLING), [A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL)
5. Bodies that stick: [Gliders that stick](preset:GLIDERS_STICK), [A rear-end collision](preset:REAR_END), [A head-on tackle](preset:TACKLE)
6. Momentum as a vector: [A crash at a crossroads](preset:CROSSROADS)
7. Off centre: [A cut shot](preset:CUT_SHOT), [Glancing pucks of unequal mass](preset:GLANCING_PUCKS), [A collision in space](preset:COLLISION_IN_SPACE)
8. Collisions one after another: [Momentum handed down a row](preset:ROW_OF_BALLS), [Four pucks on an air table](preset:AIR_TABLE)
9. Impulse: [An impulse moves a sled](preset:SLED_PUSH), [A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS), [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART)
10. A collision in a field: [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER)
11. Thought experiments: the Earth recoils, a flat cradle, stacked balls, an astronaut, the Baron, Newton's pendulums
12. A collision built by hand
13. The limit: a ball that should spin

## 1. A collision, and what the sandbox shows of it: [The stop shot](preset:STOP_SHOT)

### Load it

In the Presets panel highlight Tier 4: The stop shot and press Load, or start the sandbox with `python3 -m viz --preset STOP_SHOT`. The title reads `Physics engine sandbox: Tier 4, momentum and collisions: The stop shot`.

### What is on screen

The plane, labelled `seen from above, x (m) and y (m): one scale on both axes`: a table seen from above has no ground to fall toward, and the view draws none. The Cue ball sits at the origin and the Object ball 0.5 m to the right; each is drawn as a faint disc at its true size, radius 0.0285 m, around the small disc that marks its centre. The scene toolbar shows *Collide elastically* and *Forward Euler*: how bodies collide and the integrator are the scene's, chosen before a run. The Readings' clock line ends `explicit euler    elastic collisions`, and beneath it the system's line reads:

`The system (2 bodies with a mass): momentum (0.34 ± 2.8e-17, 0) kg m/s, at the start (0.34 ± 2.8e-17, 0) kg m/s: kept. Mechanical energy 0.34 ± 2.8e-17 J, at the start 0.34 ± 2.8e-17 J: kept.`

By hand: the cue ball's momentum is 0.17 kg × 2 m/s = 0.34 kg m/s, and the object ball's is zero; the kinetic energy is ½ × 0.17 × 2² = 0.34 J. The last column of the Readings table, `momentum (p_x, p_y)`, gives each ball's: `(0.34 ± 2.8e-17, 0) kg m/s` and `(0, 0) kg m/s`. Select the cue ball (click it in the view) and the Inspector shows its Radius, `0.0285`, and its Momentum, `(0.34 ± 2.8e-17, 0) kg m/s  (m v)`.

### Step to the contact

The balls touch when their centres are 2 × 0.0285 = 0.057 m apart, after the cue ball has rolled 0.443 m, at 0.443/2 = 0.2215 s. Press Run to stop, or step to 0.2215 s.

At t = 0.2215 s, the Readings' tab bar now offers Collisions, with one row:

| t | bodies | kind | velocities before | velocities after | momentum kept | kinetic energy kept |
|---|---|---|---|---|---|---|
| `0.2215 ± 5.8e-17 s` | `Cue ball and Object ball` | `elastic` | `(2, 0) m/s; (0, 0) m/s` | `(|x| ≤ 4.5e-15, 0) m/s; (2 ± 4.4e-15, 0) m/s` | `yes` | `yes` |

The table also gives the pair's momentum, `(0.34 ± 2.8e-17, 0) kg m/s` before and `(0.34 ± 5.2e-16, 0) kg m/s` after, and its kinetic energy, `0.34 ± 2.8e-17 J` and `0.34 ± 5.2e-16 J`. By hand, the elastic collision of equal masses exchanges their velocities: the cue ball stops, 0 m/s, and the object ball leaves at 2 m/s. The cue ball's range, `± 1.5e-15`, is the rounding of the arithmetic, and holds zero. The scene found the collision at the end of the step in which the balls first touched: in 0.1 ms they closed by 0.2 mm, the whole of the error in the moment of contact.

At t = 0.4717 s, the object ball reaches x = 1 m. The Events row reads `Object ball reaches x = 1 m`, noticed `0.4717 ± 4.6e-17 s`, window `0.4715 to 0.4717 s`, calculator `0.4716 ± 4.8e-13 s`, `validated`. After the collision each ball's calculator began a new stretch from its new velocity, so the check every step continued: the object ball, at 0.5 m at 0.2216 s and moving at 2 m/s, reaches 1 m at 0.4716 s.

At t = 0.5 s, the scene stops: `Stopped at t = 0.5 s; the clock reads 0.5 ± 5.8e-17 s.` The cue ball sits at `(0.443 ± 2.5e-13, 0) m`, where it was struck, and the object ball is at `(1.057 ± 3.8e-13, 0) m`. The distance at 0.2215 s is 0.057 m to the last bits, its range only the rounding of the steps: the balls touch exactly, and the scene decides them as touching.

### What it shows

A collision moves momentum from one body to another and keeps the total; an elastic one keeps the kinetic energy too. For equal masses head on, the only motion that keeps both is the exchange.

## 2. The same balls with collisions off: [Balls that pass through](preset:PASSING_THROUGH)

Load it and run it to its stop. The toolbar reads *Bodies pass through*. The balls overlap in the view at 0.22 s and nothing happens: no Collisions tab appears, and the cue ball runs on. The watch on the centres meeting answers: `Cue ball meets Object ball along x`, noticed at 0.2501 s, its window holding the calculator's 0.25 s. At 0.5 s the cue ball is at 1 m, moving at 2 m/s, and the object ball is still at 0.5 m. A radius only draws a body's size; whether bodies collide is the scene's choice. Choose *Collide elastically* in the toolbar after Reset and run again: it is the stop shot.

## 3. Equal masses, both moving: [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE)

Two 1 kg gliders on an air track, radius 0.05 m, the left at 3 m/s and the right at −1 m/s, 0.5 m apart. They close at 4 m/s and touch when 0.1 m apart, at 0.4/4 = 0.1 s.

At t = 0.1001 s, the collision: `(3, 0) m/s; (-1, 0) m/s` before, `(-1 ± 2.1e-15, 0) m/s; (3 ± 2.1e-15, 0) m/s` after. The momentum is 1 × 3 + 1 × (−1) = 2 kg m/s, `(2, 0) kg m/s` before and `(2 ± 4.3e-15, 0) kg m/s` after; the kinetic energy ½ × 9 + ½ × 1 = 5 J, `5 J` and `5 ± 8.6e-15 J`. Neither glider was at rest, and still the velocities are exchanged.

At t = 0.4005 s, the left glider is back at x = 0: it was at 0.3 m when struck, and moving back at 1 m/s takes 0.3 s. The event is `validated` against the calculator's `0.4004 ± 8.9e-13 s`.

At the stop the system's line reads `momentum (2 ± 4.3e-15, 0) kg m/s, at the start (2, 0) kg m/s: kept. Mechanical energy 5 ± 8.6e-15 J, at the start 5 J: kept.`

## 4. Unequal masses, head on: [A bowling ball and a pin](preset:BOWLING), [A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL)

For an elastic collision with the second body at rest, the two velocities after are v₁' = (m₁ − m₂)/(m₁ + m₂) v₁ and v₂' = 2m₁/(m₁ + m₂) v₁.

### The bowling ball

6 kg at 5 m/s strikes a 1.5 kg pin at rest: v₁' = 4.5/7.5 × 5 = 3 m/s, v₂' = 12/7.5 × 5 = 8 m/s. The Collisions row at `0.166 ± 3.7e-17 s` reads `(3 ± 3.6e-15, 0) m/s; (8 ± 1.4e-14, 0) m/s` after, momentum `(30, 0) kg m/s` before and `(30 ± 1.3e-14, 0) kg m/s` after, kinetic energy `75 J` before and `75 ± 7.2e-14 J` after. The pin leaves faster than the ball ever went. In the Readings the momentum column shows how the 30 kg m/s is shared: `(18 ± 6.5e-15, 0) kg m/s` for the ball and `(12 ± 6.5e-15, 0) kg m/s` for the pin.

### The tennis ball

0.06 kg at 10 m/s strikes a 0.54 kg basketball at rest: v₁' = −0.48/0.6 × 10 = −8 m/s, v₂' = 0.12/0.6 × 10 = 2 m/s. The row at `0.0851 ± 1.1e-17 s` reads `(-8 ± 1.6e-14, 0) m/s; (2 ± 1.5e-15, 0) m/s`. The basketball carries `(1.08 ± 9.4e-16, 0) kg m/s` away, more than the tennis ball brought, 0.6 kg m/s, because the tennis ball's momentum changed sign: it now carries `(-0.48 ± 9.9e-16, 0) kg m/s`. The tennis ball is back at x = 0 at `0.1915 ± 1.9e-17 s`, its window holding the calculator's `0.191475 ± 6e-15 s`.

A heavy striker goes on and a light one comes back. Change a mass in the Inspector after Reset to see the rule turn over at equal masses.

## 5. Bodies that stick: [Gliders that stick](preset:GLIDERS_STICK), [A rear-end collision](preset:REAR_END), [A head-on tackle](preset:TACKLE)

The toolbar reads *Collide and stick* for these three. Stuck bodies share one velocity, which momentum alone fixes: v' = (m₁v₁ + m₂v₂)/(m₁ + m₂). The kinetic energy that disappears is ½ μ (v₁ − v₂)², with μ = m₁m₂/(m₁ + m₂).

The gliders, the spec's scenario: 2 kg at 3 m/s and 1 kg at rest. v' = 6/3 = 2 m/s; the energy lost is ½ × ⅔ × 9 = 3 J. The row at `0.2 ± 1.5e-17 s` reads `stick`, `(2 ± 2.8e-16, 0) m/s; (2 ± 2.8e-16, 0) m/s` after, momentum `(6, 0) kg m/s` and `(6 ± 8.3e-16, 0) kg m/s`, kinetic energy `9 J` and `6 ± 1.7e-15 J`, momentum kept `yes`, kinetic energy kept `no`. The system's line agrees: `Mechanical energy 6 ± 1.7e-15 J, at the start 9 J: CHANGED.` A sticking collision must lose energy, and Tier 3's check finds the loss.

### The rear-end collision

1500 kg at 20 m/s runs into 1000 kg at 10 m/s, each car drawn as a disc of radius 2.25 m. The gap of 34.5 m closes at 10 m/s until the centres are 4.5 m apart, at 3 s. v' = 40 000/2500 = 16 m/s. The row at `3 ± 3.9e-16 s` reads `(16 ± 1.9e-15, 0) m/s` for both, kinetic energy `350000 J` before and `320000 ± 7.4e-11 J` after: ½ × 600 × 10² = 30 kJ lost. The car behind passes 76 m at `4 ± 5.2e-16 s`, `validated`: from 60 m at 3 s, at 16 m/s.

### The tackle

100 kg at 3 m/s against 75 kg at −4 m/s: momentum 300 − 300 = 0. The row at `0.3001 ± 3.9e-17 s` reads `(0, 0) m/s; (0, 0) m/s` after and kinetic energy `1050 J` before, `0 J` after. Everything is lost because there is no momentum to keep any motion.

## 6. Momentum as a vector: [A crash at a crossroads](preset:CROSSROADS)

A 1000 kg car going east at 20 m/s and a 1500 kg van going north at 10 m/s. Their momenta are (20 000, 0) and (0, 15 000) kg m/s; stuck together they share (20 000, 15 000)/2500 = (8, 6) m/s, 10 m/s at 36.87° north of east.

At t = 1.799 s, the row: `(20, 0) m/s; (0, 10) m/s` before, `(8 ± 9.3e-16, 6 ± 6.9e-16) m/s; (8 ± 9.3e-16, 6 ± 6.9e-16) m/s` after, momentum `(20000, 15000) kg m/s` kept, kinetic energy `275000 J` before and `125000 ± 2.9e-11 J` after. By hand, both vehicles would reach the crossing at 2 s; they touch when 4.5 m apart, which the distance √500 × (2 − t) reaches at 1.7988 s.

At t = 3 s, the wreck has slid 1.2 s at (8, 6) m/s: the Readings give the car at `(5.588 ± 1.9e-12, 7.206 ± 2e-13) m` and the van at `(9.608 ± 1.9e-13, 5.196 ± 1e-12) m`, both at `10 ± 2.3e-15 m/s`.

Momentum is kept component by component: the east momentum was all the car's, the north all the van's, and the wreck carries both.

## 7. Off centre: [A cut shot](preset:CUT_SHOT), [Glancing pucks of unequal mass](preset:GLANCING_PUCKS), [A collision in space](preset:COLLISION_IN_SPACE)

Two points can push on each other only along the line through their centres, so an off-centre collision is a one-dimensional collision along that line, and the velocity across it is untouched.

The cut shot, the spec's scenario in a plane, stepped every 10 µs. At contact, at 0.05 s, the line of centres points along (0.8, 0.6). The object ball takes the cue ball's velocity along it, 2 × 0.8 = 1.6 m/s, so (1.28, 0.96) m/s; the cue ball keeps the rest, (0.72, −0.96) m/s. The row reads exactly that: `(0.72 ± 2.8e-13, -0.96 ± 2.9e-13) m/s; (1.28 ± 2.8e-13, 0.96 ± 2.9e-13) m/s`. Their dot product is 0.9216 − 0.9216 = 0: the balls leave at right angles, the classic result for equal masses. At 0.15 s the Readings give speeds `1.2 ± 8e-13 m/s` and `1.6 ± 8e-13 m/s`.

The glancing pucks, 0.3 kg striking 0.1 kg at 5 m/s. Along the line (0.8, 0.6) the heavy puck brings 4 m/s, and the light one leaves at 2m₁/(m₁ + m₂) × 4 = 6 m/s, (4.8, 3.6) m/s, while the heavy one keeps (3.4, −1.2) m/s. The row reads `(3.4007 ± 3.2e-13, -1.2002 ± 3.3e-13) m/s; (4.7978 ± 9.6e-13, 3.6006 ± 1e-12) m/s`: within 0.003 m/s of the first-touch answer, and the gap is the contact lag. The pucks were found touching one step late, 0.05 mm nearer than at first touch, which turned the line of centres by about 0.03°. Tier 4 resolves a collision where the step finds it (A4.9); finding the moment of first touch is Tier 7's. Momentum and energy are kept to their ranges either way.

The collision in space is the solid view's: turn it by dragging empty space. At 0.03 s the line of centres is (2/3, 1/3, 2/3); the floating ball leaves along it at 3 m/s, (2, 1, 2) m/s, and the thrown ball keeps (2.5, −1, −2) m/s. The two directions are at right angles in three axes as in two.

## 8. Collisions one after another: [Momentum handed down a row](preset:ROW_OF_BALLS), [Four pucks on an air table](preset:AIR_TABLE)

### The row

Five 0.1 kg balls, 0.1 m apart, the first moving at 1 m/s. Each gap closes in 0.075 s, so the four collisions come at 0.075, 0.15, 0.225 and 0.3 s. The Collisions tab fills row by row, at `0.075`, `0.15`, `0.225` and `0.3 s`, each handing on `(1, 0) m/s` and `(0.1, 0) kg m/s`; each touch is exact, found at its moment. The ranges of the velocities after each collision grow, `± 2.4e-15`, `± 4.9e-15`, `± 7.3e-15`, `± 1e-14 m/s`: each collision's rounding is counted and carried into the next. Ball 5 reaches 0.5 m at `0.4004 ± 4.2e-17 s`, `validated`.

### The air table

Four pucks of 0.2, 0.1, 0.1 and 0.3 kg collide four times in the first half second, at `0.1765`, `0.3218`, `0.3986` and `0.4846 s`. By hand, the total momentum at the start is 0.2 × (1, 0.5) + 0.1 × (−1, 0.5) + 0.1 × (1, 1) = (0.2, 0.25) kg m/s, and the kinetic energy 0.2875 J. At 2 s the system's line reads `momentum (0.2 ± 2.6e-11, 0.25 ± 2.9e-11) kg m/s, at the start (0.2 ± 2.8e-17, 0.25 ± 5.9e-17) kg m/s: kept. Mechanical energy 0.2875 ± 3e-11 J, at the start 0.2875 ± 5.8e-17 J: kept.` Which pucks met, and when, had no simple formula; what they kept does.

## 9. Impulse: [An impulse moves a sled](preset:SLED_PUSH), [A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS), [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART)

### The sled

200 N on 20 kg for 2 s is an impulse of 400 N s. Step through it and read the system's line: at 1 s `momentum (200 ± 3.5e-12, 0) kg m/s, at the start (0, 0) kg m/s: CHANGED`; at 2 s `(400 ± 1.9e-11, 0) kg m/s`. The momentum grows by 200 kg m/s each second, the force, and stops growing when the push ends. The line says *changed*, as it must: the push comes from outside the system. The watch on v_x = 10 m/s answers at `1.001 ± 2e-16 s`, its window `0.999 to 1.001 s` holding the calculator's `1 ± 1.2e-16 s`.

### The puck

340 N sideways for 5 ms, from 0.1 s to 0.105 s, on a 0.17 kg puck moving at 10 m/s: 1.7 N s sideways, so 10 m/s sideways. The momentum column goes from `(1.7, 0)` to `(1.7, 1.7)` kg m/s during the strike, and the forward part never changes. Show the force arrows (View > Force arrows) and step through 0.1 s: the "stick" arrow stands across the path for fifty steps of 0.1 ms each.

### The gliders pushed apart

1 kg and 2 kg at rest, touching, are pushed apart by a pair of 60 N forces for 0.1 s: ±6 N s, so −6 m/s and 3 m/s. They touch but are parting, so the scene does not collide them. Both watches answer at `0.0501 ± 6.6e-18 s`. At the stop: `momentum (0 ± 3e-13, 0) kg m/s, at the start (0, 0) kg m/s: kept. Mechanical energy 27 ± 1.4e-12 J, at the start 0 J: CHANGED.` An internal push keeps the system's momentum and gives it energy: ½ × 1 × 36 + ½ × 2 × 9 = 27 J.

## 10. A collision in a field: [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER)

A 0.6 kg basketball and a 0.2 kg softball, thrown at each other from 10 m apart at (±5, 5) m/s, on the Earth. They rise and fall alike, so they meet head on along x, at 0.9832 s. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0358 m/s² to a body's acceleration, 0.36% of its pull, at 12.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

At t = 0.9832 s, the row: `(5 ± 7.6e-10, -4.6552 ± 1.9e-7) m/s; (-5 ± 7.6e-10, -4.6552 ± 1.9e-7) m/s` before and `(0 ± 0.00017, -4.6552 ± 0.029) m/s; (10 ± 0.0005, -4.6552 ± 0.086) m/s` after. By hand, along x: v₁' = ((0.6 − 0.2) × 5 + 2 × 0.2 × (−5))/0.8 = 0 and v₂' = ((0.2 − 0.6)(−5) + 2 × 0.6 × 5)/0.8 = 10 m/s; up, 5 − 9.82022 × 0.9832 = −4.6552 m/s. The basketball stops dead sideways and drops; the softball flies back at 10 m/s. The ranges after are wider than on the air table: under the pull each ball's position carries Euler's declared error, about 0.5 mm here, and that uncertainty in where the centres are leaves the line of centres uncertain by a few thousandths of a radian.

At t = 1.3257 s, both land together: `Stopped when Basketball reaches y = 0 m; the clock reads 1.3257 ± 1.3e-16 s.` The system's line reads `momentum (2.000001 ± 0.0002, -6.414928 ± 0.034) kg m/s, at the start (2 ± 5.1e-16, 4 ± 5.1e-16) kg m/s: CHANGED. Mechanical energy 35.7174817 ± 0.52 J, at the start 35.7123679 ± 1e-7 J: kept.` By hand, the pull's impulse on the pair is 0.8 × 9.82022 × 1.32559 = 10.414 N s downward, and 4 − 10.414 = −6.414 kg m/s; the x momentum, 2 kg m/s, is touched only by the pull's lean toward the Earth's centre, a part in a million. The collision kept momentum; the pull, from outside, changed it. The energy, kinetic plus the Earth's potential, is kept: an elastic collision in a field.

## 11. Thought experiments: [The Earth rises to meet a falling ball](preset:THE_EARTH_RECOILS), [Two balls in, two balls out](preset:CRADLE_TWO_IN_TWO_OUT), [A ping-pong ball on a basketball](preset:STACKED_BALL_DROP), [An astronaut throws her wrench](preset:ASTRONAUT_THROWS_A_WRENCH), [Baron Munchhausen heaves his horse up](preset:MUNCHHAUSEN), [Newton's pendulum collisions](preset:NEWTONS_PENDULUM_COLLISIONS)

These six presets test the law, bend the world around it, and set it against Newton's own measurement. Each explainer gives the full account; here is what to watch for.

### [The Earth rises to meet a falling ball](preset:THE_EARTH_RECOILS)

Load it and press Play; the run is slow, since the Earth is a body of the scene and every step works its pull on the ball and the ball's on it. The Laws table reads momentum kept throughout. At the stop, 1.428 s, select the Ball: its velocity reads −14.0233 ± 0.00095 m/s along y. Select the Earth: 2.3481 × 10⁻²⁴ m/s upward. By hand 5.9722 × 10²⁴ × 2.3481 × 10⁻²⁴ = 14.0233 kg m/s, and the system's momentum, beneath the clock, holds zero. Now press Reset, delete the Earth, and in the Environment panel put the scene on the Earth (`set_planet("earth")`). Play again: the ball lands as before, and the Laws table reads momentum *changes, as the environment allows*, "the planet's pull pulls from outside the bodies".

### [Two balls in, two balls out](preset:CRADLE_TWO_IN_TWO_OUT)

Play it and open the Collisions tab. Six collisions in 3 ms, from 0.075 s to 0.0781 s, each an exchange between equal balls, each keeping momentum and kinetic energy. At 0.3 s Balls 4 and 5 move at 1 m/s and Balls 1 to 3 rest. The two watches, Ball 5 then Ball 4 reaching x = 0.2 m, are validated at 0.2251 s and 0.251 s. Reset, set Ball 2's velocity to 0 in the Inspector, and play: one ball comes in and one leaves.

### [A ping-pong ball on a basketball](preset:STACKED_BALL_DROP)

Play it in the plane view. The basketball strikes the floor at 0.4514 s at 4.43285 m/s and comes back; a tenth of a millisecond later it meets the ping-pong ball, which the Collisions tab shows leaving at 13.2167 ± 0.0020 m/s. The ping-pong ball climbs to 9.1555 ± 0.0054 m at 1.7973 s, where the scene stops. The positions reach the floor with Euler's declared error of 0.22 mm, so the moment of the bounce is known to a window of 0.1001 ms: the basketball's speed after it carries 2 g times half the window, ± 0.00099 m/s, and the ping-pong ball 1.99104 times that (tier4.md, re-opening 13). The line of centres, straight up, does not widen the speeds (re-opening 4). A run at 0.05 ms moves the speed by 0.0009 m/s, about g × 0.1 ms, since the contact is noticed at a step's end.

### [An astronaut throws her wrench](preset:ASTRONAUT_THROWS_A_WRENCH)

Play it. During the first 0.2 s the pair of forces *throw* acts: the Laws table reads momentum kept and energy *changes*, the throw doing 100 J on the wrench and 2 J on the astronaut. From 0.2 s the wrench moves at 10 m/s and the astronaut at −0.2 m/s; she meets the station at 100.12 s, the event's window holding the calculator's 100.1 s.

### [Baron Munchhausen heaves his horse up](preset:MUNCHHAUSEN)

Play it with the strobe on. The heave, 6000 N for 0.2 s, sends the horse up at 0.436 m/s and the Baron down at 16.96 m/s. At 0.6 s read the three heights: horse 2.43411 m, Baron −7.70719 m, stone 1.03531 m. By hand (500 × 2.43411 − 80 × 7.70719)/580 = 1.03531 m: the pair's centre of mass is where the stone is.

### [Newton's pendulum collisions](preset:NEWTONS_PENDULUM_COLLISIONS)

Load it and open the Evidence panel before playing. Six rows: Newton's rule for each of the three cases, its imbalance 0, *agrees* with Newton's measurement, 0 ± 0.018; Descartes's rules, disagrees at 83.1σ in case 1 and 55.4σ in case 2, agrees in case 3. Play: the pairs meet at 0.2224 s and 0.4446 s and leave with 2 and 7, −2 and 8, 5 and 14 tenths of a metre per second, Newton's parts of motion.

## 12. A collision built by hand

Start from File > New scene > A plane, 2 axes (or the scene toolbar's New scene button).

1. Right-click the empty plane near (−1, 0) and choose `Add a body with a mass of 1 kg at (…) m`; right-click near (1, 0) and add a second. The right-click menu types the place to the decimal place one pixel spans.
2. Select the first body and type a Radius of 0.2 in the Inspector; do the same for the second. Both are now drawn at their size. A radius is chosen before a run: mid-run the scene refuses it and says why in the status bar.
3. Give the first body a velocity: Alt-drag (Option-drag on a Mac) from it toward the second, or drag the ring at the tip of its velocity arrow once it has one, or type 2 into its Velocity v_x.
4. In the scene toolbar choose *Collide elastically*.
5. Press Play. The bodies meet; the Collisions tab appears and lists the collision with its verdicts; the system's line stays kept.

Press Reset, choose *Collide and stick*, and play again: the pair moves on together at half the speed, and the line says the energy changed. Drag the second body a little off the line before playing, and the bodies leave at an angle; with equal masses and elastic collisions, at a right angle.

Every one of these steps is a call the code can make directly: `add_body(..., radius=)`, `set_radius`, `set_velocity`, `set_collisions("elastic")`, the same calls the presets' "Build it yourself" sections show.

## 13. The limit: a ball that should spin

A billiard ball struck a glancing blow on cloth spins: the grip at the contact turns it, and how fast depends on how its mass is spread about its centre. Tier 4's bodies are points: a radius says only whether two of them touch, a collision acts along the line of centres, and nothing has an orientation, an angular velocity or a moment of inertia. In the sandbox a struck ball slides away without turning, whatever the blow. `tests/test_tier4_spinning_disc.py` records the limit: it asks for the struck ball's angular velocity and fails, as expected.

### Next

[Tier 5](tier5.md) lets bodies pull one another from a distance, and gives the scene integrators that keep an orbit.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 15 (momentum, conservation of momentum, centre of mass), Lecture 16 (elastic and inelastic collisions) and Lecture 17 (impulse), as archive.org/details/MIT8.01F99 lists them.
