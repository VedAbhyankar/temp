# Tier 1: vector kinematics (2D and 3D)

A ship sails at a steady 5 m/s. A sailor at the top of its mast lets a stone fall. Where does it land: at the foot of
the mast, or some way behind it, since the ship moves on while the stone falls? For two thousand years the answer taught
was "behind".

The argument against the Earth's motion rested on one consequence. If the Earth turned, a stone dropped
from a tower would land far to the west of its foot. Galileo answered that the stone lands at the foot of the mast. That
the reason is the same reason a thrown ball runs a parabola.

Tier 0 could not even pose the question. A falling stone on a moving ship has two motions at once, along the deck and
down, and a line holds one number. Tier 1 gives each body a position, a velocity and an acceleration. Each is a
*vector*, in a plane of two axes (x along, y up) or a space of three (z across).

Tier 1 asks three questions of them.
Why do velocities add? Why do the horizontal and the vertical motions not disturb each other?

And what, if anything, can a passenger on the ship learn about its motion? As at Tier 0, every body is a *body without a
mass*, its acceleration given. The calculator follows each body in closed form, now axis by axis. The engine checks
every *step* against it on every axis.

## Terms

The terms of Tier 0 hold unchanged. They are *the simulation*, a step of length *dt* and *the calculator*. Also a range,
two ranges that *agree*, *the declared error*, a watch and its *event*. A watch notices its *event* at a step, with *its
window*.

The engine *validates* an event when the window holds the calculator's moment. *A vector* is one number per
axis, every one of one dimension: a position's are all lengths. A watch in a plane asks about one axis. The *Relative
motion* tab of the sandbox reads one body's position and velocity as seen from another.

## 1. Two numbers at once: why a position is a vector

A displacement has a size and a direction. Two displacements combine tip to tail, one placed after the other. For
example, 3 m east and then 4 m north is 5 m to the north-east of the start. Written in components, a displacement in a
plane is a pair $a = (a_x, a_y)$, one number per axis. Two of them add, and one scales by a number s, axis by axis
(A1.1):

