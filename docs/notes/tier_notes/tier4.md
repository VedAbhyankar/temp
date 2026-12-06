# Tier 4: momentum, impulse, and two point masses colliding

A 0.17 kg billiard ball rolls at 2 m/s into an identical ball at rest. At the end of Tier 3 the two balls pass through
each other. Nothing in the engine knows that two bodies cannot be in one place.

Tier 2's forces cannot say what happens
in the instant they meet. The force between the balls lasts a fraction of a millisecond and is too large and too brief
to follow. Yet the outcome is certain: on a real table the cue ball stops dead and the object ball leaves at 2 m/s.
Something about the two balls must be the same before and after, whatever happens in between. Tier 4 finds it, momentum,
and says why nature keeps it, what keeping it decides, and what it leaves to energy.

## Terms

The terms of Tiers 0 to 3 hold unchanged: *the simulation*, a step of length *dt*, *the calculator*, a range and two
ranges that *agree*. They also include *the declared error*, *a watch*, its event and *its window*. *Validated*, *a body
with a mass*, *a named force*, *a pair*, *work*, kinetic energy and the Laws table also hold.

A body's *momentum* is its
mass times its velocity, $p = m v$, in kilogram metres per second. A *system* is a set of bodies counted together. Its
momentum is the sum of theirs. An internal force acts between two bodies of the system, an external one from outside it.

The *impulse* of a force is the force summed over the time it acts, in newton seconds. The *centre of mass* of a system
is the average of its bodies' places, each weighted by its mass. Two bodies *touch* when their centres are no farther
apart than the sum of their radii, and are *closing* when the distance between them shrinks. A *collision* is *elastic*
when it keeps kinetic energy and *sticking* when the bodies leave together.

## 1. Momentum: what a pair of forces hands from one body to the other

A system of bodies with masses $m_k$ and velocities $v_k$ has the momentum $P = \Sigma  m_k v_k$. Whatever happens among
the bodies, P changes only by the forces from outside:

