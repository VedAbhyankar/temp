# Tier 8: constraints, friction and a stack that rests

## The question

Three boxes of 1 kg, each 0.4 m wide and 0.2 m tall, stand one on another on a floor on the Earth. They should stand
there for good. Under Tier 7 they do not ([Three stacked boxes drift](preset:THREE_BOX_STACK)). After 0.2 s the top box
has sunk 0.506 mm and tilted 1.207 mrad, and at 0.232 s its ranges can no longer place its outline and the step
refuses (A7.19).

A second scene fails as plainly. A steel block set at rest on a steel slope tilted 30° should stay put: a handbook
gives 0.74 for the coefficient of static friction of mild steel on mild steel, and a block on such a slope stays on any
slope up to atan 0.74 = 36.5°. Tier 7's contact can only push along its normal (A7.5), so the block slides away at
$g \sin  30\circ  = 4.91011 \mathrm{m}/\mathrm{s}^2 ([A$ block slides off a frictionless slope](preset:BLOCK_ON_A_FRICTIONLESS_SLOPE)).

The stack asks for a memory, the slope for a law of friction. Both answers rest on one idea that Tier 7 already used
without naming it.

## A constraint and its row

Tier 7's contact point kept one condition: the two bodies' surfaces may not close at the point. Write the velocities of
an island of bodies as one list w (each body's $v_x, v_y$ and $\omega)$. The speed at which the surfaces close along the normal
n at the point p is a linear function of w:

$$
u = n \cdot  v_b + (r_b \times  n) \omega_b - n \cdot  v_a - (r_a \times  n) \omega_a = J w,
$$

with $r_a = p - x_a$ and $r_b = p - x_b$ the lever arms. The row J holds the coefficients. A contact asks $u \ge  0$ after the
step. A distance joint holding two anchors at a length L asks $u = 0$ along the line between them. A pin holding two
bodies at one point asks $u = 0$ along two directions. Each is a condition J w = target, kept by an impulse $\lambda$ along the
row: the body's velocities change by $\Delta{}w = M^{-1} \mathrm{J}^T \lambda$, where M holds the masses and moments of inertia (A8.4).

Why must the impulse lie along $J^T$? A constraint that keeps $J w = 0$ does no work on any motion it allows. A motion
$\delta{}w$ it allows has $J \delta{}w = 0$, and the work the impulse does on it is $\lambda  (J \delta{}w) = 0$ only when the impulse is $\lambda  J^T$. Any other
direction would push the bodies along a motion the constraint allows, and an ideal pin would wind a wheel up from
nothing. The joints' readings check this: each joint's power, $\lambda$ times its residual over the step, agrees with zero
within $|\lambda | |r| (A8.5)$.

The size of the impulse follows from the row. Applied alone, $\lambda$ changes the rate by $J M^{-1} \mathrm{J}^T \lambda  = K \lambda$, so the impulse that
brings the rate to its target is

λ = (target

$$
- J w) / K, K = 1/m_a + 1/m_b + (r_a \times  n)^2 / I_a + (r_b \times  n)^2 / I_b.
$$

For the floor and the bottom box of the stack, a corner 0.2 m from the centre and $I = m (0.4^2 + 0.2^2) / 12 = 0.016667 \mathrm{kg} \mathrm{m}^2, K = 1 + 0.04 / 0.016667 = 3.4 1/\mathrm{kg}$, the 3.39999 the run prints.

## The contact as a constraint

Tier 7's contact becomes a `ContactConstraint`: one normal row per point of the manifold, whose total impulse never
pulls $(\lambda  \ge  0, A7.6)$, and, where the pair's surfaces have friction, one friction row per point along the tangent $t = (n_y, -n_x)$. The rows of an island are solved by passes, each row in turn brought to its target with its total impulse
clamped (projected Gauss–Seidel, Catto's sequential impulses). With friction zero, no memory and ten passes, the solver
makes Tier 7's operations in Tier 7's order: Tier 7's contact is the limit of Tier 8's (A7.5 is its limit $\mu  = 0)$.

## A memory

A box resting on another needs the same impulse every step: its weight times the step, $m g \mathrm{d}t = 0.00982022 N s$ for a
1 kg box at 1 ms. Tier 7 starts each step's passes from zero. Ten passes of Gauss–Seidel over the stack's six points
close the gap geometrically and leave part of it open. In the first step the floor's corners receive 0.01151 and
0.01297 N s where each needs 0.0147303 N s, and the first corner, solved first, takes less than the second, so the box
turns.

The physical fact is that a resting contact's force persists. Warm starting uses it: each point starts its solve from
the impulse it held at the end of the step before, matched to the same point by the features that made it (the
reference face and the incident corner, Tier 7's re-opening "contact points carry the features that made them"). The
passes then correct a remainder that shrinks step after step (A8.6).

Tier 8 also lets the remembered impulse act as a force through the next step: $F = \lambda  / \mathrm{d}t (A8.10)$. The step's pull and
the contact's push then cancel inside the integrator, and the boxes do not fall first and get pushed back. At the start
of the next solve the force already applied is taken out of the velocities and put back as the warm start along this
step's rows, so that the solve sees each impulse once.

Only a contact that persists carries anything. A contact that begins within the step is an impact: its impulse,
(1 + e) m u for a ball on a floor, restitution included, turns the closing speed around inside that step, and the next
step needs none of it. A point that persists but separates needs no push either, and starts from none (A8.6). It
separates when its rate $u_0$, once the last step's force is taken out, exceeds the range its bodies' declared velocities
give the rate, $|n_x| r(v_x) + |n_y| r(v_y) + |r \times  n| r(\omega)$ for each body. A resting point's $u_0$ is a few 1e-10 m/s
either way, what the passes left undone, and lies within that range from the third step on; its sign means nothing.

Bodies placed touching and at rest begin in contact: their contact began before the first step (A8.6). A contact that
persists is kept across a gap of up to the slop, 1e-5 m, so that a block sliding along a face is not dropped when
rounding lifts it 1e-17 m off the face; the gap is held as it is (the re-opening of Tier 7's narrow phase, A8.6).

## The solve, with a memory

The stack runs under Tier 8's solver with warm starting on ([Three stacked boxes rest](preset:STACK_RESTS)). In the
first step no impulse is remembered and the pull acts alone through the step, so the top box sinks 4.7 micrometres.
From the second step the boxes rest. After one second the top box stands at 0.499994 m, 6 micrometres below its
start, the test's hundredth of a millimetre met with room to spare.

Without the memory the same solver sinks ([Three stacked boxes, solved with no memory](preset:STACK_WITHOUT_MEMORY)):
after 0.2 s the top box stands at 0.499494 m, half a millimetre down, Tier 7's figure.

What breaks without warm starting is plain from the numbers: ten passes from zero deliver about four fifths of each
weight, and the remainder is made up by sinking. More passes help slowly, since Gauss–Seidel gains a fixed fraction a
pass on a stack whose rows couple strongly. A memory gains it once and keeps it.

## The ranges a solve carries

The solve runs on nominal values; the ranges are worked out beside it (A8.8). A velocity after the solve is widened by:

- the ranges it had before, carried through the solve's derivative along its own run, each clamp as it fell;
- what the passes leave undone, closed by one Newton step to the exact solution of the rows that act, $A \mathrm{d}z = -r$ with
  $A = J M^{-1} \mathrm{J}^T$. Where two points and their friction repeat one another, A has no inverse, and the step is taken with
  $A + \delta{}I, \delta  a 1e-9$ share of its largest diagonal entry: the change of velocity it gives is unique in the limit;
- the spread of each row's direction over the geometries the ranges allow, projected by $I - M^{-1} \mathrm{J}^T \mathrm{A}^{-1} J. A$ box resting
  flat on a floor rests at any tilt its range allows, so the rows that act take back the part of the spread they hold;
  only the part no row holds, a sideways push where nothing grips, remains;
- a coefficient's own range, and a sticking point that broke loose within the step, $(\mu_s - \mu_k) P_n$ along its row.

Two lessons came from the stack. A range of 1e-16 carried through the passes as a quantity doubles at each of sixty
updates, the dependency of interval arithmetic, and reached ±1800 N s in two steps; so the passes run on nominal values
and the ranges come from the derivative. And the spread of the rows' directions, declared whole, fed the place's range
back into the next step's spread: the stack's ranges grew until the step refused at 0.295 s. Projected, they stay: the
top box declares ±2.876e-5 m after one second, most of it from the first ten steps, while the passes started from
zero have not yet converged and each carried force is known only to what they left undone (A8.10).

### Why the stack's range stays near 3e-5 m

Decision Q2 kept the stack's nominal demand, the top box within 0.01 mm of 0.5 m for a second. Its range was first held
to caps set on measured values, 3e-5, 4e-5 and 4.2e-5 m, each raised when a run moved past the last. A limit raised
to fit a result checks nothing. The range is now derived from its terms, step by step, and the test checks the run
against the derived value (`engine/tier8_constraints/budget.py`, `tests/test_tier7_stacking.py`).

Follow the top box's height through one step of length dt. Forward Euler moves it by v dt with the velocity of the
step's start, so the velocity's width $w_(n-1)$, declared by the last solve, enters the place as $\mathrm{d}t w_(n-1)$. Euler leaves
out the curve of the path and declares $\frac{1}{2} |a| \mathrm{d}t^2$ for it (A1.7), at the upper end of a's range, since that is how
`widened_by` grows a range. The acceleration $a_n$ is the pull less the carried contact force over the mass. The pull is
known to $g_r = 5.9e-8 \mathrm{m}/\mathrm{s}^2$, the range of the Earth's G M and radius. The carried force is the last impulse over dt,
and it is known to $m (e_(n-1) + e_(n-2)) / \mathrm{d}t$, the residual the passes left in the last two solves (A8.10). So $a_n$
carries the range $g_r + \epsilon_n / \mathrm{d}t$, with $\epsilon_n = e_(n-1) + e_(n-2)$. The planet's pull also varies over the region the
step covers, by $\mathrm{d}g_n$, and the step adds $\frac{1}{2} \mathrm{d}g_n \mathrm{d}t^2 (A5.28)$; $\mathrm{d}g_n$ holds the pull's own range twice, once at each end,
$2 g_r$, and the pull's gradient, at most $2 \mathrm{g} / R = 3.1e-6 \mathrm{s}^{-2}$ on the Earth, over the region's reach, which the
test checks stays under 1 cm at every step: $\mathrm{d}g_n \le  2 g_r + 3.1e-8 \mathrm{m}/\mathrm{s}^2$. The solve then
declares the step's whole error, half the step's change of velocity times dt, and adds what Euler did not already
declare (A8.8). The change of velocity runs from the start's range, $w_(n-1)$, to the solve's, $w_n$. Summed over N steps:

$$
R_N = R_0 + \Sigma_(n=1..N) [ \mathrm{d}t w_(n-1) + \frac{1}{2} (|a_n| + g_r + \epsilon_n / \mathrm{d}t) \mathrm{d}t^2 + \frac{1}{2} \mathrm{d}g_n \mathrm{d}t^2
$$
                        + $\mathrm{max}(\frac{1}{2} (|\Delta{}v_n| + w_n + w_(n-1)) \mathrm{d}t - \frac{1}{2} (|a_n| + g_r + \epsilon_n / \mathrm{d}t) \mathrm{d}t^2, 0) ] + N \rho$,

with $\Delta{}v_n$ the step's nominal change of velocity and $\rho  = 16 \mathrm{ulp}(|y| + 1), 3.6e-15 \mathrm{m}$, the roundings of a step's place,
each at most one unit in the last place. The contact margin, the 1e-5 m a contact may open and still persist, has no
term: it decides which contacts carry their impulse to the next step, and so where the settlings fall, and nothing in
the range depends on it otherwise.

The run gives each term at each step. Over the second, with $\mathrm{d}t = 1 \mathrm{ms}$ and $N = 1000$:

| Term | Sum over the second |
|---|---|
| $\mathrm{d}t w_(n-1)$, the velocity's width carried | 9.606e-6 m |
| $\frac{1}{2} \vert{}a_n\vert  \mathrm{d}t^2$, Euler's error on the nominal acceleration | 9.124e-6 m |
| $\frac{1}{2} \epsilon_n \mathrm{d}t$, the carried force's residual of two steps | 7.374e-6 m |
| $\frac{1}{2} g_r \mathrm{d}t^2$, the pull's own range | 2.98e-11 m |
| $\frac{1}{2} \mathrm{d}g_n \mathrm{d}t^2$, the pull's variation | 7.52e-11 m |
| the solve's widening beyond Euler's | 2.656e-6 m |
| $N \rho$, the roundings | 3.6e-12 m |
| $R_1000$, derived | 2.875989e-5 m |
| the run's range | 2.875987e-5 m |

The derived bound lies above the run by 1.9e-11 m, a ratio of 1.0000007: the run's range is these terms and nothing
else, step by step (the bound holds at each of the 1000 steps).

The first derivation came out below the run, 3.80e-5 m against 4.12e-5 m, and the difference lay in the steps where
the force's range was large. There the engine was wrong. The solve subtracted what Euler had declared as the lower end
of |a|'s range, $|a| - a_r$, and where a's range holds zero that lower end is below zero: at step $3, a = 0.17 \pm  4.0 \mathrm{m}/\mathrm{s}^2$,
and the subtraction added 1.9e-6 m. Euler's step widens the place by the upper end, $(|a| + a_r) \mathrm{d}t^2 / 2$; the solve now
subtracts exactly that (`declared._declared`, A8.8), and the run's range fell from 4.12e-5 m to 2.876e-5 m.

The terms fall into three phases, read from $\mathrm{STACK}_{\mathrm{RESTS}}$:

| Steps | What happens | Top box's range after |
|---|---|---|
| 1 | no impulse remembered; the pull acts alone, and Euler's $\frac{1}{2} g \mathrm{d}t^2 = 4.91$ micrometres is declared | 4.910e-6 m |
| 2 to 10 | the passes, started from zero, leave a remainder each step; the velocity's width, ±2.1e-3 m/s at step 2, halves each step or two as the memory takes hold; the carried force's residual, 2 to $4 \mathrm{m}/\mathrm{s}^2$ over the mass, enters through Euler's $\frac{1}{2} \vert{}a\vert  \mathrm{d}t^2$ | 1.868e-5 m |
| 11 to 186 | at rest: the rows take back every vertical part of the velocity's width, and the place gains 6.9e-9 m in all | 1.869e-5 m |
| 187 to 200 | Box 2 has crept sideways, as every box does in a frictionless stack; the corner of Box 2 that lies on Box 1's face changes, the contact's features change, and the memory finds no impulse under the new keys (A8.6). The pair's passes start from zero for one step, a second settling | 2.580e-5 m |
| 202 to 215 | the same for Box 3 on Box 2 | 2.860e-5 m |
| 216 to 1000 | at rest again, the place gaining 7.9e-11 to 3.4e-10 m a step | 2.876e-5 m |

After each settling the rows hold every vertical part of the error, and the place grows by tenths of a nanometre a
step, 1.55e-7 m from step 260 to step 1000. Only two settlings happen in the second, one for each pair of boxes of the
same width, where a creep of micrometres moves which corner lies inside. A stack whose boxes were narrower toward the
top, or with friction to stop the creep, would have the first settling alone.

### The force a step carries, and the range it needs

The force a constraint gives a body acts on it through the next step, $F_n = P_n / \mathrm{d}t (A8.10)$. At rest the exact force
holds the weight, m g. The solve at step n starts from the velocity the last solve left, whose error from the exact one
is $e_(n-1)$, and its impulse takes that error back as it holds the weight: $P_n = -m g \mathrm{d}t + m (e_n - e_(n-1))$. So $F_n$ is
known to $m (|e_n| + |e_(n-1)|) / \mathrm{d}t$, the passes' residual of two steps; each |e| is at most what the passes left undone,
closed by the Newton step above. The force was first declared to $|e_n|$ alone. The held stretches (A8.19) showed it: on a
60° slope with $\mu_s = 2$ the residual swings between +1.78e-11 and −1.78e-11 m/s from one step to the next, the velocity in
the middle of the next step reads −5.35e-11 ± 3.57e-11 m/s, and the rest stretch's exact zero lay outside it. Declared to
both steps, the force's range holds it.

The solve takes the carried force's value out of the velocity before it starts (`constraint._remove_applied`), exactly,
so the force's range has no part in the error of what is left. The solve's own input is narrowed by it
(`constraint._without_applied`): the integrator added at least F's range times dt over m to the velocity's range, and
that part is taken out, less dt's own range. The stack's top box then read ±4.12e-5 m after one second, where ±3.8e-5 m
was read with the force declared to one step; with the widening corrected (the section above) it reads ±2.876e-5 m.

## Friction, an empirical law

### Amontons and Coulomb

Guillaume Amontons read a memoir to the Académie Royale des Sciences in December 1699. Loading blocks of iron, copper,
lead and wood, each greased, and pulling them with springs, he found the friction about one third of the load for all
four, and the same whatever the area of contact ([Amontons's greased third](preset:AMONTONS_GREASED_THIRD)). Charles
Augustin Coulomb's prize memoir of 1781, printed in 1785 from experiments at the arsenal of Rochefort, measured woods
and metals dry and with water, oil, tallow and grease, and found friction nearly proportional to the load, smaller in
motion than at rest, and, for wood, growing with the time of repose. Coulomb's law gathers these:

- at rest, the friction is whatever keeps the surfaces from sliding, up to $\mu_s N$;
- sliding, it is $\mu_k N$, against the sliding (A8.1).

### Why it must be so

The law is empirical, but three of its features are forced.

Friction opposes the sliding. A coefficient below zero would push along the sliding and do positive work, and a block
set sliding on a level floor would speed up from nothing; the scene refuses it (A8.3).

$\mu_k \le  \mu_s. A$ sliding point with more friction than held it at rest would stop where it could not start: a block
nudged into motion on a 37° steel slope would stop again at once, and hold where it had just slipped (A8.3).

Friction grows with the load and ignores the area. Bowden and Tabor's answer (*The Friction and Lubrication of
Solids*, 1950): two surfaces touch at the tips of their roughness, and the tips yield until the true area of contact
carries the load, $A_{\mathrm{real}} = N / H$, with H the softer metal's hardness. Shearing those junctions takes a stress $\tau$, so
$F = \tau  A_{\mathrm{real}} = (\tau  / H) N$. The apparent area drops out, and $\mu  = \tau  / H$ is a property of the pair.

### The wedge and the angle of slip

At a point the forces Coulomb's law allows fill a wedge of half-angle atan $\mu_s$ about the normal. A block on a slope
tilted $\theta$ needs $m g \sin  \theta$ along the slope and presses with $m g \cos  \theta$, so it holds while $\tan  \theta  \le  \mu_s$. Euler read this in
1748: the angle at which a body begins to slide gives the coefficient as its tangent. For mild steel, atan 0.74 =
36.501°.

### The numbers

With $g = 9.82022 \mathrm{m}/\mathrm{s}^2$ at the ground and a 1 kg block:

| Scene | Needs along the slope | Ceiling $\mu_s m g \cos  \theta$ | The run |
|---|---|---|---|
| Steel at 30° ([holds](preset:BLOCK_HOLDS_ON_A_SLOPE)) | 4.91011 N | $0.74 \times  8.50456 \mathrm{N} = 6.29337 \mathrm{N}$ | rests at (−0.275, 0.476314) m for 0.2 s, its speed ±8.2e-15 m/s |
| Steel at 40° ([slides](preset:BLOCK_SLIDES_DOWN_A_SLOPE)) | 6.31232 N | $0.74 \times  7.52273 \mathrm{N} = 5.56682 \mathrm{N}$ | 0.404872 m/s at 0.2 s; $g (\sin  40\circ  - 0.57 \cos  40\circ) t = 0.404874 \mathrm{m}/\mathrm{s}$ |
| Amontons's third at 30° | 4.91011 N | $8.50456 / 3 = 2.83485 \mathrm{N}$ | 0.415052 m/s at 0.2 s; $g (\sin  30\circ  - \cos  30\circ  / 3) t = 0.415052 \mathrm{m}/\mathrm{s}$ |
| Skate on ice at 30° ([skate](preset:SKATE_ON_AN_ICY_SLOPE)) | 4.91011 N | $0.0046 \times  8.50456 \mathrm{N} = 0.0391 \mathrm{N}$ | 0.974197 m/s at 0.2 s; $4.87099 \mathrm{m}/\mathrm{s}^2 \times  0.2 \mathrm{s} = 0.974198 \mathrm{m}/\mathrm{s}$ |

A sticking point is decided on the range of its sliding speed when the step begins (A8.2). A block released from rest
on the 40° slope starts the step sticking; its friction reaches its ceiling, $\mu_s$ times its push, and the point is still
moving after the passes. Static friction cannot hold it, so it slides from the step's start, and the passes run again
with $\mu_k (A8.2)$. Without that rule the first two steps would slide at

$$
g (\sin  40\circ  - 0.74 \cos  40\circ) = 0.744 \mathrm{m}/\mathrm{s}^2,
$$

and the
block would lag 2.25 mm/s behind the law.

### What breaks without it

Tier 7's slope is the frictionless world, and the block slides at $4.91 \mathrm{m}/\mathrm{s}^2$ on any tilt. A world whose surfaces grip
twice as hard as they press, $\mu_s = 2$ and $\mu_k = 1.5$, holds a block on a 60° slope: it needs 8.50456 N and the contact can
give 9.82022 N ([A world that grips twice](preset:A_WORLD_THAT_GRIPS_TWICE)). Such a world has walls a cat could stand
on and no slides; its angle of slip is atan 2 = 63.4°.

## Coulomb's repose

Amontons's greased third of 1699 (above) had no rest time in it. Coulomb's prize memoir (written for 1781, printed in 1785)
measured dry woods and metals, and found that for wood the friction at rest grows with the time the surfaces have stood
still. The memoir's statements used here: art. 9 (the sled's experiments, with the rests printed as ½ s, 2 s, 1 min, 10
min, 1 h and 2 h, read from the page images, with the OCR set aside); art. 10 (the same ratios printed again); art. 19
(the limit "after several minutes" is proportional to the pressure: 1 : 2,34 for oak on oak, printed p. 16); art. 43's
table and art. 44's remarks (the sliding friction, "un peu plus du neuvième de la pression", printed pp. 44 to 46).
For oak on oak, the force that starts the sled after several minutes is therefore $\mu  = 0.427$ of the pressure (art. 19).
Metals on metals, without grease, show no rest effect: the friction is the same whenever the surfaces are parted.

Bowden and Tabor's *The Friction and Lubrication of Solids* (1950) ascribes the rise with rest to the creep of the
junctions at the asperities that touch, which grow with the time under load. The page of that statement is not traced
here, and no measurement in this section isolates the cause. Dieterich's time-dependent friction (1972) is the modern
form for rock, a logarithm in time with no ceiling; Coulomb's wood levels off within minutes.

The starts, read from the page images (not the OCR), oak on oak, dry, along the grain, in livres (the unit cancels in
$\mu  = F / N$, each figure with $\sigma$ = its last printed livre; `simulation/datasets/coulomb_repose.py`):

| Load N (livres) | Rest | Start F (livres) | $\mu$ | $\sigma$ |
|---|---|---|---|---|
| 74 | 1 min, 10 min | 30 | 0.4054 | 0.0146 |
| 874 | 1 min, 1 h | 406 | 0.4645 | 0.0013 |
| 2474 | 1/2 s | 586 | 0.2369 | 0.0004 |
| 2474 | 2 s | 1106 | 0.4470 | 0.0004 |
| 2474 | 1 min, 2 h | 1116 | 0.4511 | 0.0004 |

The sliding coefficient is $\mu_k = 0.108$, from art. 44's second remark: between 188 and 1788 livres per square foot the
friction is "a little more than a ninth" of the pressure, and "9 1/2 à 1" is the printed ratio, which gives 0.105 to 0.114
(a rectangular spread of half-width $0.006, \sigma  = 0.006 / \sqrt{3})$. Art. 43's table prints 9,4 at 825 livres per square foot, the
2474-livre sled's own pressure: 0.106. The dataset holds $\mu_k$ as `KINETIC_MU_K`. A8.3 needs $\mu_k \le  \mu_s$ at every rest time,
so the repose law starts at $\mu_k$.

The 74-livre sled slid at 13 livres (art. 44, third remark, p. 46), a ratio of 0.176. Coulomb does not read it as a
coefficient: 1/9.5 of 74 livres is about 8, and he assigns the other 5 livres to a cohesion or a down on the surfaces,
independent of the pressure, 1⅔ livres per square foot. In his reading $\mu_k$ is 0.105 to 0.114 for all three sleds, and
0.108 is the value for dry oak on oak along the grain. The choice does not change the verdict below: the same fit with
$\mu_0 = 1/9.4$ gives $\chi^2 = 5895$, and with $\mu_0 = 13/74$ gives $\chi^2 = 15 969$, each on 3 degrees of freedom.

The three one-minute limits differ by more than their $\sigma  (0.405, 0.465, 0.451)$: Coulomb states the limit is proportional to
the pressure (art. 19), yet for large surfaces under small pressures the friction varied irregularly with the sled's
position (p. 11). The spread may be a load effect that a single law leaves out, or a reading error the printed figures do
not show.

### The single-timescale fit, and its rejection

The saturating law of

$$
A8.24, \mu_s(t) = \mu_\infty  - (\mu_\infty  - \mu_0) e^{-t/\tau},
$$

with $\mu_0 = \mu_k = 0.108$, fitted by least squares to the
five starts of the 2474-livre sled (after 1/2 s, 2 s and 1 min) and of the 874- and 74-livre sleds (after 1 min), gives
$\mu_\infty  = 0.4647, \tau  = 0.943 \mathrm{s}, \chi^2 = 6042$ on 3 degrees of freedom. The residuals, (data − model) $/ \sigma$, are −43, +57, −31, −0.2 and
$-4 \sigma$, in the order of the table's rows from 1/2 s to the 74-livre sled. The fit is rejected beyond $5\sigma$: the single time scale
misses the two shortest rests by $43\sigma$ and $57\sigma$, in opposite directions.

Each $\sigma$ here is the printed precision, one livre in a figure's last digit. The reproducibility of a start is not printed,
is unknown, and is likely larger. Coulomb neglects the pulley's friction, "la cent-cinquantième partie du frottement du
traîneau" (art. 10, note, p. 9), about 7 livres at 1116; the 874-livre sled's start was "incertain" (art. 9); the 74-livre
sled's friction rose "d'une manière irrégulière" over its first 30 seconds (art. 9). The verdict is in units of the printed
precision and stands as computed in them. The fit would reach $\chi^2 = 3$ on its 3 degrees of freedom only if every $\sigma$ were 45
times larger, about 50 livres at the 2474-livre sled's 1116, 4 % of the start; the data do not say whether it is.

| Rest | Model $\mu_s$ | Model start, N | Coulomb's $\mu$ | Coulomb's start, N |
|---|---|---|---|---|
| 1/2 s | 0.2548 | 3030 | 0.2369 | 2817 |
| 2 s | 0.4219 | 5018 | 0.4470 | 5317 |
| 1 min, and 2 h | 0.4647 | 5527 | 0.4511 | 5365 |

The pressure is $N = 2474$ livres of weight, 1211 kg, with $g = 9.82022 \mathrm{m}/\mathrm{s}^2$ at the ground: 11 893 N. A livre poids de marc
is taken as 0.4895 kg (two marcs of 244.75 g), a conventional factor that the dataset does not trace to a page. It does not
enter $\mu$, which is a ratio of two forces in one unit.

At one minute the model's limit, 0.4647, agrees with the 874-livre sled's $0.4645 (0.2\sigma)$, sits $4\sigma$ above the 74-livre sled's
0.4054 and $31\sigma$ above the 2474-livre sled's 0.4511. The rise from 0.237 at 1/2 s to 0.447 at 2 s is fast, with a time scale
of order a second, and the creep from 2 s to a minute is slow, about 0.004; one time scale cannot give both. A law with two
time scales is the re-opening of A8.24 the data call for. This section does not make it.

### The preset

[Coulomb's oak sleds, after their rests](preset:COULOMBS_REPOSE) runs four 2474-livre oak sleds, each set at its rest age at the start (A8.24, `Scene.set_rest_age`):
½ s, 2 s, 1 min and 2 h. A sled's counter stops when it slides, so the rests are not simulated: each run is the pull
alone, and the whole preset takes about 11 s. The pull begins at 99.9 % of the model's start and rises ten times
that start each second, one value per 0.1 ms step: 0.1 % of the start per step. The start is read from the constraints'
log: the first step whose friction reached its ceiling $\mu_s(t) N$ and did not hold the pull. The start lies between that
step's pull and the pull of the step before, which held. A watch shows each sled as it reaches 1 mm/s. The explainer is
`simulation/presets/explainers/COULOMBS_REPOSE.md`.

From the run, read by `coulomb_starts` in `simulation/presets/tier8.py` (the starts in newtons, $\sigma$ from Coulomb's last livre):

| Rest | Last pull held | Run (first pull not held) | Coulomb | Model | Run, $\sigma$ | Model, $\sigma$ |
|---|---|---|---|---|---|---|
| ½ s | 3030.1 N | 3033.1 N | $2817 N (\sigma  4.9)$ | 3030.1 N | +44 | +43 |
| 2 s | 5017.7 N | 5022.7 N | $5317 N (\sigma  5.3)$ | 5017.7 N | −56 | −57 |
| 1 min | 5526.4 N | 5532.0 N | $5365 N (\sigma  5.3)$ | 5526.4 N | +32 | +31 |
| 2 h | 5526.4 N | 5532.0 N | $5365 N (\sigma  5.3)$ | 5526.4 N | +32 | +31 |

Each sled's start lies between its two pulls, 0.1 % of the start apart, and the model's start lies within that bracket,
at its lower end (the pull before is 0.999 × 1.001 of it, 1 part in $10^6$ below). The run's own ceiling in the step that
slipped exceeds the model's start by the rest's growth over the two steps before: 0.53 N at ½ s (0.018 %), 0.11 N at 2 s
and 0.002 N at a minute. So the run and the model agree to within one step of the pull. A watch at 1 mm/s with a step
back along the kinetic acceleration, $a = (F - \mu_k N) / m$, read 0.3 % above the model in an earlier version of this
readout: the sled slips two steps under the static clamp before A8.2 calls it sliding (its velocity range still holds
zero), so the step back lands two steps late, and the pull was read at the step's end where the scene applies the value
scheduled at its start. The 1 min and 2 h rows are one sled: the law at 60 s and at 7200 s differs by $e^{-60 / 0.943}$,
about $10^{-28}$. The model fails at the short rests and holds at a minute, as the fit above says.

The livre factor, 0.4895 kg (two marcs of 244.75 g), is conventional and is not traced to a page here; the Zupko (1978)
source was not checked. The factor sets the loads and the forces in newtons, not $\mu$.

## Friction in the scene

Each body has a surface, `scene.set_surface(object_id, "mild steel")`. Each pair of surfaces has a row in the scene's
table, `scene.set_friction("mild steel", "mild steel", static, kinetic)`, each coefficient a plain number (chosen) or a
dataset's `Measurement` (measured, its source named). A pair with no row is frictionless (A8.16). Choosing friction,
a joint, a position correction or a count of passes chooses Tier 8's solver, warm started unless
`scene.set_warm_starting(False)` follows (A8.6, A8.20).

## The data

`simulation/datasets/friction.py` holds each figure as its source prints it (A0.40):

| Figure | Source | Uncertainty |
|---|---|---|
| about one third, greased iron, copper, lead, wood | Amontons, 1699, read through Hutchings (2021) | none printed: a statement |
| 0.74 static, 0.57 sliding, mild steel on mild steel, dry | Weber, Manning and White, *College Physics*, 4th ed., as compiled in Elert's *Physics Factbook* | none printed |
| 0.0046 on the straights, 0.0059 in the curves, a speed skate on ice | de Koning, de Groot and van Ingen Schenau, *J. Biomechanics* 25, 565 (1992) | none in the abstract |

No source prints an uncertainty, so each comparison with one figure is undecided. Repeated measurements of static
friction on one interface scatter, and the scatter belongs to the interface (Albertini, Karrer, Grigoriu and Kammer,
*J. Mech. Phys. Solids*, 2021): half a unit of a table's last digit would claim far too little. Figures the plan's
register holds as untraced stay out: Leonardo's quarter of the weight, Coulomb's woods after long repose (oak on oak
0.43), Morin's oak (0.62 and 0.48). They disagree with one another, and that disagreement is the first fact of the
subject: $\mu$ belongs to a pair of surfaces in a condition.

## Rolling down a slope

A round body of mass m, radius R and moment of inertia $I = k m R^2$ rests on a slope tilted $\theta$. Along the slope the
weight's part $m g \sin  \theta$ pulls it down and the friction F at the contact holds it back. The push across the slope
passes through the centre (A7.5), so only the friction turns the body, with the arm R. Newton's second law along the
slope and Tier 6's torque law about the centre give

$$
m a = m g \sin  \theta  - F, I \alpha  = F R.
$$

Rolling without slipping, the contact point is at rest: $v = \omega  R$, and so $a = \alpha  R$. Then $F = I a / R^2 = k m a$, and

$$
a = g \sin  \theta  / (1 + k), F = m g \sin  \theta  k / (1 + k).
$$

The friction must lie in Coulomb's wedge, $F \le  \mu_s m g \cos  \theta$, so rolling needs $\mu_s \ge  \tan  \theta  k / (1 + k)$: on 30°, 0.165
for a ball $(k = 2/5), 0.192$ for a disc $(k = 1/2)$ and 0.289 for a ring $(k = 1)$. Below that the body skids. The contact
point does not move, so static friction does no work, and energy gives the same law: a fall $h = s \sin  \theta$ feeds the
motion and the spin, $m g h = \frac{1}{2} m v^2 (1 + k)$, so $v^2 = 2 (g \sin  \theta  / (1 + k)) s$, the speed of a body at the constant
acceleration above. The mass and the radius cancel. In [A ball, a disc and a ring race down a 30° ramp](preset:ROLLING_RACE)
three 1 kg steel rollers of radius 0.1 m reach 17.5361, 16.3671 and 12.2753 m/s after 5 s; the closed forms at $g = 9.82022 \mathrm{m}/\mathrm{s}^2$ give 17.5361, 16.3670 and 12.2753 m/s, and the disc's last 2.3e-5 m/s is the planet's pull at each place
on the slope, its direction and size, which the run follows and the closed forms leave out. Each speed carries a range
of 5e-7 m/s or less; each spin is its speed over R. Their places lie 8 to 9 mm up the slope from the closed forms',
which is the step's own lag: each step moves a place by v dt with the velocity of its start, so a body at constant
acceleration falls behind by ½ a dt t, 8.8 mm for the ball at 5 s, of first order in the step; the place's range,
0.0076 m on x, holds it.

### Why a rolling disc's ranges grew

Before Tier 8's re-opening 2, a disc rolling down 30° on rubber-like surfaces $(\mu_s = 0.6)$ ran with sound midpoints and
ranges that grew until the step refused at 0.098 s: its speed's range was 0.03 m/s at 0.05 s, 0.5 m/s at 0.08 s and
5.4 m/s at 0.09 s, against a speed of 0.30 m/s. A trace of each term of the declared width (A8.8) found the solve's
derivative carrying the ranges at a factor near 1; the growth came from the rows' spread over the geometries the
ranges allow. The friction row's arm is the offset from the centre to the contact point crossed with the tangent. That
offset was computed as the contact point less the centre, p − x, and the point is itself computed from the centre,
$p = x - (R + \frac{1}{2} \mathrm{s}) n$. Subtracting two ranges that share a source adds their radii (the dependency problem, Moore
1966), so the arm's range was 2.2 times the place's: 0.1 m ± 0.0028 m at 0.05 s, ± 0.025 m at 0.08 s. That spread,
times the spin and its range, $|\omega | + r(\omega)$, is how far the row's rate can reach; it widened the velocities, which
widened the places, which widened the arm. A range that feeds its own growth through a product grows faster than any
exponential, and the run refused.

The arm of a round body is one vector relation, $r = -R n$ from body b (+R n from body a), whatever the centre's place:
the contact lies on the normal through the centre (A7.5). Taken that way its range is R's and the normal's alone
(A8.23). The row itself acts at the midpoint of the overlap, R + ½ s from the centre, 4.3e-6 m inside the rim here, so
the range is widened by that gap and holds the row's own arm. With that alone the disc ran past 1 s, and its speed's
range still grew, to 0.049 m/s at 0.9 s: the gap of 4.3e-6 m times a spin of 29.5 rad/s added 1.7e-3 rad/s to the
spin's range each step. That error lies along $M^{-1} \mathrm{J}^T$, the direction the rows push, and the next step's solve takes
it back; a box per axis forgets the direction and keeps it (the wrapping effect, Moore 1966). The joints already kept
such a part as a vector (A8.8, "Why the joints' ranges grew"); a held contact's row now keeps it too. With both, the
disc's speed's range stays at 0.0049 m/s through 1 s, the range its first step left.

The first step left that range because the disc fell free for it. Placed touching the slope at rest, its centre sat
2.7e-15 m off the face by rounding, and the persistence margin of A8.6 reached two polygons alone, so the disc's
contact was dropped and found again as a fresh one at the second step, with Tier 7's lag. A round body in contact the
step before now touches across the same margin (re-opening 3), and the race's rollers carry ranges of 5e-11 m/s after
their first step.

## A cue ball slides, then rolls

A pool ball struck level with its centre leaves the cue without spin and slides. Its lowest point moves over the cloth at $v - \omega  R, \omega$ positive for a forward roll, and the cloth's sliding friction $\mu  m g$ acts backward there. It slows the centre and spins the ball up, by Newton's second law and Tier 6's torque law:

$$
m \mathrm{d}v/\mathrm{d}t = -\mu  m g, I d\omega /\mathrm{d}t = \mu  m g R.
$$

For a solid ball, I = (2/5) m R² (Tier 6, Re-openings, item 4), the sliding speed falls at $(7/2) \mu  g$ and is gone at $t_1 = 2 v_0 / (7 \mu  g)$. The ball then rolls at $(5/7) v_0$ and the friction stops acting. The 5/7 does not depend on $\mu$. Friction acts at the contact, and the pull and the cloth's push are equal and opposite on one vertical line, so the ball's angular momentum about any point of the cloth is kept: $m v_0 R + I \omega_0 = (m R + I/R) v$ at the end, which gives

$$
v_{\mathrm{roll}} = (5 v_0 + 2 R \omega_0) / 7.
$$

Friction turns 2/7 of the energy of a ball struck without spin into heat. In [A cue ball slides, then rolls](preset:CUE_BALL_SLIDES_THEN_ROLLS) a 0.17 kg ball at 2 m/s on cloth at $\mu  = 0.2$ rolls from 0.290945 s at 1.42857 ± 0.0056 m/s, after 0.4988 m, its angular momentum about the origin kept at $-0.0097155 \mathrm{kg} \mathrm{m}^2/s$ and 0.097142 J of its 0.34 J gone to heat. A flat disc, $I = \frac{1}{2} m R^2$, would keep 2/3.

The same law runs the player's spin shots. A blow between two balls passes through both centres and leaves the spins alone; the cue ball stops at it, nearly, and its spin, turned into motion by the cloth, decides where it goes. In [Follow, stun and draw](preset:FOLLOW_STUN_DRAW) three cue balls meet object balls at 1.5 m/s with $e = 0.95$: rolling, the cue ball follows at 0.453253 ± 0.11 m/s (the formula's 0.455357); sliding without spin, it stays at 0.0281535 ± 0.11 m/s (0.0267857); with backspin, it draws back at −0.400418 ± 0.11 m/s (−0.401786). The ranges are Tier 8's estimates for lasting contacts, wide enough at 1 ms steps to hold the stun ball's either sign; the nominal values carry the comparison. They differ from the formula by the cloth's friction before the blow and by the step, which solves the blow with the friction rows and keeps the friction's turn without its push: at 0.2 ms the follow cue ball reads 0.455077 ± 0.021 m/s. Each object ball rolls on at 5/7 of 1.4625 m/s, 1.04464 m/s.

What the engine leaves out here: rolling resistance, so a rolling ball never stops; friction between two balls, which throws an object ball off its line; side spin and the massé, which need rotation in three axes (A6.5).

## Joints

A distance joint holds an anchor on one body at a length from an anchor on another body, or from a fixed place
(`scene.add_distance_joint`); a rope holds it at most at that length, and it pulls alone (`scene.add_rope`,
A8.13); a revolute joint pins two bodies at one point, two rows solved together by Cramer's rule, whose determinant is
at least (1/m_a + 1/m_b)² (`scene.add_revolute_joint`, A8.14). Bodies held by a joint pass through each other. A disc
swung on a 1 m joint from level keeps its length within 1e-6 m over 0.2 s with projection on
(`tests/test_tier8_constraints.py`).

## Why the joints' ranges grew

A disc swung from level on a 1 m joint declared ±0.0048 m at 0.2 s, and at 0.268 s its place's range reached 3.9 m,
the anchors could no longer give the joint a direction, and the step refused. The constraint was kept all along: the
nominal length stayed within 1e-6 m of 1 m. The estimate widened, and it widened by two faults of bookkeeping.

The solve's velocity after, w' $= w + M^{-1} \mathrm{J}^T \mathrm{A}^{-1} (t - J w)$, moves with the geometry by $-M^{-1} \mathrm{J}^T \mathrm{A}^{-1}$ dJ w' (declared.py,
`geometric`). For a bob at speed v on a joint of length L whose place is known to a, the line's turn is a / L and the
term is v a / L, along the joint: the velocity's direction turns with the bob's. That part is real, and it does not
add up from step to step. The next solve projects the velocity onto the joint's tangent, $S = I - P$, and a vector along
the joint goes to zero under S. The ranges are kept per axis, and the carry used $\Sigma_j |S_{ij}| r_j$: a radial part r d,
written per axis as $r (|d_x|, |d_y|)$, comes out of |S| as $2 |d_x d_y| r$ across the joint. So each step added
$(v / L) a \sin  2\phi$ to the velocity's range across the joint, with no factor dt, and the place gained dt times that. The
two ranges then grew as $\exp (t \sqrt{v \sin  2\phi  / (L \mathrm{d}t)})$: at $v = 2 \mathrm{m}/\mathrm{s}, 45 a$ second, the run's own 58.

The fix carries that part as the vector it is (A8.8). The solve keeps each joint row's part, $u_p = M^{-1} \mathrm{J}^T \mathrm{A}^{-1} e_p$ times
the row's reach, signed, beside the widths it declares; the next solve takes the parts out of each range and carries
them by S as vectors, $|S u_p|$, the rest by |S| as before. The proof that this holds every error the box held: the
error the term makes is $\sigma  u_p$ for some $\sigma$ in [−1, 1], since $|dJ_p w$'| is at most the reach; between two solves an error
is carried unchanged (the step adds widths, and the solve's own changes are nominal), so the error at the next solve is
a part of width at most $r - \Sigma  |u_p|$ plus $\Sigma  \sigma_p u_p$, and S maps it to S(part) $+ \Sigma  \sigma_p S u_p. A$ range narrower than the
width declared has been set since by an edit or another law, and the parts are dropped (`declared._within`); an edit
by hand drops them too (`Scene._edit`).

The second fault was the joint's direction. The interval quotient g / |g| counted a reach along the line in each
component, as large as one across it. The line's turn depends on the reach across it alone: with $g = g_0 + D, d_0 = g_0 / |g_0|$ and $t_0$ at a right angle, $g \cdot  d_0 \ge  |g_0| - R$ and

$$
|g \cdot  t_0| \le  T, R = \Sigma  |d_{0i}| r_i
$$

and $T = \Sigma  |t_{0i}| r_i$. The line turns by
an angle $\alpha$ with

$$
\sin  \alpha  \le  \tan  \alpha  \le  s = T / (|g_0| - R),
$$

so |dᵢ − d₀ᵢ| ≤ s² |d₀ᵢ| + s |t₀ᵢ| (`joints.direction_range`,
tested against 25 corner and edge gaps of each of 200 random ranges).

With both, the same disc swung past the bottom ([A pendulum on a joint, released from level](preset:PENDULUM_FROM_LEVEL)), its
ranges per axis ±0.0018 m at 0.3 s and ±0.021 m at 0.5 s, and a 5° swing ran to 2.114 s, one period, and refused.

### Why the ranges per axis still grew

The growth was first put down to Moore's wrapping effect: a box per axis around an error that turns with the bob at $\omega  = v / L$ grows by about $1 + \omega  \mathrm{d}t a$ step, as e to the angle swept. The runs rule it out. The 5° swing sweeps about 0.35 rad
in the period it lasts, yet its x range grew from 3.42e-4 m at 0.5 s to 0.295 m at 2.0 s, a factor of 9.4 every half
second, 4.48 a second; and the swing from level grew twelvefold from 0.3 s to 0.5 s, sweeping 0.73 rad. Printed step by
step, the swing from level's terms at step 300 (θ = 65° from the vertical, $v = 2.89 \mathrm{m}/\mathrm{s})$ show where it comes from:

| Term at step 300 | Size | What it is |
|---|---|---|
| the velocity's width w carried by Euler, dt w | 7.75e-6 m a step | the place's range |
| Euler's $\frac{1}{2} \vert{}a\vert  \mathrm{d}t^2$ | 5.6e-6 m a step | the place's range |
| the solve's widening, $\frac{1}{2} (\vert \Delta{}v\vert  + w_n + w_(n-1)) \mathrm{d}t - \frac{1}{2} \vert{}a\vert  \mathrm{d}t^2$ | 7.8e-6 m a step | the place's range: the velocity's width counted again, at both ends |
| the push across the rod, $\vert{}z\vert  (a / L) / m, z = m (v^2 / L + g \cos  \theta) \mathrm{d}t$ | 3.1e-5 m/s a step | the velocity's range across the rod |
| the last step's part along the rod, v a / L, carried by the new I − P onto the turned tangent | 2.05e-5 m/s a step | the velocity's range across the rod |

The last two are one error. Write the bob's true place a distance a along the tangent t from the nominal one, so the
true rod's outward direction is $d + \epsilon  t, \epsilon  = a / L$. Linearised, the solve's velocity after, $(I - d d^T) w^+$, changes by
$\delta{}w' = (I - d d^T) \delta{}w^+ - \epsilon  (w^+ \cdot  t) d - \epsilon  (w^+ \cdot  d) t$. The part along the rod, $-\epsilon  v d$, is the table's last line: the next
step's I − P, about a rod turned by $\omega  \mathrm{d}t$, carries it onto the tangent as $+\epsilon  v \omega  \mathrm{d}t t = +(v^2 / L)(a / L) \mathrm{d}t t$. The part
across, $-\epsilon  (w^+ \cdot  d) t$, is the push across the rod; $w^+ \cdot  d = (v^2 / L + g \cos  \theta) \mathrm{d}t$ is the outward speed the drift and
the pull gave the bob before the solve, so the push is $-(v^2 / L + g \cos  \theta)(a / L) \mathrm{d}t t$. Added, the $v^2$ parts cancel, and the tangential error obeys $\delta{}u$' $= \delta{}u - (g \cos  \theta  / L) a \mathrm{d}t$: the pendulum's own
variational equation, a'' $= -(g / L) \cos  \theta  a$, whose solutions oscillate at $\sqrt{g / L} = 3.13 a$ second. Declared as widths,
each by its size, the two add, $\delta{}u$'

$$
= \delta{}u + (2 v^2 / L + g \cos  \theta)(a / L) \mathrm{d}t,
$$

and the place gains 2 dt w a step, once by
Euler and once by the widening. The ranges then grow as e to the

$$
\lambda  t, \lambda  = \sqrt{2 (2 v^2 / L^2 + g \cos  \theta  / L)},
$$

with
the wrapping on top. At 5°, where v is small, $\lambda  = \sqrt{2 \mathrm{g} / L} = 4.43 a$ second against the run's 4.48. The cause is the
range kept per axis: it forgets that the place's error and the velocity's are one error, so a restoring term turns into
an exponential one.

### Lohner's frame

The fix at that root is to carry the error as one set, the place's and the velocity's together, through the step's
Jacobian (A8.21, `engine/tier8_constraints/lohner.py`). The set is ${L Q u + \Sigma  s_k n_k$ : $|u_j| \le  r_j, |s_k| \le  c_k}. Q$ is a
square frame, orthogonal, and r a box in it; it holds the error's part along the joints, which the true bodies and the
nominal ones both move on. L restores the velocity's part across the joints, which follows the places: a true body on
its joint moves along it, $J(q$*) w* $= 0$, so $J \delta{}w = -J$ ŵ − H δq − (second order), H δq = (dJ $\delta{}q)$ ŵ. The $n_k$ are the parts
across the joints that follow no error: the joint's gap C, the curvature beyond first order, a gap g + D having |g + D|
− |g| − d · D between 0 and $|D|^2 / (2 (|g| - |D|))$, and the second-order rate, $d = g / |g|$ having second derivatives
below $3 / |g|^2$.

One step maps the error, to first order, by $D = \Pi  [[I, \mathrm{d}t I], [G, (I - P) + \mathrm{d}t G]]$: the drift, the solve at the
drifted places with its derivative G in them (checked against central differences of the solve, to 1e-9), and $\Pi$, the
projection onto the joints at the step's end. The step's own error adds generators, each a direction times a number in
[−1, 1]: Euler's error and the widening on the places, projected; the pull's range, carried by I − P; the passes'
residual; the projection's own move; and one term the ranges per axis never declared, the pull's turn within the step.
The true pull acts along the rod as it turns, the solve's along the rod at the drifted places. For each body

$$
x(s) - x^+ = \int  (v - v(t)) - v(t)(t + \mathrm{d}t - s),
$$

so

$$
\int  |g(s) - g^+| \mathrm{d}s \le  \Sigma  (|v| + |\Delta{}v|) \mathrm{d}t^2 / 2,
$$

and Dunkl and Williams's inequality
$|g / |g| - h / |h|| \le  2 |g - h| / (|g| + |h|) (C. F$. Dunkl and K. S. Williams, American Mathematical Monthly 71, 1964,
53) bounds the pull's part across the rod by $|E| \le  |z| \Sigma  (|v| + |\Delta{}v|) \mathrm{d}t / (2 L - \delta), |z| / \mathrm{d}t$ the pull at its mean over
the step. At the bottom of the swing from level that is 6.5e-5 m/s a step, and the run shows it is real: with it left
out, the range at 0.6 s is 2.7 mm, and the true bob lies 3.66 mm from the nominal one.

With $B = [D L Q$, the generators], a Householder factorisation $B = Q' R, B$'s columns ordered by their reach $|B_j| r_j$, turns
the frame: $Q'$'s first column follows the longest direction of the set, and $r' = |Q'^T B| r$. The frame is kept in
(places, $\tau$ velocities), $\tau  = \sqrt{L / g} = 0.32 \mathrm{s}$ for a 1 m pendulum, where the swing's error turns as a rotation; in metres
and metres per second it turns along an ellipse, and a square frame wraps it. Every float is rounded up, the frame's
departure from a right angle $\lVert Q'^T Q' - I\rVert$ is added to $r'$, and each axis's range is the smaller of $|L Q'| r' + \Sigma  |n_k| c_k$
and the box around B. The ranges are first-order estimates. The true error after the step is D e + the
step's own error + terms beyond first order, and each term lies in the set, with two approximations. D is taken at the
nominal state; Lohner (1987) and Nedialkov and Jackson enclose it over the whole set by interval evaluation, and the
enclosure is left out here. The pull's turn takes the pull at its mean over the step, |z| / dt, where the true pull
varies within it. $Q' u = B v$ has the one solution $u = Q'^{-1} B v$, so the frame itself loses nothing.

The calculator needed the same care. A body's calculator keeps, across each constraint step, the force the step carried,
and the impulse the step gave beyond it was left out of its place: at the first step of the 5° swing it fell freely,
$\frac{1}{2} g \mathrm{d}t^2 = 4.9$ micrometres, while the bob moved 0.4 micrometres. Each new stretch now begins widened by
$|P_n - P_{n-1}| \mathrm{d}t / (2 \mathrm{m})$ on each axis (A8.19, `constraints._unforeseen`).

The test (`tests/test_tier8_lohner.py`) integrates the true swing beside the run, $\theta$'' $= (a(x) \cdot  t) / L$ in the Earth's
own pull, by RK4 at a tenth of the step, and checks every step's place and velocity within their ranges. From level the
estimated range holds the truth at all 620 steps: ±0.0015 m at 0.3 s, ±0.0055 m at 0.5 s, ±0.0094 m at 0.6 s against a true
error of 3.66e-3 m, a ratio of 2.6. Its x range holds zero from 0.591 s to 0.594 s, the AGM's 0.591652 s inside. The 5°
swing holds the truth at every one of 20000 steps, ten periods.

### What remains

Lohner's frame follows the error's turn, and what remains is each step's own error, added by its size. Euler's $\frac{1}{2} |a| \mathrm{d}t^2$
and the pull's turn have a sign the bound does not use: along a swing they partly cancel, and the true error stays near
1e-4 m over ten periods of the 5° swing while the range grows by about 0.7 mm a second. The remedy is a smaller step, the
bound shrinking with dt, or an error estimated from a shadow run at half the step, as Tier 9's springs do (A9.6). The
scene keeps the ranges per axis as a what-if, `scene.set_error_frame("axes")`, where the 5° swing refuses at 1.944 s
with each row's turn within the step declared, and at 2.114 s without it (A8.22).

### The impulse's turn within the step

The ranges per axis left out a term that Lohner's frame carried: the row turns while its impulse acts. The solve applies
each row's impulse along the row at the drifted places $q^+ = q + \mathrm{d}t w$, and keeps its rate there. The true force acts along
the row as it turns through the step, and the true velocity after keeps the row at the step's true end. A pinned bar
1 m long, released level, shows both at its first step. The pin's lever arm turns by $\frac{1}{2} \alpha  \mathrm{d}t^2 = 7.35e-6 \mathrm{rad}$ within the
step

$$
(\alpha  = m g (L / 2) / I_{\mathrm{pin}} = 14.7 \mathrm{rad}/\mathrm{s}^2),
$$

and the true centre moves inward at $\omega  |r|$ times that angle, 5.4e-8 m/s.
The range per axis on $v_x$ was 0. A 1 kg disc of radius 0.2 m hung by its rim on a 1 m rod spins at 1.4e-12 rad/s after
one step, where its range was 1.8e-13 rad/s.

The bound follows each body through the step (`engine/tier8_constraints/within.py`). For each body,

    x(s) − x⁺ = ∫ₜˢ (v(u) − v₀) du − (t + dt − s) v₀,

so

$$
|x(s) - x^+| \le  |\Delta{}v| (s - t) + |v_0| (t + \mathrm{d}t - s),
$$

with $|\Delta{}v|$ the largest change of velocity within the step. Its mean
over the step is at most $(|v_0| + |\Delta{}v|) \mathrm{d}t / 2$, and its largest value $\mathrm{max}(|v_0|, |\Delta{}v|) \mathrm{d}t$. At the end, $x_{\mathrm{end}} - x^+ = \int  (v - v_0)$ du $= \Delta{}v \mathrm{d}t / 2$ for a force steady through the step, the widening A8.8 declares on the place. The orientation follows
the same three bounds with $\omega . A$ point at an offset r moves by at most $|\Delta{}x| + |r| |\Delta \theta |$, since a turn by $\phi$ moves r by at
most $|r| |\phi |$.

Each kind of row turns in its own way:

- A distance joint's or a rope's line, $d = g / |g|$, turns by $|d(s) - d^+| \le  2 |g(s) - g^+| / (|g(s)| + |g^+|) \le$
  $2 |g(s) - g^+| / (2 L - \delta)$ by Dunkl and Williams's inequality, with L the line's least length over the ranges and $\delta$
  the largest $|g(s) - g^+|$. Anchors that may meet within the step, $2 L \le  \delta$, are refused (A0.11).
- A pin's two rows lie along the scene's axes, and their direction does not turn. Only the lever arm turns.
- A contact's normal turns with its body where it is a face's; along a line between centres, or from a corner to a
  disc's centre, it turns by twice its ends' motion over the line's least length. The point moves as Tier 7's drift
  has it (A7.10). A fresh contact's rows are already widened by the drift, over every state the step passes through.
- A lever arm r × d changes by at most $|\Delta{}r| + |r| |\Delta{}d|$.

The two effects enter `declared.geometric` beside the spread over the ranges. The impulse's error is $E = \int  M^{-1} (J(s) - J^+)^T \lambda (s) \mathrm{d}s$. Taken at its mean pull, $\lambda  = P / \mathrm{d}t$, it is at most $(|P| + |\delta{}P|)$ times the mean of $|J(s) - J^+|$, with
$|\delta{}P| = |\Delta{}J w'| / K$ the change the rate's reach makes in the impulse. A body that starts from rest on a level rod has
$P = 0$ at its first step, and $\delta{}P$ carries the whole term there. The rows that act take back the part of E along
themselves, $I - M^{-1} \mathrm{J}^T \mathrm{A}^{-1} \mathrm{J}$, as they take back the spread. The rate at the end adds $-M^{-1} \mathrm{J}^T \mathrm{A}^{-1} \Delta{}J_{\mathrm{end}} w'$, with $\Delta{}J_{\mathrm{end}}$
the row's turn over the place's own error, $\Delta{}v \mathrm{d}t / 2$. The turn needs $|\Delta{}v|$, which the term itself widens: a width is
assumed for that part and kept when the part found lies within it (`declared._with_turn`).

The term is a first-order estimate (A8.8), in two ways. The pull is taken at its mean over the step. The velocity within
the step is taken to stay within the step's whole change of it, as for a force steady through the step. Both are exact
to first order in dt.

The test (`tests/test_tier8_turn_within.py`) integrates each kind's true motion beside the run, by RK4 at a tenth of the
step in the Earth's own pull. The true body is held by its joint's force, the Lagrange multiplier that keeps the
anchor's acceleration on the joint: $p'' = a + \alpha  k \times  r - \omega^2 r = 0$ for a pin, and

$$
d \cdot  p'' + (|p'|^2 - (d \cdot  p')^2) / |g| = 0
$$

for a rod or a taut rope. Every range of place, orientation, velocity and spin holds the truth at every step:

| Scene | Steps held | Range of the place at the end | True error |
|---|---|---|---|
| A 1 m bar pinned at its end, released level | all 300 | 3.9 mm | 0.89 mm |
| A disc on a 1 m rope, let go at 60°, taut throughout | all 300 | 2.3 mm | 0.93 mm |
| A disc of radius 0.2 m hung by its rim on a 1 m rod, released level | all 249, to the refusal at 0.250 s | — | — |
| A disc on a 1 m rod from level, kept per axis | all 642, to the refusal at 0.643 s | 2.2 mm at 0.3 s | — |
| A steel block sliding down a 40° steel slope | all 200 | — | — |

The rod per axis refused at 0.691 s before the term, and at 0.643 s with it. The rim-hung disc's ranges per axis grow
fast, as the 5° swing's did, and refuse at 0.250 s. Without the term they refused at 0.259 s, and missed the true spin
at the first step.

## The pulley

A string over a wheel joins two bodies, and its length is fixed. The model's wheel has its centre at p and radius R;
its legs leave at the tangent points $t_1 = p - R \hat{x}$ and $t_2 = p + R \hat{x}$, so that a body hanging below a tangent hangs
straight down. With $C = |x_1 - t_1| + |x_2 - t_2| - L$, the string's length, the gradient of C in $x_i$ is the free leg's
unit vector $n_i = (x_i - t_i)/|x_i - t_i|$: the change of the tangent point and the change of the arc on the wheel cancel
to first order, so the arc enters L and the legs enter the row. The row, one per body, is

    Ċ = n_1 · v_1 + n_2 · v_2 = 0,   with n_1 = −(its direction for body a), n_2 for body b (A8.26, rows.py).

An ideal wheel $(I = 0)$ keeps this one row with K = 1/m_1 + 1/m_2 (plus the bodies' turns about their own centres).

The model fixes its tangent points at the ends of the wheel's level diameter. The legs' directions are then exact while
each leg hangs vertical; a leg at another angle, as Amontons's level leg is, turns at a fixed point, a frictionless peg,
whose touching point differs from the true tangent point (A8.26). The derivation above shows that a moving tangent point
would give the same gradient, so the fixed points change the string's geometry and not the form of the row.

### A massive wheel: two rows, one per leg (A8.27)

The wheel is a disc, moment I about its centre, turning about the axle with angular velocity $\omega$, counterclockwise
positive. The string does not slip on it: the rim moves with the string at each tangent point. The left leg's
rate is $n_1 \cdot  v_1 - R\omega$, since the tangent point moves with the rim at $-R\omega$ ŷ (down, for $\omega  > 0)$ and the leg's
length changes by $n_1 \cdot  (v_1 - v_t1)$; likewise the right leg's rate is $n_2 \cdot  v_2 + R\omega$. No slip gives two rows,

    n_1 · v_1 − R ω = 0,    n_2 · v_2 + R ω = 0,

each with its own tension. Their wheel parts carry R with opposite signs, so $K_12 = -R^2/I$ through the shared wheel, and
the two rows solve as one block by Cramer's rule (`joints.block_inverse`). A single row with one tension would give the
wheel no torque: the wheel would fall with the bodies as if massless. The wheel's translation is pinned (a revolute joint at the
axle), so its K has no linear term; its turn enters as $R^2/I$. The rows do not push the wheel's centre, so the axle's
joint reads the wheel's weight alone; a real axle bears the legs' pulls $T_1 + T_2$ as well (A8.27).

### Newton's second law and $\tau  = I\alpha$, for Atwood's machine

Take y upward. Body 1 (mass $m_1)$ hangs on the left leg, body 2 (mass $m_2)$ on the right, both below their tangents,
so the string pulls each body up with its tension, $T_1$ and $T_2$. The string pulls the wheel down at each tangent
point, with the same forces reversed. For body 1, with ÿ_1 = −a (falling):

    m_1 ÿ_1 = T_1 − m_1 g,    so T_1 = m_1 (g − a).

For body 2, rising with ÿ_2 = +a (the no-slip rows give ÿ_2 = −ÿ_1):

    m_2 ÿ_2 = T_2 − m_2 g,    so T_2 = m_2 (g + a).

The wheel's torque about its centre, with the forces at $r_1 = -R \hat{x}$ and $r_2 = +R \hat{x}$ and both pulls downward, is
$\tau  = (-R)(-T_1) + R(-T_2) = R (T_1 - T_2)$, counterclockwise. The no-slip rows give $\alpha$ = −ÿ_1 / R = a / R, so $\tau  = I \alpha$
reads $R (T_1 - T_2) = I a / R$, that is,

    T_1 − T_2 = I a / R².

Substituting the tensions:

$$
(m_1 - m_2) g - (m_1 + m_2) a = (I / R^2) a,
$$

so

    a = g (m_1 − m_2) / (m_1 + m_2 + I / R²),     T_1 = m_1 (g − a),     T_2 = m_2 (g + a).

For an ideal wheel $I = 0$ and $a = g (m_1 - m_2) / (m_1 + m_2)$. The massive wheel's $I / R^2$ is the wheel's own mass
M/2 for a disc, which here is not zero: the falling bodies accelerate less than they would over a massless wheel.
[Atwood's machine, illustrative figures](preset:ATWOODS_MACHINE) shows the wheel taking its share of the force: the heavier weight falls at 0.0730784 ± 0.0029 m/s after 1 s and the lighter rises at the same speed, while the wheel turns at 1.46157 rad/s, so its rim moves with the string at 0.0730785 m/s and the string does not slip. Without the wheel's inertia the same weights would fall at $0.0972 \mathrm{m}/\mathrm{s}^2, a$ third faster.

### Amontons's block and hanger

Amontons loaded his blocks and measured the pull with springs (D8.1); the hanger over a wheel is the later classroom form
of his law. A block of mass m on a table, pulled by a string over the wheel from its right face horizontally to the
wheel's leftmost point, and by a hanger of mass W below the wheel's rightmost point. Its friction is $\mu_s = \mu_k = \mu$, Amontons's third.
At rest the block holds while $W g \le  \mu  m g$, so the threshold is $W_{\mathrm{th}} = \mu  m$, whatever the contact's area, since the engine's
law takes friction as $\mu$ times the normal force (A8.1). Sliding, the block and hanger share one tension T, with
$(m + W) a = W g - \mu  m g$, so a = g (W − μ m) / (m + W).
[Amontons's block and hanger, his third](preset:AMONTONS_STRING_AND_WEIGHT) shows the law in a run: a 0.34 kg hanger slides the 1 kg block at 0.0488576 ± 0.000021 m/s after 1 s, against the calculator's 0.0488571 m/s, and in the same scene a 0.332 kg hanger holds the block, the threshold of one third of its mass whatever its width.

### The runs

Figures are illustrative where marked; Atwood's own apparatus is not yet traced.

| Run | Figure | Closed form | Run |
|---|---|---|---|
| $\mathrm{ATWOODS}_{\mathrm{MACHINE}}$, massive, 1 s | fall 0.0730784 ± 0.0029 m/s | $a t = 0.073078 \mathrm{m}/\mathrm{s}$ | agree |
| same, 2 s | fall 0.146157 ± 0.013 m/s, spin 2.92314 rad/s | 0.146157 m/s | agree |
| same, 1 s | spin 1.46157 rad/s: $R \omega  = 0.0730785 \mathrm{m}/\mathrm{s}$ | the fall | no slip |
| ideal wheel, 0.5 s (pulley test) | fall within the test's range of a t | $g (m_1 - m_2)/(m_1 + m_2) t = 0.048615 \mathrm{m}/\mathrm{s}$ | agree |
| $\mathrm{AMONTONS}_{\mathrm{STRING}}_{\mathrm{AND}}_{\mathrm{WEIGHT}}, W = 0.34 \mathrm{kg}, 1 \mathrm{s}$ | 0.0488576 ± 0.000021 m/s | $a t = 0.0488571 \mathrm{m}/\mathrm{s}$ | agree |
| same, $W = 0.332 \mathrm{kg}, 0.5 \mathrm{s}$, widths 0.2 and 0.05 m | speed below $10^{-3} \mathrm{m}/\mathrm{s}$ | $W_{\mathrm{th}} = 1/3 \mathrm{kg}$ | holds |
| same, $W = 0.335 \mathrm{kg}, 0.5 \mathrm{s}$, widths 0.2 and 0.05 m | 0.0061303 m/s | 0.0061300 m/s | agree |

Illustrative figures of $\mathrm{ATWOODS}_{\mathrm{MACHINE}}$: masses 0.51 kg and 0.50 kg; a brass wheel of 5 cm radius and 1 cm thickness, $M = 8500 \mathrm{kg}/\mathrm{m}^3 \times  \pi  R^2 \times  0.01 \mathrm{m} = 0.66759 \mathrm{kg}, I / R^2 = M / 2 = 0.33380 \mathrm{kg}$; $g = 9.82022 \mathrm{m}/\mathrm{s}^2 (A5.27)$. The constraint's
length: at every step of the 2 s run the string's length range contains $L = 2 \mathrm{m}$, and at 2 s it is ±0.033 m, a width of
0.065 m; the projection holds the nominal length to $4.4 \times  10^{-16} \mathrm{m}$. At 1 ms the forces the run reports are the closed
form's: $T_1 = 4.97105 \mathrm{N}$ on the heavy weight and $T_2 = 4.94665 \mathrm{N}$ on the light one, upward, and the wheel's torque
$R (T_1 - T_2) = 0.00121966 N m$ against $I a / R = 0.0012197 N m$. The range carries the bodies' position ranges through the legs; the
directions' ranges come from `direction_range` per leg (A8.8), so a tighter length range needs tighter positions.

### Sources and their status

- G. Atwood, *A Treatise on the Rectilinear Motion and Rotation of Bodies* (Cambridge, 1784), with 8 folding plates.
  The Wellcome Collection holds a digitised copy. The weights, distances and times of his trials are not yet traced:
  $\mathrm{ATWOODS}_{\mathrm{MACHINE}}$ uses illustrative figures, labelled so.
- G. Amontons, "De la résistance causée dans les machines", *Mémoires de l'Académie royale des sciences* (1699),
  printed in the *Histoire* (1702); its figure of one third is the dataset's row (`simulation/datasets/friction.py`).
  I. M. Hutchings, "A note on Guillaume Amontons and the laws of friction", *Proc. IMechE J* (2021), doi
  10.1177/13506501211039385, as cited in `docs/plans/tier8.md`.

## What the sandbox shows

The Constraints page (Readings) lists each joint with its kind, bodies, length, violation and force, and its power
beside the bound A8.5 sets on it, |P| |r| / dt: the pendulum from level at 0.05 s reads its power 0 within that bound
and its violation below 1e-6 m. Beneath it each contact point with friction: its normal force, its friction force, its
ceiling $\mu_s N$, its cone's half-angle atan $\mu_s$, and its state. The steel block on 30° steel reads two points sticking,
their friction 4.91011 N together, the weight's pull along the slope, and the split between the two points marked one
solution of many (A8.12): the rigid model fixes the sum and leaves the split open.

The Show menu's Constraints overlay draws each joint as a line between its anchors, a fixed anchor ringed, and each
friction point as a dot, green while it sticks, orange while it slides, grey where the ranges leave it open, with its
cone about the normal. Both read `readings.constraints` and `readings.friction` alone, as the snapshot carries them.

## Position correction

A velocity constraint keeps rates, and places drift: a joint's length grows by the step's error each step. A position
correction moves bodies back along $M^{-1} \mathrm{J}^T$ and leaves velocities alone (projection, `scene.set_position_correction(
"projection")`), declaring the distance moved and the potential energy changed (A8.7). Baumgarte's alternative adds
$-\beta  C / \mathrm{d}t$ to each row's target, a velocity that pushes the bodies apart and does work no law gives; the scene offers it
as a "what if".

## The constraint step

After each step the scene gathers its contacts, with each pair's friction and memory, and its joints, groups them into
islands of bodies they join, and solves each island (A8.20). The impulses are applied, places corrected where asked,
each constraint's force stored for the next step (A8.10), friction's work booked as heat, $-P_t$ times the mean sliding
speed over the step (A8.17), and the island logged.

## The pendulum's period

A pendulum of length L swung to $\theta_0$ has, by energy, $\theta$'² $= (2 \mathrm{g} / L)(\cos  \theta  - \cos  \theta_0)$. The period is

$$
T = 4 \sqrt{L / g} K(k), k = \sin (\theta_0 / 2),
$$

with K the complete elliptic integral of the first kind. Gauss found

$$
K(k) = \pi  / (2 M(1, \sqrt{1 - k^2})),
$$

where M is the
arithmetic-geometric mean: from a and b, a' $= (a + b)/2$ and b' $= \sqrt{a b}$ close on one number, every $b_n \le  M \le  a_n$, and the
gap squares each step. The bracket itself is a proven range (A8.11). So

$$
T = 2\pi  \sqrt{L / g} / M(1, \cos (\theta_0 / 2)).
$$

The small-angle period $T_0 = 2\pi  \sqrt{L / g}$ is its limit. Expanded, $T / T_0 = \Sigma  c_n^2 k^{2n}$ with $c_n = \mathrm{binom}(2n, n) / 4^n$:
$c_1^2 = 1/4$ and every $c_n^2 \le  1/4$, so

$$
k^2 / 4 \le  T / T_0 - 1 \le  k^2 / (4 (1 - k^2)).
$$

| $\theta_0$ | $T / T_0 - 1$, by the AGM | $k^2 / 4$ | $k^2 / (4 (1 - k^2))$ | T for $L = 1 \mathrm{m}, g = 9.82022 \mathrm{m}/\mathrm{s}^2$ |
|---|---|---|---|---|
| 5° | 4.76172e-4 | 4.75663e-4 | 4.76569e-4 | 2.00598 s |
| 30° | 0.0174088 | 0.0167468 | 0.0179492 | 2.03993 s |
| 90° | 0.180341 | 0.125 | 0.25 | 2.36661 s |

At 5° the small-angle formula is short by 0.95 ms a period, and ten crossings miss by 9.5 ms. At 90° it misses by 18%.

## More scenes

[A chain of five links on joints](preset:CHAIN_OF_JOINTS) hangs five 0.2 kg discs on 0.2 m joints from a pin. Each
joint carries the weight below it, n m g: 9.82023, 7.85618, 5.89214, 3.92809 and 1.96405 N from the top, read from the
second step on, its violation 0.

[A ladder stands at 40°](preset:LADDER_STANDS): a 3 m, 10 kg ladder 0.05 m thick on the handbook's mild steel floor
against a frictionless wall. Moments about the foot give the friction it needs,

$$
F / N = 1 / (2 \tan  \theta) - w / (2h),
$$

with
h the half-length and w the half-thickness: 0.58753 at $40\circ, F = 57.6980 \mathrm{N}$, and the run reads 57.6981 N. The measured
0.74 sets the slip angle, tan θ = 1 / (2 (0.74 + w / (2h))), θ = 33.75°. [At 30° it slips](preset:LADDER_SLIPS): its
centre starts at $(1.68295, -2.96279) m/\mathrm{s}^2$ over the first step, against the $(1.68125, -2.96973) m/\mathrm{s}^2$ Newton's laws give
for a ladder whose foot keeps to the floor and top to the wall, within the step's ranges of ±0.036 and $\pm 0.007 \mathrm{m}/\mathrm{s}^2$.

[A stack of ten boxes](preset:STACK_OF_TEN) shows where the memory's ranges give out. The ten boxes rest, the top one 30
micrometres down, and the declared ranges double every few steps until the step refuses near 0.035 s with thirty passes,
0.017 s with ten. A bound on the whole island, the plan's question 5, is what a tall stack needs.

## Leonardo's quarter

About 1497, in Forster II 124v, Leonardo drew a block marked "4" drawn along a level plane by a string marked "1" and
wrote that "for every sliding weight the quarter part of its gravity is that which gives effort to its movement". He
stated or used the quarter at least sixteen times between 1500 and 1515, with two further rules: the friction doubles
when the weight doubles, and it does not change with the breadth or length of the contact (Hutchings 2016, sections 4
and 6). His notebooks give no reading, no material and no uncertainty, and the quarter enters the data as a statement
(`FRICTION`, "Leonardo c. 1497-1515").

The test is a rebuilt table. Pitenis, Dowson and Sawyer (2014) made Leonardo's apparatus in wood: a maple deck, a
pulley on hidden bearings, a rope through each block's centre of mass to within 1°, and ebony masses, each within
100 mg, added to a hanger until the block slipped. The ratio of hanging mass to block mass at the slip is $\mu_s$, since the
hanger at rest pulls with its weight, $T = m g$, and the block holds while $m g < \mu_s M g$. Their means, each over the last
ten readings with its standard deviation, are rows of `FRICTION` with that $\sigma$; their slopes from doubled loads carry
a ± printed without its kind, taken as standard.

Set beside the quarter, clean sanded padauk at 0.72 ± 0.04 disagrees by $11.75\sigma$, the same face on end at 0.68 ± 0.04 by
$10.75\sigma$, the clean machined face at 0.43 ± 0.03 by $6.00\sigma$; sawdust between the faces, 0.35 ± 0.03, is in tension at $3.33\sigma$.
Rough bubinga smeared by hand, 0.25 ± 0.03, agrees at $0\sigma$, and its slopes with the load doubled, 0.28 ± 0.01 and 0.26 ±
0.01, agree at $3.00\sigma$ and $1.00\sigma$; the first is 3 exactly, at the edge, a verdict no run or rounding moves (the quarter is
exact, both figures are the data's, and the outward-rounded ratio spans 3) but one a smaller $\sigma$ would turn to tension.
Maple greased with tallow, a span of 0.18 to 0.24 read as a bound, agrees at $2.31\sigma$. The quarter is no constant of wood:
it is the friction of wood greased or soiled, the state of the axles and bearings Leonardo studied beside his blocks,
and Hutchings reads it so. The other two rules hold in every row: the doubled load doubled the hanging mass, and the
padauk's 420 and $150 \mathrm{cm}^2$ faces differ by $0.7\sigma$.

[Leonardo's quarter, on his table](preset:LEONARDOS_QUARTER) runs the rule. Three 2.075 kg blocks (Pitenis's sullied
bubinga) on a table with the quarter for both coefficients, each pulled by a hanger's weight m |g|: 0.50 kg holds the
flat block (friction 4.910 N under a ceiling of 5.094 N), 0.60 kg drags it at $0.38453 \mathrm{m}/\mathrm{s}^2$, and 0.60 kg drags the
block on end at the same $0.38453 \mathrm{m}/\mathrm{s}^2$, to six digits. The pull is a stand-in for the string: a pulley is not a joint of
the engine yet. It is exact while the block holds; sliding, the string and hanger share the acceleration,

$$
a = (m - \mu  M) g / (M + m) = 0.2983 \mathrm{m}/\mathrm{s}^2,
$$

and the constant pull overstates the tension by m a. The quarter printed as one figure
enters as 0.25 ± 0.005, so the sliding acceleration carries $\pm  0.049 \mathrm{m}/\mathrm{s}^2$, and the run stops at 0.6 s, before the
ranges grow past what the solve settles.

## Euler's slowly tilted plane

Euler's memoir of 1748 ("Sur le frottement des corps solides", E143) argued from a plane tilted slowly under a block.
At the angle of slip, $\tan  \alpha_s = \mu_s$, the plane stops holding it. Were sliding friction equal to the friction at rest,
the block would leave with no net push along the plane,

$$
a = g (\sin  \alpha_s - \mu_s \cos  \alpha_s) = 0,
$$

and creep. A block does not
leave a plane so: it breaks loose and runs. Euler concluded that $\mu_k < \mu_s$, and proposed reading $\mu_k$ from the time t a
block takes to run a length s from rest:

$$
a = g (\sin  \alpha  - \mu_k \cos  \alpha), s = a t^2 / 2,
$$

so

$$
\mu_k = \tan  \alpha  - 2 \mathrm{s} / (g t^2 \cos  \alpha).
$$

[Euler's slowly tilted plane](preset:EULERS_SLOWLY_TILTED_PLANE) sets two 1 kg steel blocks at rest on planes at 37°,
past atan 0.74 = 36.50° and past 36.69°, the top of 0.74 as printed. The slow tilt is a stand-in, since a turning
static body is not yet a capability: a slow tilt leaves the block at rest at the first angle past slip, where the run
starts. With the handbook's $\mu_k = 0.57$ the block runs at $1.43957 \mathrm{m}/\mathrm{s}^2, 0.582380 \pm  0.035 \mathrm{m}$ in 0.9 s, and Euler's
formula gives back $\mu_k = 0.570204 \pm  0.011$. With $\mu_k = \mu_s = 0.74$ it creeps at $0.106301 \mathrm{m}/\mathrm{s}^2, 4.3 \mathrm{cm}$ in the same time;
closer to the angle of slip it would creep slower still. Both planes press their blocks with $N = 7.84278 \mathrm{N}$, and the
friction is 4.47038 N against 5.80365 N, drawn as red arrows beside the blue normal forces. The handbook prints no
uncertainty, so the evidence row (one coefficient, 0.74, beside the sliding 0.57) is undecided in $\sigma$; the memoir's own
pages are unread (`docs/sources/TO_READ.md`).

## Contact and friction history, left

- `AMONTONS_STRING_AND_WEIGHT` needs a string over a pulley as a joint, so that the hanger and the block share the
  sliding acceleration.
- `COULOMBS_REPOSE` runs the single-timescale law, which the oak rejects; a law with two time scales (a re-opening of
  A8.24) is the next step (see "Coulomb's repose").
- `BOWDEN_AND_TABOR_ASPERITIES` needs a contact of many asperities with a real area of contact and a shear strength,
  which the engine's points do not carry.
- `ICE_SPHERES_AND_SATURNS_RINGS` needs a restitution that falls with the speed of impact (a Tier 7 re-opening of A7.6).
- `DESCARTES_RULES_OF_IMPACT` needs Descartes's collision rules as a `scene.bend` of Tier 4's law of impact.

## Alternate universes

A scene may bend A8.3, Coulomb's rule for the coefficients, with `scene.bend("A8.3", rule)` (A0.43,
docs/UNIVERSES.md).

[A universe whose sliding friction pushes](preset:FRICTION_THAT_PUSHES) admits $\mu_k = -0.2. A$ block shoved at 1 m/s on
a flat floor speeds up at $0.2 \mathrm{g} = 1.96404 \mathrm{m}/\mathrm{s}^2$, to 2.96405 ± 0.0039 m/s after a second, and the ledger books
−3.89278 J of heat, the block's gain in kinetic energy, $\frac{1}{2} (2.96404^2 - 1^2) = 3.89277 \mathrm{J}$, from nowhere. Friction against
the sliding is what makes a rubbing contact a one-way door, motion into heat: the second law at a contact.

[A universe whose sliding grips harder than rest](preset:STATIC_BELOW_KINETIC) admits $\mu_s = 0.7$ below $\mu_k = 0.9$. On a
40° slope rest cannot hold the block (it needs 6.31232 N, rest gives 5.26591 N), and sliding would stop it at once
(sliding friction 6.77046 N): Coulomb's law gives it no motion it can keep. The engine stops it each step, and the
block stays with 6.31232 N of friction, above its static ceiling. With $\mu_k \le  \mu_s$ every slope has an answer: below
atan $\mu_s$ rest, above it a slide at an acceleration of at least zero.

## Assumptions

| Id | Statement | Enforced at |
|---|---|---|
| A8.1 | A sliding point's friction is $\mu_k$ times its push, against the sliding; a sticking point's at most $\mu_s$ times it | `constraint._update` |
| A8.2 | A point sticks while its sliding speed's range holds zero; a sticking point still moving at its ceiling slides with $\mu_k$ from the step's start | `friction.sliding_state`, `constraint._broke_loose` |
| A8.3 | Coefficients are plain numbers, at least zero, $\mu_k \le  \mu_s$; a scene may bend it (A0.43): friction that pushes, or static below kinetic | `friction.checked_friction`, `constraint._update` |
| A8.4 | A constraint is kept on velocities, by an impulse along $J^T$ | `constraint.solve` |
| A8.5 | An ideal joint does no work: its power agrees with zero within $\lvert\lambda\rvert \lvert r\rvert$ | `joints.DistanceJoint.power` |
| A8.6 | A persistent contact starts from its last impulse; an impact's impulse is carried neither as a warm start nor as a force, and a separating point starts from none; bodies placed touching at rest begin in contact; a persistent pair is kept across a gap within the slop | `contact.ContactConstraint.warm`, `contact.ContactConstraint.impulses`, `simulation.constraints._carry`, `simulation.constraints.capture`, `narrow.contact` |
| A8.7 | A position correction moves places along $M^{-1} \mathrm{J}^T$, the distance and energy declared | `correction.project` |
| A8.8 | A solve's ranges are estimated: carried, undone, spread, each row's turn within the step at its mean pull, coefficients; each joint row's and each held contact row's spread kept as a vector part | `declared.estimated`, `declared._with_turn`, `within.turned_coefficients` |
| A8.10 | A constraint's force is its impulse over the step; it is known to what the passes left undone | `constraint.Constraint.force`, `simulation.constraints._carry` |
| A8.11 | A pendulum's period by the AGM, its range the bracket; the small-angle period within $k^2/4$ to $k^2/(4(1 - k^2))$ | `elliptic.arithmetic_geometric_mean`, `pendulum.small_angle_error` |
| A8.13 | A rope pulls and cannot push | `joints.RopeJoint` |
| A8.14 | The revolute block's determinant is at least $(1/m_a + 1/m_b)^2$ | `joints.RevoluteJoint.prepare` |
| A8.16 | Each body has a surface; a pair with no row is frictionless | `simulation.surfaces.Surfaces.pair` |
| A8.17 | Friction's work is heat | `simulation.constraints._heat` |
| A8.19 | A held stretch of the calculator, at rest or sliding, kept across steps and checked at each | `simulation.constraints.HOLDING`, `Scene.hold` |
| A8.20 | The constraints are solved after each step at the new places | `simulation.constraints.resolve` |
| A8.21 | A joint island's error is carried in Lohner's turned frame, with the step's own error, the pull's turn within the step among it; its ranges are first-order estimates, D taken at the nominal state and the pull at its mean | `lohner.advance`, `lohner._turning` |
| A8.22 | The scene's choice of error frame, Lohner's or per axis, before a run | `Scene.set_error_frame`, `simulation.constraints._carry_frames` |
| A8.23 | A round body touches at its rim: its offset to the contact is −R n from body b, +R n from body a, its range R's and the normal's, the rows acting there whatever the overlap's depth | `declared._rim`, `declared.wide`, `contact.offset` |
| A8.25 | A round body leaves a convex corner where its ranges decide the corner cannot push, the field's pull alone counted, and allow that it moves away; its force ends and its calculator flies, whether or not other bodies touch | `simulation.contacts._leaving`, `narrow._polygon_disc`, `simulation.constraints._released` |

## Measured results

| Result | Read from |
|---|---|
| The top box of the stack rests 6 micrometres below its start for a second, ±2.876e-5 m, within the 2.875989e-5 m derived from its terms | `tests/test_tier7_stacking.py`, $\mathrm{STACK}_{\mathrm{RESTS}}$ |
| Without memory it sinks 0.506 mm in 0.2 s | $\mathrm{STACK}_{\mathrm{WITHOUT}}_{\mathrm{MEMORY}}$ |
| A steel block holds on 30° steel within 1e-5 m for a second | `tests/test_tier7_block_on_a_slope.py`, $\mathrm{BLOCK}_{\mathrm{HOLDS}}_{\mathrm{ON}}_A_{\mathrm{SLOPE}}$ |
| On 40° steel it slides at 0.404872 m/s after 0.2 s, the law's 0.404874 m/s | `tests/test_tier8_constraints.py`, $\mathrm{BLOCK}_{\mathrm{SLIDES}}_{\mathrm{DOWN}}_A_{\mathrm{SLOPE}}$ |
| The period at 90°, 2.36661 s, and the small-angle bounds at 5° | `tests/test_tier8_constraints.py` |
| A pin, a rope, a rim anchor, a rod per axis and a sliding block each held within their ranges at every step against the true motion | `tests/test_tier8_turn_within.py` |
| Folio 116v: rolling landings 843.30 to 1539.46 punti, 1.18 to $3.77\sigma$ from Galileo's; sliding 997.70 to 1821.75, 14.4 to $17.5\sigma$; each run within 2.5 v dt of its closed form | `tests/test_tier8_folio_shelf.py`, $\mathrm{GALILEOS}_{\mathrm{FOLIO}}_116\mathrm{V}$ |

## Re-openings

1. An impact is never carried (2026-10-09, A8.6). With warm starting on, every bounce went wrong on the step after it.
   A 0.5 kg disc dropped from 1 m onto a floor at $e = 1$, at $\mathrm{d}t = 0.2 \mathrm{ms}$, leaves the floor at 4.43285 m/s in the step
   ending at 0.4514 s, and stood at 13.30 m/s a step later; at $e = 1.2$ the speed went from 5.32 to 15.07 m/s, at
   $e = 0.8$ from 3.55 to 11.52 m/s. The contact began within the bounce's step, and its impulse, (1 + e) m u =
   4.43 N s at $e = 1$, was carried into the next step as a force, $P / \mathrm{d}t = 22 200 N (A8.10)$, and as a warm start. The
   disc had left the floor's margin, so no solve of the next step took that force out, and it added $P / m = 8.87 \mathrm{m}/\mathrm{s}$
   in 0.2 ms. The calculator's cross-check refused at 0.4518 s (15.07 against 24.82 m/s at $e = 1.2)$; A8.6's check
   did not, since it asked only whether the pair had touched the step before. The check now stands on the line of
   the warm start, `ContactConstraint.warm`: a point that is fresh or separating $(u_0 > 0)$ starts from none, and
   `ContactConstraint.impulses` and `_carry` keep the impulses and forces of persisting rows alone. Warm started, the
   disc now rises at 4.43088 m/s at 0.4516 s and 4.39749 m/s at 0.455 s, ±0.0039 m/s, the values without warm
   starting to the last place (`tests/test_tier8_constraints.py`, the warm-started bounce). The first step of a
   resting contact made by a fall now carries nothing into the next, as the first step of a run does. A first form of
   the fix skipped every point with $u_0 > 0$; a resting point's $u_0$ is a few 1e-10 m/s of either sign, so a resting
   stack lost its memory at about one point in six and sank, its top box 0.4995054 m after 1 s where the memory
   holds 0.4999939 m. The bound is now the rate's declared range, and the stack stands at 0.0999970, 0.2999946 and
   0.4999939 m after 1 s, as before the re-opening (`tests/test_tier8_constraints.py`, the resting stack). Left as it
   was: a body whose persisting contact parts beyond the margin keeps one step of its carried force, about g dt,
   2 mm/s at 0.2 ms for a resting body; no scene so far lifts a resting body off its support.

2. A rolling body's ranges (2026-10-09, A8.8 and A8.23). A disc rolling down 30° was refused at 0.098 s, which blocked
   Galileo's folio 116v and the brachistochrone on a bench. Two causes, each traced in *Why a rolling disc's ranges
   grew*: the friction row's arm, p − x, carried the centre's range twice, and the part of the error its spread adds,
   which lies along the direction the rows push, was kept as a box per axis. `declared._rim` takes a round body's arm
   as −R n (A8.23, new), and `declared.geometric` keeps each held contact row's part as a vector, as it kept a joint's
   (A8.8). The nominal rows are unchanged, so no midpoint moved. A rolling disc now holds its ranges for 5 s, the
   speed's range 5e-7 m/s ([the race](preset:ROLLING_RACE), `tests/test_tier8_rolling.py`). The billiard presets'
   rolling ranges fell with it: the cue ball's 1.42857 m/s carries ± 0.0056 m/s from 0.292 s to 0.4 s, where it grew to
   ± 0.25 m/s, and the follow, stun and draw balls carry ± 0.11 m/s, where they grew to ± 0.53 m/s by 0.5 s. The
   ranges stay A8.8's first-order estimates; the rim relation itself is exact geometry, given A7.5.
3. A round body keeps its contact across a rounding gap (2026-10-09, A8.6, in Tier 7's narrow phase). The margin, the
   slop of 1e-5 m, now reaches a disc's contact with a face, a corner or another disc, as it reached two polygons: a
   gap within it is a point of negative depth. A ring set touching a 100 m ramp 45 m up it, 2.7e-15 m off the face by
   rounding, was dropped at its sixth step and fell free (`tests/test_tier8_rolling.py`, the ring across a rounding
   gap). The follow shot's numbers moved with it: the object ball resting on the cloth now begins in contact, and the
   follow cue ball rolls at 0.453283 m/s where it read 0.452581.
4. A round body leaves a convex corner (2026-10-11, A8.25): *The leave rule (A8.25), and what remains*.
5. A round body's rows act at its rim (2026-10-11, A8.23). A 1 cm ball rolling at 1.84 m/s off a 0.7 m table reached
   the floor at 3.7 m/s, 3.4 mm deep after its step. The rows took the manifold's point, the overlap's midpoint, as
   where they act, $R - d/2 = 8.28 \mathrm{mm}$ from the centre, so the friction row read the rolling point's speed as
   $v + \omega  (R - d/2) = 1.8397 - 184.065 \times  0.00828 = 0.316 \mathrm{m}/\mathrm{s}, a$ slide, and its impulse of −0.116 N s left the ball at
   1.72333 m/s and −208.158 rad/s, rolling ever after on a radius of 8.28 mm. The fresh contact's arm in the ranges,
   the point less the centre, carried the centre's range twice, and its spread over the spin of 184 rad/s gave
   ±0.34 m/s and ±86 rad/s in the landing's step, ±0.97 m/s and ±160 rad/s after. Re-opening 2 had taken the rim for
   a held contact's ranges and left the nominal rows as they were; now `contact.offset` gives the rows themselves
   the rim, side R n, and `declared.wide` takes it for a fresh contact too, its range R's and the turned normal's.
   The ball lands with $v + \omega  R = -5.5e-7 \pm  0.0044 \mathrm{m}/\mathrm{s}$, sticks, takes a friction impulse of 1.6e-7 N s, and rolls on at
   1.84 m/s and −184 rad/s with ranges of 3e-9 m/s and 3e-7 rad/s (`tests/test_tier8_folio_shelf.py`). $\mathrm{CHAIN}_{\mathrm{OF}}_{\mathrm{JOINTS}}$,
   $\mathrm{LADDER}_{\mathrm{SLIPS}}, \mathrm{STACK}_{\mathrm{OF}}_{\mathrm{TEN}}, \mathrm{BALL}_{\mathrm{BOUNCES}}_{\mathrm{BACK}}$ and $\mathrm{CUE}_{\mathrm{BALL}}_{\mathrm{SLIDES}}_{\mathrm{THEN}}_{\mathrm{ROLLS}}$ print byte for byte as before;
   $\mathrm{ROLLING}_{\mathrm{RACE}}$'s end is unchanged, its logged impulses' ranges moving at 1e-19; $\mathrm{FOLLOW}_{\mathrm{STUN}}_{\mathrm{DRAW}}$'s follow cue ball,
   which strikes the object ball 0.15 mm deep, ends at 0.453253 m/s where it read 0.453283: its angular momentum
   about the cloth, kept from the blow on, gives $(5 v - 2 R \omega)/7 = 0.453254 \mathrm{m}/\mathrm{s}$, which the run now meets to 1e-6.

### Galileo's folio 116v, at the table's edge

The folio's scene is a ball rolled down a ramp, along a level shelf, off a table's edge and onto the floor. Before the
preset `GALILEOS_FOLIO_116V` existed, the refusal was reproduced on a bare scene: a 1 cm ball rolling at 1.84 m/s, the speed a ball falling 0.3 m down a ramp reaches
$(\frac{1}{2} v^2 = 5/7 g h)$, along a 1.6 m table of height 0.7 m whose edge lies at x = 0.6 m
(`tests/test_tier8_folio_shelf.py`, strict expected failure).

Reading the run, step by step: on the shelf the place's ranges stay at 1e-3 m and the spin's at 0.31 rad/s. At the edge
the spin's range jumps to ±190 rad/s within a step and the place's to ±3.5e-3 m, growing to ±0.09 m by 0.9 s; the corner
test of the narrow phase then refuses: "the disc's centre may lie on the polygon's corner" (A7.3). Its check is the
distance from the centre to the corner, which is $R = 0.01 \mathrm{m}$; the place's range reaches the corner, so the direction from
the corner to the centre is undecided and no push line exists.

The trace, term by term (the flat shelf at 1.84 m/s, 1 cm ball, edge at $x = 0.6 \mathrm{m}$; scratch scene, $\mathrm{d}t = 1 \mathrm{ms})$. Before the
edge the centre's gap $g = c$ − corner has gy $= 0.00999 \pm  5e-5 \mathrm{m}$ and gx $= -0.05 \pm  2.7e-3 \mathrm{m}$ at 0.57 s, so the normal from
the top face is decided (its range is the face's). At 0.597 s gx $= -0.00167 \pm  2.8e-3 \mathrm{m}$: the top face still holds the
ball, and the corner test is not reached, because the centre has not passed the corner's vertical. At 0.598 s
gx

$$
= +0.00017 \pm  2.9e-3 \mathrm{m}, |g| = 0.00999 \mathrm{m},
$$

which is R: the corner branch is taken, the disc's distance is R within its
range, and the corner's normal $n = g / |g|$ is the first quantity with a range it cannot shed. Its direction range is
the gap's range over the distance, $2.9e-3 / 0.00999 = \pm 0.29 \mathrm{rad}, a$ division by a distance of order R. In the same step
the spin's range goes from ±0.31 to ±191 rad/s, and the velocity's from ±2.4e-3 to ±0.26 m/s: the corner row, with arm
−R n (A8.23) and its normal of ±0.29 rad, is the first row to act with this range, and the rolling row's spin inherits
it. Before 0.598 s the same ±0.28 rad angle is present in the gap's ranges, but no row uses it, so the spin's range stays
at 0.31. The jump is therefore the corner row's activation, and no growth of the range before it. The place's range grows from there (±0.09 m by
0.9 s, as the velocity's ±0.26 m/s is carried), until the corner test's distance reaches zero within its range and the
refusal of A7.3 fires at 0.91 s. A scratch scene with a ramp meeting the shelf at a vertex jumps the ranges the same way
at the foot (at 0.6 s), so a vertex shared by two bodies appears to be the same failure. Tier 8's rolling ranges hold on a
round surface (the race, the disc) and jump at a vertex.

The physics of the edge, derived for the ball's centre on a circle of radius R about the corner, with spin ω = v/R
(rolling about a fixed point, the contact velocity is zero) and $I = 2/5 m R^2$, energy $(7/10) m v^2 + m g R \cos  \theta$, the
constant part fixed by the release: a drop h of the centre to the shelf's centre level gives

$$
v^2 = (10/7) g (h + R - R \cos  \theta),
$$

and the normal force from the corner is $N = m (g \cos  \theta  - v^2/R). N$ falls to zero at

$$
\cos  \theta  = (10/17) (1 + h/R)
$$

(at $h = 0, a$ ball set at rest on the top, it is 10/17, the classic result for a rolling ball on a cylinder). The angle
exists only when $h \le  0.7 R$.
Galileo's drops are 0.28 to 0.94 m and a ball of 1 cm radius has $R = 0.01 \mathrm{m}$, so N is negative as the ball reaches the
corner: the ball leaves the edge at once, with its centre at R above the corner and horizontal speed v, and flies with
its spin, the spin unchanged, as no torque acts in the air. A pivot about the edge, with N reaching zero at
some angle, does not occur for these drops: it needs a ball whose radius exceeds 1.4 times the drop. The inertia does
not enter the condition itself: friction acts along the tangent, so the radial equation $m v^2/R = m g \cos  \theta  - N$ holds
for a sliding block, a rolling disc and a rolling ball alike, and the condition for leaving is $v^2 > g R \cos  \theta$ at that
instant. The inertia enters through $v(\theta)$ alone, the 10/7 above. A8.25 ends the contact at the first step boundary
after the centre passes the corner's vertical, late by at most v dt; splitting the step at that instant, or bounding
it as Tier 7 bounds an undecided touch, stays open, a numerical scope call (CLAUDE.md, rule 9) that would change how
every corner contact is decided.

The folio's landing distance is $d = v t_{\mathrm{fall}}$ with $t_{\mathrm{fall}} = \sqrt{2 H / g}$ for a fall H from the table, so $d = \sqrt{20 h H / 7}$
after the 5/7 factor; the power of h is ½. H is the one value the energy law needs beyond the folio's ten numbers.

### The leave rule (A8.25), and what remains

A8.25 (re-opening 4, 2026-10-11) ends a round body's corner contact where the ranges decide that the corner would have to
pull, $v_{\mathrm{perp}}^2 > R (-f \cdot  n)$ with the lower bound of $v_{\mathrm{perp}}^2$ against the upper bound of R (−f · n), and allow that the
body moves away, v · n > 0 at its upper bound. The direction is not decided: at the edge the corner's normal carries
±0.29 rad, and v · n spans both signs; the test excludes only a body surely moving into the corner. f is the field's
pull alone; a force applied by the scene or by another body is not counted, so a ball pressed onto a corner by a
spring would leave too early. The hook is `contacts._leaving`, passed
into the narrow corner branch, which returns apart; `constraints._released` starts the body's calculator in free
flight at the same step boundary, from its velocity and spin, with the planet's pull. Before the switch the
calculator held the ball at the shelf's height (its phase carried the contact's force), and the declared ranges failed
against the simulated fall at 0.599 s. The test (`tests/test_tier8_folio_shelf.py`) passes: at 0.9 s the ball's place
lies on the free fall's parabola from the edge within the range and the first-order lag of ½ g dt t, 1.5 mm at 0.302 s
of flight, which the step's own error is (the lag of the section above; the sim sits 1.7 mm above the parabola, the
range 1.5 mm).

The landing, as first run at 2a392bff, met no corner test: the floor's top face decides (the centre lies beyond it
by 6.6 mm and beside it along x, the floor's corners 4.3 m and 5.7 m away), and the run went on. What failed was the
landing's rows, traced in re-opening 5 below: the ball reached the floor 3.4 mm deep after its step, its friction
row took the overlap's midpoint as the arm and read a rolling ball as sliding, and the ranges grew to ±0.97 m/s and
±160 rad/s. The refusal recorded above came from the edge's ranges before A8.25, ±0.09 m on the place.

A body that leaves every constraint while other bodies still touch is released the same way as a lone one
(`constraints._released`, A8.25): its contact's force is dropped and its calculator starts free flight. In a scene
of ten lanes the first sliding ball left its shelf with nine others still touching, kept its held calculator and its
contact's force, and failed validation one step later (16.0058 m, 0.78831 m simulated against 0.788295 m).

### Galileo's folio 116v, end to end

[The folio's five heights](preset:GALILEOS_FOLIO_116V) run on ten lanes, five rolling and five sliding, each a table
828 punti high with a 1 cm ball 2 cm back from its edge at the ramp's foot speed. The rolling ball's speed comes from
energy with the turning share:

$$
\frac{1}{2} m v^2 + \frac{1}{2} (2/5 m R^2)(v/R)^2 = (7/10) m v^2 = m g h,
$$

so $v^2 = (10/7) g h$; the sliding
ball keeps $\frac{1}{2} m v^2 = m g h$. Off the edge it falls H in $\sqrt{2H/g}$, so $d = \sqrt{20 h H / 7}$ rolling and $\sqrt{4 h H}$ sliding, in
punti whatever the punto's length and g. The ramp and its kink into the shelf are not modelled.

The table's height, 828 punti, is Drake's reading as quoted in the secondary accounts; it was not checked against
Drake (1979), Naylor or Hill, which were out of reach, and stands as quoted and unverified
(`datasets/galileo.py`, `TABLE_116V`). Two further secondary accounts read the folio the same way: the Museo Galileo's catalogue abstract of a re-reading of the page names the usual reading, horizontal projections after terminal falls of 828 punti; and an abstract of the Italian National Institute for Astrophysics (INAF, 2023, indico.ict.inaf.it, event 2338, contribution 15331) sets the apparatus 828 punti, 77.7 cm, above the floor, a punto of 0.938 mm. Neither is a primary reading; Drake (1973, Isis 64), Hill (1988, Isis 79) and Naylor (1980, Isis 71) remain to be consulted. The punto, 0.94 mm (Drake 1990, p. 10), with his other reading of 29/30 mm
0.027 mm away, sets the drawing's scale alone. Galileo's distances carry no uncertainty; their scatter about
$d = c h^{1/2}$ with c fitted is 1.41 % with four degrees of freedom, $\sigma  = 11.3$ to 21.1 punti (DATA.md, rule 3), which tests a
coefficient set from elsewhere and cannot test the power ½.

| h (punti) | Galileo | rolling run | $\sqrt{20hH/7}$ | $\sigma$ from it | sliding run | $\sqrt{4hH}$ | $\sigma$ from it |
|---|---|---|---|---|---|---|---|
| 300 | 800 | 843.30 | 842.45 | 3.77 | 997.70 | 996.79 | 17.47 |
| 600 | 1172 | 1192.45 | 1191.40 | 1.18 | 1411.28 | 1409.68 | 14.40 |
| 800 | 1328 | 1376.76 | 1375.71 | 2.55 | 1629.63 | 1627.76 | 16.03 |
| 828 | 1340 | 1401.01 | 1399.58 | 3.16 | 1657.44 | 1656.00 | 16.75 |
| 1000 | 1500 | 1539.46 | 1538.09 | 1.80 | 1821.75 | 1819.89 | 15.14 |

At $\mathrm{d}t = 0.2 \mathrm{ms}$ each run lies 0.85 to 1.87 punti beyond its closed form, within 2.5 v dt: the leave at the first step
boundary past the corner (at most v dt), the landing read at the end of its step (at most v dt), and Euler's lag of
½ g dt t met at v_y = g t (at most ½ v dt). The rolling ball lands rolling and rolls on at 3.30438 ± 4e-8 m/s and
−330.438 rad/s (from 828 punti). The rolling law agrees with three distances and is in tension with two; every
prediction lies 1.7 to 5.3 % beyond Galileo's figure, the direction a loss at the ramp's foot and rolling resistance
would give. The sliding law disagrees with all five. The folio's power, 0.5152 ± 0.0148, lies $1.03\sigma$ from ½.

The five comparisons are not five independent tests. Their $\sigma$ is the fit's residual scatter, an estimate from four
degrees of freedom and itself uncertain by about $1/\sqrt{8}, 35$ %, so a separation of k such $\sigma$ is weaker than k standard
uncertainties: 3.77 of them carry the two-sided chance of $2.3\sigma$ under Student's t with four degrees of freedom. The
quantity the scatter can test is the coefficient c of $d = c h^{1/2}$, common to the five. Fitted, $c = 46.994 \mathrm{punti}^{1/2}$, its
$\sigma$ estimated from the scatter as $s/\sqrt{5} = 0.63$ %; the rolling law with $H = 828$ punti gives $\sqrt{20 H / 7} = 48.639, 3.50$ %
above, 5.5 such $\sigma  (2.8\sigma$ under Student's t), and the sliding law $\sqrt{4 H} = 57.550, 32$ of them. With the table at 828
punti the rolling law matches the folio's shape, the power ½, and misses its scale by 3.5 %, the same on every lane.
The scale asks for a table of 773 ± 10 punti, or a ball that reaches the shelf with 6.6 % less energy than the drop
gives, a loss where the ramp meets the shelf; neither the table's height nor that loss is measured here.
`tests/test_tier8_folio_shelf.py` runs the lanes from 828 punti against the closed form and the verdicts.

## Left out, and departures from the spec

- Soft constraints, joints with stiffness and damping: forbidden by the spec, Tier 9's springs.
- A weld joint: the spec's scope names it, and no scenario needs one; it waits for a scenario.
- Joint motors, angle limits, 3D joints; a direct solver for the complementarity problem; friction that varies with
  speed or with the time at rest (Coulomb's own repose, Dieterich); rolling resistance.
- The ranges are first-order estimates, in Lohner's frame and per axis: the step's Jacobian is taken at the nominal
  state, and its enclosure over the set by interval evaluation (Lohner 1987; Nedialkov and Jackson) waits; each row's turn
  within the step takes the pull at its mean.
- Lohner's frame carries islands of distance joints at bodies' centres; a revolute joint, a rope, an anchor off a
  body's centre and an island with contacts keep their ranges per axis. A swing's range in the frame grows by each
  step's own error, added by its size; a smaller step or a shadow run at half the step is the remedy (see "What
  remains").

## The trigger to leave

`tests/test_tier8_hung_from_a_spring.py`: a 1 kg block hangs from a ceiling on a distance joint where a 100 N/m spring
would hang it. Pulled 5 cm down and released, a spring bounces it with the period $2\pi  \sqrt{m / k} = 0.62832 s. A$ joint is
rigid: projection puts the block back on the joint at the first step, and its height then changes by the joint's
violation alone. Soft constraints are forbidden at Tier 8, so no Tier 8 call can make it bounce. A strict expected
failure. `tests/test_tier8_falling_chain.py` adds the falling slinky: a chain of rigid links falls at g from the first
step, where a real slinky's bottom waits about 0.3 s for the news of the release.

## Concept to code

| Concept | Code |
|---|---|
| A constraint, its rows | `engine/tier8_constraints/constraint.py`, `rows.py` |
| The contact with friction and memory | `contact.py`, `friction.py` |
| The declared ranges | `declared.py` |
| Joints | `joints.py` |
| Position correction | `correction.py` |
| The AGM and the period | `elliptic.py`, `pendulum.py` |
| The scene's step | `simulation/constraints.py`, `simulation/surfaces.py` |
| The data | `simulation/datasets/friction.py` |
| The presets | `simulation/presets/tier8.py` |

## Literature

- R. E. Moore, *Interval Analysis*, Prentice-Hall, 1966: the wrapping effect of a box per axis around a turning set.
- R. J. Lohner, "Enclosing the solutions of ordinary initial and boundary value problems", in E. Kaucher, U. Kulisch
  and C. Ullrich (eds.), *Computer Arithmetic*, Teubner, 1987, 255 to 286; and his Karlsruhe dissertation, 1988: the
  error carried as a box in a frame the step's Jacobian turns, kept square by a QR factorisation.
- C. F. Dunkl and K. S. Williams, "A simple norm inequality", *American Mathematical Monthly* 71 (1964), 53 to 54:
  $|g / |g| - h / |h|| \le  2 |g - h| / (|g| + |h|)$ in an inner product space.
- Erin Catto, "Fast and Simple Physics using Sequential Impulses", GDC 2006: the passes, the clamp of the total
  impulse, warm starting; "Understanding Constraints", GDC 2014: the row J, the impulse along $J^T, K = J M^{-1} \mathrm{J}^T$.
- box2d-lite (Erin Catto, `erincatto/box2d-lite`), `Arbiter.cpp` (the feature pairs, warm starting, friction clamped
  by $\mu$ times the normal impulse) and `Joint.cpp` (the revolute joint's 2 × 2 block).
- Randy Gaul, `ImpulseEngine` and its blog series: the same pipeline, worked more slowly.
- MIT 8.01, Fall 1999, Walter Lewin, Lecture 8, "Frictional Forces": static and kinetic friction, the block on the
  tilted plane, $\mu_s = \tan  \theta$.
- G. Amontons, "De la résistance causée dans les machines", 1699 (1702); C. A. Coulomb, *Théorie des machines
  simples*, 1781 (1785); L. Euler, "Sur le frottement des corps solides", 1748 (1750); F. P. Bowden and D. Tabor,
  *The Friction and Lubrication of Solids* (1950); I. M. Hutchings, "A note on Guillaume Amontons and the laws of
  friction", Proc. IMechE Part J (2021).
- I. M. Hutchings, "Leonardo da Vinci's studies of friction", Wear 360-361, 51-66 (2016),
  [manuscript](https://www.ifm.eng.cam.ac.uk/uploads/Hutchings_Leonardo_Friction_2016_v2.pdf); A. A. Pitenis,
  D. Dowson and W. G. Sawyer, "Leonardo da Vinci's friction experiments: an old story acknowledged and repeated",
  Tribology Letters 56, 509-515 (2014), [doi:10.1007/s11249-014-0428-7](https://doi.org/10.1007/s11249-014-0428-7);
  L. Euler, E143, [Euler Archive record](https://scholarlycommons.pacific.edu/euler-works/143).
- C. F. Gauss, the arithmetic-geometric mean and its link to the elliptic integral (1799).
