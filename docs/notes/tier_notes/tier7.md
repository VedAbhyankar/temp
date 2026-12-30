# Tier 7: shapes that touch, and the impulse at a contact point

Tier 6 closed on two boxes 0.2 m square. The upper one tilts 30°, falls at 2 m/s and turns at 5 rad/s. The lower one
turns at −5 rad/s. The upper box's lowest corner strikes the lower box's top face 0.0366 m to the left of both centres.
A blow through a centre would move a box and leave its spin alone.

This one lands off both centres, so it must change both spins. Tier 6 could turn a box under a torque. But it had no way
to find where two shapes touch, and so no point to apply a blow at. Tier 4's collisions act along the line between two
centres, between points.

Tier 7 finds the point. Its answer for the two boxes, with $e = 0.5$: the corner closes on the face at 2.366 m/s. The
floor of the lower box pushes back with an impulse of 1.47758 N s. The corner leaves at 1.18301 m/s. The spins change
from +5 and −5 rad/s to −3.11249 and +3.11249 rad/s (`tests/test_tier7_contacts.py`, Tier 6's trigger in Tier 7's
vocabulary). The blow moves and turns each box, as the blow's place demands.

To get there Tier 7 asks four questions of every pair of shapes, in order. Which pairs might touch? Do they touch?
Where, and along which line? What impulse at that place sends them apart as the bodies demand?

This is the pipeline of every rigid-body engine since Erin Catto's box2d-lite: broad phase, narrow phase, contact
manifold, sequential impulses (`physics/collision/`). The simulation runs it after every step in contact mode. Static
bodies stand for floors and walls, and each pair has a coefficient of restitution (`simulation/contacts.py`,
`simulation/scene.py`).

## Scope

### In

An outline for a disc and for a box with a height. The broad phase over every pair's bounding boxes. The separating axis
test for two discs, a disc and a box, and two boxes. The contact manifold: a unit normal, a depth and up to two points.
The impulse at a contact point, which changes linear and angular velocity together.

The coefficient of restitution e, for the scene and for a pair. Static bodies. Several points solved together by
sequential impulses, ten passes a step. The ranges a contact's result carries. Every contact logged and checked against
the laws it must keep.

Forbidden at this tier (spec, Tier 7). Friction. Joints and every constraint besides a contact. Warm starting and
contacts that persist from one step to the next. Collision in three axes.

### Trigger to leave

Three boxes stacked on a floor sink and tilt, and their ranges grow until the step refuses at 0.246 s
(`tests/test_tier7_stacking.py`, see *The trigger to leave*).

## The lesson

### Which pairs to test

Two shapes can touch only if the smallest boxes with sides along the axes that hold them, their bounding boxes, overlap.
A disc of radius r at c has the box c ∓ (r, r). A box turned by $\theta$ has the box from its corners' least to their
greatest coordinates. On each axis the two boxes' intervals either overlap or lie one below the other. If on some axis
one interval lies surely below the other, the shapes are surely apart (A7.2).

The engine tries every pair, N (N − 1) / 2 of them. The engine skips two static bodies, since neither moves. The
three-box stack has a floor and three boxes, 6 pairs. The broad phase passes on the 3 pairs whose boxes touch (floor and
Box 1, Box 1 and Box 2, Box 2 and Box 3) and drops the other 3. A finer search, a grid or a tree, waits for a scene slow
without it.

### The separating axis test

#### Why it must be so

Take two convex shapes that do not overlap. A segment joins the point of one nearest the other to the point of the other
nearest it. The line through its middle, at right angles to it, has one shape wholly on each side. So two convex shapes
are apart exactly when some line separates them.

For two convex polygons, the engine can always take the separating line along one of their faces. So it is enough to try
each face's outward normal n as an axis. Through a corner v of that face, the other polygon's corners w lie at signed
distances n · (w − v). The least of them is the separation along that axis (A7.3). Any separation above zero is a gap,
and the shapes are apart. Two discs are apart when the distance between their centres exceeds the sum of their radii.