dP/$\mathrm{d}t = \Sigma  F_{\mathrm{external}}$.  {#eq:momentum-rate}

With no force from outside, P stays constant: an isolated system keeps its momentum (A4.3).

### Why it must be so

The first reason is the third law (A2.18). The second law for each body reads $m_k a_k = F_k$, its net force. Add the
equations over the system: the left side is dP/dt. On the right, every force between two members appears twice, once
on each, equal and opposite, and cancels. Only the forces from outside remain. A collision is such a pair of forces,
brief and strong. So it moves momentum between two bodies and changes their sum not at all.

The second reason lies beneath the first. Space is the same everywhere: an experiment moved 1 km to the east runs as it
did. Write the system's potential energy U, which holds every force among its bodies. Moving every body by the same
displacement a leaves U as it was,

$$
U(x_1 + a, \ldots, x_n + a) = U(x_1, \ldots, x_n),
$$

for every a. Differentiate in a at $a = 0$: the sum of the gradients of U about each body's place
is zero. Each gradient is minus that body's force. So the forces sum to zero and dP/$\mathrm{d}t = 0$. Emmy Noether
proved in 1918 that each symmetry of the laws keeps a quantity: the sameness of the laws in time keeps energy (Tier 3).

Their sameness in space keeps momentum. The third law is what the sameness of space needs from forces that act at once
(*The physics*, "Momentum from the sameness of space").

[The Earth rises to meet a falling ball](preset:THE_EARTH_RECOILS) makes the Earth a body of the scene,
$5.9722 \times  10^{24} \mathrm{kg}$, with gravitation between bodies switched on. The scene drops a 1 kg ball onto it
from 10 m. The ball reaches the ground at 1.428 s, one step after the 1.42710 s worked by hand, moving at −14.0233 ±
0.00095 m/s. The Earth moves at $2.3481 \times  10^{-24} \pm  1.6 \times  10^{-28} \mathrm{m}/\mathrm{s}$ upward, and
$5.9722 \times  10^{24} \mathrm{kg} \times  2.3481 \times  10^{-24} \mathrm{m}/\mathrm{s} = 14.0233 \mathrm{kg} \mathrm{m}/\mathrm{s}$:
the system's momentum reads $(0, -7 \times  10^{-15} \pm  0.0019) \mathrm{kg} \mathrm{m}/\mathrm{s}$. The Laws table
reads it *kept*, "every acting field pulls in equal and opposite pairs".

### What breaks without it

Take away the sameness of space and momentum goes with it. In the same scene, delete the Earth and call
`scene.set_planet("earth")`. The pull now comes from a fixed centre, a place in space that pulls and is no body. The
ball lands at the same 1.43 s with the same 14.02 kg m/s, and nothing gains the opposite. The Laws table reads momentum
*changes, as the environment allows*, its reason "the planet's pull pulls from outside the bodies". Take away the third
law and a system pushes itself along.

Tier 2's switch, `set_third_law(False)` (A2.19), makes [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF). Two
50 kg carts each push the other forward with 100 N and gain 200 kg m/s every second, with nothing outside to push on.
Every engine we know, from the rocket to the walking foot, works by pushing something else the other way. No machine
that pushes on itself has ever moved.

### A universe whose collisions break momentum

The scene can bend the collision's own pair. `scene.bend("A4.3", decimal("0.5", DIMENSIONLESS))` makes the first body of
every colliding pair take back $\lambda  = 0.5$ times the impulse it gives. The closing speed still reverses whole
(A4.3, A0.43). The check on A4.10's line applies the bent rule: the first body's impulse must be $-\lambda$ times the
second's. [Collisions that break momentum](preset:MOMENTUM_FROM_NOWHERE) runs the stop shot there. With
$J/m_2 + \lambda  J/m_1 = 2u$, the object ball takes

$$
J = 2u m_1 m_2/(m_1 + \lambda  m_2) = 0.453333 \mathrm{kg} \mathrm{m}/\mathrm{s}
$$

and leaves at 2.66667 m/s. The cue ball rolls on at 0.666667 m/s. The pair gains
$(1 - \lambda) J = 0.226667 \mathrm{kg} \mathrm{m}/\mathrm{s}$ at the collision, from nowhere. Its kinetic energy goes
from 0.34 J to 0.642222 J, a gain of 0.302222 J. A second pair runs the same collision as a frame riding with the cue
ball at $w = 2 \mathrm{m}/\mathrm{s}$ sees it.

There the energy falls by 0.151111 J: the two frames differ by
$w \cdot  \Delta{}P = 2 \mathrm{m}/\mathrm{s} \times  0.226667 \mathrm{kg} \mathrm{m}/\mathrm{s}$, as Tier 3's
$\Delta{}K' = \Delta{}K - w \cdot  \Delta{}P$ says. Where a collision makes momentum, whether it keeps energy depends on
who watches. Energy kept in every frame, which Galileo's relativity asks, needs $\Delta{}P = 0$: momentum's
conservation, from energy's and relativity's together. Huygens ran this argument in the 1650s, below.

The same bend
reaches Tier 7's contact points. In
[A glancing hit whose impulses are no pair](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW) a cue ball strikes an object ball
half a ball off centre. The two part at 60°.

The pool player's 90° rule is the third law's fingerprint: momentum kept closes the triangle $m v = m v_1 + m v_2$, and
energy kept makes it a right triangle.

### The numbers

[An astronaut throws her wrench](preset:ASTRONAUT_THROWS_A_WRENCH) shows the law put to use. Adrift 20 m from her
station, a 100 kg astronaut throws a 2 kg wrench away with 100 N for 0.2 s. The wrench leaves at 10 m/s and she drifts
home at 0.2 m/s: $2 \times  10 - 100 \times  0.2 = 0$, the momentum before. She meets the station at 100.12 s, the
event's window, 100.08 to 100.14 s, holding the calculator's 100.1 s. [Four pucks on an air table](preset:AIR_TABLE)
collide four times in 2 s and keep their total momentum, (0.2, 0.25) kg m/s, through all of them. Its range 1.3 × 10⁻¹⁰
kg m/s. [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART) leave with equal and opposite momenta, their total
zero.

### Where it holds

In an inertial frame. In a frame that accelerates at A every body feels the frame force −m A, an outside force on the
whole system. The momentum read there changes at −M A (Tier 2, A2.20). With forces that act at once. The engine's do
(the spec's A5): a pair's two forces in one step (A2.15), gravitation between bodies at once (Tier 5).

In nature an interaction crosses the distance at a finite speed, and while it travels the momentum is in the field
between the bodies. Light carries momentum E/c: E. F. Nichols and G. F.

Hull measured its pressure on a mirror in 1903. Light pushed the solar sail IKAROS in 2010. Two moving charges push
each other with forces that are not equal and opposite. The field carries the difference (Tier 11c). The bodies'
momentum and the field's together stay constant.

At speeds far below c: the momentum of Tier 13b is $\gamma  m v$, with $\gamma  = 1/\sqrt{1 - v^2/c^2}$. It agrees with
m v to 5 parts in $10^9$ at the Earth's orbital speed of 30 km/s.

::: figure centre
{{svg:tier4.centre_of_mass_falls}} The centre of mass falls as a stone, from a run of MUNCHHAUSEN in the Earth's real
pull. The heights of the horse (500 kg) and the Baron (80 kg) against time, every 0.02 s, and the stone beside them,
dashed. The heave, 6000 N for 0.2 s, shaded, sends the horse up and the Baron down. The rings are the pair's centre of
mass, worked from the engine's places with their ranges. They lie on the stone's curve from 2.8 m at the start to
1.03531 m at 0.6 s.
:::

## 2. Impulse, and the centre of mass

A force F acting from $t_0$ to $t_1$ gives the body it acts on an impulse, the force summed over the time. That is the
momentum the body gains:

$$ J = \int  F \mathrm{d}t = \Delta{}p. $$ {#eq:impulse}

Summed over a system, the internal impulses cancel in pairs. The centre of mass, $X = \Sigma  m_k x_k / M$ with
$M = \Sigma  m_k$, moves as one body of mass M acted on by the outside forces alone:

$$ M d^2X/\mathrm{d}t^2 = \Sigma  F_{\mathrm{external}}. $$ {#eq:centre-of-mass}

### Why it must be so

{{ref:eq:impulse}} is the second law, $F = \mathrm{d}p/\mathrm{d}t$ for a body of fixed mass (A2.1), added up over the
time the force acts. A constant force gives $J = F \Delta{}t (A4.2)$. {{ref:eq:centre-of-mass}} is
{{ref:eq:momentum-rate}} written for X: $P = \Sigma  m_k v_k = M$ dX/dt. A push between two bodies of a system can move
each of them. It cannot move their centre of mass, since it gives the two equal and opposite impulses.

### What breaks without it

Baron Munchhausen, in R. E. Raspe's tale of 1785, sank into a swamp on his horse and pulled himself and the horse out by
his own pigtail. [Baron Munchhausen heaves his horse up](preset:MUNCHHAUSEN) tries it in the Earth's real pull. The
Baron, 80 kg, beneath his horse, 500 kg, heaves it up with 6000 N for 0.2 s while both fall. A 10 kg stone falls beside
them, level with their centre of mass at 2.8 m.

During the heave the horse accelerates upward at $6000/500 - 9.82 = 2.18 \mathrm{m}/\mathrm{s}^2$. The Baron downward at
$6000/80 + 9.82 = 84.82 \mathrm{m}/\mathrm{s}^2$. At 0.6 s the horse is at 2.43411 ± 0.0022 m, the Baron at −7.70719 ±
0.01 m, hurled into the swamp. Their centre of mass at
$(500 \times  2.43411 - 80 \times  7.70719)/580 = 1.03531 \mathrm{m}$, falling at 5.89213 m/s: the stone's place and
speed to the last digit, {{ref:fig:centre}}. The tale needs a universe where internal forces do not come in pairs.

Tier 2 builds it: in [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW) a push acts on
one body alone. The pair's centre of mass accelerates from rest to 0.67 m/s, the pair gaining 100 kg m/s from nothing.

### The numbers

[An impulse moves a sled](preset:SLED_PUSH): 200 N for 2 s gives a 20 kg sled 400 N s. It goes on at 20 m/s.
[A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS): 340 N for 5 ms gives 1.7 N s across the puck's motion. It turns
through 45° and its forward motion stays as it was. The same impulse can come from a large force briefly or a small one
for longer. A 75 kg passenger stopped from 15 m/s receives 1125 N s whatever stops her. A dashboard in 5 ms pushes with
225 kN, an airbag that takes 0.1 s with 11.25 kN.

### Where it holds

For bodies of fixed mass (A2.1). A rocket's mass changes as it burns. {{ref:eq:impulse}} then holds for the rocket and
its exhaust together, It gives Tsiolkovsky's equation. Tier 13b counts mass and energy together.
{{ref:eq:centre-of-mass}} holds for any system whose internal forces come in pairs, a rigid body included. Tier 6 moves
a rigid body's centre of mass by it, and turns the body about it.

## 3. Collisions: what momentum fixes, and what it leaves to energy

Two bodies that touch while closing collide in an instant. Their velocities change along the line through their centres,
the only direction two points have (A4.4, A4.5). Momentum along the line gives one equation for the two velocities
after. A second rule must come from their materials. Perfectly elastic bodies keep their kinetic energy (A4.6).
The components along the line after are

$$ u_1' = ((m_1 - m_2) u_1 + 2 m_2 u_2)/(m_1 + m_2), u_2' = ((m_2 - m_1) u_2 + 2 m_1 u_1)/(m_1 + m_2). $$ {#eq:elastic}

Bodies that stick share one velocity,

$$
v' = (m_1 v_1 + m_2 v_2)/(m_1 + m_2),
$$

and lose the kinetic energy $\frac{1}{2} \mu  |v_1 - v_2|^2$, with $\mu  = m_1 m_2/(m_1 + m_2) (A4.7)$.

### Why it must be so

Christiaan Huygens found the elastic rule in 1656 from two principles, in *De motu corporum ex percussione*, published
after his death in 1703. Two equal bodies meeting head on with equal and opposite speeds leave with their speeds
exchanged, by symmetry: nothing tells one from the other. And a collision seen from a boat moving steadily along the
shore obeys the same rules as one seen from the shore. This is the relativity of Galileo's ship (Tier 2). A boat moving
at $(u_1 + u_2)/2$ sees two equal balls meeting at $u_1$ and $u_2$ as meeting at $\pm (u_1 - u_2)/2$. There they
exchange their speeds, and back on the shore they have exchanged their velocities.

That is {{ref:eq:elastic}} for $m_1 = m_2$. The stop shot of the opening: [The stop shot](preset:STOP_SHOT) collides at
0.2216 s and leaves the cue ball at $(0 \pm  1.5 \times  10^{-15}, 0) m/\mathrm{s}$ and the object ball at
$(2 \pm  1.5 \times  10^{-15}, 0) m/\mathrm{s}$. For unequal masses the same two principles, momentum and kinetic energy
kept, give {{ref:eq:elastic}} in full (*The physics*, "The elastic collision, solved").

Momentum and kinetic energy together decide even how many bodies move.
[Two balls in, two balls out](preset:CRADLE_TWO_IN_TWO_OUT) lays Newton's cradle flat: two 0.1 kg balls at 1 m/s strike
three at rest. They bring 0.2 kg m/s and 0.1 J. If n balls leave together at u, momentum asks
$n \times  0.1 \times  u = 0.2$ and their energy is then 0.2/n J, which is 0.1 J only for $n = 2$. 

In the run six collisions in 3 ms hand the two velocities down the row. Balls 4 and 5 leave at 1 m/s, and the other
three at rest within $2 \times  10^{-14} \mathrm{m}/\mathrm{s}$, {{ref:fig:cradle}}.
[A ping-pong ball on a basketball](preset:STACKED_BALL_DROP) shows what a heavy body does to a light one coming the
other way. Dropped 1 m together in the Earth's real pull, the basketball rebounds from the floor at 4.43 m/s into the
ping-pong ball. The ball is still falling at 4.43 m/s. {{ref:eq:elastic}} sends the light ball up at v (3M − m)/(M + m),
almost three times the speed. The run reads $13.2181 \pm  7.4 \times  10^{-7} \mathrm{m}/\mathrm{s}$.

The ping-pong ball tops out at 9.15583 ± 0.00088 m, nearly nine times the height it fell from. The positions carry 0.22
mm of Euler's declared error into the collision. None of it reaches the speeds: the collision acts along the
direction of the line of centres, straight up whatever its length (re-opening 4). At a step of 0.05 ms the speed moves
by 0.0009 m/s, about g × 0.1 ms: forward Euler notices the contact at the end of a step. The speeds at contact change
with the step's length. The range holds the collision as the run found it.

::: figure cradle
{{svg:tier4.two_in_two_out}} Two balls in, two balls out, from a run of `CRADLE_TWO_IN_TWO_OUT`. Each ball's place along
the row against time, every 2 ms. Balls 1 and 2 come in at 1 m/s. Between 0.075 s and 0.0781 s six collisions between
equal balls exchange velocities down the row. Balls 4 and 5 leave at 1 m/s and Balls 1 to 3 stay at rest.
:::

::: figure cradle-applet
{{applet:tier4.balls_out}} How many balls may leave. Choose how many balls of 0.1 kg come in at 1 m/s. For each number n
that might leave, momentum fixes their speed. The engine works out the kinetic energy they would carry, with its range.
The engine works out the kinetic energy they would carry, with its range, beside the energy that came in. Only n equal
to the number that came in keeps both.
:::

### What breaks without it

The rule of collision was once Descartes's. In his *Principia Philosophiae* of 1644 he took the quantity of motion to be
each body's size times its speed, added up without regard to direction. He gave seven rules that keep it.

For two equal bodies, one at rest, his sixth rule sends the striker back with ¾ of its speed and the other off with ¼.
For equal bodies head on at unequal speeds his third sends both the faster's way at the mean speed. Newton tested the
question with pendulums of ten feet, in the Scholium after his Laws of Motion (1687). He found "always, without an error
of 3 inches" in chords of at least 8 feet, that the two changes of motion were equal and opposite. The imbalance is 0,
with a stated maximum of 1/32 of the motion, a standard uncertainty of 0.018 (A0.40).

[Newton's pendulum collisions](preset:NEWTONS_PENDULUM_COLLISIONS) runs his three worked cases, equal balls with 9 and
0, 12 and −6, 14 and 5 parts of motion. The first two are balls of wool with his measured restitution of 5 to 9.

They leave with 2 and 7, −2 and 8, 5 and 14 parts, the run's velocities (0.2 ± 0.0025, 0.7 ± 0.0025), (−0.2 ± 0.01, 0.8
± 0.01) and (0.5 ± 0.011, 1.4 ± 0.011) m/s. Set beside the measurement, Newton's rule agrees in all three cases.
Descartes's rules give imbalances of −1.5 and +1 in the first two, and disagree at $83.1\sigma$ and $55.4\sigma$. In the
third, both bodies moving one way, speed and velocity coincide and his rule agrees. The figure {{ref:fig:rules}} sets
the six predictions beside the measurement. Wallis, Wren and Huygens, answering the Royal Society's call of 1668 for the
laws of collision, each gave rules that keep momentum with its direction.

::: figure rules
{{svg:tier4.newton_and_descartes}} Newton's pendulums against two rules of collision, from NEWTONS_PENDULUM_COLLISIONS's
evidence. For each of Newton's three cases, the imbalance of the two changes of motion,
$(\Delta{}p_A + \Delta{}p_B)/p_A$. By Newton's rule (equal and opposite changes) and by Descartes's (size times speed
kept). The figure sets it beside Newton's measurement, 0 with a standard uncertainty of 0.018, its $3\sigma$ and
$5\sigma$ bands shaded. Newton's rule agrees in all three. Descartes's disagrees at $83.1\sigma$ and $55.4\sigma$ where
one ball comes back, and agrees where both move one way.
:::

::: figure rules-applet
{{applet:tier4.collision_rules}} Newton's rule and Descartes's, case by case. Choose one of Newton's three cases and the
material of the balls; Newton's rule, equal and opposite changes with the chosen restitution. Descartes's rules, size
times speed kept, give the velocities after, worked out with their ranges. We set out the momentum, the sum of sizes
times speeds and the kinetic energy before and after. Newton's keeps the momentum whatever the restitution. Descartes's
keeps its own sum and breaks the momentum whenever a ball comes back.
:::

### Where it holds

Real bodies are neither perfectly elastic nor sticking. Newton measured the share of the speed of approach his balls
parted with: about 5 to 9 for balls of wool, and 15 to 16 for glass. That share, the coefficient of restitution, is Tier
7's. Tier 4 has its two ends, 1 and 0. A collision here is instant and acts along the line of centres between points
(A4.5): a real contact lasts a fraction of a millisecond.

A glancing blow with friction at the contact sets the struck ball spinning, which Tier 4's points cannot do. A row of
touching balls passes a blow on as a wave in the steel, at the speed of sound. A real cradle's end balls drift a little
from the ideal (Tier 9). Momentum stays constant through all of it. What changes is how the bodies share the kinetic
energy.

### Newton's pendulums, in full

The rules of collision reached the Royal Society from three men within weeks of one another. John Wallis on 26 November
1668, Christopher Wren on 17 December. Christiaan Huygens early in 1669
([*Philosophical Transactions* 3, 864–868](https://doi.org/10.1098/rstl.1668.0064) and
[4, 925–928](https://doi.org/10.1098/rstl.1669.0010)). Wren's paper says his theory was "verified by many experiments,
made by himself and that other excellent mathematician M. Rook before the said Society", with balls hung as pendulums.

Newton repeated the test with more care. The Scholium after the Laws of Motion tells it step by step (Motte's
translation of 1729, pp. 32–36, read in the scan at
<https://archive.org/details/bim_eighteenth-century_principia-english-th_newton-sir-isaac_1729_1>).

The setup: two bodies A and B hung "by the parallel and equal strings", ten feet long, touching at the bottom of their
swings. A body let go from a place on its arc reaches the bottom with a speed fixed by the arc. Newton measured each
speed by the chord of the arc it fell or rose through. Newton wrote:

> "for it is a proposition well known to Geometers, that the velocity of a pendulous body in the lowest point is as the chord of the arc which it has described in its descent".

The proposition, in modern form: a bob on a string of length L let go at an angle $\theta$ from the vertical falls a
height

$$
L (1 - \cos  \theta) = 2 L \sin^2(\theta /2),
$$

so by Tier 3's energy kept its speed at the bottom is

$$ v = \sqrt{2 g L (1 - \cos  \theta)} = 2 \sqrt{g L} \sin (\theta /2) = c \sqrt{g/L}, $$ {#eq:chord-speed}

with $c = 2 L \sin (\theta /2)$ the chord. Every speed is a length on the frame, read with a scale, and g and L cancel
from every ratio of speeds.

The procedure corrects for the air. Let A go from a place R with B taken away, and mark the place V it returns to after
one full swing. RV is what the air took in two descents and two ascents. Newton takes ST, a quarter of RV, set in the
middle of it, as the loss in one descent. So he lets A go from S and counts its speed at the bottom as the chord from T.
That is the place it would have fallen from in a vacuum.

We correct the places the bodies rise to after the collision in the
same way. Each motion is then the body's weight times its corrected chord.

The numbers as recorded:

> "Thus trying the thing with pendulums of ten feet, in unequal as well as equal bodies, and
> making the bodies to concur after a descent through large spaces, as of 8, 12, or 16 feet, I found always, without an
> errour of 3 inches, that when the bodies concurr'd together directly, equal changes toward the contrary parts were
> produced in their motions."

He gives three cases in parts of motion: A with 9 strikes B at rest and goes on with 2, B
taking 7. A with 12 meets B with 6 coming the other way, A recedes with 2 and B with 8, "a deduction of 14 parts of
motion on each side". A with 14 overtakes B with 5, and after the blow A goes on with 5 and B with 14. In each the sum
of the motions, counted with their directions, is unchanged.

The reduction. With $L = 10$ feet, 3.048 m, a chord of 8 feet, 2.438 m, gives by {{ref:eq:chord-speed}} a speed of
$2.438 \mathrm{m} \times  \sqrt{9.81 \mathrm{m}/\mathrm{s}^2 / 3.048 \mathrm{m}} = 4.37 \mathrm{m}/\mathrm{s}$ at the
bottom. An error of 3 inches, 0.0762 m, in such a chord is 0.137 m/s, 1/32 of the speed. That is the bound the
COLLISIONS dataset reads, $|\Delta{}p_1 + \Delta{}p_2|/|\Delta{}p_1| < 1/32, a$ stated maximum, σ = (1/32)/$\sqrt{3}$ =
0.018 (`docs/guides/data.md`).

Newton names the sources himself. He lets the two pendulums go "so exactly together, that
the bodies should impinge one upon the other in the lowermost place". He marks the places they rose to, and names "the
unequal density of the parts of the pendulous bodies".

He then answered the objection that the rule holds only for perfectly hard bodies. With balls of wool "made up tightly
and strongly compress'd" he first measured how much they rebounded, then predicted other collisions from that figure. He
reports:

> "other experiments made afterwards did accordingly agree; the balls always receding one from the other with a relative velocity, which was to the relative velocity with which they met, as about 5 to 9. Balls of steel return'd with almost the same velocity: those of cork with a velocity something less: but in balls of glass the proportion was as about 15 to 16."

That ratio is Tier 7's coefficient of restitution. The experiment shows momentum kept whatever its
value. In modern form: $\Delta{}p_A = -\Delta{}p_B$ to within 1/32 for wool, steel, cork and glass. It is a test of the
third law's equal and opposite impulses, and of the momentum they keep, {{ref:eq:momentum-rate}}.

### Light carries momentum

Tier 4's momentum, m v, belongs to bodies with a mass. E. F. Nichols and G. F.

Hull ([*Physical Review* 17, 26–50, 1903](https://doi.org/10.1103/PhysRevSeriesI.17.26)) hung two small silvered glass
vanes from a fine quartz fibre in a partial vacuum. He shone a beam of light on one. The light pushed the vane and
twisted the fibre by an amount they read with a mirror and a scale. They measured the beam's energy with a blackened
silver disc whose warming they timed. 

The authors found the push equal to the beam's power over the speed of light. This
is the momentum Maxwell's theory gives light, within their experimental errors; M. Bell and S.

E. Green ([*Proceedings of the Physical Society* 45, 320, 1933](https://doi.org/10.1088/0959-5309/45/2/315)) found
errors in the 1903 calculations, which corrected leave the two about 10% apart. Their own vanes in a high vacuum agreed
to within +4 and −3 per cent. The paper's own figures are unread here (`docs/project/sources/TO_READ.md`). Light has no
mass, so momentum outlives m v: Tier 11c counts the momentum of fields. Tier 13b gives every body its momentum in
the form $\gamma  m v$.

## 4. Where momentum runs out at this tier

The trigger to leave is a glancing blow on a billiard table. A cue ball strikes an object ball off centre, and the cloth
grips the ball at the contact: the struck ball leaves spinning. How fast it spins depends on how its mass is spread
about its centre, and momentum alone cannot say. Each idealisation of the tier has its limit, and the tier that lifts
it.

- Bodies are points with a radius. The radius says only whether two bodies touch (A4.4). A shape, a moment of inertia
  and a spin are Tier 6's; contact between shapes is Tier 7's.
- Collisions are elastic or sticking. Everything between, the coefficient of restitution Newton measured, is Tier 7's.
- A collision is instant, between two bodies at once. Pairs in one step collide one after another, in a fixed order
  (A4.9). Simultaneous contacts are Tier 7's, and a contact that takes time, a spring in the material, Tier 9's.
- Forces act at once. Momentum carried by fields waits for Tier 11c; the momentum of light, E/c, for Tier 13b.
- Speeds far below $c. p = m v$ is the low-speed limit of Tier 13b's $\gamma  m v$.

## 5. A body that sheds mass

Every body so far has kept its mass (A2.1). A rocket gains its speed by throwing part of itself away: its mass falls
while it moves, $F = m a$ with one m cannot hold it. The rocket's own momentum does not stay constant. The momentum of
the rocket and its exhaust together is. The rocket's law follows from it.

### Why it must be so

A body of mass m moving at v throws out a parcel $\Delta{}m$. Say the parcel leaves at the velocity u relative to what
remains, so at $v' + u$, where $v'$ is the remainder's velocity after. With no outside force over the instant, body and
parcel are an isolated pair, and their momentum stays constant (A4.3):

$$
m v = (m - \Delta{}m) v' + \Delta{}m (v' + u) = m v' + \Delta{}m u,
$$

so  $v' = v - (\Delta{}m/\mathrm{m}) u$.

This holds exactly for a parcel of any size: it is the rocket of separate pulses. An outside force F acting while the
parcel leaves, over a time $\Delta{}t$, adds its impulse $F \Delta{}t$ to the pair (A4.2). To first order in $\Delta{}t$
the change is

$$
v' - v = -(\Delta{}m/\mathrm{m}) u + (F/m) \Delta{}t.
$$

The continuous rocket is the limit. Let the parcels leave at a steady flow ṁ, so $\Delta{}m$ = ṁ $\Delta{}t$, and divide
by $\Delta{}t$: (v′ − v)/Δt = −(ṁ/m) u + F/m. As $\Delta{}t \to  0$, with ṁ, u and F continuous in time and m surely
positive. The left side tends to dv/dt, and the difference between u measured against the body before or after the
parcel leaves vanishes. Had we measured u against the body before, the step would read
$v' = v - (\Delta{}m/(m - \Delta{}m)) u$, which differs from the first by $\Delta{}m^2 |u|/(m (m - \Delta{}m))$, second
order in $\Delta{}t$. Writing dm/dt = −ṁ for the rate at which the rocket's own mass changes,

$$
m \mathrm{d}v/\mathrm{d}t = u \mathrm{d}m/\mathrm{d}t + F.
$$

Both terms on the right are forces. The first, −ṁ u, is the thrust: ṁ |u| newtons, pointing against the exhaust.
(Textbooks also often print the law $m \mathrm{d}v/\mathrm{d}t = -u \mathrm{d}m/\mathrm{d}t + F$: that form reads dm/dt
as the rate at which mass leaves, ṁ, and gives the same thrust. With dm/dt the rocket's own rate of change, the sign is
+.)

With $w = v + u$ the exhaust's velocity in the frame of the ground, the same law reads
$m \mathrm{d}v/\mathrm{d}t = F + (w - v) \mathrm{d}m/\mathrm{d}t$. The momentum balance of body and exhaust, written
with the exhaust's velocity relative to the body. Two shortcuts give other laws, and both fail.

$F = m \mathrm{d}v/\mathrm{d}t$ with a falling m leaves out the thrust. A rocket in free space would never move.
$d(m v)/\mathrm{d}t = F$ gives $m \mathrm{d}v/\mathrm{d}t = F - v \mathrm{d}m/\mathrm{d}t, a$ push that depends on the
frame in which one reads the velocity. A body that leaks mass at no speed relative to itself, $u = 0$, would get a push
in one inertial frame and none in another. Yet Tier 1's Galilean transformation gives every inertial frame the same
accelerations. The balance of the pair has no such term, since only the relative velocity $u = w - v$ enters.

With no outside force and u fixed, $u = -c d$ with c the exhaust speed and d the thrust's direction,
$\mathrm{d}v = (\mathrm{d}m/m) u$. The logarithm is defined as $\ln  x = \int_1^x \mathrm{d}s/s$, and summing dv from
$m_0$ to $m_1$,

$$
\Delta{}v = u \ln (m_1/m_0) = c \ln (m_0/m_1) d,
$$

Tsiolkovsky's equation of 1903. He wrote it $V = V_1 \ln (1 + M_1/M), M$ the rocket without propellant, $M_1$ the
propellant, $V_1$ the jet's speed: $m_0 = M + M_1$ and $m_1 = M$ give the modern form.
[Tsiolkovsky's rockets of 1903](preset:TSIOLKOVSKY_1903) flies his four mass ratios.

The error of stopping short. The engine steps the rocket by parcels, one each step, so its speed gain is the sum
$c \Sigma  \Delta{}m_k/m_k$, and the continuous rocket's is $c \ln (m_0/m_N)$. A bracket holds the two together. We
prove it here. On an interval $[m_(k+1), m_k]$ with $0 < m_(k+1) < m_k, 1/m$ falls as m grows, so
$1/m_k \le  1/m \le  1/m_(k+1)$. Integrating over the interval,

$$
(m_k - m_(k+1))/m_k \le  \ln (m_k/m_(k+1)) \le  (m_k - m_(k+1))/m_(k+1),
$$

and summing over the parcels, $L = \Sigma  \Delta{}m_k/m_k \le  \ln (m_0/m_N) \le  \Sigma  \Delta{}m_k/m_(k+1) = R$. The
gap

$$
R - L = \Sigma  \Delta{}m_k^2/(m_k m_(k+1));
$$

for equal parcels it telescopes, $\Delta{}m \Sigma  (1/m_(k+1) - 1/m_k) = \Delta{}m (1/m_N - 1/m_0)$. The stepped rocket
falls short of the continuous one by at most $c \Delta{}m (1/m_1 - 1/m_0)$, first order in the step: halving the step
halves it. The run carries L and R (`rocket.log_bracket`), so every run gives this bound.

### What breaks without it

A rocket of fixed mass, as [The model rocket](preset:MODEL_ROCKET) of Tier 2 flies, accelerates uniformly while its
thrust lasts. A real one accelerates harder as it lightens. The difference grows with the mass ratio. In
[Tsiolkovsky's rockets of 1903](preset:TSIOLKOVSKY_1903) the rocket with ten times its own mass of propellant ends at 13
668 m/s. At a fixed mass of 11 kg the same thrust, 28 500 N, for 2 s gives 5 182 m/s. And without the exhaust's momentum
booked, the system's momentum does not stay constant: the Laws table counts the parcels and the dropped stages (A4.13,
A4.14). Only then holds the momentum of [Two stages against one](preset:TWO_STAGES) at every step.

### Where it holds

The exhaust leaves at a fixed speed relative to the rocket, along a direction the scene sets or turns at a fixed rate. A
real nozzle adds a pressure term, $(p_e - p_a) A_e$, the gas's pressure at the exit plane against the air's over the
exit's area. It grows as the rocket leaves the air, by about 15% for the Saturn V's first-stage engines, and the model
leaves it out (A4.13).

The rocket is a point. The model leaves out its turning, the slosh of its propellant and the
bending of its frame. The outside force F is constant over each step. [Gravity loss](preset:GRAVITY_LOSS) sets the
Earth's real pull beside free space and derives the loss, between $g_0 t_b - (2 g_0/R)\int{}y \mathrm{d}t$ and $g_0 t_b.

A$ stage drops at one velocity (A4.14), with no push of its own; [Two stages against one](preset:TWO_STAGES) derives what dropping it gains. Speeds stay far below the speed of light: Ackeret's relativistic rocket (1946) keeps $\Delta{}v$
below c whatever the mass ratio, a matter for Tier 13b. The model leaves out the air's drag.
[Goddard's first liquid-fuelled flight](preset:GODDARD_1926) estimates it at about 10% of the thrust that the record of
16 March 1926 asks for.

The rest of these notes is reference. It covers the scope, the mathematics (a body that sheds mass among it), the
physics worked in full, and the simulation. It also covers the assumptions and the measured results. What the notes
omit, the departures from the spec, the trigger to leave, the concepts and their code, and the literature follow.

## Descartes's rules of impact (A4.16, the bend)

Descartes's law of collision, of 1644, is the other law a collision of two bodies on a line may follow. It keeps a
scalar, the quantity of motion (size times speed, with no direction, art. 40). It says nothing of direction beyond what
the rules themselves give. Our universe keeps the vector momentum instead (A4.3).

The bend A4.16
(`scene.bend("A4.16", "descartes")`, or the A4.16 group of the sandbox's Universe panel) gives the Scene Descartes's law
on the line of centres. The engine's rules are in `physics/momentum/descartes.py`. The scene's branch is
`Scene._collide`, with `_descartes_after`.

#### The rules

We quote each opening clause from Adam and Tannery, *Œuvres de Descartes*, VIII-1 (1905), pp. 68 to 70
(<https://archive.org/details/oeuvresdedescar08desc/page/n93>). We check it against the 1656 Elzevier edition. We
translate the English here. The standard English translation is Miller and Miller (Reidel, 1983), which we do not quote.
B is the body that strikes or overtakes. C is the other.

Art. 46 sets the scene of the first three rules, with a figure: B moves from the right toward the left. C moves from the
left toward the right, "in directum", so that they meet head on. Art. 47 keeps that setting ("cæteris positis ut
prius"). So does art. 48, whose two bodies both go on to the left afterwards ("ambo pergerent moveri versus sinistram").
C, moving to the right, does only by turning back.

- Rule 1, art. 46:

> "Primò, si duo illa corpora, puta B & C, essent planè æqualia, & æquè velociter moverentur..."

Equal bodies at equal speeds, head on: both rebound, each with its own speed.
- Rule 2, art. 47:

> "Secundò, si B esset tantillò majus quàm C, cæteris positis ut priùs..."

B a little larger than C, at
  equal speeds, head on. C alone rebounds, and both go on at the same speed in B's direction, to the left.
- Rule 3, art. 48:

> "Tertiò, si mole essent æqualia, sed B tantillò celeriùs moveretur quàm C..."

Equal bodies head on, B
  the faster: half the excess of B's speed over C's passes from B to C. Both go on to the left. In Descartes's numbers B
  at 6 degrees of speed and C at 4 leave together to the left at 5 each.
- Rule 4, art. 49:

> "Quartò, si corpus C planè quiesceret, essetque paulò majus quàm B..."

C at rest and larger: B
  rebounds with its own speed, whatever it is, and C does not move.
- Rule 5, art. 50: "Quintò, si corpus quiescens C esset minus quàm B..." C at rest and smaller: both go on together,
  sharing the quantity of motion. So that the common speed is B's size times its speed over the total size. B twice C's
  size gives C a third of its motion.
- Rule 6, art. 51:

> "Sextò, si corpus C quiescens esset accuratissimè æquale corpori B..."

C at rest and equal: B
  rebounds with three quarters of its speed, and C takes one quarter.
- Rule 7, art. 52:

> "Denique, si B & C versus eandem partem moverentur..."

B behind a larger C ("essetque C majus quàm
  B"), both moving one way, B catching it. If the excess of B's speed over C's is greater than the excess of C's size
  over B's. B gives C as much motion as makes both move on together at one speed (7i). If it is less, B rebounds with
  all its motion and C goes on (7ii). Descartes reckons the excesses as ratios.

With C twice B's size, if B "non
  moveretur duplo celeriùs quàm C", it does not push C and rebounds. If "magis quàm duplo celeriùs", it pushes C. In his
  example B has 5 degrees of speed and C has 2: B gives up 2 degrees, which make 1 degree in C, and both go on at 3.

#### Where the text stops, and what the scene adds

Three cases lie at the edge of the text, and the code follows it in each.

Rule 3 is head on (art. 46's setting); the overtaking of equal bodies falls under no rule. Rules 1 to 3 cover two bodies
head on when their speeds are equal or their sizes are. Two bodies of unequal sizes meeting head on at unequal speeds
have no outcome in the seven rules, and the scene refuses them, naming A4.16.

At the tie of rule 7, B is exactly twice as fast as a C twice its size. The general statement compares a greater and a
lesser excess and says nothing of equal ones. The example sets "non duplo celeriùs" (B does not move twice as fast)
against "magis quàm duplo" (B moves more than twice as fast). The tie is not more than twice, and falls on the side
where B does not push C. The scene takes that reading: B rebounds with all its motion and C goes on (7ii). The preset's
ninth pair, `Rule 7, the tie`, runs it.

Art. 52 states rule 7 for C larger than B. For C smaller than B, or equal to it, both moving one way, the text has no
rule.

The scene extends rule 7 by the reasoning of rule 5, where a smaller body at rest is always carried along. B
carries C, and both go on at the common speed $(m_B u_B + m_C u_C)/(m_B + m_C)$, the quantity of motion kept. This is an
extension beyond the text. The engine names it `7i, extended`. The preset has no pair of this kind.

#### The check

A4.16 withdraws the vector momentum and the energy, and `Scene.laws()` names each one. Its check is on Descartes's
quantity of motion, $\Sigma  m |u|$, on the line of `Scene._collide`, and not on the vector momentum. The interactions
check skips a Descartes collision's impulses, which are no pair (`simulation/interactions.py`).

#### Huygens, Wallis and Wren against rule 4

Christiaan Huygens drafted *De motu corporum ex percussione* from 1656. It appeared after his death, in his *Opuscula
posthuma* (Leiden, 1703), and it appears in his *Œuvres complètes*, vol. XVI (1929)
(<https://archive.org/details/oeuvrescompltesd16huyg>). Its Proposition III reads "Corpus quamlibet magnum a quamlibet
exiguo corpore & qualicunque celeritate impacto movetur".

In words: a smaller body moves a body of any size, striking it at any speed (pp. 38 to 39). The editors' note there
calls it a refutation of Descartes's fourth rule, and quotes art. 49. Proposition VI states that the quantity of motion
of two bodies, taken together, does not always stay the same after a collision as before. It may increase or diminish
(pp. 48 to 49). Proposition XI states that the sum of each body's size times the square of its speed is the same before
and after (pp. 72 to 73).

Huygens's rules reached the Royal Society in January 1669, after the Society's call for the laws of motion. The
*Philosophical Transactions* 4 (1669) printed them in Latin, pp. 925 to 928
(<https://archive.org/details/jstor-100993>). His third rule is Proposition III. His fifth: the quantity of motion of
two bodies may increase or decrease by their collision. But the same quantity always remains toward the same side, once
one subtracts the quantity of the contrary motion. That quantity is the vector momentum.

His sixth is the sum of size times speed squared. The same paper adds that the common centre of gravity of two, three or
more bodies moves on uniformly in a straight line. This holds before and after their collision. John Wallis's rules
(dated 15 November 1668) and Christopher Wren's law (17 December 1668) are in the *Philosophical Transactions* 3 (1668),
pp. 864 to 868 (<https://archive.org/details/jstor-101321>). Wallis's ninth proposition has a weight P at speed C strike
a weight m P at rest and free to move. Both go on at C/(1 + m): the body at rest moves, whatever its size.

The rules in the two papers do not name Descartes. The Society's call, printed with Huygens's rules, lists him among the
authors whose views on motion the Society wants to gather.

#### The runs

The preset [Descartes's rules of impact](preset:DESCARTES_RULES_OF_IMPACT) (`simulation/presets/universes.py`) has nine
pairs on separate lines and shows that Descartes's quantity of motion stays constant in all nine. The vector momentum
stays constant in three. The table gives each pair's velocities after the collision under Descartes's law and under our
pair law (the same bodies, the bend undone). It gives the vector momentum $\Sigma  m u$ and the quantity of motion
$\Sigma  m |u|$ before and after, from the runs at 0.3 s (step 0.1 ms):

| Rule | Descartes after (m/s) | Newton after (m/s) | $\Sigma  m u$, Descartes | $\Sigma  m u$, Newton | Σ m $\lvert u\rvert$, Descartes | Σ m $\lvert u\rvert$, Newton |
|---|---|---|---|---|---|---|
| 1 | −2, +2 | −2, +2 | $0 \to  0$ | $0 \to  0$ | $4 \to  4$ | $4 \to  4$ |
| 2 | +2, +2 | −0.6667, +3.3333 | $+2 \to  +6$ | $+2 \to  +2$ | $6 \to  6$ | $6 \to  4.6667$ |
| 3 | −5, −5 | −6, +4 | $-2 \to  -10$ | $-2 \to  -2$ | $10 \to  10$ | $10 \to  10$ |
| 4 | −3, 0 | −1, +2 | $+3 \to  -3$ | $+3 \to  +3$ | $3 \to  3$ | $3 \to  5$ |
| 5 | +2, +2 | +1, +4 | $+6 \to  +6$ | $+6 \to  +6$ | $6 \to  6$ | $6 \to  6$ |
| 6 | −3, +1 | 0, +4 | $+4 \to  -2$ | $+4 \to  +4$ | $4 \to  4$ | $4 \to  4$ |
| 7i | +3, +3 | +1, +4 | $+9 \to  +9$ | $+9 \to  +9$ | $9 \to  9$ | $9 \to  9$ |
| 7ii | −3, +2 | +1.6667, +2.6667 | $+7 \to  +1$ | $+7 \to  +7$ | $7 \to  7$ | $7 \to  7$ |
| 7, the tie | −4, +2 | +1.3333, +3.3333 | $+8 \to  0$ | $+8 \to  +8$ | $8 \to  8$ | $8 \to  8$ |

The quantity of motion stays constant in every Descartes row, to $10^{-9}$. The vector momentum in rules 1, 5 and 7i
only. It changes sign in rules 4 and 6, grows fivefold in rule 3, triples in rule 2, and falls to 0 at the tie. Our law
keeps the momentum in every row. It keeps the quantity of motion in seven rows, loses it in rule 2 and gains it in rule
4. Rule 4 is the row that Huygens's Proposition III and Wallis's ninth proposition contradict: the struck body does not
move.

#### Left out

The extension of rule 7 to a C no larger than B is in the engine and not in the preset. The scene refuses a head-on
meeting of unequal sizes at unequal speeds. The scene refuses collisions of shapes at Tier 7's contact points with
A4.16, and it refuses Einstein's collisions.

## Reference

### Scope

#### In

A body's momentum, $p = m v, a$ vector in kg m/s. The impulse of a constant force acting for a time, $J = F \Delta{}t$,
which is the momentum it adds. The conservation of momentum in an isolated system. Two bodies with a radius that touch
while closing collide in an instant. They collide elastically, keeping momentum and kinetic energy, or sticking, keeping
momentum and losing kinetic energy. Collisions in one, two and three axes, and one after another.

Forbidden at this tier (spec, Tier 4). Rotation, angular momentum and torque: a collision changes only linear
velocities. A body's shape: the radius is a placeholder that says only whether two bodies touch. Friction at the
contact.

#### Trigger to leave

Two discs colliding off centre with the cloth gripping at the contact. The struck ball spins, and momentum alone cannot
say how fast (`tests/test_tier4_spinning_disc.py`, see *The trigger to leave*).

### The mathematics

#### Momentum and the newton second

A body's momentum is its mass times its velocity, $p = m v (A4.1)$. It is a vector with the velocity's direction. Its
unit is the kilogram metre per second, which is also the newton second: a newton is
$a \mathrm{kg} \mathrm{m}/\mathrm{s}^2$, so N s = kg m/s (`NEWTON_SECOND`). A 20 kg cart at 3 m/s carries (60, 0) kg
m/s. The total momentum of several bodies is the vector sum of theirs.

#### Impulse

A force F acting for a time $\Delta{}t$ gives an impulse $J = F \Delta{}t (A4.2)$. Newton's second law,
$F = m a = m \Delta{}v/\Delta{}t$ for a constant force, says that the impulse is the change of momentum:
$J = m \Delta{}v = \Delta{}p. A$ sled of 20 kg pushed with 200 N for 2 s receives 400 N s and goes on at 20 m/s
([An impulse moves a sled](preset:SLED_PUSH)). A puck struck sideways with 340 N for 5 ms receives 1.7 N s sideways and
changes direction by 45°, its forward motion untouched ([A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS)).

#### When two bodies collide

Two bodies with radii $r_1$ and $r_2$ touch when the distance between their centres is no more than $r_1 + r_2 (A4.4)$.
The engine compares squares, $|x_1 - x_2|^2 \le  (r_1 + r_2)^2$, and needs no square root. They are closing when the
distance between them is shrinking: $(v_1 - v_2) \cdot  (x_1 - x_2) < 0 (A4.5)$. Bodies that touch while parting do not
collide, so two gliders pushed apart from touching leave freely
([Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART)).

Two points can push on each other only along the line through them. So a collision changes each velocity only along the
unit vector $n = (x_2 - x_1)/|x_2 - x_1|$, and the components across it stay as they were (A4.5).

#### The elastic collision

In an elastic collision the momentum and the kinetic energy both stay constant (A4.6). Along n the collision is
one-dimensional. Write $u_1$ and $u_2$ for the two velocities' components along n. Keeping $m_1u_1 + m_2u_2$ and
$\frac{1}{2}m_1u_1^2 + \frac{1}{2}m_2u_2^2$ gives two equations in the two components after the collision. Besides the
trivial solution, nothing happening, they have one other:

$u_1$' $= ((m_1 - m_2)u_1 + 2m_2u_2)/(m_1 + m_2), u_2$'

$$
= ((m_2 - m_1)u_2 + 2m_1u_1)/(m_1 + m_2).
$$

The engine writes it as one vector formula, $v_1$'

$$
= v_1 - (2m_2/(m_1 + m_2)) ((v_1 - v_2) \cdot  n) n,
$$

and its mirror $v_2$'

$$
= v_2 + (2m_1/(m_1 + m_2)) ((v_1 - v_2) \cdot  n) n
$$

for the second body, with $n = d/|d|$ and $d = x_1 - x_2$ made once, with its range (`collisions.line_of_centres`,
`collisions.elastic`; re-opening 4). Three cases follow:

- Equal masses exchange their velocity components along the line. Head on, the striker stops and the struck body takes
  its velocity ([The stop shot](preset:STOP_SHOT), [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE),
  [Momentum handed down a row](preset:ROW_OF_BALLS)).
- A heavy striker goes on; a light one comes back. A 6 kg ball at 5 m/s leaves a 1.5 kg pin at 8 m/s and goes on at 3
  m/s ([A bowling ball and a pin](preset:BOWLING)). A 0.06 kg tennis ball at 10 m/s comes back from a 0.54 kg basketball
  at 8 m/s ([A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL)).
- Equal masses meeting off centre, one at rest, leave at right angles. With $p_1 = p_1$' $+ p_2$' and
  $|p_1|^2 = |p_1$'|² $+ |p_2$'|² for equal masses. The cross term $2 p_1$' $\cdot  p_2$' must vanish
  ([A cut shot](preset:CUT_SHOT), and in three axes [A collision in space](preset:COLLISION_IN_SPACE)). With unequal
  masses the angle is less than a right angle when the striker is heavier
  ([Glancing pucks of unequal mass](preset:GLANCING_PUCKS)).

#### The sticking collision

Bodies that stick share one velocity, which momentum fixes: v' $= (m_1v_1 + m_2v_2)/(m_1 + m_2) (A4.7)$. The kinetic
energy lost is $\frac{1}{2} \mu  |v_1 - v_2|^2$, with $\mu  = m_1m_2/(m_1 + m_2)$, the reduced mass. It depends only on
the speed of closing. 2 kg at 3 m/s sticking to 1 kg at rest go on at 2 m/s. In that case 9 J of kinetic energy becomes
6 J ([Gliders that stick](preset:GLIDERS_STICK)). A runner and a tackler with equal and opposite momenta stop dead, all
1050 J lost ([A head-on tackle](preset:TACKLE)). Momentum is a vector, so a crash at a crossroads slides off at the
angle the two momenta set ([A crash at a crossroads](preset:CROSSROADS)).

Every formula is the engine's arithmetic on quantities with ranges. So every velocity after a collision carries its
range. Every check of what stays constant is an agreement of ranges.

#### A body that sheds mass

The lesson's section 5 derives the parcel's step, $v' = v - (\Delta{}m/\mathrm{m}) u$, its limit
$m \mathrm{d}v/\mathrm{d}t = u \mathrm{d}m/\mathrm{d}t + F$, and the bracket $L \le  \ln (m_0/m_N) \le  R$. Here are the
step as the engine takes it, the error of the motion between parcels, the continuous rocket's place, and staging.

The engine's step. In a step of length h the burning stage plans a parcel $\Delta{}m$ = ṁ h, or the propellant left if
that is less. So a burn ends on a step (A4.15).

For that step the body carries the force $T = (\Delta{}m/h) c d$ beside
its weight. Forward Euler gives it $v_(k+1) = v_k + (T + m_k g) h/m_k = v_k + (\Delta{}m/m_k) c d + g h$. It is the
parcel's exact momentum balance with $u = -c d$, and the field's impulse. After the step the body is lighter by Δm
(`rocket.lightened`).

The calculator starts a new stretch of constant acceleration from its own state (A0.32). Over a run the engine's speed
gain is c L exactly, L the left sum.

The motion between parcels. The calculator follows the stepped body with a constant acceleration $a_k = (T + m_k g)/m_k$
through each step. The continuous rocket's acceleration along d is ṁ $c/m(t)$, with $m(t)$ falling through the step. At
a time t in step k, the stepped gain since the start is $c (L_(k-1)$ + ṁ $(t - t_k)/m_k)$ and the continuous one is
$c (\ln (m_0/m_k) + \ln (m_k/m(t)))$. Each step's piece obeys ṁ$(t - t_k)/m_k \le  \ln (m_k/m(t)) \le$
ṁ$(t - t_k)/m(t) \le$ ṁ$(t - t_k)/m_(k+1)$, the bracket's inequality on the part of the interval swept, so

$$
0 \le  (v_c(t) - v_k(t)) \cdot  d \le  c (R_k - L_k),
$$

$R_k$ and $L_k$ the sums through step k, and the gap only grows. Integrating over the burn, the places differ along d by
at most c t (R − L). The field's part is the same in both under a uniform field, so these bounds are the whole error. In
[Tsiolkovsky's rockets of 1903](preset:TSIOLKOVSKY_1903), for $M_1/M = 1, R - L = 1.25 \times  10^{-4}$ at the end and
$c (R - L) = 0.71 \mathrm{m}/\mathrm{s}$.

The continuous rocket's place. For a constant flow, write $\mu  = m(t)/m_0 = 1$ − ṁ $t/m_0$. In a uniform field g,

$v(t) = v_0 + g t + u \ln  \mu, x(t) = x_0 + v_0 t + g t^2/2 + (m_0$/ṁ)$(\mu  - 1 - \mu  \ln  \mu) u$.

The place integrates $\ln  \mu$: with $w = 1 - k s$ and k =
ṁ$/m_0, \int_0^t \ln (1 - k s) \mathrm{d}s = (1/k) \int_\mu^1 \ln  w$ dw
$= (1/k) [w \ln  w - w]_\mu^1 = (1/k)(\mu  - 1 - \mu  \ln  \mu)$. For a short time, $\mu  \approx  1 - k t$ and
$\mu  - 1 - \mu  \ln  \mu  \approx  -k^2 t^2/2$, so the term is −(ṁ$/m_0) u t^2/2 = (T/m_0) t^2/2$: the fixed-mass
rocket's start. `rockets.burn_state` gives both, by Tier 9's log as a range.

Staging. A stage of dry mass $m_s$ let go at the velocity v leaves the rest of mass $m - m_s$ at v too
(`rocket.dropped`, A4.14): $m v = (m - m_s) v + m_s v$. The centre of mass, both at one place, stays there. No kinetic
energy changes. It is Tier 4's sticking collision run backward. With the full mass $m_0$, the first stage's propellant
$P_1$ and structure $S_1$, and P the whole propellant, two stages and one differ by

$$
\Delta{}v_2 - \Delta{}v_1 = c \ln [(m_0 - P)(m_0 - P_1 - S_1) / ((m_0 - P_1)(m_0 - P - S_1))],
$$

and with $a = m_0 - P, b = m_0 - P_1$ the ratio $a(b - S_1)/(b(a - S_1))$ exceeds 1 exactly when $P_1 < P$: whenever the
upper stage carries any propellant, dropping the lower stage's structure gains speed.

The gravity loss. With u fixed, integrating $m \mathrm{d}v/\mathrm{d}t = u \mathrm{d}m/\mathrm{d}t + m g(r)$ gives
$v(t_b) = v_0 + c \ln (m_0/m_1) d + \int_0^t_b g \mathrm{d}t$. Above a planet of radius $R, g(y) = g_0 R^2/(R + y)^2$,
and since $1/(1 + x)^2 \ge  1 - 2x$ for $x \ge  0, g_0 (1 - 2y/R) \le  g(y) \le  g_0$: the loss lies between
$g_0 t_b - (2 g_0/R) \int_0^t_b y \mathrm{d}t$ and $g_0 t_b$.

### The physics

#### What the tier adds

##### Momentum is conserved in an isolated system

Every force between two bodies comes as an equal and opposite pair (Tier 2's third law). So it changes their two momenta
by equal and opposite amounts in every instant. Their sum not at all (A4.3). A collision is such a pair of forces, brief
and strong. So it only moves momentum between the two bodies.

Four pucks on an air table collide four times and keep
their total momentum, (0.2, 0.25) kg m/s, through all of them. Preset: [Four pucks on an air table](preset:AIR_TABLE).

##### A force from outside changes the total by its impulse

Two balls thrown at each other on the Earth keep their momentum in the collision. The Earth's pull takes 7.856 N s of
upward momentum from the pair every second, before and after
([Balls thrown at each other](preset:THROWN_AT_EACH_OTHER)).

##### Kinetic energy is kept only in an elastic collision

Momentum alone fixes the outcome of a sticking collision and leaves an elastic one with a free choice, which the kinetic
energy then fixes. Real collisions lie between the two, and the share they keep (the coefficient of restitution) is Tier
7's. Tier 3's energy diagnostic sees the loss in a sticking collision: the kinetic energy before and after do not
overlap.

##### The centre of mass moves steadily

The total momentum over the total mass is the velocity of the centre of mass. In an isolated system it never changes.
Seen from a frame moving with it, two equal gliders approach at ±2 m/s and leave at ∓2 m/s, each bouncing straight back.

#### Momentum from the third law, for any number of bodies

For bodies $k = 1, \ldots, n$ of fixed masses. Write the net force on body k as its external force plus the pushes of
the others. Here $F_k = F_k^{\mathrm{ext}} + \Sigma_{j\ne{}k} F_{jk}$, where $F_{jk}$ is the push of j on k. Summing the
second laws $m_k \mathrm{d}v_k/\mathrm{d}t = F_k$ over k gives
$\mathrm{d}P/\mathrm{d}t = \Sigma_k F_k^{\mathrm{ext}} + \Sigma_k \Sigma_{j\ne{}k} F_{jk}$. The double sum holds each
unordered pair $\{j, k\}$ twice, as $F_{jk} + F_{kj}$, which is zero by the third law (A2.18). So
$\mathrm{d}P/\mathrm{d}t = \Sigma_k F_k^{\mathrm{ext}}$, {{ref:eq:momentum-rate}}.

Integrating over a collision, which
lasts too short a time for any external force of finite size to give an impulse. The momentum before equals the momentum
after.

#### Momentum from the sameness of space

Let $U(x_1, \ldots, x_n)$ be the potential energy of every force among the bodies, so that $F_k = -\nabla_k U$. If the
laws are the same everywhere, moving every body by one displacement a leaves U unchanged:

$$
U(x_1 + a, \ldots, x_n + a) = U(x_1, \ldots, x_n)
$$

for all a. Differentiating in a at $a = 0$ by the chain rule gives $\Sigma_k \nabla_k U = 0$, so $\Sigma_k F_k = 0$ and
dP/$\mathrm{d}t = 0$. For two bodies U depends on $x_1 - x_2$ alone, so $\nabla_1U = -\nabla_2U$: the third law follows.
A field fixed in space, the planet's pull from a centre that is no body. It depends on the bodies' places themselves,
and moving them changes it. The bodies' momentum is then not kept (`THE_EARTH_RECOILS`, Try).

This is the spatial half of Noether's theorem (Noether, 1918). The temporal half, energy, is Tier 3's.

#### The centre of mass

With $X = \Sigma  m_k x_k / M$, dX/$\mathrm{d}t = \Sigma  m_k v_k / M = P/M$, and {{ref:eq:momentum-rate}} gives
$M d^2X/\mathrm{d}t^2 = \Sigma  F_{\mathrm{external}}$, {{ref:eq:centre-of-mass}}. In MUNCHHAUSEN the only external
forces are the weights, $m_k g(x_k)$. With g the same at both bodies to a part in $10^6$ the centre falls as one body
does, at g. The place is 2.8 m at the start, (500 × 3 + 80 × 1.55)/580, and the stone's.

#### The elastic collision, solved

Along the line of centres write $u_1, u_2$ before and $u_1', u_2'$ after. Momentum:
$m_1 (u_1 - u_1') = m_2 (u_2' - u_2)$. Kinetic energy:

$$
m_1 (u_1^2 - u_1'^2) = m_2 (u_2'^2 - u_2^2),
$$

which factors as $m_1 (u_1 - u_1')(u_1 + u_1') = m_2 (u_2' - u_2)(u_2' + u_2)$. Dividing the second by the first, where
a collision happens and so $u_1 \ne  u_1'$, gives $u_1 + u_1' = u_2 + u_2'$, that is $u_2' - u_1' = -(u_2 - u_1)$. The
bodies part at the speed they met. With the momentum equation this gives {{ref:eq:elastic}}. The engine writes it as one
vector formula,

$$
v_1' = v_1 - (2 m_2/(m_1 + m_2)) ((v_1 - v_2) \cdot  n) n
$$

with $n = d/|d|$ and $d = x_1 - x_2$, and its mirror for the second body: $(v_1 - v_2) \cdot  n$ is $u_1 - u_2$, and
$2 m_2 (u_1 - u_2)/(m_1 + m_2)$ is $u_1 - u_1'$ by {{ref:eq:elastic}} (`collisions.elastic`).

#### Two balls stacked

With $M = 0.6 \mathrm{kg}$ moving up at v and $m = 0.0027 \mathrm{kg}$ moving down at v, {{ref:eq:elastic}} gives the
light ball

$$
u' = ((m - M)(-v) + 2 M v)/(M + m) = v (3M - m)/(M + m) = 2.98208 v
$$

and the heavy one $v (M - 3\mathrm{m})/(M + m) = 0.98208 v$. As $m/M \to  0$ the factor tends to 3: in the heavy ball's
frame the light one arrives at 2v and leaves at 2v. The heavy ball moves at v. The light ball climbs
$u'^2/2\mathrm{g}, 2.98208^2 = 8.89$ times as high as it fell. With the speeds the run reached, 4.43187 m/s up and
4.43383 m/s down, the formula gives 13.2181 m/s.

#### Descartes's rules, computed

Descartes's rules for two equal bodies B and C (*Principia Philosophiae*, Part II): rule 1, equal speeds head on, both
rebound. Rule 3, unequal speeds head on, both go the faster's way, the faster handing on half the difference. So both
move at the mean speed. Rule 6, C at rest, B rebounds with ¾ of its speed and C leaves with ¼. Rule 7, C ahead and
slower, B hands on enough for both to move at the mean.

Each keeps the sum of sizes times speeds. With equal masses and the striker's momentum p, Newton's first case, B at
rest, gives under rule 6 the changes $-\frac{3}{4}p - p = -1.75 p$ and +0.25 p: an imbalance of −1.5. The second, 12
against 6 parts, gives under rule 3 both at 9 parts the striker's way: changes −3 and +15, an imbalance of $+12/12 = 1$.
The third, 14 overtaking 5, gives under rule 7 both at 9.5: changes −4.5 and +4.5, an imbalance of 0. Against Newton's 0
± 0.018 these lie

$$
(1.5 - 0)/0.018042 = 83.1\sigma, 55.4\sigma
$$

and $0\sigma$ away (A0.40, `simulation.data.compare`).

#### The ball and the Earth

The ball and the Earth pull each other with $G M m/r^2$ along the line between them, equal and opposite (A2.18). With G
= 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻² (CODATA $2018), M = 5.9722 \times  10^{24} \mathrm{kg}$ and $r = 6 371 018.8 \mathrm{m}$
at the start. The ball's acceleration is $9.82024 \mathrm{m}/\mathrm{s}^2$ and the Earth's m/M of it,
$1.644 \times  10^{-24} \mathrm{m}/\mathrm{s}^2$. The ball falls 10 m in $\sqrt{20/9.82024} = 1.42710 \mathrm{s}$. The
Earth rises by $10 \mathrm{m} \times  m/M = 1.67 \times  10^{-24} \mathrm{m}$ in the same time, its centre of mass and
the ball's together staying put.

##### A collision with a negative mass

Bend A2.2 so that a mass may be negative. The elastic formulas still follow from momentum and energy, with the total
mass $m_1 + m_2$ in their denominator. In [A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION) a −1
kg body at 1 m/s strikes 2 kg at rest. Both move off along −x, at 3 m/s and 2 m/s, the momentum −1 kg m/s and the energy
−0.5 J kept. The contact's impulse pulls the two together.

Masses that sum to zero have no outcome: the momentum gives $v_1 - v_2 = u_1 - u_2$ and the energy
$v_1 - v_2 = -(u_1 - u_2)$. The closed form refuses the pair (A2.2).

### The simulation

#### Bodies with a radius

A body with a mass may be given a radius, a length, chosen before a run (A4.8). In code `add_body(..., radius=)` or
`set_radius`, in the sandbox the Inspector's Radius field, blank for a point. The views draw it at its true size.

The scene chooses how bodies collide before a run (A4.8). `set_collisions(None)` lets them pass through each other as at
the tiers before (A4.12); `"elastic"`; or `"stick"`. In the sandbox it is the scene toolbar's *Bodies pass through*,
*Collide elastically* or *Collide and stick*.

After each step the scene checks every pair of bodies with a radius. A pair that touches while closing collides there
and then by the closed form, pair after pair (A4.9). 

The true moment of first contact lies within the step. In the stop
shot, stepped every 0.1 ms. The balls first touch at 0.2215 s and the scene finds them touching at 0.2216 s, 0.2 mm
nearer than at first touch. Where the line of centres matters, that lag turns it slightly. In the glancing pucks,
stepped every 10 µs, the light puck leaves at (4.7978, 3.6006) m/s against the first-touch answer of (4.8, 3.6). We
choose the step sizes of the presets so the lag is a fraction of a millimetre.

Each body's calculator starts a new stretch from its new velocity. We check every later step against it as before.

The engine checks and logs every collision (A4.10): when, which two bodies, how, both velocities before and after. The
pair's momentum and kinetic energy before and after. The log says whether each stayed constant. The step fails unless
momentum stays constant, and kinetic energy too in an elastic collision. A collision sets the velocity in an instant, as
an edit by hand does. So a watch starts over from it and the work account starts over too (A4.11).

The readings (`simulation/readings.py`): `collision_rows(scene)`, the log as plain data. Each body's `momentum` in the
snapshot. `system(scene)` takes the bodies with a mass as one system, their total momentum and energy beside their start
and whether each stays constant.

The sandbox gains the toolbar's collision choice, the Inspector's Radius and Momentum, a momentum column in the
Readings, the system's line beneath the clock. The Collisions tab, which lists every collision with its verdicts. Help >
About Tier 4 says how to use them.

The presets (`simulation/presets/tier4.py`), each built by the Scene's public calls alone, each with an explainer whose
code builds the very same scene:

1. [The stop shot](preset:STOP_SHOT): the spec's first scenario, equal masses exchanging velocities
2. [Balls that pass through](preset:PASSING_THROUGH): the stop shot with collisions off
3. [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE)
4. [A bowling ball and a pin](preset:BOWLING)
5. [A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL)
6. [Gliders that stick](preset:GLIDERS_STICK): the spec's second scenario
7. [A rear-end collision](preset:REAR_END)
8. [A head-on tackle](preset:TACKLE)
9. [A crash at a crossroads](preset:CROSSROADS)
10. [A cut shot](preset:CUT_SHOT): the spec's third scenario
11. [Glancing pucks of unequal mass](preset:GLANCING_PUCKS)
12. [A collision in space](preset:COLLISION_IN_SPACE): three axes
13. [Momentum handed down a row](preset:ROW_OF_BALLS)
14. [Four pucks on an air table](preset:AIR_TABLE)
15. [An impulse moves a sled](preset:SLED_PUSH)
16. [A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS)
17. [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART)
18. [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER)

The thought experiments (`simulation/presets/tier4_thought.py`), each a law tested, bent or set against a measurement:

19. [The Earth rises to meet a falling ball](preset:THE_EARTH_RECOILS): momentum kept by a pair, the Earth a body of the
    scene
20. [Two balls in, two balls out](preset:CRADLE_TWO_IN_TWO_OUT): Newton's cradle laid flat, momentum and energy deciding
    how many leave
21. [A ping-pong ball on a basketball](preset:STACKED_BALL_DROP). A heavy ball strikes a light one. The light one leaves
    at nearly three times the speed
22. [An astronaut throws her wrench](preset:ASTRONAUT_THROWS_A_WRENCH): momentum bought by throwing some away
23. [Baron Munchhausen heaves his horse up](preset:MUNCHHAUSEN): no internal push moves the centre of mass
24. [Newton's pendulum collisions](preset:NEWTONS_PENDULUM_COLLISIONS): the Principia's three cases, Newton's rule and
    Descartes's beside Newton's measurement

The alternate universe (`simulation/presets/universes.py`, `docs/notes/UNIVERSES.md`):

25. [Collisions that break momentum](preset:MOMENTUM_FROM_NOWHERE): A4.3 bent, the cue ball taking back half the impulse
    it gives

#### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| Equal masses head on, one at rest: velocities exchanged | the spec's first Tier 4 scenario; A4.6 | [The stop shot](preset:STOP_SHOT) |
| Bodies with a radius that do not collide | A4.12 | [Balls that pass through](preset:PASSING_THROUGH) |
| Equal masses, both moving, exchange velocities | A4.6 | [Equal gliders exchange velocities](preset:GLIDERS_EXCHANGE) |
| A heavy body strikes a light one at rest | A4.6 | [A bowling ball and a pin](preset:BOWLING) |
| A light body strikes a heavy one and comes back | A4.6 | [A tennis ball bounces off a basketball](preset:TENNIS_AND_BASKETBALL) |
| Bodies that stick; kinetic energy lost and seen to be lost | the spec's second; A4.7 | [Gliders that stick](preset:GLIDERS_STICK) |
| Both moving the same way, sticking | A4.7 | [A rear-end collision](preset:REAR_END) |
| Zero total momentum: everything lost | A4.7 | [A head-on tackle](preset:TACKLE) |
| Momentum kept as a vector in a sticking collision | A4.3, A4.7 | [A crash at a crossroads](preset:CROSSROADS) |
| Equal masses off centre leave at right angles | the spec's third; A4.5, A4.6 | [A cut shot](preset:CUT_SHOT), [A collision in space](preset:COLLISION_IN_SPACE) |
| Unequal masses off centre | A4.5 | [Glancing pucks of unequal mass](preset:GLANCING_PUCKS) |
| A collision in three axes | A4.5 | [A collision in space](preset:COLLISION_IN_SPACE) |
| Collisions one after another | A4.9 | [Momentum handed down a row](preset:ROW_OF_BALLS), [Four pucks on an air table](preset:AIR_TABLE) |
| The total momentum of several bodies kept through several collisions | A4.3 | [Four pucks on an air table](preset:AIR_TABLE) |
| A force's impulse is the change of momentum | A4.2 | [An impulse moves a sled](preset:SLED_PUSH), [A puck struck sideways](preset:PUCK_STRUCK_SIDEWAYS) |
| An internal push keeps the total momentum zero | A4.3 | [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART) |
| Touching bodies that are parting do not collide | A4.5 | [Gliders pushed apart from rest](preset:GLIDERS_PUSHED_APART) |
| A collision in a field: kept in the collision, changed by the field between | A4.2, A4.3 | [Balls thrown at each other](preset:THROWN_AT_EACH_OTHER) |
| A falling ball and the Earth as one isolated system; the same fall in a fixed pull keeps no momentum | Noether (1918); A2.18, A4.3 | [The Earth rises to meet a falling ball](preset:THE_EARTH_RECOILS) |
| Momentum and kinetic energy together fix how many balls leave a row | A4.6, A4.9 | [Two balls in, two balls out](preset:CRADLE_TWO_IN_TWO_OUT) |
| A light body struck head on by a heavy one, in the Earth's real pull | A4.6; Harter (1971) | [A ping-pong ball on a basketball](preset:STACKED_BALL_DROP) |
| Momentum gained by throwing mass away, from rest | A2.15, A4.2, A4.3 | [An astronaut throws her wrench](preset:ASTRONAUT_THROWS_A_WRENCH) |
| An internal push moves the bodies and leaves the centre of mass falling as a stone | A2.18; Raspe (1785) | [Baron Munchhausen heaves his horse up](preset:MUNCHHAUSEN) |
| Collisions whose impulses are no pair: momentum made at each collision, and an energy budget that depends on the frame | A4.3 bent; A0.43; Huygens | [Collisions that break momentum](preset:MOMENTUM_FROM_NOWHERE) |
| A −1 kg body strikes a 2 kg body at rest, elastically: both leave along −x, at 3 and 2 m/s, momentum −1 kg m/s and kinetic energy −0.5 J kept | A2.2 bent; Bondi (1957) | [A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION) |
| Two rules of collision against a measurement: Newton's and Descartes's | Principia, Scholium; Descartes (1644); A0.40 | [Newton's pendulum collisions](preset:NEWTONS_PENDULUM_COLLISIONS) |
| Descartes's seven rules: the quantity of motion kept, the momentum lost | Descartes (1644), Principia philosophiae, Part II, arts. 46 to 52; A4.16 | [Descartes's rules of impact: the quantity of motion kept, the momentum lost](preset:DESCARTES_RULES_OF_IMPACT) |
| The 1668 rules of Huygens and Wren: equal bodies exchange, on the shore and on a boat; speeds inverse to the bodies rebound reversed; a body at rest three times the striker's mass is moved, against Descartes; momentum and vis viva $\Sigma m v^2$ kept, Descartes's $\Sigma m \lvert v\rvert$ changed | the history: the Royal Society's papers of 1668 and 1669 | [Huygens and Wren's hard bodies](preset:HUYGENS_AND_WREN) |
| A 30 g ball at 500.177 m/s (Robins's 1641 feet a second, range 0.1524 m/s, read from simulation/datasets/robins.py) sticks in a 20 kg block: $V = m v / (m + M) = 0.749141 \mathrm{m}/\mathrm{s}$, 99.85% of the energy lost, the swing's chord on 2 m giving v back through momentum alone | the history: Robins's New Principles of Gunnery (1742) | [Robins's ballistic pendulum](preset:ROBINS_PENDULUM) |
| A rocket's speed against its mass ratio: Tsiolkovsky's four rockets of 1903, each run's bracket holding $c \ln (1 + M_1/M)$ | the history: Tsiolkovsky (1903); A4.13 | [Tsiolkovsky's rockets of 1903](preset:TSIOLKOVSKY_1903) |
| Staging: the same propellant and structure in one stage and in two, 779.8 m/s gained by dropping the lower stage | A4.14, A4.15 | [Two stages against one](preset:TWO_STAGES) |
| The same burn in free space and against the Earth's real pull: the gravity loss, a little below $g_0 t_b$ | A4.13; A5.27 | [Gravity loss](preset:GRAVITY_LOSS) |
| Goddard's flight of 16 March 1926 set against its thrust estimate: 40 N cannot fly it, 117 N turning over can, drag estimated | the history: Goddard's diary; A4.15 | [Goddard's first liquid-fuelled flight](preset:GODDARD_1926) |

### Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check
it. The registries in `physics/assumptions/tier4.py` and `simulation/assumptions.py` (`TIER4_ASSUMPTIONS`) are
authoritative. The assumptions of Tiers 0 to 3 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A4.1 | Momentum is mass times velocity | A body's momentum is m v, a vector in N s = kg m/s; it is read from the body after a step, and nothing in a step uses it. Checked by checked_mass and checked_vector in momentum.of for the mass and the velocity; the law m v is the function. | `tier4_momentum.momentum.of`, `tier4_momentum.units` |
| A4.2 | An impulse is the change of momentum | A constant force acting for a time gives an impulse F dt, and that is the momentum it adds to the body. | `tier4_momentum.momentum.impulse` |
| A4.3 | An isolated system keeps its momentum | With no force from outside, the total momentum of the bodies never changes: a collision, and every pair of equal and opposite forces, only moves momentum between them. A collision's reaction, the impulse the first body takes as a multiple of the one it gives, is 1; a scene's universe may bend it to a plain number within 0 and 2 (A0.43), and momentum then changes at each collision, and at each contact point between two moving shapes, where Tier 7's solver gives body a λ times the impulse it gives b. A static body takes no impulse, so its contacts keep λ = 1. Tier 8's friction and joints solve their rows as pairs and refuse a bent λ. | `tier4_momentum.momentum.total_momentum`, `tier4_momentum.collisions.elastic`, `tier4_momentum.collisions.stuck`, `tier4_momentum.collisions.checked_reaction`, `tier7_collision.solver.apply_impulse`, `tier7_collision.impulse.inverse_effective_mass`, `tier7_collision.declared.row`, `tier7_collision.declared.reaction_spread`, `simulation.contacts._checked`, `simulation.scene.Scene._refuse_bent_reaction` |
| A4.4 | A radius says only whether two bodies touch | A body is still a point; its radius is a placeholder for a size, used only to say that two bodies touch when their centres are no farther apart than the sum of their radii, decided on the values the steps reached, as an event is noticed. | `tier4_momentum.collisions.touching` |
| A4.5 | A collision is instant, along the line of centres | Two bodies that touch while closing collide in an instant. Their velocities change along the line through their centres, the only direction two points have; touching bodies that are parting do not collide, and nothing spins. The line has a direction only where the centres are surely apart: its unit normal is made once, its range every direction the places' ranges allow. Where the centres may coincide the line may point anywhere: each component of n is 0 ± 1, and the run goes on, the width of the velocities after showing it. Checked by the widening in line_of_centres where the centres may coincide: n is widened to every direction and no refusal is raised. | `tier4_momentum.collisions.closing`, `tier4_momentum.collisions.line_of_centres`, `tier4_momentum.collisions.elastic` |
| A4.6 | An elastic collision keeps kinetic energy | In an elastic collision both the momentum and the kinetic energy of the two bodies are kept: equal masses meeting head on exchange velocities, and meeting off centre leave at right angles. Checked by the energy check in Scene._collide (A4.10), which runs for elastic collisions only. | `tier4_momentum.collisions.elastic` |
| A4.7 | Bodies that stick lose kinetic energy | Bodies that stick together share one velocity, the total momentum over the total mass; momentum is kept and kinetic energy is lost, as Tier 3's diagnostic shows. Checked by the momentum check in Scene._collide (A4.10); the energy lost is no refusal, and Tier 3's kinetic energy reads it. | `tier4_momentum.collisions.stuck` |
| A4.8 | Radii and collisions are chosen before a run | A body with a mass may have a radius, a length; the scene's bodies pass through each other, collide elastically or stick, as chosen; both are chosen before a run. | `simulation.scene.Scene.set_collisions`, `simulation.scene.Scene.set_radius`, `simulation.scene.Scene.add_body` |
| A4.9 | Contacts are resolved at the end of a step | After each step every pair of bodies with a radius that touch while closing collides there and then, pair after pair, by Tier 4's closed form; the true moment of contact lies within that step. The calculator starts a new stretch for each body from its new velocity, and every step is still checked against it. | `simulation.scene.Scene._collide`, `simulation.scene.Scene._begin_phase` |
| A4.10 | Every contact is checked | Each contact is logged with its bodies' velocities, total momentum and total kinetic energy before and after; the momentum must be kept, and the kinetic energy too if the collision is elastic, or the step fails. Where a bend of A4.3 sets the reaction, the first body's impulse must be minus the reaction times the second's, and an elastic collision's closing speed must reverse whole (A0.43). | `simulation.scene.Scene._collide`, `simulation.scene.Collision`, `simulation.scene._reverses`, `simulation.readings.collision_rows` |
| A4.11 | A collision's velocity is no motion for a watch | The velocity a collision sets is set in an instant: a watch starts over from it, as from an edit by hand, and the work account starts over too. | `simulation.scene.Scene._collide`, `simulation.readings.work_done` |
| A4.12 | A scene that does not collide lets bodies pass | Unless the scene collides its bodies, they pass through each other as at the tiers before, whatever their radii. | `simulation.scene.Scene.set_collisions`, `simulation.scene.Scene._collide` |
| A4.13 | A body sheds mass in parcels, each leaving at the exhaust velocity | A body with an engine throws out its propellant in parcels, one a step, each at the velocity u relative to what remains, and the momentum of body and parcel is kept: v' = v - (dm / m) u, dm at least 0 and below m. The continuous law m dv/dt = u dm/dt + F is the limit of small parcels, and over a run the left and right sums of dm / m hold ln(m_0 / m_1) between them, their gap the error of the parcels' size. The flow is thrown out (mdot at least 0); the thrust is -mdot u, with no pressure term at the nozzle. | `tier4_momentum.rocket.thrust`, `tier4_momentum.rocket.shed`, `tier4_momentum.rocket.lightened`, `tier4_momentum.rocket.log_bracket` |
| A4.14 | A stage drops at one place and one velocity | A stage let go keeps the velocity of the moment, at the body's place: momentum and the centre of mass are kept, and no kinetic energy changes; the push of the separation itself is left out. | `tier4_momentum.rocket.dropped` |
| A4.15 | A rocket's mass changes during a run, by its engine alone | A rocket is a body with stages chosen before a run, each a dry mass, a propellant, a mass flow and an exhaust speed, burning in turn along a thrust direction of length 1. The stage burning throws out one parcel a step, mdot h, the last the propellant left, so a burn ends on a step; the body carries T = (dm / h) c d for that step and is lighter by dm after it, and a spent stage drops its dry mass. No other mass changes during a run (A2.1). The momentum of the exhaust and the dropped stages is booked with the system's; their energy and angular momentum are not, and the laws withdraw those two while a rocket has stages. | `simulation.scene.Scene.set_mass`, `simulation.scene.Scene.add_stage`, `simulation.scene.Scene._burn_rockets`, `simulation.scene.Scene._reset_rockets`, `simulation.scene.Scene.rockets_withheld`, `simulation.rockets._unit` |
| A4.16 | The collision law: the vector momentum is kept | A collision's impulses are a pair, equal and opposite, so the vector momentum is kept (A4.3, A4.10). A scene may bend the law (A0.43): Descartes's seven rules of impact (Principia philosophiae, 1644, Part II, arts. 46 to 52) decide a collision along the line of centres, with the quantity of motion, size times speed, kept and the vector momentum not; a body's motion across that line is kept. Two bodies of unequal sizes head on at unequal speeds have no rule, and the run refuses them. Our universe keeps the pair. | `simulation.scene.Scene._collide`, `simulation.scene._descartes_after`, `simulation.bends._law_admits`, `simulation.bends._law_withholds`, `simulation.interactions._collisions`, `simulation.interactions.check`, `tier4_momentum.descartes.collide` |

### Measured and logged

We read each figure from a run of its preset.

| Run | Measured | Exact |
|---|---|---|
| Stop shot, $\mathrm{d}t = 0.1 \mathrm{ms}$ | collision at 0.2215 s, the touch exact and decided as touching; after, (|x| $\le  4.5e-15, 0)$ and (2 ± 4.4e-15, 0) m/s; momentum and kinetic energy 0.34 kg m/s and 0.34 J, kept | first touch at 0.2215 s; 0 and 2 m/s |
| Bowling, $\mathrm{d}t = 0.1 \mathrm{ms}$ | after, 3 and 8 m/s; kinetic energy 75 J kept within ± 7.2e-14 J | 3 and 8 m/s |
| Gliders that stick | 2 m/s each; kinetic energy 9 J before, 6 J ± 1.7e-15 J after | 2 m/s; 9 J to 6 J |
| Crossroads, $\mathrm{d}t = 1 \mathrm{ms}$ | (8, 6) m/s at 1.799 s; kinetic energy 275 kJ to 125 kJ | (8, 6) m/s; first touch at 1.7988 s |
| Cut shot, $\mathrm{d}t = 10$ µs | (0.72, −0.96) and (1.28, 0.96) m/s, ranges 2.9e-13 | the same; at right angles |
| Glancing pucks, $\mathrm{d}t = 10$ µs | (3.4007, −1.2002) and (4.7978, 3.6006) m/s | (3.4, −1.2) and (4.8, 3.6): the step's contact lag |
| Row of five balls | four collisions at 0.075, 0.15, 0.225, 0.3 s, each touch exact; the struck balls' velocity ranges grow from 2.4e-15 to 1e-14 m/s | 0.075, 0.15, 0.225, 0.3 s |
| Air table, four collisions in 2 s | total momentum (0.2, 0.25) kg m/s, range 2.9e-11 | (0.2, 0.25) kg m/s |
| Balls thrown at each other on the Earth, $\mathrm{d}t = 0.1 \mathrm{ms}$ | at 0.9832 s, after, (0 ± 0.00017, −4.6552 ± 0.029) and (10 ± 0.0005, −4.6552 ± 0.086) m/s; both land at 1.3257 s, the system's momentum (2.000001 ± 0.0002, −6.41493 ± 0.034) kg m/s | (0, −4.6552) and (10, −4.6552) m/s; 1.32559 s; $(2, 4 - 7.856 \times  1.32559) = (2, -6.414) \mathrm{kg} \mathrm{m}/\mathrm{s}$ |

The thought experiments, each read from a run of its preset:

| Run | Measured | Exact or measured |
|---|---|---|
| The Earth recoils, $\mathrm{d}t = 1 \mathrm{ms}$, velocity Verlet | at 1.428 s the ball at −14.0233 ± 0.00095 m/s, the Earth at $2.3481 \times  10^{-24} \pm  1.6 \times  10^{-28} \mathrm{m}/\mathrm{s}$; the pair's momentum $(0, -7 \times  10^{-15} \pm  0.0019) \mathrm{kg} \mathrm{m}/\mathrm{s}$ | landing at 1.42710 s; total momentum 0 |
| Two in, two out, $\mathrm{d}t = 0.1 \mathrm{ms}$ | six collisions from 0.075 to 0.0781 s; Balls 4 and 5 at 1 m/s, Balls 1 to 3 at rest within $2 \times  10^{-14} \mathrm{m}/\mathrm{s}$ | 1 m/s and rest |
| Stacked balls, $\mathrm{d}t = 0.1 \mathrm{ms}$ | the ping-pong ball leaves at 13.2167 ± 0.0020 m/s, tops out at 9.1555 ± 0.0054 m at 1.7973 s | 13.2181 m/s from the speeds at contact; 9.16 m |
| Astronaut and wrench, $\mathrm{d}t = 0.02 \mathrm{s}$ | wrench 10 m/s, astronaut −0.2 m/s; meets the station at 100.12 s, window 100.08 to 100.14 s | 100.1 s |
| Munchhausen, $\mathrm{d}t = 1 \mathrm{ms}$ | at 0.6 s horse 2.43411 ± 0.0022 m, Baron −7.70719 ± 0.01 m, stone 1.03531 ± 0.0029 m; the pair's centre 1.03531 m, falling at 5.89213 m/s | the stone's place and speed |
| Newton's cases, $\mathrm{d}t = 0.2 \mathrm{ms}$ | (0.2, 0.7), (−0.2, 0.8), (0.5, 1.4) m/s, ranges 0.0025 to 0.011 m/s; Newton's imbalance 0 in each, agrees; Descartes's −1.5, +1, 0: $83.1\sigma, 55.4\sigma$, agrees | Newton's pendulums: 0 ± 0.018 (Principia, Scholium) |

The last row's wider ranges come from Euler's declared error on the positions under the field, about 0.5 mm. This leaves
the line of centres uncertain by a few thousandths of a radian. The ranges still hold the exact answer.

### Measured data

Three presets set Tier 4's collisions beside Newton's pendulums (`simulation/datasets/collisions.py`; A0.40). Newton let
pendulums of ten feet swing into one another after descents of 8, 12 and 16 feet. He read each body's motion from the
chord of its arc. He found the changes of motion equal and opposite "without an error of 3 inches" (Principia, 1729, the
Scholium after the Laws). 

Read as a share of the least descent, it bounds $|\Delta{}p_1 + \Delta{}p_2| / |\Delta{}p_1|$
below $3/96 = 1/32$, with no stated confidence. [The stop shot](preset:STOP_SHOT),
[gliders that exchange speeds](preset:GLIDERS_EXCHANGE) and [gliders that stick](preset:GLIDERS_STICK) each give an
imbalance of $10^{-12}$ or less after their collision. Before it, the imbalance is 0: allowed.
[Huygens and Wren's hard bodies](preset:HUYGENS_AND_WREN) gives the same for each of its four pairs,
$2 \times  10^{-12}$ or less.

The same Scholium gives the ratio of the speed two balls part with to the one they met with. Its values are "about 5 to
9" for wool, "almost the same" for steel, "about 15 to 16" for glass. Tier 4's two collision laws give 1 (hard bodies,
the rule of Huygens and Wren, 1669 and 1668) and 0 (bodies that stick). We read each from the run after the collision.


Each preset sets its law beside the nearer of Newton's ratios, glass or wool. Both of Newton's ratios lie between the
two laws, so neither law describes a real ball, and Tier 7's coefficient of restitution takes their place. The verdicts
are undecided: Newton printed his ratios as "about", with no account of their precision
(docs/project/sources/TO_READ.md).

### Deliberately left out

- Rotation, angular momentum, torque, and the spin a glancing blow gives: Tier 6.
- A body's shape: a radius is a placeholder. Discs, boxes and their moments of inertia are Tier 6's; contact between
  shapes is Tier 7's.
- The moment of first contact. The step resolves a contact where it finds it. Finding the time of impact within the
  step. The coefficient of restitution between elastic and sticking, are Tier 7's.
- Collisions with walls or the ground. Nothing stops a body at a place yet (A0.31).
- More than two bodies touching at once: pairs collide one after another within a step, in a fixed order.
- Friction at the contact.
- For a rocket, the model leaves out the nozzle's pressure term $(p_e - p_a) A_e, a$ flow that varies within a stage. It
  also leaves out a steering law beyond a fixed turning rate, the push of a stage's separation, the air's drag. The
  exhaust's energy and angular momentum in the ledger (mission plan R4).

### Departures from the spec

1. No separate `World` container. The spec introduces a `World` holding a list of particles at this tier. The Scene
   already held several bodies on one clock from Tier 0, and it steps and collides them. Tier 5's `World` arrived when
   an integrator had to step every body together.
2. Collisions in the scene. The spec's collision response sets velocities directly from the closed form. The scene does
   exactly that, and also logs and checks every collision (A4.10). So the engine validates a collision as it validates
   an event.
3. The lecture numbers. The spec cites MIT 8.01 Lec. 9–12 for momentum and collisions. The recordings of the Fall 1999
   course put momentum in Lecture 15, collisions in Lecture 16 and impulse in Lecture 17. These notes cite those.

### The trigger to leave

`tests/test_tier4_spinning_disc.py` asks Tier 4 for what it cannot do. A billiard ball strikes an identical ball a
glancing blow. The grip at the contact sets the struck ball spinning. How fast it spins depends on how its mass is
spread about its centre, and Tier 4's bodies are points.

A radius only says whether two of them touch. A collision acts
along the line of centres, and nothing has an orientation, an angular velocity or a moment of inertia. The test asks for
the struck ball's angular velocity and fails, marked as an expected failure, strictly: the lasting record of the limit.
Rotation is Tier 6's.

### Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| Momentum | $p = m v, \mathrm{kg} \mathrm{m}/\mathrm{s}$ | `tier4_momentum.momentum.of` (engine) |
| Impulse | $J = F \Delta{}t = \Delta{}p$ | `tier4_momentum.momentum.impulse` (engine) |
| Isolated system | $\Sigma  m v$ constant | `tier4_momentum.momentum.total_momentum` (engine); `readings.system` (simulation) |
| Touching | $\vert{}x_1 - x_2\vert^2 \le  (r_1 + r_2)^2$ | `tier4_momentum.collisions.touching` (engine) |
| Closing | $(v_1 - v_2) \cdot  (x_1 - x_2) < 0$ | `tier4_momentum.collisions.closing` (engine) |
| Elastic collision | p and $\frac{1}{2} m v^2$ kept, along the line of centres | `tier4_momentum.collisions.elastic` (engine) |
| Sticking collision | v' $= \Sigma  m v / \Sigma  m$ | `tier4_momentum.collisions.stuck` (engine) |
| Collisions in a scene | resolved after each step, logged, checked | `Scene._collide`, `Collision` (simulation); the Collisions tab (sandbox) |
| A radius | a placeholder for a size | `Scene.set_radius` (simulation); the Inspector's Radius (sandbox) |

### Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 15, "Momentum - Conservation of Momentum -
  Center of Mass"; Lecture 16, "Collisions - Elastic and Inelastic - Center of Mass Frame of Reference"; Lecture 17,
  "Impulse - Rockets". The recordings are at archive.org/details/MIT8.01F99, and we quote their titles from that
  listing. <https://archive.org/details/MIT8.01F99>
- R. P. Feynman, R. B. Leighton and M.

  Sands, *The Feynman Lectures on Physics*, Vol. I (1963), Chapter 10, "Conservation of Momentum": the third law summed,
  and Huygens's argument from a moving frame. <https://www.feynmanlectures.caltech.edu/I_10.html>
- Emmy Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen, Math.-Phys. Kl.* (1918), 235–257: each
  symmetry of the laws keeps a quantity, the sameness of space keeping momentum.
  <https://de.wikisource.org/wiki/Invariante_Variationsprobleme>
- R. Descartes, *Principia Philosophiae* (1644), Part II, articles 46–52: the seven rules of collision.
  <https://archive.org/details/ita-bnc-mag-00001403-001>
- C. Huygens, *De motu corporum ex percussione* (written 1656, published 1703): the elastic collision from symmetry and
  the relativity of a moving boat. J. Wallis, C. Wren and C.

  Huygens, papers on the laws of collision, *Phil. Trans. R. Soc.* 3 (1668), 864–868, and 4 (1669), 925–928.
  <https://doi.org/10.1098/rstl.1669.0010>; Wallis and Wren <https://doi.org/10.1098/rstl.1668.0064>
- I. Newton, *Philosophiae Naturalis Principia Mathematica* (1687), the Scholium after the Laws of Motion, translated by
  A. Motte (1729): the pendulum collisions and the restitution of wool and glass (the COLLISIONS dataset).
  <https://archive.org/details/bim_eighteenth-century_principia-english-th_newton-sir-isaac_1729_1>
- E. F. Nichols and G. F. Hull, "The pressure due to radiation", *Phys.

  Rev.* 17 (1903), 26–50: light's momentum measured. <https://doi.org/10.1103/PhysRevSeriesI.17.26>; M. Bell and S. E.
  Green, "On radiometer action and the pressure of radiation", *Proc. Phys.

  Soc.* 45, 320 (1933), read through its abstract <https://doi.org/10.1088/0959-5309/45/2/315>
- W. G. Harter, "Velocity amplification in collision experiments involving superballs", *Am. J. Phys.* 39 (1971),
  656–663; F.

  Herrmann and P. Schmälzle, "Simple explanation of a well-known collision experiment", *Am. J. Phys.* 49 (1981),
  761–764. <https://doi.org/10.1119/1.1986253>; Herrmann and Schmälzle <https://doi.org/10.1119/1.12407>
- R. E. Raspe, *Baron Munchausen's Narrative of his Marvellous Travels and Campaigns in Russia* (1785).
  <https://www.gutenberg.org/ebooks/3154>
- K. E. Tsiolkovsky, "Issledovanie mirovykh prostranstv reaktivnymi priborami" (Exploration of world spaces by reactive
  devices), *Nauchnoe Obozrenie* (1903), no. 5, 45–75: the rocket equation and its table of speeds. We still need to
  read the 1903 scan for the table's digits $(TO_{\mathrm{READ}})$.
- R. H. Goddard, diary for 16 March 1926, Clark University Archives and Special Collections; E. C. Goddard and G.

  E. Pendray (eds.), *The Papers of Robert H. Goddard*, McGraw-Hill (1970), vol. 2 (page $TO_{\mathrm{READ}})$. The
  diary entry as quoted by This Day in Aviation, "16 March 1926". <https://www.thisdayinaviation.com/16-march-1926/>
- MIT 8.01, Fall 1999, Walter Lewin, Lecture 17, "Impulse - Rockets": the rocket equation from momentum, in the course's
  own derivation.

### Re-openings

Tier 4 is closed. We log each change made to it since here, in a commit of its own.

1. A collision's pair, a bend of the universe (2026-10-06, the alternate universes; commit 546943f). The rule that a
   collision's two impulses are equal and opposite (A4.3). We fixed it in the closed forms. The scene's check (A4.10)
   and the pair check (A2.18) hold it too, with no way to bend it.

`collisions.elastic` and `collisions.stuck` now take
   the reaction $\lambda$, the share of its impulse the first body takes back. `collisions.checked_reaction` checks it.
   $\lambda  = 1$ leaves every number of our universe unchanged. `Collision.reaction` and `reaction_kept` record it.

The check on A4.10's line applies the bent rule: the first body's impulse must be $-\lambda$ times the second's.
   `scene.bend("A4.3", λ)` sets it, withdrawing momentum, angular momentum and energy from the laws the scene promises
   (A0.43). Preset: [Collisions that break momentum](preset:MOMENTUM_FROM_NOWHERE). Tier 7's contact points kept the
   pair until re-opening 3.
2. The third law cited at the collisions (2026-10-06; commit 4f23c86). The Tier 2 registry names `collisions.elastic`
   and `collisions.stuck` as enforcing A2.18, the third law. Their lines no longer cited it. Each now cites A2.18 and
   A4.3 on its line. That line makes the second body's impulse the negative of the first's.
3. The reaction reaches Tier 7's contact points (2026-10-07, the alternate universes). The bend of A4.3 reached only
   Tier 4's closed-form collisions. Two moving shapes in contact mode still met as a pair. So the universe's rule stayed
   as ours there, without a word. Tier 7's solver now takes λ (`solver.resolve(..., reaction=...)`). Each point between
   two moving bodies gives body $a \lambda$ times the impulse it gives body b (`apply_impulse`), with K = 1/m_b
   + (r_b × n)²/I_b + λ (1/m_a + (r_a × n)²/I_a) (`inverse_effective_mass`).

   A static body takes no impulse. So a point with one keeps $\lambda  = 1$. An uncertain $\lambda$ widens both bodies'
   velocities to the ends of its range (`declared.reaction_spread`): $j = (1 + e) \mathrm{max}(-u, 0)/K$ falls as
   $\lambda$ grows and $\lambda  j$ rises. So each share's range reaches the ends of $\lambda$. The contact's check
   reads the bend. It promises no law, and an island of moving bodies must change its momentum by
   $(1 - \lambda) \Sigma  j n$, or the step fails (A7.17).

   Tier 8's friction and joints solve their rows as pairs, and refuse a bent $\lambda$. Preset:
   [A glancing hit whose impulses are no pair](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW).
4. The line of centres made once (2026-10-09; the review of
   [A ping-pong ball on a basketball](preset:STACKED_BALL_DROP), merged at 0772025b). `collisions.elastic` wrote
   $v_1' = v_1 - (2m_2/(m_1 + m_2)) ((v_1 - v_2) \cdot  d/d \cdot  d) d$, with $d = x_1 - x_2$ in four places. Range
   arithmetic bounds each operation for every value its operands allow, each operand on its own. So the arithmetic
   counts a quantity used four times as four independent quantities: the dependency problem of interval arithmetic (R.
   E. Moore, R.

   B. Kearfott and M. J. Cloud, *Introduction to Interval Analysis*, SIAM 2009). In the stacked balls d is vertical and
   0.14 m long, each place known to 0.22 mm of Euler's declared error.

   The ping-pong ball left at 13.2181 ± 0.23 m/s and rose to 9.15583 ± 0.31 m. The direction of d, straight up,
   is the same for every length the range allows.

The formula now reads as the theory: we make $n = d/|d|$ once, with its range (`collisions.line_of_centres`). We write
$v_1' = v_1 - (2\lambda{}m_2/(m_1 + \lambda{}m_2)) ((v_1 - v_2) \cdot  n) n, v_2' = v_2 + (2m_1/(m_1 + \lambda{}m_2)) ((v_1 - v_2) \cdot  n) n$,
in Vector operations. The two forms agree for every exact d:

$$
(v_1 - v_2) \cdot  d/(d \cdot  d) d = ((v_1 - v_2) \cdot  d/|d|) d/|d|.
$$

The bound on n. Let $d_0$ be the nominal line, the components' midpoints, $n_0 = d_0/|d_0|$, and $r_i$ each component's
radius, so every d the ranges allow is $d_0 + D$ with $|D_i| \le  r_i$. Split D along $n_0$ and across it:
$a = D \cdot  n_0$ and $D\perp  = D - a n_0$. Then $|a| \le  \Sigma  |n_{0i}| r_i = R$, and the j-th component of
$D\perp  = \Sigma_i (\delta_{ij} - n_{0i} n_{0j}) D_i$ has

$$
|D\perp_j| \le  (1 - n_{0j}^2) r_j + |n_{0j}| \Sigma_i\ne_j |n_{0i}| r_i = P_j,
$$

since $0 \le  1 - n_{0j}^2$ for a unit vector. So $d = (|d_0| + a) n_0 + D\perp$, with $D\perp$ at right angles to $n_0$
and $|d_0| + a \ge  |d_0| - R$. Where $|d_0| - R > 0$ the line keeps to the side of $n_0$ and turns by an angle θ < 90°.
With $\tan  \theta  = |D\perp |/(|d_0| + a) \le  s = |P|/(|d_0| - R), |P|$ the length of the vector of the $P_j$. Its
unit vector is $n = \cos  \theta  n_0 + D\perp /|d|$, so

$$
n_i - n_{0i} = -(1 - \cos  \theta) n_{0i} + D\perp_i/|d|, |n_i - n_{0i}| \le  (s^2/2) |n_{0i}| + P_i/(|d_0| - R),
$$

using 1 − cos θ = 1 − 1/√(1 + tan² θ) ≤ tan² θ/2 (as $1/\sqrt{1 + x} \ge  1 - x/2$ for $x \ge  0)$ and
$|d| \ge  |d_0| - R$. Each $n_{0i}$ is $d_{0i}/|d_0|$, with its rounding's range. We work the bound in the same
arithmetic, rounding every step outward, and add its upper end to $n_{0i}$'s radius (`Vector.widened_by`). So n's range
holds d/|d| for every d the ranges allow. A radius along the line enters only through $|d_0| - R$, which only scales the
turn. A radius across it turns the line, at first order.

Where $|d_0| - R$ may be zero or less the centres may coincide and the line may point anywhere. Each component of n is
then 0 ± 1, which holds every unit vector.

The run goes on, the width of the velocities after the collision showing that
the engine did not know the line (A4.5, amended). Then $(v_1 - v_2) \cdot  n$ and the products with n are each one
operation of the range arithmetic on enclosures. So the velocities' ranges hold the exact velocities for every
$v_1, v_2, x_1, x_2$ the ranges allow. The test `test_the_line_of_centres_holds_every_direction_its_places_allow` checks
it at nine points of a box of d in a plane. Its corners, the middles of its sides and its centre.

In the stacked balls d is (0 exactly, −0.14 m ± 0.22 mm): $R = 0.22 \mathrm{mm}$, every $P_j$ is zero, $s = 0$, and n is
(0, −1) within its rounding. The ping-pong ball now leaves at $13.2181 \pm  7.4 \times  10^{-7} \mathrm{m}/\mathrm{s}$,
the velocities' own ranges carried through, and tops out at 9.15583 ± 0.00088 m, Euler's declared error of the climb.
The event's window narrows from 1.77 to 1.82 s to 1.7975 to 1.7976 s and holds the calculator's 1.79751 s. We ran every
preset of Tiers 4 and 7 to its stop before and after: 47 of the 48 loaded. The break, a Tier 7 preset, fails to load on
`main` at this commit, in `shapes.inertia`, before any collision.

Every midpoint after lies within its range before,
the step counts are the same, and no radius is wider. Fifteen presets' radii narrow, the widest radius of any body's
velocity and place at the stop:

| Preset | velocity, m/s | place, m |
   |---|---|---|
   | Stop shot $| 3.8e-12 \to  1.5e-15 | 1.1e-12 \to  6.2e-14 | |$ Equal gliders exchange velocities $| 3e-12 \to  2.1e-15 | 1.3e-12 \to  1.4e-13 | | A$ bowling ball and a pin $| 7e-12 \to  4.3e-15 | 2.6e-12 \to  3e-13 | | A$ tennis ball bounces off a basketball $| 4.5e-13 \to  1.6e-14 | 1.4e-13 \to  4.8e-14 | | A$ cut shot $| 1.3e-12 \to  2.9e-13 | 2.4e-13 \to  1.4e-13 | |$ Glancing pucks of unequal mass $| 4.4e-12 \to  1e-12 | 7.3e-13 \to  3.9e-13 | | A$ collision in space $| 6.8e-13 \to  2.6e-13 | 3.1e-13 \to  2.6e-13 | |$ Momentum handed down a row $| 7.5e-10 \to  4.8e-15 | 1.5e-10 \to  2.3e-14 | |$ Four pucks on an air table $| 6.7e-10 \to  1.5e-10 | 1e-9 \to  2.2e-10 | |$ Balls thrown at each other $| 0.086 \to  0.086$, narrower in the fourth figure $| 0.03 \to  0.03 | |$ Huygens and Wren's hard bodies $| 1.2e-11 \to  6.7e-15 | 3.3e-12 \to  9.7e-14 | |$ Two balls in, two balls out $| 8.9e-12 \to  1.7e-14 | 2e-12 \to  1.9e-14 | | A$ ping-pong ball on a basketball $| 0.23 \to  1.4e-6 | 0.31 \to  0.00088 | |$ Collisions that break momentum $| 6.2e-12 \to  2.3e-15 | 1.8e-12 \to  5.3e-14 | | A$ negative mass strikes a positive one $| 2.4e-14 \to  2.6e-15 | 6.6e-14 \to  5.1e-14 |$

On a line, or where d is exact, n carries only its rounding. The ranges after a collision are the velocities' own and
the arithmetic's. The row of balls no longer multiplies its range by 13 to 17 at each collision. Where the places'
ranges lie across the line, as for the balls thrown at each other under the pull. The line turns within them and the
ranges stay.

The Tier 7 presets do not change: their collisions are the impulse solver's. The figures quoted for these
presets in this file, the walkthrough, the explainers and the book are those of the run after.

Tier 7's impulse solver makes its own normal, and we do not change it here; `tier7.md` lists what would follow there
under "Deliberately left out".
5. A body that sheds mass (2026-10-10; branch wip/tier4-rocket). A2.1 held every mass fixed. The check on
   `scene.set_mass`'s line enforces it (`a mass is chosen before a run and never changes during it (A2.1)`). A rocket's
   mass falls as it burns: [The model rocket](preset:MODEL_ROCKET) of Tier 2 burned at a fixed mass.

A2.1 now reads that a body with an engine loses the parcels it sheds (A4.13). It also loses the stages it drops (A4.14).
The mass of body and exhaust together stays constant. A2.16's statement and `set_mass`'s refusal cite A4.15 on the line
of the check. It refuses a change of mass during a run by anything but an engine.

   The engine gains `rocket.thrust`, `shed`, `lightened`, `log_bracket` and `dropped`. The scene gains `add_rocket`,
   `add_stage`, `set_thrust_direction` and `set_thrust_turning` (`simulation/rockets.py`, A4.15). The parcels and
   stages' momentum booked in the system's total and in the Laws table. The table withdraws energy and angular momentum
   while a rocket has stages.

Tests: `tests/test_tier4_rocket.py`, `tests/test_tier4_rocket_presets.py`. Presets:
   [Tsiolkovsky's rockets of 1903](preset:TSIOLKOVSKY_1903), [Two stages against one](preset:TWO_STAGES),
   [Gravity loss](preset:GRAVITY_LOSS), [Goddard's first liquid-fuelled flight](preset:GODDARD_1926). The sandbox draws
   each rocket's mass against time in a Mass graph beside Energy.

   Its Rockets page (`viz/rockets_panel.py`) lists each rocket's mass, stage, thrust and speed gained against its
   bracket. It adds a rocket, adds a stage and points a thrust, each by the Scene's own call. The diary's three figures
   for Goddard's flight are statements (`simulation/datasets/goddard.py`), set beside the run on the Evidence page,
   undecided.

The boundary. Tsiolkovsky's logarithm as a range is Tier 9's `log`. Tier 4's engine may not import a later tier. The
engine's rocket needs no logarithm, since its step is the parcel's momentum balance and its bracket is two sums of
quotients. The simulation layer, which may read Tier 9, gives the logarithm beside them.

6. The collision law bendable: Descartes's rules of impact (2026-10-11, the alternate universes, the batch B5 of
   `docs/project/plans/archive/historical_presets.md`). `A4.16`, a choice of `newton` or `descartes`, in
   `simulation/bends.py`. The check on the pair's impulses (`simulation/interactions.py`) skips a Descartes collision,
   which checks its quantity of motion instead. `Scene._collide` takes the rules' outcome on the line of centres and
   checks the quantity of motion (A4.16).

The engine's rules are `physics/momentum/descartes.py`. The sandbox's Universe
   panel lists A4.16 with a choice of newton or descartes, the Scene's own bend. Tier 4's closed form for the pair law
   is unchanged.

7. The logarithm's bracket on positive masses (2026-10-14, the rigour sweep, `docs/notes/rigor/archive/tier2_4_audit.md`
   D5). The bracket $\Sigma  \mathrm{d}m/m_k \le  \ln (m_0/m_N) \le  \Sigma  \mathrm{d}m/m_(k+1)$ rests on 1/m falling
   over each interval $[m_(k+1), m_k]$ within the positive masses (the audit, section 4.5). `rocket.log_bracket` checked
   only the earlier mass of each pair: (2 kg, −1 kg) returned the crossed ends 1.5 and −3. The engine now needs every
   mass in kilograms and surely positive, on a line citing A4.13. Its message names A4.13 and A2.2. The bracket of (2
   kg, 1 kg) still holds ln 2.
8. The collision mass factors with each mass once (2026-10-15, the rigour sweep, G2 and G3, Sprint 10). `elastic` took
   $2 \lambda  m2 / (m1 + \lambda  m2)$ and $2 m1 / (m1 + \lambda  m2)$ and `stuck` took
   $(m1 v1 + \lambda  m2 v2) / (m1 + \lambda  m2)$, each mass twice. Where $\lambda  m2$ is surely nonzero they are now
   $2 / (1 + m1 / (\lambda  m2)), 2 / (1 + \lambda  m2 / m1)$ and $v2 + (v1 - v2) / (1 + \lambda  m2 / m1)$, each mass
   once (section 4.3). Where $\lambda  m2$'s range holds zero the present forms stay.

For $m1 = 1 \pm  0.01 \mathrm{kg}, m2 = 3 \pm  0.01 \mathrm{kg}$. The elastic factor's width fell from 0.025 to about
$0.010 \mathrm{m}/s.$ These presets print the same readings before and after: `STOP_SHOT`, `GLIDERS_STICK`, `REAR_END`
and NEWTONS_PENDULUM_COLLISIONS. Checked by
`tests/test_tier4_momentum.py::test_the_collision_mass_factors_hold_each_mass_once_within_one_point_oh_one_of_the_hull`,
failing on main.
9. The bracket's terms with each mass once (2026-10-15, the rigour sweep, G4, Sprint 11). `log_bracket` wrote each term
   as drop / before and drop / after, so each mass entered twice. The terms are now 1 − after / before and before /
   after − 1 (section 4.5). For (2 ± 0.01 kg, 1 ± 0.01 kg) the lower term's width falls from 0.0250 to 0.0151 and the
   bracket still holds ln 2. `TSIOLKOVSKY_1903`, `TWO_STAGES` and `GODDARD_1926` print the same readings before and
   after. Checked by
   `tests/test_tier4_rocket.py::test_the_bracket_terms_hold_each_mass_once_and_its_lower_term_is_narrower`, failing on
   main.
10. We reverted a contact resolved at the contact moment (sprint 12, D12 and A4.9) on 2026-10-15, after review. The
    velocity after the contact lacked the pull over the rest of the step. Its first-order widening was about four times
    the derived model error. It is to be redone from the amended section 4.4 of
    `docs/notes/rigor/archive/tier2_4_audit.md`.
11. Touching and closing decided on ranges (2026-10-15, the rigour sweep, D7 and A4.4, Sprint 13, partly). `touching`
    and `closing` return "surely", "surely not" or "undecided" from the ranges (`within`, and the range of the dot
    product). The places (0 ± 0.2, 0) m and (1.05, 0) m with radii 0.5 m give "undecided", where main returned False.
    The scene still decides an undecided pair on the nominal values, as main did. We tried the sprint's rule of carrying
    both outcomes.

The hull of the collided and the free velocities fed the next step's decision. So the ranges doubled
    each step (the billiard run overflowed binary64 in its second contact).

    We did not implement subdividing the step. The scene needs the owner's ruling (audit section 7, item 1) before it can carry an undecided contact. Checked by
    `tests/test_tier4_momentum.py::test_touching_and_closing_are_decided_on_ranges_and_an_open_case_says_undecided`.
12. Descartes's rules on quantities (2026-10-15, the rigour sweep, D8 and A4.16, Sprint 14). `descartes.collide`,
    `case`, `quantity_of_motion` and `momentum` take and return quantities (kg, m/s). The scene decides "Equal" against
    the least counts it states with their units (`Scene.set_descartes_least_count(speed, mass)`). The default is a
    thousandth of a metre per second and of a kilogram (owner notes item 79). Two speeds or sizes are equal where their
    difference is at most the count.

Where the ranges leave that open, the scene raises `Undecided`. The fixed
    `SAME = 1e-3` relative tolerance. The nominal `math.isclose` of the quantity of motion, are gone. The scene tests
    Rule 7's tie as equality first.

    So an exact tie gives 7ii on a range that straddles it. The preset `DESCARTES_RULES_OF_IMPACT` prints the same
    nominal values before and after. Its radii grow to the inputs' honest ranges (velocities ±5.7e-13 m/s, where the nominal arithmetic carried ±1.8e-15). Checked by `tests/test_tier4_descartes.py`, the two sprint 14 tests
    failing on main with `TypeError` and `AttributeError`.
13. A contact decided on the ranges. The engine brackets its moment (2026-10-16, the rigour sweep, D7, D12, A4.4 and
    A4.9, Sprints 12 and 13; owner notes item 108). Re-openings 10 and 11 are closed by it. The scene takes each pair by
    `Scene._contact_plan`. 

Surely touching while surely closing, the engine decides the contact. Its moment $\tau$ before the step's end lies
between the shortest and the longest time the depth's range takes to close (`_shortest_time`, `_closing_time`. The
distance r between the centres has $r'' = |u\perp |^2/r + w\cdot{}n$, so the closing speed changes by at most
$|w| + (|u| + |w| S)^2/r_{\mathrm{min}}$ per second over a time S). The engine takes the impulse at $\tau$ on the step's
end velocities (`collisions.step_end_velocities`, audit section 4.4). It moves the places by $\tau  (v^+ - v)$.

    Where the ranges leave it open, the engine re-steps the pair from the step's start at dt/2, dt/4 and on. It uses Euler's sub-steps under the pull over the step, and decides on each sub-step's ranges. The cap: at $h = \mathrm{d}t/2^k$ each
    place gathers Euler's $\frac{1}{2}|a| h^2$ per sub-step, $E/2^k$ over the step with
    $E = \frac{1}{2}(|a_1| + |a_2|) \mathrm{d}t^2$. The inputs' own ranges $\rho_0$ at the step's start do not narrow.

Past K = ⌈$\log_2(E/\rho_0)$⌉ halvings the gap's range lies within a factor two of its floor $\rho_0$, and
    the inputs decide. K is at most 12.

Past the cap the engine brackets the moment on both sides, $\tau$ in [−A, T], A the longest time the gap's range takes
to close. Places that touch exactly, the gap's range within the rounding the steps have gathered $(2^{-52}$ per step of
the places' size). It is an estimate of that rounding. The engine decides them as touching, a labelled estimate (A0.27).
The ranges leave the touch open.

    The reading at the step's end may be early by up to A, under $3 \times  10^{-14} \mathrm{s}$ in the billiard runs. The engine resolves now a contact surely made within the next step. The reading covers both outcomes and the collided
    branch, a proven enclosure from t + A on, carried into the next step (`_take_branches`). The engine reads one that may lie farther ahead as the covering range while the free branch goes on.

A refusal naming A4.4 remains where the centres may coincide. The figures that moved: `STOP_SHOT`, BOWLING, TACKLE,
`GLIDERS_EXCHANGE` and `ROW_OF_BALLS` find their contacts at the exact touch (0.2215, 0.166, 0.3, 0.1 and 0.075 to 0.3
s), one step earlier than main. Main found them a step late on the nominal values and left the places 0.1 to 0.2 mm on.
They lay outside their ranges of $10^{-13} m.$ The engine covers `STACKED_BALL_DROP`'s floor bounce. Its moment within a
window of 0.1001 ms (twice the basketball's 0.22 mm over 4.43 m/s). The basketball leaves at 4.43262 ± 0.00099 m/s, 2 g
times half the window.

    The ping-pong ball at 13.2167 ± 0.0020 m/s, 1.99104 times that, inside the audit's
    $3.91 \times  10^{-3} \mathrm{m}/\mathrm{s}$ for a moment anywhere in the step. Its midpoint fell by
    $1.4 \times  10^{-3} \mathrm{m}/\mathrm{s}$ from 13.2181, where the step's end stood for the contact. `AIR_TABLE`'s
    four oblique contacts carry the turning of the line of centres within the bracket. Puck B leaves at
    $(-0.764704, 0.0588213) \pm  4.5 \times  10^{-6} \mathrm{m}/\mathrm{s}$ where main read
    $(-0.765519, 0.0597238) \pm  7.5 \times  10^{-12} \mathrm{m}/\mathrm{s}, 8 \times  10^{-4} \mathrm{m}/\mathrm{s}$
    away, the model error main left out (audit section 4.4, case 2). Through the chain Puck C ends at ± 0.0024 m/s.
    CROSSROADS's sticking pair ends at ± 1 mm in place, the $\tau  w$ and $\tau  \Delta$ terms. Checked by
    `tests/test_tier4_momentum.py` (the re-stepping, the exact touch and the covered branch) and
    `tests/test_tier4_presets.py::test_the_ping_pong_ball_leaves_at_nearly_three_times_the_speed_of_the_fall`.
14. A contact decided inside the step, before A5.47 refuses its end (2026-12-01,
    `docs/project/plans/archive/contact_in_step.md`). A5.47 (Principia I, Props. 70-73) refused a body falling onto a
    sphere under its pull, collisions on. The refusal came at Verlet's second kick, before the engine decided its
    contact. Newton's cannon's 3 km/s shot stopped at t = 156 s with 0 collisions.

Where A5.47 refuses the World's step
    and the scene collides a pair. `Scene._contact_step` retakes the step from its start under an acceleration held as
    the range [-B, B] on each axis, $B_i = \sum_j G m_j / s_{ij}^2$. Here $s_{ij}$ is the radii's sum for a colliding
    pair. Before the contact, the centres are no nearer. For every other pair, it is $|d_0|/2$. 

Continuity proves it where $|d_0| - |v_i - v_j| T - \tfrac12 (B_i + B_j) T^2 \ge |d_0|/2$ with $T = 2 \Delta t$ (a
covering contact lies within one step ahead). A5.47 kept where that least separation reaches a radius. Since $a(s)$ lies
in the convex range at every $s$ before the contact, $x(t) \in x_0 + v_0 t + \tfrac12 t^2 [-B, B]$ holds exactly.

    The engine does not read the pull inside a radius. The contact plan (re-opening 13) decides on that state unchanged, through
    `Scene._held_pull`. `Collision.places` holds each body's place at the moment of contact,
    $x_0 + v_0 s + \tfrac12 a s^2$ over $s = \Delta t - \tau$. A "stick" joins the pair (`Scene._joined`).

It has one velocity,
    the total momentum at the step's end over the total mass, one acceleration $(m_1 a_1 + m_2 a_2)/(m_1 + m_2)$ from
    every other force. The field omits their mutual pull and its A5.47 check (`Gravitation.by_stuck_pairs`), since on
    each member the pull and the surface's push cancel. The cannon's shot lands at $t \in [156.4874, 156.5019]$ s (RK4
    reference 156.4938 s) at (466 631 ± 23, 6 353 888 ± 20) m, and rests on the surface for 100 s with no refusal.

    With collisions off, A5.47 refuses as before. Left out: a narrower box from the tidal bound $2 G M L/\rho^3$, the
    spin and friction of a glancing stick, a stuck pair parting. Extended (2026-12-01, plan items 6 and 7).

A contact decided after the World's step. The World keeps no start, so it logs each place from the step's end back over
its moment, $x - v\tau + \tfrac12 \tau^2 a$. The film's 6 km/s shot, decided "covering", had logged none. And a joined
World holds its start's ranges in the sensitivity's enclosure, unseeded. Seeding them made 21 inputs and 231 curvatures
a kick, against 2 for a free step (15.5 s a step against 1.1 s under cProfile at t = 158 s). A resting step now takes
the curvatures of a free one.

    The 3 km/s landing is unchanged bit for bit.
