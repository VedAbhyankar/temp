# Tier 0: scalar kinematics (Galilean, 1D)

A ball is let go 20 m above the ground. When does it land, and how fast is it going then? The question is four hundred
years old. Galileo's law of fall answers it, worked with the Earth's pull as measured since, 9.82 m/s²: 2.02 s, at 19.8
m/s. A computer meets it with a difficulty Galileo did not have.

It cannot follow a motion that changes at every instant. It can only take steps, a thousandth of a second at a time.
Each step leaves out a little of what happened inside it. So the real question of this tier is a double one. What law
does the falling ball obey, and why that law?

And how can a run of finite steps say anything certain about it?

Tier 0 answers both on a single straight line. Its bodies have a position x along the line, a velocity v and an
acceleration a. Nothing more: no size, no mass, and no cause for their acceleration; the scene gives that outright.

Each number carries its unit and a range. A range is an interval, a value ± radius, proven to hold the exact value.
Beside the run, the scene keeps a *calculator*, the closed-form motion $x = x_0 + v_0t + \frac{1}{2}at^2$, and checks
every step against it. The lesson opens with the oldest puzzle about motion, Zeno's, and closes on the scene a single
line cannot hold.

## Terms

*The simulation* is the scene stepped forward by an integrator; *a step* is one advance of the clock, and *dt* its
length. *The calculator* is the closed-form answer, worked out beside the simulation for each body. *A range* is the
interval a number carries. Two ranges *agree* when they overlap. *The declared error* is what an integrator leaves out
of a step, added to the ranges so that they still hold the true motion.

*A watch* asks when a body reaches a place or a velocity, or when two bodies meet. Its answer is *an event*, noticed at
a step and bracketed by *its window*, the stretch of time it surely lies in. The check *validates* an event when its
window holds the calculator's moment for it. *A preset* is a ready-made scene and its explainer the page that explains
it. Tier 0's bodies are *bodies without a mass*: their acceleration is given.

## 1. Motion is a number that changes, and Zeno's challenge

A body's position along the line is a function of time, $x(t)$. Its velocity is the rate at which that position changes,
and its acceleration the rate at which the velocity changes:

$$ v = \mathrm{d}x/\mathrm{d}t, a = \mathrm{d}v/\mathrm{d}t. $$ {#eq:rates}

A rate at an instant is a limit. Over a stretch $\Delta{}t$ the body moves $\Delta{}x = x(t + \Delta{}t) - x(t)$, and
$\Delta{}x/\Delta{}t$ is its average velocity there. The velocity at t is the value that average approaches as
$\Delta{}t$ shrinks toward zero (MIT 18.01, Lecture 1):

$$ v(t) = \lim_{\Delta{}t\to 0} (x(t + \Delta{}t) - x(t))/\Delta{}t. $$ {#eq:limit}

This is the definition of velocity. Every later law of motion uses it.

### Why it must be so

Zeno of Elea argued that motion is impossible. Achilles, ten times as fast as a tortoise given a head start, must first
reach where the tortoise was. By then it has moved on. He must reach that place, and so on without end: infinitely many
tasks, so he never draws level. The argument fails on one fact: infinitely many steps can take a finite time.

If each step takes a fixed fraction of the one before, their times form a convergent geometric series. The same fact
makes the derivative possible: a limit is the value a sequence of ever finer approximations closes in on.

We work out the sum once, in general. Let the first step take $T_0$ and each later one r times the one before. After n
steps the time spent is

$$ S_n = T_0 (1 + r + r^2 + \ldots  + r^{n-1}). $$ {#eq:partial}

Multiplied by r, every term moves up one place: $r S_n = T_0 (r + r^2 + \ldots  + r^n)$. The two sums share every term
but the first of one and the last of the other, so $S_n - r S_n = T_0 (1 - r^n)$, and for $r \ne  1$

$$ S_n = T_0 (1 - r^n)/(1 - r). $$ {#eq:geometric}

For $0 \le  r < 1$ the power $r^n$ falls toward zero as n grows. So $S_n$ rises toward $T_0/(1 - r)$ while staying below
it. Infinitely many steps fill a finite time. Its end is the moment Achilles draws level. Zeno's argument counts the
steps correctly. It errs in taking a step without end for a time without end.

### The numbers

[Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE) runs Zeno's race: Achilles at 10 m/s, the tortoise at 1
m/s with 100 m of start. Four watches catch Achilles at four of Zeno's places, at 10, 11, 11.1 and 11.11 s. Each step is
a tenth as long as the last. The check validates each event in a window 2 ms wide. With $T_0 = 10 \mathrm{s}$ and
$r = 1/10$ in {{ref:eq:geometric}}, the steps sum to

$$ 10 \mathrm{s} \times  (1 + 1/10 + 1/100 + \ldots) = 10 \mathrm{s} / (1 - 1/10) = 100/9 \mathrm{s} = 11.111
\mathrm{s}, $$ {#eq:zeno}

The scene's meeting watch finds the meeting there. It notices the meeting at 11.112 s, in a window from 11.111 to 11.112
s holding the calculator's 11.1111 s. Achilles lies within 111.115 ± 0.005 m of the start over the window; the range
holds 1000/9 m. The relative motion gives the same number in one line: the gap of 100 m closes at
$10 - 1 = 9 \mathrm{m}/\mathrm{s}$.

::: figure zeno
{{svg:tier0.zeno_race}}
Zeno's race. Left: Achilles (blue) and the tortoise (green) near the meeting, their places from
the calculator. Each of Zeno's steps (pink) is a tenth as long as the one before, closing on the meeting at 100/9 s and
1000/9 m. Right: the time the first n steps leave, 100/9 s less their sum, as the engine computes it with its range. It
falls tenfold a step along $(10/9) \times  10^{1-n} \mathrm{s}$, the dashed line, until binary64 can no longer hold the
difference: from $n = 15$ the range reaches below zero. The engine then says that the sum agrees with 100/9 s, and
claims nothing finer.
:::

### Where it holds

We take space and time as continuous, with no smallest length or duration (the spec's assumption A6, here A0.2). The
only discreteness is the step chosen to compute with. No tier of this project relaxes this; a quantum of length or time
belongs to physics outside its scope.

## 2. Equal speeds in equal times: Galileo's law of fall

A ball let go from rest gains the same speed in every second. It gains about 9.8 m/s in the first, 9.8 m/s more in the
second, and so on. That is the law of *uniformly accelerated motion*: the acceleration a is constant. Integrating
$a = \mathrm{d}v/\mathrm{d}t$ from the start, where the velocity is $v_0$,

$$ v(t) = v_0 + a t. $$ {#eq:velocity}

Its position follows by adding up the velocity over time. That sum is the area under the $v(t)$ graph between 0 and t: a
rectangle $v_0 \times  t$, and above it a triangle ½ × t × at. So

$$ x(t) = x_0 + v_0t + \frac{1}{2}at^2. $$ {#eq:position}

Eliminating the time between {{ref:eq:velocity}} and {{ref:eq:position}}, with $t = (v - v_0)/a$, gives the velocity at
a place:

$$ v^2 = v_0^2 + 2a(x - x_0). $$ {#eq:timeless}

The speed at landing depends on the height alone. From rest the distance fallen grows as the square of the time. Measure
x downward from the start, so that $x_0 = 0, v_0 = 0$ and a > 0, and cut the time into equal intervals $\tau$. In the
n-th, from $(n - 1)\tau$ to $n\tau$, the ball covers

$$ x(n\tau) - x((n - 1)\tau) = \frac{1}{2}a\tau^2 (n^2 - (n - 1)^2) = \frac{1}{2}a\tau^2 (2n - 1): $$ {#eq:odd}

in successive equal intervals the distances stand as the odd numbers, 1 : 3 : 5 : 7, each a multiple of the first,
$\frac{1}{2}a\tau^2$. With $\tau  = 1 \mathrm{s}$ and $a = 9.8 \mathrm{m}/\mathrm{s}^2$ the first is 4.9 m.
{{ref:fig:odd}} shows the same without algebra. The area under v = at, cut into triangles of
$\frac{1}{2} \times  \tau  \times  a\tau$, holds 2n − 1 of them in the n-th interval.

::: figure odd
{{svg:tier0.odd_numbers}}
Galileo's odd numbers, for a ball falling from rest at $9.8 \mathrm{m}/\mathrm{s}^2$. Left:
the speed v = gt, and the area under it is the distance fallen. Cut into equal triangles of 4.9 m each, it holds one in
the first second. Then three in the second, five in the third, seven in the fourth. Right: the ball's place at each
whole second, from the calculator. The distance of each second, worked by the engine: 4.9, 14.7, 24.5 and 34.3 m, 1, 3,
5 and 7 times the first, each to within $1.3 \times  10^{-14} \mathrm{m}$.
:::

### Why it must be so

Galileo weighed two candidates for "uniform acceleration": speed growing in proportion to the time, and speed growing in
proportion to the distance fallen. He refuted the second (*Two New Sciences*, Third Day). With speed in proportion to
distance, a body would cover twice a distance from rest in the same time as the distance itself. That is an
instantaneous motion. In modern terms, the second candidate is the law

$$ \mathrm{d}x/\mathrm{d}t = k x, $$ {#eq:proportional}

whose solutions are $x(t) = x(0) e^{kt}$. A body at rest at the start has $x(0) = 0$, and then $x = 0$ for all time: it
never starts. No other solution leaves zero, since kx is Lipschitz in $x$, $|kx - ky| \le |k| |x - y|$. A Lipschitz law
has one solution through each start (the Picard–Lindelöf theorem). Speed in proportion to time has no such trap.

His rolling balls on inclines, timed by the weight of water from a vessel, gave distances as the squares of the times.
The true law does make speed a function of distance, by {{ref:eq:timeless}}: $v = \sqrt{2ax}$ from rest. That law can
start because $\sqrt{x}$ has no Lipschitz bound at zero. From $x = 0$, the law $\mathrm{d}x/\mathrm{d}t = \sqrt{2ax}$
has a second solution beside $x = 0$: namely $x = \frac{1}{2}at^2$, the fall itself, since then
$\mathrm{d}x/\mathrm{d}t = at = \sqrt{2a \times \frac{1}{2}at^2}$. Galileo's argument rules out a speed in proportion to
the distance, and leaves the square root standing.

[A speed in proportion to the distance](preset:SPEED_PROPORTIONAL_TO_DISTANCE) runs the rule put by Sagredo in the
dialogue. It runs the rule as a body whose velocity is k x (A0.45). With $k = 1/\mathrm{s}$, a ball let go from rest at
0 m stays at 0 m, a range of radius zero, for all 3 s. A ball nudged 1 mm reaches 20.0555 mm, its range 20.0253 to
20.0856 mm holding $e^3$ mm = 20.0855 mm.

A ball under Galileo's $1 \mathrm{m}/\mathrm{s}^2$ is at 4.4985 ± 0.0015 m.

### The numbers

[Heights as the squares of the times](preset:TIMES_SQUARED) drops balls from 4.9, 19.6 and 44.1 m under the Earth's pull
at its surface, $9.820223 \mathrm{m}/\mathrm{s}^2$. They land at 0.999, 1.998 and 2.997 s, each event validated.
[Distances as the odd numbers](preset:ODD_NUMBERS) reads one ball's fall in its first four seconds: 4.91, 14.73, 24.55
and 34.37 m, as 1 : 3 : 5 : 7. [Galileo's folio 107v, in punti](preset:GALILEOS_FOLIO_107V) runs his own table: eight
distances, 32 to 2104 punti, a ball rolled in eight equal beats.

The fit to all eight gives $k = 2 \Sigma d n^2 / \Sigma n^4 = 65.9366$ punti per beat squared. With Drake's punto of
0.94 mm and beat of 0.55 s, the ball passes each of the folio's distances within 0.015 beats of a whole beat. The
folio's power of the time, $2.0141 \pm 0.0036$, is in tension with 2 at $3.9\sigma$, on its first row alone.
[Ball dropped from 20 m](preset:BALL_DROP), the spec's first scenario, lands at the calculator's 2.01823 s. Stepped
every millisecond on the planet's pull, the scene notices the landing at 2.019 s, in a window from 2.018 to 2.020 s,
with $v = -19.8269 \mathrm{m}/\mathrm{s}$.

### Where it holds

A constant acceleration is a model. Near a planet the pull varies with height. It changes by about 2h/R of itself over a
height h on a planet of radius R. Over a 490 m fall on the Earth that is 154 parts per million (Tier 5, A5.21). Tier 0
gives the acceleration outright and asks nothing about its cause. Why it is the same for every falling body is Tier 2's
question.

## 3. A ship that cannot feel its motion: Galileo's relativity

In 1632 Galileo asked his reader to shut himself below decks in a large ship with some flies, butterflies and a bowl of
fish. The reader should watch them while the ship stands still, and again while it moves at any steady speed, without
rocking. Nothing in the cabin would change. The fish swim to every side alike.

A drop falls into the vessel beneath it.
A friend throws things no harder in one direction than the other. No experiment inside a smoothly moving ship tells that
it moves. This is the *principle of relativity*, Galileo's form of it.

### Why it must be so

Describe the same motions from the quay and from the ship. If the ship moves at a steady u along the line, a place x on
the quay is a place $x'$ on the deck. The two keep one clock:

$$ x' = x - u t, t' = t. $$ {#eq:galilean}

Differentiating once and twice about the one time:

$$ v' = v - u, a' = a. $$ {#eq:galilean-rates}

Velocities add (and subtract): a mouse running at 2 m/s along a deck that moves at 5 m/s moves at 7 m/s along the quay.
Accelerations are the same in both. Any statement about where bodies are relative to each other,
$x_1 - x_2 = x_1' - x_2'$, is the same in both. The moment at which two bodies meet is also the same. So a law of motion
that speaks only of accelerations and relative places reads the same on the deck as on the quay. No observation can tell
them apart.

### The numbers

[A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK) runs one chase twice. On the quay a cat starts from rest at
$1 \mathrm{m}/\mathrm{s}^2$ after a mouse running at 2 m/s. They are level when $\frac{1}{2}t^2 = 2t$, at 4 s and 8 m.
On a deck moving at 5 m/s the same chase, seen from the quay, has the cat at $5t + \frac{1}{2}t^2$ and the mouse at 7t.
The 5t cancels, and they are level at 4 s again, 28 m along the quay. At 2 s the sandbox reads the deck cat at 11.99 ±
0.01 m and the mast at 10 m: 1.99 m along the deck, the quay cat's 1.99 ± 0.01 m exactly. The check validates both
meetings in one window, 3.99 to 4.03 s, holding 4 s.

::: figure chase
{{svg:tier0.chase_two_frames}}
One chase in two frames. Left, seen from the quay: the deck's places, each a fixed $x'$,
are the grey lines leaning at the deck's 5 m/s. Its mast is the dashed one. The cat runs $x = 5t + \frac{1}{2}t^2$ and
the mouse 7t. Right, the same two motions seen from the deck. The engine works out $x' = x - 5t$ place by place, giving
$\frac{1}{2}t^2$ and 2t, the chase on the quay exactly. The meeting is one event in both frames, at 4 s: 28 m along the
quay, 8 m along the deck.
:::

::: figure frames
{{applet:tier0.frames}}
The chase from a deck at any speed. Set the deck's speed u and choose the frame, then play the
chase or move the time. The meeting's moment is a root of the two motions' difference, $\frac{1}{2}t^2 - 2t = 0$, found
by the calculator's own root-finder with its range. It agrees with 4 s at every u, since u cancels from the difference.
The place of the meeting on the quay, 4u + 8 m, depends on u. Its place on the deck, 8 m, does not.
:::

### What breaks without it

Suppose velocities did not add, and the deck mouse ran at 2 m/s along the quay as well as along the deck. Then the mast,
at 5 m/s, would leave it behind at 3 m/s. The deck's chase would differ from the quay's: a sailor could measure the
ship's speed by racing a mouse. The ship would carry a velocity that every experiment on board could read.

### Where it holds

Velocities add without limit only while every speed is far below the speed of light. Tier 13b replaces the sum by
$(u + v)/(1 + uv/c^2)$; at the deck's speeds the correction,
$uv/c^2 = 7 \times  5/(3 \times  10^8)^2 = 3.9 \times  10^{-16}$, lies below the last digit binary64 keeps. The one
clock of the scene (A0.22) is the spec's assumption A4, absolute simultaneity: every event has one time for every
observer. Tier 13b gives each body its own clock.

## 4. A shared acceleration cannot be seen

The relativity of Section 3 concerns a steady velocity. On a line, a shared acceleration drops out of every relative
motion too. Two bodies given one acceleration a have positions $x_1 = x_{10} + v_{10}t + \frac{1}{2}at^2$ and
$x_2 = x_{20} + v_{20}t + \frac{1}{2}at^2$, and their gap,

$$ x_1 - x_2 = (x_{10} - x_{20}) + (v_{10} - v_{20}) t, $$ {#eq:gap}

has no acceleration in it at all: each sees the other move at a steady velocity.

### The numbers

[One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS) drops a ball from 20 m. The hand throws a second ball
up at 20 m/s, on the Earth, the Moon and Jupiter. The accelerations are −9.82, −1.62 and
$-24.79 \mathrm{m}/\mathrm{s}^2$.

Their gap is 20 − 20t metres on every world, 10.000 m at 0.5 s on all three. All three
meetings come at 1 s, each validated in a window holding the calculator's 1 s. Only the place differs: 15.09, 19.19 and
7.607 m up, 20 − ½g in each case. [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN) is the same scene
on the Earth alone. It steps every 0.1 ms. Both balls run high by one Euler lag, so their gap is exact.

::: figure worlds
{{svg:tier0.three_worlds}}
One meeting on three worlds. Left: the dropped ball (solid) and the thrown one (dashed) on
the Earth, the Moon and Jupiter, from the calculator. Each pair meets at 1 s, at 15.09, 19.19 and 7.607 m. Right: the
dropped ball's height less the thrown one's, worked out by the engine on each world. The three lines lie on one
another, 20 m − (20 m/s) t, as {{ref:eq:gap}} says. The pull of each world drops out of the gap.
:::

### What it opens

The scene does not say why the dropped and the thrown ball share an acceleration: each is given it (A0.14). If the two
balls of a world had different accelerations, the meeting would move. Give the Moon's dropped ball the Earth's
$9.82 \mathrm{m}/\mathrm{s}^2$, and the pair meets at 0.85146 s, the root of $20 - 20t - 4.0979t^2 = 0$. The other ball
keeps the Moon's $1.62422 \mathrm{m}/\mathrm{s}^2$ from its record.

Nature never does this for falling bodies. That is
an experimental fact, which Tier 2 states as the equality of the mass a pull acts on and the mass that resists it. Out
of that equality grows Einstein's falling elevator, in which a released apple floats beside its passenger. From within,
no passenger can see a shared acceleration.

## 5. How a run of steps can be certain

The simulation moves each body by forward Euler, one step of length dt at a time. The place moves first, at the velocity
the step began with:

x ← x + v dt,  v ← v + a dt.  {#eq:euler}

Under a constant acceleration the true motion over one step is {{ref:eq:position}} with $t = \mathrm{d}t$: the body
moves by $v \mathrm{d}t + \frac{1}{2}a \mathrm{d}t^2$. Its velocity grows by a dt. Euler's velocity update is exact, and
its position misses by exactly

$\frac{1}{2} a \mathrm{d}t^2$  {#eq:truncation}

each step. After n steps, at $t_n = n \mathrm{d}t$, the velocities Euler moved at were $v_0 + a k \mathrm{d}t$ for
$k = 0, 1, \ldots, n - 1$, and its places add them up. Since

$$
0 + 1 + \ldots  + (n - 1) = n(n - 1)/2,
$$

$$ x_n = x_0 + \Sigma_{k=0}^{n-1} (v_0 + a k \mathrm{d}t) \mathrm{d}t = x_0 + v_0t_n + \frac{1}{2}at_n^2 -
\frac{1}{2}at_n \mathrm{d}t. $$ {#eq:euler-n}

Beside {{ref:eq:position}}, Euler's position lags the true one by ½ a t dt. The lag is in proportion to dt, which makes
forward Euler a first-order method (MIT 18.03, Lecture 2).

The engine does not hide this. Each step declares the $\frac{1}{2}|a| \mathrm{d}t^2$ it leaves out, adding it to the
position's range, so that the range still holds the true motion (A0.16). Every arithmetic operation counts its own
rounding (A0.8). After every step the scene checks each body against the calculator and stops the run with a
`ValidationError` if their ranges fail to overlap (A0.29).

::: figure drop
{{svg:tier0.ball_drop_euler}}
The dropped ball of *Halving the time step*, stepped every 0.1 s. Left: the calculator's
parabola (pink) and Euler's place (blue) at every step. Shading shows each step's declared range, ½ g t dt at time t. G
is the Earth's surface pull, 9.82022 m/s². Euler runs high, and the band's lower edge rides on the parabola: the
declared error is the true error. Right, the landing enlarged: the height's range at each step from 1.8 s, 0.884 m
either side at 1.8 s. The proven window of the landing, 2.0 to 2.2 s, shaded, holds the calculator's moment, 2.01822 s.
:::

### The numbers

[Car accelerating from rest](preset:CAR_FROM_REST) reads 99.990 ± 0.010 m at 10 s under $2 \mathrm{m}/\mathrm{s}^2$,
stepped every millisecond, against the calculator's 100 m: Euler's lag,
$\frac{1}{2} \times  2 \times  10 \times  0.001 = 0.010 \mathrm{m}$, is the declared radius exactly.
[Euler's error, step by step](preset:EULER_ERROR_GROWS) draws the error in the Error tab and compares four step sizes.
At 10 s the error is −1, −0.5, −0.1 and −0.01 m for $\mathrm{d}t = 0.1, 0.05, 0.01$ and 0.001 s, in proportion to dt.
[Halving the time step](preset:HALVING_THE_STEP) moves the dropped ball's noticed landing from 2.10 s to 2.05 s. Both
windows hold the calculator's 2.0182 s.

::: figure first-order
{{svg:tier0.euler_first_order}}
Forward Euler is first order. The simulation takes the car from rest at
$2 \mathrm{m}/\mathrm{s}^2$ to 10 s, at nine step sizes from 0.5 s to 1 ms. On logarithmic axes, the error at 10 s
(dots) against dt lies on the line $\frac{1}{2} a t \mathrm{d}t = (10 \mathrm{m}/\mathrm{s}) \times  \mathrm{d}t$. It
has slope one, running from −5 m at $\mathrm{d}t = 0.5 \mathrm{s}$ to −0.01 m at 1 ms. The rings show the radius the
steps declared, which equals the error's size at every dt. Under a constant acceleration the error reaches Euler's
bound.
:::

::: figure euler-dt
{{applet:tier0.euler_dt}}
Euler's error, at the step size you choose. The port of the engine's forward Euler steps the
car from rest to 10 s, and checks each step against the calculator. Left: the error at every step, a line falling as ½ a
t dt. The declared range around it, whose upper edge is the calculator itself. Right: the error at 10 s for all nine
step sizes, the one chosen in pink. Halve dt and the error halves: error ÷ dt stays 10 m/s. Untick the declaration and
the very first step fails its check.
:::

A clock is a run of steps too. Its arithmetic carries the same risk. The Patriot battery at Dhahran counted tenths of a
second and held 1/10 in a register of 23 binary places, $\lfloor 2^{23}/10 \rfloor/2^{23} = 0.1 \times (1 - 2^{-20})$ s
(A0.44). Each tick lost $0.1 \times  2^{-20} = 9.54 \times  10^{-8} \mathrm{s}$, and after n ticks the register's time
lagged by $n \times  0.1 \times  2^{-20} \mathrm{s}$, with no range that shows the lag.

[The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK) keeps such a register beside the exact clock (A0.46). After 1, 8,
20, 48, 72 and 100 hours it lags 0.00343, 0.0274658, 0.0686646, 0.164795, 0.247192 and 0.343323 s. Each of these matches
a row of the GAO's Appendix II (0.0034 to 0.3433 s) to the digit printed. A Scud at the report's 3750 mph covers 575.5 m
in the last of these. The engine's clock computes $t = n \mathrm{d}t$ as a product with a range, and carries
$\pm  4.5 \times  10^{-11} \mathrm{s}$ after a hundred hours of tenths.

A run of steps also places an event in time with a proof. The scene notices the landing at the end of the first step
whose nominal height is below zero (A0.27). Motion is continuous. The true landing lies after the last step boundary at
which the height's whole range is above zero. It lies before the first at which the range is all below (A0.21, A0.28).
That stretch is the event's window.

Stepped every 0.05 s, the dropped ball is surely above the ground at 2.00 s, its range
from 0.36 to 1.34 m. At 2.05 s its range, −0.63 to 0.37 m, holds zero.

At 2.10 s it is surely below. The window runs from 2.00 to 2.10 s and holds the calculator's 2.0182 s. So the check
validates the landing (A0.30).

::: figure window
{{svg:tier0.event_window}}
How a landing's window is proven. The dropped ball steps every 0.05 s near the ground. The
chart shows its height's range at each step boundary. Blue marks a whole range on one side of zero; amber marks a range
that holds zero. The window runs from the last boundary surely above, 2.00 s, to the first surely below, 2.10 s. A copy
of the scene ran ahead to find it, and it holds the calculator's 2.01822 s (pink).
:::

### What breaks without it

A test takes Euler's declared error out of the step and runs the dropped ball. The very first step fails its check. The
simulated range and the calculator's no longer overlap (`tests/test_simulation_scene.py`,
`test_every_step_checks_every_body_against_the_calculator`). {{ref:fig:euler-dt}} shows the same failure for the car.
After one step Euler's place is 0 m exactly, with no range. The calculator's is $\frac{1}{2} a \mathrm{d}t^2$, 0.01 m at
$\mathrm{d}t = 0.1 \mathrm{s}$. Without the declaration the run would still print numbers, each wrong by up to ½ a t dt
and each claiming more than it knows.

## 6. Where the line ends

Tier 0's model has edges, and each is the reason a later tier exists.

- One axis. A ball thrown at 20 m/s and 45° has a position along the ground and one up at once; a single number cannot
  hold both. That is the trigger to leave, and Tier 1's vectors answer it.
- Given accelerations. Nothing in a body says why it accelerates, or why every falling body accelerates alike (A0.14).
  Tier 2 gives bodies a mass and motion a cause.
- Points that pass through each other. A body has no size, and the ground at $x = 0$ stops nothing: a braking car, its
  $-6 \mathrm{m}/\mathrm{s}^2$ still acting, reverses after it stops (A0.31). Collisions are Tier 4's and Tier 7's.
- Absolute time, and velocities without limit. One clock for every body, and velocities that add at any size: Tier 13b
  replaces both.

The rest of these notes is reference. It covers the scope, the mathematics in full, the simulation and the assumptions.
It also covers the measured results and what the tier leaves out. It covers the departures from the spec, the trigger to
leave, the concepts and their code, and the literature.

## Reference

### Scope

#### In

Bodies on one straight line, any number of them. Each has a position x (m), a velocity v (m/s) and an acceleration a
(m/s²). One clock moves them all together. An acceleration stays constant through every step, and it may change between
steps: at the start, by hand mid-run, or at a scheduled moment.

The questions Tier 0 answers: where a body is at a time.
When it reaches a place. When it reaches a velocity (a stop, a top). When two bodies meet.

Forbidden at this tier (spec, Tier 0). `Vector`; force; mass; energy. Any second or third axis. Any integrator but
forward Euler. `tests/test_architecture.py` keeps every later tier's concepts out of the names in `mathematics/`,
`physics/` and `simulation/`. It also blocks imports of later tiers, and keeps the engine on the `math` module alone.

#### Trigger to leave

A thrown ball has two positions at once, one along the ground and one up. One number cannot hold both (see *The trigger
to leave*).

### The mathematics

#### Quantities: units and error ranges

Every physical number is a `Quantity`: a nominal value in SI units, its dimension and a radius $r \ge  0$. The radius is
a proof: the exact value the number stands for lies in [value − r, value + r], the number's range.

##### Dimensions

Tier 0 names two base dimensions, length and time. A dimension is a pair of integer exponents, printed as its SI unit
(m, s, m/s, m/s², 1). The engine refuses to add, subtract or compare quantities of different dimensions
(`DimensionError`). It rejects 20 m + 2 s, and also `float()` of a length and the square root of a length. Each physical
role needs its dimension at its door (`require`).

##### A dimension is not a unit

The check compares dimensions and not scales. A pound-force second and a newton second are both impulses, of dimension
kg m/s once Tier 2 adds mass. The check passes their sum, and refuses a length added to either. The engine's sum 1 lbf s
+ 1 N s = 5.44822 kg m/s is correct, since each quantity holds its value in SI. The check passes as readily the wrong
sum of bare figures. A 1 written in lbf s, read as 1 N s and added to another 1 N s, makes 2 N s where 5.44822 N s is
the intended value. Both sums are impulses.

The two units differ in scale. The pound-force is the weight of one pound under standard gravity,
$1 \mathrm{lbf} = 0.45359237 \mathrm{kg} \times  9.80665 \mathrm{m}/\mathrm{s}^2 = 4.4482216152605 \mathrm{N}$, both
factors exact by definition (NIST SP 811). On 23 September 1999 the Mars Climate Orbiter failed: a ground program wrote
the impulses of its thruster firings in lbf s, the interface named N s. The navigation read each at 1/4.448 of its size.

The board printed the factor as 4.45. It reconstructed the first periapsis at 57 km. The 226 km was the aim, and 80 km
the lowest the craft could survive. (Mishap Investigation Board 1999, pp. 13 and 14; printed without uncertainties, so
each stands as a statement). [Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER) runs the mix on
two craft that take the same file figures. After four firings their velocities stand as 4.44822 to 1.

The dimension check (A0.5) passed every thrust. A unit's scale catches such a mix. A dimension cannot: a figure carries
the unit of its notation. It enters a value in SI only through a conversion set out in full, as the punto and the
pound-force do in these presets.

##### Error ranges

The arithmetic is IEEE 754 binary64, rounding to nearest, ties to even, checked when the engine loads. For a sum the
exact rounding error e comes from Knuth's TwoSum ($s + e = a + b$ exactly). For a product from Dekker's TwoProduct
($p + e = ab$ exactly, for operands between $2^{-450}$ and $2^{450}$). A quotient and a square root are exact when the
result times the divisor, or squared, gives the operand back exactly. Otherwise their error is at most half a unit in
the last place. The operands' radii spread through:

- a ± b: $r = |e| + r_a + r_b$
- a·b: $r = |e| + |a|\cdot{}r_b + |b|\cdot{}r_a + r_a\cdot{}r_b$
- a/b: $r = |e| + (|b|\cdot{}r_a + |a|\cdot{}r_b) / (|b|\cdot (|b| - r_b))$, refused (`IndeterminateError`) when
  $|b| \le  r_b$
- $\sqrt{a}$: $r = |e| + r_a/\sqrt{a}$, refused when a's range reaches below zero

Every radius formula rounds upward. The engine multiplies its result by $1 + 2^{-50}$ and moves it to the next float up.
An absolute floor of $2^{-1072}$ applies to terms below the normal range. An operation that loses nothing keeps radius 0
(20 m × 1, 2 s + 2 s, $\sqrt{16 \mathrm{m}^2}$). A seeded test checks 3000 random operations across sixty orders of
magnitude against exact rationals: every range holds every exact combination of its operands' range ends. No radius
exceeds the exact spread by more than two units in the last place.

##### Agreement

Physical quantities are never compared with `==`, which raises. Two quantities agree when their ranges overlap
(`agrees`). A phenomenon passes validation exactly then. A decimal meant exactly enters through `decimal("14.7", unit)`.
Its range is the gap to its binary value: zero when binary holds it, as it holds 20 or 0.5. A measured figure enters
through `quoted("2.02", unit)`, standing for 2.015 to 2.025.

A moment known only to lie between two others is `between(a, b)`. One number is one number: a quantity less itself is
exactly zero. The same decimal written twice is one quantity (A0.20). Without that, two bodies given
$-9.8 \mathrm{m}/\mathrm{s}^2$ would differ in acceleration by $0 \pm  1.8 \times  10^{-15} \mathrm{m}/\mathrm{s}^2$.
The calculator could not tell their gap's motion from a parabola.

The engine, run during the writing of this chapter: the decimal 0.1 s carries the gap to its binary value. The engine
refuses to add a length and a time. A product's range counts its rounding. The engine refuses == between two quantities.
Three tenths of a second agree with 0.3 s although binary64 holds neither exactly. A measured figure stands for half a
unit of its last digit either side.

{{session}}
>>> from mathematics.quantity import *
>>> decimal("0.1", SECOND)
>>> decimal("20", METRE) + decimal("2", SECOND)
>>> decimal("9.8", METRE_PER_SECOND_SQUARED) * decimal("2", SECOND)
>>> decimal("0.1", SECOND) * 3.0 == decimal("0.3", SECOND)
>>> agrees(decimal("0.1", SECOND) * 3.0, decimal("0.3", SECOND))
>>> quoted("2.02", SECOND)
{{/session}}

##### Why the radius formulas round upward

A radius is a proof only if the number written for it is at or above the exact value of its formula. A formula computed
in binary64 rounds at every operation. So one function, `_up`, rounds upward every radius formula built from sums and
products of nonnegative floats. The proof that it is enough follows.

(Since F12b to F12d, the sign of the exact error of
TwoSum and TwoProduct gives the rounding direction. Each end of a sum, product, quotient, square root, hull and widening
rounds outward directly. The radius comes from the ends. `_up` serves the radius formulas that remain, in `quoted`, in
the metric of Tier 1 and in the later tiers' functions.)

The number of roundings each operation's formula carries, which is what the proof counts:

| Operation | Roundings in its radius formula | Where it ends |
|---|---|---|
| a ± b | 2 | under the last `_up` |
| a·b | 6 | under the last `_up` |
| a/b (after F1) | 2 | under the last `_up`; the numerator and denominator are rounded outward before the division |
| $\sqrt{a}$ | 2 | under the last `_up` |
| between(a, b) | 1 | the midpoint's halving; the ends are the stored ends since F12d |
| $\mathrm{widened}_{\mathrm{by}}(r)$ | 1 | the sum of the radius and the bound |

In the normal range: let $R \ge  0$ be the exact value of a formula of nonnegative floats built from + and ×. Let x be
its value, computed with k roundings to nearest. We assume no result lies below $2^{-1022}$. Rounding to nearest gives y
≤ fl(y)(1 + u), u = 2⁻⁵³ (Higham 2002, *Accuracy and Stability of Numerical Algorithms*, 2nd ed., eq. 2.5).

By induction over the formula, $R \le  x(1 + u)^k$. Each term of a sum or product is at most its computed value times
$(1 + u)^i$. So the whole is at most the rounded result times (1 + u) to the total count. Now `_up(x)` is the float
above fl(fl(x·G) + T), with $G = 1 + 8u$ and $T = 2^{-1072}$. Let $z = fl(x\cdot{}G) \ge  x\cdot{}G/(1 + u)$.

When T is below half an ulp of $z$, $fl(z + T) = z$. The step up adds $\mathrm{ulp}(z) \ge  u\cdot{}z$, so `_up(x)`
$\ge  z(1 + u) \ge  x\cdot{}G$. Since $(1 + u)^7 \le 1 + 7u + 22u^2 < 1 + 8u = G$, `_up(x)` ≥ x(1 + u)⁷ ≥ R for k ≤ 7.
For k = 8, (1 + u)⁸ = 1 + 8u + 28u² + … > G and the inequality fails: seven is the count this proof gives.

Below the normal range: A sum or difference whose result is subnormal is exact. A product whose result is subnormal or
zero has an absolute error at most $2^{-1075}$. With $m \le  7$ such products whose errors feed sums only,
$R \le  (x + m\cdot 2^{-1075})(1 + u)^k$. Two cases for $z = fl(x\cdot{}G)$, by whether $T = 8\cdot 2^{-1075}$ is below
half an ulp of z, that is, whether $z \ge  2^{-1018}$.

- $z < 2^{-1018}$ (T at least half an ulp of z). Let $w = fl(z + T) \ge  z + T - \mathrm{ulp}(w)/2$. The float above w
  is w + ulp(w), so `_up(x)` $\ge  z + T + \mathrm{ulp}(w)/2$. And $z \ge  x\cdot{}G - \mathrm{ulp}(z)/2$, with
  $\mathrm{ulp}(w) \ge  \mathrm{ulp}(z)$ since $w \ge  z$. Hence `_up(x)` $\ge  x\cdot{}G + T$.

  Then `_up(x)` $- x(1 + u)^7 \ge  x(G - (1 + u)^7) + 8\cdot 2^{-1075} \ge  8\cdot 2^{-1075}$, and $8\cdot 2^{-1075}$
  exceeds $m\cdot 2^{-1075}(1 + u)^7$ for $m \le  7$, because $7(1 + u)^7 < 8$. The floor T alone covers the errors, at
  a subnormal z and at every binade up to $2^{-1018}$.
- $z \ge 2^{-1018}$ (T below half an ulp of z). The normal-range step gives `_up(x)` $\ge  x\cdot{}G$, and
  $x \ge  2^{-1018}(1 - 9u)$, so $x(G - (1 + u)^7) \ge  x\cdot{}u(1 - 22u) \ge  16\cdot 2^{-1075}(1 - 31u)$, which
  covers $7\cdot 2^{-1075}(1 + u)^7$.

The proof the audit's sprint F10 gave chained the first case through `fl(z + T) + ulp ≥ z + T`, which at a subnormal z
leaves $T - \mathrm{ulp}(z)/2 = 7\cdot 2^{-1075}$ against a need of $8\cdot 2^{-1075}(1 - 22u)$. The extra half ulp of w
that the step up supplies, used above, closes it. A check in exact rationals over 203 146 values of x found `_up(x)`
$\ge  (x + 7\cdot 2^{-1075})(1 + u)^7$ every time. The values are every binade from $2^{-1074}$ to $2^{-1000}$ at its
ends, 200 000 random normal and subnormal values, and the first 3 000 subnormals. A subnormal error that is later
divided by a number below 1 is outside this proof. The engine rounds the quotient's spread outward before its division,
for that reason (F1).

#### Kinematics in closed form: the calculator

Velocity is the rate of change of position, and acceleration of velocity: v = dx/dt, a = dv/dt (the derivative as a
rate, MIT 18.01 Lecture 1). With a constant, integrating twice from $t = 0$:

- $v(t) = v_0 + a\cdot{}t$
- $x(t) = x_0 + v_0\cdot{}t + \frac{1}{2}\cdot{}a\cdot{}t^2$
- eliminating t: $v^2 = v_0^2 + 2a(x - x_0)$

When does a body reach x? At the roots of $\frac{1}{2}\cdot{}a\cdot{}t^2 + v_0\cdot{}t + (x_0 - x) = 0$, a quadratic
$p\cdot{}t^2 + q\cdot{}t + r$ with $p = \frac{1}{2}\cdot{}a, q = v_0$ and $r = x_0 - x$. The calculator computes the
roots without subtracting nearly equal numbers: with $k = -\frac{1}{2}(q + \mathrm{sign}(q)\cdot \sqrt{q^2 - 4pr})$, the
roots are k/p and r/k. Both roots come back, negative ones included. The ledge throw's −1 s root is when a ball on
the same arc would have left the ground.

A discriminant whose range holds zero gives one root whose range covers both roots it might be. If an acceleration's
range holds zero, the motion is surely neither a parabola nor a line, and the calculator refuses it. A body resting at x
for all time never arrives there, so no root is given (A0.19). The same formula applied to the difference of two motions
gives their meetings. A stop is $t = (v - v_0)/a$.

The calculator never moves anything (A0.18).

#### Forward Euler and its declared error

`Particle1D.step(dt)` is forward Euler, x ← x + v·dt then v ← v + a·dt, for a surely positive dt. Over one step of
constant acceleration the exact motion moves the position by
$v\cdot \mathrm{d}t + \frac{1}{2}\cdot{}a\cdot \mathrm{d}t^2$. So Euler's position misses by exactly
$\frac{1}{2}\cdot{}a\cdot \mathrm{d}t^2$, and its velocity update is exact. The particle adds
$\frac{1}{2}\cdot |a|\cdot \mathrm{d}t^2$ to its position's range every step, and declares no truncation for the
velocity. By induction from the start, after n steps $(t = n\cdot \mathrm{d}t)$:

- $v_n = v_0 + a\cdot{}t$ exactly (rounding aside)
- $x_n = x_0 + v_0\cdot{}t + \frac{1}{2}\cdot{}a\cdot{}t^2 - \frac{1}{2}\cdot{}a\cdot{}t\cdot \mathrm{d}t$: Euler lags a
  body speeding up and leads one slowing down, by ½·|a|·t·dt
- The declared range grows by the same ½·|a|·t·dt. So under constant acceleration the bound is the true error, attained:
  the car from rest is at 99.990 m ± 0.010 m at 10 s. The calculator's 100 m lies at the range's edge

With the acceleration changed between steps, the error is $-\frac{1}{2}\cdot \mathrm{d}t^2\cdot \Sigma{}a_k$ and the
bound $\frac{1}{2}\cdot \mathrm{d}t^2\cdot \Sigma |a_k|$. Errors of opposite sign cancel; the bounds only add. The
trip's lag while accelerating and lead while braking cancel to 550.000 m, inside a declared ±0.2 m.

##### When a dropped ball is noticed landing

From height h under g, Euler's height is h − ½·g·t·(t − dt), zero at t*
$= (\mathrm{d}t + \sqrt{\mathrm{d}t^2 + 8h/g})/2 \approx  \sqrt{2h/g} + \mathrm{d}t/2$. The scene notices the landing at
the end of the first step at or after t*, within [t*, t* + dt). So the landing is always late, by between half a step
and one and a half steps.

##### Halving the step

The position error at a fixed time is proportional to dt: forward Euler is a first-order method (MIT 18.03 Lecture 2).
Tier 0 demonstrates and logs this. It does not fix it.

#### Proving an event's window

The simulation notices an event at the end of the step whose nominal values cross it (A0.27). The watched difference
starts on one side of zero. The true event lies after the last step boundary at which the difference was surely still on
that side. Here that side means its whole range above zero, or below it.

It lies before the first boundary at which the
difference is surely on the other side. That holds by continuity: a continuous function surely positive at one moment
and surely negative at a later one has a root between (A0.21). When the second boundary lies ahead, a copy of the scene
runs on to find it.

The scene itself does not move (A0.28). Within each step a body's velocity is linear, so over the window it stays within
the hull of its ranges at the step boundaries. Within each step its position is a parabola. So over the window it stays
within that hull widened by $|a|\cdot \mathrm{d}t^2/8$, the most a parabola strays from its chord over one step. The
check validates an event when the window holds the calculator's moment and every watched body's ranges hold the
calculator's states (A0.30).

#### Passages from the discrete to the continuous

Each passage the notes make from a discrete description to a continuous one has a criterion, a dimensionless number of
the run. A model error, as `discrete_to_continuous.md`, section 1, needs.

| Passage | Criterion | Model error left | Where it is declared |
| --- | --- | --- | --- |
| Forward Euler in a particle's step, a constant a | ½ \|a\| dt² / L, with L the length the answer is read in | ½ \|a\| dt² per step, exact for a constant a | A0.16, `Particle1D.step` |
| Forward Euler in the rate law, x' = k x | u = \|k dt\|, which must stay below ½ | \|x\| u² / (2 (1 − u)) per step | A0.45, `RateParticle1D.step` |
| The float's rounding | none: each end is rounded outward | zero: a rounded end is enclosed by its outward neighbour | A0.8, `Quantity` |
| Zeno's sum, its tail after n steps | r, the ratio of successive steps, \|r\| < 1 | T₀ rⁿ / (1 − r), the remainder of {{ref:eq:geometric}} | the race, {{ref:eq:geometric}} |

The register's cut is a passage of its own (A0.44). A tenth of a second, held in 23 binary places, is short by 0.1 ×
2⁻²⁰ s. The engine carries a range at each tick.

### The simulation

Three layers run in one direction: the engine (`mathematics/` and `physics/`) $\to$ `simulation/` $\to$ `viz/`. The
simulation computes no physics of its own: every motion is `Particle1D.step`, every reference value `closed_form`. The
sandbox never imports the engine: every number it shows comes from `simulation.readings`, with its unit and its range.
Every edit it makes is one of the `Scene`'s public calls (`tests/test_architecture.py`).

The scene (`simulation/scene.py`) holds the bodies on one clock, steps them together (A0.22, A0.23), and checks every
body against the calculator after every step. A break raises `ValidationError` (A0.29). A test that removes Euler's
declared error from the integrator is caught on the first step. The calculator follows the same history as the
simulation. It uses a phase of closed form per stretch of constant acceleration, re-anchored at each scheduled change
and each edit (A0.32). Watches ask for positions, velocities and meetings.

The simulation notices each event, proves it and validates it. Edits at the start set the start, later edits last until
Reset (A0.25). A hand-moved body crosses nothing (A0.36).

The readings (`simulation/readings.py`) include the snapshot (the spec's SimulationState, plain data, JSON-ready), event
rows. They also include a whole run as CSV, with the unit in every heading and every value beside its range and the
calculator's. They also give step-size comparisons and the assumptions held.

The presets (`simulation/presets/`), each built by the Scene's public calls alone, each with an explainer whose code
builds the very same scene:

1. [Ball dropped from 20 m](preset:BALL_DROP): the spec's first scenario
2. [Car accelerating from rest](preset:CAR_FROM_REST): the spec's second
3. [Halving the time step](preset:HALVING_THE_STEP): the spec's third
4. [Heights as the squares of the times](preset:TIMES_SQUARED)
5. [Distances as the odd numbers](preset:ODD_NUMBERS)
6. [Ball thrown straight up](preset:THROWN_UP)
7. [Ball thrown up from a ledge](preset:LEDGE_THROW)
8. [Car braking to a stop](preset:BRAKING_CAR)
9. [Cruising at constant velocity](preset:CRUISING)
10. [Police car and speeder](preset:CHASE)
11. [Two trains closing head-on](preset:HEAD_ON)
12. [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN)
13. [Rocket: burn, then coast](preset:ROCKET)
14. [Accelerate, cruise, brake](preset:TRIP)
15. [Euler's error, step by step](preset:EULER_ERROR_GROWS): the sandbox's Error tab draws forward Euler's error step by
    step (`readings.error_history`). It compares four step sizes.
16. [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE): Zeno's infinitely many steps, summed to 100/9 s
17. [A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK): the same chase on a moving ship and on the quay
18. [One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS): a shared acceleration drops out of a meeting
19. [The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK): a tenth of a second chopped to 23 binary places, beside the
    GAO's table
20. [Galileo's folio 107v, in punti](preset:GALILEOS_FOLIO_107V): the folio's eight distances, in his punti and beats
21. [A speed in proportion to the distance](preset:SPEED_PROPORTIONAL_TO_DISTANCE): the rate law $v = k x$, which never
    leaves rest
22. [A push added to gravity](preset:ADDED_ACCELERATION): a change adds $6 \mathrm{m}/\mathrm{s}^2$ to a ball's
    $-9.8 \mathrm{m}/\mathrm{s}^2$ at 3 s. The ball lands at 4.71 s, falling at 35.9 m/s

Between them they use every kind of watch, several bodies, scheduled changes and a stop at a time
(`tests/test_simulation_presets.py`).

The sandbox (`python3 -m viz`) shows:

- the track, drawn upright or across;
- graphs of x, v and a against time, with error bands, the calculator's curves dashed, event windows shaded, and
  tangents showing $v = \mathrm{d}x/\mathrm{d}t$ and $a = \mathrm{d}v/\mathrm{d}t$;
- the panels: Objects, Inspector, Watches, Readings, Events, Presets, Explainer, Compare, Assumptions;
- a time bar: step, play at any speed, run to the stop.

Built by hand in the sandbox, the dropped ball lands exactly as the preset's does (`tests/test_viz_sandbox.py`).

The lessons (`python3 -m viz.lessons`) set each tier's notes, this file for Tier 0, beside a live scene. The contents
list each tier's lesson with the tier's presets beneath it. Each preset named above is a link that loads it. The scene
is the sandbox's own window, its track, graphs, time bar, Explainer, Events, Compare and Readings. The panels that build
a scene by hand stay in the sandbox, which the lessons open on the scene shown. Each tier's notes link every preset of
that tier (`tests/test_lessons.py`).

### Assumptions

Every assumption is stated in code, beside the code that enforces it and the test that checks it. The enforcing code
cites the assumption back by its id. Tests fail if an entry names missing code or a missing test, or if the code does
not cite its entry. A test also fails if an entry is missing here.

The registries in `physics/assumptions/tier0.py` and
`simulation/assumptions.py` are authoritative. A1.1–A1.3 enter at Tier 1 and A5.1 at Tier 5. A2.1 (mass conserved apart
from energy), which the spec lists for Tiers 0–12, needs mass, so the registry places it at Tier 2.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A0.1 | One clock for everything | Time is a single universal scalar t, identical for every object: a particle keeps no clock of its own, and whoever steps it supplies the time step, so one clock can drive every particle at once. | `physics.kinematics.line_particle.Particle1D`, `physics.kinematics.line_particle.Particle1D.step` |
| A0.2 | Space and time are continuous | Positions, velocities, accelerations and times are finite real numbers; the one discreteness is the time step chosen to compute with. | `mathematics.quantity.Quantity.__init__`, `mathematics.quantity._make`, `physics.kinematics.line_particle.Particle1D.step`, `physics.kinematics.rate_law.RateParticle1D.step`, `mathematics.lattice.whole_cells` |
| A0.3 | The system is closed | The engine computes a particle's next state from its own position, velocity and acceleration and the time step. Nothing else enters. | `physics.kinematics.line_particle.Particle1D.step` |
| A0.4 | Motion is deterministic | The same start and the same steps give the same numbers, bit for bit. The engine runs on arithmetic alone, with nothing random and no hidden state. The one state the engine keeps between calls is the enforcement regime. Only a `with lifting(...)` block its caller writes sets it, and the block restores it when it ends; our universe holds outside every block. A run that no check refuses gives the same numbers, bit for bit, in either mode. | `physics.kinematics.line_particle.Particle1D.step` |
| A0.5 | Dimensions are checked | Every physical number carries its dimension, a product of powers of the base dimensions: length and time, Tier 0's, and mass, added when Tier 2 opened; quantities of different dimensions are never added, subtracted or compared, and each physical role requires its own dimension. | `mathematics.quantity._same_dimension`, `mathematics.quantity.require` |
| A0.6 | SI units | Values are held in SI units, metres, seconds and, from Tier 2, kilograms: a quantity's unit is the SI unit of its dimension, and no other unit exists to hold it in. | `mathematics.quantity.Dimension` |
| A0.7 | Binary64 arithmetic | Arithmetic is IEEE 754 binary64, rounding to nearest, ties to even, with gradual underflow; every error bound is proven for that arithmetic, which is checked when the engine loads. | `mathematics.quantity`, `mathematics.quantity._arithmetic_is_binary64` |
| A0.8 | Every range holds the truth | Every result's range holds the exact value of what it stands for. A quantity stores its nominal value, the number the simulation steps, and a proven lower and upper end: the exact value lies in [lower, upper], and so does the nominal value; the radius is derived from them, max(value - lower, upper - value) rounded upward. A sum's and a difference's ends are the sums of the operands' ends rounded outward by the sign of TwoSum's exact error. Every other operation finds a value and a radius and stores the ends value -/+ radius rounded outward: its rounding error is counted exactly where an error-free transformation applies and bounded by half an ulp where none does, or by 2**-1074 where the result is so small that half an ulp would itself round to zero; the operands' ranges are spread through, and every radius is rounded upward. | `mathematics.quantity._half_ulp`, `mathematics.quantity.Quantity.from_ends`, `mathematics.quantity.Quantity.radius`, `mathematics.quantity.Quantity.__add__`, `mathematics.quantity.Quantity.__mul__`, `mathematics.quantity.Quantity.__truediv__`, `mathematics.quantity.sqrt`, `mathematics.quantity._up`, `mathematics.quantity._make` |
| A0.9 | Validated by overlapping ranges | Physical quantities are never compared with ==. Two agree when their error ranges overlap, and a phenomenon passes validation only when its range overlaps the reference's. | `mathematics.quantity.Quantity.__eq__`, `mathematics.quantity.agrees` |
| A0.10 | Inputs mean what they say | A plain number is the binary64 value it is, exactly; an integer binary64 cannot hold is a range holding it, its nominal value the nearest float. A decimal meant exactly enters through decimal(), with the gap to its binary value as its range; a measured figure enters through quoted(), with half a unit of its last digit. The engine refuses text that is no decimal figure, whatever came before it. The functions of quantities (sqrt, agrees, between, widened_by) take a Quantity and refuse a plain number by name. | `mathematics.quantity._coerce`, `mathematics.quantity._quantity_argument`, `mathematics.quantity.decimal`, `mathematics.quantity.quoted`, `mathematics.quantity._power_of_ten`, `mathematics.quantity._parse_decimal` |
| A0.11 | No guessing | Where an error range is too wide to decide what an operation needs, the engine raises IndeterminateError. That covers a divisor that may be zero, a square root of what may be negative, an acceleration that may be zero, a discriminant that may be negative, and a comparison whose two ranges overlap. A comparison is true when every member of the first range stands in the relation to every member of the second, false when none does. | `mathematics.quantity.Quantity.__truediv__`, `mathematics.quantity.Quantity._decide`, `mathematics.quantity.sqrt`, `physics.kinematics.line_closed_form._real_roots`, `physics.kinematics.line_closed_form.time_at_velocity` |
| A0.12 | Quantities do not change | A quantity, once made, never changes; motion changes a particle by giving it new quantities. | `mathematics.quantity.Quantity.__setattr__` |
| A0.13 | A point on a line | A particle is a point on one straight line: a position, a velocity and an acceleration along it. Their signs give direction along the line, and nothing else: no size, no shape, no second axis. | `physics.kinematics.line_particle.Particle1D` |
| A0.14 | Falling does not depend on the body | How a particle accelerates is given outright. Nothing about what it is derives that. A particle carries no mass or any property that could make two bodies dropped together fall apart. That is Galileo's result, built in. | `physics.kinematics.line_particle.Particle1D` |
| A0.15 | Acceleration is constant through a step | A particle's acceleration holds from the start of a step to its end; it changes only between steps, and Euler's error bound is proven for exactly that. | `physics.kinematics.line_particle.Particle1D.step` |
| A0.16 | Forward Euler, its error declared | Forward Euler is Tier 0's one integrator: the position moves at the velocity the step began with, then the velocity gains a*dt. The code adds its truncation error, at most 0.5*|a|*dt**2 a step, to the position's range, and the position itself receives no correction. | `physics.kinematics.line_particle.Particle1D.step`, `mathematics.quantity.Quantity.widened_by` |
| A0.17 | Time steps forward | A time step must be surely positive: zero, negative, or possibly either, is refused. | `physics.kinematics.line_particle.Particle1D.step`, `physics.kinematics.rate_law.RateParticle1D.step` |
| A0.18 | The calculator is a reference | The closed forms never move a particle. They are the exact reference against which the stepped motion passes validation. | `physics.kinematics.line_closed_form` |
| A0.19 | Resting is not arriving | A body at rest at a place for all time has no moment of arriving there, and two bodies moving as one have no moment of meeting: the calculator gives none. | `physics.kinematics.line_closed_form._real_roots` |
| A0.20 | One number is one number | A quantity less itself is exactly zero, however wide its range; and a decimal is the same number each time it is written, so decimal() returns one quantity for it. Two bodies given -9.8 m/s^2 fall at one rate, their accelerations' difference exactly zero, a range of radius zero. | `mathematics.quantity.Quantity.__sub__`, `mathematics.quantity.decimal` |
| A0.21 | Continuity brackets every event | Motion is continuous. A body surely on one side of a place at one moment and surely on the other later has passed it in between. That bracket is the window against which the check validates an event. | `mathematics.quantity.between` |
| A0.22 | One clock per scene | A scene has one clock; each step advances it once and moves every body by the same time step at once, so every reading in the scene is taken at the same moment (the spec's A0.1, held by the scene). | `simulation.scene.Scene.step`, `simulation.scene.Scene.time` |
| A0.23 | Bodies never act on one another | Each body steps on its own particle, and no body's step reads another body. A body moves the same alone or in company (the spec's A0.3, held by the scene). | `simulation.scene.Scene.step` |
| A0.24 | Every run starts at t = 0 | A scene starts at t = 0, and Reset returns it there, every body at its start, every record cleared. | `simulation.scene.Scene.reset` |
| A0.25 | Edits at the start set the start | An edit of a body's position, velocity or acceleration at the start sets its start; an edit later changes its motion from that moment on, and Reset discards it. | `simulation.scene.Scene._edit` |
| A0.26 | Scheduled changes add to the acceleration and land on a step | A body's acceleration is its given acceleration plus the sum of its scheduled changes in force: a change adds from its moment, until its end if one is given, and takes effect at the first step boundary whose time range reaches its moment or its end, since acceleration holds through each step (A0.15); a moment already passed cannot be scheduled. Re-opened as re-opening 12. | `simulation.scene.Scene.schedule_acceleration`, `simulation.scene.Scene._apply_acceleration`, `simulation.scene.Scene._total_acceleration`, `simulation.scene.Scene._apply_due_changes` |
| A0.27 | Events are noticed at a step's end | The simulation notices an event at the end of the step whose nominal values cross it; starting exactly at the watched value is no event. The nominal comparison is a labelled estimate, named nominally_below, which proves nothing. | `simulation.scene.Scene._watch_step`, `mathematics.quantity.nominally_below` |
| A0.28 | Every event has a proven window | An event lies after the last boundary at which the watched difference was surely on the side it came from and before the first at which it was surely on the other; a copy of the scene runs ahead to find the second, and the scene itself does not move. | `simulation.scene.Scene._finish`, `simulation.scene.Scene._run_ahead` |
| A0.29 | Every step is checked | After every step, every body's simulated ranges must overlap the calculator's. If they do not, an error bound was broken, and the step raises ValidationError. | `simulation.scene.Scene._validate` |
| A0.30 | An event is validated by its window | An event is validated when its window holds the calculator's moment and every watched body's ranges over the window hold the calculator's states; it is refuted when they do not, and undetermined when the window or the moment is missing. | `simulation.scene.Scene._verdict` |
| A0.31 | Nothing stops a body | At Tier 0 bodies pass through every place and through one another: the ground at x = 0 is a place that stops no body, and two bodies may be at one place at once. | `simulation.scene.Scene.step` |
| A0.32 | The calculator follows the same history | The calculator's motion for a body starts from the body's start. It takes every edit and every change of acceleration at the moment the simulation does, in closed form. | `simulation.scene.Scene._begin_phase`, `simulation.scene.Scene._edit` |
| A0.33 | A run has a limit | run() steps to the scene's stop, a finite one: at its time limit, or after `RUN_STEP_LIMIT` steps, it stops and says the stop was not reached. | `simulation.scene.Scene.run` |
| A0.34 | Names and colours are not physics | A body's id, name and colour are authoring facts: they change nothing in its motion. | `simulation.scene.SceneObject`, `simulation.scene.Scene.set_name`, `simulation.scene.Scene.set_color` |
| A0.35 | A step size is a surely positive time | The scene's step size is a time and surely positive, as every time step is (A0.17). | `simulation.scene.Scene._checked_step_size` |
| A0.36 | A jump is no motion | Moving a body by hand, an edit of its position or velocity mid-run, is no motion: its watches start over from that moment, so the jump crosses nothing and no window reaches back across it. | `simulation.scene.Scene._refresh_watches` |
| A0.37 | What depends on a body leaves with it | Removing a body removes every watch, scheduled change and stop that depends on it. | `simulation.scene.Scene.remove_object` |
| A0.38 | Events pair in order | The check compares the k-th event the simulation notices for a watch with the k-th moment the calculator reaches for it. | `simulation.scene.Scene._run_ahead` |
| A0.39 | A refusal names the assumptions it enforces | When the scene refuses a call or a step fails its check, the assumptions behind it are read from the code that raised it, which cites them: the ids on the line nearest above the raise, kept to those the registry names that function as enforcing; where nothing is cited there, from the failures that caused it, and then from the innermost registered enforcer the failure passed through. The sandbox names them beside the reason and flags them in the Assumptions panel, with the moment. | `simulation.readings.assumptions_behind` |
| A0.40 | Measured figures keep their uncertainty; comparisons with them are statistical | A measured figure enters with its source and the standard uncertainty $\sigma$ its source states; a probable error is converted, $\sigma$ = PE / 0.6745. Its range spans $3\sigma$ either side. A theory's prediction agrees with it when some value the prediction allows lies within $3\sigma$, disagrees when every value lies beyond $5\sigma$, and is in tension between. Each verdict is statistical: a measurement proves no range. | `simulation.data.measured`, `simulation.data.compare`, `simulation.data.Measurement.range`, `simulation.readings.evidence` |
| A0.41 | Current is a base dimension, in amperes | Current is a base dimension beside length, time, mass and temperature, held in amperes. A coulomb is an ampere second, a volt $a \mathrm{kg} \mathrm{m}^2/(s^3 \mathrm{A}), a$ tesla $a \mathrm{kg}/(s^2 \mathrm{A})$, and a charge cannot be added to a time. Added when Tier 11 opened (re-opening 7). | `mathematics.quantity.Dimension.__init__` |
| A0.42 | Temperature is a base dimension, in kelvins | Temperature is a fifth base dimension beside length, time and mass, held in kelvins. The engine refuses to add a temperature to an energy. Boltzmann's constant, in joules per kelvin, turns one into the other. Added when Tier 12 opened (re-opening 6). | `mathematics.quantity.Dimension.__init__` |
| A0.43 | A scene's universe: an assumption bent is bent where it is enforced | A scene may bend an assumption its tier registers as bendable. The registry records our universe's rule, the parameter that bends it, and its allowed range. The bend is a value of that parameter within its allowed range, refused otherwise, and the code that enforces the assumption reads the scene's rule on the line of its check, a refusal there naming the assumption and the bend. A conservation law a bend withdraws is no longer promised, and our universe's value unbends it. Registered in `simulation/assumptions.py` as A0.41 and renumbered A0.43 (re-opening 10). | `simulation.universe.register_bend` |
| A0.44 | A register keeps a set count of binary places | A number held in a fixed-point register is cut toward zero after its binary places, exactly: 1/10 s in 23 places is $838860/2^{23} \mathrm{s}$, short by $0.1 \times  2^{-20} s. A$ range that spans a tick of the register is refused (re-opening 11). | `mathematics.register.chopped`, `mathematics.register.held` |
| A0.45 | A velocity may be given by place: the rate law $v = k x$ | A RateParticle1D's velocity is k x. Forward Euler steps it and declares $\vert{}x\vert  u^2/(2(1 - u)), u = \vert{}k\vert  \mathrm{d}t$, refused unless u < 1/2; its exact motion is x₀ e^{kt} (re-opening 11). | `physics.kinematics.rate_law.RateParticle1D.step` |
| A0.46 | A clock register counts whole ticks | A scene may keep its time as a count of ticks times the tick as a register holds it, beside its exact clock; its time and lag are readings, and a time that is no whole number of ticks is refused. | `simulation.history.HistoryMixin.register_ticks` |
| A0.47 | A body on a rate law moves by its law alone | A body whose velocity is k x lives on a line, is stepped on the one clock and checked against x₀ e^{kt}; it takes no given velocity or acceleration and no watch. | `simulation.history.HistoryMixin._refuse_rate_body` |
| A0.48 | A bare number leaves a quantity only when exact | A quantity of radius 0 converts to its value, which is its exact value (A0.8); a ranged quantity has no single number, and float() of it is refused: the exact value is any member of an interval of positive width, and one float would state one of them without proof. A caller that needs the nominal midpoint reads .value, and one that needs a proven bound reads .lower or .upper. | `mathematics.quantity.Quantity.__float__` |
| A0.49 | One named check for every refusal, on one thread | Every refusal goes through enforce(id, holds, message, error, lift=kind): the id travels in the message and on the exception, a condition the ranges cannot decide raises naming the id and A0.11 in every mode, and a check of kind HELD, or of an assumption the ledger does not lift, raises in every mode.

In creative mode, inside a `with lifting(ledger):` block, the engine records a liftable check that fails, and the run
goes on.


The engine runs on one thread: the regime is a module list, read by the thread that pushed it. So no module of engine/
or simulation/ starts another thread or process. Such a process would run a check outside the block. The exceptions are
the offline precomputation of simulation/neptune.py, which runs no Scene, and whose worker processes run in our
universe.

The lattice of a film of light (simulation/film_readings.light_frame), whose workers compute Lienard and
Wiechert's terms with c and k passed in. Only for a scene that bends no law outside a lifting block. The one thread
reads any other scene's lattice. | `mathematics.enforcement.enforce`, `mathematics.enforcement.lifting` |
| A0.50 | A body that lands stays where it landed | A body registered to come to rest at a watch's event (`rest BODY from WATCH`, `Scene.rest_when`) keeps, from that moment, the place the event's window proves, with no velocity and no acceleration, and the run goes on for the other bodies. It is the end of that body's flight at its landing, no contact force: a floor is Tier 7's (A7.1). A body with a mass is also taken out of every field's set (A5.15). | `simulation.scene.Scene.rest_when`, `simulation.scene.Scene._come_to_rest` |

### Measured and logged

Runs of the presets and their variations (each figure is also checked by a test):

| Run | Noticed at | Proven window | Calculator |
|---|---|---|---|
| Ball dropped from 20 m on the planet's pull, $\mathrm{d}t = 1 \mathrm{ms}$ | 2.019 s, at $-19.8269 \mathrm{m}/\mathrm{s}$ | 2.018 to 2.020 s | 2.01823 s (the engine's closed form for the pull), uniform field 2.01822 s, $-19.8194 \mathrm{m}/\mathrm{s}$ |
| Same, $\mathrm{d}t = 0.1 \mathrm{s}$ | 2.10 s | 2.0 to 2.2 s | same |
| Same, $\mathrm{d}t = 0.05 \mathrm{s}$ | 2.05 s | 2.0 to 2.1 s | same |
| Same, $\mathrm{d}t = 0.025 \mathrm{s}$ and $0.0125 \mathrm{s}$ | 2.05 s and 2.025 s | 2.00 to 2.05 s and 2.0125 to 2.0375 s | same |
| Car from rest, $2 \mathrm{m}/\mathrm{s}^2$, $10 \mathrm{s}$, $\mathrm{d}t = 1 \mathrm{ms}$ | $x = 99.99 \pm 0.011 \mathrm{m}$, $v = 20 \mathrm{m}/\mathrm{s}$ | | 100 m, 20 m/s |
| Thrown up at 14.7 m/s: top / back | 1.497 s / 2.995 s | 1.496 to 1.497 s (x 11.0022 to 11.0170 m) / 2.9929 to 2.9961 s | 1.49691 s at 11.0023 m / 2.99382 s |
| Police chase, $\mathrm{d}t = 0.01 \mathrm{s}$ | 20.01 s | 19.99 to 20.03 s (x 598.80 to 601.80 m) | 20 s at 600 m, 60 m/s |
| Rocket: top / down, $\mathrm{d}t = 0.01 \mathrm{s}$ | 30.37 s / 55.24 s | 30.360 to 30.370 s (x 3034.6 to 3038.6 m) / 55.219 to 55.261 s (x within ±8 m of the ground) | 30.36614 s at 3036.61 m / 55.23461 s at $-244.21 \mathrm{m}/\mathrm{s}$ |
| Trip, $\mathrm{d}t = 0.01 \mathrm{s}$ | 35.00 s at $x = 550.000 \mathrm{m}$ | 34.99 to 35.01 s (x 549.80 to 550.20 m) | 35 s at 550 m |
| Cruising at 5 m/s to $100 \mathrm{m}$, $\mathrm{d}t = 0.01 \mathrm{s}$ | 20.01 s (rounding alone left x a hair short at 20.00 s) | 19.99 to 20.01 s | 20 s |

Cost on this machine (2026-10-19, timed by timeit): a particle step about 22 µs, a calculator evaluation about 21 µs.
The heaviest preset (the ledge throw, 19 974 steps of 0.1 ms) runs to its stop in about 1.6 s of CPU. The rocket, 5 524
steps of 0.01 s, in about 0.44 s.

### Deliberately left out

- Vectors, a second axis, relative velocity as a named reading: Tier 1. The sandbox's lanes beside the line are drawing
  only and carry no axis, and the sandbox draws no velocity arrows.
- Mass, force, weight, gravity as a cause: Tier 2. The $-9.8 \mathrm{m}/\mathrm{s}^2$ is a given acceleration.
- Energy of any kind: Tier 3. Collision and contact: the ground is a place.
- Any integrator but forward Euler; any correction of its error. The simulation declares the error and logs the step's
  dependence; Tier 5 brings better methods.
- Interpolating an event's moment between steps: the window is what the steps prove.
- Events that trigger events. The scene schedules acceleration changes by time; a car that should stay stopped gets a
  scheduled change.
- Non-SI units carried as units. A quantity holds its dimension and its value in SI. A figure in another unit enters
  only through its conversion written out (the punto, 0.94 mm; the pound-force, 4.4482216 N). A dimension check cannot
  tell a pound-force second from a newton second, both impulses.

The Mars Climate Orbiter's impulses passed it at
  1/4.448 of their size ([Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER), Tier 2). What
  would catch such a mix is the unit carried with the value, its scale beside its dimension. A refusal of a figure whose
  unit is not the one the interface names.
- The spec's TelemetryRegistry, which opens at Tier 1; Tier 0's three readings need none.
- Scene files (UniverseBuilder has them): a scene is a preset's code, or built by hand in the sandbox.

### Departures from the spec

Each is stated here with its reason, per the operating instructions.

1. Units algebra and error ranges from Tier 0. The spec keeps units in names and docstrings and calls a units library "a
   later-tier-worthy abstraction nothing before Tier 9 needs". By the user's instruction, every number from Tier 0 on
   carries its dimension and a proven error range. The check validates phenomena by overlapping ranges.
2. Classes at Tier 0. The growth table lists "any class at all" as forbidden at Tier 0, and Tier 1 calls `Vector` "the
   first new class". But the Tier 0 section itself names `Particle1D` with a `step(dt)`, which needs a class.
   `Quantity`, `Dimension` and `Assumption` exist because the user asked for units, error ranges and stated assumptions
   from Tier 0.
3. Several bodies on one clock at Tier 0. The spec's Tier 4 calls its `World` "the first time more than one particle
   exists in the same simulation step". But one clock "identical for every object" (A0.1) first holds at Tier 0. And the
   user's instruction that every scenario a tier covers be simulatable includes Tier 0's catch-ups and meetings. The
   scene steps independent bodies, and no body acts on another (A0.23). Tier 4's World keeps its own trigger,
   interaction.
4. Acceleration changed between steps. "Constant acceleration" holds through every step (A0.15). Changes between steps,
   at the start, by hand or scheduled, give the multi-stage motions (rocket, trip) that are one-dimensional kinematics.
   Why an acceleration changes is Tier 2's question.
5. Readings at Tier 0. The spec opens telemetry at Tier 1. A first-class simulation at Tier 0 needs the snapshot
   (`readings.snapshot`, the spec's SimulationState) without the registry.
6. Test modules. The spec asks for one test module per tier. Tier 0 has one per cornerstone and concern, each
   scenario-named: physics, arithmetic, assumptions, notes and the trigger. The simulation and sandbox layers have
   modules of their own.
7. The sandbox. The spec lists matplotlib, pygame and pyglet for `viz/`. The sandbox uses PySide6, as UniverseBuilder
   does. It is stricter than the spec's "imports engine read-only": it never imports the engine.

### The trigger to leave

`tests/test_tier0_thrown_ball.py` asks Tier 0 for a ball thrown at 20 m/s, 45° up, to land 40.8 m away
$(R = v^2\cdot \sin  2\theta  / g)$. It uses Tier 0's vocabulary and fails with it: a `Particle1D` refuses a
position that is a pair of lengths. The test carries a strict expected-failure mark. Tier 0 is closed and `Particle1D`
never changes. So the test stays an expected failure, the record of what Tier 0 cannot do, and Tier 1 answers it in its
own vocabulary (`tests/test_tier1_projectile.py`).

Were it ever to pass, or to fail another way, the strict mark would turn that into a failure to look at. Two particles
on one clock could carry the two motions side by side. One runs along the ground at a steady speed, and one goes up and
down. That is Galileo's independence of the axes, which Tier 0 can run. But then no single object is the ball. Tier 1's
`Vector` makes one.

### Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| A quantity | a value in SI units with its dimension and a radius: the range value ± radius holds the exact value | `mathematics.quantity.Quantity` (engine) |
| Agreement | two ranges overlap; a phenomenon is validated when its range overlaps the reference's | `mathematics.quantity.agrees` (engine) |
| Velocity and acceleration | $v = \mathrm{d}x/\mathrm{d}t, a = \mathrm{d}v/\mathrm{d}t$, rates defined as limits | `physics.kinematics.line_particle.Particle1D` holds x, v, a (engine) |
| Uniformly accelerated motion | $x = x_0 + v_0t + \frac{1}{2}at^2$, $v = v_0 + at$, $v^2 = v_0^2 + 2a(x - x_0)$ | `physics.kinematics.line_closed_form` (engine); the calculator's phases, `Scene._begin_phase` (simulation) |
| When a body reaches a place | the roots of $\frac{1}{2}at^2 + v_0t + (x_0 - x) = 0$, computed without cancellation | `physics.kinematics.line_closed_form` (engine) |
| Forward Euler | x ← x + v dt, v ← v + a dt; $\frac{1}{2}\vert{}a\vert \mathrm{d}t^2$ declared each step | `physics.kinematics.line_particle.Particle1D.step` (engine) |
| One clock | every body stepped by the same dt at once (the spec's A4, absolute simultaneity) | `simulation.scene.Scene.step` (simulation) |
| A watch, an event, its window | a crossing noticed at a step's end, bracketed by continuity, validated against the calculator | `Scene.watch_position`, `watch_velocity`, `watch_meeting`, `Scene._finish` (simulation); the Events panel (sandbox) |
| The Galilean transformation | $x' = x$ − ut, $t' = t, v' = v - u, a' = a$: meetings the same in both frames | `CHASE_ON_A_MOVING_DECK` (preset) |
| A chopped register | 1/10 cut after 23 binary places, $0.1 \times (1 - 2^{-20})$ s; a lag of $n \times  0.1 \times  2^{-20} \mathrm{s}$ after n ticks | `mathematics.register.chopped` (engine); `Scene.set_clock_register`, `register_lag` (simulation); `PATRIOT_CLOCK` (preset) |
| A velocity given by place | dx/dt = k x, x = x₀ e^{kt}; Euler's step declares $\vert{}x\vert  u^2/(2(1 - u)), u = \vert{}k\vert  \mathrm{d}t$ | `physics.kinematics.rate_law.RateParticle1D` (engine); `Scene.add_rate_object` (simulation); `SPEED_PROPORTIONAL_TO_DISTANCE` (preset) |
| A convergent series | Zeno's steps $10, 1, 0.1, \ldots  s$ summing to 100/9 s | `ACHILLES_AND_THE_TORTOISE` (preset) |
| The readings | the snapshot, events, a run as CSV | `simulation.readings` (simulation); the Readings, Events and Compare panels (sandbox) |

### Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 1, "Units, Dimensions, and Scaling
  Arguments". Its recording's title is "Powers of Ten - Units - Dimensions - Measurements - Uncertainties - Dimensional
  Analysis - Scaling Arguments". Dimensional analysis gives a fall time proportional to $\sqrt{h}$, independent of mass.
  Dropping an apple from 3.000 m and 1.500 m tests it.

Lecture 2, "Introduction to Kinematics": velocity, speed, acceleration, motion under constant acceleration, a strobe
photograph of a falling apple. MIT removed the course from OpenCourseWare in December 2014
(news.mit.edu/2014/lewin-courses-removed-1208). The archive keeps the OCW pages at
web.archive.org/web/20140903122435/http://ocw.mit.edu/courses/physics/8-01-physics-i-classical-mechanics-fall-1999/video-lectures/
and the recordings at archive.org/details/MIT8.01F99.
- MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison. Lecture 1, "Rate of Change" (derivatives, slope,
  velocity, rate of change).
  ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/resources/lecture-1-derivatives/
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck (with Haynes Miller). Lecture 2, "Euler's Numerical
  Method for y'=$f(x,y)$": the first-order error of forward Euler.
  ocw.mit.edu/courses/18-03-differential-equations-spring-2010/resources/lecture-2-eulers-numerical-method-for-y-f-x-y/
- Galileo Galilei, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), Third Day,
  "Naturally Accelerated Motion". Theorem II, Proposition II ("The spaces described by a body falling from rest with a
  uniformly accelerated motion are to each other as the squares of the time-intervals employed in traversing these
  distances", p. 174) and its Corollary I (the odd numbers, p. 175). Translated by Henry Crew and Alfonso de Salvio
  (Macmillan, 1914; National Edition pp. 209–210).
- Donald E. Knuth, *The Art of Computer Programming*, Vol. 2, *Seminumerical Algorithms*, Section 4.2.2, "Accuracy of
  Floating Point Arithmetic" (the exact error of a floating-point sum).
- T. J. Dekker, "A floating-point technique for extending the available precision", *Numerische Mathematik* 18(3)
  (1971), 224–242, doi:10.1007/BF01397083 (the exact error of a product).
- IEEE 754-2019, *Standard for Floating-Point Arithmetic* (binary64, rounding to nearest, ties to even).
- Aristotle, *Physics*, Book VI, chapter 9, 239b14–29: Zeno's Achilles, and the arrow (239b30). The resolution by a
  convergent series is in MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison, Lecture 37, "Infinite Series".
  The recording is from 2007, and its notes number it lecture 36. The lecture covers the geometric series and its sum.
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day: Salviati's cabin below decks,
  the principle of relativity behind `CHASE_ON_A_MOVING_DECK`. Galileo's refutation of a speed in proportion to the
  distance fallen is in *Two New Sciences*, Third Day. It comes in the discussion of the definition of naturally
  accelerated motion, before its Theorem I.
- NASA Space Science Data Coordinated Archive, *Moon Fact Sheet* (nssdc.gsfc.nasa.gov/planetary/factsheet/): surface
  gravity 1.62 m/s².
- JPL Solar System Dynamics: JUP365's G M of Jupiter (ssd.jpl.nasa.gov/sats/phys_par/sep.html) and Jupiter's equatorial
  radius (ssd.jpl.nasa.gov/planets/phys_par.html), retrieved 2026-10-21. The pull
  $G M / R^2 = 24.7865 \pm 0.0084 \mathrm{m}/\mathrm{s}^2$ of `ONE_MEETING_ON_THREE_WORLDS`. NASA's *Jupiter Fact Sheet*
  (last updated 2 October 2024) prints 25.92 m/s² as its mean gravity at 1 bar. That is a different definition, and it
  is not the source of the pull.

The same sheet prints the acceleration at 1 bar as 23.12 m/s² at the equator and 27.01
  m/s² at the pole. The record's still sphere omits Jupiter's turning and flattening. It stands 1.67 m/s² above the
  equatorial figure, a model error named beside the pull. A scene does not stand on Jupiter (`set_planet` refuses it),
  since the record holds no sidereal rate for it.

- Mars Climate Orbiter Mishap Investigation Board, *Phase I Report*, NASA, 10 November 1999, pp. 6, 7, 13 and 14
  (llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf). It gives the impulses in lbf s, the factor 4.45, the periapses
  of 226, 110, 80 and 57 km; B. N. Taylor and A. Thompson, *Guide for the Use of the International System of Units
  (SI)*, NIST SP 811 (2008), the pound and standard gravity exact: `MARS_CLIMATE_ORBITER`,
  `simulation/datasets/mars_climate_orbiter.py`.
- U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi
  Arabia*, GAO/IMTEC-92-26 (1992). Appendix II, p. 15 (the time lost and the range gate's shift by hours of running) and
  pp. 5–6 (the Scud's speed); R. Skeel, "Roundoff Error and the Patriot Missile", *SIAM News* 25, no. 4 (1992), p. 11
  (the register's $0.1 \times (1 - 2^{-20})$): `PATRIOT_CLOCK`, `simulation/datasets/patriot.py`.
- S. Drake, *Galileo: Pioneer Scientist* (University of Toronto Press, 1990), p. 10: the plane of folio 107v, the punto
  of 0.94 mm and the beat of 0.55 s, `GALILEOS_FOLIO_107V`. The rival punti, 29/30 mm (Drake 1975) and 2.29 mm (R.
  Vergara Caffarelli, 2005), change the drawing's scale and none of its beats.

### Re-openings

Tier 0 is closed. Each change made to it since has a commit of its own, logged here.

1. Two arithmetic defects, found by the correctness guide's differential tests (2026-10-06).
   - Results below the normal range. Below $2^{-1022} \mathrm{binary}64$ numbers are subnormal. Half an ulp of a
     subnormal is $2^{-1075}$, and that itself rounds to zero. So `Quantity(1e-310, METRE) / 3.0`, a product that
     underflows, and `decimal("1e-320", METRE)` each got a radius of exactly zero, although the engine rounded them.
     Their ranges missed the exact values: A0.8 failed there.

     Every half-ulp bound now goes through `_half_ulp`, which is never less than $2^{-1074}$, the smallest positive
     number. Sums need no bound: a sum or difference that lands in the subnormal range is exact.
   - *Malformed decimals.* `decimal()` read its text with `float()` only for a number it had not seen before. Its own
     parser let an empty exponent through. After `decimal("1", METRE)`, the code accepted the text `"1e"` as 1, and
     `"+-1"` likewise. `_parse_decimal` now checks the whole figure, so the parser refuses text that is no decimal,
     whatever came before it (A0.10).
2. Mass, the units algebra's third base dimension (2026-10-06, when Tier 2 opened). Tier 1's trigger, the same push on a
   cart and a car, needs kilograms and newtons to state. `Dimension` gains a `mass` exponent beside length and time: a
   newton is $a \mathrm{kg} \mathrm{m}/\mathrm{s}^2$, printed `kg m/s^2`. The engine refuses to add a mass and a length,
   as it refuses a length and a time.

Tier 2's package names kilograms and newtons themselves. Tier 0's code only carries the exponent.
`tests/test_architecture.py` records this as the one later-tier name in Tier 0's files (`REOPENED`). Tier 1's trigger
test failed on its first line because it could name no mass. It now fails one line later, as its docstring said it
would. Tier 1's particle has no way to take a push.
3. An error bound whose range reaches below zero (2026-10-06, found by Tier 2's presets). Two forces that balance within
   rounding, 19.6 N up against a 2 kg body's weight, leave an acceleration whose range straddles zero. Euler's bound,
   $0.5\cdot |a|\cdot \mathrm{d}t^2$, is never negative. But its range then reached below zero, and `widened_by` refused
   it: the step raised `ValueError`, and no body could hover.

`widened_by` refuses only a bound surely below zero. It
   grows the radius by the bound's upper end, as before. A test steps a body whose acceleration is
   $0 \pm  10^{-12} \mathrm{m}/\mathrm{s}^2$ for 100 steps. It finds the exact motion for the acceleration at both ends
   of its range and at zero. The motion lies inside the ranges at every step (A0.16).
4. A figure's half unit, the same on every machine (2026-10-06, found when the suite first ran on Linux). `quoted()`
   gives a figure half a unit of its last digit, $\frac{1}{2} \times  10^{\mathrm{place}}$, and took
   $10^{\mathrm{place}}$ from `10.0**place`, the platform's `pow()`. The C standard asks for no correct rounding of
   `pow()`. Linux's C library returns 10.0**23 as 0x1.52d02c7e14af7p+76, one ulp above the nearest number to
   $10^{23}, 0x1.52d02c7e14af6p+76$. So `quoted("8.27e25", SECOND)` had one radius on the Mac and another on Linux. The
   guide's JavaScript port rounds $10^{\mathrm{place}}$ correctly and agreed with the first alone.

The bound itself rested on how well a library rounds. `_power_of_ten` now converts the exact integer
$10^{\mathrm{place}}$, or the exact ratio 1 / 10^−place, to binary64 in one correct rounding. The rounding is at most
half an ulp of $10^{\mathrm{place}}$. $\frac{1}{2} \times  10^{\mathrm{place}}$ is exact in binary64 from there.
Rounding it up one step adds an ulp of the half, which is the whole of that rounding. The half unit holds on every
machine (A0.10).

   The engine refuses a place beyond $10^{400}$ with an `OverflowError`. A test pins the case,
   `test_a_quoted_half_unit_is_the_same_on_every_machine`.
5. Measured data, beside the theories (2026-10-06). The owner asked us to set every trigger against real measurements,
   historical ones above all. A measured figure differs from a figure quoted to its last digit: its source states a
   standard uncertainty $\sigma$. No range drawn from it is proven.

`simulation.data` gives each measurement its source
   and $\sigma$. It compares a theory's proven prediction with it in $\sigma$: agreeing within $3\sigma$, disagreeing
   beyond $5\sigma$, in tension between. Each verdict carries a statistical label (A0.40, `docs/guides/data.md`).
6. Temperature, the units algebra's fifth base dimension (2026-10-06, when Tier 12 opened). Tier 11's trigger asks for
   the temperature of a gas of charged discs, and no number could carry a kelvin. `Dimension` gains a `temperature`
   exponent beside length, time and mass. A joule per kelvin times a kelvin is a joule, printed `kg m^2/s^2`. The engine
   refuses to add a temperature to an energy, as it refuses a length to a time (A0.42). The SI of 2019 fixes Boltzmann's
   constant at exactly $1.380649 \times  10^{-23} \mathrm{J}/\mathrm{K}$.

   So a temperature in kelvins and the energy k T are one number in two units, with no range between them beyond the
   temperature's own. The kelvin and the constant are named in Tier 12's package. Tier 0's code carries the exponent
   alone. `tests/test_architecture.py` records the word in `REOPENED`. A0.5 and A0.6 now name the kelvin among the base
   units. Checked by `test_a_joule_per_kelvin_times_300_kelvins_is_300_joules`.
7. Current, the units algebra's fifth base dimension to arrive (2026-10-06, when Tier 11 opened). Tier 10's trigger
   gives two pith balls 50 nC each. Tier 11c's grid holds E in volts per metre and B in teslas, and no number could
   carry a coulomb. `Dimension` gains a `current` exponent beside length, time, mass and temperature.

A coulomb is an A s, a volt $a \mathrm{kg} \mathrm{m}^2/(s^3 \mathrm{A}), a$ tesla $a \mathrm{kg}/(s^2 \mathrm{A})$. The
engine refuses to add a charge to a time, as it refuses to add a length to one (A0.41). The coulomb, the volt and the
tesla are named in Tier 11's packages.

   Tier 0's code carries the exponent alone. The change follows Tier 11a's commit 9778dba on `wip/tier11a`, merged here
   with the kelvin that reached `main` first. Checked by
   `test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere`.
8. A stated maximum uncertainty (2026-10-06, when Tier 9 opened). G. S. K. Wong gives the speed of sound in dry air at 0
   °C as 331.29 m/s. The maximum uncertainty is about 200 ppm: a bound, which neither a standard uncertainty nor a
   probable error describes.

   The Guide to the Expression of Uncertainty in Measurement (JCGM 100:2008, §4.3.7) reads a bound a, with nothing else
   known, as a rectangular distribution. Its standard deviation is $a/\sqrt{3}$. `simulation.data.measured` gains the
   kind `"maximum"`: Wong's 0.066258 m/s becomes $\sigma = 0.0382541$ m/s (A0.40, decision 3 of
   `docs/project/plans/decisions.md`). Checked by
   `test_a_stated_maximum_becomes_a_standard_uncertainty_by_the_rectangular_rule`.
9. An upper limit, an uncertainty from scatter. A figure with none (2026-10-06, when Tier 11a opened). Tier 11a's
   register holds bounds: Cavendish found the exponent of the electric force within 1/50 of 2, Maxwell within 1/21600. A
   bound has no $\sigma$, and `measured()` could not hold it. The printing gives Coulomb's three trials of 1785 without
   an uncertainty.

Half a unit of the last digit would put his third trial a hundred $\sigma$ from his own law. It is a verdict on the
printing. `simulation.data` gains `upper_limit`, beside which a prediction is "allowed" or "excluded". It also gains
`scatter_estimated`, which takes $\sigma$ from a table's scatter about a model and labels it "scatter about <model>".
And `stated`, a figure with $\sigma$ unknown, whose every comparison is "undecided" (A0.40, `docs/guides/data.md`).
10. One id, one assumption: a scene's universe renumbered A0.43 (2026-10-06). The ampere (A0.41, commit 46d5edd) and a
    scene's universe (Tier 7, commit 7752d46) both took the id A0.41. The second came half an hour later. So a refusal
    naming A0.41 named either. The ampere keeps A0.41, the earlier of the two. The universe's assumption is A0.43, on
    every line that cites it.

    No wording of any assumption changed and no Tier 0 code changed. `docs/notes/ASSUMPTIONS.md` is rewritten by
    `tools/assumptions_table.py`. Checked by `test_no_two_assumptions_share_an_id`.
11. A clock that chops, and a velocity given by place (2026-10-08, for the history presets). The owner asked that every
    historical example have a preset of that example. Tier 0's vocabulary could not write two of its examples. The
    Patriot's clock held 1/10 s in 23 binary places, and Tier 0's clock is exact.

Sagredo's rule makes a speed proportional to the distance fallen, and the scene gives Tier 0's particle its acceleration
outright (A0.14). `register.chopped` cuts a quantity after k binary places, exactly, and refuses a range that spans a
tick of the register (A0.44). `rate_law.RateParticle1D` holds a body whose velocity is k x, stepped by forward Euler
with its error declared. The exact step multiplies x by $e^{k \mathrm{d}t}$, and $e^w - 1 - w$ is at most
$w^2/(2(1 - |w|))$.

    So the step adds $|x| u^2/(2(1 - u))$ to the range, $u = |k| \mathrm{d}t$, refused unless u < 1/2 (A0.45).
    `rate_law.exp` encloses $e^u$ by a Taylor sum on $u/2^s$ with its tail bounded, squared s times. The Scene keeps a clock register beside its clock (A0.46). It steps rate bodies with the rest, checked against x₀ e^{kt}, with no
    watch and no given acceleration (A0.47). A0.14 holds in a new form: the law gives the rate body's motion outright,
    and nothing about the body derives it. Checked by `tests/test_tier0_history.py`, written first.

12. A scheduled change adds to an acceleration (2026-10-11, owner's note 58,
    `docs/project/plans/owner_notes_2026-10-11.md`). A preset loaded with a body at $-9.8 \mathrm{m}/\mathrm{s}^2$ from
    0 s, with $+6 \mathrm{m}/\mathrm{s}^2$ scheduled at 3 s, moved at $+6 \mathrm{m}/\mathrm{s}^2$ after 3 s. The change
    replaced the given acceleration. A body's acceleration is now its given acceleration plus the sum of its scheduled
    changes in force. A change may end at a moment `until`, after which it adds nothing.

`Scene.schedule_acceleration` takes `until`; `ScheduledAcceleration.until` and `SceneObject.given_a` hold the two.
`Scene._total_acceleration` sums them as Quantity or Vector addition. `Scene._apply_acceleration` applies a change at
the first step whose time range reaches its moment or its end. A0.26 has always timed it so. The four presets that
replaced an acceleration (ROCKET, TRIP, `SIDEWAYS_BURN`, `TWIN_PARADOX`) now add to it. `tools/run_preset.py` prints the
same readings before and after.

    `unschedule` refuses a change that has taken effect in a run. You need a reset, or an end given when the change gets scheduled. A reset also sets the given acceleration back to the start's. So a mid-run edit of it (A0.25)
    does not carry into the next run. The sandbox's row reads "adds", from a moment until an optional end, and shows the
    total the body has from then. Checked by `test_a_change_of_6_added_at_3_s_acts_on_top_of_minus_9_8_m_per_s2` and
    `test_a_change_with_an_end_adds_only_until_its_end` in `tests/test_tier0_superposed_changes.py`, and by the preset
    ADDED_ACCELERATION, whose explainer reads its numbers from its run.

13. The quotient's spread rounded outward through the division (2026-10-13, rigour sweep sprint F1,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3). A division's range missed part of the exact
    quotients at extreme scales. A subnormal product in the spread rounded to nearest. Then the code divided it by a
    number far below 1, which multiplied its error (Q1).

`Quantity(1.25) / Quantity(2.0**-449, radius=5e-324)` gave 0.80
    of the exact spread. The denominator underflowed to 0.0 (Q2, `1 / (1e-200 ± 0.5e-200)`). A numerator term overflowed
    for a finite result (Q3, `1e300 / (1e20 ± 1e10)`). `Quantity.__truediv__` now bounds |a/b − q| by h + (ra +
    |a/b|·rb) / (|b| − rb). h is 0 when q is exact and half an ulp otherwise. Each part is rounded outward before the
    division. Q = `_up`(|q| + h) bounds |a/b|. N = `_up`(ra + Q·rb) bounds the numerator. D bounds |b| − rb from below:
    the exact difference below $2^{-1021}$, and `_down` of it above.

    The exact difference below $2^{-1021}$ is a whole multiple of $2^{-1074}$. It is a binary64 number with gradual underflow, which A0.7 now names and checks when the engine loads. The line of the radius cites A0.8. The helper `_product_up` rounds to nearest, with an underflowed nonzero product set to $2^{-1074}$. Its name is now `_product_floored` (Q4); `__mul__`, its other caller, keeps its meaning, every term there feeding a sum. Checked by
    `test_quotient_spread_at_extreme_scales` in `tests/test_tier0_units_and_margins.py`, written first.

14. The written range holds the computed range (2026-10-13, rigour sweep sprint F2,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3). The text of a range missed part of the range it came
    from (Q23 to Q25). The code wrote the midpoint to six significant figures, or to a caller's spec. The code wrote the
    radius as if that rounding moved nothing.

The range 1.23456789 ± 1e-9 came out as "1.23457 ± 1e-09", which leaves
    out its lower end. The code computed the bound of the form $|x| \le  B$ in binary64, where it could round down.
    `rounded_up` compared the binary64 value of a decimal with the width.

    So a width above a decimal came out as that decimal. `written_range` now keeps the midpoint's digits,
    computes the distance $\delta$ between the written midpoint and the value as exact rationals. It writes the radius as the smallest two-digit decimal at least $r + \delta$.

For x in $[v - r, v + r], |x - m'| \le  r + \delta  \le  r'$. The bound of $|x| \le  B$ is the larger of |v − r| and |v
+ r| in exact rationals. `rounded_up` compares the decimal it writes with the width in exact rationals. Each
comparison's line cites A0.8. No arithmetic changed; only the text did.

    A radius held exactly at a decimal's binary64 value now writes one step up: binary64(1e-05) and binary64(0.1) lie
    above the decimals 1e-05 and 0.1. So they write "1.1e-05" and "0.11". A midpoint rounded off in its sixth figure
    adds its $\delta$ to the written radius. Checked by `test_the_written_range_holds_the_computed_range` in
    `tests/test_tier0_units_and_margins.py`, which reads each written range back as rationals and fails on the code
    before the change.

15. The engine refuses a discriminant that may be negative (2026-10-13, rigour sweep sprint F3, owner's decision O4,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3). The calculator returned one root when its
    discriminant's range held zero and reached below it:
    $x_0 = 0 \mathrm{m}, v_0 = 1 \pm  0.01 \mathrm{m}/\mathrm{s}, a = -1 \mathrm{m}/\mathrm{s}^2, x = 0.5 \mathrm{m}$
    gave [1 ± 0.15 s]. Although at $v_0 = 0.99 \mathrm{m}/\mathrm{s}$ the body turns back at 0.490 m, short of 0.5 m.
    Such a range is consistent with no root and with a root. So the calculator cannot decide whether the body reaches
    the place.

`closed_form._real_roots` now raises `IndeterminateError` naming A0.11 when the discriminant's lower end
    is below zero. Its upper end is at or above zero. A lower end of exactly 0.0 proves the exact discriminant at least
    zero. The one range about the vertex holds every root.

    An exact zero, value and radius both 0, gives the vertex. A0.11's statement now lists a discriminant that may be
    negative. The Scene's watches catch the refusal and show no calculator moment for that watch, as for every A0.11
    refusal. Checked by `test_a_discriminant_that_may_be_negative_is_refused` in
    `tests/test_tier0_units_and_margins.py`, written first.

16. A quantity holds its value and both proven ends (2026-10-15, rigour sweep sprint F12b, owner's item 75,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, F12). A range kept as value and radius loses its
    lower end. That loss occurs when the end lies below about u times its upper end. For exp(0 ± 50), the range spans
    $e^{-50}$ to $e^{50}$. As $1 \pm  e^{50}$, its lower end rounds to below zero.

`Quantity` now stores three slots: `value`, `lower` and `upper`. Lower $\le$ exact $\le$ upper, and lower $\le$ value
$\le$ upper. The code derives `radius` as max(value − lower, upper − value). It rounds each difference up by the sign of
its exact TwoSum error.

The constructor keeps its signature and stores value ∓ radius rounded outward;
`Quantity.from_ends(value, lower, upper, dimension)` builds one from its ends and refuses a value outside them, naming
A0.8. A sum's and a difference's ends are the sums of the operands' ends. Each rounds to the nearest binary64 number
outward by the sign of TwoSum's error. Negation swaps the ends, and `abs` takes them from zero where the range holds
zero.

    Every other operation still finds a value and a radius, and stores the ends from them. F12c to F12e build ×, ÷, the roots and the functions from the ends. Every `.value` is bit for bit as before (A0.4). The cost: the ends lie on
    binary64's grid. So a radius below one step of the value's grid becomes one step (the decimal 14.7, ±0.89e-15
    before, is ±1.8e-15). An operation built from the value and the radius rounds each end outward once more.

    The agm of 1 and 1/2 widens from under 2e-15 to 3.6e-15. Ln 2 widens from under 1e-15 to 2.2e-15. 14.7 m/s over $9.8 \mathrm{m}/\mathrm{s}^2$ in binary has an exact ratio that lies 1.8e-16 below 1.5. Its range can no longer tell it from 1.5. A million additions take 1.1 times as long, a million products 1.5 times.

The constructor and every result built from a value and a radius refuse an end past binary64, naming A0.2. So no stored
end is infinite: `Quantity(1e308, METRE, radius=1e308)` raises OverflowError. The audit's first test, exp(0 ± 50) with
its lower end above zero, waits for F12e, where the exponential reads the ends.

    The text restates A0.8. Checked by `test_a_sum_and_a_difference_have_the_nearest_binary_ends_outward` and five more F12b
    tests in `tests/test_tier0_units_and_margins.py`. We update the seven assertions that pinned the old radii, each with its reason beside it.

17. Products and quotients from the corners of the stored ends (2026-10-15, rigour sweep sprint F12c, owner's item 75,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, F12). A product's range came from its value and a
    radius, and lost its lower end. `Quantity(1.0, radius=1 - 2**-53) * Quantity(1.0, radius=1 - 2**-53)` had a lower
    end at or below zero. The exact lower end is 2**-106.

`Quantity.__mul__` now takes its ends from the four corners of the operands' stored ends. The product x·y is bilinear,
so its extremes on the box [la, ua] × [lb, ub] lie at the corners (A0.8). The sign of TwoProduct's error e rounds each
corner product $p + e = a\cdot{}b$ outward. The lower end is p when $e \ge  0$, and the float below otherwise.

Where e is unavailable (outside $2^{-450}$ to $2^{450}$), the code takes the float one step outward (`_corner_low`,
`_corner_high`). The lower end is the least corner and the upper end the greatest. `Quantity.__truediv__` takes its ends
from the four corners of x/y for a divisor with 0 outside [lb, ub].

    The engine refuses a divisor whose ends hold zero, naming A0.11, as before. The test is now
    `other.lower <= 0.0 <= other.upper` on the ends, in place of $|b| \le$ radius. So the engine divided by a divisor whose radius reached zero while its ends did not. The refusal's message names A0.11. The code rounds each corner quotient one step outward on both sides, unless TwoProduct shows $q\cdot{}b = a$ exactly.

    The nominal values are the float operations, bit for bit (A0.4), and lie in the box, hence in [lower, upper].
    Dimensions multiply and divide as before. A quantity times or over a Dimension keeps its stored ends, since a unit changes no number. The branch rebuilt the ends from the value and the radius, and lost a lower end such as the 2**-106 above. `_product_floored` and `_rounding_of_product` lost their only callers.

The code removes them. Checked by `test_a_product_of_two_one_signed_ranges_keeps_the_exact_lower_end` and
`test_a_product_and_a_quotient_hold_every_exact_corner_within_their_ends` in `tests/test_tier0_units_and_margins.py`,
written first. The tests use 2000 random boxes, subnormal to near the top of binary64, of mixed signs and touching or
straddling zero. Fractions check every exact corner and the nominal value. On the code before the change, both tests
failed. The first failed on its lower end; the second failed on the quotient's refusal of a divisor whose ends exclude
zero.

    The rest of the required set (tier 0 range text, ball drop, tier 1 vectors, tier 5 calculus, tier 7 restitution law,
    architecture) passes unchanged. A million products take 1.27 times as long as on the radius form, a million
    quotients 1.05 times. The review's exact check, 150 000 random boxes in Fractions with subnormal, huge, zero and
    signed-zero ends, found every exact corner within the ends. An end lies at most one step outside the nearest
    enclosing binary64 number. The guide's port (`docs/lab/guide/quantity.js`) multiplies and divides by the same
    corners.

18. The square root, the hull and the written range from the stored ends. (2026-10-15, rigour sweep sprint F12d, owner's
    item 75, `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, F12). The code built `sqrt` from value ±
    radius. The root of $1 \pm  (1 - 2^{-53}) m^2$ came out as [−2.2e-15, 2.0] m, below zero, where the exact roots are
    at least 1.05e-8 m. `between` rebuilt its window from a midpoint and a radius and lost a lower end of $2^{-106}$.
    `widened_by` and the written text went through the radius.

So an asymmetric range came out looser than its ends. `sqrt` is increasing on $[0, \infty)$, so
$\sqrt{[}l, u] = [\sqrt{l}, \sqrt{u}]$. The lower end is `math.sqrt(l)` or the float below it. The upper end is
`math.sqrt(u)` or the float above it. Each keeps its value where $s\cdot{}s = x$ exactly, by TwoProduct. (`math.sqrt` is
correctly rounded in IEEE 754, so one step outward holds the exact root.)

The nominal value is `math.sqrt(value)` bit for bit (A0.4). The engine refuses a range that may be negative (lower below
zero, upper at or above it), naming A0.11. The audit's F3 rule does the same for the discriminant.

    The engine refuses a range surely below zero, as before. The code took no cut at zero, since the audit asks for none. `between`
    returns the lesser lower end and the greater upper end unrounded, with the midpoint clamped into them as its nominal
    value. `widened_by` moves the lower end down and the upper end up by the bound's upper end, each rounded outward by
    TwoSum's error sign. `written_range` takes the stored ends (`lower`, `upper` arguments; without them value ∓ radius).

It writes the least two-digit half-width at or above max(upper $- m', m'$ − lower) in integer ratios. The
    $|x| \le  B$ form from max(|lower|, |upper|); `Quantity.__format__` and `Vector.__format__` pass the ends. The
    guide's port (`docs/lab/guide/quantity.js`) does the same for `sqrt`, `between`, `widenedBy` and the text. Its
    `realRoots` refuses a discriminant that may be negative as F3 does (the port had lagged by that).

    Checked by five tests in `tests/test_tier0_units_and_margins.py`, written first. They cover the root of a nearly-down-to-zero range, the hull's stored $2^{-106}$ and the widening. Fractions check 2000 random boxes whose roots hold the exact root of each end. Fractions check 500 random ranges whose text holds the stored ends and exceeds them by under one step of its last digit.

19. The load check proves gradual underflow (2026-10-15, rigour sweep sprint F6,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, Q35). The check at the top of `quantity.py` kept one
    subnormal difference and no more. A machine that flushes subnormal results to zero, or reads a subnormal operand as
    zero, could pass it. It could break the bounds of the radius formulas and the corner rounding below $2^{-1022}$. The
    predicate is now the named function `_arithmetic_is_binary64()`, called at import.

It holds three clauses beside the earlier ones: `2.0**-1022 * 0.5 == 2.0**-1023` (flush-to-zero gives 0).
`2.0**-1023 * 2.0 == 2.0**-1022` (denormals-are-zero reads the operand as 0 and gives 0). The third is
`math.ulp(0.0) == 2.0**-1074`.

The refusal names A0.7.

    The check runs once, at import. A C extension loaded later (Phase R's numpy and its kin) may set the mode bits, so
    Phase R repeats the check after its imports. A pure Python test cannot set the MXCSR bits. So the test reads the
    three clauses from the function's source. Checked by
    `test_the_load_check_is_a_named_function_that_holds_the_three_underflow_clauses`, written first:
    `_arithmetic_is_binary64` did not exist. The review found every clause on literals folded when CPython compiled the
    module, `2.0**-1022 * 0.5 == 2.0**-1023` among them.

    So each compared two stored constants and the check tested no arithmetic at import (the earlier subnormal-difference
    clause the same). The operands are now names, each operation runs at import. The test compares the expected subnormals by their hexadecimal text. The test also asserts that the function's constants hold no subnormal.

20. The record module in Tier 0 (2026-10-15, window pass 1, sprint P1, `docs/notes/rigor/archive/tier11a_audit.md`, Pass
    1, and owner's item 95, Tier 11a (1)). Every engine module that reads a measured figure needs the record without the
    simulation layer. The constants of Tier 11a's units are among them. `simulation/data.py` held `Source`,
    `Measurement`, `measured`, `stated`, `upper_limit` and `UpperLimit`. An engine module could not import them
    (`test_the_engine_never_imports_the_simulation_or_the_sandbox`).

They move to `physics/kinematics/records.py`. The
    constants they read come too (`SIGMAS`, `QUARTILE`, `KINDS`, `ROOT_THREE`), and so does `quoted`. It already stood
    in `quantity.py` and is re-exported from `records.py`. `simulation/data.py` imports every one of them back, so each
    present import keeps working. The comparisons, `Dataset`, `scatter_estimated` and `DISCOVERY` stay in the simulation
    layer.

    The module is Tier 0's arithmetic, with no name from a later tier: `test_architecture.py` passes unchanged. Checked
    by `tests/test_tier0_records.py`: `simulation.data.measured is records.measured` and the other names by identity. A
    record built in the engine keeps its source, value, uncertainty and convention and `Dataset` and `compare` read it back. The constants the engine reads sit in one CODATA 2022 record beside it (owner's item 97 (1)). `CODATA_2022` gives each measured figure its NIST page as its source. Its entries include the magnetic constant $\mu_0$ with
    $\sigma  = 2.0 \times  10^{-16} \mathrm{N}/\mathrm{A}^2$, the electron and proton masses, the dalton, the fine-structure constant.

`CODATA_2022_DEFINED` holds the exact SI constants (e, h, c), and `CODATA_2018_MU0` is a historical record. The engine
reads Tier 11a's $\mu_0$, masses and speed of light from it.

    The record's masses need the kilogram, so `test_architecture.py` names `mass` for `records.py` among its recorded exceptions. The mass exponent of re-opening 2 names it as a keyword of `Dimension`. Checked by `tests/test_tier0_codata.py`, $\mu_0$'s $\sigma$ is CODATA 2022's as fetched. The defining constants are exact.
    The alpha particle's mass stays CODATA 2018's, and Tier 12's dalton is still the 2018 figure: both are open, in
    their own lanes.

21. The engine refuses arguments of the wrong kind by name (2026-10-15, rigour sweep sprint F9,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, Q12, Q29, Q30, Q36). `sqrt(4.0)`, `agrees(q, 4.0)`,
    `between(4.0, q)` and `q.widened_by(0.5)` raised AttributeError from inside, naming neither the argument nor an
    assumption. Each now calls `_quantity_argument`. It raises TypeError naming the function, the argument and A0.10. A
    bare number reads as exact and dimensionless.

The root, the overlap or the span of it answers a question about no unit (A0.5). `widened_by`'s refusal of a bound
surely below zero names A0.16 in its message as well as in its docstring. Two gaps of Q36 close. `Dimension.__truediv__`
with a Quantity returns (1 / q) * dimension, so `METRE / Quantity(2.0)` is 0.5 m and carries q's refusals. A divisor
whose range holds zero draws a refusal naming A0.11. `Quantity.__pos__` returns the quantity.

Checked by `test_the_functions_of_quantities_refuse_a_bare_number_by_name` and
`test_a_unit_over_a_quantity_and_the_plus_of_a_quantity`, written first. Before the change they raised AttributeError
('float' object has no attribute 'dimension') and TypeError (unsupported operand type(s) for /: 'Dimension' and
'Quantity').

22. Inputs mean what they say, at the edges (2026-10-15, rigour sweep sprint F8,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, Q10, Q32). `decimal("1e400")` died in
    `as_integer_ratio` with "cannot convert Infinity to integer ratio". `decimal("1e-999999999")` computed
    $10^{999999999}$ and did not return in two minutes. `decimal("-0", METRE).value` was -0.0 or +0.0, depending on
    which of "-0" and "0" came first (the cache key treats them as one decimal).

The engine refused `Quantity(2**60)`, although $2^60$ is a binary64 number. `Quantity(0.0, radius=2**53 + 1)` stored a
radius below the radius given. Now `decimal` and `quoted` refuse a figure past binary64's largest number with
OverflowError naming A0.2 (`_finite_float`). `_representation_gap` returns the least subnormal's half-ulp floor for a
nonzero decimal that parses to 0.0, with no power of ten. The call float() rounds correctly, and a parse to 0.0 proves
$|s\cdot 10^p| \le  2^-1075$. Every zero is +0.0 (A0.20).

The code takes an integer value as it is when
`int(float(v)) == v`. Otherwise it is a range holding it (owner's item 106): the nominal value is the nearest float f.
The range reaches the exact integer difference, rounded up to a float, on the side the integer lies. So
`Quantity(2**53 + 1)` holds $2^{53} + 1$ between f and the next float up.

    The code rounds an integer radius to the next float up when the float lies below it. The engine refuses an integer beyond binary64, naming A0.2. Checked by four tests in `tests/test_tier0_units_and_margins.py`, written first. The decimal
    far below the least subnormal did not return within 120 s before the change. The review found a zero with a large
    exponent, "0e-999999999" or "0e999999999", still computing its power of ten in the exactness test.

    A zero significand now has gap 0 at once, since binary 0 holds the real 0 exactly.

23. A comparison combines a model error (2026-10-15, rigour sweep sprint P15,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, Pass 1; owner's item 72, `docs/guides/data.md`, "A model's own
    error"). `simulation.data.compare(theory, prediction, measurement)` read a truncated theory against a measurement in
    the measured $\sigma$ alone. A leading-order prediction $4\sigma$ from a figure read "in tension", although its own
    omitted term was as large as $\sigma$. `data.ModelError(size, basis, source)` holds a labelled standard uncertainty.
    `size` is a quantity at or above zero. `basis` is one of "first omitted term", "sourced estimate" or "fit
    residual", `source` in words.

Each of the three refusals names A0.40. `compare` takes `model_error=None` and, given one, reads the separation in
$\sigma_c = \sqrt{\sigma^2 + m^2}$, the two errors independent (JCGM 100:2008, 5.1.2). It computes them in Quantity
arithmetic, so the combined $\sigma$ carries its own range. The `Comparison` holds `sigma`, `model_error` and
`combined`. A figure with no $\sigma$ stays undecided with or without a model error.

    Beside an upper limit, which has no $\sigma$, the model error widens the prediction's range by m, one standard
    uncertainty. The audit gives no rule for the case. This is the labelled choice that keeps the verdict "allowed" only
    where the widened range allows it. A prediction $4\sigma$ away with $m = \sigma$ reads $2.83\sigma$ and "agrees".
    With none, $4\sigma$ and "in tension".

    The evidence rows of `readings.evidence` read a fourth item of a preset's entry, a `ModelError`. They show $\sigma$, the model error with its basis and source, and the combined $\sigma$. Entries of three items read as before. A0.40's
    statement and its enforcers list the model error. Checked by
    `test_a_model_error_combines_with_sigma_in_quadrature_before_the_verdict` and
    `test_an_evidence_entry_with_a_model_error_reads_sigma_m_and_the_combined_sigma` in `tests/test_simulation_data.py`,
    written first (`'Comparison' object has no attribute 'model_error'`).


24. A reading for the model errors a scene carries (2026-10-15, rigour sweep sprint P16,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, Pass 1). A truncated theory's model error lived in a row's own
    key, as Tier 12's `"model error"` radius in `transport_readings.conduction`. Nothing printed it for an explainer to
    read from a run. `Scene.carry_model_error(label, size, basis, source)` declares one as a `data.ModelError`.

The refusals of P15 name A0.40. A second call under one label replaces the first. A reset keeps it, because a theory's
truncation belongs to the scene's declaration and persists across runs.

`readings.model_errors(scene)` returns plain rows `{"label", "size", "basis", "source"}`, `size` is a figure.
`tools/run_preset.py` prints them after the run as "model error: label: size (basis): source". Tier 12's conduction row
moves onto it.

It carries "conduction in <gas>" as a "sourced estimate" of the relative size A12.91 gives (the first
approximation's 3 percent plus Enskog's $6 \phi$). It keeps its own key. A12.91 states the size as a relative bound. The
engine keeps it as a stated bound without converting it to a standard uncertainty.

    The audit gives no rule for reading a stated bound as $a \sigma$. So the code carries the figure as the source prints it.
    The row's figure reaches an evidence row through P15's `ModelError` in a preset's entry. Checked by
    `test_a_scene_that_carries_a_model_error_reads_one_row_and_run_preset_prints_it` in `tests/test_simulation_data.py`,
    written first (`module 'simulation.readings' has no attribute 'model_errors'`); `tools/run_preset.py FOURIERS_LAW`
    prints two rows. Tier 12's conduction carries A12.91's printed bound, relative to the first approximation's $\kappa$.

It is that bound, labelled, with no $\sigma$ read from it (item 106, which overrules the $a / \sqrt{3}$ the P16 review
first put in). `test_heat_crosses_a_gas_from_the_hot_wall_to_the_cold` checks it.

25. A number leaves a quantity only when exact (2026-10-15, rigour sweep sprint F4, owner's decision on
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, Q22). `float(Quantity(0.5, radius=0.1))` returned 0.5, and
    `math.sin(q)` computed from it. So a ranged quantity left the engine as one float that stated one member of its
    range without proof. `Quantity.__float__` now returns the value for a quantity whose ends are equal. At radius 0 the
    value is exact (A0.8). It raises TypeError naming A0.48 otherwise.

A dimensioned quantity is still refused by its
    dimension first (A0.5). A caller reads `.value` as the labelled nominal midpoint, or `.lower` and `.upper` as the
    proven ends. The scout ran each test file of a copy whose `__float__` raised on a nonzero radius. One call site
    failed, `tests/test_tier10_data.py`, which read `float()` of Blumenau's latitude, a decimal whose binary value
    carries a representation gap.

    It reads `.value.value`, the nominal midpoint of the printed latitude.

The scout timed out on the files `test_lessons`, `test_saved_runs` and `test_viz_sandbox`. We ran them with the change
in place.

We registered A0.48, enforced by `Quantity.__float__` and checked by
`test_a_ranged_quantity_has_no_single_number_and_an_exact_one_has_its_value`, written first (`DID NOT RAISE TypeError`).
The guide's port raises the same in `toFloat`.

26. Comparisons decided by the ranges (2026-10-16, rigour sweep sprint F5, owner's item 76,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, Q19, Q20, Q42).
    `Quantity(1.0, radius=1.0) < Quantity(1.5)` returned True from the nominal values. Although members of the first
    range lie on both sides of 1.5. `Quantity(1.0) < "a"` named `None` in its refusal, because the operand was
    overwritten before the message.

`<`, `<=`, `>` and `>=` now return True when every member of the first range stands in the relation to every member of
the second. It is False when none does. Otherwise they raise IndeterminateError naming A0.11. For a < b, a.upper <
b.lower decides True and `a.lower >= b.upper` decides False. The other three relations are the same with the strict and
weak inequalities exchanged or the operands swapped.

The code compares the ends as stored, since comparing floats rounds nothing. Exact quantities compare as numbers do,
ties included. The refusal for a bare non-number keeps the operand and names A0.10. `nominally_below(a, b)` keeps the
midpoint comparison as a named, labelled estimate (A0.27). It serves the places where the simulation notices an event by
the nominal values it steps.

    The scout ran every test file on a copy with the strict rule. Four test sites compared ranges that overlap by construction. They were a clock at its limit, a ball at the ground, a car against the calculator, and balls below zero after a long fall.

Each now calls `nominally_below` with the reason beside it. The roots of the quadratic are ordered by
    nominal value (A0.27), since two overlapping roots would have refused the sort. In the five watched presets
    (`BALL_DROP`, `DROPPED_AND_THROWN`, CHASE, `ACHILLES_AND_THE_TORTOISE`, `HEAD_ON`) `tools/run_preset.py` prints the
    same readings before and after. Checked by
    `test_a_comparison_is_true_when_every_member_stands_in_it_and_refused_when_the_ranges_cannot_decide` and
    `test_the_four_comparisons_agree_with_the_exact_members_of_five_hundred_random_boxes` in
    `tests/test_tier0_units_and_margins.py`, written first (`ImportError: cannot import name 'nominally_below'`).

    The second tests all four relations on 500 random boxes against the exact members in Fractions. The guide's port
    compares the same way.

27. The proof of the rounding helpers, written (2026-10-16, rigour sweep sprint F10,
    `docs/notes/rigor/archive/tier0_quantity_audit.md`, section 3, Q8, Q9). `_up` rounds every radius formula upward.
    Its proof lived in the audit and in a docstring.

Reference, "Error ranges", now holds "Why the radius formulas round
    upward". It holds the table of each operation's roundings and the proof for the normal range. ($R \le x(1 + u)^k$,
    seven roundings the most $G = 1 + 8u$ covers, citing Higham 2002, eq. 2.5). It also gives the proof for the range
    below it.

We checked the audit's proof for the subnormal case. It fell short at a subnormal z: it left
    $7\cdot 2^{-1075}$ against a need of $8\cdot 2^{-1075}(1 - 22u)$. The step up of `_up` supplies half an ulp of fl(z
    + T) that the chain dropped. This makes `_up(x)` $\ge  x\cdot{}G + T$. It closes the case without a binade-by-binade
    count.

    The section gives that chain, and an exact-rational check over 203 146 values found the bound holding every time. No
    code changed.

28. One named check for every refusal (2026-10-16, creative mode, sprint C1, `docs/project/plans/creative_mode.md`,
    sections 1 to 3). Each tier's refusal was a bare `raise`. Its assumption id sat in a comment or a message when the
    author remembered it. So no code could ask which assumption a failure came from.

No mode could let a run go on
    past a check. `mathematics/enforcement.py` holds the check,
    `enforce(assumption_id, holds, message, error=ValueError, *, lift=HELD)`, with `holds` True, False or `UNDECIDED`. A
    True returns True. `UNDECIDED`, the third answer of a decision by ranges (item 76), raises `IndeterminateError`
    naming the id and A0.11 in every mode.

    A False raises `error(f"{message} ({id})")` with `assumption_ids == (id,)`. Inside a `with lifting(ledger):` block,
    where the check's kind is one of `INPUT`, `PRECONDITION` or `EVENT` and the ledger lifts the id for that kind. The failure goes into the ledger, and the check returns False. `HELD`, the default, keeps a call written without a kind in
    our rule. `lifting` is a class with `__enter__` and `__exit__`, restoring on a raise as well, and `lifting(None)`
    pushes our universe inside a creative block. The module list it keeps is plain Python, since `contextvars` and
    `threading` fail the architecture test.

`DimensionError` and `IndeterminateError` moved to this module, which
    imports nothing, and `quantity.py` re-exports them, so
    `quantity.IndeterminateError is enforcement.IndeterminateError` and every `except` and import keeps working.
    `UNDECIDED` has no truth value: `bool(UNDECIDED)` raises, and a condition that is none of True, False or `UNDECIDED`
    is a TypeError. So a truthy stand-in cannot pass as a decision. Checked by `tests/test_tier0_enforcement.py`,
    written first (`ImportError: cannot import name 'enforcement'`).

    The registry entry, A0.49, and A0.4's amended statement follow in sprint C3.

29. The decision by ranges as one named function (2026-10-16, creative mode, sprint C2,
    `docs/project/plans/creative_mode.md`, section 1). F5 wrote the comparison operators' decision inline in
    `Quantity._decide`. The decision of a condition by the ranges is the check every tier's refusals read. So it is one
    function in `enforcement.py`: `decide(a, relation, b)`, relation one of `<`, `<=`, `>`, `>=`, `!=`.

It returns True when every member of a stands in the relation to every member of b. It returns False when none does, and
`UNDECIDED` otherwise. It reads the proven ends alone, checks the dimensions first (A0.5). It takes a plain number as
the exact dimensionless point it is (A0.10).

    The proof of the five relations sits in its docstring, the three orders beyond `<` following by swapping the operands and the strictness. `!=` is True when the ranges share no member, False when both are the same single
    point, `UNDECIDED` otherwise. `Quantity._decide` now calls it, so the operators return its True and False and raise
    IndeterminateError naming A0.11 on `UNDECIDED`, with the message unchanged. Checked by
    `test_decide_reads_the_proven_ends_and_answers_true_false_or_undecided` and
    `test_decide_agrees_with_the_exact_members_of_boxes_on_a_small_grid` in `tests/test_tier0_enforcement.py`, written
    first (`ImportError: cannot import name 'decide'`). The second sets 600 pairs of boxes on a half-integer grid
    against the exact members of each, all five relations.

30. A zero's sign (2026-10-16, owner's item 109). Rewriting Tier 1's presets in vector notation (a scalar times a basis
    vector) left −0.0 where the component form held +0.0. `-1 * Vector2(0.0 m, 5.0 m)` held a first component of −0.0 in
    value and both ends, and wrote "(-0, -5) m". The real number 0 has one value.

A quantity now stores +0.0 for every zero in its value and its ends, as F8 made every zero input +0.0 (A0.20). `_set`,
which every constructor and operation result passes through, adds 0.0. So −0.0 becomes +0.0, and the code stores every
other float bit for bit. The code leaves IEEE arithmetic inside an operation untouched.

    The guide's port does the same. Checked by
    `test_every_zero_a_quantity_holds_is_plus_zero_and_no_reading_prints_minus_zero` in
    `tests/test_tier0_units_and_margins.py`, written first (`assert -1.0 == 1.0` on the sign of an upper end of −0.0).

31. Which assumptions the regime can lift, and the one thread (2026-10-16, creative mode, sprint C3,
    `docs/project/plans/creative_mode.md`, sections 1 and 2). `Assumption` gains a slot `liftable`, False by default. A
    classification sprint lifts an assumption only once it has set the slot, with its reason in the statement. So every
    id this sprint does not name stays held. A0.49 registers the one named check (`enforcement.enforce`,
    `enforcement.lifting`) and its single-thread premise. The regime is a module list that a second thread would read
    without the block that set it.

A0.4's statement gains the regime as the one state the engine keeps between calls.
    A run that no check refuses gives the same numbers in either mode (sprint C7 tests it over the
    presets).

    The plan said no module of `engine/` or `simulation/` imports `threading`, `concurrent`, `asyncio` or
    `multiprocessing`. `simulation/neptune.py` imports `ProcessPoolExecutor` for the offline precomputation of Neptune's
    saved run, where no Scene runs and the code sets no regime. So the architecture test names it as the one exception and
    A0.49 states it. The plan numbered its never-lifted exponential id A0.48, which is the float refusal (sprint F4).
    The renumbering is entry 33. Checked by `test_an_assumption_is_liftable_only_once_a_sprint_has_classified_it` and
    `test_the_one_named_check_and_the_one_thread_are_assumption_a0_49` in `tests/test_tier0_assumptions.py`, and
    `test_no_module_imports_a_thread_or_process_library` in `tests/test_architecture.py`, written first
    (`'Assumption' object has no attribute 'liftable'`, `KeyError: 'A0.49'`, and the neptune import).

32. A refusal raised by the one check names its id to the sandbox (2026-10-16, creative mode, sprint C4,
    `docs/project/plans/creative_mode.md`, section 4). `readings.assumptions_behind` found the ids a refusal enforces by
    scanning the lines above its raise for cited ids. It also walked the traceback to a registered enforcer. A refusal
    raised inside `enforce` raises on `enforcement.py`'s own line, which cites none.

So the scan read A0.49 for every
    one (`assert ['A0.49'] == ['A0.17']`). `assumptions_behind` now reads `failure.assumption_ids` first, on the failure
    or on the first cause in its chain that carries them. It falls back to the scan for every refusal not yet routed
    through `enforce`. An undecided check carries the id and A0.11, in that order. The A0.39 tests pass unchanged.
    Checked by `test_a_refusal_raised_by_enforce_is_read_as_the_id_it_carries` in `tests/test_simulation_scene.py`,
    written first, with the check raised from a two-line function of the test module.

33. The ids that clashed, renumbered (2026-10-16, consolidation). The creative-mode plan and the functions audit date
    from when A0.48 and A0.49 were free. The registry has since given A0.48 to the float refusal (F4). It gave A0.49 to
    the one named check on one thread (C3). The plan reserves A0.50 for the scene's mode. In the plan and the two audits
    the exponential's argument radius, once A0.48, is A0.51.

    The real functions' domain is A0.52, once A0.49 is in. It covers no division by an exact zero, no root of a range below zero, and exp and log within theirs. We changed every citation in `docs/project/plans/creative_mode.md`,
    `docs/notes/rigor/archive/elementary_functions_audit.md` and `docs/notes/rigor/archive/tier0_quantity_audit.md`
    (F7's "Register A0.49" and the next free id). The registry holds none of these ids yet. So no code or registry row
    changed. The citations of A0.48 as the float refusal and A0.49 as the check stand.

30. The electron's anomaly in one record (2026-10-17, the gate review of Tiers 16b and 17b, item 110). Tier 16b held
    CODATA 2018's $a_e = 1.15965218128e-3$ in its constants and Tier 17b Fan et al.'s 2023 figure in a dataset. Both are
    two editions of one measurement. `records.G_FACTOR_ANOMALY` holds Fan, Myers, Sukra and Gabrielse's eq. (6),
    $a_e = 0.00115965218059$ with a standard uncertainty of 1.3e-13, with its source (`FAN_2023`), and both tiers read
    it. Checked by `tests/test_tier0_codata.py::test_the_electron_anomaly_is_one_record_fan_2023`.

34. A film's lattice read in worker processes (2026-10-19, the films' sprint F4, `docs/project/plans/films.md`). The
    light film reads Lienard and Wiechert's two terms at 129 600 points a frame. It takes 5.1 s a frame on one process
    and 0.66 s on nine. `simulation/film_readings.light_frame` reads the lattice's rows in spawned worker processes.
    That parallel read runs when the scene bends no law (`Scene.bends()` empty) and no `lifting` block is open.

The workers are given c and k and compute in our universe, as the scene does. The one thread reads any other scene's
lattice. A0.49 states the second exception and the architecture test names the module. Checked by
`test_no_module_imports_a_thread_or_process_library` in `tests/test_architecture.py`, which failed first
(`simulation/film_readings.py imports ['concurrent.futures', 'multiprocessing']`), and by
`tests/test_tier11c_arc_light.py`, whose frames read the same in both ways.

35. A line's bodies lie along x of a plane or of space (2026-11-30, Stop 1; A1.14, A0.47). The rule that a scene with
    bodies on a line keeps its one axis. It made 24 line presets refuse the 2D and 3D views of the sandbox ("bodies on a
    line keep one axis"). One axis's motion matches the motion along x in a plane with y and z at exactly zero.


`Scene._change_dimension` now embeds a line's start, forces, scheduled changes and watches as vectors of the new
    axes. Their parts off x are exactly zero (`simulation.scene._embedded`).

It carries a watch's axis to 0. Going back from two or three axes to one works. It needs every held vector to have zero
y and z, exactly. No body has a mass, a shape or a fixed place. No watch asks along y or z. Each refusal names the
vector with a part off x (A1.14, on the line of its check).

    A body on a rate law (A0.47), which the engine refused a plane, so it takes `physics/kinematics/vector_rate_law.RateParticle`
    (Tier 1), each axis the line's own `RateParticle1D` step. So its motion along x is the line's bit for bit;
    `add_rate_object` accepts any number of axes. Checked: every one of the 22 Tier 0 presets on a line gives, at two
    axes, at three and after 3, 2, 1. Every position and velocity along x, with its range, equals the line's in every bit (`tests/test_stop01_line_in_space.py`, and the sweep of all 22 in the Stop 1 report). The bodies with a mass
    or a shape still need two or three axes (A2.17, A6.9, A7.12).

36. The Third Day's plank (2026-11-30, Stop 1; `tier0_worlds.py`; revised the same day).
    [Galileo's inclined plane, the Third Day](preset:GALILEOS_INCLINED_PLANE) runs the apparatus of Two New Sciences,
    Third Day, pp. 178 to 179. The translation is Crew and de Salvio, 1914. It has a plank of 12 cubits lifted one and
    two cubits. The sliding ball's acceleration is g h / L (sin θ = h / L).

Rolling's 5/7 is Tier 6's. The first version set the run's (t/T)² beside the Third Day's own claims. It used a cubit of
0.5 m and a pulse of 1 s. Neither has a source, so the first version tested the run's arithmetic and left the plank
untested.

The preset now carries the cubit as the Florentine braccio's range. Its low end is 0.5506 m (the braccio da
terra; Vergara Caffarelli 2005, p. 7: 550.63 mm). Its high end is 0.5836 m (the braccio fiorentino of the Tuscan
tables of 1877). This is a labelled range; we took its sources as search summaries.

    Only the plank's seconds depend on it, as its square root. The pulse is gone: no figure depends on it. A third body
    is Drake's plane of folio 107v (2100 punti, lifted 60; the punto 0.94 to 29/30 mm, Drake's two readings). A watch sits at each of the folio's eight distances. The Evidence panel sets the folio's recorded distances (the first read
    as 33) beside constant acceleration. Chapter 2 gives two models that can judge the law (the least count, σ =
    √(m/12); a tenth of a beat added).

Three readings between 3σ and 5σ under the least count, every reading within 0.5σ
    under the beat, the rival uniform speed 8.5σ to 60σ away. That is Chapter 2's verdict.

    The unit the sliding plane implies, 0.473 s, stands beside Drake's beat of 0.55 s, printed without an uncertainty,
    and is undecided. A rolling ball, Tier 6's, implies 0.560 s. We add or change no assumption.

37. A0.2 made bendable: a lattice (2026-11-30, Stop 1; `mathematics/lattice.py`, `physics/kinematics/line_particle.py`,
    `simulation/bends.py`; [Cruising on a lattice](preset:CRUISING_ON_A_LATTICE),
    [Zeno's race on a lattice](preset:ZENO_ON_A_LATTICE)). A0.2 listed no check beyond the step. The bend "cell" is 0 m
    in our universe (continuous) or a length surely above 0 m. On the Euler step's line in `Particle1D.step` checks
    `enforce("A0.2", ...)`. It needs the place, v dt and a dt^2 to be whole numbers of cells. It uses
    `lattice.whole_cells`.

The range of length / cell holds an integer, so the ranges' outward rounding never refuses a whole number of cells.
    `Scene.add_object` refuses a place or a velocity off the lattice at the call. It says "only whole cells a tick exist
    (A0.2 bent)".

The lattice holds the bodies of one axis and no mass.

    Our universe keeps its refusals: the bend refuses a cell that may be zero or negative (A0.43). With the cell at 0 m, the engine admits every real place (`tests/test_stop01_bends.py`). The 100 000 steps of CRUISING_ON_A_LATTICE
    take about 30 s.

38. A0.17 made bendable: time that steps backward (2026-11-30, Stop 1; `Particle1D.step`, `Scene._checked_step_size`,
    `Scene.run`, `Scene._stop_reached`; [Time run backwards](preset:TIME_RUN_BACKWARDS)). The bend "forward" (ours) or
    "backward" turns the check on its line from "dt surely positive" to "dt surely negative". The scene's step-size
    check (A0.35) and its stop, which counts down, with it. The engine refuses a step of the wrong sign, naming the
    universe's sign. The declared error of A0.16 is the same for either sign.

    The round trip of a constant-acceleration throw misses its start by a T h, twice the forward truncation. The engine refuses a watch where time runs backward (its window brackets an event from before to after). It also refuses a body of more than one axis or with a mass: those steps run forward only. Our universe's refusal stays, tested.

39. A0.44 made bendable. It is a register that rounds or keeps. (2026-11-30, Stop 1; `mathematics/register.py` `held`,
    `rounded_to_nearest`; [A clock that rounds](preset:CLOCK_THAT_ROUNDS),
    [A clock without a least count](preset:CLOCK_WITHOUT_A_LEAST_COUNT)). The register's cut was the only rule.
    `held(quantity, places, rule)` chooses between three rules: "chop" (ours), "nearest" (a half going away from zero),
    and "exact" (no places lost). The engine refuses "nearest" for a range spanning a half tick, as it does a cut across
    a tick.

In 23 places a tenth is 838860.8 ticks. The cut lags 9.5367e-08 s a tick. The rounding leads
    2.3842e-08 s a tick, a fourth as far and of the other sign.

The exact register has no lag. The gate's error at 100 h
    is 575.546 m behind, 143.887 m ahead and 0 m. In CLOCK_WITHOUT_A_LEAST_COUNT the register line stays (23 places,
    used by no cut). The spec had none, since the lag reads a register's tick.

40. A0.8 made bendable: ranges that do not round outward (2026-11-30, Stop 1; `mathematics/quantity.py`
    `outward_rounding`, `simulation/scene.py` `step`, `simulation/bends.py`;
    [Ranges that miss the truth](preset:RANGES_THAT_MISS)). The arithmetic of ranges is the topic whose alternate
    universe the specs left to the owner. Note 94: the coordinating session decided to build it as the spec's section 5
    proposes. `quantity.py` enforces A0.8 through every `nextafter`, the radius's growth `_up` and the rounding bound
    `_half_ulp`. Each now reads one switch, `outward_rounding(on)`, which is on in our universe and off in a universe
    that bends A0.8. The Scene reads its universe's rule on the line of `Scene.step` and steps in that arithmetic.

    With the switch off, a sum's or a product's ends are where the float arithmetic put them and the code counts no rounding error. A body at 1 m/s stepped by 0.1 s reaches x = [1.3, 1.3000000000000003] m at 13 steps. The exact 1.3 lies below the lower end (the float 1.3 is 4.4e-17 above it), where our range [1.2999999999999994, 1.300000000000001]
    holds it. At step 18 (t = 1.8 s) the bent run's own validation against the calculator (A0.9) finds the ranges not
    overlapping and refuses a correct motion. Our universe is unchanged, bit for bit: `tools/compare_runs.py`. Not
    built: A0.7 (a world of fewer bits needs a quantity type of another width) and A0.9 (a world comparing by equality).

41. A watch on a reading's extremum (2026-12-01, the language's build sprint B6, `docs/project/plans/language_spec.md`
    section 12, decision D26). The watches find crossings: a difference changes sign, and the scene notices the step
    that changed it. The top of a throw is no crossing of a position. Only the calculator finds the zero of the velocity
    that marks it. `Scene.watch_extremum(object_id, reading, axis, kind)` adds the watch of a body's position or
    velocity at its maximum or its minimum.

`reading` is `"position"` or `"velocity"`, `kind` is `"max"` or `"min"`. The
    watch's kind reads "position maximum" and so on, with no target.

    A position's extremum lies where its velocity is zero. The step's quadratic places the vertex at $t = t_0 - v_0/a$
    (A0.15). The vertex is the watch's moment when it falls in the step taken, $t_{\mathrm{before}} < t \le t_{\mathrm{now}}$, and the scene notices it at that step's end. Its window is the vertex's range, from the ranges of $v_0$ and $a$. The velocity's model error widens it, as it widens a velocity watch's moment (A5.28).

Its value is the hull of the height over the window. The height at the window's two ends and at the vertex, widened by
    the chord's bulge $|a|\,w^2/8$, where $w$ is the window's width.

    A velocity's extremum has no closed-form moment: it lies where the acceleration changes sign, at a step's end, which
    the crossing machinery of A0.28 locates. Its value is the velocity's hull over the window that crossing proves. It
    carries no validation against the calculator, which has no moment for it. The event's `value` is a new slot of
    `Occurrence`, None for every other watch. A ball thrown up at 20 m/s on the Earth's surface pull has its top at 2.04
    s, in the step that ends there.

    The window $[2.0366135436, 2.0366135682]$ s holds the calculator's $v_0/g_R = 2.0366135559$ s, with radius
    $1.2 \times 10^{-8}$ s. The value $[20.3661349459, 20.3661361722]$ m holds $v_0^2/(2 g_R) = 20.3661355590$ m. Under
    relativity the engine refuses the call, since it has no closed-form moments there. We add no assumption: the extremum rests on A0.15, cited on the line of the vertex and tested by `tests/test_tier0_extremum.py`. The
    velocity's window rests on A0.28.

## Methods and proofs

Each heading is a function or module of Tier 0 whose docstring was longer than six lines. The docstring now says what
the code gives, takes and enforces. Its derivation or proof stands here whole (stop 1, step 11).

### `tier0_thought.py`, the module

```text
Tier 0's thought experiments: scenes that make the lesson's laws vivid on a line.

Achilles runs down the tortoise through Zeno's infinitely many steps in a finite
time; a cat chases a mouse on a ship's deck and on the quay, and the chase is the
same chase; a ball dropped and a ball thrown up meet at one moment on the Earth,
the Moon and Jupiter, whatever each world's pull. Each build function calls the
Scene's public methods and nothing else, written out in full so its explainer can
show the very same code.
```

### `tier0_history.py`, the module

```text
History's examples of numbers and small mechanics, each with the figures its source gives.

The Patriot's clock at Dhahran, cut after 23 binary places; Galileo's folio 107v in punti and
beats; Sagredo's rule of a speed in proportion to the distance fallen, which never starts;
and Leibniz's two bodies of 1686, one pound fallen four feet and four pounds fallen one foot.
Each build function calls the Scene's public methods and nothing else, written out in full so
its explainer can show the very same code.

Derivation: docs/notes/tier_notes/tier0.md, "A clock that chops" and "A speed in proportion to the
distance"; docs/notes/tier_notes/tier3.md for Leibniz.
```

### `records.py`, the module

```text
Records of measured figures: each with its source, its value and its standard uncertainty.

A measured figure keeps the standard uncertainty its source states. A proven range is
built from it with SIGMAS standard uncertainties either side (A0.40). The constructors
here take a figure as its source prints it, as decimal text, and read the uncertainty's
kind; the comparisons with a theory and the data sets stay in simulation/data.py, which
re-exports every name below so that existing imports keep working. Conventions:
docs/guides/data.md.

This module is Tier 0's (re-opening 20 in docs/notes/tier_notes/tier0.md): a record needs only the
arithmetic of `quantity`, and the engine's constants (CODATA) read from it.
```

### `rate_law.py`, the module

```text
A velocity given by place: the rate law v = k x, stepped by forward Euler.

Sagredo's rule in Galileo's Two New Sciences makes the speed of a falling body
proportional to the distance it has fallen. Its exact motion is x(t) = x0 e^(k t),
so a body that starts at x = 0 stays there.

Derivation: docs/notes/tier_notes/tier0.md, "A speed in proportion to the distance".
```

### `rate_law.py`, step

```text
Advance by dt with forward Euler, declaring the error it leaves out (A0.45):

    x += k x dt, its range widened by |x| u^2 / (2 (1 - u)), u = |k dt| < 1

The exact step multiplies x by e^(k dt); e^w - 1 - w is at most w^2 / (2 (1 - |w|)) for
every real w with |w| < 1, so u is |w| = |k| |dt|, whichever the sign of dt (A0.17).
```

### `line_particle.py`, Particle1D

```text
A point moving along one straight line (A0.13).

x: position, in m
v: velocity, in m/s, positive toward +x
a: acceleration, in m/s^2, held through each step

Each is a Quantity whose dimension is checked when it is set. The particle holds
nothing else: no size or second axis (A0.13), no mass (A0.14), no clock (A0.1).
```

### `line_particle.py`, step

```text
Advance by dt with forward Euler, declaring the error it leaves out (A0.16).

    x += v*dt, its range widened by 0.5*|a|*dt**2
    v += a*dt

a is held through the step (A0.15). The step reads x, v, a and dt alone (A0.3, A0.4).
dt comes from the one clock and must be surely positive (A0.1, A0.17).
```

### `line_closed_form.py`, the module

```text
The calculator: motion under constant acceleration, in closed form.

    v(t) = v0 + a*t
    x(t) = x0 + v0*t + 0.5*a*t**2

Each answer's range holds the exact value for the inputs given. The calculator is
the reference a stepped particle is checked against, and it moves nothing (A0.18).

Derivation: docs/notes/tier_notes/tier0.md, "Kinematics in closed form: the calculator".
```

### `line_closed_form.py`, _real_roots

```text
The real roots t of the quadratic, ascending.

    p*t**2 + q*t + r = 0, with p in m/s^2, q in m/s, r in m

A tangency within the ranges gives one root, its range covering both roots it might be.
An equation that holds at every t has no root (A0.19).
One whose leading coefficients may be zero is refused (A0.11).
```

### `tier0.py`, the module

```text
Tier 0's engine assumptions, each with the code that enforces it and the test that checks it.

The enforcing code cites the id back on the line of its check, and
tests/test_tier0_assumptions.py fails if a named code or test is missing or uncited.
A0.1 to A0.4 are the spec's Foundational Assumptions Registry, and A0.5 onward are
Tier 0's own. The simulation layer's registry adds those it enforces itself.
```

### exp: e^u for one binary64 number, as a range (`rate_law.py`, `exp`, `_exp_point`)

Claim. For every binary64 number u with |u| at most 700, `_exp_point(u)` is a range holding e^u.

Proof. Write u = m 2^e with 1/2 <= m < 1 (`math.frexp`, which splits the bits and rounds nothing), so |u| < 2^e. Take s
= max(0, e + 6) halvings and r = u / 2^s, exact because 2^s is a power of two. Then |r| < 2^-6. Taylor's theorem with
Lagrange's remainder gives e^r = sum_{k<10} r^k / k! + e^xi r^10 / 10!, with xi between 0 and r. So e^xi <= e^(2^-6) <
2, and the tail is at most 2 |r|^10 / 10!.

We take the sum in `Quantity` arithmetic. So each term and each addition carries its own outward rounding. The code
computes the tail bound in `Quantity` too, with 10! = 3628800 an integer exact in binary64, and its upper end widens the
sum. Last, (e^r)^(2^s) = e^u. The range of a square holds the square of every member of the range, so s squarings keep
the enclosure.

The bare calls in the function are `math.frexp`, exact by construction. The integer arithmetic of the halving count. The
code no longer has the former `ceil(log2 |u|)` and `factorial(10)`, because the library rounds log2. It could return a
count one too low for a u above a power of two. QED.

Where the function is used: `rate_law.exp` for A0.45's exact motion x0 e^(k t). Tier 12's `exponential.exp` is the
general one; Tier 0 cannot import it.

### The register: a number cut after k binary places (`register.chopped`)

Claim. A tick t held in a register of k binary places is floor(t 2^k) / 2^k, and its shortfall is in [0, 2^-k).

Proof. The register keeps the integer floor(t 2^k) of binary places and none beyond. So the held value h satisfies h <=
t < h + 2^-k, hence 0 <= t - h < 2^-k. For t = 1/10 and k = 23, floor(2^23 / 10) = 838860 and h = 838860 / 2^23, so t -
h = (2^23 / 10 - 838860) / 2^23 = 0.8 / 2^23 = 0.1 2^-20 s (since 0.8 = 0.1 2^3 and 2^3 / 2^23 = 2^-20), the loss of one
tick of the Patriot's clock. After n ticks the lag is n times that, exactly, since the register counts whole ticks
(A0.46). The engine refuses a range that spans a tick of the register, since two members of the range would be cut to
different counts (A0.44).

### Dimensions: exponents of the base units (`quantity.Dimension`)

Claim. Products and quotients of quantities add and subtract the exponent vectors of their dimensions; sums are defined
only for equal vectors (A0.8, A0.11).

Proof. A dimension is a vector of integer exponents (m, s, kg, ...). The product of two quantities of dimensions d1 and
d2 has the unit product, whose exponents are the sums d1 + d2. The quotient subtracts them. The power n multiplies by n.

These are the laws of exponents a^p a^q = a^(p+q), a^p / a^q = a^(p-q), (a^p)^n = a^(pn). They hold for each base unit
separately, because the base units are independent. A sum x + y of unlike dimensions has no meaning, since no unit is
common to both terms. So the engine refuses it. This is the check the type makes on every addition. The test compares
the exponents as exact integers, so no rounding enters.

## Stop 1: the Tier 0 presets built from the specs

The specs of `docs/project/stops/stop01_specs.md`, section 3, built in `simulation/presets/tier0_stop01.py` with their
explainers and programs (`worlds/tier0/`). Each is a family member of `stop01_families.md`:

- [Cruising at five speeds](preset:CRUISING_SWEEP)
- [Two cars that may have met](preset:TWO_CARS_THAT_MAY_HAVE_MET)
- [The meeting of two ranges](preset:MEETING_OF_RANGES)
- [A chase at equal speeds](preset:CHASE_AT_EQUAL_SPEEDS)
- [A range in motion](preset:RANGE_IN_MOTION)
- [Galileo's own roots on folio 116v](preset:GALILEOS_TRUNCATED_ROOTS)
- [Range by its input](preset:RANGE_BY_ITS_INPUT)
- [Galileo's cabin: the jump fore and aft](preset:GALILEOS_SHIP_CABIN)
- [The deck jump at five ship speeds](preset:DECK_SPEED_SWEEP)
- [A ship that flutters](preset:SHIP_THAT_FLUTTERS)

- [Zeno's race at four speed ratios](preset:ZENO_SPEED_RATIOS)
- [The tortoise speeds up](preset:TORTOISE_SPEEDS_UP)
- [A timed finish](preset:TIMED_FINISH)

Three specs stopped at their checks. We corrected their expected values by hand, then built them. ZENO_SPEED_RATIOS
(T0-05; the spec wrote the tortoises at 10 s as 105, 102, 101 and 100.1 m. Those are 100 + v t at 1 s. The correct
places are 150, 120, 110 and 101 m). TORTOISE_SPEEDS_UP (T0-06; the spec wrote 110.5 m for 115 m at 10 s).

TIMED_FINISH (T0-09; at a step of 0.01 s the windows are 0.008 s apart, so B wins. The spec wrote a touch). The specs
carry the corrections under each preset. GALILEOS_TRUNCATED_ROOTS builds its five roots from the dataset's punto. The
record CALCULATIONS_116V is now in `simulation/datasets/galileo.py`.

### `tier0_bends.py`, the module (moved whole from the docstring of `simulation/presets/tier0_bends.py`, Stop 1)

```text
Tier 0's alternate universes, built at Stop 1: the assumptions of Tier 0 a scene may bend.

CRUISING_ON_A_LATTICE and ZENO_ON_A_LATTICE bend A0.2 (space and time are continuous) to a lattice of cells;
TIME_RUN_BACKWARDS bends A0.17 (time steps forward); CLOCK_THAT_ROUNDS and CLOCK_WITHOUT_A_LEAST_COUNT bend
A0.44 (a register keeps a set count of binary places). Each build function calls the Scene's public methods
and nothing else. Derivation: docs/notes/tier_notes/tier0.md, entries 37 to 39.
```


### `tier0_history.py`, the module (moved whole from the docstring of `simulation/presets/tier0_history.py`, Stop 1)

```text
History's examples of numbers and small mechanics, each with the figures its source gives.

The Patriot's clock at Dhahran, cut after 23 binary places; Galileo's folio 107v in punti and
beats; Sagredo's rule of a speed in proportion to the distance fallen, which never starts;
Derivation: docs/notes/tier_notes/tier0.md, "A clock that chops" and "A speed in proportion to the
distance"; docs/notes/tier_notes/tier3.md for Leibniz.
Proof: tier0.md, "Methods and proofs", `tier0_history.py`, the module.
```


### `tier0_worlds.py`, the module (moved whole from the docstring of `simulation/presets/tier0_worlds.py`, Stop 1)

```text
Tier 0's worlds, built at Stop 1: the historical apparatus a family lacked.

Galileo's inclined plane as the Third Day of the Two New Sciences tells it (pp. 178 to 179): a plank
of 12 braccia lifted 1 and 2, a ball timed down it and down its fractions. The Third Day prints no
reading; the record the run is set beside is folio 107v's eight distances, on Drake's reconstruction
of the plane (2100 punti long, lifted 60 punti), under the two models of the folio's errors of
docs/book/earlier/02-falling.md section 2.9 that can test the law of squares.
Derivation and sources: docs/notes/tier_notes/tier0.md; dossier docs/lab/experiments/GALILEO_PLANE.md.
```


### `tier0_worlds.py`, _plane_evidence (moved whole from the docstring of `simulation/presets/tier0_worlds.py`, Stop 1)

```text
Folio 107v's eight distances, the record, beside the run's plane: constant acceleration gives
d = k n^2 at the equal times n u, k the scale fitted to the folio under the model (the one constant
taken from the readings, seven degrees of freedom left to test the squares). Under each model of
the folio's errors that can judge the law (the least count and a tenth of a beat; the table's own
scatter is fitted to the law, and judges nothing about it), the squares' separation reading by
reading; the rival of a uniform speed c n, fitted the same way; and the unit the run's plane
implies beside Drake's beat of 0.55 s, which he prints without an uncertainty (undecided).
The Third Day itself prints no reading; its claims are not tested here.
```

## Assumption records: the long statements (sprint 2)

The registry's records keep the short statement, the kind, the limit and the bend. This keeps the long statement as it
stood before the rewrite, whole, one heading per id.

### A0.1 One clock for everything (spec A4)

Time is a single universal scalar t, identical for every object. A particle keeps no clock of its own, and whoever steps
it supplies the time step. So one clock can drive every particle at once.

### A0.2 Space and time are continuous (spec A6)

Positions, velocities, accelerations and times are finite real numbers. The one discreteness is the time step dt chosen
to compute with. It is a passage from the continuous motion, with its model error declared at each step. For a particle
with a constant a, the step's error is |a| dt^2 / 2 (A0.16). Its criterion is |a| dt^2 / (2 L) against the length L in
which the code reads the answer. For the rate law, u = |k dt| below 1/2 and the error |x| u^2 / (2 (1 - u)) (A0.45).

The float's rounding and the register's cut are the other passages (A0.8, A0.44), each with its bound
(docs/notes/tier_notes/tier0.md, Passages from the discrete to the continuous). Bendable (A0.43, Stop 1): a lattice of
cells, whole cells for a place and whole cells a tick for a velocity. The Euler step's line reads it
(mathematics.lattice.whole_cells). The engine refuses a place or a velocity off the lattice at the call, naming A0.2.

### A0.3 The system is closed (spec A7)

The engine computes a particle's next state from its own position, velocity and acceleration and the time step, and from
nothing else.

### A0.4 Motion is deterministic (spec A8)

The same start and the same steps give the same numbers, bit for bit. The engine runs on arithmetic alone, with nothing
random and no hidden state. The one state the engine keeps between calls is the enforcement regime. Only a
`with lifting(...)` block its caller writes sets it, and the block restores it when it ends; our universe holds outside
every block. A run that no check refuses gives the same numbers, bit for bit, in either mode.

### A0.5 Dimensions are checked

Every physical number carries its dimension, a product of powers of the base dimensions. Length and time are Tier 0's.
Mass came in when Tier 2 opened, temperature when Tier 12 opened, and current when Tier 11 opened. Quantities of
different dimensions are never added, subtracted or compared. Each physical role needs its own dimension.

### A0.6 SI units

The engine holds values in SI units: metres, seconds, from Tier 2 kilograms, from Tier 12 kelvins and from Tier 11
amperes. A quantity's unit is the SI unit of its dimension. No other unit exists to hold it in.

### A0.7 Binary64 arithmetic

Arithmetic is IEEE 754 binary64, rounding to nearest, ties to even, with gradual underflow. Every error bound is proven
for that arithmetic. The engine checks it when it loads. It keeps a subnormal result (flush-to-zero gives 0). It reads a
subnormal operand (denormals-are-zero gives 0). The gap above zero is 2^-1074.

### A0.8 Every range holds the truth

Every result's range holds the exact value of what it stands for. A quantity stores its nominal value, the number the
simulation steps. A proven lower and upper end: the exact value lies in [lower, upper], and so does the nominal value.
The code derives the radius from them, as max(value - lower, upper - value) rounded upward. A sum's and a difference's
ends are the sums of the operands' ends rounded outward by the sign of TwoSum's exact error.

Every other operation finds a value and a radius and stores the ends value -/+ radius rounded outward. The code counts
its rounding error exactly where an error-free transformation applies. Where none does, half an ulp bounds it. Where the
result is so small that half an ulp would itself round to zero, 2**-1074 bounds it. The code spreads the operands'
ranges through, and rounds every radius upward. Bendable (A0.43, Stop 1): a universe whose ranges do not round outward
(quantity.outward_rounding), read on the line of Scene.step.

### A0.9 Validated by overlapping ranges

Physical quantities are never compared with ==; two agree when their error ranges overlap, and a phenomenon passes
validation only when its range overlaps the reference's.

### A0.10 Inputs mean what they say

A plain number is the binary64 value it is, exactly. An integer binary64 cannot hold is a range holding it, its nominal
value the nearest float. A decimal meant exactly enters through decimal(), with the gap to its binary value as its
range. A measured figure enters through quoted(), with half a unit of its last digit. The engine refuses text that is no
decimal figure, whatever came before it. The functions of quantities (sqrt, agrees, between, widened_by) take a Quantity
and refuse a plain number by name.

### A0.11 No guessing

Where an error range is too wide to decide what an operation needs. Such cases include a divisor that may be zero, a
square root of what may be negative, an acceleration that may be zero. A discriminant that may be negative. A comparison
whose two ranges overlap is another. The engine raises IndeterminateError. A comparison is true when every member of the
first range stands in the relation to every member of the second, false when none does.

### A0.12 Quantities do not change

A quantity, once made, never changes; motion changes a particle by giving it new quantities.

### A0.13 A point on a line

A particle is a point on one straight line: a position, a velocity and an acceleration along it. Their signs give
direction along the line, and nothing else: no size, no shape, no second axis.

### A0.14 Falling does not depend on the body

How a particle accelerates is given outright. Nothing about what it is derives that. A particle carries no mass or any
property that could make two bodies dropped together fall apart. That is Galileo's result, built in.

### A0.15 Acceleration is constant through a step

A particle's acceleration holds from the start of a step to its end. It changes only between steps, and Euler's error
bound is proven for exactly that.

### A0.16 Forward Euler, its error declared

Forward Euler is Tier 0's one integrator: the position moves at the velocity the step began with, then the velocity
gains a*dt. The code adds its truncation error, at most 0.5*|a|*dt**2 a step, to the position's range, and the position
itself receives no correction.

### A0.17 Time steps forward

A time step must be surely positive. In our universe the engine refuses zero, negative, or possibly either. Lifted
(creative mode), a step surely negative runs the same Euler step backward. Its bound holds: for a constant a, x(t + h) =
x + v h + a h^2 / 2 for every real h. So the truncation of A0.16 encloses it. The rate law's bound |w|^2 / (2 (1 -
|w|)), w = k dt, holds for either sign of dt (creative_mode.md, section 3). Bendable (A0.43, Stop 1): a universe whose
step is surely negative, read on the step's line and the scene's.

### A0.18 The calculator is a reference

The closed forms never move a particle. They are the exact reference against which the stepped motion passes validation.

### A0.19 Resting is not arriving

A body at rest at a place for all time has no moment of arriving there. Two bodies moving as one have no moment of
meeting: the calculator gives none.

### A0.20 One number is one number

A quantity less itself is exactly zero, even when its range is wide. And a decimal gives the same number each time the
author writes it. So decimal() returns one quantity for it. Two bodies given -9.8 m/s^2 fall at one rate, their
accelerations' difference exactly zero, a range of radius zero.

### A0.21 Continuity brackets every event

Motion is continuous. A body surely on one side of a place at one moment and surely on the other later has passed it in
between. That bracket is the window against which the check validates an event.

### A0.22 One clock per scene

A scene has one clock. Each step advances it once and moves every body by the same time step at once. So the scene takes
every reading at the same moment (the spec's A0.1, held by the scene).

### A0.23 Bodies never act on one another

Each body steps on its own particle, and no body's step reads another body. A body moves the same alone or in company
(the spec's A0.3, held by the scene).

### A0.24 Every run starts at t = 0

A scene starts at t = 0, and Reset returns it there, every body at its start, every record cleared.

### A0.25 Edits at the start set the start

An edit of a body's position, velocity or acceleration at the start sets its start. An edit later changes its motion
from that moment on, and Reset discards it.

### A0.26 Scheduled changes add to the acceleration and land on a step

A body's acceleration is its given acceleration plus the sum of its scheduled changes in force. A change adds its
acceleration from its moment, until its end if one is given, on top of what the body already has. Each change takes
effect at the first step boundary whose time range reaches its moment or its end, since acceleration holds through each
step (A0.15). The engine refuses to schedule a moment already passed. Re-opened in Tier 0 (re-opening 12): a change once
replaced the acceleration.

### A0.27 Events are noticed at a step's end

The simulation notices an event at the end of the step whose nominal values cross it; starting exactly at the watched
value is no event. The nominal comparison is a labelled estimate, named nominally_below, which proves nothing (owner's
item 76).

### A0.28 Every event has a proven window

An event lies after the last boundary at which the watched difference was surely on the side it came from. It lies
before the first at which it was surely on the other. A copy of the scene runs ahead to find the second. The scene
itself does not move.

### A0.29 Every step is checked

After every step every body's simulated ranges must overlap the calculator's. If they do not, the engine finds an error
bound broken, and the step raises ValidationError.

### A0.30 An event is validated by its window

The check validates an event when its window holds the calculator's moment and every watched body's ranges over the
window hold the calculator's states. The check refutes it when they do not, and leaves it undetermined when the window
or the moment is missing.

### A0.31 Nothing stops a body

At Tier 0 bodies pass through every place and through one another: the ground at x = 0 is a place that stops no body.
Two bodies may be at one place at once.

### A0.32 The calculator follows the same history

The calculator's motion for a body starts from the body's start. It takes every edit and every change of acceleration at
the moment the simulation does, in closed form.

### A0.33 A run has a limit

run() steps to the scene's stop, a finite one: at its time limit, or after RUN_STEP_LIMIT steps. It stops and reports
that it did not reach the stop. The engine never reaches a stopping time at or before now. run() takes no step and
reports that it did not reach the stop.

### A0.34 Names and colours are not physics

A body's id, name and colour are authoring facts: they change nothing in its motion.

### A0.35 A step size is a surely positive time

The scene's step size is a time and surely positive, as every time step is (A0.17).

### A0.36 A jump is no motion

Moving a body by hand, an edit of its position or velocity mid-run, is no motion: its watches start over from that
moment. So the jump crosses nothing and no window reaches back across it.

### A0.37 What depends on a body leaves with it

Removing a body removes every watch, scheduled change and stop that depends on it.

### A0.38 Events pair in order

The check compares the k-th event the simulation notices for a watch with the k-th moment the calculator reaches for it.

### A0.39 A refusal names the assumptions it enforces

When the scene refuses a call or a step fails its check, the code that raised it names the assumptions behind it. The
code keeps the ids on the line nearest above the raise, if the registry names that function as enforcing. Where the code
cites nothing there, the failures that caused it give them, and then the innermost registered enforcer the failure
passed through. The sandbox names them beside the reason and flags them in the Assumptions panel, with the moment.

### A0.40 Measured figures keep their uncertainty; comparisons with them are statistical

A measured figure enters with its source and the standard uncertainty sigma its source states, one standard deviation.
Older sources give a probable error, which the code converts: sigma = PE / 0.6745. A stated maximum a, the bound a
source gives its error, reads as a rectangular distribution, sigma = a / sqrt(3) (JCGM 100:2008, section 4.3.7). Its
range spans 3 sigma either side. A theory's prediction, a proven range, agrees with it when some value the prediction
allows lies within 3 sigma. It disagrees when every value lies beyond 5 sigma, and is in tension between.

Each verdict is statistical: a measurement proves no range. A figure printed without an uncertainty takes its sigma from
the scatter of its table about a model, labelled so (it cannot test that model). Otherwise it is a statement.

Every comparison with it is undecided. A measured bound is an upper limit. A prediction beside it passes when some value
it allows lies below the bound.

Otherwise the engine excludes it.

A truncated theory carries its model error m beside its numerical range. It is a labelled standard uncertainty (the
first omitted term, a sourced estimate, or a fit's residual). A comparison combines it with the measured sigma in
quadrature, sqrt(sigma^2 + m^2).

### A0.41 Current is a base dimension, in amperes

Current is a base dimension beside length, time, mass and temperature, held in amperes. A coulomb is an ampere second, a
volt a kg m^2/(s^3 A), a tesla a kg/(s^2 A). The engine refuses to add a charge to a time. Added when Tier 11 opened
(the SI of 2019 fixes the elementary charge exactly).

### A0.42 Temperature is a base dimension, in kelvins

Temperature is a fifth base dimension beside length, time and mass, held in kelvins. The engine refuses to add a
temperature to an energy. Boltzmann's constant, in joules per kelvin, turns one into the other. Added when Tier 12
opened (the SI of 2019 fixes the constant exactly).

### A0.43 A scene's universe: an assumption bent is bent where it is enforced

A scene may bend an assumption its tier registers as bendable. The registry records our universe's rule, the parameter
that bends it, and its allowed range. The bend is a value of that parameter within its allowed range, chosen before a
run or at any moment as its registration says. The engine refuses any other value, and refuses a bend that would leave
outside its rule something the scene already holds.

The code that enforces the assumption reads the scene's rule on the
line of its check. A refusal there names the assumption and the bend. A conservation law a bend withdraws is no longer
promised.

The Laws table names the bend. Our universe's value unbends it.

### A0.44 A register keeps a set count of binary places

A number held in a fixed-point register is cut toward zero after its binary places, exactly. For example, 1/10 s in the
Patriot's 23 places is 838860/2^23 s, short by 0.1 x 2^-20 s. A range that spans a tick of the register has two possible
cuts, so the engine refuses it. Added when Tier 0 was re-opened for the history of numbers (GAO/IMTEC-92-26). Bendable
(A0.43, Stop 1): a register that rounds to the nearest place or keeps its number exactly (mathematics.register.held).

### A0.45 A velocity may be given by place: the rate law v = k x

A RateParticle1D has its velocity given by its place, v = k x, with k in 1/s. This is Sagredo's rule of a speed in
proportion to the distance fallen. A0.14 holds for it in a new form: nothing about the body derives its motion, which
the law gives outright. Forward Euler steps it, x += k x dt, and declares its error, |x| u^2 / (2 (1 - u)) with u = |k|
dt, refused unless u < 1/2. Its exact motion is x0 e^(k t). Added when Tier 0 was re-opened for Galileo's refutation
(Two New Sciences, Third Day).

### A0.46 A clock register counts whole ticks

A scene may keep its time as an embedded computer did: a count of ticks times the tick as a register holds it (A0.44).
The scene's clock stays exact; the register's time and its lag behind the clock, n times the tick less its cut, are
readings. The count is the time over the tick. The engine refuses a time that is no whole number of ticks.

### A0.47 A body on a rate law moves by its law alone

A body whose velocity is k x lives on a line. The engine steps it with the rest, on the one clock, and checks each step
against x0 e^(k t). It takes no given velocity or acceleration, scheduled or set. No watch: its law gives both, and its
calculator has no closed-form roots.

### A0.48 A bare number leaves a quantity only when exact

A quantity of radius 0 converts to its value, which is its exact value (A0.8). A ranged quantity has no single number,
and the engine refuses float() of it. The exact value is any member of an interval of positive width.

One float would state one of them without proof. A caller that needs the nominal midpoint reads .value. One that needs a
proven bound reads .lower or .upper. Added in the rigour sweep (sprint F4).

### A0.49 One named check for every refusal, on one thread

Every refusal goes through enforce(id, holds, message, error, lift=kind). The id travels in the message and on the
exception. A condition the ranges cannot decide raises, naming the id and A0.11 in every mode.

A check of kind HELD, or
of an assumption the ledger does not lift, raises in every mode. In creative mode, inside a `with lifting(ledger):`
block, the engine records a liftable check that fails, and the run goes on. The engine runs on one thread: the regime is
a module list, read by the thread that pushed it. So no module of engine/ or simulation/ starts another thread or
process that would run a check outside the block.

The exceptions are the offline precomputation of simulation/neptune.py, which runs no Scene and whose worker processes
run in our universe. The lattice of a film of light (simulation/film_readings.light_frame), whose workers compute
Lienard and Wiechert's terms with c and k passed in. Only for a scene that bends no law outside a lifting block. The one
thread reads any other scene's lattice.

### A0.50 A body that lands stays where it landed

A run stops at one event. A scene of several flights has several landings: the 15 degree ball of COMPLEMENTARY_ANGLES
lands at 1.05 s, the 75 degree ball at 3.93 s. A run that stops at the last lets the first fall on to 55 m below the
ground. Tier 1 has no floor (a static body is Tier 7's, A7.1).

So the landing is an idealization of the scene. `rest BODY from WATCH` (`Scene.rest_when`) says that from the moment the
watch fires, the body keeps the place the event's window proves (A0.28). It has no velocity and no acceleration. The
others run on.

The user edits the body by hand at that moment, as `set_acceleration`, `set_velocity` and `set_position` allow (A0.25,
A0.26). So its calculator begins a stretch of rest there and its own watches begin again from now (A0.36). A body with a
mass is also taken out of every field's set (A5.15), so that no field moves it. The body pushes nothing: it is no
contact force. The place is a range, the hull of the body's places over the event's window, so its landing height holds
zero.

A reset returns the body to its start and its fields. Shown: COMPLEMENTARY_ANGLES ends with its 15, 30, 45 and 60 degree
balls at 20.38, 35.29, 40.74 and 35.28 m. Each is at rest with a height within a millimetre of the ground. Before, the
15 degree ball ended at 55.65 m down.