$$ a + b = (a_x + b_x, a_y + b_y), s a = (s a_x, s a_y). $$ {#eq:vector-sum}

Its length is Pythagoras's (A1.3):

$$ |a| = \sqrt{a_x^2 + a_y^2}. $$ {#eq:length}

In three axes each vector gains a z component, and its length $a z^2$ term under the root. With $a = (3, 0) m$ and
$b = (0, 4) m$, {{ref:eq:vector-sum}} gives $a + b = (3, 4) m$, and {{ref:eq:length}} gives |a + b| = √(3² + 4²) m = 5 m
({{ref:fig:vectors}}).

Velocity is the rate of change of the position vector, and acceleration the rate of change of velocity:

$$ v = \mathrm{d}x/\mathrm{d}t = \lim_{\Delta{}t\to 0} (x(t + \Delta{}t) - x(t))/\Delta{}t, a = \mathrm{d}v/\mathrm{d}t.
$$ {#eq:vector-rates}

Each is a vector: $x(t + \Delta{}t) - x(t)$ is a difference of two vectors, and $1/\Delta{}t$ scales it. The engine
takes the limit axis by axis. So the velocity's x component is the rate of change of the position's x component. Its y
component the rate of change of the y component. The chords of {{ref:fig:vectors}} show the limit on the path of a ball:
every chord's x component is 14.142 m/s. Their y components close on 9.242 m/s as $\Delta{}t$ shrinks.

::: figure vectors
{{svg:tier1.vector_sum}} Vectors add tip to tail. Left: $a = (3, 0) m$ and $b = (0, 4) m$, placed one after the other in
either order, reach one place: $a + b = b + a = (3, 4) m$, whose length the engine gives as 5 m exactly. Right: the path
of a ball launched at 20 m/s and 45° (grey, the calculator). It also shows the chords from its place at 0.5 s to its
places $\Delta{}t$ later. Each chord over its $\Delta{}t$ is a velocity, worked by the engine as a vector: (14.142,
4.342) m/s for

$$
\Delta{}t = 1 \mathrm{s}, (14.142, 8.752) m/\mathrm{s}
$$

for $\Delta{}t = 0.1 \mathrm{s}$, closing on the velocity at 0.5 s, (14.142, 9.242) m/s, along the tangent (dashed).
:::

### Why it must be so

Positions must compose the way displacements do. The order of two displacements must not matter: walking 3 m east and
then 4 m north ends where walking 4 m north and then 3 m east does. That is the commutative addition of vectors, the two
routes round the rectangle of {{ref:fig:vectors}}. The number of axes is a property of the space. The engine takes it as
a choice of each scene, two or three (A1.2): the same vector type serves both.

### Where it holds

The length of a vector is Pythagoras's, the Euclidean metric of flat space (A1.3, the spec's A3). Tier 5 lets a scene
choose another metric and shows what breaks; Tier 13b replaces the metric of space and time by Minkowski's.

## 2. Why the horizontal and the vertical motions do not disturb each other

A ball rolled off a table at 3 m/s and a ball dropped from its edge at the same moment land together. The rolled one
lands 1.5 m out. The horizontal motion is uniform. The vertical is Tier 0's fall. Each goes on as if the other were
absent. Under a constant acceleration a, integrating $a = \mathrm{d}v/\mathrm{d}t$ and then
$v = \mathrm{d}x/\mathrm{d}t$ from the start gives Tier 0's {{ref:eq:0/velocity}} and {{ref:eq:0/position}} on every
axis at once:

$$ v(t) = v_0 + a t, x(t) = x_0 + v_0t + \frac{1}{2}at^2. $$ {#eq:motion}

These vector equations hold because they hold on every axis separately (A1.5). The x component of {{ref:eq:motion}}
names the x components of $x_0, v_0$ and a and no others. The y component the y components: nothing in the motion along
x depends on the motion up.

### The projectile

A ball leaves the origin at speed v and angle $\theta$ above the level, under $a = (0, -g)$. Its launch velocity has the
components

$$ v_0 = (v \cos  \theta, v \sin  \theta), $$ {#eq:launch}

and {{ref:eq:motion}} gives, axis by axis,

$$ x(t) = v \cos  \theta  t, y(t) = v \sin  \theta  t - \frac{1}{2}gt^2. $$ {#eq:projectile}

The height is zero again when $t (v \sin  \theta  - \frac{1}{2}gt) = 0$: at the launch, and after the time of flight

$$ T = 2v \sin  \theta  / g. $$ {#eq:flight}

In that time the ball moves along by

$$
v \cos  \theta  T = 2v^2 \sin  \theta  \cos  \theta  / g,
$$

and since $2 \sin  \theta  \cos  \theta  = \sin  2\theta$, the range is

$$ R = v^2 \sin  2\theta  / g. $$ {#eq:range}

The vertical velocity, $v \sin  \theta$ − gt, is zero at $t = T/2$, the top, where {{ref:eq:projectile}} gives the
height

$$ H = v^2 \sin^2\theta  / (2\mathrm{g}). $$ {#eq:height}

Eliminating the time, $t = x/(v \cos  \theta)$, between the two parts of {{ref:eq:projectile}} gives the path,

$$ y = x \tan  \theta  - g x^2 / (2v^2 \cos^2\theta), $$ {#eq:path}

a parabola with its axis upright. At 20 m/s and 45° under the Earth's surface pull, $9.82022 \mathrm{m}/\mathrm{s}^2$:
$T = 2.880 \mathrm{s}$, $R = 40.732 \mathrm{m}$, $H = 10.183 \mathrm{m}$ at 1.440 s. The sine of $2\theta$ is largest,
1, at θ = 45°, so 45° sends a ball farthest. Since $\sin  2\theta  = \sin (180\circ  - 2\theta)$, the angles $\theta$
and $90\circ  - \theta$ land at one place.

::: figure launch
{{svg:tier1.launch_45}} The ball launched at 20 m/s and 45°, stepped every 1 ms. Left: Euler's place every 0.1 s (blue)
on the calculator's parabola (pink). The top, $H = 10.183 \mathrm{m}$ at 1.4401 s. The landing, $R = 40.732 \mathrm{m}$
at $T = 2.88021 \mathrm{s}$, are the calculator's, as {{ref:eq:flight}} to {{ref:eq:height}} give them. Right, the
landing enlarged: the height's range at each step boundary, $\frac{1}{2} g t \mathrm{d}t = 14 \mathrm{mm}$ either side
at 2.9 s, amber where the range holds zero. The landing lies in the stretch of x shaded, from 40.7294 to 40.7718 m,
which holds the calculator's 40.732 m.
:::

::: figure launcher
{{applet:tier1.projectile}} A launch at any speed and angle, worked by the port of the engine's arithmetic. Set the
speed v, the angle $\theta$ and Euler's step. Left: the calculator's path (pink) and Euler's places (blue). Dashed grey,
the launch at $90\circ  - \theta$, which lands at the same place.

Right: the range the calculator gives at every whole
degree at this speed, largest at 45°. The readout works {{ref:eq:flight}}, {{ref:eq:range}} and {{ref:eq:height}}. Each
has its range from the engine's sines, beside the calculator's root of $y = 0$. It also sets Euler's window beside the
calculator's T.
:::

### Why it must be so

Galileo's argument runs through relativity. Watch the rolled ball from a cart moving along the floor at 3 m/s, its
horizontal velocity. In the cart's frame the ball has no horizontal velocity at all: it is a ball let go from rest. It
falls straight down as any dropped ball does. By the principle of relativity of Section 3, the fall seen from the
steadily moving cart is the ordinary fall.

Seen from the floor, the engine carries that straight fall along at 3 m/s. In each moment the ball drops exactly as far
as the ball let go beside it. The carried ball also moves uniformly along. The independence of the axes is relativity
applied to a fall.

::: figure strobe
{{svg:tier1.strobe}} Rolled off a table, and dropped, as a flash would catch them every 0.05 s. The preset's two balls
leave a 1.225 m table together, one rolled off at 3 m/s and one let go beside it, stepped here every 1 ms. Each flash's
dotted line is level. The engine finds the two heights equal to the last bit, range and all, at every one of the 500
steps (A1.5). The rolled ball runs on the calculator's parabola (dashed) and lands 1.498 m out at 0.4995 s.
:::

### The numbers

[Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) lands both balls in one step, their windows holding the
calculator's √(2 × 1.225 m / 9.82022 m/s²) = 0.4995 s. The rolled ball lands 3 m/s × 0.4995 s = 1.4985 m out.
[One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) launches two balls up at 14.7 m/s. One has 5 m/s along
and the other 25 m/s. Their heights are bit for bit equal at every step.

Both land at the calculator's 2 × 14.7 /
9.82022 = 2.9938 s, 14.969 m and 74.846 m away. [Ball launched at 45 degrees](preset:LAUNCH_45), the spec's first
scenario, tops out at 14.1421 / 9.82022 = 1.440102 s at (20.366, 10.183) m and lands 40.732 m away at 2.88021 s, on the
Earth's surface pull. A parabola fitted through three points of its run holds every other point to 10⁻⁹ m.
[Angles that land together](preset:COMPLEMENTARY_ANGLES) launches five balls at 20 m/s: 15° and 75° land together 20.366
m out, 30° and 60° 35.275 m out, and 45° farthest, 40.732 m ({{ref:fig:angles}}).

::: figure angles
{{svg:tier1.complementary}} Angles that land together. Left: the calculator's paths at 20 m/s, under the Earth's surface
pull, and 15°, 30°, 45°, 60° and 75°. The pairs $\theta$ and $90\circ  - \theta$ land at one place, 20.366 m and 35.275
m out. {{ref:eq:range}} needs $\sin  2\theta  = \sin (180\circ  - 2\theta)$. Right: the range the calculator gives at
every whole degree, a curve of $\sin  2\theta$, with its top at 45°, 40.732 m.
:::

### What breaks without it

Suppose a ball's speed along the ground slowed its fall, as many before Galileo held. Then the faster of the two balls
in `SAME_UPWARD_SPEED` would land later. A gun fired level would keep its bullet in the air longer than a bullet dropped
beside it. In the sandbox the axes can be coupled by hand.

Give the fast ball a vertical acceleration of
$-8 \mathrm{m}/\mathrm{s}^2$ in place of $-9.8 \mathrm{m}/\mathrm{s}^2$. By {{ref:eq:flight}} it lands at
$2 \times  14.7/8 = 3.675 \mathrm{s}$, after its partner. Its distance out is $25 \times  3.675 = 91.9 \mathrm{m}$. No
test of the parabola since Galileo's, at any precision reached, has found anything in nature that does this for falling
bodies near the ground.

### Where it holds

The independence is exact for a constant acceleration. It fails where the acceleration depends on the velocity: air drag
grows with speed, and couples the axes (a later tier's damping). It also fails over distances comparable with a planet's
size. There the pull turns to point at the planet's centre. Tier 5's Newton's cannon, fired fast enough, falls round the
Earth.

## 3. Galileo's ship: why no experiment inside it tells that it moves

Galileo's *Dialogue* (1632) shuts the reader below decks in a large ship. The ship carries flies, butterflies, a bowl of
fish and a bottle dripping into a vessel beneath it. Whether the ship stands still or moves at any steady speed, without
rocking, each one behaves the same. The fish swim to every side alike.

The drops fall into the vessel. A thing thrown to
a friend needs no more force one way than the other. No experiment in the cabin tells that the ship moves. This is the
*principle of relativity*.

### Why it must be so: velocities add

Describe one motion from the ground and from the ship. If the ship moves at the constant vector u, a place x on the
ground is the place

$$ x' = x - u t, t' = t $$ {#eq:galilean}

on board, with one clock for both. Differentiating once and again about the one time,

$$ v' = v - u, a' = a. $$ {#eq:galilean-rates}

Velocities add as vectors (A1.13): a ball thrown forward at (4, 4.91) m/s on a train doing (30, 0) m/s moves at (34,
4.91) m/s over the ground. Accelerations are the same in both frames, and so is every relative position, since
$x_1' - x_2' = (x_1 - u t) - (x_2 - u t) = x_1 - x_2$. So the engine describes any motion, given by its acceleration and
the relative places of bodies, the same way on board and ashore. The stone let go from the mast, which shares the ship's
velocity when released, falls to the foot of the mast.

### The numbers

[Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN) plays one lob on a train at 30 m/s and on the platform.
Over the ground the train's ball flies 34 m at 34.35 m/s. The platform's flies 4 m at 6.33 m/s. Seen from its thrower,
each is at (2, 1.229955 ± 0.0025) m at 0.5 s and (4, 0.00491 ± 0.0049) m at 1 s. One window, 0.999 to 1.001 s, validates
both catches, holding 1 s. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) adds a shot of (−25,
9.82) m/s to a train's (25, 0) m/s.

For the ground the ball has no horizontal velocity at all. It rises and falls on the
spot, its x exactly 0 m at every step. The cannon moves 50 m away.
[Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) is the stone from the mast. The thrower sends it straight
up at 9.8 m/s from a cart doing 2 m/s. It lands back in the cart at 2 s, 4 m along.

::: figure train
{{svg:tier1.train_catch}} The figure steps one lob every 10 ms. The lob has 4 m forward and 4.91 m/s up. The engine
throws it from a train at 30 m/s, and from the platform. Left, both seen from the platform: the train's ball flies 34 m,
the platform's 4 m.

Grey, the train's thrower and catcher every 0.25 s. Right: each ball's place less its thrower's,
worked by the engine sample by sample as {{ref:eq:galilean}} has it. The two paths lie on one another, at (2, 1.252 ±
0.025) m at 0.5 s. The engine validates both catches at 1 s.
:::

### What breaks without it

Suppose a body thrown on the train kept the velocity of the throw alone, (4, 4.91) m/s, and lost the train's. Then the
stone from the mast would fall from rest for the time

$$ t = \sqrt{2h/g} $$ {#eq:fall}

that a fall from a height h takes. The stone lands behind the mast's foot by the distance the ship sails meanwhile,
$u \sqrt{2h/g}$. From a 20 m mast at $5 \mathrm{m}/\mathrm{s}, 5 \times  \sqrt{2 \times  20/9.82} = 10.1 \mathrm{m}$
behind. A sailor could measure the ship's speed with a stone and a tape.

The ship's motion would no longer be relative.
There would be one frame, the one whose stones fall at the foot of the mast. The engine would single that frame out from
all others.

::: figure mast
{{applet:tier1.mast}} The stone from the mast. A ship sails at u. A stone is let go from the top of its 20 m mast and
falls under $9.82 \mathrm{m}/\mathrm{s}^2$. Seen from the shore it runs a parabola. Seen from the deck, $x' = x - u t$
worked by the port of the engine, it falls straight down to the mast's foot, at every u. Untick the box to give the
stone no share of the ship's velocity: it lands $u \sqrt{2h/g}$ behind the foot, 10.09 m at 5 m/s. A sailor on the deck
could read the ship's speed.
:::

### Where it holds

Velocities add without limit only far below the speed of light. Tier 13b replaces u + v by $(u + v)/(1 + uv/c^2)$, whose
correction for a 4 m/s throw on a train at 30 m/s is $uv/c^2 = 1.3 \times  10^{-15}$. The one clock shared by every
frame is the spec's assumption A4, absolute simultaneity, which Tier 13b relaxes.

## 4. The edge of relativity: an accelerating train, and a falling monkey

The principle of relativity covers steady motion. Let a frame's origin move as $x_f(t)$, with an acceleration $a_f$ of
its own. A place x is then $x' = x - x_f(t)$ in that frame, and differentiating twice,

$$ a' = a - a_f. $$ {#eq:accelerating}

[One ball, two trains](preset:ONE_BALL_TWO_TRAINS) tosses a ball straight up beside two trains moving at 10 m/s, one
steady and one speeding up at $2 \mathrm{m}/\mathrm{s}^2$. The ball comes back to hand height at 1 s, 10 m along. It is
in the steady passenger's hand, and 1 m behind the speeding one. The *Relative motion* tab of the speeding one reads the
ball at (−1.001 ± 0.001, 0 ± 0.0049) m. Seen from the speeding train, the ball moved with an acceleration of
$(0, -9.82) - (2, 0) = (-2, -9.82) m/\mathrm{s}^2$.

By {{ref:eq:accelerating}}, something that is not there seems to
push it backwards. Over the 1 s of its flight that push carries it $\frac{1}{2} \times  2 \times  1^2 = 1 \mathrm{m}$
back. Experiment tells a frame that accelerates from a steady one. Galileo's principle has an edge there.

::: figure trains
{{svg:tier1.two_trains}} The figure shows one ball tossed up at 4.91 m/s beside two trains at 10 m/s. One train is
steady and the other speeds up at $2 \mathrm{m}/\mathrm{s}^2$. The engine steps the figure every 10 ms. Left: from the
ground, the ball's path and each thrower's place every 0.25 s.

Right: the ball's place less each thrower's, worked by
the engine. For the steady train it goes straight up and down. For the speeding one it traces a parabola leaning back.
The parabola ends at −0.99 ± 0.01 m at 1 s, holding the calculator's −1 m.
:::

A frame can also accelerate with the bodies. [The monkey and the hunter](preset:MONKEY_AND_HUNTER) fires a dart straight
at a monkey 20 m away and 10 m up. The shot comes at the instant the monkey lets go of its branch. Both share the
acceleration (0, −g), so by {{ref:eq:motion}} the dart's place less the monkey's is

$$ x_d - x_m = (x_{d0} - x_{m0}) + (v_d - v_m) t, $$ {#eq:monkey}

with no acceleration in it: seen from the falling monkey, the dart flies in a straight line at its launch velocity.
Aimed at the monkey, D along and h up, the dart leaves at $v_d = s (D, h)$ for some rate s. The monkey from rest;
{{ref:eq:monkey}} then reads (s t − 1)(D, h), which reaches zero at $t = 1/s$. The dart at (20, 10) m/s has $s = 1$ per
second, and meets the monkey at $1 \mathrm{s}, 10 - \frac{1}{2} \times  9.8 \times  1^2 = 5.1 \mathrm{m}$ up, its event
validated. A frame that falls with every body in it cancels the fall for all of them at once.

::: figure monkey
{{svg:tier1.monkey}} The monkey and the hunter, stepped here every 10 ms. Left, from the ground: the dart (blue) on its
parabola, the monkey (green) falling from its branch. A dotted line joins one to the other every 0.25 s. Each lies along
the line of aim. {{ref:eq:monkey}} gives this as (s t − 1)(D, h). Right: the dart's place less the monkey's, worked by
the engine: a straight line at (20, 10) m/s, reaching zero at 1 s, the meeting's window 0.99 to 1.01 s.
:::

::: figure hunter
{{applet:tier1.monkey}} The monkey and the hunter at any speed of the dart, aimed at the branch. The dart reaches the
monkey's x at $t = 20 \mathrm{m} / v_x$. There it is level with the monkey at every speed: the port of the engine's
calculator finds both places, and their ranges agree. Below about 15.65 m/s the meeting comes after the monkey falls
past $y = 0$.

Nothing at Tier 1 stops a body there (A0.31). So they meet below the ground's level. Seen from the falling
monkey, the dart flies straight along the line of aim.
:::

Kinematics cannot say which of these frames is the one in which a body left alone moves in a straight line at a steady
speed. Every acceleration here is given, and nothing causes it. Tier 2 answers: Newton's first law defines such frames,
inertial frames. The cause of every departure from steady motion is a force.

## 5. Motion along a curve: the tangent, the normal and the radius of curvature

A stone on a string goes round a 2 m circle at 3 rad/s. Its speed is 6 m/s at every moment, and still it accelerates: at
the start its velocity is (0, 6) m/s, a quarter of a turn later (−6, 0) m/s. The change of velocity over that quarter
turn, which takes $\pi /6 = 0.524 \mathrm{s}$, is (−6, −6) m/s. Its size is 8.49 m/s. The average acceleration is
$16.2 \mathrm{m}/\mathrm{s}^2$. At each instant the acceleration is $18 \mathrm{m}/\mathrm{s}^2$ and points at the
centre. Sections 1 to 4 gave each body one acceleration, held constant through a step.

No such acceleration follows this
stone: its direction turns with the body. Re-opening 9, below, extends Tier 1. It describes motion along any curve given
as a function of time. It also splits the acceleration into the part that changes the speed and the part that turns the
velocity. It stays kinematics. The path is given, and nothing yet says what holds the stone on its circle.

### The path $r(t)$, and its derivatives as limits

A path is a position given as a function of time, $r(t)$. The velocity is the limit of the displacement over the time it
takes,

$$ v(t) = \lim_{h\to 0} (r(t + h) - r(t)) / h = \mathrm{d}r/\mathrm{d}t, $$ {#eq:velocity-limit}

and the acceleration the same limit taken of v: $a = \mathrm{d}v/\mathrm{d}t = d^2r/\mathrm{d}t^2$. In a fixed basis
$\hat{x}$, ŷ the engine takes the limit component by component, since $r = x \hat{x} + y$ ŷ and $\hat{x}$, ŷ do not
change: $\mathrm{d}r/\mathrm{d}t = (\mathrm{d}x/\mathrm{d}t) \hat{x} + (\mathrm{d}y/\mathrm{d}t)$ ŷ. For the stone,
$r = R (\cos  \theta, \sin  \theta)$ with $\theta  = \omega{}t, R = 2 \mathrm{m}$ and
$\omega  = 3 \mathrm{rad}/\mathrm{s}$. Writing $\hat{e}_r = (\cos  \theta, \sin  \theta)$ for the unit vector from the
centre and $\hat{e}_\theta  = (-\sin  \theta, \cos  \theta)$ for the one a quarter turn ahead, the chain rule gives

$$ d\hat{e}_r/\mathrm{d}t = \dot{\theta} \hat{e}_\theta, d\hat{e}_\theta /\mathrm{d}t = -\dot{\theta} \hat{e}_r, $$
{#eq:turning-basis}

so $v = R \dot{\theta} \hat{e}_\theta$ and $a = R \ddot{\theta} \hat{e}_\theta  - R \dot{\theta}^2 \hat{e}_r$. At
$\omega  = 3 \mathrm{rad}/\mathrm{s}$: $v = 6 \mathrm{m}/\mathrm{s}$ along $\hat{e}_\theta$, and
$a = -18 \mathrm{m}/\mathrm{s}^2$ along $\hat{e}_r, 18 \mathrm{m}/\mathrm{s}^2$ toward the centre
([Uniform circular motion](preset:UNIFORM_CIRCLE)). The engine writes each path's r, v and a in closed form, and the
author works each derivative by hand from the one before. The engine evaluates them in its interval arithmetic. So every
value carries a proven range (A1.20): at 0.5 s the stone's acceleration is
$(-1.27327, -17.9549) \pm  5e-15 \mathrm{m}/\mathrm{s}^2$.

### The moving frame: T and N

Along any path that is moving, $v \ne  0$, the direction of motion is the unit tangent. The unit tangent is a unit
vector: it scales v by the reciprocal of its length,

$$ T = (1/v) v, v = |v|, $$ {#eq:tangent}

and $v = v T$. Differentiating the product, a = (dv/dt) T + v (dT/dt). T has length one at every moment, so
$T \cdot  T = 1$, and differentiating, $2 T \cdot (\mathrm{d}T/\mathrm{d}t) = 0$: dT/dt is at right angles to T. Its
size measures how fast the direction turns. Let s be the distance along the path, $\mathrm{d}s/\mathrm{d}t = v$, and
$\phi$ the angle of T.

Then $|dT/d\phi | = 1$ and the curvature is $\kappa  = d\phi /\mathrm{d}s$, the turn per metre. The radius of curvature
is $\rho  = 1/\kappa$, the radius of the circle that fits the path best at that point, the osculating circle. With N the
unit vector along dT/dt, toward the centre of that circle,

dT/dt = (dT/

$$ \mathrm{d}s)(\mathrm{d}s/\mathrm{d}t) = \kappa  v N = (v/\rho) N, $$ {#eq:frenet}

and the acceleration splits as

$$ a = (\mathrm{d}v/\mathrm{d}t) T + (v^2/\rho) N. $$ {#eq:intrinsic}

The first part, the tangential acceleration, changes the speed. The second, the normal acceleration, turns the velocity
and changes no speed. T and N form a frame that moves with the body. It changes representation. It goes from the fixed
components $(a_x, a_y)$ to the components (a · T, a · N) along a basis that turns as the body goes. Differentiating N in
the same way gives $\mathrm{d}N/\mathrm{d}t = -(v/\rho) T$, which is {{ref:eq:turning-basis}} again with
$\dot{\theta} = v/\rho$.

The engine takes each part from v and a alone (`physics/kinematics/curvilinear.py`, `intrinsic`):

$$ \mathrm{d}v/\mathrm{d}t = a \cdot  T, v^2/\rho  = |v \times  a| / v, \kappa  = |v \times  a| / v^3, N =
(1/(v^2/\rho)) (a - (\mathrm{d}v/\mathrm{d}t) T). $$ {#eq:intrinsic-from-va}

The second follows from {{ref:eq:intrinsic}}:

$$
v \times  a = v T \times  ((\mathrm{d}v/\mathrm{d}t) T + (v^2/\rho) N) = (v^3/\rho) T \times  N,
$$

and $|T \times  N| = 1$. In a plane v × a is a number. Its sign says which way the path turns: the signed curvature
$(v \times  a)/v^3$ is positive when the path turns counterclockwise. Two cases refuse a part. Where the speed's range
holds zero there is no direction of motion. So the engine refuses T, N and $\rho$ (A1.21).

Where the normal part's range holds zero the path is straight to first order there. N has no direction.
$\rho  = 1/\kappa$ is unbounded above, and infinite at an exact inflection, where the osculating circle becomes the
tangent line. The engine reports the curvature in its place, finite and passing through zero. It does not report N and
$\rho$ (A1.22).

#### Uniform circular motion, from the general form

On a circle of radius R at constant $\dot{\theta} = \omega, v = R\omega$ is constant, so $\mathrm{d}v/\mathrm{d}t = 0$,
and the normal part is $v^2/\rho$ with $\rho  = R$:

$$ a = (v^2/R) N = \omega^2R N. $$ {#eq:centripetal}

The engine's split agrees with {{ref:eq:centripetal}} within its ranges. It does so for a 2 m circle at 3 rad/s, a 0.35
m wheel at 40 rad/s and the Moon's circle, at five moments each (`tests/test_tier1_curvilinear.py`). For the stone:

$$
\mathrm{d}v/\mathrm{d}t = 0 \pm  3.4e-15 \mathrm{m}/\mathrm{s}^2, v^2/\rho  = 18 \pm  3.4e-14 \mathrm{m}/\mathrm{s}^2, \rho  = 2 \pm  8.7e-15 \mathrm{m}.
$$

#### The wheel spun up

If $\ddot{\theta} = \alpha$ is constant, $v = R\alpha{}t$ and the tangential part is $R\alpha$ while the normal part is
$R \alpha^2 t^2. [A$ wheel spun up](preset:WHEEL_SPUN_UP) at $4 \mathrm{rad}/\mathrm{s}^2$ from rest,
$R = 0.336 \mathrm{m}$, reads $\mathrm{d}v/\mathrm{d}t = 1.344 \mathrm{m}/\mathrm{s}^2$ at 1 s, 2.5 s and 5 s, and
$v^2/\rho  = 5.376, 33.6$ and $134.4 \mathrm{m}/\mathrm{s}^2$. At $t = 0$ the valve is at rest, so the engine refuses
the split (A1.21). Its acceleration, $1.344 \mathrm{m}/\mathrm{s}^2$ along the way it will move, is still well defined.
[A car speeding up through a bend](preset:CAR_THROUGH_A_BEND) of 120 m at $1.5 \mathrm{m}/\mathrm{s}^2$ from 12 m/s
keeps $\mathrm{d}v/\mathrm{d}t = 1.5 \mathrm{m}/\mathrm{s}^2$ while $v^2/\rho$ grows from 1.2 to
$5.41875 \mathrm{m}/\mathrm{s}^2$ by 9 s.

#### The projectile, from the general form

A ball under $a = (0, -g)$ has $T = (\cos  \theta, \sin  \theta), \theta$ the velocity's angle above the level. Then
$a \cdot  T = -g \sin  \theta$ and

$$
|v \times  a|/v = g v_x/v = g \cos  \theta:
$$

$$ \mathrm{d}v/\mathrm{d}t = -g \sin  \theta, v^2/\rho  = g \cos  \theta, \rho  = v^2/(g \cos  \theta). $$
{#eq:projectile-split}

At the apex $\theta  = 0, v = v_x$, and ρ = vₓ²/g. [The projectile decomposed](preset:PROJECTILE_DECOMPOSED), 20 m/s at
45°: at launch $\mathrm{d}v/\mathrm{d}t = -6.92965 \mathrm{m}/\mathrm{s}^2$ and v²/ρ = 6.92965 m/s², g sin 45° and
$g \cos  45\circ, \rho  = 57.72 \mathrm{m}$. At 1.443 s, the step nearest the apex at
$1.443075 \mathrm{s}, v^2/\rho  = 9.8 \mathrm{m}/\mathrm{s}^2$ and
$\rho  = 20.408 \mathrm{m} = (14.1421 \mathrm{m}/\mathrm{s})^2/(9.8 \mathrm{m}/\mathrm{s}^2)$. The engine's test holds
$\rho$ at the exact apex against $v_x^2/g$. The normal part at four moments against $g v_x/v$, every one within the
ranges.

#### The cusp, where the frame fails

A point on the rim of a rolling wheel traces a cycloid. With the hub at $h(t)$ moving at $R\omega$ and the point turning
about it, $r = h + R \hat{e}(\phi), \phi  = -\omega{}t - \pi /2$. Because the hub's velocity is constant,
$a = R\omega^2$ toward the hub, always. The speed is $2R\omega  |\sin (\omega{}t/2)|$ and the radius of curvature
$4R |\sin (\omega{}t/2)|. [A$ point on a rolling wheel](preset:CYCLOID_CUSP), $R = 0.336 \mathrm{m}$ at 20 rad/s: at the
top, 13.44 m/s and $\rho  = 1.344 \mathrm{m}$. At 0.314 s, 0.16 ms before the ground, 0.0214 m/s and
$\rho  = 2.14 \mathrm{mm}$, with $\mathrm{d}v/\mathrm{d}t = -134.4 \mathrm{m}/\mathrm{s}^2$ and
$v^2/\rho  = 0.214 \mathrm{m}/\mathrm{s}^2$.

At the ground the speed is 1e-14 ± 1e-14 m/s. The engine refuses the split. As $v \to  0, \rho  = v^2/a_n \to  0$ while
|a| stays $134.4 \mathrm{m}/\mathrm{s}^2$: a cusp. T has no value there. Before the cusp the point moves straight down,
$T \to$ −ŷ. After it, the point moves straight up, $T \to$ +ŷ. So no one direction of motion belongs to that instant.

#### An S-bend, where the curvature changes sign

On the road y = A sin(kx) driven at u along x, κ = −Ak²u³ sin(kut)/v³. [An S-bend](preset:S_BEND),
$A = 20 \mathrm{m}, k = \pi /100$ per metre, $u = 15 \mathrm{m}/\mathrm{s}$: at the first crest, 3.34 s, the signed
curvature is −0.019739 /m (a right turn, $\rho = 50.66$ m, $v^2/\rho = 4.44129$ m/s²). At 6.67 s, past the crossing
at $x = 100 \mathrm{m}$, it is $+1.88 \times 10^{-5}$ /m, $\rho = 53$ km. At the second crest, +0.0197392 /m. N flips
sides at the crossing, where it is undefined, and $\rho$ grows without bound on either side, infinite at the crossing
itself. The signed curvature passes smoothly through zero. The run reports it there, its range holding zero.

### The polar components

About a pole O in a plane, a place is $r = r \hat{e}_r$ with $r = |r|$ and $\hat{e}_r$ at angle $\theta$.
Differentiating with {{ref:eq:turning-basis}},

$$ v = \dot{r} \hat{e}_r + r \dot{\theta} \hat{e}_\theta, \quad a = (\ddot{r} - r \dot{\theta}^2) \hat{e}_r + (r
\ddot{\theta} + 2 \dot{r} \dot{\theta}) \hat{e}_\theta. $$ {#eq:polar}

The radial part $a_r = \ddot{r} - r \dot{\theta}^2$ holds the circle's $-r\dot{\theta}^2$. The transverse part
$a_\theta = r \ddot{\theta} + 2 \dot{r} \dot{\theta}$ holds the term $2 \dot{r} \dot{\theta}$, which appears whenever
the distance and the angle change together. The engine takes $\dot{r} = v \cdot \hat{r}$,
$\dot{\theta} = (r \times v)/r^2$, $\ddot{r} = (v \cdot v + r \cdot a - \dot{r}^2)/r$ and
$\ddot{\theta} = (r \times a)/r^2 - 2 \dot{r} \dot{\theta}/r$, and forms $a_r$ and $a_\theta$ from them (`polar_split`),
in a plane and away from the pole (A1.23). On a circle about the pole they are the intrinsic split again with
$N = -\hat{e}_r$: the wheel at 2.5 s reads $a_r = -33.6$ m/s², $a_\theta = 1.344$ m/s².

A body moves in a straight line
at a steady 6 m/s past the pole. It has $a = 0$, and still $\ddot{r}$ and $\ddot{\theta}$ are each nonzero. At 3 s, 30 m
before and 10 m beside the pole, the engine finds $\ddot{r} > 0$ and $\ddot{\theta} < 0$. Yet $a_r$ and $a_\theta$ each
agree with zero, the terms cancelling within their ranges.

### Velocity and acceleration from a sampled path

A path known only by its places at moments h apart (a film, a table of an ephemeris) gives v and a by differences.
Taylor's theorem with Lagrange's remainder,
$r(t \pm  h) = r \pm  h r' + \frac{1}{2}h^2 r'' \pm  (1/6) h^3 r'''(\xi \pm)$ on each axis, gives the central
differences

$$ v \approx  (r(t + h) - r(t - h)) / 2h, |\mathrm{error}| \le  M_3 h^2/6, a \approx  (r(t + h) - 2 r(t) + r(t - h)) /
h^2, |\mathrm{error}| \le  M_4 h^2/12, $$ {#eq:central}

where $M_3$ and $M_4$ bound the third and fourth derivatives on [t − h, t + h]. These are the truncation errors. The
engine adds them to each axis's range. The quantities count the rounding of the samples and of every operation (A1.24).
Rounding grows as h shrinks: each place carries about $\epsilon |r|, \epsilon  = 2^{-53}$, and dividing by 2h makes it
$\epsilon |r|/h$.

The total, $M_3h^2/6 + \epsilon |r|/h$, is least near h* $= (3\epsilon |r|/M_3)^{1/3}$. For the stone at
$0.5 \mathrm{s}, |r| = 2 \mathrm{m}$ and $M_3 = R\omega^3 = 54 \mathrm{m}/\mathrm{s}^3$, so h*
$\approx  2 \times  10^{-6} \mathrm{s}$. The engine's ranges show it:

| h (s) | $M_3h^2/6 (m/\mathrm{s})$ | range of v's x component (m/s) | true error of the bare difference (m/s) | range of a's x component $(m/\mathrm{s}^2)$ |
|---|---|---|---|---|
| $10^{-1}$ | 0.09 | 0.09 | 0.0894 | 0.135 |
| $10^{-3}$ | $9 \times  10^{-6}$ | $9 \times  10^{-6}$ | $8.98 \times  10^{-6}$ | $1.35 \times  10^{-5}$ |
| $10^{-4}$ | $9 \times  10^{-8}$ | $9 \times  10^{-8}$ | $8.98 \times  10^{-8}$ | $2.23 \times  10^{-7}$ |
| $10^{-6}$ | $9 \times  10^{-12}$ | $5.77 \times  10^{-10}$ | $3.47 \times  10^{-11}$ | $1.32 \times  10^{-3}$ |
| $10^{-8}$ | $9 \times  10^{-16}$ | $6.11 \times  10^{-8}$ | $2.09 \times  10^{-8}$ | 14 |

At large h the declared truncation is the error, nearly to the digit. At small h rounding dominates. It ruins the second
difference first, since that difference divides by $h^2$. Its best spacing, $(48\epsilon |r|/M_4)^{1/4}$ with
$M_4 = R\omega^4 = 162 \mathrm{m}/\mathrm{s}^4$, is about $10^{-4}$ s. A bare difference without the truncation's
widening misses the true velocity: at $h = 0.01 \mathrm{s}$ it is 0.0009 m/s off, outside its rounding range
(`tests/test_tier1_curvilinear.py`).

### History: Huygens, and Newton's polygon

Huygens, *De vi centrifuga* (written 1659, published 1703). Huygens studied the body on a turning wheel from a frame
that turns with it. He found its "centrifugal tendency" as the distance it would draw away from the wheel in a short
time. That distance grows as the square of the time, like a fall. His rule: the tendency is as the square of the speed
over the radius. His proposition has this form.

A body goes round a circle at the speed it acquires in falling from a
height equal to a quarter of the diameter. Its centrifugal tendency equals its weight. Mapped term by term: the quarter
diameter is r/2. The fall gives $v^2 = 2g(r/2)$ = gr. The tendency is the size $v^2/r$ of {{ref:eq:centripetal}}, read
in the turning frame. "Equal to its weight" is $v^2/r = g$.

What carries over is $v^2/r$. We reinterpret its sign and frame: an acceleration toward the centre, seen from the
ground. The vector N is what we add. [Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA) puts a ball on a 1 m circle
at $\sqrt{9.8} = 3.1305 \mathrm{m}/\mathrm{s}$ beside a stone that falls 0.5 m. The engine validates the stone's fall at
0.32 ± 0.001 s (exact 0.31944 s). The ball's normal part reads $9.8 \mathrm{m}/\mathrm{s}^2$ throughout.

Huygens, *Horologium oscillatorium* (1673), Part III. For his pendulum clock Huygens needed the curve whose evolute (the
locus of its centres of curvature) is a given curve. He found that the evolute of a cycloid is an equal cycloid. The
radius of curvature of a curve $y(x)$, in modern form,

$$ \rho  = (1 + y'^2)^{3/2} / |y''|, $$ {#eq:huygens-rho}

maps to the path's form by $y' = v_y/v_x$ and $y'' = (v_xa_y - v_{\mathrm{ya}}_x)/v_x^3$:
$(1 + y'^2)^{3/2} = v^3/|v_x|^3$, so $\rho  = v^3/|v \times  a|$, the reciprocal of $\kappa$ in
{{ref:eq:intrinsic-from-va}}. On the projectile's parabola at the apex, $y' = 0$ and $y'' = -g/v_x^2$, so
$\rho  = v_x^2/g, 20.408 \mathrm{m}$ for the 45° throw.

Newton, *Principia* (1687), Book I, Propositions 1 to 4. Proposition 1 replaces a smooth orbit by a polygon. The body
moves uniformly along each side. At each corner it receives an impulse toward a fixed centre.

Each triangle swept from
the centre has the same area as the one before. The reason: the impulse toward the centre leaves the triangle's height
over the radius unchanged. Letting the sides shrink to zero, the polygon becomes the curve and equal areas are swept in
equal times. Proposition 2 is the converse.

Proposition 4 treats bodies on circles. The "centripetal forces" are as the squares of the arcs described in equal times
divided by the radii, $v^2/r$. Corollary 6 notes that if the periods go as $r^{3/2}$, the forces vary inversely as the
squares of the radii. In modern terms Newton's polygon is the limit {{ref:eq:velocity-limit}} taken geometrically. His
centripetal force per unit mass is the normal acceleration $v^2/\rho$ of {{ref:eq:intrinsic}}.

What makes it a force is
Tier 2's. [The Moon's centripetal acceleration](preset:MOON_CENTRIPETAL) uses 384 400 km and a sidereal month of 27.3217
d (the NASA fact sheet's figures, with their least counts). It gives 1023.16 ± 0.14 m/s and
$2.72333 \pm  0.0011 \mathrm{mm}/\mathrm{s}^2$ toward the Earth. Newton set this figure beside the fall of a stone (Book
III, Prop. 4).

#### In the simulation

`physics/kinematics/curvilinear.py`: `Path` with `circle`, `constant_acceleration`, `cycloid`, `sine`; `intrinsic`,
`polar_split`, `sampled_velocity`, `sampled_acceleration` (A1.20 to A1.24). `Scene.add_path` places a body on a path at
the scene's clock (A1.25). The Show menu draws $T, N, (\mathrm{d}v/\mathrm{d}t) T, (v^2/\rho) N$ and the osculating
circle.

## 6. Where the plane ends

- Given accelerations. The same push of 200 N speeds a shopping cart fifty times as much as a car. Tier 1 has no word
  for a push or for heaviness. That is the trigger to leave, answered by Tier 2's mass and force.
- No products of vectors. The work a force does is a dot product (Tier 3), a torque a cross product (Tier 6). Tier 1 has
  neither (A1.6), and no closest approach of two bodies in general, which needs the first.
- No cause of a curve. Section 5 describes motion along any prescribed curve, the stone's $18 \mathrm{m}/\mathrm{s}^2$
  toward the centre among it. It says nothing of what holds the stone on its circle. That is a force, Tier 2's.
- Nothing stops a body. The ground at $y = 0$ is a level that stops nothing (A0.31): collisions are Tier 4's and Tier
  7's.
- Flat space, absolute time, velocities without limit: the edges of Section 1 and Section 3, for Tiers 5 and 13b.

The rest of these notes is reference. It covers the scope, the mathematics, the physics worked in full and the
simulation. It also covers the assumptions and the measured results. It covers what the notes leave out, the departures
from the spec, the trigger to leave, the concepts and their code, and the literature.

## Reference

### Scope

#### In

Positions, velocities and accelerations as vectors, in two axes (x along, y up) or three (z across), the number of axes
chosen per scene. Projectile motion, and the independence of the horizontal and vertical motions. Relative velocity by
subtraction. Curvilinear motion along a prescribed path.

The parts: tangential and normal acceleration, the radius of
curvature, the polar components, and velocity and acceleration from sampled places (re-opening 9). Launch directions
given by angles. Telemetry: every quantity a body reports, from a registry each tier adds to.

Forbidden at this tier (spec, Tier 1). Force and mass, or anything saying why an acceleration has its value (Tier 2).
Dot and cross products (Tiers 3 and 6), normalize, the angle between two vectors. Rotation and orientation (Tier 6).

#### Trigger to leave

The same push speeds a shopping cart fifty times more than a car. Kinematics has no vocabulary for a push or for
heaviness (see *The trigger to leave*).

### The mathematics

#### Vectors

A `Vector` is one `Quantity` per axis, every one of one dimension (A1.4): a position's components are all lengths. It
states its number of axes, its dimension N, and vectors with different numbers never combine (A1.2, `AxisCountError`).
`Vector2` and `Vector3` are thin constructors over the one dimension-parametric type, so whether a scene is flat or
solid is a choice made per scene. The spec (Assumption A1.2) needs no later refactor.

Vectors add and subtract component by component, and scale by a number or a quantity (a velocity times a time is a
displacement). Every result is again a vector (A1.1). Each component's range is the Tier 0 arithmetic's, every rounding
counted.

The length of a vector is the Euclidean norm, $|v| = \sqrt{v_1^2 + \ldots  + v_N^2}$: Pythagoras, flat space (A1.3). A
sum of squares is nonnegative. A component whose range straddles zero has a square whose range does too. The sum's range
can then reach below zero. The engine cuts it there: the length's range is [0, U], with U an upper bound on √(the sum's
upper end). The engine writes it as midpoint U/2 with radius U/2, so both ends are exact and the lower end is exactly
zero.

The engine builds nothing more (A1.6). There is no dot product (work, at Tier 3) and no cross product (torque, at Tier
6). There is no normalize and no angle between two vectors. A test fails if any of them appears unasked.

#### Handedness

A reader can take three axes in two ways, and the choice is a convention. Maxwell's Treatise of 1873, vol. 1, art. 23,
adopts the right-handed system and sets its mirror, the left-handed one, beside it. Gibbs's *Elements of Vector
Analysis* (1881–84) writes the vector product as the cross and fixes its sign by the right hand. Heaviside's
*Electromagnetic Theory* (1893), vol. 1, uses the same product for the field equations. The engine's cross product of
two vectors in space (re-opening 8) is that product, and it is right-handed: $x \times  y = z$.

A triple product gives the sign. A frame $e_1, e_2, e_3$ is right-handed when $e_1 \cdot  (e_2 \times  e_3)$ is
positive, +1, and left-handed when it is negative, −1. Where the range of the triple product holds zero, no sign is
proven. The engine refuses the handedness (A1.27).

A reflection in a plane with unit normal n is v − 2 (v · n) n. It
keeps every length. It turns the frame's triple product to its negative, since its determinant is −1. Its image of a
cross product is the cross product of the images, reversed.

A helix gives the test. Its closed form is

$$
r(t) = (R \cos  \omega{}t, R \sin  \omega{}t, c t),
$$

with

$$
v = (-R\omega  \sin  \omega{}t, R\omega  \cos  \omega{}t, c), a = (-R\omega^2 \cos  \omega{}t, -R\omega^2 \sin  \omega{}t, 0)
$$

and

$$
j = (R\omega^3 \sin  \omega{}t, -R\omega^3 \cos  \omega{}t, 0).
$$

Then $a \times  j = (0, 0, R^2\omega^5)$, and $v \cdot  (a \times  j) = c R^2 \omega^5$ at every moment. Its sign is the
sign of $c\omega$, and its mirror image, with c reversed, has the opposite sign. The reflection of the helix through
$z = 0$ is the mirror helix at every moment (the engine's test holds it to $10^{-12} \mathrm{m})$.

[The right-hand rule on a wheel](preset:RIGHT_HAND_WHEEL) is a valve on a 0.5 m wheel turning at 2 rad/s. At 0 s its r ×
v is $(0, 0, 0.5) m^2/s$ and $\omega  = r \times  v / r^2 = (0, 0, 2) \mathrm{rad}/\mathrm{s}$. At 3 s, when it has
turned 6 rad, it is at (0.480, −0.140, 0) m. Its r × v and $\omega$ are the same, since a circle keeps them. Its
acceleration is $2.00 \mathrm{m}/\mathrm{s}^2$ toward the hub, $R\omega^2. [A$ helix and its mirror
image](preset:MIRROR_HELIX) climbs at ±0.6 m/s: at 3 s the right-handed helix is at (0.480, −0.140, 1.8) m and its
triple product is $+4.8 \mathrm{m}^3/s^6$, the value $c R^2 \omega^5 = 0.6 \times  0.25 \times  32$.

The mirror image, at $z = -1.8 \mathrm{m}$, reads $-4.8 \mathrm{m}^3/s^6$, with the same a and j.
[The same wheel in a left-handed world](preset:LEFT_HANDED_WORLD) is the wheel with A1.27 bent before the run: the same
motion, at (0.480, −0.140, 0) m with $v = (0.279, 0.960, 0) m/\mathrm{s}$. Its r × v and $\omega$ read
$(0, 0, -0.5) m^2/s$ and (0, 0, −2) rad/s. The frame's triple product reads −1.

[The cross product in a plane](preset:FLAT_CROSS_PRODUCT) has no axis of its own in two axes. For a ball at (4, 3) m
with $v = (-2, 6) m/\mathrm{s}$, the single component $r_x v_y - r_y v_x$ is $30 \mathrm{m}^2/s$ at 0 s. The figure
draws the vector $(0, 0, 30) m^2/s$ out of the plane beside it. Its rate is $r \times  a = -39.2 \mathrm{m}^2/s^2$ at
the start. At the landing, 1.60577 s by the calculator, the ball is at $x = 0.788 \mathrm{m}$ moving at (−2.00, −9.74)
m/s. The scalar is $-7.68 \mathrm{m}^2/s$, since it has passed through zero.

What a left-handed world changes, and what it does not. A quantity defined by one cross product is an axial vector:
$\omega$, the angular momentum $L = r \times  m v, r \times  v$. The magnetic field B of the Lorentz force q v × B. A
bent frame reverses every cross product the scene reads through `Scene.cross`: the wheel's $\omega$, the helix's triad,
the orbit's angular momentum $h = r \times  v$. The system's angular momentum in the Laws table.

The polar split's $\dot{\theta}$ is the rate of the angle measured from x toward y, a reading of an angle, and keeps its
sign. A product of two cross products, a × (b × c), is unchanged, since each cross product flips and the two flips
cancel. So the orbit's eccentricity $e = (v \times  h)/\mu  - \hat{r}$ stays unchanged as well, since two cross products
build it (the second one through h). Every measured length and angle stays unchanged too, since dot products and norms
build them.

The engine's own products still take the right-handed product. These are the Lorentz force,
B of a magnet or a wire, the torques of rigid bodies and the contacts. A scene holding charges, magnetic sources, fields
that move or rigid bodies refuses the bend, naming them.

The engine refuses each of them in a bent scene, at the moment the scene adds it. The reach of A1.27 is the readings of
directions. The forces that take them are a later tier's re-opening.

Tier boundary. The spec's Tier 1 list holds the cross product back to Tiers 3 and 6. The cross product entered Tier 1
when Tier 6 and Tier 11a needed it (re-openings 2 and 8). Handedness needs no new operation.

It needs the product of two
vectors and the sign of a triple product, both already here. So it enters Tier 1 as re-opening 12. No later tier's
boundary moves.

#### Angles, sines and cosines with proven ranges

A launch is given as a speed and an angle, so Tier 1 needs sin and cos. Angles are plain numbers, in radians.
`degrees()` converts by $\pi/180$ (A1.9). The engine holds $\pi$ as `math.pi`, the binary64 number nearest it, with half
an ulp of range, which holds $\pi$.

The engine sums sin and cos from their Taylor series in Quantity arithmetic:

$$ \sin x = \Sigma_{k=0}^{\infty} (-1)^k x^{2k+1}/(2k+1)!, \quad \cos x = \Sigma_{k=0}^{\infty} (-1)^k x^{2k}/(2k)!. $$
{#eq:series}

Summing stops when the next term is below $10^{-20}$. Lagrange's form of the remainder bounds the part left out after
the term in $x^n$. The bound is $|x|^{n+1}/(n+1)$! times the largest (n+1)-th derivative on the way. For sin and cos
that derivative is at most 1:

$|R_n(x)| \le  |x|^{n+1}/(n+1)$!.  {#eq:remainder}

That bound is the size of the first term left out. The engine widens the range by it. An uncertain angle widens the
result by its own radius. The reason: $|\sin  a - \sin  b| \le  |a - b|$, and likewise for cos (the mean value theorem:
their derivatives are at most 1 in size) (A1.8). For sin over an interval the engine adds no radius. sin rises and falls
between its extrema.

The extrema are $\pi/2 + 2k\pi$, where it is 1, and $-\pi/2 + 2k\pi$, where it is $-1$. Over
$[L, U]$ its range is $[\sin L, \sin U]$ widened to the ends' own enclosures. Wherever an extremum may lie inside, the
range is ±1 exactly (the proof is in the docstring of `angles.sin`). Over $[1.0135, 1.7948]$, which holds $\pi/2$, the
range is $[\sin 1.0135, 1] = [0.848688, 1]$.

Main gave $[0.5955, 1.3768]$, a top beyond what sin can reach (the sine of the interval, a re-opening of Tier 1 under
the rigour sweep's backlog, 2026-10-21). Two hundred random intervals, each sampled at 2001 points, hold their sampled
extremes and take ±1 only where an extremum lies inside (`tests/test_tier1_vectors.py`).

The engine sums the series without first reducing the angle, so rounding grows with the largest term, about
$e^|x|/\sqrt{2\pi |x|}$. At 45° that is a few ulps; at 6 rad, about $10^{-14}$. The test bounds every radius by 16 ulps
of $e^|x|$. The engine refuses angles beyond 8 rad. Checked against 50-digit decimal series at 200 angles, every range
holds the exact value, sin 30° holds ½, and $\sin^2 + \cos^2$ holds 1.

::: figure sines
{{svg:guide.sine_series_terms}} {{svg:guide.sine_radius}} Sines with proven ranges. Left: the size of each term of the
series {{ref:eq:series}} at 0.5, 3 and 8 rad, worked in the engine's arithmetic. The terms run up to the first below
$10^{-20}$. The engine leaves out that term, and its size bounds the rest by {{ref:eq:remainder}}. The terms grow before
they fall, as $|x|^n/n$! does while n is below |x|. Right: the radius the engine gives sin x and cos x from 0 to 8 rad:
the rounding of the largest terms, which grows with $e^|x|$.
:::

`polar(length, angle)` is $(L \cos  \theta, L \sin  \theta)$. `spherical(length, elevation, azimuth)` is
$(L \cos  e \cos  \phi, L \sin  e, L \cos  e \sin  \phi)$: y up, the azimuth turning from x toward z (A1.10).

#### Motion in vectors, axis by axis

Under a constant vector acceleration, $x(t) = x_0 + v_0t + \frac{1}{2}at^2$ and $v(t) = v_0$ + at hold for vectors
because they hold for every component separately. The vector calculator does the same arithmetic as Tier 0's, in the
same order, so each component is bit for bit what Tier 0 gives. When a component reaches a value is Tier 0's question,
answered by Tier 0's closed form on that axis (`times_at`).

`Particle.step(dt)` is forward Euler, componentwise: each axis moves as Tier 0's `Particle1D` would (A1.5), declaring
$\frac{1}{2}\cdot |a_i|\cdot \mathrm{d}t^2$ in its own range (A1.7). A test runs twenty random particles of two and
three axes beside Tier 0 particles, one per axis, and finds every component bit for bit equal.

### The physics

#### The projectile

From the origin at speed v and angle $\theta$ on level ground under $g, v_0 = (v \cos  \theta, v \sin  \theta)$ by
{{ref:eq:launch}}, and Section 2 derives the rest:

- $y(t) = v \sin  \theta \cdot{}t - \frac{1}{2}gt^2$, which is zero again at the time of flight T = 2v sin θ / g
  ({{ref:eq:flight}}).
- The range is R = v cos θ·T = 2v² sin θ cos θ / g = v² sin 2θ / g ({{ref:eq:range}}), largest at θ = 45°. Since
  $\sin  2\theta  = \sin (180\circ  - 2\theta)$, angles $\theta$ and $90\circ  - \theta$ land at one place: Galileo's
  Fourth Day, Proposition VIII.
- The top comes at T/2, at height H = v² sin²θ / (2g) ({{ref:eq:height}}).
- Eliminating $t = x / (v \cos  \theta)$ gives the path, y = x tan θ − g x² / (2v² cos²θ) ({{ref:eq:path}}): a parabola.
  Launched level $(\theta  = 0)$, it is Galileo's semi-parabola, from his Fourth Day, Theorem I, Proposition I.

At 20 m/s and 45° under the Earth's surface pull, $9.82022 \mathrm{m}/\mathrm{s}^2$: $T = 2.880 \mathrm{s}$,
$R = 40.732 \mathrm{m}$, $H = 10.183 \mathrm{m}$ at 1.440 s.

Forward Euler's path is exactly a parabola too. With no horizontal acceleration, $x_n = v_x t_n$ exactly, and Tier 0's
{{ref:eq:0/euler-n}} on the y axis, with $a = -g$, gives

$$ y_n = v_y t_n - \frac{1}{2} g t_n (t_n - \mathrm{d}t). $$ {#eq:euler-y}

Eliminating $t_n = x_n/v_x$,

$$ y = -g x^2 / (2v_x^2) + (v_y/v_x + g \mathrm{d}t / (2v_x)) x. $$ {#eq:euler-path}

That is the same curvature as the true path, $-g/(2v_x^2)$, with the slope at the launch raised by
$g \mathrm{d}t/(2v_x)$. A test fits a parabola through three points of a run and finds every other point on it to within
$10^{-9} \mathrm{m}$. The curvature $-g/(2v_x^2)$ to within $10^{-12}$.

::: figure euler-path
{{svg:tier1.euler_parabola}} Forward Euler's path is a parabola. The ball at 20 m/s and 45°, stepped every 0.25 s by the
engine's Particle (blue dots), beside the calculator's parabola (pink). Euler's points lie on the parabola of
{{ref:eq:euler-path}} (dashed). It has the same curvature, $-g/(2v_x^2) = -0.0245$ per metre. The step raises that slope
at the launch from 1 to 1.0866 by $g \mathrm{d}t/(2v_x)$.
:::

#### Accelerations along no axis

From rest under a constant acceleration, $x - x_0 = \frac{1}{2}at^2$: one fixed direction times a growing number. The
path is a straight line along a, whatever a's direction. Galileo's chords (Two New Sciences, Third Day, Theorem VI,
Proposition VI) are the classic case. Down a chord from the top of a vertical circle of diameter D, at $\theta$ from the
vertical, the acceleration is $g \cos  \theta$. The chord is $D \cos  \theta$ long, since the angle in a semicircle is
right. So $D \cos  \theta  = \frac{1}{2} g \cos  \theta  t^2$, and

$$ t = \sqrt{2D/g} $$ {#eq:chords}

whatever $\theta$ is: 2 s for $D = 19.6 \mathrm{m}$. At any moment t the body on the chord at $\theta$ is
$\frac{1}{2} g \cos  \theta  t^2$ from the top. That is where the chord at $\theta$ meets a circle $\frac{1}{2} g t^2$
across, hanging from the same top. At each moment every body lies on one circle. That circle grows until it is the whole
circle at 2 s ({{ref:fig:chords}}). Here the acceleration along a chord is given.

It follows from Galileo's single
assumption for inclined planes. That assumption says a body reaches the same speed down planes of the same height. The
speed gained over a plane of length L and height h is $\sqrt{2aL} = \sqrt{2gh}$. So $a = g\cdot{}h/L$, which is
$g \cos  \theta$ for a chord. Why a plane gives that value (the plane pushes back) is Tier 2's question.

::: figure chords
{{svg:tier1.chords}} Galileo's chords. From the top of a circle 19.6 m tall, bodies slide down the diameter and down
chords 30° and 60° from the vertical. Each has the acceleration $g \cos  \theta$ along its chord. The calculator places
each one every 0.5 s.

At each moment the three lie on one circle through the top, $\frac{1}{2} g t^2$ across (dashed):
1.225 m at 0.5 s, 4.9 m at 1 s. At 2 s all three reach the circle itself, as {{ref:eq:chords}} says. The engine finds
each body within $4.7 \times  10^{-14} \mathrm{m}$ of its moment's circle.
:::

With a velocity not along a, each axis is still Tier 0's motion. The path is still a parabola, but its axis lies along
a. A ball at (10, 14.7) m/s with $a = (-5, -9.8) m/\mathrm{s}^2$ tops out at 1.5 s, is farthest along, 10 m, at 2 s, and
comes back down 7.5 m out at 3 s. The independence of the axes holds along any pair of perpendicular directions. Reading
the motion along a and across it takes a projection, which is a dot product. The dot product belongs to Tier 3 (A1.6).

#### Relative motion

The velocity of b seen from a is

v_{ba} $= v_b - v_a$,  {#eq:relative}

the Galilean addition of velocities, {{ref:eq:galilean-rates}} with $u = v_a$, with no limit on its size (A1.13; Tier
13b replaces it). A boat heading straight across a river at 4 m/s, in a 3 m/s current, moves over the ground at (3, 4)
m/s, or 5 m/s. It crosses 100 m in 25 s, landing 75 m downstream. Seen from a float drifting with the current it moves
straight across at 4 m/s. Rain falling at 8 m/s, seen from a car doing 6 m/s, comes at (−6, −8) m/s, or 10 m/s.

Read the other way, a velocity given through a moving medium adds to the medium's. A boat heading upstream at (−3, 4)
m/s through the same current moves at (0, 4) m/s over the ground and lands straight across. The thrower sends a ball
straight up at 9.8 m/s from a cart doing 2 m/s. Over the ground the ball moves at (2, 9.8) m/s, and it lands back in the
cart. This is Galileo's stone falling from a moving ship's mast. A plane climbing at (0, 3, 40) m/s through air drifting
at 9 m/s moves at (9, 3, 40) m/s, 41.110 m/s. Seen from the medium, each moves at its velocity through it.

::: figure triangles
{{svg:tier1.velocity_triangles}} Velocities through a moving medium, each sum worked by the engine's vector arithmetic,
{{ref:eq:relative}} read either way. Left: a boat heading straight across at (0, 4) m/s in a current of (3, 0) m/s moves
over the ground at (3, 4) m/s, 5 m/s. Middle: heading upstream at (−3, 4) m/s it moves at (0, 4) m/s and lands straight
across. Right: rain falling at (0, −8) m/s, seen from a car doing (6, 0) m/s, comes at (−6, −8) m/s, 10 m/s, from ahead.
:::

The monkey and the hunter (MIT 8.01, Lecture 4, shown in the lecture hall) is relative motion under a shared
acceleration. The hunter aims the dart straight at the monkey, which lets go of the branch at the shot. Both fall alike.
So the monkey sees the dart move straight along the line of aim at its launch velocity, toward where the monkey was. The
dart reaches the monkey's x at $t = D / v_x$. In that time the line of aim has risen to the monkey's starting height, so
in the monkey's frame the dart arrives at the monkey.

It hits, at any speed fast enough to arrive before the monkey reaches the ground. From 20 m along and 10 m up, a dart at
(20, 10) m/s arrives after 1 s, when both have fallen 4.9 m, at 5.1 m up.

#### What kinematics leaves unexplained

Every acceleration at Tier 1 is given. The ball falls at $9.8 \mathrm{m}/\mathrm{s}^2$ because the scene gives it that
acceleration. The scene schedules a probe's sideways $2 \mathrm{m}/\mathrm{s}^2$, and no force causes it. Nothing in a
body could make two bodies given one acceleration move differently.

Nothing says why a push moves a light thing more
than a heavy one. That is the trigger to leave. There is no ground either. $y = 0$ is a level that stops no body. A
watch notices a ball that lands, and the ball goes on falling, because collisions belong to Tier 7 (A0.31).

### The simulation

Scenes of one, two or three axes (`simulation/scene.py`). A scene states its number of axes, chosen while it holds no
body (A1.14). On a line it is Tier 0's scene unchanged: its values are quantities, its bodies `Particle1D`s. Every Tier
0 test runs against it as before.

In two or three axes its values are vectors of exactly that many axes and its bodies
Tier 1's `Particle`s. The engine refuses a vector of the wrong number of axes. It also refuses a quantity where a vector
belongs, or a vector of the wrong dimension, before anything changes.

Watches name an axis (A1.15). "When does the ball reach $y = 0$", "when is $v_y$ zero", "when are the dart and the
monkey level along x": each asks about one axis. The engine works out both the simulation's crossing and the
calculator's moments on that axis. The calculator uses Tier 0's closed form on its components.

No new numerical method
enters. A watch notices the event at a step's end. A copy that runs ahead proves its window. Its verdict given, all as
at Tier 0.

Every step checks every axis (A1.16): a body's position and velocity must agree with the calculator's on every axis, or
the step raises `ValidationError`. A test that removes Euler's declared error from Tier 1's `Particle.step` is caught on
the first step. An event's window holds every axis (A1.17). Each axis's state window is the hull of its recorded ranges
over the event's time window. The engine widens the position's range by that axis's own bulge between boundaries,
$|a_i|\cdot \mathrm{d}t^2/8$.

The readings (`simulation/readings.py`) give a vector component by component, each with its own range. Its length
(A1.18): `{"unit", "axes", "components", "magnitude"}`. A snapshot carries the scene's number of axes.

It also carries
each body's telemetry, every quantity the tiers so far compute about it (A1.12): position, velocity, acceleration and
speed. `relative()` reads one body's motion seen from another. The engine's Galilean subtraction (A1.13) works it out.
The simulation only reads it out (A1.19).

A run writes out as CSV with a column per axis: `x_m`, `y_m`, `v_x_m_per_s`, `calculator_y_m`, each beside its radius.
The calculator's cells are blank at a moment where the body has no closed form. The snapshot lists every assumption
held, with its layer and the tier that first makes it.

The vector views (`viz/vector_bar.py`, `viz/component_graphs.py`, `viz/vector_arrows.py`) draw what the simulation read
out. A scene of two or three axes offers a button for each vector. The buttons give the place r from the origin.

They also give the displacement from a chosen start (`readings.displacement`, $\Delta{}r = r - r_{\mathrm{start}}$ by
the engine's vector subtraction, so the ranges add). It is the same from any origin. They also give the velocity, the
acceleration, and, where a body has a mass, each force by name and the net force. Components draws each arrow resolved
along the axes from its tail.

Dotted lines run to the arrow's tip. The x-t, y-t view puts $x(t)$ and y(t)
(`readings.track`) beside the path. That view hides the time the path took. A scene of one axis has no vectors: it shows
its track and x-t alone. A preset asks for views through `Preset.shows`. The settings are the sandbox's, kept across
scenes.

The presets (`simulation/presets/tier1.py`), each built by the Scene's public calls alone, each with an explainer whose
code builds the very same scene:

1. [Ball launched at 45 degrees](preset:LAUNCH_45): the spec's first scenario
2. [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED): the spec's second
3. [Angles that land together](preset:COMPLEMENTARY_ANGLES)
4. [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE)
5. [Galileo's semi-parabola](preset:SEMI_PARABOLA)
6. [The monkey and the hunter](preset:MONKEY_AND_HUNTER)
7. [Thrown from a cliff](preset:CLIFF_LAUNCH)
8. [A kick turned to the side](preset:KICK_TO_THE_SIDE): a solid scene, three axes
9. [Crossing a river](preset:RIVER_CROSSING)
10. [Rain seen from a moving car](preset:RAIN_AND_CAR)
11. [A sideways burn](preset:SIDEWAYS_BURN)
12. [Galileo's chords](preset:GALILEOS_CHORDS)
13. [Acceleration at a slant](preset:SLANTED_ACCELERATION)
14. [Thrown at a wall](preset:THROWN_AT_A_WALL)
15. [Ships passing](preset:PASSING_SHIPS)
16. [Crossing straight over](preset:CROSSING_STRAIGHT_OVER)
17. [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART)
18. [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND): a solid scene, three axes
19. [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN): Galileo's ship, a steady train
20. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN): velocities add, to zero
21. [One ball, two trains](preset:ONE_BALL_TWO_TRAINS): a speeding train, the edge of the principle of relativity
22. [A projectile, vector and components](preset:PROJECTILE_IN_COMPONENTS): v, a and $\Delta{}r$ as arrows. Their
    components lie along the axes. The path has $x(t), y(t)$ beside it.
23. [Uniform circular motion](preset:UNIFORM_CIRCLE): $v^2/r$ from the general split
24. [A wheel spun up](preset:WHEEL_SPUN_UP): a constant tangential part and a normal part growing as $t^2$
25. [A car speeding up through a bend](preset:CAR_THROUGH_A_BEND)
26. [The projectile decomposed](preset:PROJECTILE_DECOMPOSED): $g \sin  \theta$ along, $g \cos  \theta$ across,
    $\rho  = v_x^2/g$ at the apex
27. [A point on a rolling wheel](preset:CYCLOID_CUSP): the cycloid's cusp, where the engine refuses T
28. [The Moon's centripetal acceleration](preset:MOON_CENTRIPETAL): the sidereal month and a stated distance
29. [Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA): $v^2/r = g$ for the speed of a fall through half the radius
30. [An S-bend](preset:S_BEND): the curvature changes sign

Between them they use every kind of watch: positions on all three axes, velocities on two, and a meeting along an axis.
They have several bodies, scheduled changes of a vector acceleration, a stop at a time, step sizes compared, and both
two and three axes. Some bodies move with constant velocity in two axes and in three. One starts from rest with an
acceleration along no axis; another has an acceleration along no axis that lies across its velocity. Pairs of bodies
have velocities to subtract in two axes and in three. The test computes this coverage from the loaded scenes themselves;
their names play no part (`tests/test_tier1_presets.py`).

#### Every scenario, and the preset that shows it

The spec's Tier 1 scope is three things: position, velocity and acceleration as directed quantities. Projectile motion
and the independence of the axes. And relative velocity by addition. Every scenario of that scope that a given, constant
(or scheduled) acceleration can model has a preset:

| Scope | Scenario | Presets |
|---|---|---|
| Projectile motion | Launch on level ground: range, top, time of flight | [Ball launched at 45 degrees](preset:LAUNCH_45) |
| Projectile motion | Range against angle; complementary angles land together | [Angles that land together](preset:COMPLEMENTARY_ANGLES) |
| Projectile motion | Launch from a height | [Thrown from a cliff](preset:CLIFF_LAUNCH) |
| Projectile motion | Launch level: the semi-parabola | [Galileo's semi-parabola](preset:SEMI_PARABOLA), [Galileo's folio 116v: balls off the table, sliding and rolling](preset:GALILEOS_FOLIO_116V_FLIGHTS), [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) |
| Projectile motion | Hitting a wall or a target at a given x: when along, then where up | [Thrown at a wall](preset:THROWN_AT_A_WALL), [The monkey and the hunter](preset:MONKEY_AND_HUNTER) |
| Independence of the axes | One upward speed, different speeds along: one landing time | [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) |
| Independence of the axes | Rolled off and dropped: level at every step | [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) |
| Independence of the axes | Along any direction: an acceleration along no axis | [Acceleration at a slant](preset:SLANTED_ACCELERATION) |
| Directed acceleration | From rest along a slant: a straight line; equal times down chords | [Galileo's chords](preset:GALILEOS_CHORDS) |
| Directed acceleration | An acceleration along no axis, across the velocity: a tilted parabola that comes back | [Acceleration at a slant](preset:SLANTED_ACCELERATION) |
| Directed position | The place, the displacement from a start and the velocity as arrows; their components against time | [A projectile, vector and components](preset:PROJECTILE_IN_COMPONENTS) |
| Directed acceleration | A change of acceleration mid-flight | [A sideways burn](preset:SIDEWAYS_BURN) |
| Directed velocity | Constant velocity in two axes and in three | [Crossing a river](preset:RIVER_CROSSING), [Rain seen from a moving car](preset:RAIN_AND_CAR), [Ships passing](preset:PASSING_SHIPS), [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Directed position | Three axes: a turned launch, a climb | [A kick turned to the side](preset:KICK_TO_THE_SIDE), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Relative velocity | By subtraction, in two axes | [Crossing a river](preset:RIVER_CROSSING), [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Rain seen from a moving car](preset:RAIN_AND_CAR), [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART), [Ships passing](preset:PASSING_SHIPS) |
| Relative velocity | By subtraction, in three axes | [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Relative velocity | By addition: a velocity given through a moving medium | [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Relative velocity | An alternate universe: A1.13 bent to a limiting speed, a preview of Tier 13a | [Speeds that do not add: a limiting speed](preset:SPEEDS_THAT_DO_NOT_ADD) |
| Projectile | An alternate universe: A1.5 bent to a coupling k, a_x = -k v_y | [A world where the axes talk](preset:A_WORLD_WHERE_THE_AXES_TALK) |
| Projectile | Breakdown: the uniform field's turning over a long range, the error carried | [A long shot: the field's turning](preset:LONG_SHOT) |
| Projectile | The top of a vertical throw: the velocity's direction refused where its length is zero | [A ball thrown straight up, at its apex](preset:VERTICAL_THROW_APEX) |
| Projectile | Breakdown: a drag growing with the speed, a first-order preview whose error is carried | [An air preview: a drag that grows with the speed](preset:AIR_PREVIEW) |
| Projectile | Historical apparatus: Galileo's shots from a tower, the same fall for every shot (Dialogo, Second Day, p. 148) | [Galileo's gun on the tower](preset:GALILEOS_CANNON_ON_THE_TOWER) |
| The metric and taxicab space | Historical apparatus: the diagonal of a square of side 30 on YBC 7289, read in three metrics | [The diagonal of a square of side 30](preset:YBC_7289_DIAGONAL) |
| The metric and taxicab space | Sweep and breakdown: one speed read under three norms at seven headings | [Ten metres a second at seven headings](preset:NORMS_AROUND_THE_CIRCLE) |
| The metric and the norm | A coupled effect: the taxicab norm of a velocity (A1.26) against the Euclid distance (A1.3), two bodies closing | [Two norms at once](preset:TWO_NORMS_AT_ONCE) |
| Curvilinear motion | An alternate universe: A1.3 and A1.26 bent to the taxicab metric, a circle a diamond with kicks at its corners | [A circle in a taxicab world](preset:TAXICAB_CIRCLE) |
| Uniform circular motion | Sweeps of a = v^2 / r: one speed, one radius, one period; then a fall through half the radius to the circle's speed | [Huygens: the fall through half the radius](preset:HUYGENS_THEOREMS_ON_CIRCLES) |
| Curvilinear motion | Breakdown: a wheel spun up, its acceleration off the centre line, the tangential part beside the normal | [A wheel spun up: the pull is not toward the centre](preset:ACCELERATION_OFF_CENTRE) |
| Curvature and evolutes | The radius of curvature of a cycloid: zero at the cusp, 4 R at the top; its centres trace the evolute | [The cycloid's radius of curvature](preset:CYCLOID_EVOLUTE) |
| Handedness | Four valves turning both ways: the sign of omega and of r x v, a quarter turn at 2 rad/s | [Valves on wheels turning both ways](preset:HANDEDNESS_SWEEP) |
| Relative velocity | A shared acceleration, seen from a falling body | [The monkey and the hunter](preset:MONKEY_AND_HUNTER) |
| Relative velocity | A stone let go from a moving ship: its velocity kept, its range from the mast 0 m | [A stone from the masthead of a moving ship](preset:STONE_FROM_THE_MAST) |
| Relative velocity | Motion shared with a moving body: straight up and down from it | [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) |
| Relative velocity | The principle of relativity: one throw on a steady train and on the ground | [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN) |
| Relative velocity | Velocities that add to zero: a shot straight up for the ground | [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) |
| Handedness | A wheel's turning down its axle: r × v, and $\omega  = r \times  v / r^2$ along +z | [The right-hand rule on a wheel](preset:RIGHT_HAND_WHEEL), [The same wheel in a left-handed world](preset:LEFT_HANDED_WORLD) |
| Handedness | A helix and its mirror image: the sign of the triple product of its triad | [A helix and its mirror image](preset:MIRROR_HELIX) |
| Handedness | The cross product in a plane: a scalar, and a vector out of the plane | [The cross product in a plane](preset:FLAT_CROSS_PRODUCT) |
| Relative velocity | An accelerating frame: a toss that lands behind | [One ball, two trains](preset:ONE_BALL_TWO_TRAINS) |
| Relative position | Level along an axis is not meeting; the closest approach when the relative velocity lies along an axis | [Ships passing](preset:PASSING_SHIPS) |
| Curvilinear motion | A steady circle: $v^2/r$ from the general split | [Uniform circular motion](preset:UNIFORM_CIRCLE), [The Moon's centripetal acceleration](preset:MOON_CENTRIPETAL), [The Moon's centripetal acceleration, as Newton had it](preset:MOON_CENTRIPETAL_AS_NEWTON), [Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA) |
| Curvilinear motion | A changing speed on a curve: both parts | [A wheel spun up](preset:WHEEL_SPUN_UP), [A car speeding up through a bend](preset:CAR_THROUGH_A_BEND) |
| Curvilinear motion | One constant acceleration split along a curve; $\rho$ at the apex | [The projectile decomposed](preset:PROJECTILE_DECOMPOSED) |
| Curvilinear motion | A stop on a curve: the cusp, $\rho  \to  0$ | [A point on a rolling wheel](preset:CYCLOID_CUSP) |
| Curvilinear motion | Curvature changing sign | [An S-bend](preset:S_BEND) |
| Curvilinear motion | A kicked polygon: the passage from kicks to a force | [Newton's polygon: kicks at equal intervals](preset:NEWTONS_POLYGON) |
| The method | A smaller step: Euler's error and the window shrink | [Ball launched at 45 degrees](preset:LAUNCH_45) (its Compare) |

What no preset can show yet, and why, is under *Deliberately left out*.

#### The sandbox and the lessons

The sandbox (`python3 -m viz`) draws each scene by the view its axes call for. The sandbox swaps in that view whenever
it shows a scene. File > New scene starts a line, a plane or a solid scene, and an empty scene can change its number of
axes.

- The plane draws x along and y up at one scale on both, so a circle stays a circle. Each body has its recorded path,
  its velocity arrow and, zoomed in far enough, a box for its x and y ranges. The sandbox dashes the calculator's path
  and draws its position as a dotted ring. A watch on x is an upright dashed line, a watch on y a level one. The sandbox
  draws the ground, $y = 0$, as a solid line. A body falling past it appears below it.
- The solid view projects three axes orthographically over a grid on the ground. Each path gets its shadow, and a line
  drops from each body to the ground. Dragging turns it. Buttons face the scene from the front, from above or from the
  side. Three small side views show all three at once.
- The panels. The Inspector types each component on its own. It also types a velocity as a speed and its direction in
  degrees. In a plane that direction is one angle. In space it is an elevation and an azimuth, through the engine's
  `polar` and `spherical` (`simulation.inputs`).

Watches ask along an axis. The graphs plot the component chosen.
  Readings show every vector component by component with its range and its length. A Relative motion tab shows one body
  seen from another.

- Paths (re-opening 9). The sandbox draws a prescribed path over the plane as its trace, with its body named by its
  speed. Six switches in the Show menu turn on one by one. They show the unit tangent T, the unit normal N, the
  tangential part (dv/dt) T and the normal part $(v^2/\rho) N$.

The sandbox labels each with its size. The osculating
  circle with its radius ρ (`viz/path_overlay.py`). Where the engine refuses the split, at a stop, the label gives the
  refusal. It draws no frame.

As at Tier 0, the sandbox never imports the engine: every number it draws comes from `simulation.readings`. Every edit
is one of the Scene's public calls (`tests/test_architecture.py`, `tests/test_viz_plane.py`).

The lessons (`python3 -m viz.lessons --lesson 1`) set these notes beside a live scene, each preset named above a link
that loads it in its own view.

### Assumptions

Every assumption is stated in code, beside the code that enforces it and the test that checks it. The enforcing code
cites the assumption back by its id. Tests fail if an entry names missing code or a missing test. They also fail if code
does not cite its entry, or if an entry is missing here. The registries in `physics/assumptions/tier1.py` and
`simulation/assumptions.py` (`TIER1_ASSUMPTIONS`) are authoritative. Tier 0's assumptions all still hold (`tier0.md`).

A1.1–A1.3 are the spec's Foundational Assumptions Registry entries that first hold at Tier 1. A1.3's
$\mathrm{dot}(v, v) \ge  0$ is stated through the length, since there is no dot product yet (A1.6).

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A1.1 | Space is a vector space | Positions, velocities and accelerations are vectors: two of a kind add, any one scales by a number or a quantity, and the result is again a vector of a kind. | `mathematics.vector.Vector.__add__`, `mathematics.vector.Vector.__mul__`, `mathematics.vector.Vector._match` |
| A1.2 | The number of axes is stated | Every vector states its number of axes, two or three, the choice of the scenario; vectors with different numbers never combine, and a particle's position, velocity and acceleration share one number. | `mathematics.vector.Vector._match`, `mathematics.vector.Vector.axes`, `physics.kinematics.vector_particle.Particle.__init__` |
| A1.3 | Lengths are Euclidean | A vector's length is the square root of the sum of its squared components (Pythagoras): flat space, and nonnegative, so where rounding lets a sum of squares reach below zero its range starts at exactly zero. | `mathematics.vector.Vector.magnitude`, `mathematics.metric.Metric.length`, `mathematics.metric.largest` |
| A1.4 | One dimension per vector | A vector's components are quantities of one dimension: a position's are all lengths. | `mathematics.vector.Vector.__init__` |
| A1.5 | The axes are independent | Each component of a particle's position moves under its own components of velocity and acceleration and nothing else. On that axis it moves exactly as a Tier 0 particle would. This is Galileo's point: the horizontal and vertical motions of a projectile do not interfere. | `physics.kinematics.vector_particle.Particle.step`, `physics.kinematics.vector_closed_form` |
| A1.6 | Products of vectors only when needed | A vector has no normalize and no angle between two vectors: each waits for the tier that needs it. Two vectors multiply by the dot product, which entered at Tier 3, whose work needs it, and two flat vectors by the cross product, which entered at Tier 6, whose torque needs it, and two vectors in space by the cross product in space, a vector, which entered at Tier 11a, whose Lorentz force needs it (each a logged re-opening of Tier 1). | `mathematics.vector.Vector`, `mathematics.vector.Vector.__mul__`, `mathematics.vector.Vector.dot`, `mathematics.vector.Vector.cross` |
| A1.7 | Euler's error, axis by axis | Forward Euler declares its truncation on each axis separately, 0.5*|a_i|*dt**2 a step in that component's range; the velocity's components carry rounding alone. | `physics.kinematics.vector_particle.Particle.step` |
| A1.8 | Sines and cosines with proven ranges | sin and cos are summed from their series in Quantity arithmetic; the first term left out bounds the rest, and an uncertain angle widens the result by its own range. pi is math.pi within half an ulp. | `mathematics.angles`, `mathematics.angles.sin`, `mathematics.angles.cos` |
| A1.9 | Angles are plain numbers, in radians | An angle is dimensionless and in radians; degrees convert by pi/180; angles beyond 8 rad are refused. | `mathematics.angles.degrees`, `mathematics.angles.reduced`, `mathematics.angles` |
| A1.10 | y is up | x runs along the level ground and y up; in three axes z runs across, and an azimuth turns from x toward z. | `mathematics.angles.spherical` |
| A1.11 | Vectors never change and are never compared with == | A vector, once made, never changes; two agree when every axis's ranges overlap. | `mathematics.vector.Vector.__setattr__`, `mathematics.vector.Vector.__eq__`, `mathematics.vector.agrees` |
| A1.12 | Telemetry only grows | Each quantity a body reports is registered once, by the tier that computes it, and never replaced or removed; a body reports every quantity registered for its kind. | `physics.kinematics.telemetry.TelemetryRegistry.register`, `physics.kinematics.vector_particle.Particle.telemetry` |
| A1.13 | Velocities add | The velocity of one body seen from another is the difference of their velocities, with no limit on its size: Galilean relative motion. | `physics.kinematics.vector_closed_form.relative_velocity`, `physics.kinematics.galilean.galilean_model_error` |
| A1.14 | A scene states its number of axes | A scene has one axis, two or three, chosen while it holds no body. On a line its values are quantities and its bodies Tier 0's Particle1D; in two or three axes its values are vectors of exactly that many axes and its bodies Tier 1's Particle. | `simulation.scene.Scene._checked_axes`, `simulation.scene.Scene.set_axes`, `simulation.scene.Scene._checked`, `simulation.scene.Scene.add_object` |
| A1.15 | A watch names its axis | In two or three axes a watch asks about one named axis. It asks when a component of position or velocity reaches a value, or when two bodies line up along it. The simulation's crossing and the calculator's moments are both found on that axis, the calculator's by Tier 0's closed form on its components; on a line no axis is named. | `simulation.scene.Scene._watched_axis`, `simulation.scene.Scene._difference`, `simulation.scene.Scene._roots_from_phases` |
| A1.16 | Every step checks every axis | After every step each body's position and velocity agree with the calculator's on every axis. Otherwise the step fails. An axis that drifts out of its range is never hidden by the others. | `simulation.scene.Scene._validate` |
| A1.17 | An event's window holds every axis | The state window of an event holds each axis of position and velocity over the event's proven time window. It is each axis's hull of its recorded ranges. The engine widens the position's range by that axis's own bulge between boundaries, |a_i|*dt**2/8. | `simulation.scene.Scene._state_windows` |
| A1.18 | A vector reads axis by axis | Whatever leaves the simulation gives a vector component by component, each with its own range, and its length besides; a run records and writes out a column per axis. | `simulation.readings.figure`, `simulation.readings.history_csv`, `simulation.scene.Trace` |
| A1.19 | Relative motion is read from the engine | One body's motion seen from another is the engine's Galilean subtraction of their velocities and positions (A1.13), read by the simulation, and worked out by the engine alone; a line scene, Tier 0's, has none. | `simulation.readings.relative` |
| A1.20 | A path is prescribed in closed form | $r(t), v = \mathrm{d}r/\mathrm{d}t$ and $a = \mathrm{d}v/\mathrm{d}t$ are closed forms, each derivative worked by hand, each value with a proven range; nothing causes the motion. | `physics.kinematics.curvilinear.Path.state` |
| A1.21 | The tangent needs a moving body | $T = (1/v) v$ exists where the speed's range lies wholly above zero; at a stop, T, N and $\rho$ are refused. | `physics.kinematics.curvilinear.intrinsic` |
| A1.22 | The normal needs a turning path | $N, \rho$ and the centre of curvature exist where the normal part lies wholly above zero; else N has no direction and $\rho$ is unbounded (infinite at an inflection), and the curvature is reported alone. | `physics.kinematics.curvilinear.intrinsic` |
| A1.23 | The polar split is taken in a plane, away from the pole | $a_r$ and $a_\theta$ about a pole in two axes, the distance from the pole wholly above zero. | `physics.kinematics.curvilinear.polar_split`, `physics.kinematics.curvilinear._meet` |
| A1.24 | Finite differences declare their truncation | Central differences widened by $M_3h^2/6$ and $M_4h^2/12$ on each axis; rounding counted by the quantities. | `physics.kinematics.curvilinear.sampled_velocity`, `physics.kinematics.curvilinear.sampled_acceleration` |
| A1.25 | A prescribed path is read at the scene's clock | The engine's closed form at the scene's time, no integrator and no declared error; the readings split its acceleration. | `simulation.prescribed.PrescribedMixin.add_path`, `rows` (simulation) |
| A1.26 | A vector's length is Euclid's norm | Every length the scene reads of a vector, a speed, a force's size, the kinetic energy $\frac{1}{2} m \vert{}v\vert^2$, is Euclid's, $\sqrt{v \cdot  v}$: the norm that comes from the dot product, and the one a rotation leaves unchanged. Distances between places are A1.3's metric, a rule of its own. A bend may change the norm to manhattan or chebyshev (the max norm), at any moment (A0.43). | `simulation.scene.Scene.set_norm`, `simulation.bends._norm_admits`, `simulation.readings.figure`, `tier3_energy.energy.kinetic` |
| A1.27 | Coordinate frames are right-handed | The frames the scene reads are right-handed: $x \times  y = z$, the cross product a × b the vector at right angles to both, turning a toward b by the right hand, its sign fixed by `mathematics.handedness.product`. A bend makes the frames left-handed at the start (A0.43): every cross product the scene reads through `Scene.cross` changes sign, $\omega  = r \times  v / r^2$ and the orbit's h with it, while a product of two cross products, the eccentricity e, and every length and angle stay. A scene holding charges, magnetic sources, fields that move or rigid bodies refuses the bend, and a bent scene refuses each of them when it is added, since the engine's Lorentz force, B, torques and contacts take the right-handed product. | `simulation.scene.Scene._hand_refuses`, `mathematics.handedness.product`, `mathematics.handedness.handedness`, `mathematics.handedness.reflect`, `simulation.scene.Scene.cross`, `simulation.scene.Scene.handedness`, `simulation.handedness.turning`, `simulation.handedness.triad`, `simulation.orbit_readings.kepler_state`, `simulation.bends._hand_admits` |
| A1.28 | A direction needs a vector surely away from zero | The unit vector of a vector is the vector divided by its length, taken only where every range keeps the vector away from zero; where the box of the vector's ranges holds the zero vector it is refused as indeterminate, and each Euclidean component lies within minus one and one. | `mathematics.metric._euclidean_direction`, `mathematics.metric.Metric.direction` |
| A1.29 | A matrix is a rectangle of quantities of one dimension | A matrix's rows have one length, its entries are quantities of one dimension, and it acts on a vector of its number of columns: M v is the columns scaled by the components and summed. Sums and differences need one shape and one dimension. | `mathematics.matrix.Matrix.__init__`, `mathematics.matrix.Matrix.apply`, `mathematics.matrix.Matrix._zip`, `mathematics.matrix.Matrix.__mul__`, `mathematics.matrix.Matrix.compose`, `mathematics.matrix.Matrix.transpose` |
| A1.31 | A symmetric matrix is factored only where its pivots are surely positive | A shift $A - \sigma{}I$ is factored by Cholesky's method only when every pivot's range lies wholly above zero and each pair of entries agrees on a common range; the least eigenvalue is then bounded below by $\sigma$'s upper end. | `mathematics.matrix.Matrix.cholesky_shifted`, `mathematics.matrix.Matrix.least_eigenvalue_bound`, `mathematics.matrix.Matrix.ldl_shifted`, `mathematics.matrix._agreed` |
| A1.32 | A polygon of kicks stands for a circle to its model error | A body kicked toward the centre at n equal intervals moves on a polygon of vertices on the circle; the angle turned between kicks, $\omega \Delta{}t = 2\pi /n$, is the criterion, and the gap $R(1 - \cos (\omega \Delta{}t/2))$ lies within $R(\omega \Delta{}t)^2/8$. | `physics.kinematics.polygon.polygon_gap`, `physics.kinematics.polygon.polygon_model_error`, `physics.kinematics.polygon.polygon_path` |
| A1.30 | A determinant is taken of a square matrix | The determinant of a square matrix, by the expansion along its first row, the Leibniz sum of signed products; each product and sum has its range by the corner rule and outward sums (A0.8). | `mathematics.matrix.Matrix.determinant`, `mathematics.matrix.Matrix.determinant_hull` |

### Measured and logged

Runs of the presets and their variations (a test or an explainer checks each figure too). Re-run on 2026-10-16, after
the vector-notation changes (P9 to P11) and the Moon's figures (P1). Each figure below reproduces within its window. The
watch's noticed time and the calculator's value are as the run prints them.

The fifteen presets are: `LAUNCH_45`,
COMPLEMENTARY_ANGLES, SAME_UPWARD_SPEED, MONKEY_AND_HUNTER, CLIFF_LAUNCH. KICK_TO_THE_SIDE, RIVER_CROSSING,
SIDEWAYS_BURN, GALILEOS_CHORDS, SLANTED_ACCELERATION. THROWN_AT_A_WALL, PASSING_SHIPS, CROSSING_STRAIGHT_OVER,
BALL_FROM_A_MOVING_CART, CLIMB_IN_A_CROSSWIND.

| Run | Noticed at | Proven window | Calculator |
|---|---|---|---|
| 20 m/s at $45\circ, \mathrm{d}t = 1 \mathrm{ms}$: top / landing | 1.444 s / 2.888 s | 1.443 to 1.444 s (x 20.4071 to 20.4212 m, y 10.2041 to 10.2182 m) / 2.886 to 2.889 s (x 40.8142 to 40.8566 m) | 1.443075 s at (20.408, 10.204) m / 2.886150 s at 40.816 m |
| Same, $\mathrm{d}t = 10 \mathrm{ms}$: landing | 2.9 s | 2.880 to 2.910 s | 2.886150 s |
| 20 m/s at $15\circ, 30\circ, 60\circ, 75\circ, \mathrm{d}t = 0.5 \mathrm{ms}$: landings | 1.057, 2.0415, 3.5355, 3.9435 s | x 20.4004 to 20.4293, 35.3425 to 35.3685, 35.345 to 35.36, 20.4079 to 20.4156 m | 20.408, 35.348, 35.348, 20.408 m |
| Up at 14.7 m/s, along at 5 and 25 m/s | 3.001 s, both | 2.999 to 3.003 s; heights bit for bit equal at every step | 3 s at 15 m and 75 m |
| Monkey and hunter, $\mathrm{d}t = 0.1 \mathrm{ms}$ | 1.0001 s | 0.9999 to 1.0001 s (dart y 5.09998 to 5.10100 m, monkey 5.09902 to 5.10196 m) | 1 s at (20, 5.1) m |
| Cliff, 15 m/s at 30° from 30 m: top / landing | 0.766 s / 3.356 s | 0.765 to 0.766 s / 3.355 to 3.357 s (x 43.5827 to 43.6087 m) | 0.765306 s at 32.870 m / 3.355314 s at 43.587 m |
| Kick turned 30° (three axes) | 2.888 s | 2.886 to 2.889 s (x 35.3461 to 35.3829 m, z 20.4071 to 20.4283 m) | 2.886150 s at (35.348, 0, 20.408) m |
| River crossing, $\mathrm{d}t = 10 \mathrm{ms}$ | 25 s | 24.99 to 25.01 s (x 74.97 to 75.03 m) | 25 s at (75, 100) m; from the float (0, 4) m/s |
| Sideways burn, $\mathrm{d}t = 1 \mathrm{ms}$ | 4.501 s | 4.499 to 4.501 s (x 44.99 to 45.01 m, y 6.2400 to 6.2550 m) | 4.5 s at (45, 6.25) m; (120, 75) m at 12 s |
| Galileo's chords, $\mathrm{d}t = 1 \mathrm{ms}$: the ends of the diameter and the 30° and 60° chords | 2.001 s, all three | 1.999 to 2.002 s, each (30°: x 8.4701 to 8.5040 m, y 4.8706 to 4.9294 m; 60°: y 14.6902 to 14.7098 m) | 2 s at (0, 0), (8.487, 4.9) and (8.487, 14.7) m |
| Acceleration at a slant, $(-5, -9.8) m/\mathrm{s}^2$: top / farthest along / landing | 1.5 s / 2 s / 3.001 s | 1.499 to 1.501 s / 1.999 to 2.001 s (x 9.999997 to 10.010003 m) / 2.999 to 3.003 s (x 7.4850 to 7.5200 m) | 1.5 s at (9.375, 11.025) m / 2 s at (10, 9.8) m / 3 s at 7.5 m |
| Thrown at a wall 10 m away: top / wall | 1.5 s / 2 s | 1.499 to 1.501 s / 1.999 to 2.001 s (y 9.7951 to $9.8245 \mathrm{m}, v_y -4.9098$ to −4.8902 m/s) | 1.5 s at (7.5, 11.025) m / 2 s at (10, 9.8) m, moving at (5, −4.9) m/s |
| Ships passing, $\mathrm{d}t = 10 \mathrm{ms}$: level along x | 10 s | 9.99 to 10.01 s (x 59.94 to 60.06 m, both) | 10 s at $x = 60 \mathrm{m}, 30 \mathrm{m}$ apart |
| Crossing straight over, $\mathrm{d}t = 10 \mathrm{ms}$ | 25 s | 24.99 to 25.01 s (y 99.96 to 100.04 m; x exactly 0) | 25 s at (0, 100) m; from the float (−3, 4) m/s |
| Thrown up from a moving cart, $\mathrm{d}t = 0.5 \mathrm{ms}$: top / landing | 1.0005 s / 2.001 s | 0.9995 to 1.0005 s / 1.9995 to 2.0015 s (x 3.999 to 4.003 m) | 1 s at (2, 4.9) m / 2 s at (4, 0) m, the cart at 4 m |
| Climbing in a crosswind (three axes), $\mathrm{d}t = 0.1 \mathrm{s}$: $z = 2000 \mathrm{m} / y = 300 \mathrm{m}$ | 50 s / 100 s | 49.9 to 50.1 s / 99.9 to 100.1 s (x 899.1 to 900.9 m, z 3996 to 4004 m) | 50 s / 100 s at (900, 300, 4000) m; from the balloon (0, 3, 40) m/s |

Euler's declared error is the true error under a constant acceleration, on every axis. The ball at 45° is 5.8485 ±
0.0025 m up at 0.5 s. The calculator gives 5.8461 m, 0.00245 m apart. Axes with no acceleration carry rounding alone,
about $10^{-13} \mathrm{m}$.

Cost on this machine: a step of a two-axis particle about 26 µs and of a three-axis one about 36 µs (a `Particle1D`
step, 10 µs). A calculator evaluation about 27 µs and 38 µs. The heaviest preset, five balls at five angles (7887 steps
of 0.5 ms), runs to its stop in about 2.9 s of CPU.

### Deliberately left out

Every scenario in Tier 1's scope has a preset (the table under *The simulation*). Three that are near it still cannot be
presets. Each has a stated reason. One is a ball stopped by a wall or the ground.

Another is the closest approach of two
bodies in general. The last is aiming a launch of given speed at a given point. Uniform circular motion, once on this
list, entered with re-opening 9. Each appears below.

- Dot and cross products, normalize, the angle between two vectors (A1.6). Tier 3 (work) and Tier 6 (torque) bring the
  first two. Each comes as a logged re-opening of Tier 1.
- Mass, force, and anything that says why an acceleration has its value: Tier 2. The trigger to leave is exactly this.
  Galileo's chords take the acceleration along each chord as given for this reason.
- A ground, a floor, a wall: collisions are Tier 7's. Bodies pass through $y = 0$. So no preset can stop a body at a
  wall or the ground: *Thrown at a wall* notices the wall. The ball would fly on through it.
- A body without a mass moved by a turning acceleration. Section 5 and re-opening 9 treat uniform circular motion and
  every other curve as prescribed paths. The engine places each at the scene's clock by its closed form. A body without
  a mass still takes one given acceleration a step. So the scene cannot make it follow a circle.
- Torsion and the binormal of a curve in space, and arc length as the path's parameter: no scenario needs them yet. The
  engine splits a path in three axes along T and N. Its curvature has no sign.
- The closest approach of two bodies, in general. It comes when their relative velocity is square to the line between
  them, a dot product (Tier 3). *Ships passing* shows the one case Tier 1 can answer, a relative velocity along an axis,
  and its explainer shows a case it cannot.
- Rotation and orientation of a body: Tier 6.
- Inverse trigonometry: no reading says "the rain slants at 36.87°", because nothing needs an angle out of a vector yet.
  For the same reason no preset aims: the angle that sends a ball of a given speed to a given point is an inverse
  tangent.
- Watches on a vector's length or direction, or on the distance between two bodies: no event yet needs one. A watch asks
  about one axis.
- Relative motion on a line: Tier 0's scenes stay as they were closed.
- Relativistic addition of velocities: Tier 13b (A1.13).

### Departures from the spec

1. Sines and cosines. The spec lists only add, subtract, scale and magnitude for Tier 1. A launch given by a speed and
   an angle needs sin and cos. `math.sin`'s error is not bounded by any standard. So the engine sums the series in
   Quantity arithmetic, with a proven range (A1.8).
2. Tier 1's own `Particle`. The spec says `Particle` "now holds a Vector position". Tier 0 is closed, so `Particle1D`
   does not change. Tier 1's `Particle` is a new class whose step is Tier 0's arithmetic on each axis, bit for bit
   (A1.5).
3. Scenes keep their tier's engine. A line scene still runs on `Particle1D` and quantities, with no vectors of one axis.
   So every Tier 0 scene and test runs unchanged.
4. Presets, readings and the sandbox at Tier 1 match Tier 0. By the user's instruction, every scenario the tier covers
   is simulatable.

### The trigger to leave

`tests/test_tier1_pushed_cart.py`: the same 200 N push for 2 s speeds a 20 kg shopping cart to 20 m/s and a 1000 kg car
to 0.4 m/s. Tier 1 can move both if the scene gives it the accelerations, 10 and $0.2 \mathrm{m}/\mathrm{s}^2$. But
nothing in it says why one push moves the cart fifty times faster: kinematics has no vocabulary for a push or for
heaviness. A newton is $a \mathrm{kg}\cdot{}m/\mathrm{s}^2$, and Tier 1's dimensions are length and time alone.

The test asks Tier 1 for the push. Tier 1's vocabulary fails it, since the engine cannot make a dimension with a mass in
it. Strictly, it is an expected failure, the lasting record of Tier 1's limit. Tier 2 answers it in its own vocabulary,
F = ma.

### Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| A vector | one quantity per axis, of one dimension; adds and scales (A1.1) | `mathematics.vector.Vector`, `Vector2`, `Vector3` (engine) |
| The number of axes | two or three, a choice of the scene (A1.2) | `Vector.axes` (engine); `Scene.set_axes` (simulation); File > New scene (sandbox) |
| Length | the Euclidean norm, $\sqrt{\Sigma  v_i^2} (A1.3)$ | `Vector.magnitude` (engine) |
| Sines and cosines | Taylor series with Lagrange's remainder declared (A1.8) | `mathematics.angles.sin`, `cos`, `polar`, `spherical` (engine) |
| Motion in vectors | $x = x_0 + v_0t + \frac{1}{2}at^2$ on every axis (A1.5) | `physics.kinematics.vector_particle.Particle`, `physics.kinematics.vector_closed_form` (engine) |
| Independence of the axes | each axis moves as a Tier 0 body would | `Particle.step` (engine); `SAME_UPWARD_SPEED`, `ROLLED_OFF_A_TABLE` (presets) |
| Galilean addition of velocities | $v' = v - u$, $a' = a$ (A1.13) | `physics.kinematics.vector_closed_form.relative_velocity` (engine); `readings.relative` (simulation); the Relative motion tab (sandbox) |
| The principle of relativity | a steady frame's experiments are the ground's | `CATCH_ON_A_TRAIN`, `FIRED_BACKWARDS_FROM_A_TRAIN`, `BALL_FROM_A_MOVING_CART` (presets) |
| An accelerating frame | a body left alone seems pushed | `ONE_BALL_TWO_TRAINS`, `MONKEY_AND_HUNTER` (presets) |
| A watch along an axis | a component reaching a value, or two bodies level along an axis (A1.15) | `Scene.watch_position`, `watch_velocity`, `watch_meeting` with `axis` (simulation) |
| Curvilinear motion | $a = (\mathrm{d}v/\mathrm{d}t) T + (v^2/\rho) N$; $a_r = \ddot{r} - r\dot{\theta}^2$, $a_\theta = r\ddot{\theta} + 2\dot{r}\dot{\theta}$ (A1.20 to A1.23) | `physics.kinematics.curvilinear.Path`, `intrinsic`, `polar_split` (engine); `Scene.add_path` (simulation, A1.25); the Show menu's Paths switches (sandbox) |
| Central differences | v and a from three samples, truncation $M_3h^2/6$ and $M_4h^2/12$ declared (A1.24) | `physics.kinematics.curvilinear.sampled_velocity`, `sampled_acceleration` (engine) |
| Telemetry | every quantity a body reports, from a registry that only grows (A1.12) | `physics.kinematics.telemetry.TelemetryRegistry` (engine) |

### Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 3, "Vectors" (its recording's title is
  "Vectors - Dot Products - Cross Products - 3D Kinematics"): vectors by components, and the dot and cross products. The
  lecture shows them, and this tier deliberately does not build them (A1.6).

  Lecture 4, "The Motion of Projectiles" (its
  recording, "3D Kinematics - Free Falling Reference Frames"): the independence of the horizontal and vertical motions,
  the range. The monkey and the hunter, shown in the lecture hall. The archive holds the course's OpenCourseWare pages,
  as `tier0.md` lists them. The recordings are at archive.org/details/MIT8.01F99.
- Galileo Galilei, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), translated by Henry
  Crew and Alfonso de Salvio (Macmillan, 1914). Third Day, "Naturally Accelerated Motion": the single assumption for
  inclined planes, that a body reaches equal speeds down planes of equal height (p. 169). Also Theorem VI, Proposition
  VI, that the times of descent along all chords from the top of a vertical circle are equal (pp. 188–189).

  Fourth Day,
  "The Motion of Projectiles": Theorem I, Proposition I, the semi-parabola (p. 245). The Corollary to Proposition VII
  says that the range is largest at an elevation of 45°. Proposition VIII says that elevations exceeding and falling
  short of 45° by equal amounts reach equal ranges (pp. 275–276). We checked the pages against the 1914 edition's scan
  (archive.org, dialoguesconcern00galiuoft) and the transcription at galileoandeinstein.phys.virginia.edu.
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day: Salviati's ship's cabin. There,
  a motion shared with the ship shows no sign aboard it. The stone let fall from a moving ship's mast, which lands at
  its foot. This is Galilean relative motion.
- MIT 8.01 Fall 1999 (Lewin), Lecture 5, "Circular Motion" (its recording, "Circular Motion - Centripetal Acceleration -
  Moving Reference Frames"): uniform circular motion, $a = v^2/r$. The tangential and centripetal parts of the
  acceleration on a curve. Section 5's lesson and its eight presets.
- Christiaan Huygens, *De vi centrifuga* (written 1659; published in *Opuscula postuma*, Leiden, 1703), Propositions I
  to V. Also *Horologium oscillatorium* (Paris, 1673), Part III, on evolutes and the radius of curvature. Both in
  *Œuvres complètes*, vols. XVI and XVIII (Société hollandaise des sciences). The propositions are given in translation
  and paraphrase.
- Isaac Newton, *Philosophiæ Naturalis Principia Mathematica* (1687). Book I, Section II, Propositions 1 to 4 (the
  polygon argument, equal areas, and centripetal forces on circles, with Corollary 6 to Prop. 4). Book III, Proposition
  4 (the Moon's fall); translated by I. B. Cohen and A. Whitman (University of California Press, 1999).
- J. L. Simon, P. Bretagnon, J. Chapront, M.

  Chapront-Touzé, G. Francou and J. Laskar, "Numerical expressions for precession formulae and mean elements for the
  Moon and the planets", *Astronomy and Astrophysics* 282, 663–683 (1994). It gives the Moon's mean motion in longitude.
  The sidereal month of MOON_CENTRIPETAL is the NASA fact sheet's 27.3217 d, read from
  `simulation/datasets/moon_test.py` with its least count (docs/guides/data.md).
- Roger A. Horn and Charles R. Johnson, *Matrix Analysis*, 2nd edition (Cambridge University Press, 2013), chapter 0. It
  covers the transpose, the matrix product, the outer product and the determinant's expansion by minors, behind
  re-openings 21 to 23. The worker cited the chapter from memory. Its sections stay unverified until someone reads the
  book.
- Roger A. Horn and Charles R. Johnson, *Matrix Analysis*, 2nd edition (Cambridge University Press, 2013), section 4.5,
  congruence and Sylvester's law of inertia, cited by re-opening 25. (Unverified: we did not open the section.) The
  proof re-opening 25 rests on, $x \cdot  L D L^T x = \Sigma  d_j (L^Tx)_j^2 > 0$ for $x \ne  0$, is complete without
  it.
- The Rhineland foot, 0.3139 m, from the NAHC encyclopedia, a secondary source, behind HUYGENS_CENTRIFUGA's g
  (unverified: we read no primary standard of the foot). Huygens's second is the second of his pendulum clock, the mean
  solar second of his day. (unverified: De vi centrifuga's figure comes from his pendulum; we read neither the
  pendulum's length nor his timing).
- Daniel Shiffman, *The Nature of Code* (2024 edition), Chapter 1, "Vectors": the same incremental build of a vector
  type, in JavaScript (natureofcode.com).
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for
  y'=$f(x,y)$": forward Euler, now applied to each axis.
- Brook Taylor, *Methodus Incrementorum* (1715), and Joseph-Louis Lagrange, *Théorie des fonctions analytiques* (1797):
  the series and the remainder bound behind A1.8's sines and cosines. The Lagrange form is in MIT 18.01 *Single Variable
  Calculus*, Fall 2006, David Jerison, Lecture 38, "Taylor's Series"
  (ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/resources/lecture-38-taylors-series/; recorded in 2007,
  its notes numbered lecture 37).

### Every topic and its family

Each topic of Tier 1 gets the six slots of `docs/project/plans/worlds.md` (item 69). The slots are: the base case and
the historical apparatus. Then come a sweep across the parameter that matters, the coupled effect the next tier adds
(shown failing), and the model's breakdown. The alternate universe that bends its assumption.

A slot holds a preset key
in code. Otherwise it reads "missing" with the sprint that adds it, or "missing, no pass sprint" where no sprint of Pass
1 covers it. The test checks the keys: every one loads and runs (`tests/test_tier1_families.py`).

| Topic | Base case | Historical apparatus | Sweep | Coupled effect | Breakdown | Alternate universe |
|---|---|---|---|---|---|---|
| Projectile motion | `LAUNCH_45` | `SEMI_PARABOLA` | `COMPLEMENTARY_ANGLES` | missing: the air, P13 (CANNON_RANGE_TABLE planned, no preset built) | missing: the range past the field's turning, P13 (LONG_SHOT planned, no preset built) | missing, no pass sprint |
| Relative motion | `RIVER_CROSSING` | `CATCH_ON_A_TRAIN` | missing, no pass sprint | `CLIMB_IN_A_CROSSWIND` | missing, no pass sprint | missing, no pass sprint |
| Curvilinear motion | `UNIFORM_CIRCLE` | `MOON_CENTRIPETAL_AS_NEWTON` | `NEWTONS_POLYGON` | missing: the Moon's pull, Tier 5 | `CYCLOID_CUSP` | missing, no pass sprint |
| Handedness | `RIGHT_HAND_WHEEL` | missing, no pass sprint | missing, no pass sprint | `MIRROR_HELIX` | missing, no pass sprint | `LEFT_HANDED_WORLD` |
| The metric and the norm | `EUCLIDEAN_ORBIT` | missing, no pass sprint | missing, no pass sprint | missing, no pass sprint | missing, no pass sprint | `MANHATTAN_SPEEDS` |

### Re-openings

Tier 1 is closed. We log here each change made to it since, in a commit of its own.

1. The dot product (2026-10-06, when Tier 3 opened). Work is a force dotted with a displacement, $W = F \cdot  d$, and
   Tier 3's scenarios need it. `Vector.dot` sums the products of the components, $\Sigma  a_ib_i$. It counts each
   product's and each sum's rounding (A0.8) and multiplies the dimensions: newtons dotted with metres give kg m²/s².

   A test of three hundred random pairs holds the exact answer in every range. A1.6 now says that two vectors multiply
   only by the dot product. The cross product, normalize and the angle between two vectors still wait for their tiers.
   `tests/test_architecture.py` records `dot` as a later tier's name in Tier 1's file (`REOPENED`).
2. The cross product of two flat vectors (2026-10-06, when Tier 6 opened). A torque is a position crossed with a force,
   $\tau  = r \times  F$, and Tier 6's scenarios turn bodies in a plane. `Vector.cross` gives $a_x b_y - a_y b_x$. This
   one number is the signed area of the parallelogram the two vectors span. It is positive when the second lies
   counterclockwise of the first.

   It counts each product's and the difference's rounding (A0.8). It multiplies the
   dimensions: metres crossed with newtons give kg m²/s², a torque. A test of three hundred random pairs holds the exact
   answer in every range. The cross product of two vectors in space is a vector. The engine refuses it until a tier
   turns bodies in three axes.

   A1.6 now names both products. Normalize and the angle between two vectors still wait.
   `tests/test_architecture.py` records `cross` as a later tier's name in Tier 1's file (`REOPENED`).
3. The metric of space, chosen (2026-10-06, the user's environment). Distance is a property of space itself. The user
   asked that it be a choice, with everything else the same. `mathematics/metric.py` gives three metrics.

They are Euclidean (Pythagoras, the default), manhattan (the sum of the components' sizes) and chebyshev (the largest).
Each gives a length and a distance, with every rounding counted. A direction scaled to length one by its own metric. The
dot product stays Euclidean, so a scene with another metric runs physics whose parts no longer fit together.

   Tier 5's laws flag what breaks. A1.3 (spec A3) now says that the scene's metric measures lengths, Euclidean by
   default.
4. The zero vector and a vector's nominal values are vectors. So are its radii and component sizes (2026-10-06, by the
   user's rule on vector notation). The user's rule, 6 October 2026: once the tiers introduce vectors, the code uses
   vector notation. That means a scalar times a vector, wherever it applies.

The later tiers built four kinds of vector
   component by component. One is the zero vector a sum of forces starts from,
   `Vector(*(0.0 * NEWTON for _ in range(axes)))`. Euler's truncation,
   `Vector(*(0.5 * abs(a) * dt * dt for a in self._a))`. The nominal run that Tier 5's and Tier 6's error estimates
   carry, `Vector(*(part.value * part.dimension for part in vector))`.

   And the starting ranges those estimates add back. Each is now one method of `Vector`. `Vector.zero(axes, dimension)`
   is the zero vector. `nominal()` is the vector of the components' nominal values, each without its range, and
   `radii()` the vector of their radii, as exact quantities. `axis_sizes()` is the vector of the components' sizes,
   $|a_i|$, each keeping its range: Euler's truncation, $\frac{1}{2}|a_i|\mathrm{d}t^2$ on each axis (A1.7).

   The code writes it as `0.5 * a.axis_sizes() * dt * dt`. The arithmetic and its order are unchanged, so Tier 1's step
   is still Tier 0's on each axis, bit for bit (A1.5). `polar` and `spherical` now read as a length times a unit vector,
   $L (\cos  \theta, \sin  \theta)$. Their ranges hold the exact vector as before, and may differ from the old ones in
   the last bit. None of the four is a product of two vectors, so A1.6 stands.
5. A vector's operations keep its kind (2026-10-06, when Tier 13b opened). Tier 13b measures spacetime with its own
   vector, `FourVector(Vector)`. It holds an event (ct, x) or a momentum (E/c, p). The engine refuses its Euclidean
   length and dot product, since neither is the same in two frames. Every operation of `Vector` built its result as
   `Vector(...)`.

   So the sum of two `FourVector`s was a plain `Vector`, with the Euclidean `magnitude` the spacetime
   vector refuses. Each operation that returns a vector now builds `type(self)(...)`. That covers the sum, the
   difference, the negative, a scaling, `widened_by`, `nominal`, `radii` and `axis_sizes`. `_match` refuses two kinds at
   once: a vector of space and a vector of spacetime never add (A1.1). No vector of space changes: the arithmetic is the
   same, in the same order.
6. The metric measures space. Spacetime's interval is Tier 13b's (2026-10-06, when Tier 13b opened). The overview's plan
   put Minkowski's product in `metric.py` as a fourth metric. Two facts of the code move it to Tier 13b's `spacetime.py`
   (CLAUDE.md, rule 8). A `Metric` holds a norm: its `length` is at least zero.

   Its `direction` divides by that length, as Tier 5's force formulation does. The interval of two events joined by
   light is zero, and of two joined by a clock below zero. So no `Metric` can hold it. A scene that chose it as its
   metric of space would divide by zero in its first force. The code of `metric.py` is unchanged.

   A1.3 now says that a metric measures space within one frame, at one moment of it. That the interval every frame
   agrees on is Tier 13b's (A13.2).
7. Angles reduced by whole turns (2026-10-06, when Tier 9 opened). An oscillator's phase $\omega{}t$ passes Tier 1's 8
   rad within a second at $\omega  = 10 \mathrm{rad}/\mathrm{s}$, and the series refuse it (A1.9). Tier 6 had written
   `reduced(angle)` for a body's orientation.

It gives $\theta  - 2\pi{}k$, with k the nearest whole number of turns.
   The engine counts $2\pi$'s range k times. Reduction by whole turns is Tier 1's mathematics. So it moves to
   `mathematics/angles.py`, and Tier 6 imports it from there (Tier 7 still imports it through Tier 6).

   The series still refuse an angle beyond 8 rad: a caller reduces first. A test takes cos 10 through two turns,
   $10 - 4\pi  = -2.56637 \mathrm{rad}$, and sin 1000 through 159, each range holding the exact value.
8. The cross product in space (2026-10-06, when Tier 11a opened). The Lorentz force on a moving charge is q v × B. A
   charge gyrating in a coil's field leaves the plane. So does a helix along a bottle's axis, and a compass needle under
   a wire. `Vector.cross` of two vectors in space gives the vector
   $(a_y b_z - a_z b_y, a_z b_x - a_x b_z, a_x b_y - a_y b_x)$. It stands at right angles to both.

Its size is the area
   of the parallelogram they span, and its sense follows the right-hand rule, $\hat{x}$ × ŷ = ẑ. The engine counts each
   product's and each difference's rounding (A0.8). The flat product, $a_x b_y - a_y b_x$, is the third component of the
   product in space. That product takes the same two vectors in the plane $z = 0$. So Tier 6's torque is unchanged.

   A test of two hundred random pairs holds the exact answer in every range. The product dotted with either factor
   agrees with zero. A1.6 now names the product in space.
9. Curvilinear motion (2026-10-07). The owner's note reads:

   > "circular motion, and curvilinear motion."

   It adds: "with the general equation in terms of normal and tangential acceleration; after vector introduction and
   before forces". A stone on a 2 m circle at a steady 6 m/s accelerates at $18 \mathrm{m}/\mathrm{s}^2$ toward the
   centre. That acceleration turns with the stone.

A given acceleration, constant through a step, cannot follow it, and Section 6 named this edge "no
   turning acceleration". `physics/kinematics/curvilinear.py` adds paths prescribed in closed form, $r(t)$ with v and a
   as exact derivatives (A1.20). The intrinsic split $a = (\mathrm{d}v/\mathrm{d}t) T + (v^2/\rho) N$ uses the unit
   tangent, the unit normal, the curvature and the centre of curvature. The engine refuses it at a stop (A1.21). For N
   and $\rho$ it also refuses where the path does not surely turn (A1.22). The polar split
   $a_r = \ddot{r} - r\dot{\theta}^2, a_\theta  = r\ddot{\theta} + 2$ṙ$\dot{\theta}$ in a plane away from the pole
   (A1.23).

   And central differences from sampled places with their truncation declared (A1.24). The split uses the dot and the
   cross products Tier 1 already holds; `tests/test_architecture.py` records both names for the new file (`REOPENED`).
   The unit tangent is (1/|v|) v, a scalar times a vector, and `Vector` gains no normalize method, so A1.6 stands.
   `Scene.add_path` places a body on a path at the scene's clock (A1.25). Section 5, its eight presets, the sandbox's
   Paths switches and the guide page *Curvature and the Moving Frame* came with it. Uniform circular motion, once under
   *Deliberately left out*, is now a preset.

   What stays out is a body without a mass made to follow a circle by a given acceleration.
10. The norm of a vector's length, a choice apart from the metric (2026-10-07, the owner's notes on the simulation).
    Re-opening 3 made the metric of space a choice. The metric gives how far apart two places are, and every field and
    every collision reads it. Every other length the scene read was still Euclid's.

That covers a speed, a force's size
    in the inspector, and the kinetic energy, by `Vector.magnitude` and `v · v`. No rule named that choice. The owner
    asked for the norm as a choice of its own. A1.26 names it: a vector's length is Euclid's norm, $\sqrt{v \cdot  v}$,
    in our universe.

    A bend may make it manhattan, $|v|_1 = \Sigma  |v_i|$, or the max norm, $|v|\infty$ = max $|v_i|$, at any moment,
    from the same `Metric` objects re-opening 3 built. It is an assumption of its own, apart from A1.3's one parameter,
    for two reasons in the code. A bend changes one rule by one parameter (docs/notes/UNIVERSES.md). And the two rules
    act on different things: the metric changes every force a distance makes. So the scene chooses the norm before a run. It changes no force and no motion. Every force and every step builds on components and the dot product, which stay Euclid's.

    It changes only what a length reads. So it may change mid-run, live in the sandbox. The preset that runs the bend,
    Speeds by the Manhattan norm, stands under Tier 5, since its turning body needs gravitation. Each check of a
    vector's length now reads the scene's norm on the line that cites A1.26: `readings.figure` gives every vector's length by it.

The snapshot's speed and kinetic energy follow it. Tier 3's `kinetic(mass, v, norm)` takes it as an argument, whose
default is ours, $K = \frac{1}{2} m v \cdot  v$ with no root taken. The engine checks a collision's $e = 1$ by the
normal velocity reversed. The reason: an elastic collision does not keep $\frac{1}{2} m |v|^2$ by another norm.

    The parts whose speeds are Euclid's by their physics refuse a bent norm, both ways. These are the contacts of rigid and static bodies, a charge's speed over c, Einstein's mechanics and the systems. The bound on a planet's turning left out,
    $2 \Omega  |v|$, keeps Euclid's |v|, since it bounds a cross product. With the norm bent, energy is withdrawn
    wherever a velocity can turn: the derivation is below, and the preset MANHATTAN_SPEEDS runs it.

    The work-energy theorem holds for one norm only. With m dv/dt = F, d(½ m v · v)/dt = m v · dv/dt = F · v, the power. So ½ m v · v changes by the work done. For the Manhattan norm, d(½ m |v|₁²)/dt = m |v|₁ Σ sgn(vᵢ) dvᵢ/dt.

    This is F · v for every force only when v lies along an axis. A body on a circular orbit at speed v has F · v = 0. Read in the Manhattan norm, its kinetic energy is ½ m v² heading along an axis. Heading between two axes, it is ½ m ($\sqrt{2}$ v)² = m v².

    So its kinetic energy doubles with no work done. Only a norm that comes from an inner product, |v|² = v · v, makes the theorem hold for every direction. Of the norms in the plane, only Euclid's, up to a constant factor, keeps its value under every rotation.
11. `Vector.map` (2026-10-08, the vector audit, row 4). Tier 5's `UniformField.given` rebuilt a vector from its
    components, substituting each one by id. `map(function)` gives the same kind of vector, with each component replaced
    by function(component). The constructor checks each result (A1.4). So the substitution reads as the vector's own
    operation.
12. The handedness of coordinate frames answers the owner's note 29 (2026-10-11). That note asks for the right-hand rule
    and the orientation of coordinate systems, drawn and live in the sandbox. The owner asked for the right-hand rule in
    the first tiers. That a reflection and a left-handed world be live. The cross product in space already exists
    (re-openings 2 and 8).

    So the engine gains only what handedness needs. `mathematics/handedness.py` gives
    `product(handed, a, b)`, the cross product reversed in a left-handed frame. It also gives `triple_product` and
    `handedness`, the sign of e1 · (e2 × e3), refused where its range holds zero. Last, `reflect(v, n)`, v − 2 (v · n)
    n, checks a unit normal. `physics/kinematics/helix.py` gives the helix as an engine Path (A1.20). Its triad v, a, j
    is in closed form, and its triple product is c R² ω⁵.

    A1.27 registers the frames' handedness. It is a bend of `simulation/bends.py` (`scene.bend("A1.27", "left")`, before a run). `Scene.cross` reads it, and the orbit readings take `Scene.cross` in place of the engine's product. The engine refuses a bend where it takes the right-handed product: charges, fields that move, rigid bodies.

    Four presets:
    RIGHT_HAND_WHEEL, MIRROR_HELIX, LEFT_HANDED_WORLD and FLAT_CROSS_PRODUCT. `tests/test_architecture.py` lists the `dot` and `cross` names of `handedness.py` as this re-opening's exceptions. The reach is the readings of directions alone. The engine enforces the bend's rule where the readings use it.

    The engine's other products refuse it.
13. The derivative bounds take the size of a signed length (2026-10-13, the rigour sweep, audit D2). A circle of radius
    −2 m or a sine road of amplitude −0.5 m gave a negative bound on the third derivative. Each is a path mirrored about
    an axis, and `sampled_velocity` refused it.

    With R signed, the circle's jerk is −3Rθ̇θ̈ ê_r − Rθ̇³ ê_θ. Its snap is
    (Rθ̇⁴ − 3Rθ̈²) ê_r − 6Rθ̇²θ̈ ê_θ. So the triangle inequality gives |R| (|θ̇|³ + 3|θ̇||θ̈|) and |R| (θ̇⁴ + 6θ̇²|θ̈| +
    3θ̈²). See audit section 2, H10. The cycloid's hub moves uniformly, so its point's nth derivative has size
    |R| |ω|ⁿ. The sine road's is at most |A| |ku|ⁿ. `circle`, `cycloid` and `sine` in
    `physics/kinematics/curvilinear.py` now multiply by `abs(radius)` or `abs(amplitude)`, as `helix.py` already did,
    each with a comment that names its bound and cites A1.24.
14. Dot and cross keep the kinds apart (2026-10-13, the rigour sweep, audit D3). `Vector.dot` and `Vector.cross` refuse
    two vectors of different kinds. They use the check and message of `__add__`, citing A1.1 on the line. Two kinds of
    vector never combine. The cross product in space returns `type(self)(...)` in place of `Vector(...)`. So the product
    of two vectors of one kind is of that kind (re-opening 5).

    The flat one is a quantity, as before. `FourVector` (Tier
    13b) overrides `dot` with a refusal (A13.2). `cross` refuses it for its four axes. So it is unchanged. Every caller
    of the two products in `engine/` and `simulation/` passes one kind.
15. The helix in vector notation (2026-10-13, the rigour sweep, audit D6). `helix.py` built r, v, a and the jerk j
    component by component and cast them to `Vector3`. With x̂, ŷ, ẑ dimensionless, ê(θ) = cos θ x̂ + sin θ ŷ. The
    engine forms its turning partner ê(θ + π/2) = −sin θ x̂ + cos θ ŷ. It builds that from cos θ and sin θ.

    It adds no rounded π to a
    ranged angle. Then r = R ê(θ) + c t ẑ. Also v = R ω ê(θ + π/2) + c ẑ, a = −R ω² ê(θ), j = −R ω³ ê(θ + π/2). Each is a sum
    of quantities times vectors. Differentiating r once, twice and three times gives the other three.

    The rules are
    dê(θ)/dθ = ê(θ + π/2) and dê(θ + π/2)/dθ = −ê(θ). Each component's range equals the component form's at fifty
    moments over one turn, R = −0.5 m included. The triple product v · (a × j) holds c R² ω⁵
    (tests/test_tier1_handedness.py).
16. The square of a range, used by the length (2026-10-15, the rigour sweep, audit D1, sprint 1). `Vector.magnitude`
    squared each component by `component * component`. Its first-order radius for (2 ± 1) m gave [−1, 9] m², cut at
    zero. So the length of (2 ± 1, 0) m read [0, 3] m, though every value of x in [1, 3] has |x| ≥ 1. For x in
    [v − r, v + r] the triangle inequality gives | |x| − |v| | ≤ |x − v| ≤ r.

    So |x| lies in [max(0, |v| − r), |v| + r].
    The map t ↦ t² rises on t ≥ 0, so x² lies in [max(0, |v| − r)², (|v| + r)²]. `_square(c)` in `vector.py` reads the
    range's own ends l and u (Tier 0 stores both since F12b). The map t ↦ t² falls on t ≤ 0 and rises on t ≥ 0. So x²
    lies in [l², u²] for l ≥ 0, in [u², l²] for u ≤ 0 and in [0, max(l², u²)] otherwise.

    The engine squares each end as
    the outward-rounded product of two exact quantities. The nominal value v · v lies between them. The engine builds
    the range with Tier 0's `Quantity.from_ends`. It keeps that nominal value where `between` would move it to the
    midpoint. On a range symmetric about its nominal value this is the triangle-inequality form above.

    On a lopsided one, [0.5, 3] m with nominal 1 m, the form from the radius (2 m, the larger side) gave [0, 9] m² against the exact [0.25, 9]. The review replaced it (2026-10-15). The engine takes the root of the sum end by end. The map t ↦ $\sqrt{t}$ rises on t ≥ 0. The engine intersects the result with Tier 0's `sqrt` of the whole range.

    A first-order radius reaches below zero on a lopsided range. For example, [1, 9] m² with nominal 1 m² gives [−7, 9] m (Tier 0 audit Q45, to be fixed by F12d). Both are proven, so the intersection is. The cut at zero for rounding stays. The length of (2 ± 1, 0) m
    now holds [1, 3] m, less the root's rounding.
17. Lengths cut at zero for every metric (2026-10-15, the rigour sweep, audit G3, sprint 2). The cut of a sum of squares
    at zero lived in `Vector.magnitude` alone. The Chebyshev length, the largest size, reached 5.6e-16 m below zero for
    (0 ± 1, 0 ± 1) m. The cause: `largest` builds a first-order radius round the midpoint of the tops. A sum of sizes
    and a largest size are at least zero. The intersection of an enclosure with
    [0, ∞) is an enclosure.

    `_nonnegative(q)` in `vector.py` returns a range at or above zero as it is, bit for bit. It cuts one that rounding took below zero to [0, U]
    with `Quantity.from_ends`. The nominal value stays where it was, and U/2 is not used. It refuses a range surely
    below zero, as a bug in the enclosure (A1.3). `Metric.length` applies it to the Manhattan sum and the Chebyshev
    largest when the result is a plain `Quantity`.

    A quantity carrying Tier 5's slope passes unchanged. `Vector.magnitude` uses the same function in place of its own
    cut. The audit's Manhattan example, "about −2", does not reproduce on `main`: `abs` of a range holding zero already
    gives [0, ·] with exact ends. So the Manhattan length of (0 ± 1, 0 ± 1) m was [0, 2] m before the change. The test
    holds it.
18. Unit vectors inside [−1, 1] (2026-10-15, the rigour sweep, audit G2, sprint 3). The direction (1/|v|) v is a product
    of ranges taken part by part. Its x-part for (1 ± 0.1, 0) m reached 1.392 by Euclid's norm and 1.222 by the
    Manhattan and Chebyshev norms. Yet every component of a unit vector lies in [−1, 1]. For Euclid's norm u_i² ≤ Σ
    u_j².

    For Manhattan's |u_i| ≤ Σ |u_j|. For Chebyshev's |u_i| ≤ max |u_j|, each with |u| = 1. `_within_unit(q)` in
    `metric.py` intersects a plain quantity with [−1, 1] through `Quantity.from_ends`. The engine clamps the nominal
    value into the result. `Metric.direction` maps it over the result's components.

    So the direction is
    `(v * (1/|v|)).map(_within_unit)`. An intersection that comes out empty raises, with A1.3 named on the line. An
    enclosure of a unit vector's part cannot miss [−1, 1]. A quantity carrying a slope passes unchanged. So Tier 5's
    slope numbers stay as they were.
19. The Euclidean unit vector's exact hull. A1.28 (2026-10-15, the rigour sweep, audit G2, sprint 4). The direction
    (1/|v|) v multiplied ranges part by part. With every v_i appearing again in |v|, its enclosure was loose. The x-part
    of the direction of (1 ± 0.1, 0) m read [0.78, 1.22]. Write u_i = f(v_i, s) = v_i / √(v_i² + s), s = Σ_{j≠i} v_j² ≥
    0. Then ∂f/∂v_i = s/(v_i² + s)^{3/2} ≥ 0, and ∂f/∂s = −v_i / (2 (v_i² + s)^{3/2}) has the sign of −v_i.

    Over the box v_i ∈ [p, q], s ∈ [s₀, s₁] the least value is f(p, s₁) for p ≥ 0 and f(p, s₀) for p < 0. The largest
    f(q, s₀) for q ≥ 0 and f(q, s₁) for q < 0. The engine evaluates each corner by Quantity arithmetic from exact inputs. So its
    `lower` (for the least) or `upper` (for the largest) bounds the hull. The sums s₀ and s₁ come from `_square`
    (re-opening 16). `Metric.direction` uses it for the Euclidean metric whenever the caller passes no root and all components are plain quantities.

    Tier 5's slope-carrying forces keep the old route. The direction of (1 ± 0.1, 0) m now has its x-part at
    [1 − 1e-15, 1]. That of (3 ± 0.01, 4 ± 0.01) m holds (0.6, 0.8) with widths 0.0045 and 0.0034. Where p ≤ 0 ≤ q and
    s₀ = 0 the box holds the zero vector, which points nowhere. The register holds A1.28, "a direction needs a vector surely away from zero". The engine refuses the direction with `IndeterminateError`, naming A1.28 on the line.
20. The polar split by its direct forms (2026-10-15, the rigour sweep, audit G1, sprint 6). The polar split took a_r =
    r̈ − r θ̇² and a_θ = r θ̈ + 2 ṙ θ̇ from the derivatives of r. Each had its own chain of ranges. So on the circle R =
    2 ± 0.001 m, θ₀ = 0.3, ω = 1.5 ± 0.001 rad/s, α = 0.2 rad/s², t = 0.7 s. There the radial part was 4.0 times as wide
    as its direct form.

    Differentiating ṙ r = d · v and r² θ̇ = d × v gives two identities. They are r a_r = d · a and r
    a_θ = d × a. Here d = r − pole and r = |d| in a plane. Each side enters its inputs once.
    `_meet(present, direct, role)` in `curvilinear.py` intersects the two ranges.

    Its lower end is the larger lower, and
    its upper end the smaller upper. Its nominal value is the present form's, clipped into the intersection. It refuses
    an empty intersection, with A1.23 named on the line. `polar_split` returns `radial` and `transverse` as the
    intersections of the present and direct forms. R̈, θ̈ and every other field are unchanged.

    The test holds the four corners of the box, exact as Fractions of the binary64 inputs. It checks that each part is no wider than 1.01 times its direct form. The sprint's failure before the change: the radial width 0.2248 m/s² against the
    direct form's 0.0568 m/s² (ratio 3.96). The notes' assumptions table lacked A1.28, registered by re-opening 19 and
    missing its row here. The author adds the row, as `tests/test_tier1_notes.py` needs.
21. The matrix of quantities (2026-10-15, the rigour sweep, audit G8, sprint 12). Tier 7's proven multi-contact solve
    needs a matrix. So does the reflection of re-opening 12, which is the map I − 2 n ⊗ n. `mathematics/matrix.py` gives
    `Matrix`, a rectangle of quantities of one dimension (A1.29). `apply(v)` is M v = Σ_j v_j c_j, the columns scaled by
    the components and summed. `Matrix.outer(a, b)` is a ⊗ b, with (a ⊗ b) v = (b · v) a.

It also gives `Matrix.identity(axes)`. Sums and differences of one shape and one dimension. And scaling by a number or a
quantity. Each entry is a Tier 0 quantity.

    So every product carries the corner rule's range and every sum is outward (A0.8). Tier 10's `linear.py` works on
    lists of lists for its own solves. It stays unchanged, and it is not this type. Composition, the transpose and the
    determinant wait for their sprints. The test: I − 2 n ⊗ n applied to (1, 2, 3) m holds the exact mirror image, in
    Fractions of the binary64 inputs, and agrees with `handedness.reflect`.

    The sprint's failure before the change: the module did not exist
    (`ModuleNotFoundError: No module named 'mathematics.matrix'`). The register holds A1.29.
22. The determinant (2026-10-15, the rigour sweep, audit G8, sprint 13). A matrix's determinant is the volume its
    columns span. For three columns u, v, w it is the triple product u · (v × w), the sign of re-opening 12's
    handedness. `Matrix.determinant()` expands along the first row, det M = Σ_j (−1)^j M_0j det(minor). It takes each
    product and sum by Tier 0's ranges (A0.8).

The engine refuses a non-square matrix (A1.30). Over the box of the
    entries' ranges the determinant is linear in each entry. So its extremes lie at its 2⁹ corners. The test takes every
    corner, in Fractions of the binary64 ends. It holds both the determinant and `u.dot(v.cross(w))` against the
    extremes.

    The sprint's failure before the change: `AttributeError: 'Matrix' object has no attribute 'determinant'`. The
    expansion along the first row uses each entry below the first row in several minors. So the ranges suffer the
    dependency problem: the result is still an enclosure, since every operation encloses its exact result. But it is
    wider than the exact hull of the corners.

The review measured it on 1500 random boxes, lopsided ones among them, in Fractions of the binary64 ends. For 2 by 2
matrices the width equals the hull's, since each entry enters once. For 3 by 3 matrices it is 1.13 times the hull's at
the median, 1.78 at the 90th percentile and 16.6 at the worst.

    A tight determinant waits for a form with each entry once, or for the corners themselves where the box is small.
23. The transpose and the product of two matrices (2026-10-15, the rigour sweep, audit G8, sprint 14).
    `Matrix.transpose()` exchanges rows and columns, (Mᵀ)_ij = M_ji. So its entries and their ranges are the same and
    nothing rounds. It carries (M v) · w = v · (Mᵀ w). `Matrix.compose(other)` is the product MN of an r-by-n and an
    n-by-c matrix, (MN)_ij = Σ_k M_ik N_kj.

Each term is a corner-rule product, and each sum rounds outward (A0.8). Its
    inner dimensions must agree, and A1.29 names the refusal. The test: the adjoint law on exact entries, holding (M v)
    · w and v · (Mᵀ w) against the same Fraction.

    The product's entries against the exact sums. Det(MN) = det M · det N in its enclosure. And M (N v) against (MN) v
    by overlap. The sprint's failure before the change: `AttributeError: 'Matrix' object has no attribute 'transpose'`
    (and 'compose').
24. The interval Cholesky factor and the bound on the least eigenvalue (2026-10-15, the rigour sweep, audit G8, sprint
    15). Tier 7's proven multi-contact solve needs a proven lower bound on the least eigenvalue of its matrix A (owner
    item 91). `Matrix.cholesky_shifted(σ)` factors B = A − σI as L Lᵀ, the pivots d_j = B_jj − Σ L_jk² with L_jj =
    $\sqrt{d_j}$. The entries of L below the diagonal by Tier 0's ranges.

Each pivot must lie wholly above zero.
    Otherwise the engine refuses the factorisation (A1.31), since then the range does not prove positive definiteness.
    Each pair of entries M_ij, M_ji must agree on a common range, which is their intersection (A1.31).
    `least_eigenvalue_bound(σ)` returns σ's upper end as a quantity of the matrix's dimension. Every symmetric B' in the
    box has a Cholesky factor with positive diagonal.

    So A − σI is positive definite and λ_min(A) > σ.upper (Sylvester's criterion). The test: 2 − $\sqrt{2}$ is the exact least eigenvalue of [[2, 1, 0], [1, 2, 1], [0, 1, 2]] to 80 digits. It bounds the returned 0.5 and 0.51 from below. The engine refuses σ = 0.6, or a range for σ reaching it.

A diagonal matrix's bound is its least entry. The engine refuses a zero pivot. The engine refuses a non-symmetric pair.
The sprint's failure before the change: `AttributeError: 'Matrix' object has no attribute 'least_eigenvalue_bound'`.

    Citation: Golub and Van Loan, Matrix Computations, Cholesky factorisation: section reference unverified.
25. The root-free factorisation (2026-10-15, the rigour sweep, audit G8, sprint 15b). The Cholesky factor of sprint 15
    takes square roots of its pivots. So the engine refuses a matrix in 1/kg, such as Tier 7's A = J M⁻¹ Jᵀ:
    `DimensionError: 1/kg has no square root among dimensions`. `Matrix.ldl_shifted(σ)` factors B = A − σI = L D Lᵀ.

    L is unit lower triangular and dimensionless. D's pivots d_j = B_jj − Σ L_jk² d_k. They have the matrix's dimension,
    each by Tier 0's ranges, so the engine takes no root.

Each pivot must lie wholly above zero (A1.31).
    `least_eigenvalue_bound` now factors this way. So it accepts a dimensioned matrix and returns σ's upper end in its
    dimension. The congruence x · B' x = Σ d'_j (L'ᵀx)_j² > 0 gives Λ_min(A) > σ.upper. The tests: the bound for a
    per-kilogram matrix whose least eigenvalue is 2 − $\sqrt{2}$ per kilogram (80 digits) is 0.5 per kilogram. The
    engine refuses σ = 0.6 per kilogram.

    The pivots' product holds det(A − 0.5 I), an exact Fraction of the binary64 entries. The failure before the change:
    `DimensionError: 1/kg has no square root among dimensions`. A1.31 covers the refusal (no new id). The citation for
    the congruence, Horn and Johnson, Matrix Analysis (2nd ed.), section 4.5, is unverified.
26. The determinant's range over the box (2026-10-15, the rigour sweep, audit G8, sprint 15c). The first-row expansion
    of re-opening 22 encloses the determinant of a 3-by-3 matrix with ranges. But each entry appears in several
    products. So its range is the dependency's: on [[1, 2, 3], [4, 5, 6], [7, 8, 10]] with ranges of 0.1 it is four
    times the exact width. The determinant is linear in each entry, so over the box its extremes lie at the 2⁹ corners.

    `Matrix.determinant_hull()` evaluates each corner by the expansion. Its exact entries carry the corner rule's ranges
    (A0.8). It takes the least of the lower ends and the greatest of the upper ends. Then it intersects that with the
    expansion, which encloses the same values.

    The engine refuses it, with A1.30 on the line, only where the two miss. For a matrix larger than three by three the
    expansion stands. The test: the hull encloses the 512 Fraction corners and is within 1 % of their exact width. The
    expansion is more than three times that width. The failure before the change:
    `AttributeError: 'Matrix' object has no attribute 'determinant_hull'`.
27. Galileo's folio 116v, sliding and rolling (pass 1, P4): held from `main` at review (2026-10-16). The rolling law's
    landings sit beside Galileo's distances. They leave out the rolling idealisation's own model error. That error
    covers the ball in a groove, the bend from the ramp to the table, and rolling resistance. The 1000-punti row lies
    3.8 standard errors from his distance, in tension, where the explainer said it agrees (item 72, DATA.md). The preset
    returns with that model error sourced and carried.
28. The stone from the mast (2026-10-15, pass 1, P5). A ship at 5 m/s carries a stone let go from a 20 m masthead, under
    the Earth's pull. The stone keeps the ship's velocity. So it lands at the mast's foot, its range from the mast 0 m,
    and 10.09 m ahead on the shore. We chose the figures. Galileo's Dialogue gives none.

    The preset is `STONE_FROM_THE_MAST`, in `simulation/presets/tier1_mast.py`, with its test
    `tests/test_tier1_mast.py`. The failure before: no preset drops a stone from a mast, and
    `ModuleNotFoundError: simulation.presets.tier1_mast`.
29. The model error of Galilean addition (2026-10-15, pass 1, P6). Galilean addition u + v is the first term of
    Einstein's w = (u + v)/(1 + uv/c²). The omitted term is (u + v) uv/c². `physics/kinematics/galilean.py` gives
    `galilean_model_error(u, v, c)`, the size |u + v||u||v|/c² with c passed in. It is exact (the SI record). The
    function refuses where a speed's range reaches c (A1.13 on the line).

    A1.13's statement now names the model error
    and the bound. The train at 30 m/s and the throw at 4 m/s give 1.3 × 10⁻¹⁵ of the sum, uv/c². The failure before the
    change: `ModuleNotFoundError: physics.kinematics.galilean`. Not done in this sprint: the Scene's reading of the term
    in the four frame presets (RAIN_AND_CAR, CATCH_ON_A_TRAIN, FIRED_BACKWARDS_FROM_A_TRAIN, ONE_BALL_TWO_TRAINS). The
    function is not yet read by the Scene.
30. Newton's polygon (2026-10-16, pass 1, P7). A body kicked toward the centre at n equal intervals moves on a polygon
    of vertices on the circle. The angle turned between kicks, ωΔt = 2π/n, is the criterion. The gap R(1 − cos(ωΔt/2))
    lies within its first-order model error R(ωΔt)²/8 (from 1 − cos x ≤ x²/2).

    `physics/kinematics/polygon.py` gives
    `polygon_vertices`, `polygon_gap`, `polygon_model_error` and `polygon_path`. `polygon_path` gives the polygon as a
    Path (A1.20). Its place is linear within each interval, and its velocity turns at the kicks. The engine declares no
    derivative bound across a kink.

    A1.32 registers the passage. The preset `NEWTONS_POLYGON` (`simulation/presets/tier1_curvilinear.py`) runs n = 6,
    12, 24 and 48 on the Moon's circle of the record. The explainer's gaps are 5.150 × 10⁷, 1.310 × 10⁷, 3.289 × 10⁶ and
    8.230 × 10⁵ m, each within its model error. The triangles from the centre to each side have one area per polygon.
    The failure before the change: `ModuleNotFoundError: No module named 'physics.kinematics.polygon'`.
31. The basis vectors (2026-10-16, pass 1, P8). The curvilinear paths wrote their up direction as a two-axis vector of
    components, Vector2(0, 1). The presets wrote every acceleration component by component.

The theory writes a = −g ŷ,
    a scalar times a vector. `mathematics/vector.py` gives `basis(axis, axes)`, the unit vector along an axis (A1.10,
    two or three axes, A1.2). Its values as constants named with their axis count, `X_HAT2`, `Y_HAT2` for the plane and
    `X_HAT3`, `Y_HAT3`, `Z_HAT3` for space (the review's ruling, 2026-10-16). `basis(axis, axes)` is the one definition,
    and the vector is dimension-parametric, so no count is the default, and every constant carries its count. One name
    per object, so the curvilinear module's `ALONG` and `UP` are gone and its paths use `X_HAT2` and `Y_HAT2`).

    The test: -9.8 m/s² times `Y_HAT2` agrees axis by axis with the component form. The failure before the change:
    `ImportError: cannot import name 'X_HAT' from mathematics.vector`. The presets still write their components (P9 to
    P11).
32. Folio 116v, redone (2026-10-16, pass 1, P4 after review). The engine derives the rolling ball's speed from energy.
    Here m g h = ½ m v² (1 + I/(m r²)) with v = ω r, so v² = 2 g h/(1 + k). It reads k = I/(m r²) from Tier 6's
    `Ball.inertia` (2/5 for a solid sphere). `rolling_factor()` in `simulation/presets/tier1_folio.py` holds it, and the
    test pins it to 0.4.

The sliding row carries the rotation it omits as its model error. That error is the difference
    of the two landings, in the prediction's range (DATA.md, item 72). The rolling row carries none and names its
    limits, the groove and the slipping. Every verdict is the comparison's, read from `readings.evidence`: the rolling
    separations are 1.80, 3.16, 2.55, 1.18 and 3.77 σ, with two rows in tension.

    The sliding rows' nominal separations are 15 to 17 σ. Their least separations, which the widened range allows, are
    1.2 to 3.8 σ. The 3.8 σ row of the review is the 300-punti row. The 1000-punti row is 1.80 σ. The review's failure:
    the rolling rows carried no model error.

    The review found the 1000-punti row 3.8 σ off where the explainer said it agreed. The comparison gives the
    1000-punti row 1.80 σ. The 3.77 σ row is the 300-punti one.
33. The explainers read from their runs, `tier1.py`'s presets (2026-10-16, pass 1, P17). We checked each explainer's
    moments ("At t = …") against `tools/run_preset.py KEY --at …` (the states, the windows and the calculator's values).
    Figures read, moments checked: LAUNCH_45 4, PROJECTILE_IN_COMPONENTS 3, SAME_UPWARD_SPEED 2, COMPLEMENTARY_ANGLES 4,
    ROLLED_OFF_A_TABLE 2. SEMI_PARABOLA 3, MONKEY_AND_HUNTER 2, CLIFF_LAUNCH 3, KICK_TO_THE_SIDE 2, RIVER_CROSSING 2.
    RAIN_AND_CAR 3, SIDEWAYS_BURN 5, GALILEOS_CHORDS 2, BALL_FROM_A_MOVING_CART 5, SLANTED_ACCELERATION 5.

    THROWN_AT_A_WALL 3, PASSING_SHIPS 3, CROSSING_STRAIGHT_OVER 2, CLIMB_IN_A_CROSSWIND 2 (19 presets, 61 moments).
    Fixes, each a range printed to the run's last digit: LAUNCH_45 (8.6941 ± 0.0098 to 0.0099), PROJECTILE_IN_COMPONENTS
    (± 0.0049 to 0.005), COMPLEMENTARY_ANGLES (± 0.0012 to 0.0013), ROLLED_OFF_A_TABLE (± 0.00012 to 0.00013),
    KICK_TO_THE_SIDE (± 0.0049 to 0.005). SIDEWAYS_BURN (0.999 ± 0.001 to ± 0.0011, the declared 0.001 m with the
    print's rounding), GALILEOS_CHORDS (three radii), BALL_FROM_A_MOVING_CART (± 0.0012 to 0.0013), SLANTED_ACCELERATION
    (two ranges), THROWN_AT_A_WALL (± 0.0049 to 0.005). The declared Euler errors in the text are unchanged.
34. The explainers read from their runs, the curvilinear, handedness and thought presets (2026-10-16, pass 1, P18). We
    checked each explainer's moments against `tools/run_preset.py KEY --at …`. Moments checked: UNIFORM_CIRCLE 3,
    WHEEL_SPUN_UP 4, CAR_THROUGH_A_BEND 3, PROJECTILE_DECOMPOSED 4, CYCLOID_CUSP 3. S_BEND 4 (we checked its curvature
    values at the crests as the run prints them). MOON_CENTRIPETAL 3, MOON_CENTRIPETAL_AS_NEWTON 2, NEWTONS_POLYGON 1
    (the speeds by the closed form and the sampled path of n = 6), HUYGENS_CENTRIFUGA 3, RIGHT_HAND_WHEEL 2,
    MIRROR_HELIX 1.

    LEFT_HANDED_WORLD 1, FLAT_CROSS_PRODUCT 2, CATCH_ON_A_TRAIN 2, FIRED_BACKWARDS_FROM_A_TRAIN 2,
    ONE_BALL_TWO_TRAINS 2 (17 presets). Fixes: MOON_CENTRIPETAL_AS_NEWTON's opening moment carried the 60-semidiameter
    figures (3.8232 × 10⁸ m, 1017.62 m/s), now the run's 3.85505 × 10⁸ m, 1026.10 m/s, 0.00273119 m/s². WHEEL_SPUN_UP's
    t = 5 s ranges (dv/dt ± 2.2e-11, v²/ρ ± 2.6e-11 m/s²); FIRED_BACKWARDS_FROM_A_TRAIN's ± 0.005; ONE_BALL_TWO_TRAINS'
    ± 0.00051 and ± 0.0011. The ranges moved by the rounding of the vector changes (P9 to P11). The moments of the
    Moon's and the cusp's remaining figures reproduce.

35. A1.13 made bendable: a limiting speed (2026-11-30, Stop 1; `simulation/bends.py`, `simulation/readings.py`,
    [Speeds that do not add: a limiting speed](preset:SPEEDS_THAT_DO_NOT_ADD)). Tier 1 registered no bend of its
    velocity law. So the family of relative velocity had no alternate universe. A1.13 now registers the parameter
    "limiting speed c'": 0 m/s is our universe (Galileo's subtraction, with no limit on the result). A speed surely
    above 0 m/s composes the velocities by Lorentz's law for that limit
    (`physics/relativity/special/lorentz.relative_velocity`, Tier 13a's A13.11). The explainer calls this a preview of
    Tier 13a.

    The check is on its line in `readings.relative` (A1.13): `scene.rule("A1.13")` chooses between
    `vector_calculator.relative_velocity` and the Lorentz composition. A13.4 refuses a body at or above the limit.
    The bodies' own motion stays as it was: only a velocity read from another body changes. The bend refuses a limit that may be zero or negative (A0.43). Our universe is unchanged: every run of the 60 presets that existed before
    is bit-for-bit the same (`tools/compare_runs.py`).

    `tests/test_stop01_bends.py` checks it. Our rule subtracts, and the engine refuses a non-positive limit. A limit of 100 m/s reads 120 / 1.36 m/s for two ships at 60 m/s. The engine refuses a ship above the limit.

36. A1.5 made bendable: axes that talk (2026-11-30, Stop 1; `physics/kinematics/vector_particle.py`,
    `vector_closed_form.py`, `simulation/scene.py`, `simulation/bends.py`;
    [A world where the axes talk](preset:A_WORLD_WHERE_THE_AXES_TALK)). A1.5 listed the step and the calculator as its
    enforcement and no bend. The bend is a coupling k in 1/s. 0 is our universe. A plain rate of either sign couples the
    first axis to the second by a_x = a_x - k v_y.

On the Euler step's line in `Particle.step(dt, coupling)`, the first
    axis's acceleration takes -k v_y. The step declares its own error. With a_y constant the jerk is -k a_y. So x gains
    |k a_y| dt^3 / 6 beyond the 0.5 |a| dt^2 of A0.16, and v_x gains |k a_y| dt^2 / 2 a step. The Euler step of v_x is
    no longer exact.

    The calculator `coupled_position_at` and `coupled_velocity_at` carry the cubic: x = x0 + v0 t + a t^2 / 2 - k (v_y0
    t^2 / 2 + a_y t^3 / 6). The Scene's phase carries k. The engine refuses the coupling by name for a body of one axis. It also refuses it for a body with a mass, or for a body of three axes.

    It also refuses a watch on the first axis, since the engine works out the calculator's moments on y, which stays ours. The language writes the rate as `rad/s`, the unit of its other rates. Our universe is unchanged bit for bit
    (`tools/compare_runs.py`): with k = 0 nothing reads the coupling. Checked by `tests/test_stop01_bends.py`: the range
    40.732, 39.755, 38.777 and 36.822 m at k = 0, 0.05, 0.1 and 0.2 per second, validated.
37. Two norms at once (2026-11-30, Stop 1; `simulation/presets/tier1_families.py`,
    [Two norms at once](preset:TWO_NORMS_AT_ONCE)). A1.3 (the distance) and A1.26 (the length of a vector) were both
    Euclid's and both bendable. This preset bends A1.26 alone to the taxicab norm, |v_x| + |v_y|, and keeps the distance
    Euclid's. The register gains nothing new: `readings.relative` already reads the speed by A1.26 and the distance by
    A1.3. The preset's test in `tests/test_tier1_presets.py` checks it. Two bodies 50 m apart with relative velocity (6,
    8) m/s read a relative speed of 14 m/s (taxicab), while the distance falls at 10 m/s. They meet at (30, 0) m at 5 s.

## Methods and proofs

Each heading is a function or module of Tier 1 whose docstring was longer than six lines. The docstring now says what
the code gives, takes and enforces. Its derivation or proof stands here whole (stop 1, step 11).

### `tier1_thought.py`, the module

```text
Tier 1's thought experiments: Galileo's ship, put on rails.

A game of catch is played on a train at 30 m/s and on the platform, and the two
games are one game; a cannon on a train fires one ball backwards at the train's
speed, which drops straight down for the platform, and one forwards, which flies
twice as far; one ball is thrown up beside two trains, one steady and one
speeding up, and only the speeding one leaves it behind. Each body is a body
without a mass: its acceleration is given, the Earth's pull at the ground, about
9.82 m/s^2 down (Tier 5 derives the 9.82022 m/s^2, A5.27). Each build function
calls the Scene's public methods and nothing else, written out in full so its
explainer can show the very same code.
```

### `tier1_folio.py`, the module

```text
Galileo's folio 116v: balls off a table under the planet's pull, sliding and rolling (Pass 1, P4, redone).

Galileo released a ball on a ramp from five heights, 300 to 1000 punti, and recorded where it landed from a table 828
punti high (simulation/datasets/galileo.py). The ball rolled.

Energy at the table's edge. A ball of mass m and radius r falls a height h, and at the edge it has translational speed
v and angular speed ω. Without slipping ω = v/r, and energy is kept: m g h = ½ m v² + ½ I ω² = ½ m v² (1 + I/(m r²)).
So v² = 2 g h / (1 + k) with k = I/(m r²). A sliding body has no rotation: k = 0 and v² = 2 g h. The moment of inertia
is Tier 6's `Ball.inertia`, I = (2/5) m r² for a solid sphere, so k = 2/5 and v² = (10/7) g h. The mass and the radius
cancel from k; the ball's radius is chosen and does not enter the speed.

Landings. Leaving the edge horizontally, every ball falls H in t = √(2H/g), so d = v t and d² = 4 h H/(1 + k): the
sliding landing √(4 h H) and the rolling landing √(20 h H / 7), in punti, with g and the punto cancelled.

The comparison. The sliding law omits the rotation: its first omitted term is the rotational share of the energy, and
its model error is the difference between the two landings. The sliding row carries that difference as its model error
(DATA.md, item 72); the rolling row carries none, and names its idealisations, the groove and the ball's slipping, as its
limits. The verdicts are the comparison's (readings.evidence), in standard deviations; none is written here.

The earth's pull is `scene.set_planet("earth")`, with g = GM/R² from physics/gravitation/units.py.
```

### `tier1_curvilinear.py`, the module

```text
Tier 1's curvilinear presets: paths prescribed as r(t), their acceleration split along the
tangent and the normal (Tier 1's re-opening 9). Each build function calls the Scene's public
methods and nothing else, written out in full so its explainer can show the very same code.

Figures: the Moon's sidereal month and distance are the fact sheet's, read from
simulation/datasets/moon_test.py and traced in MOON_CENTRIPETAL's explainer;
every other figure is illustrative, chosen for the scene, and labelled so there.
```

### `vector_particle.py`, Particle

```text
A point moving in a space of two or three axes.

x: position, a vector of lengths
v: velocity, in m/s
a: acceleration, in m/s^2, held through each step

All three share the scene's number of axes, checked whenever one is set (A1.2).
Like Particle1D it has no size, no mass and no clock.
```

### `vector_closed_form.py`, the module

```text
The calculator for vectors: motion under constant acceleration, axis by axis.

    x(t) = x0 + v0*t + 0.5*a*t**2
    v(t) = v0 + a*t

Each component is Tier 0's calculator on that axis, bit for bit (A1.5). Relative
motion is subtraction, the Galilean addition of velocities (A1.13).

Derivation: docs/notes/tier_notes/tier1.md, "Motion in vectors, axis by axis".
```

### `polygon.py`, the module

```text
Newton's polygon: a body kicked toward the centre at n equal intervals (Principia, Book I, Prop. 1; Pass 1, P7).

A body moves uniformly along a side, and at each vertex a kick toward the centre turns its velocity by the angle
ωΔt = 2π/n. The vertices lie on the circle, vertex k at the angle 2πk/n about the centre, reached at t_k = kΔt with
Δt = T/n. Between kicks the acceleration is zero; at the vertices the velocity turns (the kicks, which are impulses in the
limit of the polygon). The criterion of the passage (A1.32) is the angle turned between
kicks, ωΔt = 2π/n: the polygon stands for the circle to the model error of its gap, R(ωΔt)²/8 (the first-order
term; the exact gap is R(1 − cos(ωΔt/2)) ≤ R(ωΔt)²/8, from 1 − cos x ≤ x²/2).

Derivation: docs/notes/tier_notes/tier1.md, re-opening 30; the passage's statement in A1.32.
```

### `helix.py`, the module

```text
A helix: a body turning about the z axis at radius R while it climbs at c, in closed form.

In vector notation with unit vectors x̂, ŷ, ẑ and ê(θ) = cos θ x̂ + sin θ ŷ:

    r(t) = R ê(θ) + c t ẑ
    v(t) = R ω ê(θ + π/2) + c ẑ
    a(t) = −R ω² ê(θ)
    j(t) = −R ω³ ê(θ + π/2)

Its triad (v, a, j) has the triple product v · (a × j) = c R² ω⁵, the same at every moment:
the sign of c ω, positive for a helix that turns counterclockwise seen from +z while it
climbs (a right-handed screw), negative for its mirror image. With c = 0 the helix is a
circle in the plane z = 0, a wheel whose axle lies along z. Every value carries its proven
range (A1.20), the sines and cosines of A1.8.

Derivation: docs/notes/tier_notes/tier1.md, "Handedness" (re-opening 12).
```

### `galilean.py`, the module

```text
The model error of Galilean addition: the first omitted term of Einstein's addition of speeds (A1.13).

Two speeds along one line add, in Galilean relative motion, as u + v (A1.13). Einstein's addition is

    w = (u + v) / (1 + u v / c²) = (u + v) - (u + v) u v / c² + ...

so the Galilean sum is wrong by (u + v) u v / c² to its first order. That first omitted term is the model error of
the Galilean law, and its size is |u + v| |u| |v| / c², for a speed c passed in exact by definition (the SI record).
A speed that may reach c is refused: there the expansion breaks down, and Einstein's addition is needed (A1.13).

The same size bounds the first omitted term for velocities at any angle. For a frame moving at the velocity u and a
body moving at v in it, Einstein's addition is w = (u + v_par + v_perp / γ_u) / (1 + u·v / c²), with v_par and v_perp
the parts of v along u and across it. With 1/γ_u = 1 − |u|²/(2c²) + ... and 1/(1 + x) = 1 − x + ...,

    w = (u + v) − [(u·v)(u + v) + ½ |u|² v_perp] / c² + O(c⁻⁴).

Write a = |u|, b = |v|, θ the angle between them, and take the axes along u and across it: u + v = (a + b cos θ,
b sin θ), v_perp = (0, b sin θ), u·v = a b cos θ. The bracket is a b T with T = (cos θ (a + b cos θ),
sin θ (b cos θ + a/2)), and

    |u + v|² − |T|² = sin²θ (¾ a² + a b cos θ + b²) ≥ sin²θ ((b − a/2)² + a²/2) ≥ 0.

So |first omitted term| = a b |T| / c² ≤ |u + v| |u| |v| / c², with equality for collinear velocities: the size
returned is the model error at every angle, and exact on a line.

Derivation: docs/notes/rigor/archive/tier1_vectors_audit.md, the owner's note of pass 1, P6; docs/notes/tier_notes/tier1.md, re-opening 29.
```

### `galilean.py`, galilean_model_error

```text
The first omitted term of Einstein's addition of the speeds u and v along a line, as a size (A1.13).

    |u + v| |u| |v| / c²

u, v: speeds (quantities of one dimension, the speed's); c: the speed of light, exact. Refused where a speed's
range reaches c (A1.13), since the expansion in u v / c² then does not hold.
```

### `curvilinear.py`, the module

```text
Curvilinear motion: a path prescribed as r(t), and its acceleration split two ways.

A Path gives r(t), v(t) = dr/dt and a(t) = dv/dt in closed form, each derivative worked
by hand from the one before, so every value carries a proven range (A1.20). intrinsic()
splits a along the path's moving unit tangent T and unit normal N,

    a = (dv/dt) T + (v²/ρ) N,

and polar_split() splits it along the radial and transverse directions about a pole,

    a_r = r̈ - r θ̇²,    a_θ = r θ̈ + 2 ṙ θ̇.

sampled_velocity() and sampled_acceleration() take v and a from three sampled places by
central differences, widened by their declared truncation (A1.24).

Derivation: docs/notes/tier_notes/tier1.md, "Curvilinear motion" (re-opening 9).
```

### `curvilinear.py`, circle

```text
A circle about `centre` of `radius`, its angle θ = θ₀ + ω₀t + ½αt² from x̂ (A1.20).

    r = c + R ê_r,   v = R θ̇ ê_θ,   a = R θ̈ ê_θ - R θ̇² ê_r

ê_r = (cos θ, sin θ) and ê_θ, a quarter turn ahead of it; rate ω₀ in rad/s, rate_change
α in rad/s², zero when None.
```

### `curvilinear.py`, cycloid

```text
A point on the rim of a wheel rolling along x̂ on level ground at y = start's y,
turning at `rate` (rad/s, clockwise as it rolls forward), the point at the bottom at t = 0.

    hub h = start + R ŷ + (R ω t) x̂,   r = h + R ê(φ),   φ = -ωt - π/2
    v = R ω x̂ + R ω ê(φ - π/2),   a = R ω² ê(φ + π)

ê(φ) is the unit vector at angle φ; the hub moves at R ω and the point turns about it (A1.20).
```

### `curvilinear.py`, Intrinsic

```text
The acceleration split along the path: a = (dv/dt) T + (v²/ρ) N.

speed v; tangent T; tangential dv/dt, signed; normal v²/ρ, at least zero; along and
across, the vectors (dv/dt) T and (v²/ρ) N; curvature κ = |v × a| / v³; signed, in a
plane, (v × a) / v³, positive when the path turns counterclockwise; and where the path
turns, N, ρ and the centre of curvature, else None (A1.22).
```

### `curvilinear.py`, _meet

```text
The range both enclosures hold, of the one quantity they both enclose (A1.23).

Both ranges hold the same exact value, so it lies in their intersection, whose lower end
is the larger of the two lowers and whose upper end is the smaller of the two uppers. The
nominal value is the present form's, clipped into the intersection, and the result is built
from its ends by Tier 0's `from_ends`. An empty intersection means one of the two
enclosures is wrong, and is refused (A1.23).
```

### `curvilinear.py`, polar_split

```text
The polar split of a path's acceleration about `pole`, in a plane (A1.23).

    ṙ = v · r̂,   θ̇ = (r × v) / r²,   r̈ = (v · v + r · a - ṙ²) / r
    θ̈ = (r × a) / r² - 2 ṙ θ̇ / r

The parts are also taken by their direct forms, a_r = (d · a)/r and a_θ = (d × a)/r, and
each part's range is the intersection of its two forms (audit G1).
```

### `curvilinear.py`, sampled_velocity

```text
v at the middle of three samples h apart, by the central difference (A1.24).

    v ≈ (r(t+h) - r(t-h)) / 2h,   truncation ≤ M₃ h² / 6 on each axis

jerk: M₃, a bound on |d³r/dt³| over [t-h, t+h]; the samples' own ranges and every
rounding are counted by the quantities.
```

### The cross product and the triple product (`vector.cross`, `handedness.product`, `handedness.triple_product`)

Definitions. In three axes, a x b = (a_y b_z - a_z b_y, a_z b_x - a_x b_z, a_x b_y - a_y b_x); the triple product is
u . (v x w); each one comes from products and differences of quantities, so each component carries the range of A0.8.

Claim 1. a . (a x b) = 0 and b . (a x b) = 0.

Proof: a . (a x b) = a_x (a_y b_z - a_z b_y) + a_y (a_z b_x - a_x b_z) +
a_z (a_x b_y - a_y b_x) The six terms cancel in pairs. For example, a_x a_y b_z - a_y a_x b_z = 0, and so on. The same
for b.

Claim 2. |a x b|^2 = |a|^2 |b|^2 - (a . b)^2 (Lagrange's identity), so |a x b| = |a||b| sin(theta). Proof: expand both
sides. Each is the sum over pairs i < j of (a_i b_j - a_j b_i)^2. The sum is the left side term by term. Expanding the
squares, and adding and subtracting the terms a_i^2 b_i^2, gives the right side.

Claim 3. The triple product is the determinant of the matrix whose columns are u, v, w. Proof: expanding u . (v x w)
along its first factor gives u_x (v_y w_z - v_z w_y) - u_y (v_x w_z - v_z w_x) + u_z (v_x w_y - v_y w_x). This is the
Leibniz expansion of the determinant along the first row. It changes sign when two columns swap, and is zero when two
are equal.

So its sign distinguishes the two orientations of the frame (A1.27). A reflection, whose matrix has determinant -1,
reverses it. Where the range of the triple product holds zero, no sign is proven. The engine refuses the handedness.

### Angles: radians, degrees, polar and spherical parts (`angles.degrees`, `angles.polar`, `angles.spherical`)

Claim. degrees(x) = x pi / 180 holds the exact conversion. Polar(L, theta) = (L cos theta, L sin theta). Spherical(L, e,
phi) = (L cos e cos phi, L sin e, L cos e sin phi). Both hold the vector for every angle in the ranges.

Proof. A degree
is 1/360 of a turn of 2 pi, so x degrees is x pi / 180 radians. Pi is the binary64 number nearest it with half an ulp of
range, which holds pi.

So the product's range holds the exact value (A1.9). The engine sums sin and cos by Taylor's series with Lagrange's
remainder in `Quantity` arithmetic (A1.8, "Angles, sines and cosines with proven ranges"). So each component is the
product of two ranges that hold the exact factors. Spherical: the unit vector at elevation e above the xz plane and
azimuth phi from x toward z has height sin e. Its projection on the plane is cos e, which splits into cos e cos phi and
cos e sin phi (A1.10). Its length is sqrt(cos^2 e + sin^2 e) = 1.

### The matrix of quantities (`matrix.Matrix`)

Claim. M v = sum_j v_j c_j, with c_j the columns, holds the exact product for every entry and component in its range.
Proof. Each product v_j M_ij is a range holding the exact product (A0.8's corner rule). Each sum of ranges holds the sum
of the exact members (outward rounding).

So the sum over j of the ranges holds the sum of the exact terms. A composition is the matrix whose columns are M
applied to the columns of the right factor, by the same identity. A transpose swaps indices and changes no value. The
determinant expands along the first row (re-opening 22). The dependency problem makes its range wider than the hull of
the corners but never narrower, so it is an enclosure.

The Cholesky shift of A1.31 follows the standard factorization with each pivot's range required to lie above zero. So
the least eigenvalue is bounded below by the shift (sigma - the least pivot's contribution).

### `vector_rate_law.py`, the module (moved whole from the docstring of `physics/kinematics/vector_rate_law.py`, Stop 1)

```text
A point in a plane or in space whose velocity is given by its place, v = k r (A0.45, A1.14).

Tier 1's form of Tier 0's `RateParticle1D`: each axis takes that particle's own step, so the
motion along any one axis is bit for bit the line's. A line's body on a rate law, carried into
a plane or into space (re-opening of A0.47, Stop 1), moves along x with the other axes at zero.
Proof of the step's bound: tier0.md, "Methods and proofs", `rate_law.py`, step.
```

## Assumption records: the long statements

### A1.1 Space is a vector space (spec A1)

Positions, velocities and accelerations are vectors: two of a kind add, any one scales by a number or a quantity. The
result is again a vector of that kind. Two kinds of vector, such as a vector of space and Tier 13b's vector of
spacetime, do not combine.

### A1.2 The number of axes is stated (spec A2)

A vector states its number of axes. That is the scene's number of axes, two or three in this universe. A space of four
axes is a bend of A1.14. Vectors with different numbers never combine. A particle's position, velocity and acceleration
share one number.

### A1.3 Lengths are measured by the scene's metric, Euclidean by default (spec A3)

A vector's Euclidean length is the square root of the sum of its squared components (Pythagoras). It is nonnegative. So
where rounding lets a sum of squares reach below zero, its range starts at exactly zero. Distance is a property of
space, chosen per scene: Euclidean, manhattan (the sum of the components' sizes) or chebyshev (the largest).

The dot product stays Euclidean whatever the metric. The metric measures space within one frame, at one moment of that
frame. The interval between two events, which every frame agrees on, is Tier 13b's Minkowski product of 4-vectors
(A13.2).

### A1.4 One dimension per vector

A vector's components are quantities of one dimension: a position's are all lengths.

### A1.5 The axes are independent

Each component of a particle's position moves under its own components of velocity and acceleration and nothing else. On
that axis it moves exactly as a Tier 0 particle would. This is Galileo's point: the horizontal and vertical motions of a
projectile do not interfere. Bendable (A0.43, Stop 1): a coupling k, a_x = -k v_y, read on the step's line and in the
calculator.

### A1.6 Products of vectors only when needed

A vector has no normalize. The unit vector, called normalisation, enters at Tier 5 with `Metric.direction`. A vector
also has no angle between two vectors. Each waits for the tier that needs it. Two vectors multiply by the dot product,
which entered at Tier 3, whose work needs it.

Two flat vectors by the cross product, which entered at Tier 6, whose
torque needs it. Two vectors in space by the cross product in space, a vector. That entered at Tier 11a, whose Lorentz
force needs it. Each is a logged re-opening of Tier 1.

### A1.7 Euler's error, axis by axis

Forward Euler declares its truncation on each axis separately, 0.5*|a_i|*dt**2 a step in that component's range; the
velocity's components carry rounding alone.

### A1.8 Sines and cosines with proven ranges

The engine sums sin and cos from their series in Quantity arithmetic. The first term left out bounds the rest. An
uncertain angle widens the result by its own range. pi is math.pi within half an ulp.

### A1.9 Angles are plain numbers, in radians

An angle is dimensionless and in radians. Degrees convert by pi/180. The series refuse angles beyond 8 rad, and
reduced() brings any angle into (-pi, pi] by whole turns first, 2 pi's range counted once a turn.

### A1.10 y is up

x runs along the level ground and y up; in three axes z runs across, and an azimuth turns from x toward z.

### A1.11 Vectors never change and are never compared with ==

A vector, once made, never changes; two agree when every axis's ranges overlap.

### A1.12 Telemetry only grows

The register lists each quantity a body reports once, under the tier that computes it. The engine never replaces or
removes one. A body reports every quantity registered for its kind.

### A1.13 Velocities add

The velocity of one body seen from another is the difference of their velocities, with no limit on its size: Galilean
relative motion. Its first omitted term, |u + v| |u| |v| / c², is its model error (galilean_model_error). The engine
refuses a speed that may reach c, since Einstein's addition is then needed.

### A1.14 A scene states its number of axes

A scene has one axis, two or three, chosen freely while it holds no body. With bodies, before a run, a plane becomes
space, every vector it holds given a z of exactly zero. So every body stays in the plane z = 0. And space becomes a
plane only when every vector's z is exactly zero and no watch asks along z. Otherwise the engine refuses the change and
names what lies out of the plane. A line's bodies keep their one axis, and a rigid body its two.

On a line the values are quantities and the bodies Tier 0's Particle1D. In two or three axes the values are vectors of
exactly that many axes and the bodies Tier 1's Particle. A scene's universe may bend to four axes at most (A0.43). The
scene makes the choice while it holds no body and no field. Gravitation there falls as 1 / r^3 by Gauss's law. The laws'
check takes the exterior derivative's parts in place of the curl, which needs two axes at least.

### A1.15 A watch names its axis

In two or three axes a watch asks about one named axis. It asks when a component of position or velocity reaches a
value, or when two bodies line up along it. The simulation's crossing and the calculator's moments are both found on
that axis, the calculator's by Tier 0's closed form on its components. On a line no axis is named.

### A1.16 Every step checks every axis

After every step each body's position and velocity agree with the calculator's on every axis. Otherwise the step fails.
An axis that drifts out of its range is never hidden by the others.

### A1.17 An event's window holds every axis

The state window of an event holds each axis of position and velocity over the event's proven time window. It is each
axis's hull of its recorded ranges. The engine widens the position's range by that axis's own bulge between boundaries,
|a_i|*dt**2/8.

### A1.18 A vector reads axis by axis

Whatever leaves the simulation gives a vector component by component, each with its own range, and its length besides. A
run records and writes out a column per axis.

### A1.19 Relative motion is read from the engine

One body's motion seen from another is the engine's Galilean subtraction of their velocities and positions (A1.13). The
simulation reads it, and the engine alone works it out. A line scene, Tier 0's, has none.

### A1.20 A path is prescribed in closed form

A prescribed path gives its place r(t), its velocity v = dr/dt and its acceleration a = dv/dt as closed forms, each
derivative worked by hand. So each value carries a proven range. Nothing causes the motion, and the path's vectors are
of length, velocity and acceleration and share one number of axes.

### A1.21 The tangent needs a moving body

The unit tangent T = v/|v| exists where the speed's range lies wholly above zero. At a stop, such as the cusp of a
cycloid, the engine refuses T, N and the radius of curvature.

### A1.22 The normal needs a turning path

The unit normal N, the radius of curvature v²/a_n and the centre of curvature exist where the normal part a_n lies
wholly above zero. Where its range holds zero, at an inflection or on a straight stretch, N has no direction. There ρ is
unbounded above, and infinite where the curvature is exactly zero. So the engine reports the curvature, and it does not
report N and ρ.

### A1.23 The polar split is taken in a plane, away from the pole

The engine takes the radial part a_r = r̈ - r θ̇² and the transverse part a_θ = r θ̈ + 2 ṙ θ̇. It takes them about a
pole in a plane of two axes. There the distance from the pole lies wholly above zero.

### A1.24 Finite differences declare their truncation

The engine widens a velocity from three samples h apart, (r(t+h) - r(t-h))/2h, on each axis by M3 h²/6. The engine
widens an acceleration, (r(t+h) - 2r(t) + r(t-h))/h², by M4 h²/12. M3 and M4 bound the third and fourth derivatives over
the samples (Taylor's theorem with Lagrange's remainder). The quantities count the samples' ranges and every rounding.

### A1.25 A prescribed path is read at the scene's clock

The engine places a body on a prescribed path by its closed form at the scene's time. No integrator steps it, so it
carries no declared error. The readings split its acceleration along T and N and about its pole, in a scene of two or
three axes.

### A1.26 A vector's length is Euclid's norm

Every length the scene reads of a vector is Euclid's. That covers a speed, a force's size, and the kinetic energy ½ m
|v|². The norm is √(v · v), the norm that comes from the dot product. The one a rotation leaves unchanged. Distances
between places are A1.3's metric, a rule of its own. A bend may change the norm to manhattan or chebyshev (the max
norm), at any moment (A0.43). The dot product and the cross product, and with them every force, every motion and the
bound on a planet's turning left out, stay Euclid's.

So the work F · v dt no longer adds up to the kinetic energy and energy is withdrawn where a velocity turns. Rigid and
static bodies, charges, Einstein's mechanics and the systems read their speeds by Euclid's norm alone, and refuse a bent
one.

### A1.27 Coordinate frames are right-handed

The frames the scene reads are right-handed: x × y = z. The cross product a × b is the vector at right angles to both,
turning a toward b by the right hand. The engine's Vector.cross fixes its sign (A1.6). The triple product e1 · (e2 × e3)
of a right-handed frame is +1, and a reflection turns it to -1.

A bend may make the frames left-handed, every cross
product the scene reads through Scene.cross then changing sign, at the start only (A0.43). The readings of a direction,
the wheel's ω = r × v / r², a helix's triad and the orbit's angular momentum h, change sign with it. A product of two
cross products, the eccentricity vector e.

Every measured length and angle do not. The engine's own products (the Lorentz force, a torque, a contact) stay
right-handed. So a scene holding charges, magnetic sources, fields that move or rigid bodies refuses the bend. The
engine refuses each of them in a bent scene, at the moment the scene adds it.

### A1.28 A direction needs a vector surely away from zero

The unit vector of a vector is the vector divided by its length. It points nowhere when the vector is zero. The engine
takes a direction only of a vector whose every range keeps it away from the zero vector. Where the range of a vector
holds zero in each of its components, the engine refuses the direction.

So the engine refuses the direction as indeterminate, since its length may be zero. Where the engine allows it, each
component of the Euclidean unit vector is a range. It is the range of v_i / sqrt(v_i squared plus s) over the box of the
vector's ranges. The engine finds it at the corners, by the signs of the partial derivatives. Each component lies within
minus one and one.

### A1.29 A matrix is a rectangle of quantities of one dimension

A matrix's rows have one length, its entries are quantities of one dimension. It acts on a vector of its number of
columns: M v is the columns scaled by the components and summed. Two matrices add or subtract only of one shape and one
dimension. A matrix is scaled by a number or a quantity. A matrix never changes once made.

The transpose exchanges rows and columns. The product of an r-by-n and an n-by-c matrix needs the inner dimensions to
agree.

### A1.30 A determinant is taken of a square matrix

The engine takes the determinant of a square matrix only. The engine expands it along the first row: the Leibniz sum of
signed products of one entry from each row and column. Each product and sum has its range from the ends by the corner
rule and by outward sums (A0.8). Its entries' ranges are the box over which the determinant's extremes lie at the
corners, since it is linear in each entry.

### A1.31 A symmetric matrix is factored only where its pivots are surely positive

The engine factors a shift A - σI by Cholesky's method only when the matrix is square and symmetric. Each pair of
entries M_ij and M_ji agrees on a common range. Every pivot of the factorisation has a range wholly above zero. A pivot
whose range reaches zero refuses the factorisation, with no proof of positive definiteness. The least eigenvalue of a
symmetric matrix is then bounded below by the upper end of σ.

### A1.32 A polygon of kicks stands for a circle to its model error

A body kicked toward the centre at n equal intervals moves on a polygon. Its sides are straight between kicks, its
vertices lie on the circle, and its angle turned between kicks is ωΔt = 2π/n. That is the criterion: the polygon's
greatest gap from the circle, R(1 − cos(ωΔt/2)), lies within its first-order model error R(ωΔt)²/8. The triangles from
the centre to its sides are equal. The passage holds where the criterion is small. The kicks are the velocity's turns.
No derivative bound holds across them.