A disc and a box, when the disc's centre lies farther than r beyond some face's line, or beyond the nearest corner
(Gregorius; box2d-lite's `Collide`).

#### What breaks without it

A test along the axes alone, the bounding boxes, says two boxes touch when a turned box's empty corner region overlaps
another. The engine would then push the pair apart across a visible gap. The broad phase keeps such pairs for the narrow
phase, which decides.

#### The numbers

In [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER) the box's lowest corner reaches the floor's top face in the
step ending at 0.2528 s, 0.149 mm below it. The floor's face normal (0, 1) gives the separation −0.000149 m, the largest
of the axes. Every other axis overlaps more: the floor's top face is the reference face.

### The contact manifold

Where the shapes overlap, the axis of least penetration, the largest separation, picks the reference face. The contact
pushes along its normal n, from the first body toward the second (A7.4). The engine clips the second body's face most
nearly opposite n, the incident face, to the strip between the reference face's side lines. Each of its corners that
lies beneath the reference face is a contact point, with its depth, placed halfway between the two surfaces. A box lying
flat on a floor gives two points, its two bottom corners.

A box on its corner, one. Two discs, one, on the line of centres. Where the engine chooses the place along n does not
matter for the turning: r × n is unchanged when r moves along n.

Faces that tie within the ranges for the reference, and are not parallel, would give different normals. The manifold
flags it, and it estimates the contact's range (A7.4, A7.16).

### The impulse at a point

#### Why it must be so

A frictionless surface can only push along its normal: a push with a part along the surface would be friction. The push
lasts far shorter than a step. So the engine takes it whole, as an impulse $J = j n$ at the point p, on the second body,
and −j n on the first. 

This is Newton's third law, at one point. Each body's material at p moves at
$v + \omega  r\perp$, where $r = p - x$. Here r is the point's offset from the body's centre, and
$r\perp  = (-r_y, r_x)$ is r turned a quarter turn. The closing speed is the part of the difference along n,

$$
u = n \cdot  v_b + (r_b \times  n) \omega_b - n \cdot  v_a - (r_a \times  n) \omega_a,
$$

below zero while the points approach, using $n \cdot  r\perp  = r \times  n$. The impulse moves each centre by ±j n / m.
It turns each body by ±j (r × n) / I (Tier 6's torque, integrated over the blow), and so changes u by j K, with

$$
K = 1/m_a + 1/m_b + (r_a \times  n)^2 / I_a + (r_b \times  n)^2 / I_b.
$$

#### Restitution

Newton found with pendulum balls that two bodies part with a relative speed in a fixed ratio to the speed they met with.
He swung the balls into each other. That ratio holds whatever that speed. It is e, the coefficient of restitution. So u'
$= -e u$, and $j K = u$' $- u = -(1 + e) u$ gives

$$
j = -(1 + e) u / K (A7.5, A7.6).
$$

#### Why e lies within 0 and 1

The work an impulse does at a point is j times the average of the closing speeds before and after. So the kinetic energy
changes by

$\Delta{}K = j (u + u$')

$$
/ 2 = -(1 + e) u / K \times  (1 - e) u / 2 = -(1 - e^2) u^2 / (2\mathrm{K}).
$$

At $e = 1$ the energy keeps its value exactly; below 1 it falls; at $e = 0$ the points stay together and the most energy
goes. An e above 1 would make energy from nothing: a ball at $e = 1.2$ would rise 1.44 times higher at every bounce. The
engine refuses an e outside 0 to 1 (A7.6). And a contact pushes, so $j \ge  0$: a point already separating gets nothing,
and the engine clamps the total impulse at a point at zero (A7.6). Surfaces that could pull would glue a ball to the
floor.

#### What breaks without the point

Push the box of [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER) through its centre, as Tier 4's collision
would, and it bounces without turning. Push it at the corner and it turns. The same box set level before the run lands
on two corners at once at 0.2856 s, each taking 4.20698 N s. It leaves at 1.40 m/s with its spin
$7.1 \times  10^{-7} \pm  7.3 \times  10^{-7} \mathrm{rad}/\mathrm{s}$, zero within its range. Two equal blows at equal
and opposite offsets turn it by equal and opposite amounts.

#### A world without friction

A domino on a table topples because friction holds its foot while a blow near its top turns it. In
[Dominoes on ice skate](preset:DOMINOES_ON_ICE) the ice holds nothing. Two dominoes meet face to face. The push acts at
two corners straddling the centre, and their turning effects cancel. Each struck domino skates off upright at 1 m/s and
the striker stops, as in a cradle.

#### At a wall

A frictionless wall changes the part of a velocity across it, to −e times itself, and passes the part along it
unchanged, so $\tan  \theta_{\mathrm{out}} = \tan  \theta_{\mathrm{in}} / e$. In
[A ball off a wall](preset:BALL_OFF_A_WALL) two 0.2 kg balls meet a wall at 2 m/s, 30° from its normal, at 0.5197 s. The
one at $e = 1$ leaves at (−1.73205, 1) m/s, 30° from the normal. The one whose pair with the wall has $e = 0.5$ leaves
at (−0.866025, 1) m/s, 49.1°, its kinetic energy 0.175 J of 0.4 J, the 0.225 J of $(1 - e^2) \frac{1}{2} m u_n^2$. Two
perpendicular walls reverse both parts. In [A corner sends a ball back](preset:CORNER_SENDS_IT_BACK) a ball at (2, −1)
m/s leaves the corner at (−2, 1) m/s. Its path out is $0.2 / \sqrt{5} = 9 \mathrm{cm}$ beside its path in, as a corner
cube on the Moon returns a laser pulse to its telescope.

#### The numbers

The box, 2 kg and 0.4 m by 0.2 m, has $I = m (w^2 + h^2)/12 = 0.0333 \mathrm{kg} \mathrm{m}^2$. Its corner is at
$r = (-0.123205, -0.186603) m$ from its centre and $n = (0, 1)$, so $r \times  n = r_x = -0.123205 \mathrm{m}$ and
$K = 1/2 + 0.123205^2 / 0.0333 = 0.95538$ per kg. It meets the floor at $u = -2.48255 \mathrm{m}/\mathrm{s}$; with
$e = 0.5, j = 1.5 \times  2.48255 / 0.95538 = 3.8977 N s$, as the run gives, 3.89773 N s. The box's velocity becomes
$-2.48255 + 3.8977 / 2 = -0.5337 \mathrm{m}/\mathrm{s}$, the run's −0.533689 ± 0.0015 m/s, and its spin
$3.8977 \times  (-0.123205) / 0.0333 = -14.41 \mathrm{rad}/\mathrm{s}$, the run's −14.4066 ± 0.011 rad/s: clockwise,
since the push acts left of the centre. The energy lost,
$(1 - 0.25) \times  2.48255^2 / (2 \times  0.95538) = 2.4191 \mathrm{J}$, is the run's 6.16307 J before less 3.74399 J
after.

### What a contact keeps

The impulses on the two bodies are equal and opposite, so the pair's momentum stays the same. They act at one point, so
their moments about any point cancel: $r \times  J + r \times  (-J) = 0$. The pair's angular momentum,
$\Sigma  (x \times  m v + I \omega)$, stays the same about every point (A7.5). Energy stays the same at $e = 1$ alone.

#### The numbers

In [Two discs meet off centre](preset:DISCS_MEET_OFF_CENTRE) a 1 kg disc of radius 0.1 m slides at 2 m/s and spins at 5
rad/s. It moves toward a disc like it at rest, 0.1 m to one side. The normal makes 30° with the motion. A disc's contact
point lies on the line through its centre, so $r \times  n = 0$ for each, and neither spin changes. Along n the equal
masses swap their velocity components. So the resting disc leaves at $2 \cos  30\circ  = 1.7321 \mathrm{m}/\mathrm{s}$
and the moving one at $2 \sin  30\circ  = 1 \mathrm{m}/\mathrm{s}$, at right angles.

The log records the contact at 0.4134 s with momentum (2, 0) kg m/s before and (2 ± 0.014, 0 ± 0.011) after. Angular
momentum about the origin −0.075 before and $-0.075 \pm  0.0016 \mathrm{kg} \mathrm{m}^2/s$ after. Energy 2.0625 J
before and 2.0625 ± 0.023 J after (A7.17). At $e = 0.5$ the same discs keep their momentum and angular momentum and lose
energy. They close along n at $u = \sqrt{3} \mathrm{m}/\mathrm{s}$, with $K = 1/m_a + 1/m_b = 2$ per kg, so

$$
\Delta{}K = -0.75 \times  3 / 4 = -0.5625 \mathrm{J},
$$

and the run reads 2.0625 J before and 1.50001 ± 0.016 J after.

#### The numbers, on a rod

In [A rod struck at its centre and off it](preset:ROD_STRUCK_OFF_CENTRE) two 1 kg pucks at 1 m/s strike two 1 kg rods, 1
m by 5 cm. The rods have $I = (0.0025 + 1)/12 = 0.0835417 \mathrm{kg} \mathrm{m}^2$, at $e = 1$. At the centre
$r \times  n = 0$: the puck stops and the rod slides at 1 m/s without turning. At $d = 0.45 \mathrm{m}$ off centre,
$K = 1 + 1 + d^2/I = 4.42394$ and $j = 2 / K = 0.452086 N s$: the rod slides at 0.452086 m/s and turns at 2.43517 rad/s,
clockwise. The puck goes on at 0.547914 m/s. The run's readings are these, ± 0.00011. The 0.5 J splits: 0.150 J to the
puck, 0.102 J to the rod's sliding and 0.248 J to its turning.

#### The numbers, in a row

In [A Newton's cradle of discs](preset:NEWTONS_CRADLE) five equal discs at $e = 1$ pass a blow of 1 N s along the row in
6.2 ms. Each pair swaps velocities. The last leaves at 1 ± 0.015 m/s. The row's momentum, 1 kg m/s, and its energy, 0.5
J, stay the same. Only one disc can leave: two at 0.5 m/s would carry the momentum and half the energy.

#### What breaks without it

An impulse given to one body of the pair and withheld from the other would move the pair's centre of mass with no
outside cause. Two discs that met would leave faster together than they came. The contact log checks every island of
moving bodies against its momentum, its angular momentum. It checks its energy where every pair has $e = 1$, and it
fails the step where a step breaks a law the contact must keep (A7.17).

### A body that never moves

A floor is the limit of a body of infinite mass and moment of inertia: $1/m = 1/I = 0$. So it drops out of K, and no
impulse moves it (A7.8). It stands outside the system, and its push changes the system's momentum. In
[A ball bounces back to its height](preset:BALL_BOUNCES_BACK) the ball's momentum turns from −2.21642 to +2.21642 kg m/s
at the first bounce. It comes from the floor's impulse of 4.43285 N s, 2 m u. 

In [A superball in a closed box](preset:SUPERBALL_IN_A_BOX) the walls' normals are level and the floor's and ceiling's
upright. So the walls change $v_x$ alone and the floor and ceiling $v_y$ alone. At $e = 1$ the ball's mechanical energy
reads 2.09583 ± 0.2 J after nine contacts against 2.09101 J at the start.

The scene's Laws table no longer promises momentum or angular momentum where a static body can push. No longer promises
energy where a pair with e below 1 can meet (A7.18).

### Several points at once

A box lying flat on a floor touches at two points. A stack of three boxes at six. Each point's impulse changes the
closing speed at the others. 

Sequential impulses take the points one after another. Each time, they apply the change of impulse that brings that
point's closing speed to its target. That target is −e times the closing speed before the solve. The change is dj
$= (b - u) / K$, with the point's total impulse P at zero or above, P ← max(P + dj, 0). Only the change of P applied
(Catto's accumulated impulse).

This is the Gauss–Seidel iteration on the points' equations, and it converges over many passes. Tier 7 makes ten passes
a step, box2d-lite's count, and keeps no memory from the step before (A7.7). What each point's closing speed still lacks
of its target after the passes is its residual, measured.

#### The numbers

At the stack's first step the floor's two corners take 0.01151 and 0.01297 N s, Box 1's top 0.00726 and 0.00844, Box 2's
0.00355 and 0.00419. Each pair's second corner takes more, since the first comes first in the solve and the second
closes what remains. And the impulses fall short of the weight's for the step, $m g \mathrm{d}t = 0.00982 N s a$ box.
Box 3 keeps −0.00208 m/s and starts to turn at 0.00765 rad/s ([Three stacked boxes drift](preset:THREE_BOX_STACK)).

### The ranges a contact carries

The solve runs on the bodies' nominal velocities and the contact's nominal geometry, every rounding counted, as an
integrator runs on its state. It then declares what it leaves out (A7.9, A7.10):

- the ranges the velocities had before the contact, carried through the solve;
- the lag: the engine finds the contact at the end of a step. The contact began up to a step earlier, in a state
  that differs by one step's motion;
- with several points, each point's residual.

For a single point, the solve is a map of the island's velocities w (each moving body's $v_x, v_y$ and $\omega)$, whose
closing speed is $u = c \cdot  w$. Its map is $f(w) = w + (h(u) - u) d$, with $d = M^{-1} c^T / K$, so that
$c \cdot  d = 1$. Here $h(u) = -e u$ for an approaching point, and $h(u) = u$ for a separating one. Since h has slopes
−e and 1, any two velocities $w_0$ and $w = w_0 + \delta$ map to velocities that differ by
$\delta  - \lambda  (c \cdot  \delta) d$ with $\lambda$ between 0 and 1 + e. Each component is largest at an end of that
interval, so it is bounded by the larger of $|\delta_i|$ and $|(S \delta)_i|, S = I - (1 + e) d c^T$. 

Working S over every geometry the step allows gives a proven bound. The lag adds
$(1 + e) |d_i| \Sigma_j |c_j| |a_j| \mathrm{d}t$. That is the change of the closing speed over a step under each body's
acceleration a through the step (A7.20). The engine widens each place and angle by the change of velocity the contact
can make times the step.

This holds for a fresh pair, surely apart at the end of the step before, whose touching, closing and faces the ranges
decide (A7.16). Otherwise the engine estimates the bound: S is the solve's derivative along its own run. It finds S by
replaying the passes on a unit change of each velocity, and it adds the residuals.

The penetration stays as it is: an impulse changes velocities. Moving a body out of another would move it by no law
of motion (A7.11).

#### The numbers

The discs' contact is proven, its velocities after carrying ±0.0069 m/s. The line of centres can turn by
$2 \times  2 \mathrm{m}/\mathrm{s} \times  0.1 \mathrm{ms} / 0.2 \mathrm{m} = 0.002 \mathrm{rad}$ in the step, and the
impulse with it. The engine estimates the ball's first bounce: its height carries forward Euler's declared ±0.44 mm,
more than the 0.05 mm it went into the floor. So the ranges cannot say it touched within this step.

### The contact step

After each step the engine checks it against the calculator, the scene runs the pipeline (A7.15). The broad and the
narrow phase try its static bodies and its rigid bodies with an outline. The engine groups the touching pairs into
islands of bodies in contact and solves them. The engine applies the result. 

Each touched body begins a new stretch of
its calculator and its turning calculator. It starts from the velocity and spin the contact set, as Tier 4's collisions
did (A4.11). Its watches start over. The engine logs and checks each island (A7.17).

A body without a shape, a rod and a dumbbell pass through, as at the tiers before (A7.13). A contact the step cannot
resolve fails the step and names why: ranges too wide to place an outline. Two discs can have no line between their
centres. Gravitation between bodies may pull a touched body, which bounds no acceleration through the step (A7.19).

### What a rigid body leaves out

#### The idealisation

In [A box lands on its corner](preset:BOX_LANDS_ON_A_CORNER) the floor pushes at one corner. In the same step the box's
highest corner, 0.45 m away, already moves sideways at
$2.7 \mathrm{m}/\mathrm{s}, \omega  r_y = 14.4 \times  0.187 \mathrm{m}/\mathrm{s}$. Nothing in the box carried the news
there. A rigid body moves as one, the limit of a material in which sound travels infinitely fast (A7.21).

#### What a real body does

A push travels through a solid as a wave at the speed of sound. Along a thin bar the wave moves at $\sqrt{E/\rho}$, the
stiffness over the density. In a body wide compared with the wave's length, at the faster bulk speed. For iron the CRC
Handbook's table of the speed of sound gives 5960 m/s in bulk and 5200 m/s along a thin rod. A push takes
$1 \mathrm{m} / 5200 \mathrm{m}/\mathrm{s} = 0.19 \mathrm{ms}$ to cross a 1 m bar.

A figure of 0.17 ms for the same bar takes the bulk speed, 1 m / 5960 m/s. A bar thinner than the wave is long carries
the slower extensional wave. A contact between two balls lasts as long as the balls take to squash and spring back.
Hertz's theory of elastic contact gives its duration as $t = 2.87 (m$*² / (R* E*² $V))^{1/5}$. Here m* and R* are the
reduced mass and radius and E* the reduced stiffness (Johnson, *Contact Mechanics*, §11.1). For two steel balls 25 mm
across meeting at 1 m/s, with the handbook's typical $E = 2.0 \times  10^{11} \mathrm{Pa}, \nu  = 0.3$ and
$\rho  = 7850 \mathrm{kg}/\mathrm{m}^3$, it is $7.7 \times  10^{-5} \mathrm{s}$, about 0.08 ms. Sound crosses one ball
in $25 \mathrm{mm} / 5960 \mathrm{m}/\mathrm{s} = 4$ µs, twenty times faster.

#### What the idealisation changes

For two bodies meeting once, almost nothing: the contact lasts 0.08 ms against steps of 0.1 to 1 ms. The bodies leave
with the velocities the impulse gives. For a row of touching bodies it changes the answer. In a cradle of real steel
balls the blow is a wave that spreads as it runs down the row. The end balls drift: the last leaves a little slower than
the first arrived, the next to last follows it slowly.

The first does not quite stop (Herrmann and Seitz, 1982). The engine's
[A Newton's cradle of discs](preset:NEWTONS_CRADLE) leaves 2 mm gaps between its discs. So the blow passes as four
separate contacts, each one an instant. Touching rigid discs would be a stack of simultaneous contacts, which sequential
impulses solve one point at a time. A real billiard break spreads its impulse through the rack in the same way.

#### Where the delay comes back

Tier 9 gives springs, and a body built of masses and springs carries a push at a finite speed. A slinky dropped from its
top end falls with its bottom end still until the wave of released tension reaches it. Tier 11 relaxes instantaneous
action for every force.

### The bounce, in the Earth's potential

#### The law

A ball dropped onto a floor rises after the bounce to $e^2$ of its height, h' $= e^2 h$. Derived from energy: falling
through h it meets the floor at u with $\frac{1}{2} u^2 = g h$. It leaves at e u and rises until
$\frac{1}{2} (e u)^2 = g h$', so h' $= e^2 h$.

#### In the Earth's 1/r potential

The scene has no uniform g: `set_planet("earth")` pulls with $G M / r^2$. The ball's centre falls from $r = R + h$ to R,
R its distance from the Earth's centre at the contact (6 371 008.8 m + 0.1 m), and gains
$u^2 = 2 G M (1/R - 1/(R + h)) = 2 G M h / (R (R + h))$. Rising at e u to R + h', it stops when 2 G M h' / (R (R + h'))
$= e^2 u^2$, so

h' / (R + h') $= e^2 h / (R + h), h$'

$$
= e^2 h / (1 + (1 - e^2) h / R).
$$

For $h = 1 \mathrm{m}$ and $e = 0.5$ the factor is

$$
1 - 0.75 / 6 371 008.9 = 1 - 1.18 \times  10^{-7},
$$

and the two formulas differ by 0.03 µm on the first bounce's 0.25 m. At $e = 1$ the factor is 1 exactly: the ball comes
back to its height in the 1/r potential too.

#### The numbers

In [Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER) the ball's lowest point tops at 0.2503 ± 0.0027 m, 0.0627
± 0.0048 m and 0.0156 ± 0.0061 m. Each range holds the 1/r prediction, 0.25, 0.0625 and 0.015625 m less a few hundredths
of a micrometre. The difference between the two predictions is a hundred thousand times smaller than each range. In
[A ball bounces back to its height](preset:BALL_BOUNCES_BACK), with $e = 1$, the tops come at 1.10089 ± 0.0044 m and
1.10177 ± 0.012 m for the centre, each holding 1.1 m. The run creeps up 0.9 mm a bounce, forward Euler's energy drift
(Tier 3), declared in the ranges. On the Moon the same ball tops at the same heights, 0.2502, 0.0626 and 0.0156 m, at
1.665, 2.498 and 2.916 s: the times scale by

$$
\sqrt{9.82022 / 1.62422} = 2.459,
$$

and g cancels from the heights ([The same bounce on the Moon](preset:BALL_BOUNCES_ON_THE_MOON)).

#### A universe whose restitution passes 1

A contact with e above 1 gives back more speed than it met. In
[A ball bounces higher each time](preset:BALL_BOUNCES_HIGHER) a 0.5 kg ball dropped from 1 m onto a floor with $e = 1.2$
rises to 1.44 m, then 2.07 m. Each contact gives it 44% more kinetic energy, $e^2 - 1$, from nowhere. The work an
impulse does at a point is j times the mean of the closing speeds before and after. With e > 1 that work is positive. So
the floor would be a source of energy, which no passive body is.

#### A universe whose contacts are no pair

A pool player's 90° rule, two equal balls parting at right angles after a hit without spin, is the third law's
fingerprint. Momentum kept closes the triangle $m v = m v_1 + m v_2$, and energy kept makes it a right triangle. In
[A glancing hit whose impulses are no pair](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW) the universe bends A4.3. So the
cue ball takes back half the impulse it gives at the contact point. A half-ball hit at 2 m/s sends the object ball off
at 2.31 m/s and the cue ball at 1.15 m/s, 60° apart. The pair gains 0.196 kg m/s and 0.227 J. A frame riding at 2 m/s
sees 0.113 J lost.

### The break

A pool break is Tier 7's contacts many times over. In [The break](preset:THE_BREAK) a cue ball at 5 m/s strikes fifteen
balls of 0.17 kg in a triangle. The view is from above, on a table without friction, with 2 mm between neighbours and
$e = 0.95$ for every pair. The apex ball takes $u (1 + e)/2 = 4.875 \mathrm{m}/\mathrm{s}$ and strikes the two balls
behind it at once, each along a line θ = 31.2° from its path. The restitution law on both lines gives each

$$
j/m = (1 + e) u_1 \cos  \theta  / (1 + 2 \cos^2 \theta) = 3.30081 \mathrm{m}/\mathrm{s},
$$

and the apex ball comes back at −0.773382 m/s, as the run reads. The blow then runs down the triangle's two edges, ball
to ball along the lines through their centres. The two corner balls leave at 3.0587 m/s with 48.4% of the remaining
energy each. Six balls inside the triangle are never touched. Momentum stays the same: its nominal value stays 0.85 kg
m/s to every digit printed, each contact's impulses equal and opposite.

Its range, (± 0.23, ± 0.2) kg m/s at the end, is the sum of the balls' estimated velocity ranges. It widens most where
Ball 1 meets two balls in one step. The nine contacts turn 22.7% of the 2.125 J into heat.

A tight rack, its balls touching, is beyond rigid bodies. Many contacts strike at once, and the outcome depends on the
order in which the solver takes them. With 0.2 mm gaps at 10 m/s and 0.1 ms steps the ranges of the contacts solved
together widen. The step refuses at 8.2 ms on two centres that "may coincide" (A7.3, A7.19). A blow that takes time to
cross each ball is Tier 9's.

### Pushes on two lines

The pair's angular momentum stays the same because the contact's two pushes act at one point, on one line. Newton's
third law asks less: equal and opposite pushes, its weak form. Its strong form adds that they act along one line. In a
universe that bends A7.5 the push on the first body acts on a line moved sideways by s. The push on the second acts on a
line moved by −s. The lever arms become r × n + s and r × n − s.

The engine finds the impulse as before, with
$K = 1/m_a + 1/m_b + (r_a \times  n + s)^2/I_a + (r_b \times  n - s)^2/I_b$. The pushes stay equal and opposite, so the
momentum stays the same. The work they do is still j (u + u')/2. So the energy stays the same at $e = 1$. They form a
couple of moment 2 s j, the same about every point.

The pair's angular momentum changes by that much at each contact.

In [Pushes on two lines](preset:PUSHES_ON_TWO_LINES) two 1 kg discs of radius 0.1 m meet head on at 1 m/s with
$s = 0.05 \mathrm{m}$ and $e = 1$. $K = 3$ per $\mathrm{kg}, j = 2/3 N s$, the discs leave at 0.333333 and 0.666667 m/s,
both spinning clockwise at 6.66667 ± 0.0067 rad/s, the energy 0.5 ± 0.0018 J as before and the angular momentum
$-0.0666667 \pm  0.0002 \mathrm{kg} \mathrm{m}^2/s$ from 0. An observer sees bodies that met head on without spin leave
turning the same way, with nothing outside to turn them. The angular momentum of a closed system stays the same because
the forces between its parts act along the lines that join them.

### A restitution that depends on the speed

The coefficient of restitution of Tier 7 is a number: each pair meets with one e, whatever the speed of the impact.
Experiments on ice do not agree. Bridges, Hatzes and Lin measured the coefficient of ice spheres of 2.75 cm radius.
Their surfaces ran uncontrolled, and the spheres swung on a pendulum at about 170 K against the normal impact speed. 

The fall is the one a power law describes. This section gives the law a restitution may follow. The range of e it gives
for a range of speeds.

The law. Write the impact's normal speed as v (the closing speed before the impact, taken positive) and the
law as

$$
e(v) = \min(1, (v / v_c)^{-p}), \qquad v_c = u C^{1/p},
$$

with C the coefficient, p the exponent and u a speed that fixes the scale. The law is 1 at and below $v_c$, and falls
as v rises. Paper I's fit, printed as $e = C u^{-p}$ with u in centimetres a second, is

$$
C = 0.32, p = 0.24, u = 1 \mathrm{cm}/\mathrm{s},
$$

so $v_c = 0.32^{1/0.24} \mathrm{cm}/\mathrm{s} = 0.00867 \mathrm{cm}/\mathrm{s} = 8.67e-5 \mathrm{m}/\mathrm{s}$,
computed in the engine from the printed constants.

The range of e. The impact's speed is a range [v_lo, v_hi] (its radius is the uncertainty of the closing speed). The law
falls with v, so the least e the range allows is at its greatest speed and the greatest at its least:
$e_{\mathrm{lo}} = e(v_{\mathrm{hi}}), e_{\mathrm{hi}} = e(v_{\mathrm{lo}})$. 

The engine takes each at the corners of
the constants' box, C and p each at its range's two ends. E is monotone in C at each speed, and in p at each speed (the
sign of the derivative depends on the speed. The search finds the corner that gives the extreme at each end). So the
least over the box is at a corner.

The engine widens each float bound by $2^{-40}$ relative, the margin the binary64 power carries. The engine clips a
bound outside [0, 1] there. Where the speed range leaves the stated speeds, the monotony bounds only. 

Below the lowest stated speed (0.05 cm/s) e lies between the law at that speed and 1. Above the highest (2 cm/s) between
0 and the law at that speed. The restitution the solver reads is then a Quantity like the constant case. Its range
carries the uncertainty into the declared ranges (A7.9, A7.10) and the step's flags (A7.23). The solve runs on the
nominal velocities (A7.9).

So the speed at which the engine reads the law is the nominal closing speed, and e's range carries the constants' half
units. The velocities' own ranges reach the result through the solve's slope. A rebound at $e(v) v$ changes with v at
the rate $d(e v)/\mathrm{d}v = e + v$ de/$\mathrm{d}v = e (1 - p)$ where the law falls, below the rate e of a constant
e. So the bound of A7.9 written for a constant e holds the law's rebound too.

The engine reads the law here. The solver reads e at each contact point. A point's closing speed before the solve, u0,
gives its $v_n = -u0$, and `restitution_at` returns e for that point. A pair with two points so takes two restitutions
if its points close at different speeds. For a constant, the engine returns a Quantity as it is (A7.6).

The island's record carries, for each pair, the envelope of the e its points read at. For a constant e the record
keeps the constant.

What the data give. The constants are Paper I's (Bridges, Hatzes and Lin, "Structure, stability and evolution of
Saturn's rings", Nature 309, 333, 1984), as Hatzes, Bridges and Lin (1988, §1, p. 1092) quote them. They are spheres of
2.75 cm radius with an uncontrolled surface crystal structure, at T ~ 170 K and atmospheric pressure, give
$e(u) = 0.32 u^{-0.24}$ for u > 0.05 cm/s. Paper II (§3.5, Fig. 14) finds the power law again. For frosted spheres at
about $120 \mathrm{K}, e = 0.48 u^{-0.20}$, and concludes that Paper I's law holds "for ice spheres covered with a layer
of frost and at temperatures ~200 K". Reviews write the 1984 law as $e = (v/v_c)^{-0.234}$ with v_c = 0.0077 cm/s
(Tiscareno 2013, §4.2, eq. 15, arXiv:1112.3305). Since $0.0077^{0.234} = 0.320$, that form has the same C with the
exponent to three figures.

At 0.05 cm/s it gives 0.645 where $0.32 u^{-0.24}$ gives 0.657. The Nature text is not open. So the engine takes the
exponent Paper II prints, 0.24, and $v_c$ is 0.0087 cm/s. The paper prints no number for the scatter of the runs about
the fit. So each constant carries the half unit of its last printed digit (`quoted()`, A0.40).

Hatzes, Bridges and Lin (1988) add that the surface decides the value: frost and roughness lower e by 10 to 30 per cent.
The very smooth spheres' e falls only from 0.9 to 0.83 between 0.2 and 0.8 cm/s (their Fig. 11). We do not trace
Goldsmith's steel spheres, and we do not enter them.

The assumption (A7.23). e depends on the normal impact speed alone. It does not depend on the temperature, the size, the
mass or the history of the surfaces, which the papers show to matter. Those are their frost and their 2.5 cm and 10 cm
spheres at one speed. A preset's sphere is so one sphere. 

A second sphere of another size at the same speed would need
its own law. A second temperature its own constants. The law holds between 0.05 and 2 cm/s, and is monotone (e does not
rise with v) beyond them.

The runs. The presets are [Ice spheres in Saturn's rings](preset:ICE_SPHERES_AND_SATURNS_RINGS) and
[The speed-dependent e beside e = 0.4](preset:ICE_LAW_BESIDE_CONSTANT_E). The first: a 2.75 cm sphere of 0.1 kg, dropped
1.27 µm onto a fixed ice floor, step 1 µs, stopped at 1.24 ms after its fourth impact. Each impact read from the contact
log (`tools/run_preset.py` and the walkthrough), against the law at the same $v_n$:

| Impact | t (µs) | $v_n (\mathrm{cm}/\mathrm{s})$ | e read | Law at $v_n$ | v after (cm/s) | Rebound height (µm) | Height ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 510 | 0.5008 | 0.3778 | 0.3778 | 0.1892 | 0.1823 | 0.144 (from 1.27 µm) |
| 2 | 894 | 0.1879 | 0.4781 | 0.4780 | 0.0898 | 0.0411 | 0.225 |
| 3 | 1078 | 0.0909 | 0.5692 | 0.5690 | 0.0517 | 0.0136 | 0.331 |
| 4 | 1184 | 0.0524 | 0.6497 | 0.6495 | 0.0340 | 0.0059 | 0.434 |

The e read agrees with the law at $v_n$ to 3e-4 (the step's rounding of the speed). After the fourth impact the speeds
fall below 0.05 cm/s, the law's stated range. The bounds are then [law(0.05 cm/s), 1] and the solve's nominal is their
middle, 0.82, which the run would take at each of the later impacts. The run stops there, and the preset's explainer
states the reason.

The second: the same sphere on the floor, with the scene's law, beside a sphere. Its pair with the floor is $e = 0.4$ (a
pair's own restitution, A7.14). Step 1 µs, stopped at 1.15 ms. The constant sphere's impacts 0.5008, 0.1994, 0.0803 and
0.0327 cm/s. 

Its rebound heights 0.2043, 0.0324, 0.0053 and 0.0009 µm, a ratio of 0.16 (0.161, 0.159, 0.164, 0.170 with
the rounding of the heights). The law sphere's rebounds 0.1823, 0.0411, 0.0136 and 0.0059 µm, with ratios 0.144, 0.225,
0.331 and 0.434. The first bounce differs by the ratio of $e^2 (0.378^2$ and $0.4^2, 0.89)$. The sequence after it is
not geometric.

The step. A flight that leaves the floor at speed v lasts 2v/g: 385 µs after the first impact, 82 µs at 0.04 cm/s. So a
step of 1 µs cuts each flight into tens of steps or more. The engine finds a contact up to a step late, when the speed
has grown by up to $g \mathrm{d}t = 0.00098 \mathrm{cm}/\mathrm{s}$. The rebound at 0.1892 cm/s comes back at 0.1879
cm/s. The table's height ratios differ from $e^2$ by up to 1.4 per cent (0.225 against $0.478^2 = 0.229)$. 

The engine reads the law at the speed found, so the e read agrees with the law at that speed. After its fourth impact
the constant sphere's flights last 27, 11, 4 and 2 µs, down to the step within four more. The run beside it stops at
1.15 ms before them. The declared ranges of the law sphere's rebound velocities, ±0.00012 to ±0.00014 m/s. They are
wider than the constant sphere's ±0.000014 to ±0.000022 m/s. They carry e's range from the constants' half units (0.371
to 0.385 at the first impact). The engine estimates them for contacts the solver does not prove by one fresh point
(A7.9, A7.10).

Re-opening. Tier 7's A7.6 said e is a plain number. It now also admits a law of the normal impact speed (A7.23):
`impulse.checked_restitution` accepts a `SpeedLaw` whose values lie in 0 to 1. 

It refuses one under a bend of A7.6 whose
range does not hold 0 to 1; `solver._points` reads e for each point. The simulation's bends and the energy warnings
(`contacts._ends`, `_e_text`) take the law's least e at its highest stated speed. The restitution the Scene reports is
`readings.restitution_figure`: the figure shows a law with its constants and its speeds, with no value of its own. Tier
7's constant-e behaviour is the same code path with a Quantity: its tests stand unchanged.

## The simulation

Every choice is a Scene call and a sandbox control:

- `scene.set_collisions("contact")` (the toolbar's *Meet at contact points*): bodies with an outline meet at contact
  points (A7.13), chosen before a run.
- `scene.add_static_body(name, x, shape, orientation=None)`: a floor or a wall, in a scene of two axes (A7.12).
- `scene.set_restitution(e)` and `scene.set_pair_restitution(a, b, e)`: the scene's e, 1 until chosen, and a pair's own
  (A7.14), each checked within 0 and 1, chosen before a run.
- `scene.contacts()` and `readings.contact_rows(scene)`: the log, island by island. Each point's place, normal, depth
  and impulse, the velocities before and after, the laws each contact had to keep and kept (A7.17). `readings.snapshot`
  gives each body's latest contacts, the contacts of the moment, and the pairs' restitutions.
- `scene.laws()`: energy withdrawn where a pair with e below 1 can meet, momentum and angular momentum where a static
  body can push (A7.18).

`tools/run_preset.py KEY --contacts` prints each contact as the log records it.

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset or test |
|---|---|---|
| A ball at $e = 1$ returns to its drop height on every bounce | the spec's scenario | `BALL_BOUNCES_BACK` |
| A ball at $e = 0.5$ rises to $e^2$ of each height, h' $= e^2 h$, in the Earth's 1/r potential | the spec's scenario | `BALL_BOUNCES_LOWER` |
| A box falling corner first starts to turn; one falling flat does not | the spec's scenario | `BOX_LANDS_ON_A_CORNER` |
| Two discs meeting off centre keep momentum, angular momentum and, at $e = 1$, energy | the spec's scenario | `DISCS_MEET_OFF_CENTRE` |
| Three stacked boxes sink and tilt, measured as Tier 8's trigger | the spec's scenario | `THREE_BOX_STACK` |
| A spinning box dropped on a spinning box is struck at a corner and turns both | Tier 6's trigger | `tests/test_tier7_contacts.py` |
| A row of equal discs at $e = 1$ passes a blow along, one disc leaving | a wacky scene: the cradle | `NEWTONS_CRADLE` |
| Walls change $v_x$ and floors $v_y$, energy kept at $e = 1$ | a wacky scene: a closed box | `SUPERBALL_IN_A_BOX` |
| With no friction a struck domino skates and does not topple | a wacky scene: the world without friction | `DOMINOES_ON_ICE` |
| The heights of a bounce are the pull's to time and restitution's to set | a wacky scene: the Moon | `BALL_BOUNCES_ON_THE_MOON` |
| A block set at rest on a 30° slope slides away at g sin 30°, measured as Tier 8's second trigger | Tier 8's plan, prerequisite P1 | `BLOCK_ON_A_FRICTIONLESS_SLOPE` |
| A wall without friction scales the speed across it by e and keeps the speed along it: 30° in, 30° out at e = 1, 49.1° at $e = 0.5$ | a case: one pair's restitution | `BALL_OFF_A_WALL` |
| A blow 0.45 m off a rod's centre gives it 0.452 m/s and 2.44 rad/s, where one at the centre gives 1 m/s | a case: the lever of a blow | `ROD_STRUCK_OFF_CENTRE` |
| Two perpendicular walls reverse the whole velocity, the path out 9 cm beside the path in | a case: the corner reflector | `CORNER_SENDS_IT_BACK` |
| Restitution above 1 makes each bounce higher, energy from nowhere | an alternate universe: $e = 1.2$ | `BALL_BOUNCES_HIGHER` |
| A cradle at $e = 1.1$ launches its last disc at $1.05^4 = 1.2155 \mathrm{m}/\mathrm{s}$, the rest recoiling and striking again, momentum kept and energy gained | an alternate universe: $e = 1.1$ | `CRADLE_THAT_GAINS`, [A cradle that gains energy](preset:CRADLE_THAT_GAINS) |
| Newton's ten-foot pendulums meet after a fall through a chord of 8 feet: wool parts at 5/9, glass at 15/16, hard balls at 1, each pair's changes of motion equal and opposite; the chord measures the speed, $v = c \sqrt{g/L}$ | the history: the Principia's Scholium to the laws | `NEWTONS_PENDULUMS`, 

[Newton's ten-foot pendulums](preset:NEWTONS_PENDULUMS) |
| A 1 kg disc at 2 m/s strikes a 2 kg disc at rest at $e = 1, 0.5$ and 0: $\Delta{}K = \frac{1}{2} \mu  (1 - e^2) u^2, 0, 1$ and 4/3 J; the centre of mass keeps its 2/3 J; the sticking pair's lasting contact widens its ranges, Tier 8's | a case: the three kinds of collision, and where the energy goes | `THREE_RESTITUTIONS`, [Elastic, inelastic, perfectly inelastic](preset:THREE_RESTITUTIONS) |
| A cue ball at 5 m/s breaks fifteen balls 2 mm apart: the blow runs down the triangle's edges, the corner balls leave with 48.4% of the energy each, six balls never move, 22.7% turns to heat; a tight rack is refused | a case: the break | `THE_BREAK`, [The break](preset:THE_BREAK) |
| Two discs that meet head on at 1 m/s, their pushes on lines 10 cm apart, leave spinning clockwise at 6.67 rad/s: momentum and energy kept, angular momentum 0 to $-0.0667 \mathrm{kg} \mathrm{m}^2/s$ | an alternate universe: A7.5 bent, the third law's weak form alone | `PUSHES_ON_TWO_LINES`, [Pushes on two lines](preset:PUSHES_ON_TWO_LINES) |
| A half-ball hit parts two billiard balls at 60°, where ours part at 90°, when the cue ball takes back half the impulse it gives | an alternate universe: A4.3 bent to $\lambda  = 0.5$ at the contact | `GLANCING_HIT_WITHOUT_THE_THIRD_LAW` |
| A push at one corner moves the far corner in the same step | the rigid body (A7.21) | `tests/test_simulation_contacts.py` |
| An ice sphere of 2.75 cm falls 1.27 µm onto ice: its impacts at 0.50, 0.19, 0.091 and 0.052 cm/s read $e = 0.378, 0.478, 0.569, 0.650$ against $e = 0.32 u^{-0.24}$ | a restitution that falls with the impact speed (A7.23, a re-opening of A7.6) | `ICE_SPHERES_AND_SATURNS_RINGS` |
| The same sphere beside one with $e = 0.4$: the heights of the constant one form a geometric sequence with ratio 0.16, the law's do not | a restitution that falls with the impact speed (A7.23) beside a pair's own constant e (A7.14) | `ICE_LAW_BESIDE_CONSTANT_E` |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check
it. The registries in `physics/assumptions/tier7.py` and `simulation/assumptions.py` (`TIER7_ASSUMPTIONS`) are
authoritative. The assumptions of Tiers 0 to 6 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A7.1 | A shape has an outline | A disc's outline is its centre and its radius; a box with a height is a convex polygon, its four corners counterclockwise and the outward unit normal of each face, turned by the body's angle, each corner's range holding the true corner. A rod and a dumbbell have no inside for another shape to enter: they have no outline and take no part in contacts. | `tier7_collision.outline.has_outline`, `tier7_collision.outline.outline`, `tier7_collision.outline.of`, `tier7_collision.static.StaticBody` |
| A7.2 | The broad phase tries every pair | Every pair of bodies with an outline is tried, N (N - 1) / 2 of them; a pair goes on to the narrow phase unless its bounding boxes are surely apart on some axis. Two static bodies are never paired: neither moves. | `tier7_collision.broad.apart`, `tier7_collision.broad.pairs`, `tier7_collision.outline.bounds` |
| A7.3 | The separating axis test | Two convex outlines are apart exactly when a line separates them: for two polygons a line along one of their faces' normals, for two discs the line of centres, for a disc and a polygon a face's normal or the line from a corner to the centre. Whether they touch is decided on the values the step reached, as an event is noticed; where the ranges leave it undecided, the manifold states the undecided result in words. | `tier7_collision.narrow.contact`, `tier7_collision.narrow.separations`, `tier7_collision.narrow._discs`, `tier7_collision.narrow._polygon_disc`, `tier7_collision.narrow._polygons`, `tier7_collision.narrow._apart` |
| A7.4 | A contact manifold: a normal, a depth and up to two points | Two outlines that touch give a unit normal from the first body toward the second, along the reference face's normal (the face of least penetration), the line of centres or the line from a corner to a disc's centre; and one or two points, the incident face's corners clipped to the strip between the reference face's side lines, those beneath the face kept, each with its depth and placed halfway between the two surfaces, and the features that made it: the reference face, the incident face and the corner kept or the side that cut it, the same for the same point a step later. Faces that tie within the ranges, unless they lie flat against each other, are flagged. | `tier7_collision.narrow.Manifold`, `tier7_collision.narrow.ContactPoint`, `tier7_collision.narrow._polygons`, `tier7_collision.narrow._clipped` |
| A7.5 | The impulse at a point changes linear and angular velocity | At a contact point p, with $r = p - x$ each body's offset, the closing speed is $u = n . v_b + (r_b x n) \mathrm{omega}_b - n . v_a - (r_a x n) \mathrm{omega}_a$. An impulse j n on b and -j n on a at p changes each body's velocity by +-j n / m and its spin by +-j (r x n) / I, and so the closing speed by $j K, K = 1/m_a + 1/m_b + (r_a x n)^2 / I_a + (r_b x n)^2 / I_b$: $j = -(1 + e) u / K$ turns u into -e u. The impulses on the two bodies are equal and opposite and act at one point, so the momentum and the angular momentum of the pair are kept. | `tier7_collision.impulse.impulse`, `tier7_collision.impulse.inverse_effective_mass`, `tier7_collision.impulse.lever_arm`, `tier7_collision.solver.closing_speed`, `tier7_collision.solver.apply_impulse` |
| A7.6 | Restitution, and a contact only pushes | The coefficient of restitution e is a plain number surely within 0 (the points stay together) and 1 (elastic). At a point approaching before the solve, u < 0, the closing speed after is -e u; a point separating gets no impulse; and a point's total impulse is never below zero. Whether a point closes is decided on the values the step reached, and flagged where the ranges leave it open. | `tier7_collision.impulse.checked_restitution`, `tier7_collision.impulse.impulse`, `tier7_collision.impulse.push`, `tier7_collision.solver._points`, `tier7_collision.solver._passes`, `tier7_collision.solver._closing_undecided` |
| A7.7 | Sequential impulses, a fixed number of passes | The points of every contact in an island of bodies touching are solved one after another, each brought to its target closing speed by the change of its total impulse, the total kept at zero or above, for ten passes a step (box2d-lite's count), with no memory from the step before. What each point's closing speed still lacks of its target is its residual, measured. | `tier7_collision.solver.resolve`, `tier7_collision.solver._solve_island`, `tier7_collision.solver._passes`, `tier7_collision.declared.unfinished` |
| A7.8 | A static body never moves | A static body has a shape with an outline, a place and an angle; its velocity and acceleration are exactly zero for good, and its inverse mass and inverse moment of inertia are zero, so no impulse moves it and it joins no island. | `tier7_collision.static.StaticBody`, `tier7_collision.static._still`, `tier7_collision.impulse.inverse_mass`, `tier7_collision.impulse.inverse_inertia`, `tier7_collision.solver.islands` |
| A7.9 | The ranges a contact carries | The solve runs on the bodies' nominal velocities and the contact's nominal geometry, every rounding counted, and then declares the ranges the velocities had before it, carried through it: for a single point by the solve's own map, S = I - (1 + e) d c^T on either side of the clamp, its entries worked over every geometry the step allows, a proven bound; for several points by the derivative of the solve along its run, an estimate. | `tier7_collision.declared.dofs`, `tier7_collision.declared.proven`, `tier7_collision.declared.estimated`, `tier7_collision.declared.derivative`, `tier7_collision.declared.unfinished`, `tier7_collision.solver.Resolution.apply` |
| A7.10 | The contact lag is declared | A contact is found at the end of a step and began up to a step earlier. Each velocity after is widened by the impulse's change over the states the step passes through (each velocity changed by |a| dt and each spin by |alpha| dt, the normal turned and each offset moved as far as a step allows), and each place and angle by the size the change of velocity can reach times the step. Proven for a single point whose pair was surely apart at the end of the step before and whose touching, closing and faces the ranges decide; otherwise estimated: the lag carried through the solve's derivative along its run, as the ranges before are, with each point's spread over the geometries the step allows and its residual added. | `tier7_collision.declared.drift`, `tier7_collision.declared.geometry`, `tier7_collision.declared.line_length`, `tier7_collision.declared.proven`, `tier7_collision.declared.estimated`, `tier7_collision.solver._record_velocities` |
| A7.11 | The penetration is left as it is | An impulse changes velocities alone: a body found overlapping another is not moved out of it, which would move it by no law of motion. Its place is widened by the lag and kept. | `tier7_collision.solver.Resolution.apply` |
| A7.12 | A static body in a scene | A scene of two axes may hold static bodies: a shape with an outline, a place and an angle, with no mass. A static body stands outside the system and stays where it is: a velocity, an acceleration or a scheduled one is refused. It keeps its start on a reset, and may be moved by hand. Its scene keeps its two axes. | `simulation.scene.Scene.add_static_body`, `simulation.scene.Scene.schedule_acceleration`, `simulation.scene.Scene._change_dimension` |
| A7.13 | Contact is a way bodies meet, chosen before a run | In contact mode every static body and every rigid body whose shape has an outline (a disc, or a box with a height) meets the others at its contact points; a body with no shape, a rod and a dumbbell pass through, as at the tiers before. Tier 4's closed forms, elastic and stick, stay the way points meet. The mode is chosen before a run. | `simulation.scene.Scene.set_collisions`, `simulation.scene.Scene._collide`, `simulation.contacts.takes_part` |
| A7.14 | Restitution: the scene's, and a pair's own | Every pair meets with the scene's coefficient of restitution, 1 until one is chosen, or with its own; each is a plain number within 0 and 1, checked by the engine (A7.6), and chosen before a run. | `simulation.scene.Scene.set_restitution`, `simulation.scene.Scene.set_pair_restitution`, `simulation.contacts.Contacts.restitution_of`, `simulation.contacts.Contacts.set_restitution`, `simulation.contacts.Contacts.set_pair` |
| A7.15 | Contacts are resolved after each step | After each step is checked, every pair of shapes that touch is found by the broad and the narrow phase and solved together with the others of its island by the engine's sequential impulses; the result is applied. Each body a contact touched begins a new stretch of its calculator and of its turning calculator from the velocity and spin the contact set, and its watches and its work account start over (A4.11). | `simulation.contacts.resolve`, `simulation.scene.Scene.begin_after_contact`, `simulation.scene.Scene._begin_phase`, `simulation.scene.Scene.step` |
| A7.16 | Which contacts can be proven | A pair is fresh when it was surely apart at the end of the step before and neither body was touched by a contact or moved by hand since: the contact began within the step. Only a fresh pair's single point carries a proven range (A7.9, A7.10); every other contact's range is estimated. | `simulation.contacts.resolve`, `simulation.contacts.Contacts.forget`, `simulation.scene.Scene._edit`, `simulation.scene.Scene._set_spin` |
| A7.17 | Every contact is logged and checked | Each island solved at a step is logged: its bodies, its pairs and their restitution, each point's place, normal, depth and impulse, whether its ranges are proven, and its moving bodies' momentum, angular momentum about the origin and kinetic energy before and after. An island of moving bodies alone must keep its momentum and angular momentum, and its kinetic energy where every pair has e = 1, or the step fails; a static body's push changes the first two legitimately. Where a scene's universe bends A4.3 (A0.43) and two moving bodies touch, no law is promised, and the island's momentum must change by (1 - λ) Σ j n, the impulses' imbalance, or the step fails. | `simulation.contacts.Contact`, `simulation.contacts._checked`, `simulation.readings.contact_rows` |
| A7.18 | The laws contacts keep | Where a pair with e below 1 can meet, the environment no longer promises energy: each such contact loses kinetic energy. Where a static body can push, it no longer promises momentum or angular momentum: the static body stands outside the system. | `simulation.scene.Scene.laws`, `simulation.contacts.withheld` |
| A7.19 | A contact the step cannot resolve fails it | The step fails, naming the reason, where a body's ranges have grown too wide to place its outline, where the ranges leave two discs no line between their centres, or where a touched body is pulled by gravitation between bodies, which bounds no acceleration through the step. | `simulation.contacts._outline`, `simulation.contacts._manifold`, `simulation.contacts._rates` |
| A7.20 | The lag's acceleration through the step | A body's acceleration through the step a contact was found in bounds the lag (A7.10): its named forces and a uniform field hold through a step; a planet's pull is widened by its variation over every place the step can reach, as A5.28 bounds it; its angular acceleration is its torques' over its moment of inertia. | `simulation.contacts._rates`, `simulation.scene.Scene.planet_variation` |
| A7.21 | A rigid body moves as one | A contact's impulse changes the whole body's velocity and spin at once, in the step the contact is found, its far side included: the body is rigid, the limit of a material in which sound travels infinitely fast. A real push crosses a body as a wave at the speed of sound, about 5200 m/s along a thin iron bar, and a contact between two steel balls lasts some 0.1 ms; neither is simulated. | `simulation.contacts.resolve` |
| A7.22 | The bounce rows' drag: a smooth sphere the size of the largest, lightest regulation ball | Allen and Allen name no mass or size for their basketball or tennis ball, and no drag. The drag bound that widens the bounce rows' prediction (decisions 9) takes each ball as a smooth sphere of the largest size and least mass its rules allow (FIBA size 7, ITF type 3; BALL_LIMITS), with the greatest drag coefficient of Morrison's smooth-sphere correlation over the drop's Reynolds numbers, in the densest room air. Its limit: a ball outside the rules (a size 6 basketball has 2.2 percent more cross-section per mass, a lightweight size 5 33 percent), a ball's seams, grooves and felt, which raise its drag coefficient above a smooth sphere's, the correlation's own scatter about Schlichting's data, spin and wind are not held. A greater drag lowers the bound and the separations it gives; the rows' verdicts are statistical and rest on this assumption. | `simulation.presets.bounce_drag._ball`, `simulation.presets.bounce_drag.drag_terms` |
| A7.23 | A restitution that falls with the normal impact speed | e depends on the normal impact speed alone, $e(v) = \mathrm{min}(1, (v / v_c)^{-p})$, read at each contact point from its own closing speed before the solve; not on the temperature, the size, the mass or the surfaces' history. Its range follows from the speed's range by monotony, over the constants' corners; outside the stated speeds it is bounded by the law at the nearest stated speed and by 0 or 1. Enforced by `restitution.SpeedLaw`, `restitution.restitution_at`, `impulse.checked_restitution` and `solver._points`; the ice spheres of `ICE_SPHERES_AND_SATURNS_RINGS` read their e against it (`tests/test_tier7_restitution_law.py`, `tests/test_tier7_ice_presets.py`). |

## Measured and logged

| Run | Measured | Exact or derived |
|---|---|---|
| Ball, 0.5 kg, r 0.1 m, from 1 m on the Earth, $e = 1, \mathrm{d}t = 0.2 \mathrm{ms}$ | first contact 0.4514 s, 4.43285 m/s in and 4.43285 ± 0.0039 m/s out, $j = 4.43285 N s$; tops of the centre 1.10089 ± 0.0044 m and 1.10177 ± 0.012 m, both validated | $\sqrt{2gh} = 4.4317 \mathrm{m}/\mathrm{s}$ at 0.4513 s; 1.1 m every bounce |
| Same at $\mathrm{d}t = 0.1 \mathrm{ms}$ | first top 1.10044 ± 0.0022 m | the creep and the range halve with the step |
| Same ball, $e = 0.5$ | tops of the lowest point 0.2503 ± 0.0027, 0.0627 ± 0.0048, 0.0156 ± 0.0061 m; kinetic energy $4.91253 J \to  1.22813 \pm  0.0033 \mathrm{J}$ at the first bounce | $e^2 h = 0.25, 0.0625, 0.015625 \mathrm{m}$; $e^2$ of the energy |
| Same ball, $e = 0.8$ | first top at 0.8125 ± 0.0005 s, 0.6406 ± 0.0037 m | $T (1 + e) = 0.812 \mathrm{s}$; 0.64 m |
| Box, 2 kg, 0.4 m × 0.2 m, tilted $30\circ, e = 0.5$ | one point at $x = -0.123205 \mathrm{m}$ at 0.2528 s; $j = 3.89773 N s$; spin −14.4066 ± 0.011 rad/s; v −0.533689 ± 0.0015 m/s | $j = -(1 + e) u / K = 3.8977 N s$; $j (r \times  n) / I = -14.41 \mathrm{rad}/\mathrm{s}$ |
| Same box, level | two points at 0.2856 s, 4.20698 N s each; spin $7.1 \times  10^{-7} \pm  7.3 \times  10^{-7} \mathrm{rad}/\mathrm{s}$ | no turning |
| Same box run on | nine contacts; refused at 0.625 s, A7.19 | each strike found a step late widens the angle |
| Discs, 1 kg, r 0.1 m, 0.1 m off centre, $2 \mathrm{m}/\mathrm{s}, 5 \mathrm{rad}/\mathrm{s}, e = 1, \mathrm{d}t = 0.1 \mathrm{ms}$ | proven; $j = 1.73204 N s$; speeds 1.73204 and 1.00002 m/s; spins 5 and 0 rad/s; momentum, angular momentum $-0.075 \mathrm{kg} \mathrm{m}^2/s$ and energy 2.0625 J kept | $2 \cos  30\circ  = 1.7321, 2 \sin  30\circ  = 1 \mathrm{m}/\mathrm{s}$; $r \times  n = 0$ |
| Same, $e = 0.5$ | energy $2.0625 \to  1.50001 \pm  0.016 \mathrm{J}$ | $\Delta{}K = -(1 - e^2) u^2 / 2\mathrm{K} = -0.5625 \mathrm{J}$ |
| Three boxes, 1 kg, 0.4 m × 0.2 m, stacked, $e = 0, \mathrm{d}t = 1 \mathrm{ms}$ | in 200 steps Box 3 sinks 0.506 mm and tilts 1.207 mrad, Box 2 sinks 0.437 mm, Box 1 0.241 mm; Box 3's height ±9.7 mm; refused at step $246, t = 0.246 \mathrm{s}, A7.19$ | at rest for good |
| Same at $\mathrm{d}t = 0.5 \mathrm{ms}$ | Box 3 sinks 0.252 mm by 0.2 s; refused at step $954, t = 0.477 \mathrm{s}$ | at rest for good |
| Five discs, 1 kg, r 0.1 m, the first at $1 \mathrm{m}/\mathrm{s}, e = 1, \mathrm{d}t = 0.1 \mathrm{ms}$ | contacts at 0.1001, 0.1021, 0.1042, 0.1063 s, 1 N s each; Disc 5 at 1 ± 0.015 m/s, the others at rest | equal masses swap velocities |
| Superball, 0.1 kg, in a closed box on the Earth, $e = 1, \mathrm{d}t = 0.5 \mathrm{ms}$ | nine contacts in 2 s; mechanical energy 2.09583 ± 0.2 J against 2.09101 J | kept |
| Four dominoes, 0.1 kg, on ice, $e = 1$ between them and 0 on the ice | strikes at 0.05, 0.1, 0.15 s; Domino 4 at 1 m/s; every angle $-4.2 \times  10^{-5} \mathrm{rad}$; refused at 2.158 s when run on | each skates upright |
| The $e = 0.5$ ball on the Moon, $\mathrm{d}t = 0.5 \mathrm{ms}$ | tops at 1.665, 2.498, 2.916 s, lowest point 0.2502, 0.0626, 0.0156 m up | the Earth's heights, times × 2.4589 |
| Block, 1 kg, 0.2 m × 0.1 m, at rest on a slope tilted 30° on the Earth, $e = 0, \mathrm{d}t = 1 \mathrm{ms}$ | two points of 0.00425228 N s each a step; at 0.2 s, 0.982022 m/s down the slope, ranges ±2.7 and ±1.6 m/s; refused at 0.377 s, A7.19 | $g \sin  30\circ  = 4.91011 \mathrm{m}/\mathrm{s}^2, 0.982022 \mathrm{m}/\mathrm{s}$ at 0.2 s |

### Measured data

The coefficient of restitution was first measured by Newton. He hung balls as pendulums and let them swing into each
other (*Principia*, Book I, the Scholium after the Corollaries to the Laws of Motion). Balls of wound wool parted with a
relative speed about 5/9 of the one they met with, $e \approx  0.56$. 

Balls of steel with nearly the same. Cork with a
little less. Glass with about $15/16, e \approx  0.94$. A search of the Scholium's text checked the figures.

This session could not fetch the full wording of Motte's 1729 translation. So the notes quote the ratios alone. Their
$\sigma$ is unknown. The printed ratios are no measure of their precision, so `quoted()` does not apply
(docs/guides/data.md). $a \sigma$ would come from Newton's own account, in the same Scholium, of how he measured the
pendulums' arcs and corrected them for the air's resistance. Cite it from the text. This session did not read that
account.

Until then, any comparison with these figures stays undecided, and the engine makes none. A coefficient of restitution
is the input of every scene here. No theory of Tier 7 predicts one.


[Newton's ten-foot pendulums](preset:NEWTONS_PENDULUMS) takes the wool and glass ratios as inputs and sets the run's
parting ratios beside them, each undecided (A0.40). Its equal changes of motion beside his 3 inches in 8 feet, allowed.
One number per pair of materials reproduces his parting speeds and his third law together. Steel and cork stay out of it
until we read their wording (`docs/project/sources/TO_READ.md`).

The spec's $e = 0.5$ lies a little below Newton's wool.

Folio 107v. [A block on a frictionless slope](preset:BLOCK_ON_A_FRICTIONLESS_SLOPE) sets its constant acceleration down
the slope beside Galileo's inclined plane (`simulation/datasets/galileo.py`; A0.40). Folio 107v of Ms. 

Gal. 72 holds eight distances a ball rolled in equal times, 32, 130, 298, 526, 824, 1192, 1620 and 2104 punti. The
electronic edition of the Biblioteca Nazionale Centrale, the Istituto e Museo di Storia della Scienza and the Max Planck
Institute transcribes text block C01. A constant acceleration, $g \sin  \theta$ for the block and a fixed share of it
for a rolling ball, gives $d = \frac{1}{2} a t^2$, the power 2. A uniform speed gives 1.

The folio prints no uncertainty. The power b of $d = c n^b$ fitted in logarithms is 2.0141 ± 0.0036. Its $\sigma$ comes
from the scatter about a power law with a free power, six degrees of freedom. A uniform speed disagrees at $278\sigma$.
The law of squares is in tension at $3.9\sigma$. The tension rests on the first entry alone: read as 33, as Drake reads
it (unread here), the power is $2.0024 \pm  0.0034, 0.7\sigma$ from 2.

Without the first entry it is $2.0076 \pm  0.0048, 1.6\sigma$. A rule of a speed in proportion to the distance run,
which Galileo first held. It gives no power law at all, since from rest it never starts.

The bounce's coefficient of restitution. [A ball bounces back to its height](preset:BALL_BOUNCES_BACK),
[Each bounce a quarter as high](preset:BALL_BOUNCES_LOWER) and
[The same bounce on the Moon](preset:BALL_BOUNCES_ON_THE_MOON). They set the scene's e beside real balls
(`simulation/datasets/bounces.py`, `ball_limits.py`; `simulation/presets/bounce_drag.py`; A0.40). Martin Allen and Bruce
Allen (arXiv:2202.03034v2, 2024, Tables I and II) dropped a basketball at 15 internal pressures. They dropped a tennis
ball at 7 temperatures from 2.05 m onto a floor. They read the rebound height from phone video and printed ε = √(rebound
height / release height) with each figure's estimated uncertainty.

The kind is not stated. Their χ² (Eq. 15) weights each residual by the square of it and gives 13.4 for the fifteen
basketball points and 3.3 for the seven tennis points. It counts residuals in standard deviations. So the engine reads
it as a standard uncertainty. The basketball runs from 0.407 ± 0.009 at 14.7 psi to 0.869 ± 0.018 at 27.7 psi, the
tennis ball from 0.447 ± 0.023 at 251 K to 0.813 ± 0.004 at 353 K.

The balls fell through air, so the $\epsilon$ read lies below the e of a vacuum, which is what the scene's e is. The
prediction is the range from a drag bound up to e (decisions 9). The drag is
$\kappa  v^2, \kappa  = \rho  A C/(2 \mathrm{m})$, with a small constant part $a_0$. A ball dropped from h reaches
$\epsilon^2 = \ln (1 + e^2 ((g - a_0)/(g + a_0))(1 - \exp (-2 \kappa  h)))/(2 \kappa  h)$. The paper names no mass or
size.

So the bound takes the largest, lightest ball the rules allow (FIBA's size 7: 770 mm, 580 g; ITF's type 3 tennis ball:
73.0 mm, 56.0 g). It takes the densest room air, $1.2930 \mathrm{kg}/\mathrm{m}^3$ (the CRC Handbook as quoted), and
Maxwell's viscosity over 0 to 40 °C. The greatest value of Morrison's correlation for a smooth sphere over the Reynolds
numbers of the drop (0.429 for the basketball, 0.399 for the tennis ball). $\kappa  h$ is 0.0463 and 0.0395, and the
$\epsilon$ read from an $e = 1$ ball is at least 0.9567 (basketball) and 0.9626 (tennis ball), from an $e = 0.5$ ball at
least 0.4860 and 0.4880. Seams, grooves, felt and spin are not in the correlation, and whether the balls were regulation
is an assumption (A7.22). 

The balls' measured drag is in `docs/project/sources/TO_READ.md`. $e = 1$ is in tension with the best basketball
$(4.87\sigma$ from the nearest value of its range, $6.07\sigma$ from the middle). It disagrees with the best tennis ball
$(37.4\sigma$ and $42.1\sigma)$. $e = 0.5$ agrees with the tennis ball at $251 K (1.78\sigma$ and $2.04\sigma)$. It
disagrees with the others beside it $(6.83\sigma$ to $9.55\sigma$ for the basketball at 14.7 and 15.7 psi, $8.64\sigma$
and $9.07\sigma$ for the tennis ball at 274 K). The coefficient belongs to the ball and to its pressure and temperature.

## Deliberately left out

- Friction, and with it any change of a disc's spin at a contact: a frictionless push passes through a disc's centre.
  Tier 8.
- Warm starting and contacts that persist between steps, which make a resting stack converge: Tier 8.
- Moving overlapping bodies apart (box2d-lite's bias velocity, Baumgarte's stabilisation): it moves bodies by no law of
  motion (A7.11). It is a stability measure for resting contact, Tier 8's.
- Continuous collision detection. The engine tries a body where each step leaves it. So the engine misses one that
  passes wholly through another within a step. A ball of radius 0.1 m would have to cross a floor 1 m deep and its own
  0.2 m in one step of 0.2 ms, at 6000 m/s. No scenario comes near it.
- Polygons besides the box, and three axes: no scenario needs them.
- From the collisions catalogue (`docs/project/plans/archive/scenarios.md`), left for later work. A Hertz contact inside
  Tier 7's solver (Tier 9's contact springs carry it, in [Rigid against deformable](preset:RIGID_AGAINST_DEFORMABLE) and
  [A cradle of steel balls](preset:STEEL_CRADLE)). Newton's pendulums on threads, since Tier 8's distance joints widen
  their ranges past use within 0.3 s at 1 ms steps. 

[Newton's ten-foot pendulums](preset:NEWTONS_PENDULUMS) gives each
  pair its speed from the chord instead. 

The engine does negative mass colliding, with A2.2 bent
  ([A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION)). Two equal and opposite masses give
  $K = 1/m - 1/m = 0$ and the impulse $j = -(1 + e) u / K$ no value, and the engine refuses them. The engine does
  billiards and the break ([The break](preset:THE_BREAK),
  [A cue ball slides, then rolls](preset:CUE_BALL_SLIDES_THEN_ROLLS)). The engine also runs the universe whose
  collisions keep momentum and lose angular momentum ([Pushes on two lines](preset:PUSHES_ON_TWO_LINES), re-opening 4).
- A spatial grid or tree for the broad phase: no scene is slow without it.
- The contact normal made once with its range. Tier 4's re-opening 4 (`tier4.md`) bounds the unit normal of two point
  masses by the angle the line of centres may turn. So the positions' ranges enter once. 

Tier 7's discs still make n =
  gap/|gap| as a quotient (`narrow._disc_disc`), counting the gap's range in the gap and again in its length. The solver
  then uses n in $u = (v_b - v_a) \cdot  n$, in the lever arms and in j n, each use counting n's range anew. Following
  Tier 4 would take a re-opening of Tier 7: the disc pair's normal from `collisions.line_of_centres`, the polygons'
  normals bounded the same way. The solver's widths dumped for every Tier 7 preset before and after, as Tier 4's were.

## Departures from the spec

1. Tier 4's closed forms stay, for points. The spec retires Tier 4's closed-form collisions in this tier's commit. Tier
   4's 18 presets collide bodies with a mass and a radius and no shape. The contact pipeline needs an outline (A7.1),
   which a point has none of. So `set_collisions("elastic")` and `"stick"` remain the way points meet, and `"contact"`
   the way shapes meet (A7.13).

   For two discs meeting head on the two agree. The closed form remains the calculator's answer for points.
2. Restitution per pair, with the scene's as the default. The spec allows per-body or per-pair. A per-body e needs a
   rule to combine two bodies' figures, which no source of the Literature fixes. Box2D takes the larger. A pair's own e
   needs none.
3. The ranges of a contact. The spec asks conservation "within tolerance". Every contact here carries a range. The
   engine proves it for a fresh pair's single point and estimates it otherwise. It declares the contact's lag, so
   "within tolerance" means within the declared ranges (A7.9, A7.10, A7.16).
4. The stack refuses. The spec expects the stack to jitter or sink. It sinks. Its ranges declare each step's contact as
   a new impact found a step late. They grow until the step refuses at 0.246 s (A7.19). The refusal is the measured
   failure, beside the drift.

## The trigger to leave

`tests/test_tier7_stacking.py` asks Tier 7 for what it cannot do. Three 1 kg boxes, 0.4 m by 0.2 m, stand one on another
on a floor on the Earth with $e = 0$, and should rest there for good. Tier 7 solves each step's contacts afresh, one
point after another for ten passes, with no memory of the step before
([Three stacked boxes drift](preset:THREE_BOX_STACK)). Measured at 1 ms steps, in 200 steps the top box sinks 0.506 mm
and tilts 1.207 mrad. 

Every box turns from the first step, since the first point of each pair comes before the
second. And each step's contact, declared as a new impact found a step late, widens the ranges. Until step 246 they can
no longer place Box 2's outline and the step refuses (A7.19).

The test asks for warm starting, the impulses of the step before, kept and applied first. It asks for the top box to
rest within a hundredth of a millimetre for a second. It fails with Tier 7's vocabulary, a scene having no warm starting
to turn on, and it stands as a strict expected failure. Contact persistence, warm starting and friction are Tier 8's.

A second trigger, `tests/test_tier7_block_on_a_slope.py`, that Tier 8's plan prompted (a re-opening of these notes). A 1
kg block set at rest on a slope tilted 30° slides away at $g \sin  30\circ  = 4.91011 \mathrm{m}/\mathrm{s}^2$, The run
reads it ([A block slides off a frictionless slope](preset:BLOCK_ON_A_FRICTIONLESS_SLOPE)). It is so since a contact
that only pushes along its normal meets nothing along the slope (A7.5). Mild steel on mild steel, 0.74 at rest, would
hold it. The test asks for surfaces and their friction, Tier 8's vocabulary, and is a strict expected failure.

## Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| An outline | a disc's centre and radius; a box's corners and face normals, turned | `tier7_collision.outline.of`, `Round`, `Polygon` (engine) |
| The broad phase | bounding boxes surely apart on some axis | `tier7_collision.broad.pairs`, `apart` (engine) |
| The separating axis test | min over corners of n · (w − v), on each face's normal | `tier7_collision.narrow.contact`, `separations` (engine) |
| The contact manifold | a normal, a depth, up to two clipped points | `tier7_collision.narrow.Manifold`, `ContactPoint` (engine) |
| The impulse at a point | $j = -(1 + e) u / K$ | `tier7_collision.impulse.impulse`, `inverse_effective_mass` (engine) |
| Sequential impulses | P ← max(P + (b − u) / K, 0), ten passes | `tier7_collision.solver.resolve` (engine) |
| The ranges of a contact | $S = I - (1 + e) d c^T$; the lag | `tier7_collision.declared.proven`, `estimated`, `drift` (engine) |
| A static body | $1/m = 1/I = 0$ | `tier7_collision.static.StaticBody` (engine); `Scene.add_static_body` (simulation) |
| The contact step | pipeline after each step, logged and checked | `simulation.contacts.resolve`, `Contact` (simulation); the Contacts panel (sandbox) |
| Restitution | u' $= -e u, 0 \le  e \le  1$ | `Scene.set_restitution`, `set_pair_restitution` (simulation); the toolbar (sandbox) |

## Literature

- Erin Catto, "Fast and Simple Physics using Sequential Impulses", Game Developers Conference 2006,
  box2d.org/publications: the impulse at a contact point, the accumulated impulse clamped at zero, and "Remember the
  past" (warm starting, left for Tier 8).
- Erin Catto, "Understanding Constraints", Game Developers Conference 2014: a contact as a constraint on velocities, the
  frame Tier 8 generalises.
- Erin Catto, box2d-lite, github.com/erincatto/box2d-lite: `src/Collide.cpp` (the separating axis test between two
  boxes, the reference and incident faces, the clipping). `src/Arbiter.cpp` (`Arbiter::PreStep`, the effective mass at a
  point; `Arbiter::ApplyImpulse`, the accumulated impulse), `src/World.cpp` (ten iterations).
- Dirk Gregorius, "The Separating Axis Test between Convex Polyhedra", Game Developers Conference 2013: the separating
  axis theorem and the axes to try.
- Nilson Souto, "Video Game Physics Tutorial", Toptal, Part II, "Collision Detection for Solid Objects", and Part III,
  "Constrained Rigid Body Simulation": the same pipeline, told as a narrative.
- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 16, "Collisions - Elastic and Inelastic -
  Center of Mass Frame of Reference"; Lecture 20, "Angular Momentum - Torques - Conservation of Angular Momentum -
  Spinning Neutron Stars - Stellar Collapse". The titles come from the listing at archive.org/details/MIT8.01F99.
- Isaac Newton, *Philosophiae Naturalis Principia Mathematica* (1687), Book I, Axioms or Laws of Motion, the Scholium
  after Corollary VI: the pendulum collisions and the ratios of restitution, 5 to 9 for wool and 15 to 16 for glass.
- *CRC Handbook of Chemistry and Physics*, the table "Speed of Sound in Various Media": iron (Armco), 5960 m/s for
  longitudinal waves in bulk and 5200 m/s for extensional waves in a thin rod. A search of the table checked the
  figures. This session did not open the printed table.
- K. L. Johnson, *Contact Mechanics* (Cambridge University Press, 1985), §11.1: Hertz's duration of impact between
  elastic spheres. The constant 2.87 and the steel's $E, \nu$ and $\rho$ are typical values, unverified against the
  printed text from this session. The 0.08 ms they give is an estimate of the order of the time.
- F. Herrmann and M. Seitz, "How does the ball-chain work?", *American Journal of Physics* 50 (1982), 977: the
  dispersion of the blow in a real Newton's cradle. Cited for the effect; the article was not opened from this session.

## Re-openings

Tier 8 re-opened Tier 7, each change its own commit, logged here.

1. Contact points carry the features that made them (A7.4). Tier 8 starts each persistent contact's solve from its
   impulse of the step before. It must know which point of this step is which point of the last. Each `ContactPoint` now
   carries `feature`. For two polygons it holds the reference body and the reference face. 

It holds the incident face and either the incident corner kept or the side of the strip that cut it. (box2d-lite's
`FeaturePair` holds the same four edges.) For a disc and a polygon the face or corner it meets. For two discs the pair
alone. A box resting on a floor keeps the same two features from step to step (`tests/test_tier7_contacts.py`).
2. The stack's trigger checks its range against the range derived from its terms (decision Q2 of Tier 8's plan,
   `tests/test_tier7_stacking.py`). The test asked the top box to keep its height within 1e-5 m with a range under 1e-5
   m. The author set that figure before the engine measured any range. Tier 8's runs could not meet the range. 

Each time a run moved past the limit, the limit went up to fit it: 3e-5 m on a reading of 2.6e-5 m (commit 1907a80).
Then 4e-5 m on 3.8e-5 m, and 4.2e-5 m on 4.12e-5 m (commit 570c01a). The change came. The code declared the force a
contact carries to the next step as the passes' residual of two steps (A8.10). A limit raised to fit a result checks
nothing.

   The reviewer of Tier 8 rejected the last raise. The reason for this re-opening is that rejection. The test keeps the
   nominal demand, 1e-5 m, and now derives the top box's range from its terms step by step
   (`physics/constraints/budget.py`). 

Its terms are the velocity's width carried by Euler's step. Euler's error on an
   acceleration known to the pull's range and the carried force's residual, the pull's variation over the step. The
   solve's widening beyond what Euler declared. It checks the run within the derived range and within 1e-5 of it.

   The derivation came out below the run at first. The fault it found was in Tier 8's engine. The widening subtracted
   the lower end of |a|'s range, which falls below zero where a's range holds zero. Fixed, the run reads 2.875987e-5 m,
   within the 2.875989e-5 m derived (docs/notes/tier_notes/tier8.md, "Why the stack's range stays near 3e-5 m").
3. The reaction at a contact point, a bend of A4.3 (2026-10-07, the alternate universes; logged in `tier4.md`,
   Re-openings, item 2). `solver.resolve` takes the universe's reaction $\lambda$. Between two moving bodies, body a
   takes $\lambda$ times the impulse body b takes. K, the declared ranges and `Contact`'s check follow it. A static
   body's point keeps $\lambda  = 1$. Preset:
   [A glancing hit whose impulses are no pair](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW).
4. The line of a contact's pushes, bendable (A7.5, 2026-10-08). The collisions catalogue asks for a universe whose
   collisions keep momentum and lose angular momentum. `impulse.lever_arm` takes the offset s of a push's line,
   `impulse.checked_line` holds it within 0.1 m. The Tier 7 solver and its declared ranges pass +s for the first body
   and −s for the second (`solver.resolve(line=...)`, `declared.geometry`). 

`simulation/contacts.py` registers the bend.
   The contact log's check of angular momentum (A7.17) reads it. The Laws table withdraws the law.

   Tier 8's solver keeps one line: the engine refuses the bend on a scene that uses it. Its step refuses a bent scene
   (A7.5). Preset: [Pushes on two lines](preset:PUSHES_ON_TWO_LINES).
5. A velocity-dependent restitution (A7.23, 2026-10-11, batch B5 of `docs/project/plans/archive/historical_presets.md`).
   A7.6 said e is a plain number. The ice experiments show it falls with the normal impact speed.
   `physics/collision/restitution.py` adds `SpeedLaw`, `restitution_at` and `envelope`; `impulse.checked_restitution`
   admits a law whose values lie in 0 to 1. 

`solver._points` reads e per point; `simulation/contacts.py` logs a pair's envelope and names a law in its warnings.
`Scene.set_restitution` and `set_pair_restitution` take a law (A7.14). Constant e is unchanged. Section "A restitution
that depends on the speed" above gives the law, the range, the data and the runs. Preset:
`ICE_SPHERES_AND_SATURNS_RINGS`, `ICE_LAW_BESIDE_CONSTANT_E`.
