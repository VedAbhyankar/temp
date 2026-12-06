# Tier 2: Newtonian dynamics (F = ma)

A push of 200 N, held for 2 s, sends a 20 kg shopping cart off at 20 m/s and a 1000 kg car at 0.4 m/s. Tier 1 could move
both once the scene gave it their accelerations, 10 and $0.2 \mathrm{m}/\mathrm{s}^2$. But it had no word for the push
and none for the heaviness that makes the car fifty times harder to speed up. Tier 2 supplies both, with Newton's three
laws. The laws read like plain statements of fact.

Two of them are partly definitions: the first fixes the frames in which we describe motion, the second fixes what mass
and force are. Read carefully, each law still says something nature could have refused. Each can be bent in the sandbox
to watch the world go wrong:

- a pair of pucks drives itself through space;
- a feather falls faster than a hammer;
- an apple drifts away from the passenger who let it go.

Tier 2's bodies are *bodies with a mass*. Each has a mass m. Forces, vectors of newtons, act on it. And its acceleration
is the sum of the forces over its mass. The calculator still follows each body in closed form, now from $a = F/m$ over
each stretch in which the forces stay the same. The engine checks every step against it on every axis.

## Terms

The terms of Tiers 0 and 1 hold unchanged:

- *the simulation*, a step of length *dt*, *the calculator*;
- a range and two ranges that *agree*, *the declared error*;
- *a watch*, its event and *its window*, *validated*;
- *a vector*, one number per axis.

*A body with a mass* moves under the forces on it. *A body without a mass*, Tier 0's
  and Tier 1's, has an acceleration the scene gives it. *A named force* is a push on one body that lasts until you
  change or end it. *A pair* is a force on one body and its exact opposite on another, which you set, schedule and end
  together. *The Laws table*, in the Environment panel, reads after every step the total momentum, energy and angular
  momentum of the bodies with a mass. It sets each beside its value when the present stretch began, and says whether
  each one holds.

## 1. The first law: the frames in which a body left alone keeps its velocity

Newton's first law, in Andrew Motte's translation of the *Principia* (1729), reads:

> "Every body perseveres in its state of rest, or of uniform motion in a right line, unless it is compelled to change that state by forces impress'd thereon."

As an equation: a body on which the net force is zero keeps its velocity,

$F = 0$  ⟹  $\mathrm{d}v/\mathrm{d}t = 0$.  {#eq:first-law}

### Why it must be so

Galileo rolled a ball down one inclined plane and up a facing one. It climbed nearly to the height it started from,
whatever the facing plane's slope. With a gentler slope it ran farther to reach that height. With the facing plane laid
level there was no height to reach. It ran on, slowed only by the roughness of the plane and the air. The sources are
*Dialogue Concerning the Two Chief World Systems*, Second Day, and *Two New Sciences*, Third Day and the opening of the
Fourth.

Continuing needs no cause. Only a change of velocity needs a cause. The first law calls that cause a force.

Read as a law about every frame, the first law is false. In Tier 1's [One ball, two trains](preset:ONE_BALL_TWO_TRAINS),
a ball goes up beside a train that speeds up at $2 \mathrm{m}/\mathrm{s}^2$. It comes down 1 m behind the passenger's
hand. Seen from that train, a ball with nothing pushing it accelerates backward. In a frame that accelerates at A
relative to a frame where the first law holds, every body's acceleration reads

$$ a' = a - A, $$ {#eq:accelerating-frame}

so a body with no force on it has $a' = -A$. The first law so picks out a class of frames. An *inertial frame* is
one in which a body on which no force acts keeps its velocity. The law's content is that such frames exist (Ludwig Lange
named them in 1885). By Tier 1's Galilean transformation, a frame moving at a steady velocity u relative to an inertial
frame has $a' = a$, so it is inertial too.

There are infinitely many inertial frames, each moving steadily relative to the others. No experiment picks out one of
them as the frame at rest.

### The numbers

[No net force, no change](preset:FIRST_LAW) slides a 0.17 kg puck at 3 m/s with no force on it. Beside it, a 20 kg sled
moves at 2 m/s. Two ropes of 40 N each pull it ahead and hold it back. The puck's velocity carries a range of exactly
zero at every step. So does the sled's velocity until the rope behind lets go at 5 s. The net force is a vector of exact
zeros, and so is the acceleration. Euler's step adds zero to the velocity bit for bit (A2.6).

### What breaks without it

A passenger on the speeding train who took it for an inertial frame would see a backward force on every body. The force
is $m \times  2 \mathrm{m}/\mathrm{s}^2$, in proportion to its mass, from no source. It is a *fictitious force*, the
price of describing motion from the wrong frame.

The engine adds none (A2.10). The engine takes its scene's frame to be
inertial, and in Tier 2 nothing can test that, since no frame in the scene accelerates. A check that can fail is open
work (HANDOVER, section 8, item 4). It would be a scene seen from an accelerating frame or a turning one, where the
first law fails until we count the fictitious forces.

### Where it holds

The ground is an inertial frame only nearly. The Earth turns once a sidereal day,
$\omega  = 7.292 \times  10^{-5} \mathrm{rad}/\mathrm{s}$. So a place on the equator accelerates toward the axis at
$\omega^2R = (7.292 \times  10^{-5} \mathrm{s}^{-1})^2 \times  6 378 137 \mathrm{m} = 0.0339 \mathrm{m}/\mathrm{s}^2, 0.35$%
of the pull of gravity. Foucault's pendulum (1851) turns its plane of swing with the Earth's turning. A ball dropped 20
m at the equator lands about $\frac{1}{3} \omega  g t^3 = 2.0 \mathrm{mm}$ east of the point below it.

The scene takes its frame as inertial and leaves this out. It is a fifth of the 9.9 mm that forward Euler declares on
that drop at $\mathrm{d}t = 1 \mathrm{ms}$. The Earth's orbit adds $5.9 \times  10^{-3} \mathrm{m}/\mathrm{s}^2$ toward
the Sun, shared by everything near the Earth and so invisible in a laboratory, as Section 4 explains. The law also holds
only for speeds far below the speed of light. Tier 13b replaces m v by $\gamma  m v$, with
$\gamma  - 1 \approx  v^2/(2c^2) = 5 \times  10^{-9}$ at the Earth's orbital speed of 30 km/s.

## 2. The second law: mass and force, defined by pushing

Newton's second law:

> "The alteration of motion is ever proportional to the motive force impress'd; and is made in the direction of the right line in which that force is impress'd."

Newton's "motion" is the quantity of motion, mass times velocity. For a mass that does not change, and in the vector
form MIT 8.01's Lecture 6 writes it,

$$ F = m a. $$ {#eq:second-law}

As it stands the equation holds three unknowns, F, m and a, and a ruler and a clock measure only the third. Mass and
force must be defined before the law can say anything.

### Why it must be so: mass from a pair

Ernst Mach's definition (*The Science of Mechanics*, 1883, Chapter II). Hold two bodies against a compressed spring, far
from everything else, and let go. Whatever the spring does, the two bodies change their velocities in opposite
directions. The ratio of their changes is the same at every instant of the push. Define the ratio of their masses as the
inverse of that ratio:

$$ m_2/m_1 = -\Delta{}v_1/\Delta{}v_2. $$ {#eq:mach}

Choose one body as the standard, 1 kg, and push every other body against it. Each body's mass follows from velocities
alone, a ruler and a clock. Force is then defined with it, as the mass times the acceleration, {{ref:eq:second-law}}.
The newton is the force that gives 1 kg an acceleration of $1 \mathrm{m}/\mathrm{s}^2$:
$1 \mathrm{N} = 1 \mathrm{kg} \mathrm{m}/\mathrm{s}^2$.

Definitions cannot be wrong. The law's content is what nature adds to them, in three facts.

1. The ratio {{ref:eq:mach}} is the same for every spring. It is also the same for every other way the two bodies can
   push or pull on each other.
2. Ratios multiply along a chain. If body 2 is twice body 1 and body 3 is twice body 2, then body 3 pushed directly
   against body 1 is four times it. So one standard calibrates every body, and a mass belongs to the body alone.
3. Forces so defined obey simple laws. From several sources they add as vectors, Newton's Corollary I, the parallelogram
   of forces:

$$ F = F_1 + F_2 + \cdots  + F_n. $$ {#eq:superposition}

Each depends only on the bodies' places and velocities and on the time. So {{ref:eq:second-law}} is a differential
equation of the second order, $d^2x/\mathrm{d}t^2 = F(x, v, t)/m$. Its solution follows from a place and a velocity at
one moment. That is the determinism the spec records as its A8.

### The numbers

[Weighing without weight](preset:WEIGHED_WITHOUT_WEIGHT) does Mach's experiment four times in deep space, with no field
to weigh in. Spring A pushes a standard kilogram and an unknown body with 10 N for 0.5 s: they leave at 5 and
−1.351351351 m/s. Spring B pushes the same two with 40 N for 0.25 s: 10 and −2.702702703 m/s, twice as fast. Both ratios
are 3.7, to within $1.1 \times  10^{-14}$: the unknown body has 3.7 kg, whatever the spring. Spring C pushes the 3.7 kg
body against a second unknown and finds a ratio of 2. Spring D pushes that second unknown against a standard kilogram
and finds $7.4 = 3.7 \times  2$. {{ref:fig:mass}} draws all four pushes.

[One push, a cart and a car](preset:CART_AND_CAR) answers Tier 1's trigger. 200 N gives the 20 kg cart
$10 \pm  1.2 \times  10^{-15} \mathrm{m}/\mathrm{s}^2$. The range stands because 1/20 has no exact binary64 value. It
gives the 1000 kg car 0.2 m/s². [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED), the spec's first scenario, brings
a 1 kg block to 10 m/s in 2 s, and twice the push to 20 m/s.

::: figure mass
{{svg:tier2.mass_by_pushing}} Mass by pushing, from a run of `WEIGHED_WITHOUT_WEIGHT`. Left: the velocities along x of
the standard kilogram (solid) and the 3.7 kg body (dashed). Spring A pushes at 10 N for 0.5 s, and spring B at 40 N for
0.25 s. Spring B's velocities are twice spring A's; each pair's ratio is the same. Right: the ratio $-v_1/v_2$ of each
pair at 2 s, worked by the engine from the two velocities with their ranges. It is 3.7 for both springs and 2 for the
two unknowns; the second unknown against the standard gives $7.4 = 3.7 \times  2$.
:::

::: figure mass-applet
{{applet:tier2.mass_ratio}} Mach's experiment in the browser. Choose the unknown body's mass, the spring's force and how
long it pushes. The two bodies leave with velocities worked out with their ranges by the port of the engine's
arithmetic. Their inverse ratio is the mass in kilograms whatever the spring. The port's dimensions carry lengths and
times alone.

So a mass enters as its number of kilograms and a force as its number of newtons. Their ratio is in $m/\mathrm{s}^2$.
:::

### What breaks without it

Suppose the ratio depended on the spring: a stiff spring found the unknown body 3.7 times the standard and a soft one
found it 4 times. Then no number would be the body's mass; $F = m a$ would give one push two sizes. And a law of force,
such as Tier 5's gravitation, could not be stated. The sandbox shows how sharply velocities read a mass. Set the unknown
body's mass to 3.71 kg at the start. Spring A then sends it off at −1.347708895 m/s in place of −1.351351351 m/s. The
ratio reads 3.71, and its third figure shows in the speeds.

Aristotle's world bends A2.3: a force sets a velocity in proportion to it, and a body stops when the force ends.
[Aristotle's world](preset:ARISTOTLES_WORLD) runs it, and Galileo's folio 107v excludes it at 278σ
(`docs/notes/UNIVERSES.md`).

Inertia that depends on direction bends A2.21: with inertia along y 1.5 times that along x, a push at 45° accelerates a
body at 33.7°. [Inertia that depends on direction](preset:DIRECTIONAL_INERTIA) runs it, and Drever's bound,
$\Delta{}m / \mathrm{m}$ below $5 \times  10^{-23}$, excludes it (`docs/notes/UNIVERSES.md`).

### Where it holds

A body's mass is fixed (A2.1, the spec's A9). With a fixed mass $F = m a$ is the same as F = d(mv)/dt. A rocket that
burns its fuel needs the second form, applied to the rocket and its exhaust together. The spec's A9 itself gives way at
Tier 13b, where energy has mass, $E = mc^2$.

The law holds in inertial frames (Section 1), and at speeds far below c.
Near c a body's momentum is $\gamma  m v$. A steady force then gives a smaller and smaller acceleration (Tier 13b). The
standard itself: since 2019 the SI defines the kilogram by fixing the Planck constant at

$$
h = 6.626 070 15 \times  10^{-34} J s,
$$

and a Kibble balance realises it by weighing, which measures the mass that Section 4 shows is the same.

## 3. The third law: a pair cannot push itself along

Newton's third law:

> "To every Action there is always opposed an equal Reaction: or the mutual actions of two bodies upon each other are always equal, and directed to contrary parts."

Writing $F_{12}$ for the force body 2 exerts on body 1,

$$ F_{12} = -F_{21}. $$ {#eq:third-law}

### Why it must be so

Add the second law for two bodies, each pushed by the other and by nothing else:

$$ d(m_1v_1 + m_2v_2)/\mathrm{d}t = F_{12} + F_{21}. $$ {#eq:pair-momentum}

The third law makes the right side zero at every instant, so the sum $m_1v_1 + m_2v_2$ never changes, whatever the
forces between the two do. Equivalently, the pair's *centre of mass*,

$$ X = (m_1x_1 + m_2x_2)/(m_1 + m_2), $$ {#eq:centre-of-mass}

has the acceleration

$$
d^2X/\mathrm{d}t^2 = (F_{12} + F_{21})/(m_1 + m_2) = 0,
$$

and moves at a steady velocity: Newton's Corollary IV reads:

> "the common centre of gravity of two or more bodies does not alter its state of motion or rest by the actions of the bodies among themselves". Were the forces unequal, the pair's
centre would accelerate with nothing outside acting on it. A closed box with a spring inside could then drive itself to
any speed. Picture the cartoon cart: a person holds a magnet out on a stick in front of it, and the magnet pulls the
cart along. The third law says that no system can push itself along. The sum it keeps, $\Sigma  m v$, is the system's
*momentum*, which Tier 4 names.

### The numbers

[Newton's third law switched off](preset:THIRD_LAW_SWITCHED_OFF) sets two pairs of pucks, 2 kg and 1 kg, 1 m apart, side
by side in deep space. A spring pushes each pair apart with 6 N for 1 s. In the honest pair the spring is a pair of
forces. The light puck leaves at +6 m/s and the heavy one at −3 m/s. Their momenta are +6 and −6 kg m/s. Their centre of
mass stays at $(2 \times  0 \mathrm{m} + 1 \times  1 \mathrm{m})/3 = \frac{1}{3} \mathrm{m}$ from start to stop. At 3 s
the honest pucks are at −7.485 ± 0.015 m and 15.97 ± 0.03 m.

Their centre is at ⅓ m to the last digit. Forward Euler's lags on the two pucks, ½ a t dt, stand in the ratio of their
accelerations, −1 to 2. They cancel in the weighted sum.

In the other pair the spring pushes the light puck alone. It
reaches 6 m/s as before. The heavy puck never moves. And the pair gains 6 kg m/s of momentum with nothing pushed the
other way.

Its centre accelerates at $2 \mathrm{m}/\mathrm{s}^2$ for the second the push lasts. It then moves on at 2 m/s, reaching
5.32 ± 0.01 m at 3 s. That holds the calculator's 5⅓ m. The Laws table reads momentum changes from the first step, 0.01
s.

[Skaters push apart](preset:SKATERS_PUSH_APART) and [Skaters pull on a rope](preset:PULLED_TOGETHER) are honest pairs
on ice. A push of 200 N for 0.5 s sends 50 and 100 kg skaters apart, leaving them at −2 and +1 m/s. Pulling on a rope
from 10 m apart, they meet two thirds of the way from the lighter one. That point is the centre of mass, where it was.

::: figure pairs
{{svg:tier2.third_law_pairs}} The third law switched off, from a run of `THIRD_LAW_SWITCHED_OFF`. Left: the honest pair,
the light puck (solid) and the heavy one (dashed) pushed apart for 1 s. Their centre of mass, worked by the engine from
the run, flat at ⅓ m from start to stop. Right: the one-sided pair, with the push on the light puck alone. The heavy
puck never moves. The centre of mass rises as a parabola for the second of the push, then as a straight line at 2 m/s,
reaching 5.32 m at 3 s.
:::

::: figure pairs-applet
{{applet:tier2.third_law}} The third law, bent by degrees. The spring pushes the 1 kg puck with 6 N for 1 s. Choose how
much of the opposite push the 2 kg puck feels, from all of it (Newton's third law) to none. We work out the pair's
momentum after the push and its centre of mass at 3 s, with their ranges. Only the honest pair keeps its momentum at
zero and its centre at ⅓ m.
:::

### How the engine keeps it

Until 6 October 2026 the engine made the third law by construction and did not register it as a law of its own. No
assumption stated it, and no check enforced it. The engine set a push between two bodies as a pair.

The pair holds the
force on one body and exactly its negative on the other, under one name (A2.15). Tier 4's collisions gave the two bodies
equal and opposite impulses. Tier 5's gravitation pulled each pair with equal and opposite forces. And Tier 7's contact
impulses acted on two bodies equally and oppositely.

A breach would have shown only in the Laws table. That table reads the system's momentum after every step against its
value when the stretch began (A5.16). A re-opening of Tier 2 has since registered the law (A2.18, *Re-openings*, item
1). Every interaction between two bodies is now a pair, one end the other's reaction (`physics/dynamics/pairs.py`).

The code that makes each pair cites A2.18 on its line. After every step the scene sums each pair. It fails the step
where a sum's range excludes zero, naming the pair. The engine refuses one end of a pair set alone. A scene whose named
forces are all pairs now promises its momentum.

A breach there reads BROKEN, in red. Where a force acts on one body alone, as on the one-sided pair of
`THIRD_LAW_SWITCHED_OFF`, the engine promises nothing. The table shows the change as one the environment allows. Each
law the engine enforces can be bent the same way, one assumption at a time, by `scene.bend` (`docs/notes/UNIVERSES.md`).
Tier 4 bends the pair a collision makes (`MOMENTUM_FROM_NOWHERE`).

### The law turned off

The scene can bend the third law itself, before a run: `scene.set_third_law(False)`, the third law box in the sandbox's
toolbar (A2.19). A push set as a pair then acts on its first body alone. Collisions, contacts and gravitation keep their
pairs. The step's check applies the bent law: a reaction found on the second body fails the step.
[Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW) gives the heavy skater, 100 kg, the
same 200 N for 0.5 s as `SKATERS_PUSH_APART`. It leaves at 1 m/s and reaches 2.74987 ± 0.00013 m at 2 s, against the
calculator's 2.75 m, while the light skater stays put.

The pair carries $(100 \pm  5.6 \times  10^{-12}, 0) \mathrm{kg} \mathrm{m}/\mathrm{s}$, the push's impulse, 200 N × 0.5
s, with nothing to cancel it. [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF) lets two 50 kg carts, 1 m
apart, each push the other forward with 100 N. Both speed up at $2 \mathrm{m}/\mathrm{s}^2$, and the gap stays 1 m.

By 2 s the pair moves at 4 m/s with 400 kg m/s and 800 J. It gains them with nothing outside to push on: a perpetual
motion machine for momentum and for energy. In both scenes the Laws table reads momentum changes, as the environment
allows from the first step, its reason the third law turned off. Tick the box again and each cart feels its own push and
the other's reaction,

$$
(100, 0) N + (-100, 0) N = 0,
$$

and the pair stays where it stands.

### Where it holds: forces that act at once

{{ref:eq:third-law}} sets two forces equal at the same instant, at two places. So the interaction must cross the
distance between the bodies at once. In the engine every interaction does: a pair's two forces act in one step (A2.15),
gravitation between bodies acts at once (Tier 5, the spec's A5). A rigid body moves as one (Tier 7, A7.21). In nature
none does.

- A push crosses a solid as a wave at its speed of sound, about 5200 m/s along a thin iron bar (A7.21). Tier 9's falling
  slinky shows the delay. Let go at its top, its bottom hangs still for about a quarter of a second, until the news
  arrives.
- Gravity travels at the speed of light. Laplace (*Mécanique céleste*, 1805, Book X, Chapter VII) worked out that a pull
  spreading at a finite speed would change the Moon's orbit. From the Moon's observed motion he concluded that the speed
  must be at least a hundred million times light's. In 2017 the neutron-star merger GW170817 sent its gravitational
  waves and its gamma rays across some 130 million light years. They arrived 1.74 ± 0.05 s apart, which bounds the speed
  of gravity to within $-3 \times  10^{-15}$ and $+7 \times  10^{-16}$ of the speed of light
  ([Abbott et al., 2017](https://doi.org/10.3847/2041-8213/aa920c)). Laplace's argument fails because general
  relativity's pull, though delayed, points almost exactly at where the source is now.
- Between two moving electric charges the forces are unequal: each feels the other's field as it was when the field left
  it. The field carries the momentum the two bodies lose (Tier 11c's retarded fields).

Momentum conservation survives where the third law in its instantaneous form fails, once we count the field with the
bodies. That is why momentum conservation is the deeper law of the two, and why Tier 4 makes it the law.

## 4. The mass that weighs is the mass that resists

At Tier 0 every falling body was given one acceleration. So no body could fall differently from another (A0.14). Tier 2
derives the fact. A field pulls on a body in proportion to a *gravitational mass* $m_g$, the weight $F = m_g g$. The
body resists with its *inertial mass* $m_i$, Mach's mass of Section 2. Its acceleration is

$$ a = (m_g/m_i) g. $$ {#eq:weight-over-inertia}

If $m_g/m_i$ is the same for every body, we can choose the units of g to make it 1. Every body falls at g whatever its
mass (A2.7). Two bodies with different ratios fall differently. The size of the difference is the *Eötvös ratio*,

$$ \eta  = 2(a_1 - a_2)/(a_1 + a_2), $$ {#eq:eotvos}

zero if the mass that weighs is the mass that resists.

### Why it must be so

Nothing in Newton's three laws needs it: the second law defines inertial mass by pushing. A law of weight could pull on
anything at all, on charge or on volume. The equality is an experimental fact, and Newton tested it himself. In Book
III, Proposition VI of the *Principia*, he hung two round wooden boxes from threads eleven feet long.

One held wood and
the other held an equal weight of gold. He found them to swing together "for a long time, with equal vibrations". He
repeated it with silver, lead, glass, sand, common salt, water and wheat. He wrote that he "could manifestly have
discovered a difference of matter less than the thousandth part of the whole, had any such been".

A pendulum's period depends on $m_g/m_i$, so equal periods mean equal ratios. Definition I of the *Principia* rests on
this:

> mass "is known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums".

### The numbers

[The hammer and the feather on the Moon](preset:HAMMER_AND_FEATHER) repeats David Scott's drop at the end of the third
moonwalk of Apollo 15, on 2 August 1971. It uses a 1.32 kg hammer, a 0.03 kg falcon feather and, beside them, a 6 t
elephant. The three let go 1.6 m above the surface, in the Moon's real pull (`set_planet("moon")`). Their weights are
2.14396 N, 0.0487265 N and 9745.3 N, two hundred thousand times apart. All three land together at the calculator's
1.40363 s, each landing validated. The mission's report:

> "Within the accuracy of the simultaneous release, the objects were observed to undergo the same acceleration and strike the lunar surface simultaneously."

The engine's $\eta$ for the hammer and the feather is $(1.4 \pm  6.6) \times  10^{-16}$ at the start, zero within its
rounding. The preset sets it beside two measurements (A0.40).

Newton's pendulums give an upper limit, $|\eta | < 0.001$, his thousandth part, printed with no confidence
(`docs/guides/data.md`): the prediction, $1.4 \times  10^{-13}$ of the limit, is within it. The MICROSCOPE satellite
(Touboul et al., 2022) compared a titanium and a platinum mass falling together round the Earth for two and a half
years. It measured $\eta  = (-1.5 \pm  2.3 \pm  1.5) \times  10^{-15}$, statistical and systematic,
$\pm  2.75 \times  10^{-15}$ as one standard uncertainty.

The prediction lies 0.6 standard uncertainties away and
agrees, a statistical verdict. [Heavy and light fall together](preset:MASSES_FALL_TOGETHER) is the spec's second
scenario. It drops a 10 g marble, a 2 kg ball and a 10 kg ball from 20 m. Their heights are bit for bit equal at every
step.

::: figure falls
{{svg:tier2.equal_falls}} The mass that weighs against the mass that resists, on a scale of powers of ten. Each bar
reaches the largest size of the Eötvös ratio a test allows. All come from the FALLING dataset: Newton's pendulums (1687)
and Bessel's (1832), their bounds, 0.001 and 1/60 000, upper limits with no stated confidence. Eötvös, Pekár and
Fekete's mean (1922), Eöt-Wash (2008) and MICROSCOPE (2022), each measured value with three standard uncertainties
either side, $9.1 \times  10^{-9}, 5.7 \times  10^{-13}$ and $9.7 \times  10^{-15}$. The last bar is the engine's $\eta$
for the hammer and the feather, the range of its rounding, $8.0 \times  10^{-16}$. Eleven powers of ten separate the
first test from the last, 0.001 over $9.7 \times  10^{-15}$.

The engine's prediction lies inside all five. Section 5 tells each experiment.
:::

### What breaks without it

Give the feather a gravitational mass 1% larger than its inertial mass. Add a named force of (0, −0.000487) N to its
weight in the sandbox: it lands at the calculator's 1.39667 s, 7 ms before the hammer. A wind or a push has no such
equality. One wind of 1 N blows on a 0.5 kg ball and a 5 kg ball. They fall side by side in
[One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY). It blows the light one ten times as far, 4.08 m
against 0.408 m, while their falls stay bit for bit equal.

### Einstein's elevator

The equality has a startling consequence. [The falling elevator](preset:FALLING_ELEVATOR) lets a cab fall from 100 m in
the Earth's real pull with its passenger and an apple. Every body in the cab falls at the same g. So, seen from the
passenger, the apple stays where it was when let go.

Nothing inside a freely falling cab shows a pull. By
{{ref:eq:accelerating-frame}} with $A = g$, the falling cab is an inertial frame for everything in it. The pull has
vanished from it. Einstein (1907) made this the principle of equivalence and built general relativity on it.

The Earth's real pull shows its limit. The pull points at the Earth's centre and weakens with height, so across the cab
it differs. Earth's pull gives an apple 0.8 m to the side an acceleration toward the passenger of
$g d/r = 1.233 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$, since the two pulls point at one centre. Over 4 s it comes
$\frac{1}{2} \times  1.233 \times  10^{-6} \times  4^2 \mathrm{m} = 9.86$ µm nearer. One 1 m above feels less pull, by
$2gh/r = 3.083 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$, and drifts 24.7 µm up. These *tidal* accelerations are what no
falling frame removes.

The scene measures the sideways one to a few nanometres.
[An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR) reads the fall from the cab itself, a frame riding
the elevator (`set_frame`, A2.20). There each body reads $x' = x - X$ and $a' = a - A$.

The second law holds once we
count the frame force −m A on every body, $m a' = F - m A$. For the 0.2 kg apple the frame force, (0, 1.96398) N,
cancels its weight, (0, −1.96398) N. The check after every step finds what the forces leave unexplained, and it holds
zero within its range. The apple, 1.5 m above the floor, rises away from it at
$4.62396 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$, the vertical tide.

By hand
$2 g \Delta{}h/R = 2 \times  9.81993 \times  1.5 / 6.371 \times  10^6 = 4.624 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$.
Untick the frame's forces in the Frame tab and the laws fail at once: the unexplained acceleration reads
$(0, 9.81993) m/\mathrm{s}^2$, the elevator's −A.

::: figure elevator
{{svg:tier2.falling_elevator}} The apple seen from the passenger, from a run of `FALLING_ELEVATOR`. The readout shows
its sideways place less the 0.8 m it started at, in micrometres, every 0.1 s with its range. It sits beside the tidal
prediction $-\frac{1}{2} (g d/r) t^2$ from the calculator's pull. After 4 s the apple is 9.86 µm nearer the passenger.
In a uniform pull the line would lie on zero.
:::

### Where it holds

We test the equality to parts in $10^{15}$, and it has never failed. General relativity takes it as exact. Tier 2's own
uniform field, `set_gravity`, is an idealisation of the planet's pull.

It is the limit of $G M/r^2$ over a fall short
beside the planet's radius. It differs from the real pull by about 2h/R of itself over a height h, 0.31 parts per
million per metre on the Earth (Tier 5, A5.21). Near the ground the scene uses the planet's real pull,
`scene.set_planet("earth")`, $9.82022 \mathrm{m}/\mathrm{s}^2$ at the ground (A5.27). A *weight* here is the pull m g on
a body.

MIT 8.01's Lecture 7 calls weight what a bathroom scale reads, the push of the floor, which is zero in free fall. Tier 2
has no floor, so only the first meaning exists here.

## 5. Three masses, and the experiments that found them one

The word "mass" has three jobs in Newton's mechanics, and we measure each job in its own way.

- The inertial mass $m_i$ resists a change of velocity, $F = m_i a$. Mach's pushes of Section 2 measure it with a ruler
  and a clock, against a standard kilogram.
- The passive gravitational mass $m_p$ is what a field pulls on: the weight $F = m_p g. A$ beam balance compares two
  passive masses, since it sets two weights in one field against each other.
- The active gravitational mass $m_a$ makes a field: a body of active mass $m_a$ pulls with $g = G m_a/r^2$ at a
  distance r. Cavendish's torsion balance of 1798 measures it as the pull of a large lead ball on a small one (Tier 5).

Newton gave all three one number, m. Two separate facts stand behind that choice, and we measure each:

$m_p/m_i$ is the same for every body,  {#eq:weak-equivalence}

$m_a/m_p$ is the same for every body.  {#eq:active-passive}

The first is the *weak equivalence principle*, tested by letting bodies of different matter fall side by side. Its
measure is the Eötvös ratio {{ref:eq:eotvos}}. The second is the third law for gravitation. Body 1 pulls body 2 with
$G m_a1 m_p2/r^2$, and body 2 pulls body 1 with $G m_a2 m_p1/r^2$. The two are equal, as {{ref:eq:third-law}} asks, only
when $m_a1/m_p1 = m_a2/m_p2$. Otherwise the pair feels a net force along the line between them,

$$ F_{12} + F_{21} = (G m_p1 m_p2/r^2) (m_a2/m_p2 - m_a1/m_p1) \hat{r}_{12}, $$ {#eq:active-passive-net}

with $\hat{r}_{12}$ the unit vector from body 1 toward body 2. The pair drives itself along that line, as the carts of
[A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF) do.

A body on a spring of stiffness k, stretched by x, feels $F = -k x$. There is no "spring mass" to go with it. The
stiffness belongs to the spring: any body on that spring at that stretch feels the same force. The body enters the
motion only through its inertia, $m_i d^2x/\mathrm{d}t^2 = -k x. A 1 \mathrm{kg}$ and a 2 kg body on one spring at one
stretch feel one force and accelerate in the ratio 2 to 1.

Gravitation differs: the force on a body at a place grows with a property of the body, $m_p$. In that it resembles the
electric force, $F = q E$, where the *charge* q, the body's own, plays the part of a passive gravitational mass. A
source's charge the part of an active mass (Coulomb's law, Tier 11a). Charge is an "electric mass" with no tie to
inertia. The electron's charge over its mass is $-1.758 820 010 76(53) \times  10^{11} \mathrm{C}/\mathrm{kg}$, the
proton's 9.578 833 1560(29) × 10⁷ C/kg ([CODATA 2018](https://doi.org/10.1103/RevModPhys.93.025010)), 1836 times
smaller, and the neutron's zero.

In one electric field these three move off at three accelerations. In one gravitational field every body measured falls
at one acceleration, so gravitation's charge stands in one proportion to inertia for all matter. That proportion,
{{ref:eq:weak-equivalence}}, is a measured fact, and its history follows.

### Newton's pendulums (Principia, 1687)

Newton asked whether the weight of a body, $m_p g$, is in proportion to its quantity of matter, $m_i$, for every kind of
matter. His setup is in Book III, Proposition VI:

> "I provided two wooden boxes, round and equal: I filled the one with wood, and suspended an equal weight of gold (as exactly as I could) in the centre of oscillation of the other.
> The boxes hanging by equal threads of 11 feet made a couple of pendulums perfectly equal in weight and figure, and equally receiving the resistance of the air."

Equal boxes make the air's drag and buoyancy equal on both. The gold at the centre
of oscillation makes the two pendulums of one length.

The procedure and its record are one sentence:

> "And, placing the one by the other, I observed them to play together forward and backward, for a long time, with equal vibrations."

He repeated it with silver, lead, glass, sand, common
salt, water and wheat. Newton prints no table. His record is the list of substances and this sentence:

> "I could manifestly have discovered a difference of matter less than the thousandth part of the whole, had any such been."

The reduction runs through the period. A pendulum of length L whose bob has the ratio $m_p/m_i$ swings with the period
(Reference, *A pendulum measures the ratio of the two masses*)

$$ T = 2\pi  \sqrt{(m_i/m_p)(L/g)}. $$ {#eq:pendulum-ratio}

Eleven English feet are 3.3528 m, so with $g = 9.81 \mathrm{m}/\mathrm{s}^2$ each box swings in
$T = 2\pi  \sqrt{3.3528 \mathrm{m} / 9.81 \mathrm{m}/\mathrm{s}^2} = 3.67 s. A$ ratio larger in one box by a fraction
$\epsilon$ shortens its period by $\epsilon /2$. With $\epsilon  = 1/1000$ the gold box gains 1/2000 of a swing each
period. After 200 periods, 12.2 minutes, it reaches a tenth of a swing. After 1000 periods, an hour, the gain reaches
half a swing, and the two boxes move opposite ways. "For a long time" covers that.

The result is $|\eta | < 10^{-3}$ for gold, silver, lead, glass, sand, salt, water and wheat against wood. Newton states
it as a bound and gives no confidence. So it enters the FALLING dataset as an upper limit with none
(`docs/guides/data.md`). Its limit is the equality of the two lengths, measured to the centres of oscillation.

The lengths are equal only as closely as anyone could place the gold. Bessel, 145 years later, put Newton's thousandth
in his own units: "fast eine halbe Pariser Linie in der Länge des Secundenpendels". That is almost half a Paris line, 1
mm, in the length of the seconds pendulum. No mechanical means of Newton's day could make two pendulums equal in that
length. In modern form: η(gold, wood) $< 10^{-3}, a$ bound on {{ref:eq:weak-equivalence}}.

### Bessel's pendulums (1832)

Bessel had measured the length of the seconds pendulum at Königsberg, the pendulum whose swing from one side to the
other takes one second. He asked whether that length belongs to the place alone or also to the substance of the bob. He
set out to test Newton's thousandth as sharply as his apparatus allowed (F. W. Bessel,
[*Annalen der Physik* 101, 401, 1832](https://doi.org/10.1002/andp.18321010702)).

His apparatus of 1826 hung two pendulums of different lengths from one support and gave the seconds pendulum's length
from the difference of the two. So the unknown place of the point of suspension cancels. For the new series the bob was
a hollow cylinder of brass by Repsold, "nahe 2 Zoll Höhe und Durchmesser". It was about 2 inches high and wide.

It weighed 3971.4 grains of the Prussian pound with its clamp and its tip. Into it went, one after another, twelve
substances: gold, silver, lead, iron, zinc, brass, marble, clay, quartz, water, meteoric iron and meteoric stone. The
mineralogical collection in Berlin lent two meteorites. The reason for choosing them: "weil es möglich ist, dafs sie
nicht irdischen Ursprunges sind", since they might not be of the Earth.

The cylinder could be hung either way up. The mean of the two hangings removes any offset of the filled cylinder's
centre of mass.

The observers timed each period by coincidences with the observatory's clock. The moments when the pendulum and the
clock's own pendulum pass the vertical together recur after many swings. Their spacing fixes the ratio of the two
periods closely. The fit gave the air's drag and buoyancy on each pendulum a coefficient of their own.

Bessel's table on p. 414 gives, for each run, the change of the seconds pendulum's length that would remove its
residual. The unit is the Paris line (a line is 1/864 of a toise of 1.949036 m, 2.2558 mm). For the later series on the
short pendulum, as the scan's text reads it:

| Substance | Change of each run, Paris lines |
|---|---|
| Brass, the cylinder itself | +0.0030, −0.0103, +0.0078, +0.0084, +0.0005, −0.0060 |
| Iron | −0.0023, −0.0015, −0.0024 |
| Silver | −0.0042, +0.0020 |
| Meteoric iron | 0.0032 or 0.0052, the scan's text unclear |
| Meteoric stone | −0.0021 |
| Marble | +0.0030 |
| Clay | +0.0027 |
| Quartz | −0.0015 |

All his runs together give one length, 440.8154 lines, and he writes:

> "es findet sich nirgends ein Unterschied, welcher den sechszigtausendsten Theil des Ganzen betrüge".

In English: nowhere a difference reaching the sixty-thousandth part of the whole that the unavoidable errors of the runs
could not account for.

The reduction: the seconds pendulum has a period of 2 s, so by {{ref:eq:pendulum-ratio}} its length is
$L = (m_p/m_i) g (1 \mathrm{s})^2/\pi^2. A$ substance whose ratio differs by $\epsilon$ has a seconds pendulum longer by
$\epsilon  L$. One sixty-thousandth of 440.8154 lines is 0.0073 lines, 0.017 mm. Single runs scatter beyond it, to
0.0103 lines for brass. The other substances' runs lie within the brass runs' own scatter. The sixty-thousandth is
Bessel's judgement of a difference between substances that the runs' unavoidable errors could not hide.

The result is $|\eta | < 1/60 000 = 1.7 \times  10^{-5}$ for twelve substances, two of them from space: sixty times
sharper than Newton's bound. Bessel gives no probable error for it. So the dataset holds it as an upper limit with no
stated confidence. He kept the water-filled cylinder apart, since the theory that reduces a pendulum with a liquid
inside to a simple one was in doubt. In modern form: $\eta  < 1.7 \times  10^{-5}$ for each pair of the twelve.

### g, measured

Bessel's experiment is also a measurement of g. His 440.8154 lines are 0.994404 m, and
$g = \pi^2 L/(1 \mathrm{s})^2 = 9.81437 \mathrm{m}/\mathrm{s}^2$ at Königsberg, latitude $54\circ  43'$. The pendulum
was the instrument for g from Huygens to the twentieth century. Kater's reversible pendulum (1818) removed the unknown
centre of oscillation by swinging one bar from two knife-edges until the periods agreed. Today an absolute gravimeter
drops a corner-cube mirror in a vacuum. It follows its fall with a laser interferometer against an atomic clock, and
finds g at a site to about $2 \times  10^{-8} \mathrm{m}/\mathrm{s}^2 (T.

M$. Niebauer and others, [*Metrologia* 32, 159, 1995](https://doi.org/10.1088/0026-1394/32/3/004)): Tier 0's $x = x_0 +
v_0t + \frac{1}{2} g
t^2$, fitted to hundreds of places along one fall. The engine's Earth is a sphere that does not turn, given by its $G M
= 3.986 004 418(8) \times  10^{14}
\mathrm{m}^3/s^2$, found from the orbits of satellites ([IERS Conventions 2010](https://www.iers.org/IERS/EN/Publications/TechnicalNotes/tn36), Table 1.1). Its mean radius 6 371 008.8 m ([Geodetic Reference System 1980](https://doi.org/10.1007/s001900050278)). So its pull at the ground is $G
M/R^2 = 9.82022 \mathrm{m}/\mathrm{s}^2 (A5.27)$.

Bessel's $9.81437 \mathrm{m}/\mathrm{s}^2$ is the pull less the turning Earth's centrifugal part. It is at a latitude
where the flattened Earth's surface lies nearer its centre than the sphere's. The engine's sphere leaves out both
effects.

### Eötvös's torsion balance (1889 to 1908, published 1922)

Loránd Eötvös asked whether substances differ in $m_p/m_i$ at the level of parts in $10^8$ or $10^9, a$ thousand times
below Bessel's reach. His idea uses the turning Earth. A body hung at rest feels two forces besides its thread. Its
weight $m_p g$ points toward the Earth's centre.

Seen from the ground, the centrifugal force $m_i \omega^2 \rho$ points
away from the axis, $\rho$ being its distance from the axis. The thread lines up with their sum, the local vertical. The
centrifugal force has a part along the ground, toward the equator. Its size is
$m_i \omega^2 R \cos  \lambda  \sin  \lambda$ at latitude $\lambda$. So the vertical leans from the line to the Earth's
centre by the angle

$$ \beta  = \omega^2 R \cos  \lambda  \sin  \lambda  / g. $$ {#eq:eotvos-angle}

At Budapest, λ = 47.5°, this is
$(7.292 \times  10^{-5} \mathrm{s}^{-1})^2 \times  6.371 \times  10^6 \mathrm{m} \times  0.6756 \times  0.7373 / 9.81 \mathrm{m}/\mathrm{s}^2 = 1.72 \times  10^{-3} \mathrm{rad}$.
Two bodies whose ratios differ by $\Delta \kappa  = \Delta (m_p/m_i)$ hang along verticals that differ by about
$\beta  \Delta \kappa$. Two bodies hang from the two ends of a horizontal beam pointing east and west. Each feels a part
of its weight along the north–south line that the other does not share. A torque twists the beam about its fibre in
proportion to $\Delta \kappa$.

The instrument is a torsion balance: a light beam on a fine fibre. One sample is at one end of the beam, and the other
hangs 21.2 cm below the other end.

A case shields it from air currents and from the observer's warmth. The observer
reads the beam's angle on a scale (E. Fischbach and others, [arXiv 2001.03752](https://arxiv.org/abs/2001.03752), from
the 1922 paper). Platinum or copper served as the reference against each sample. We read the beam's resting angle with
the instrument pointing one way. Then we turn the whole instrument through 180° and read again.

Turning it reverses the torque from $\Delta \kappa$ and leaves the fibre's own twist unchanged. So the difference of the
two readings measures $\Delta \kappa$ alone. Readings in four directions also remove most of the pull of nearby masses
on the beam.

The results appeared as R. v. Eötvös, D. Pekár and E. Fekete,
[*Annalen der Physik* 373, 11 (1922)](https://doi.org/10.1002/andp.19223730903), after Eötvös's death in 1919. The table
as Fischbach ([arXiv 1901.11163](https://arxiv.org/abs/1901.11163), Table 1) reproduces it, $\Delta \kappa$ in parts in
$10^9$ with the authors' error:

| Pair | $10^9 \Delta \kappa$ |
|---|---|
| Magnalium against platinum | 4 ± 1 |
| Brass against platinum | 1 ± 2 |
| Copper against platinum | 4 ± 2 |
| Ag·Fe·$O_4$ against platinum | 0 ± 2 |
| Copper sulphate (dissolving) against platinum | 2 ± 2 |
| Snakewood against platinum | −1 ± 2 |
| Asbestos against copper | −3 ± 2 |
| $\mathrm{CuSO}_4\cdot 5H_2O$ against copper | −5 ± 2 |
| Copper sulphate solution against copper | −7 ± 2 |
| Water against copper | −10 ± 2 |
| Tallow against copper | −6 ± 2 |

The authors read the table as equality to within a few parts in $10^9$. Fischbach averages the eleven pairs. The average
adds their scatter, $1.4 \times  10^{-9}$, in quadrature to each pair's error, $2 \times 10^{-9}$.

It finds
$\Delta \kappa  = (-1.9 \pm  2.4) \times  10^{-9}$: $0.8\sigma$ from zero, the FALLING dataset's figure. Only four of
the eleven pairs lie within their error of zero, and water against copper lies $5\sigma$ from it. In 1986 Fischbach and
his colleagues found that $\Delta \kappa$ followed the difference of the pairs' baryon number per unit mass and proposed
a "fifth force". Experiments built to find it found none.

The likeliest cause is the pull of masses near the balance and its gradients, which the four readings remove only in
part (G. Tóth, [arXiv 1803.04720](https://arxiv.org/abs/1803.04720)). The torsion balance itself survived as the best
instrument for the question. In modern form: $|\eta |$ below about $10^{-8}$ for eleven pairs of substances.

### From Eötvös to MICROSCOPE

P. G. Roll, R. Krotkov and R. H.

Dicke ([*Annals of Physics* 26, 442, 1964](https://doi.org/10.1016/0003-4916%2864%2990259-3)) used the Sun's pull in
place of the Earth's. The Earth's rotation turns a balance of aluminium and gold, fixed in the laboratory, about the Sun
once a day. So a violation shows as a twist with a period of 24 h, far from the slow drifts of the balance. The Eöt-Wash
group in Seattle turned the balance itself on a turntable, in the Earth's pull, and found η(beryllium, titanium)
$= (0.3 \pm  1.8) \times  10^{-13} (S$. Schlamminger and others,
[*Physical Review Letters* 100, 041101, 2008](https://doi.org/10.1103/PhysRevLett.100.041101)).

MICROSCOPE took the test to orbit, where a body falls without end. The launch from Kourou on 25 April 2016 put the
satellite into a Sun-synchronous orbit. It carries two differential accelerometers, each holding two concentric hollow
cylinders kept centred by electrostatic forces. In the test instrument the inner cylinder was a platinum–rhodium alloy
(90/10) of 0.401706 kg and the outer a titanium alloy of 0.300939 kg. In the reference instrument both were
platinum–rhodium. If the two cylinders fall at different rates, the electrostatic forces needed to keep them together
differ.

The difference turns with the Earth's direction seen from the satellite, at the sum of its orbital and spin frequencies.
The satellite's own disturbances avoid that frequency. The mission gathered five months of science data, two thirds on
the test pair, and ended on 18 October 2018. The authors' result is η(Ti, Pt) = [−1.5 ± 2.3 (stat) ± 1.5 (syst)]
$\times  10^{-15} (P$. Touboul and others,
[*Physical Review Letters* 129, 121102, 2022](https://doi.org/10.1103/PhysRevLett.129.121102)). We add the two
uncertainties in quadrature, $(-1.5 \pm  2.75) \times  10^{-15}$ as one standard uncertainty
([JCGM 100:2008](https://www.bipm.org/en/committees/jc/jcgm/publications), §5.1.2).

The value lies $0.55\sigma$ from zero. The systematic part comes mostly from the instrument's temperature. The reference
pair, of one material, sets how large a false signal can be.

{{ref:fig:falls}} sets the five tests side by side. It runs from Newton's $10^{-3}$ to MICROSCOPE's
$9.7 \times  10^{-15}$ at three standard uncertainties, eleven powers of ten in 335 years.

### The active mass against the passive

The pull a body makes tests {{ref:eq:active-passive}}. L. B. Kreuzer
([*Physical Review* 169, 1007, 1968](https://doi.org/10.1103/PhysRev.169.1007)) moved a solid cylinder of Teflon, rich
in fluorine, through a liquid rich in bromine, beside a torsion balance. They mixed the liquid to the same density.

The liquid's passive mass density matches the Teflon's. So where the cylinder sits makes no difference to the pull on
the balance, unless fluorine and bromine differ in active mass per passive mass.

The balance saw no change as the cylinder moved: the two ratios agree to within 5 parts in $10^5 (C. M$. Will,
[*Living Reviews in Relativity* 17, 4, 2014](https://doi.org/10.12942/lrr-2014-4), §3.7.3).

D. F. Bartlett and D. Van Buren ([*Physical Review Letters* 57, 21, 1986](https://doi.org/10.1103/PhysRevLett.57.21))
used the Moon. Its iron-rich mantle is offset by about 10 km from its aluminium-rich crust, toward the Earth and about
14° to the east of the line to it.

If iron and aluminium differed in $m_a/m_p$, the two parts of the Moon would pull each other unequally,
{{ref:eq:active-passive-net}}. The Moon would push itself along its orbit, changing its period year on year. Lunar laser
ranging finds no such change beyond what the tides explain:

$|(m_a/m_p)_{\mathrm{Al}} - (m_a/m_p)_{\mathrm{Fe}}| / (m_a/m_p)_{\mathrm{Fe}} < 4 \times  10^{-12}$.

Both bounds are in the FALLING dataset as upper limits. With {{ref:eq:weak-equivalence}} and {{ref:eq:active-passive}}
measured, the three masses of a body are one number up to fixed constants. G and the kilogram absorb those constants.
That number is the mass m of Tier 2's bodies, `add_body(name, x, v, mass)`. It is one argument for three jobs, a choice
the experiments above justify to parts in $10^{15}$ and $10^{12}$.

In the sandbox, [The hammer and the feather on the Moon](preset:HAMMER_AND_FEATHER) shows the Evidence table. It gives
$\eta$ for the hammer and the feather beside Newton's bound and MICROSCOPE's measurement, each with its verdict. Its 2D
view keeps the hammer, the feather and the elephant level with one another at every step down to the ground.

## 6. Where Newton's laws run out at this tier

The trigger to leave is two billiard balls on a frictionless table, a 0.17 kg ball rolling at 2 m/s at an identical ball
1 m away. On a real table the first stops dead and the second leaves at 2 m/s. In Tier 2 the first rolls straight
through the second, which never moves. Each idealisation of the tier is a reason. Each has its limit and the tier that
lifts it.

- Bodies are points. A body has no size, so two bodies never touch (Tier 4 gives them a radius, Tier 6 a shape, Tier 7
  contact).
- Every force comes from outside. No force depends on where another body is (A2.9): no collision, no gravitation between
  bodies (Tiers 4 and 5).
- A force is constant through a step. The engine's forces act for one step (A2.5), and Euler declares the error that
  leaves (A1.7): $\frac{1}{2} |a_i| \mathrm{d}t^2 a$ step on each axis.
- Mass is fixed (A2.1, until Tier 13b) and the frame is inertial (A2.10, untested in Tier 2).
- Interactions act at once. The third law in its instantaneous form, gravity at once (Tier 5), a rigid body moving as
  one (Tier 7): all three are limits. Each one idealises an interaction that travels at a finite speed: sound in a
  solid, light for gravity and for electromagnetism.
- Speeds far below c. Every law of the tier is the low-speed limit of Tier 13b's.

The rest of these notes is reference:

- the scope, the mathematics and the physics worked in full;
- the simulation and the assumptions;
- the measured results, the omissions and the departures from the spec;
- the trigger to leave, the concepts and their code, and the literature.

## Reference

### Scope

#### In

Newton's three laws. Force as the cause of acceleration, F = ma. Mass as inertia, a scalar resistance to a change of
velocity, distinct from weight. Forces as vectors that add. A body under known, external forces: pushes and pulls given
by the author, a constant wind.

One uniform field per scene (constant gravity), in which each body weighs m g. Equal and opposite pairs of forces
between two bodies, set as pairs.

Forbidden at this tier (spec, Tier 2). Energy, work and momentum as named concepts (Tiers 3 and 4). Two-body
interaction, a force depending on another body's position (Tiers 4 and 5). Torque and rotation (Tier 6).

#### Trigger to leave

Two billiard balls on a collision course. Tier 2 moves each under any force it is given, but says nothing about contact:
they pass through each other (see *The trigger to leave*).

### The mathematics

#### Kilograms and newtons in the units algebra

We could not write Tier 1's trigger: a newton is $a \mathrm{kg}\cdot{}m/\mathrm{s}^2$, and Tier 0's dimensions held
length and time alone. Tier 0's `Dimension` now carries a third exponent, mass, a logged re-opening of Tier 0
(`tier0.md`, *Re-openings*, item 2). The kilogram and the newton themselves are named in Tier 2's package:
`KILOGRAM = Dimension(mass=1)` and `NEWTON = KILOGRAM * METRE_PER_SECOND_SQUARED`, printed `kg m/s^2` (A2.2). The engine
cannot add a mass to a length any more than it can add a length to a time. Every role checks its dimension: a force
where an acceleration belongs, or a field given in newtons, raises `DimensionError`. A field is in $m/\mathrm{s}^2$,
which is the same dimension as N/kg: the newtons per kilogram of mass it pulls with.

#### $a = F\cdot (1/m)$, with its range

`closed_form.acceleration(F, m)` is the net force times one over the mass, the spec's `net_force * (1/mass)`. A mass
must be surely positive, its whole range above zero (A2.2), so 1/m never divides by a range that holds zero (A0.11). The
division's range is Tier 0's: zero when q·m gives 1 back exactly, half an ulp otherwise, plus the spread of the mass's
own range. Scaling a vector by it multiplies each component, each with Dekker's exact product error. So 200 N on 20 kg
gives $10 \pm  1.2\cdot 10^{-15} \mathrm{m}/\mathrm{s}^2$, since 1/20 has no exact binary64 value, and on
$1000 \mathrm{kg} 0.2 \pm  2.9\cdot 10^{-17} \mathrm{m}/\mathrm{s}^2$. The weight in a uniform field is
`closed_form.weight(m, g)`, g scaled by m (A2.7).

#### Superposition

The net force is the vector sum of every force on the body, component by component (A2.4). A force has no class of its
own: it is a `Vector` of newtons with the body's number of axes. The sum starts from zero in one fixed order.

The weight comes first, then the named forces in the order the scene set them. The particle and the scene's calculator
both sum this way (A2.13). So the calculator's acceleration is the particle's to the last bit. Sums of exact decimals
are exact: 520 N + (−500 N) is 20 N with a range of zero, and (3, 0) + (0, 4) + (−3, −4) N is (0, 0) N exactly.

#### Accumulate, then integrate

`apply_force(f)` adds f to the forces gathered for the next step. `step(dt)` works out $a = F\cdot (1/m)$, takes the
step, records the net force that acted, and clears the gathered forces (A2.5). This is the spec's
accumulate-then-integrate pattern, the one every later tier reuses. A force is constant through the step it acts in, as
an acceleration is (A0.15).

The scene applies again, each step, whatever should go on acting. It does this for every
named force (A2.12). With nothing applied, the net force is a vector of exact zeros, and so is the acceleration (A2.6).

#### Tier 1's step, reused bit for bit

Tier 2's `Particle` is a subclass of Tier 1's. Its step sets the acceleration from the forces and calls Tier 1's step,
which is Tier 0's forward Euler on each axis. So every bound Tiers 0 and 1 proved holds unchanged: each axis declares
Euler's truncation, $\frac{1}{2}\cdot |a_i|\cdot \mathrm{d}t^2$, in its own range (A1.7). A velocity under no force
carries no error at all.

A test steps a Tier 2 particle under a force beside a Tier 1 particle. The test gives the Tier
1 particle the acceleration that force gives. It finds every component equal bit for bit
(`test_a_step_is_tier_1s_step_on_the_acceleration_the_forces_give`). The calculator is likewise Tier 1's closed form,
applied to $a = F/m$ over each stretch in which the forces are constant.

### The physics

#### The three laws

Newton's *Principia* (1687) states them as axioms; in Motte's translation (1729):

- Law I.

  > "Every body perseveres in its state of rest, or of uniform motion in a right line, unless it is compelled to
  change that state by forces impress'd thereon."

With no net force the velocity stays the same, exactly (A2.6). Two
  forces that cancel are, to the body, no force.
- Law II.

  > "The alteration of motion is ever proportional to the motive force impress'd; and is made in the direction
  of the right line in which that force is impress'd."

In the form MIT 8.01's Lecture 6 writes it, F = ma, a vector relationship (A2.3). One force on fifty times the mass
gives a fiftieth of the acceleration. Twice the force on one mass, twice the acceleration. Corollary I, the
parallelogram of forces, is the vector sum (A2.4).
- Law III.

  > "To every Action there is always opposed an equal Reaction: or the mutual actions of two bodies upon each
  other are always equal, and directed to contrary parts."

Skaters pushing apart feel one push, at two ends.

These laws hold in a frame that is not itself accelerating (Lewin, Lecture 6). The engine takes the scene's frame to be
such a frame; no fictitious force exists in Tier 2.

#### Inertia, mass and weight

A newton is $a \mathrm{kg} \mathrm{m}/\mathrm{s}^2$. A pound-force is
$0.45359237 \mathrm{kg} \times  9.80665 \mathrm{m}/\mathrm{s}^2 = 4.4482216 \mathrm{N}$: both are forces, of one
dimension, at two scales. On 23 September 1999 the Mars Climate Orbiter ended in loss. Its navigation read thruster
impulses written in lbf s as N s, each entering at 1/4.448 of its size.

[Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER) gives two 1000 kg craft four firings built
from the same file figure, 1. The craft as flown, in lbf s, moves at 0.0177929 m/s after them. The craft as navigated,
in N s, at 0.004 m/s. The force check takes both (A0.5).

The board's figures are 226 km aimed for and 57 km reconstructed, against 80 km survivable. The report does not give the
count and size of the firings. The preset chooses them.

Mass is inertia: Newton's *vis insita*, "a power of resisting" (Definition III), how hard a body is to speed up, slow
down or turn (A2.2). It never changes (A2.1). Weight is the pull of a field on a mass, m g (A2.7): it changes from world
to world while the mass does not. A 10 kg crate weighs 98.2 N on the Earth and 16.24 N on the Moon. NASA gives the
Moon's surface gravity as $1.62 \mathrm{m}/\mathrm{s}^2)$. The same 50 N push gives the crate
$5 \mathrm{m}/\mathrm{s}^2$ on both.

"Weight" has two meanings in the literature. MIT 8.01's Lecture 7 calls weight what a bathroom scale reads, the push of
the floor, which is zero in free fall. *The Nature of Code* and this engine call weight the force of gravity on the
body, m g. Tier 2 has no floor and no scale (see *Deliberately left out*), so only the second meaning exists here.

#### The centre of mass of many bodies

For n bodies with masses $m_k$ and places $x_k$, the total mass is $M = \Sigma  m_k$ and the centre of mass
$X = \Sigma  m_k x_k / M$. Write the force on body k as the sum of an outside force $F_k$ and the forces
$F_{\mathrm{kj}}$ from every other body j. Summing the second law over the bodies,

$$
M d^2X/\mathrm{d}t^2 = \Sigma_k m_k a_k = \Sigma_k F_k + \Sigma_k \Sigma_{j\ne{}k} F_{\mathrm{kj}}.
$$

The double sum takes every pair twice, once as $F_{\mathrm{kj}}$ and once as $F_{\mathrm{jk}}$. The third law cancels
each: $\Sigma_k \Sigma_{j\ne{}k} F_{\mathrm{kj}} = \Sigma_{k<j} (F_{\mathrm{kj}} + F_{\mathrm{jk}}) = 0$. So
$M d^2X/\mathrm{d}t^2 = \Sigma_k F_k$.

The centre of mass moves as one body of mass M under the outside forces alone.
With none, it moves at a steady velocity. The total momentum $P = \Sigma  m_k v_k = M$ dX/dt is then constant. The
cancellation needs the forces of a pair at one instant.

It says nothing about their direction. So it keeps momentum and says nothing of angular momentum, which also needs each
pair's forces to lie along the line between the two (Tier 5).

#### Mass ratios along a chain

Mach's definition gives $m_2/m_1$ from one push and $m_3/m_2$ from another. The experimental claim is that $m_3/m_1$,
found by pushing bodies 3 and 1 directly, equals $(m_3/m_2)(m_2/m_1)$. If it failed, three bodies would give three
ratios that did not fit together. No one could assign a number to each body. With it, every body's mass is its ratio to
the standard.

In `WEIGHED_WITHOUT_WEIGHT` the chain is $3.7 \times  2 = 7.4$. The direct push of row D finds 7.4.

#### A pendulum measures the ratio of the two masses

A bob of inertial mass $m_i$ and gravitational mass $m_g$ hangs on a light thread of length L. Displaced by a small
angle $\theta$, it feels a restoring force $-m_g g \sin  \theta  \approx  -m_g g \theta$ along its arc. It moves along
the arc as $m_i L d^2\theta /\mathrm{d}t^2 = -m_g g \theta$. That is simple harmonic motion with period

$$
T = 2\pi  \sqrt{(m_i/m_g)(L/g)}.
$$

Two bobs with equal ratios on equal threads swing together; a ratio larger by a fraction $\epsilon$ lengthens the period
by $\epsilon /2$. Over many swings a difference of $\epsilon /2$ in each period adds up to a visible lag, which is how
Newton could see a thousandth.

#### Galileo's result, derived

At Tier 0 every falling body was given one acceleration. So no body could fall differently from another. The engine
built in the independence of falling from the body (A0.14). Tier 2 derives it. The field pulls on each body with m g.
The body resists with the same m, so $a = m g/\mathrm{m} = g$ whatever m is (A2.7).

That the mass which feels the field is the mass which resists it is an experimental fact. Newton's Definition I reads:

> mass "is known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums". A 10 g marble, a 2 kg ball and a 10 kg ball land together. So do launched masses of 0.1 kg and 10 kg, on one
path. Nothing else in Tier 2 behaves this way. A push or a wind is no stronger on a heavier body.

So a wind of 1 N blows a 0.5 kg ball ten times as far as a 5 kg one while both fall alike.

#### The tides in a falling cab

The planet's pull at a place r from its centre is $g(r) = -(G M/r^2) \hat{r}$. Two bodies at heights differing by h
along the same radius feel the pulls $G M/r^2$ and $G M/(r + h)^2$. Their difference is $2 G M h/r^3 = 2 g h/r$ to first
order in h/r. Two bodies at one height, a distance d apart across the radius, feel pulls along two directions. The
directions meet at the centre, at an angle d/r. So each pull has a part toward the other of g d/r. With
$g = 9.8199 \mathrm{m}/\mathrm{s}^2$ at the cab's start, $r = 6 371 108.8 \mathrm{m}, h = 1 \mathrm{m}$ and
$d = 0.8 \mathrm{m}$, these are $3.083 \times  10^{-6}$ and $1.233 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$. Over 4 s
they move the apple $\frac{1}{2} a t^2 = 24.7$ µm up and 9.86 µm inward.

#### Frames that accelerate, and the turning Earth

A frame whose origin sits at $X(t)$ in an inertial frame, its axes kept parallel to the inertial frame's, gives every
place as $x' = x - X(t)$. Differentiating twice gives $a' = a - A$, with $A = d^2X/\mathrm{d}t^2$, which is
{{ref:eq:accelerating-frame}}. A body with no force on it has $a' = -A$, so the frame is inertial when $A = 0$ and only
then. A steady velocity, $X = X_0 + u t$, gives $A = 0$: Tier 1's Galilean transformation keeps the first law.

A frame that turns at a steady angular velocity $\omega$ about an axis through its origin changes how every vector
changes. A vector fixed in the turning frame turns, seen from the inertial frame, at
$\mathrm{d}r/\mathrm{d}t = \omega  \times  r$. So, for any vector, the rate seen in the inertial frame is the rate seen
in the turning frame plus $\omega$ × the vector. Applied to the place, $v = v' + \omega  \times  r$. Applied again to
the velocity,

$$
a = a' + 2 \omega  \times  v' + \omega  \times  (\omega  \times  r),
$$

so in the turning frame a body's acceleration reads
$a' = a - \omega  \times  (\omega  \times  r) - 2 \omega  \times  v'$. The second term is the centrifugal acceleration,
$\omega^2$ times the distance from the axis, pointing away from it. The third is the Coriolis acceleration, across the
body's velocity in the turning frame.

The Earth turns once a sidereal day, 86 164.1 s, so
$\omega  = 2\pi /86 164.1 \mathrm{s} = 7.292 \times  10^{-5} \mathrm{rad}/\mathrm{s}$. On the equator,
$R = 6 378 137 \mathrm{m}$ from the axis, the centrifugal acceleration is
$\omega^2R = 0.0339 \mathrm{m}/\mathrm{s}^2. A$ ball dropped from rest falls at $v' = g t$ straight down, and on the
equator $\omega$ points north, at right angles to that fall. So the Coriolis acceleration has the size $2\omega  g t$
and points east. Starting from rest, the eastward velocity after t is $\omega  g t^2$, and the eastward drift

$$
\Delta{}x = \frac{1}{3} \omega  g t^3.
$$

Dropped from 20 m, the ball falls for $t = 2.02 \mathrm{s}$ and drifts
$\frac{1}{3} \times  7.292 \times  10^{-5} \mathrm{s}^{-1} \times  9.8 \mathrm{m}/\mathrm{s}^2 \times  (2.02 \mathrm{s})^3 = 1.96 \times  10^{-3} \mathrm{m}$
east, the 2.0 mm of Section 1. At a latitude $\lambda$ the drift is $\frac{1}{3} \omega  g t^3 \cos  \lambda$.

#### The speed of gravity, bounded

On 17 August 2017 the gravitational waves of the neutron-star merger GW170817 arrived at the Earth. The gamma rays of
GRB 170817A came 1.74 ± 0.05 s apart from them ([Abbott et al., 2017](https://doi.org/10.3847/2041-8213/aa920c)). Take
the distance they crossed as $D = 26$ Mpc, the least the measured distance allows, so
$D/c = 8.02 \times  10^{23} \mathrm{m} / 2.998 \times  10^8 \mathrm{m}/\mathrm{s} = 2.68 \times  10^{15} \mathrm{s}$. If
the two left together and gravity were the faster, the speeds would differ by
$\Delta{}v/c = \Delta{}t/(D/c) = 1.74 \mathrm{s} / 2.68 \times  10^{15} \mathrm{s} = 6.5 \times  10^{-16}$, the
$+7 \times  10^{-16}$ of the bound. Allowing the gamma rays to leave up to 10 s after the waves turns the bound round:
$(10 \mathrm{s} - 1.74 \mathrm{s})/2.68 \times  10^{15} \mathrm{s} = 3.1 \times  10^{-15}$, gravity at most that much
slower than light.

#### Why a mass is positive

A2.2 takes every mass to be surely positive. The alternate universe of re-openings 7 and 8 bends it
(`scene.bend("A2.2", "either")`). Its runs show what our universe would lose. We tell apart three roles of a mass first,
since the evidence bears on each differently. The inertial mass $m_i$ resists a push, $F = m_i a$.

The passive gravitational mass $m_p$ feels a field, $F = m_p g$. The active gravitational mass $m_a$ makes one,
$g = -G m_a \hat{r} / r^2$. Newton's single mass is all three at once. Hermann Bondi
([Reviews of Modern Physics 29, 423, 1957](https://doi.org/10.1103/RevModPhys.29.423)) let each take either sign. He
kept one case whole: a body whose one mass is negative in all three roles.

The fall tests the ratio of two of the roles. A body in a field moves at $a = F / m_i = (m_p / m_i) g. E$ötvös-type
experiments compare that ratio for bodies of different matter. MICROSCOPE found the platinum and titanium masses' ratios
equal to η = (−1.5 ± 2.75) × 10⁻¹⁵ (Touboul et al. 2022; *Galileo's result, derived* above has the experiment). Every
body measured falls down, so $m_p / m_i = +1$ for matter.

A negative passive mass with a positive inertia, antigravity, would give $m_p / m_i = -1$ and a fall upward. ALPHA-g's
antihydrogen ([Anderson et al., Nature 621, 716, 2023](https://doi.org/10.1038/s41586-023-06527-1)) fell at (0.75 ±
0.21) g. The runaway preset's Evidence table reads antigravity's −1 against it at $8.49\sigma$, disagrees. The
one-signed mass's +1 at $1.21\sigma$, agrees. A fall cannot exclude Bondi's negative mass: with $m_p = m_i = -|m|$ the
ratio is +1.

The body falls at g like any other. On the Earth its weight m g points up, its inertia is negative, and
$a = (-|m| g) / (-|m|) = g$.

A push tests the sign of $m_i$ alone. A body pushed along +x with $m_i > 0$ moves along +x. With $m_i$ < 0 it moves
along −x. Every measured inertial mass, from the electron's 9.1093837015(28) × 10⁻³¹ kg (CODATA 2018) to the Sun's, has
the push's direction. We test the active mass by the source of a pull. The field −G m_a r̂ / r² points toward the source
when m_a > 0, whatever the sign of the body that feels it.

Cavendish's small lead balls swung toward the large ones. The torsion balances since give $G m_a$ with the lead's mass
positive. G = 6.67430(15) × 10⁻¹¹ m³ kg⁻¹ s⁻² (CODATA 2018). A negative $m_a$ would swing them the other way.

Bondi's own argument concerns stability, and the runs show it three ways.

1. The runaway pair. Newton's law gives the force on $m_+$ from $m_-$ as $-G m_+ m_- \hat{r} / r^2$, along $\hat{r}$
   from $m_-$ to $m_+$. The force on $m_-$ its opposite. Each acceleration is its force times 1 / m, so
   $a_+ = a_- = G |m| / r^2 \hat{r}$: both move the same way, the gap fixed.

   [A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY), with $|m| = 10^{10} \mathrm{kg}$ at 1 m, runs
   at $0.66743 \mathrm{m}/\mathrm{s}^2$. At 10 s it reads both bodies at 6.6743 ± 0.00045 m/s, still 1 m apart. The
   momentum $(0 \pm  9 \times  10^6) \mathrm{kg} \mathrm{m}/\mathrm{s}$ and the energy
   $6.6743 \times  10^9 \pm  1.2 \times  10^8 \mathrm{J}$: the scene keeps both. The scene keeps momentum, since $m_- v$
   points against v.

   The scene keeps energy, since $\frac{1}{2} m_- v^2$ is negative. In Newton's mechanics the pair passes the speed of
   light after
   $(2.998 \times  10^8 \mathrm{m}/\mathrm{s}) / (0.66743 \mathrm{m}/\mathrm{s}^2) = 4.49 \times  10^8 \mathrm{s}$,
   about 14 years. In Bondi's general relativity it approaches c in hyperbolic motion.
   [Forward's negative-matter drive](preset:FORWARD_DRIVE) runs the pair with its masses unequal.
2. The spring. A mass on a spring of stiffness k obeys m ẍ $= -k x$, so ẍ $= -(k / m) x$. For m > 0 this is
   $x = x_0 \cos (\sqrt{k / m} t)$, held near rest. For m < 0 it is ẍ $= +(k / |m|) x$, solved by
   $x = x_0 \cosh (\sqrt{k / |m|} t)$: the restoring force drives the body away.
   [A negative mass on a spring runs away](preset:NEGATIVE_MASS_ON_A_SPRING), with
   $k = 100 \mathrm{N}/\mathrm{m}, |m| = 1 \mathrm{kg}$ and $x_0 = 0.001 \mathrm{m}$.

   At 0.5 s it reads the negative
   block's stretch as $0.0742099 \mathrm{m}, x_0 \cosh  5 = 0.0742099 \mathrm{m}$. The positive block beside it sits at
   $0.000283662 \mathrm{m}, x_0 \cos  5$. The system's energy,
   $9.99312 \times  10^{-5} \pm  4.8 \times  10^{-7} \mathrm{J}$ against $1 \times  10^{-4} \mathrm{J}$ at the start,
   stays the same. The spring's energy grows to 0.275356 J and the block's kinetic energy, negative, falls to match.
   Matter held by springs of this kind would have no rest to settle in.
3. The collision. Elastic collision's laws, derived in Tier 4 with no use of a mass's sign, give
   $v_1 = ((m_1 - m_2) u_1 + 2 m_2 u_2) / (m_1 + m_2)$.
   [A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION): −1 kg at 1 m/s on +2 kg at rest leaves at
   −3 m/s. The struck body moves at −2 m/s, toward the striker.

   The run reads both, the momentum
   $-1 \pm  4.8 \times  10^{-14} \mathrm{kg} \mathrm{m}/\mathrm{s}$ and the energy
   $-0.5 \pm  1.2 \times  10^{-13} \mathrm{J}$, kept. The contact pulls the two together. Where $m_1 + m_2 = 0$ the
   formula divides by zero and no outcome exists. The engine refuses the pair (A2.2).

Each case keeps every conservation law and loses the floor of energy. A pair of +m and −m costs zero energy and zero
momentum to make. So empty space has no reason to stay empty, and matter has no lowest state. General relativity
excludes such matter only through a condition on it: the positive energy theorem (R. Schoen and S.-T. Yau,
[Communications in Mathematical Physics 65, 45, 1979](https://doi.org/10.1007/BF01940959); E.

Witten, [Communications in Mathematical Physics 80, 381, 1981](https://doi.org/10.1007/BF01208277)) proves that an
isolated system whose matter meets the dominant energy condition has a total mass of zero or more. Zero only holds for
flat empty space. Bondi's mass breaks the condition, so the theorem does not refute it.

It shows that matter of our kind
adds to positive totals. The evidence for our universe's A2.2 is then two measurements and one argument. Every pushed
inertial mass moves with the push, and every source of gravitation pulls. A universe with both signs has no stable
state.

#### The third law, as the scene's pairs

Tier 2's engine has no interaction between bodies: every force is given from outside, and none depends on where another
body is (A2.9). So in Tier 2 the third law cannot arise from a law of force. It is a promise the author makes, which the
scene keeps and, since the re-opening, checks (A2.18). The author sets a push between two bodies, schedules it and ends
it as one pair. The pair holds the force on one and exactly its negative on the other, under one name (A2.15).

Skaters
of 50 and 100 kg pushed apart by 200 N for 0.5 s move off at −2 and +1 m/s. Pulling on a rope from 10 m apart they meet
two thirds of the way from the lighter one. Each product of mass and velocity comes out equal and opposite. Tier 4 names
that quantity; Tier 2 does not.

### Newton's laws, made explicit

#### The third law, registered

Press two identical pucks together on ice and let go. Nothing in the pair tells either puck which way to favour. So they
leave at equal speeds in opposite directions: whatever the first did to the second, the second did back, equal and
opposite. That is the third law, $F_{12} = -F_{21}$ at one instant (A2.18), and over an instant the same holds for the
two impulses, $J_{12} = -J_{21}$. Every interaction the engine makes between two bodies is now such a pair, one end the
other's reaction (`physics/dynamics/pairs.py`). The pairs are a push between two bodies (`set_force_pair`),
gravitation's pulls between two members (Tier 5), a collision's impulses (Tier 4) and each contact point's (Tier 7).

After every step the scene lists every interaction, `Scene.interactions()`. It sums each pair, and it fails the step
where a sum's range excludes zero, naming the pair and A2.18 (`simulation/interactions.py`). The engine refuses one end
of a pair set alone, `set_force` on the light skater's "push", for the same reason.

A pair adds nothing to the total. So a scene whose named forces are all pairs promises its momentum. It promises neither
energy, since the push does work on both bodies.

It promises no angular momentum either, since a push may point off the
line between them and turn the pair about the origin. In [Skaters push apart](preset:SKATERS_PUSH_APART) the pair is
(200, 0) N on the heavy skater and (−200, 0) N on the light one. It sums to (0, 0) N exactly at each of the 2000 steps
of the push. The system's momentum reads $(0 \pm  1.1 \times  10^{-11}, 0) \mathrm{kg} \mathrm{m}/\mathrm{s}$ at 2 s,
kept, against 150 J of kinetic energy the push has made.

The law holds where action is instantaneous, as the spec's assumption A5 takes it. That is the case in a contact, and in
Newton's gravitation, whose pull on each body points at where the other is now. Between moving charges it fails. The
magnetic forces two charges exert on each other are unequal and need not lie along one line. The field carries the
momentum the bodies lose (Tier 11c; `docs/project/plans/archive/tier11a.md`, "The third law fails between moving
charges").

### The simulation

Bodies with a mass (`simulation/scene.py`). In a scene of two or three axes, `add_body(name, x, v, mass)` adds a body
that moves under forces. It is Tier 2's particle, whose acceleration the forces on it give (A2.11). A mass belongs to
scenes of vectors, and Tier 0's line refuses it (A2.17). Choose a mass before a run. The scene accepts `set_mass` at the
start.

A run in progress refuses it (A2.16, A2.1), but for a rocket's engine since Tier 4's re-opening (A4.15).
`set_gravity(g)` sets the scene's one uniform field. The choice came before a run when Tier 2 closed. Since Tier 5 made
fields the environment's, a user can set or change it at any moment (A5.15). Every body with a mass registered to it
weighs m g in it. A body without a mass, Tier 1's, keeps the acceleration the scene sets for it and no pull acts on it
(A2.14).

#### Named forces and pairs

`set_force(id, name, f)` sets a named force that acts from that moment until you change or end it (None ends it). Set
at the start it is part of the start, and Reset brings back the forces each body started with (A2.12).
`schedule_force(id, t, name, f)` changes or ends it at the first step boundary whose time reaches t (A0.26). So a force
scheduled to end at 2 s acts through the step that ends at 2 s and no further.

`set_force_pair` and
`schedule_force_pair` act on two bodies at once, equal and opposite (A2.15). Each step the scene applies every body's
weight and named forces to its particle, for that step alone. Each change of a force begins a new stretch of the
calculator's motion. So the engine checks every step against $a = F/m$ in closed form (A2.13), as before on every axis.
`weight(id)`, `forces(id)` and `net_force(id)` read a body's forces now.

The readings (`simulation/readings.py`). A snapshot carries each body's mass, named forces, weight and net force, and
the scene's field. Each body's telemetry gains its mass and the net force of its last step. The list gives scheduled
changes of force by name, with None where a force ends.

The presets (`simulation/presets/tier2.py`) use the Scene's public calls alone. Each has an explainer whose code builds
the very same scene, and a test runs every Try:

1. [One push, a cart and a car](preset:CART_AND_CAR): Tier 1's trigger, answered
2. [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED): the spec's first scenario
3. [Heavy and light fall together](preset:MASSES_FALL_TOGETHER): the spec's second
4. [A cannon's push](preset:CANNON_PUSH): the spec's third
5. [No net force, no change](preset:FIRST_LAW)
6. [Forces add as vectors](preset:FORCES_ADD)
7. [Tug of war on ice](preset:TUG_OF_WAR)
8. [Skaters push apart](preset:SKATERS_PUSH_APART)
9. [Skaters pull on a rope](preset:PULLED_TOGETHER)
10. [A crate on the Moon](preset:CRATE_ON_THE_MOON)
11. [Launched masses share one path](preset:MASSES_ON_ONE_PATH)
12. [One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY)
13. [A kick in a crosswind](preset:CROSSWIND_KICK): a solid scene, three axes
14. [A model rocket's thrust](preset:MODEL_ROCKET)
15. [A spacecraft docks](preset:DOCKING)
16. [A drone hovers, climbs, and climbs on](preset:HOVER)
17. [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW): the third law bent (A2.19)
18. [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF): the third law bent, a pair gaining momentum from
    nothing
19. [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR): the scene read from a frame that accelerates
    (A2.20)
20. [Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER): impulses in lbf s read as N s pass the
    dimension check. Each enters at 1/4.448 of its size

The thought experiments (`simulation/presets/tier2_thought.py`), each a law bent or tested against a measurement:

21. [Newton's third law switched off](preset:THIRD_LAW_SWITCHED_OFF): a pair that pushes itself along
22. [Weighing without weight](preset:WEIGHED_WITHOUT_WEIGHT): Mach's definition of mass, in deep space
23. [The hammer and the feather on the Moon](preset:HAMMER_AND_FEATHER): Apollo 15, beside Newton's pendulums and
    MICROSCOPE
24. [The falling elevator](preset:FALLING_ELEVATOR): Einstein's elevator in the Earth's real pull, and its tides

Between them they use every kind of watch (a position, a velocity, a meeting). They use one body and several, a field
and none, two and three axes. They also use a stop at a time and at a watch. They use forces scheduled to end and to
change, pairs of forces, several named forces on one body. They include a body without a mass beside one with a mass,
and the Moon's and the Earth's real pull. They also include measured data beside a prediction
(`tests/test_tier2_presets.py`).

#### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| The same push on a light and a heavy body: $a = F/m$ | Tier 1's trigger to leave | [One push, a cart and a car](preset:CART_AND_CAR) |
| A 1 kg block under 5 N for 2 s reaches 10 m/s | the spec's first Tier 2 scenario | [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED) |
| Twice the force on one mass, twice the acceleration | Law II | [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED) |
| One force on bodies of different mass, accelerations in inverse ratio | Law II | [One push, a cart and a car](preset:CART_AND_CAR), [One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY) |
| A 2 kg and a 10 kg body fall together, derived from $F = m g$ and $a = F/m$ | the spec's second scenario; A2.7 | [Heavy and light fall together](preset:MASSES_FALL_TOGETHER) |
| Weight in proportion to mass | Definition I; Lewin, Lecture 6 | [Heavy and light fall together](preset:MASSES_FALL_TOGETHER), [Launched masses share one path](preset:MASSES_ON_ONE_PATH) |
| A cannonball launched by a force over one step: accumulate, then clear | the spec's third scenario; A2.5 | [A cannon's push](preset:CANNON_PUSH) |
| A body whose acceleration is given beside one whose acceleration is caused | A2.14 | [A cannon's push](preset:CANNON_PUSH) |
| No force: a body keeps its velocity | Law I | [No net force, no change](preset:FIRST_LAW) |
| Balanced forces: no change | Law I; A2.6 | [No net force, no change](preset:FIRST_LAW), [Forces add as vectors](preset:FORCES_ADD) |
| Coasting at constant velocity between forces | Law I | [One push, a cart and a car](preset:CART_AND_CAR), [A spacecraft docks](preset:DOCKING) |
| Forces at an angle add as vectors | Corollary I; A2.4 | [Forces add as vectors](preset:FORCES_ADD) |
| Only the net force counts | Law II | [Tug of war on ice](preset:TUG_OF_WAR) |
| A push between two bodies, equal and opposite | Law III; A2.15 | [Skaters push apart](preset:SKATERS_PUSH_APART) |
| A pull between two bodies, and where they meet | Law III; A2.15 | [Skaters pull on a rope](preset:PULLED_TOGETHER) |
| Mass is not weight: one mass in two fields | A2.2, A2.7 | [A crate on the Moon](preset:CRATE_ON_THE_MOON) |
| A projectile's path does not depend on its mass | A2.7 | [Launched masses share one path](preset:MASSES_ON_ONE_PATH) |
| A constant wind on a body falling in a field | the spec's "constant wind" | [One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY) |
| Forces in three axes | A1.2; A2.4 | [A kick in a crosswind](preset:CROSSWIND_KICK) |
| A thrust against the weight, then free flight | Law II | [A model rocket's thrust](preset:MODEL_ROCKET) |
| A force reversed: speeding up, then slowing to rest | Law II; A2.12 | [A spacecraft docks](preset:DOCKING) |
| A thrust that balances a weight: hovering, and a steady climb | Law I; A2.6 | [A drone hovers, climbs, and climbs on](preset:HOVER) |
| A push between two bodies, equal and opposite, beside one bent to act on one body: the pair's momentum and centre of mass | Law III; Corollary IV; A2.15 | [Newton's third law switched off](preset:THIRD_LAW_SWITCHED_OFF) |
| Mass defined by pushing, with no weight: the inverse ratio of velocities, the same for every spring, multiplying along a chain | Mach (1883); Definition III | [Weighing without weight](preset:WEIGHED_WITHOUT_WEIGHT) |
| Gravitational and inertial mass equal: three bodies 200 000 times apart in weight land together, beside two measurements | Apollo 15 (1971); Book III, Proposition VI; MICROSCOPE (2022); A2.7, A0.40 | [The hammer and the feather on the Moon](preset:HAMMER_AND_FEATHER) |
| A freely falling frame is inertial for what falls in it, up to the tides | Einstein (1907); A2.7, A2.10 | [The falling elevator](preset:FALLING_ELEVATOR) |
| The third law turned off: one push on one body, the pair's momentum gained from nothing | Law III bent; A2.19 | [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW) |
| The third law turned off: two pushes that drive the pair along together | Law III bent; A2.19 | [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF) |
| A frame that accelerates: the frame force −m A counted, the laws checked there every step, the tide left over | Einstein (1907); A2.10, A2.20 | [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR) |
| Impulses in lbf s read as N s: the right dimension, the wrong scale | Mars Climate Orbiter Mishap Investigation Board, Phase I Report (1999) | [Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER) |
| Aristotle's law: the net force sets a speed; a heavier body falls faster; Galileo's folio 107v excludes it at $278\sigma$ | Aristotle Physics IV.8; A2.3 bent; Galileo, Ms. Gal. 72, folio 107v | [Aristotle's world: a thrown stone falls straight down](preset:ARISTOTLES_WORLD) |
| Inertia that depends on direction: a push at 45° accelerates a body at 33.7°; Drever's bound excludes it by $10^{22}$ times | Cocconi & Salpeter (1958); Hughes et al. (1960); Drever (1961); A2.21 bent | [Inertia that depends on direction](preset:DIRECTIONAL_INERTIA) |

The sandbox (`python3 -m viz`) loads, runs and validates every Tier 2 preset in its plane and solid views
(`tests/test_viz_sandbox.py`), and builds Tier 2's scenes by hand (`tests/test_viz_dynamics.py`):

- The Objects panel adds a body with a mass, and lists each body with its mass.
- For a body with a mass, the Inspector takes its mass, refused once a run has begun. It reads out the acceleration the
  forces give in place of acceleration fields. Its Forces section lists each named force, the weight and the net force
  with their ranges. It sets or ends a named force, as components or as a length and angles. The force acts on the body
  alone or as a pair with another, now or scheduled for a moment. It also lists the scheduled changes of force.
- The scene toolbar chooses the field (none, Earth's, the Moon's, or components of one's own) before a run.
- The views draw each force, the weight and the net force as arrows on one newton scale, toggled by View > Force arrows.
- The Readings give each body's mass and net force, and the field.

As at the earlier tiers, it never imports the engine: every number it draws comes from `simulation.readings`. Every edit
is one of the Scene's public calls.

The lessons (`python3 -m viz.lessons --lesson 2`) set these notes beside a live scene, each preset named above a link
that loads it.

### Assumptions

Every assumption is stated in code, beside the code that enforces it and the test that checks it. The enforcing code
cites the assumption back by its id. Tests fail if an entry names missing code or a missing test. They also fail if the
code does not cite its entry, or if an entry is missing here.

The registries in `physics/assumptions/tier2.py` and
`simulation/assumptions.py` (`TIER2_ASSUMPTIONS`) are authoritative. Tier 0's and Tier 1's assumptions all still hold
(`tier0.md`, `tier1.md`). A2.1 is the spec's Foundational Assumptions Registry entry that first needs a mass.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A2.1 | Mass is conserved | A body's mass never changes: no energy given to it or taken from it alters it. Re-opened at Tier 4: a body with an engine loses the parcels it sheds to its exhaust (A4.13) and the stages it drops (A4.14), and the mass of body and exhaust together is kept. No line can check it: a mass is set when a body is made and no step writes it, and the test named beside this entry holds that it never changes. | `tier2_dynamics.particle.Particle.mass` |
| A2.2 | Mass is inertia, a surely positive number of kilograms | A body's mass is a scalar in kilograms, the SI unit Tier 2 names with the newton, kg m/s^2; it is surely positive, zero, negative or possibly either is refused, and it measures how much the body resists a change of velocity. A scene's universe may bend the sign (A0.43): its masses may then be negative, surely nonzero, one mass resisting a push, feeling a pull and making one (Bondi 1957); a range holding zero is refused in every universe. Every check of a mass states the universe's signs on its line. Where a formula has no meaning for a negative mass it refuses one with its reason: a circular orbit about it, a gas of such molecules, a rigid body's contacts, a body turning in three axes; a collision, or a lump of bodies that met, whose masses may sum to zero is refused. Charges, joints, frames and relativity keep masses positive, and a scene that gives one of them a negative mass is refused. | `tier2_dynamics.closed_form.checked_mass`, `tier2_dynamics.closed_form.checked_signs`, `tier2_dynamics.closed_form.checked_total`, `tier2_dynamics.closed_form.acceleration`, `tier2_dynamics.closed_form.weight`, `tier2_dynamics.particle.Particle.signs`, `tier2_dynamics.units`, `tier3_energy.energy.kinetic`, `tier4_momentum.momentum.of`, `tier4_momentum.collisions.elastic`, `tier4_momentum.collisions.stuck`, `tier5_gravitation.gravity.circular_speed`, `tier5_gravitation.gravity.period`, `tier6_rotation.body.RigidBody`, `tier9_oscillation.system.SpringSystem.accelerations`, `tier12_thermodynamics.gas.Disc`, `simulation.bends.negative_mass_reach`, `simulation.oscillator._calculator` |
| A2.3 | The second law, F = ma | A body's acceleration in a step is the net force on it then times one over its mass, and the step is Tier 1's forward Euler on that acceleration, axis by axis. A scene's universe may bend that to Aristotle's law (A0.43): the net force gives a body the velocity F / R, R the medium's resistance in kg/s, stepped by forward Euler on x' = F(x) / R; a rigid body, a spring, a charge, a collision and gravitation between bodies are refused there. | `tier2_dynamics.closed_form.acceleration`, `tier2_dynamics.particle.Particle.step`, `tier2_dynamics.closed_form.checked_resistance`, `tier2_dynamics.closed_form.aristotle_velocity` |
| A2.4 | Forces add as vectors | The net force on a body is the vector sum of every force applied to it for a step; a force is a vector of newtons with the body's number of axes, and has no class of its own. | `tier2_dynamics.particle.Particle.apply_force` |
| A2.5 | A force acts for one step | Forces are gathered for the next step, act through it, constant as acceleration is (A0.15), and are then cleared: what should go on acting is applied again each step. No line can check it: the clearing after a step is construction, and a force that outlived its step would show in the next step's sum, which the test named beside this entry holds. | `tier2_dynamics.particle.Particle.step` |
| A2.6 | The first law | With no net force a body's velocity is unchanged, exactly: balanced forces sum to zero, and zero acceleration changes nothing. No line can check it: with no net force the acceleration is zero, and zero changes nothing in exact arithmetic; the test named beside this entry holds the velocity. | `tier2_dynamics.particle.Particle.step` |
| A2.7 | Weight is mass times the field | In a uniform field g a body's weight is m g; the mass that feels the field is the mass that resists it, so every body falls at g, whatever its mass: Galileo's result, now derived where Tier 0 built it in (A0.14). Checked by checked_vector and checked_mass in closed_form.weight for the field and the mass; the law itself is the function's value. | `tier2_dynamics.closed_form.weight` |
| A2.8 | Acceleration comes from the net force | A body with a mass has no acceleration of its own to set: its acceleration is what the forces on it give. | `tier2_dynamics.particle.Particle.a` |
| A2.9 | Forces come from outside | Every force on a body is given to it: a push, or a uniform field's pull. No force depends on where another body is, so bodies never act on one another (two-body interaction is Tier 4's and Tier 5's). No line can check it: a force reaches a body as a vector with no record of its source, so no line can see whether another body gave it; the test named beside this entry holds the axes. | `tier2_dynamics.particle.Particle.apply_force` |
| A2.10 | The frame is inertial | Newton's laws hold in the frame positions are given in, which is itself not accelerating: a body's acceleration is the net force over its mass and nothing more, no fictitious force ever added. Re-opened in Tier 2: the scene may be read from a frame that accelerates, where the frame force -m A is counted (A2.20); it still steps in this one. Restated in Tier 10: the scene's frame is inertial, and turning coordinates are a choice of coordinates, and the scene never steps in them; read in them, a body at rest breaks the first law until the Coriolis and centrifugal terms are counted, which in a Lagrangian come from L itself (A10.12). No line can check it here: frames.unexplained counts the fictitious terms only where a frame is read, and the scene's frame is inertial by definition. | `tier2_dynamics.particle.Particle.step` |
| A2.11 | A body with a mass is moved by its forces | A body with a mass is Tier 2's particle: each step every force on it, its weight and its named forces, is applied to it for that step alone, and it is never given an acceleration, by an edit or a schedule. | `simulation.scene.Scene.step`, `simulation.scene.Scene.set_acceleration`, `simulation.scene.Scene.schedule_acceleration` |
| A2.12 | A force lasts until it is changed | A body's named force acts from the moment it is set, by hand or by a schedule, until it is changed or ended; set at the start it is part of the start, and Reset brings back the forces the body started with. | `simulation.scene.Scene.set_force`, `simulation.scene.Scene.schedule_force`, `simulation.scene.Scene._apply_due_changes`, `simulation.scene.Scene.reset` |
| A2.13 | The calculator follows $a = F / m$ | For a body with a mass, each stretch of the calculator's motion has the acceleration its forces give, F / m, the forces summed from zero in the order the particle adds them, weight first; each change of a force begins a new stretch. | `simulation.scene.Scene._forces_on`, `simulation.scene.Scene._net_force`, `simulation.scene.Scene._acceleration` |
| A2.14 | One uniform field per scene | A scene has at most one uniform field g, a field of its environment, set, changed or taken away at any moment; every body with a mass registered to it weighs m g in it, and a body without a mass is not pulled: its acceleration is given. | `simulation.scene.Scene.set_gravity`, `simulation.scene.Scene._forces_on`, `simulation.scene.Scene.weight` |
| A2.15 | A push between two bodies is a pair | A push between two bodies is set, scheduled and ended as a pair: the force on one and its opposite on the other, under one name (Newton's third law, A2.18); with the third law turned off, the force on the first alone (A2.19). | `simulation.scene.Scene.set_force_pair`, `simulation.scene.Scene.schedule_force_pair` |
| A2.16 | A mass is chosen before a run | A body's mass may be chosen at the start; during a run only a rocket's engine changes it (the spec's A2.1, held by the scene, re-opened at A4.15). | `simulation.scene.Scene.set_mass` |
| A2.17 | A mass needs vectors | Bodies with a mass, their forces and the field are vectors: they live in scenes of two or three axes; Tier 0's line has none. | `simulation.scene.Scene.add_body`, `simulation.scene.Scene.set_gravity` |
| A2.18 | The third law: every interaction is a pair | Every interaction between two bodies is a pair at one instant: the push the first gives the second and the push the second gives the first are equal and opposite, F_12 = -F_21, and so are their integrals over an instant, a collision's or a contact point's impulses. A push between two bodies, gravitation's pulls between two members, a collision and a contact point are each made as such a pair, one end the other's reaction, and one end of a push set as a pair is never changed alone. After every step each pair's sum must hold zero within its ranges, or the step fails naming the pair. Gravitation's pulls, a collision's impulses and a contact point's lie along one line; a push between two bodies may point anywhere, so it keeps the total momentum and may turn the pair about the origin. The law holds where action is instantaneous (the spec's A5): a contact, and Newton's gravitation, which acts at once across any distance. Between moving charges it fails (Tier 11a, A11.13): a charge moving at v makes a magnetic field (mu0 / 4 pi) q v x r / r^3, and the magnetic forces two moving charges give each other are unequal and off the line between them. Where a charge moves in another's magnetic field the scene withholds momentum and angular momentum (A11.17), and the forces are made as no pair; Tier 11c finds the missing momentum in the field. | `simulation.scene.Scene.set_force_pair`, `simulation.scene.Scene.schedule_force_pair`, `simulation.scene.Scene.interactions`, `simulation.scene.Scene.laws`, `simulation.interactions.Pairs.register`, `simulation.interactions.refuse_one_end`, `simulation.interactions.interactions`, `simulation.interactions.promises`, `simulation.scene.Collision`, `tier2_dynamics.pairs.reaction`, `tier2_dynamics.pairs.balanced`, `tier4_momentum.collisions.elastic`, `tier4_momentum.collisions.stuck`, `tier5_gravitation.fields.Gravitation.pair_force`, `tier5_gravitation.fields.Gravitation.forces`, `tier7_collision.solver.apply_impulse`, `simulation.charges.Charges.withheld` |
| A2.19 | The third law may be turned off | A scene may turn Newton's third law off for pushes between two bodies, before a run: a push set as a pair then acts on its first body alone, its reaction never made, a scheduled reaction included. Collisions, contacts and gravitation keep their pairs; the bend of A4.3 reaches a collision's and a contact point's. The step's check applies the bent law: a push carries no reaction on its second body, or the step fails. The environment no longer promises momentum, energy or angular momentum for the pair, and the Laws table says why: the two bodies' total momentum changes by the push's impulse. The switch is a bend of the scene's universe (A0.43): set_third_law(on) is bend("A2.19", on), and the Universe panel shows it. | `simulation.scene.Scene.set_third_law`, `simulation.scene.Scene.third_law`, `simulation.scene.Scene.remake_reactions`, `simulation.bends._third_law_withholds`, `simulation.scene.Scene.set_force_pair`, `simulation.scene.Scene.laws`, `simulation.scene.Scene._apply_due_changes`, `simulation.interactions.reaction_of`, `simulation.interactions.check`, `simulation.interactions.promises` |
| A2.20 | A frame that accelerates is read from the scene's own | The scene steps in its own frame, inertial (A2.10). It may be read from a frame riding a body with a mass: its origin at the body's centre X, its axes parallel to the scene's. There a body reads x' = x - X, v' = v - V and a' = a - A, and the first two laws hold once the frame force -m A is counted on every body. After every step, with the frame's forces counted, each body's a' less the forces counted over its mass must hold zero within its ranges, or the step fails. Uncounted, the readings show the laws failing wherever A is not zero. | `simulation.scene.Scene.set_frame`, `simulation.scene.Scene.set_fictitious_forces`, `simulation.scene.Scene.step`, `simulation.frames.observe`, `simulation.frames.check`, `simulation.readings.frame`, `tier2_dynamics.frames.seen`, `tier2_dynamics.frames.frame_force`, `tier2_dynamics.frames.unexplained`, `tier2_dynamics.frames.holds` |
| A2.21 | Inertia is the same in every direction | A body's inertia is one number, its mass, whichever way it is pushed, so a net force gives an acceleration along itself. A scene's universe may bend that (A0.43): the mass is then the tensor m (1 + δ ŷŷ), δ above -0.5 and at most 1, and a = M⁻¹ F; the World steps every body with a mass, and a line, rigid bodies, springs, charges, collisions, relativity and Aristotle's law are refused. Drever's 1961 nuclear precession bounds δ below 5e-23. | `tier2_dynamics.closed_form.acceleration`, `tier2_dynamics.closed_form.checked_anisotropy`, `simulation.scene.Scene.step` |

The scene steps in its own frame, inertial, as Newton's laws need (A2.10). The particle's step states it in code. Since
a re-opening of Tier 2, the engine may also read the scene from a frame riding one of its bodies. In that frame the
frame force −m A counts, and the engine checks the laws after every step (A2.20). It still steps in its own.

### Measured and logged

Runs of the presets and their variations (each figure is also checked by a test or an explainer):

| Run | Noticed at | Proven window | Calculator |
|---|---|---|---|
| 200 N for $2 \mathrm{s}, \mathrm{d}t = 10 \mathrm{ms}$: the car's 0.2 m/s / the cart's 10 m/s | 1.00 s / 1.01 s | 0.99 to 1.01 s / 0.99 to 1.01 s (cart x 4.8014 to 5.1006 m) | 1 s at 0.1 m / 1 s at 5 m; 20 and 0.4 m/s at 3 s, 40 and 0.8 m along |
| 1 kg under 5 N: 10 m/s | 2.00 s | 1.99 to 2.01 s (x 9.8007 to 10.1003 m) | 2 s at 10 m |
| 10 g, 2 kg and 10 kg from 20 m on the Earth, $\mathrm{d}t = 1 \mathrm{ms}$ | 2.019 s, all three | 2.018 to 2.020 s; heights equal to $3\cdot 10^{-12} \mathrm{m}$ at every step | 2.01823 s |
| The same, $\mathrm{d}t = 10 \mathrm{ms}$ | 2.03 s, all three | 2.01 to 2.03 s | 2.01823 s |
| Cannonball pushed for 1 ms: top / landing; the launched ball's landing | 1.441 s / 2.881 s / 2.882 s | 1.440 to 1.441 s (x 20.3435 to 20.3717 m, y 10.1619 to 10.1902 m) / 2.878 to 2.882 s (x 40.6798 to 40.7505 m) / 2.880 to 2.883 s (x 40.7294 to 40.7718 m) | 1.44010 s at (20.359, 10.176) m / 2.87971 s at 40.718 m / 2.88021 s at 40.732 m |
| Sled, a rope let go at 5 s: 4 m/s | 6.00 s | 5.99 to 6.01 s (x 12.9403 to 13.0401 m) | 6 s at 13 m |
| Box under 3 N east and 4 N north: $x = 6 \mathrm{m}, y = 8 \mathrm{m}$ | 2.01 s | 1.99 to 2.02 s (x 5.8804 to 6.1206 m, y 7.8405 to 8.1609 m) | 2 s at (6, 8) m |
| Tug of war: 1 m/s / 10 m | 5.00 s / 10.01 s | 4.99 to 5.01 s / 9.99 to 10.02 s (x 9.96 to 10.04 m) | 5 s / 10 s; the two crates bit for bit equal |
| Skaters pushing apart: −1 and 0.5 m/s | 0.25 s | 0.24 to 0.26 s | 0.25 s at −0.125 and 1.0625 m; −2 and +1 m/s after 0.5 s |
| Skaters on a rope: the meeting | 4.72 s | 4.71 to 4.73 s (x 6.6270 to 6.7119 m and 6.6441 to 6.6865 m) | 4.714045 s at 6.6667 m |
| Crate on the Moon: 5 m/s / the landings | 1.001 s / 2.482 s | 1.000 to 1.001 s / 2.481 to 2.483 s (x 15.3760 to 15.4132 m) | 1 s / 2.48130 s at 15.392 m |
| 0.1 kg and 10 kg launched at 20 m/s and 45° | 2.882 s, both | 2.880 to 2.883 s (x 40.7293 to 40.7717 m) | 2.88021 s at 40.732 m |
| 1 N of wind on 0.5 kg and 5 kg | 2.019 s, both | 2.018 to 2.020 s (x 4.0683 to 4.0804 m and 0.40683 to 0.40804 m) | 2.01823 s at 4.0733 and 0.40733 m |
| 1 N crosswind on a 0.45 kg kick (three axes) | 2.882 s | 2.880 to 2.883 s (z 9.2096 to 9.2352 m) | 2.88021 s at (40.732, 0, 9.2173) m |
| Model rocket, $\mathrm{d}t = 10 \mathrm{ms}$: 30.36 m up / top / 30.36 m down / landing | 2.01 / 5.10 / 8.19 / 9.07 s | 2.00 to 2.02 / 5.09 to 5.10 (y 76.9852 to 77.5936 m) / 8.17 to 8.21 / 9.05 to 9.08 s | 2.00001 / 5.09156 s at 77.289 m / 8.18311 / 9.05904 s |
| Drone, rotors set to its weight at 10 m: 2.5 m/s | 3.000 s | 2.999 to 3.000 s (y 11.2450 to 11.2500 m) | 3 s at 11.25 m; at 6 s 25 m up at 5.00007 m/s |
| Docking: 2.5 m/s / 100 m / 2.5 m/s | 5.01 / 25.01 / 35.00 s | 4.99 to 5.01 / 24.99 to 25.02 / 34.99 to 35.01 s | 5 / 25 / 35 s; at rest 150 m on at 40 s |
| Third law switched off, at 3 s: the honest pair / the one-sided pair | no watch | pucks at −7.485 ± 0.015 and 15.97 ± 0.03 m, centre ⅓ m to the last digit / centre 5.32 ± 0.01 m, momentum $(6 \pm  5.1 \times  10^{-14}, 0) \mathrm{kg} \mathrm{m}/\mathrm{s}$ | centre ⅓ m / 5⅓ m, moving at 2 m/s |
| Weighing without weight: the four ratios $-v_1/v_2$ | no watch | 3.7 and 3.7 (springs A and B), 2, 7.4, each to within $1.1 \times  10^{-14}$ | 3.7, 3.7, 2, 7.4 |
| Hammer, feather and elephant from 1.6 m on the Moon, $\mathrm{d}t = 1 \mathrm{ms}$ | 1.405 s, all three | 1.403 to 1.405 s, each | 1.40363 s at 2.2798 m/s; $\eta  = (1.4 \pm  6.6) \times  10^{-16}$ |
| Falling elevator, $\mathrm{d}t = 2 \mathrm{ms}$: the apple seen from the passenger at 4 s | no watch | $x 0.79999014 \pm  4.9 \times  10^{-9} \mathrm{m}, v_y 1.23 \times  10^{-5} \pm  9.7 \times  10^{-6} \mathrm{m}/\mathrm{s}$ | 0.8 m less 9.86 µm; 24.7 µm up |

Euler's declared error is the true error under a constant force, as it was under a constant acceleration. At 0.5 s the
cart is 1.225 ± 0.025 m along, against the calculator's 1.25 m. Once a force stops, the error stops growing: the cart is
0.1 m behind from 2 s on, its range 0.1 m. A force reversed undoes it. The docking spacecraft lags 0.025 m through its
first burn and leads by as much through its second.

It comes to rest at 150 ± 0.05 m against the calculator's 150 m. A
velocity under no net force carries no error at all: the puck's 3 m/s and the balanced sled's 2 m/s have ranges of
exactly zero. A push lasting one step gives its velocity change exactly. Euler moves the body through that step at the
velocity it began with. The cannonball stays at the origin through its push, 1 cm behind the calculator, and declares
exactly that 1 cm.

Cost on this machine: a step of a two-axis Tier 2 particle under one force takes about 37 µs. A three-axis one takes
about 51 µs, against 25 µs for Tier 1's two-axis particle. In the Earth's real pull a step costs about five times as
much. In the cloud container of 2026-10-06, under load, a docking step took 0.21 ms of CPU and a model rocket step 1.0
ms. The heaviest presets are now the model rocket (9060 steps, 9.3 s of CPU there) and the crosswind kick (2882 steps of
two three-axis bodies, 8.6 s).

#### A defect, found here and fixed in Tier 0

At first the engine could not step a drone hovering, its rotors' thrust balancing its weight. Neither 9.8 nor 19.6 has
an exact binary64 value. So a 2 kg body's weight in $(0, -9.8) m/\mathrm{s}^2$, plus a thrust of (0, 19.6) N, sums to
$(0, 0) \pm  3.6\cdot 10^{-15} \mathrm{N}$: zero, with a range on both sides of zero. Euler's truncation bound
$\frac{1}{2}\cdot |a|\cdot \mathrm{d}t^2$ then had a range reaching below zero, and `Quantity.widened_by` refused it
with `ValueError: an error bound cannot be negative`. Tier 0's `Particle1D` failed alike.

The fix is a logged re-opening of Tier 0 (`tier0.md`, Re-openings, item 3). It lets `widened_by` refuse only a bound
surely below zero, and widen by the bound's upper end. `HOVER`, its rotors now at its weight in the Earth's real pull,
hovers at 10 m to within $1.2\cdot 10^{-7} \mathrm{m}$, the range of the Earth's G M. It then climbs on at 5 m/s, and
the engine validates its 2.5 m/s event at 3 s. While it hovers the calculator declines to say when it reaches that
velocity, since the acceleration may be zero within its range (A0.11). It logs that it cannot answer.

### Measured data

Presets set Tier 2's laws beside the measured values (`simulation/datasets/falling.py`, `collisions.py`,
`moon_gravity.py`; A0.40).

Heavy and light fall together. [Heavy and light fall together](preset:MASSES_FALL_TOGETHER) reads the Eötvös ratio
$\eta  = 2 |a_1 - a_2| / |a_1 + a_2|$ of its marble and its 10 kg ball. It takes each body's weight over its mass and
the pull at its place. Newton's law gives 0, to the float's rounding. Beside it stand two measurements.

Newton hung
equal weights of gold and of wood, and of seven other substances, in two equal boxes on threads of 11 feet. He saw them
swing together. A difference "less than the thousandth part of the whole" would have shown (Principia, 1729, Book III,
Proposition VI). That gives an upper limit of 0.001, with no stated confidence. MICROSCOPE let a platinum mass of
0.401706 kg and a titanium mass of 0.300939 kg fall together round the Earth for two and a half years. It found
$\eta  = (-1.5 \pm  2.3 \mathrm{stat} \pm  1.5 \mathrm{syst}) \times  10^{-15}$ (Touboul et al., Phys.

Rev. Lett. 129, 121102, 2022; the masses from Table I of the 2017 letter), $2.75 \times  10^{-15}$ the two added in
quadrature. The pendulums allow Newton's 0, and it agrees with MICROSCOPE at $0.55\sigma$. Aristotle's rule, read as
a fall in proportion to weight, gives the pendulums' equal weights equal falls. So the pendulums cannot tell the two
laws apart.

MICROSCOPE's unequal masses it gives $\eta  = 0.2868$, which disagrees by $10^{14}\sigma$.

The third law. Newton let pendulums of ten feet swing into one another after descents of 8, 12 and 16 feet. He found the
changes of motion equal and opposite "without an error of 3 inches" (the Scholium after the Laws). Read as a share of
the least descent, 3 inches in 8 feet, it bounds the changes' imbalance $|\Delta{}p_1 + \Delta{}p_2| / |\Delta{}p_1|$
below 1/32.

The reading is this dataset's, and Newton states no confidence.
[Skaters push apart](preset:SKATERS_PUSH_APART) gives 0, which the limit allows. With the third law off,
[the same push](preset:SKATERS_WITHOUT_THE_THIRD_LAW) gives 1 and
[the pair that pushes itself](preset:PAIR_PUSHES_ITSELF) 2, both excluded. Before a run the scene reads the share from
the forces, and after it from the changes of motion.

The Moon's pull. [A crate on the Moon](preset:CRATE_ON_THE_MOON) sets the pull of the Moon's sphere beside Apollo 17's
traverse gravimeter (`simulation/datasets/moon_gravity.py`; A0.40). The gravimeter's reading at the lunar module's site,
tied to a known gravity on the Earth, was 162 694.6 mgal with "an uncertainty of +-5 mgal" (M. Talwani and others,
"Traverse Gravimeter Experiment", Apollo 17 Preliminary Science Report, NASA SP-330, 1973, chapter 13. The report's
text, read in the PDF at the Washington University PDS Geosciences node).

It gives $1.626946 \mathrm{m}/\mathrm{s}^2$
with $\sigma  = 5 \times  10^{-5} \mathrm{m}/\mathrm{s}^2$. The kind of uncertainty is unstated; we read it as a
standard one. A second value after the third moonwalk, 162 701.5 mgal, the authors do not adopt. For the engine's G M
and mean radius, $G M/r^2$ gives $1.62421 \mathrm{m}/\mathrm{s}^2$ at the mean sphere.

The lunar module stood 2626.1 ± 4.9 m below that sphere: its distance from the Moon's centre of mass is 1,734,773.9 m
(I. Haase and others, *Earth and Space Science* 6, 59 to 95, 2019, Table 3, row LM, from a terrain model tied to the
Lunar Orbiter Laser Altimeter. The radius's $\sigma, 1.64 \mathrm{m}$, combines the paper's 1 m altimeter accuracy and
1.3 m terrain scatter in quadrature. The range spans $3\sigma)$.

The report's own free-air gradient,
$2 \mathrm{g}/r = 0.19$ mgal/m, carries the pull to the site: $1.62921 \mathrm{m}/\mathrm{s}^2$. The report prints two
digits, so the range is half a unit either side, 0.185 to 0.195 mgal/m. The unrounded $2 G M/r^3$ is 0.1865 mgal/m,
inside it. The range, 1.62902 to $1.62939 \mathrm{m}/\mathrm{s}^2$, adds the gradient's curvature
$(g x^2 (3 - 2x)/(1 - x)^2, x$ the depth over the radius, $1.1 \times  10^{-5} \mathrm{m}/\mathrm{s}^2)$ and the
planet's turning left out. The measurement lies $2.26 \times  10^{-3} \mathrm{m}/\mathrm{s}^2$ below the nominal pull,
$45.2\sigma$, and $41.5\sigma$ from the nearest value the range allows: disagrees.

The 0.14 percent between them is what a sphere leaves out, the Moon's mass anomalies and flattening (A5.27). The engine
reads no source for their separate sizes. An earlier version of this row widened the range by relief figures quoted from
memory; it is withdrawn.

### Deliberately left out

- The normal force, a floor, and anything resting on anything: contact is Tiers 7 and 8. A body in a field always falls;
  $y = 0$ is a level that stops no body (A0.31). So there is no scale reading, no apparent weight in an elevator (MIT
  8.01, Lecture 7). No pushing a crate along the ground: on the Moon the pushed crate falls as it goes.
- Inclines, friction and tension (MIT 8.01, Lectures 7 and 8): Tier 8 (constraints, joints, friction; its scenario is a
  block on an inclined plane). A rope here is a given force; no constraint works out a tension.
- Drag, a force that depends on the body's speed through the air: no tier of the spec names it. Tier 9 brings damping, a
  velocity-dependent force in its oscillators. A "wind" here is the spec's constant force.
- Contact and collisions: Tiers 4 and 7. The billiard balls of the trigger pass through each other.
- Gravitation between bodies, $F = G m_1m_2/r^2$: Tier 5. A body's weight here comes from a uniform field the scene is
  given (A2.9).
- Circular motion and the centripetal force (MIT 8.01, Lecture 5): a force that turns with the body, which no constant
  force or field gives.
- Springs, F = −kx: Tier 9.
- Energy, work and momentum as named concepts: Tiers 3 and 4. They appear in these notes only as products a later tier
  will name.
- More than one uniform field: a scene has one (A2.14). When Tier 2 closed, the engine refused a field that changes
  mid-run; Tier 5's environment allows it (A5.15).
- A mass that changes, such as a rocket burning its fuel: A2.1, relaxed only at Tier 13b.

### Departures from the spec

1. Mass in Tier 0's `Dimension`. The spec says no units library before Tier 9; the user's standing rule puts a units
   algebra in from Tier 0. Tier 1's trigger needs kilograms, so Tier 0's dimension gains a mass exponent, as a logged
   re-opening (`tier0.md`, *Re-openings*, item 2). The kilogram and the newton are named in Tier 2's package, so Tier
   0's code carries only the exponent.
2. Tier 2's own `Particle`. The spec adds `mass` to `Particle`. Tier 1 is closed, so its `Particle` does not change.
   Tier 2's is a subclass that adds the mass and the force accumulator. It reuses Tier 1's step bit for bit.
3. Forces in two or three axes. The spec's `apply_force(f: Vector2)` takes a force of the body's own number of axes, two
   or three, by Assumption A1.2.
4. One field per scene. The spec's "known, externally-specified force field" is, in the scene, at most one uniform field
   (A2.14). The scene chooses that field before a run, as it did when Tier 2 closed. Since Tier 5 the field can change
   at any moment (A5.15). Other constant forces, a wind or a thrust, are named forces on single bodies.
5. The third law lives in the scene. The engine has no interaction (A2.9), so it cannot produce a reaction. The scene
   encodes the third law as pairs set, scheduled and ended together (A2.15).
6. Named forces last. The engine's forces act for one step (A2.5), as the spec says. The scene's named forces last until
   someone changes them (A2.12). The scene applies them again every step: A2.5's "applied again each step", done for the
   author.
7. Presets, readings and the sandbox at Tier 2 work as at Tiers 0 and 1. By the user's instruction, every scenario the
   tier covers is simulatable.

### The trigger to leave

`tests/test_tier2_billiards.py`: a 0.17 kg ball rolls at 2 m/s along a frictionless table at an identical ball 1 m away,
at rest. On a real table the first stops dead at the contact and the second leaves at 2 m/s. Tier 2 can move each ball
under any force it is given, but nothing in it says what happens where they touch. A particle has no size, so they never
touch. No force arises between them, since every force comes from outside (A2.9).

And there is no momentum to share and no impulse to share it with. The first ball passes straight through the second and
rolls on at 2 m/s, and the second never moves. The test asks Tier 2 for the second ball's 2 m/s, and fails with Tier 2's
vocabulary on that assertion. It is a strict expected failure: the lasting record of Tier 2's limit. Momentum and
collisions are Tier 4's.

### Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| Mass | inertia, a surely positive scalar in kilograms, fixed during a run (A2.1, A2.2) | `tier2_dynamics.closed_form.checked_mass`, `Particle.mass` (engine); `Scene.add_body`, `set_mass` (simulation); the Inspector's mass (sandbox) |
| The newton | $1 \mathrm{N} = 1 \mathrm{kg} \mathrm{m}/\mathrm{s}^2 (A2.2)$ | `tier2_dynamics.units.KILOGRAM`, `NEWTON` (engine) |
| The second law | $a = F (1/m)$, stepped by Tier 1's Euler (A2.3) | `tier2_dynamics.closed_form.acceleration`, `Particle.step` (engine) |
| Superposition | the net force is the vector sum (A2.4) | `Particle.apply_force` (engine); `Scene.net_force` (simulation) |
| Accumulate, then integrate | forces gathered for one step and cleared (A2.5) | `Particle.apply_force`, `Particle.step` (engine) |
| The first law | no net force, no change of velocity, exactly (A2.6) | `Particle.step` (engine); `FIRST_LAW` (preset) |
| An inertial frame | the frame of every scene, with no fictitious force (A2.10) | `Particle.step` (engine); `ONE_BALL_TWO_TRAINS`, `FALLING_ELEVATOR` (presets) |
| Weight | m g in a uniform field; the planet's pull since Tier 5 (A2.7, A2.14, A5.27) | `tier2_dynamics.closed_form.weight` (engine); `Scene.set_gravity`, `set_planet`, `weight` (simulation) |
| Mass defined by pushing | the inverse ratio of the velocities two bodies give each other | `WEIGHED_WITHOUT_WEIGHT` (preset) |
| The third law | every interaction a pair, summed and checked after every step (A2.15, A2.18); until the re-opening, made by construction and not registered | `tier2_dynamics.pairs` (engine); `Scene.set_force_pair`, `schedule_force_pair`, `interactions`, `simulation.interactions` (simulation); `THIRD_LAW_SWITCHED_OFF` (preset) |
| Momentum kept by a pair | read after every step against the stretch's start, in the Laws table (A5.16) | `readings.system`, `readings.laws` (simulation) |
| Gravitational and inertial mass | equal; the Eötvös ratio set beside measurements (A2.7, A0.40) | `simulation.datasets.equivalence` (data); `HAMMER_AND_FEATHER` (preset) |

### Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 6, "Newton's First, Second, and Third
  Laws" (its recording, "Newton's Laws", has that title): the first law and inertial frames. F = ma as a vector
  relationship, with the unit $\mathrm{kg}\cdot{}m/\mathrm{s}^2$. The same pull of a stretched spring on a ten times
  larger mass giving a ten times lower acceleration. The gravitational force m g, ten times larger on ten times the
  mass.

  A hand holding a ball still with a force equal to m g. Contact forces as pairs, the recoil of a gun, the jet action of
  a balloon. Lecture 7, "Weight, Perceived Gravity, and Weightlessness" (spelled "Weightlessnes" on the course page; its
  recording, "Weight - Perceived Gravity - Weightlessness Free Fall - Zero Gravity in Orbit (misnomer)").

The lecture gives weight as what a scale reads, and weightlessness in free fall. Lecture 8, "Frictional Forces" (its
recording, "Friction"): the normal force, friction and inclines, shown there and left to Tier 8 here. The spec's range
for Tier 2 runs to Lecture 9, "Review of Lectures 1 through 5". Its recording, "Exam Review", reviews scaling, the
scalar product and circular motion. It holds nothing Tier 2 uses.

  The course pages have a mirror at
  opencw.aprende.org/courses/physics/8-01-physics-i-classical-mechanics-fall-1999/video-lectures/, and the recordings
  sit at archive.org/details/MIT8.01F99. <https://archive.org/details/MIT8.01F99>
- Isaac Newton, *Philosophiæ Naturalis Principia Mathematica* (1687), translated by Andrew Motte as *The Mathematical
  Principles of Natural Philosophy* (1729). Definitions: Definition I, the quantity of matter:

> "known by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums". Definition III, the
  *vis insita* or *vis inertiæ*. Axioms, or Laws of Motion: Laws I, II and III, quoted above, and Corollary I, the
  parallelogram of forces. (Transcribed at en.wikisource.org, *The Mathematical Principles of Natural Philosophy
  (1729)*.) <https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_(1729)>
- Daniel Shiffman, *The Nature of Code* (2024 edition), Chapter 2, "Forces" (natureofcode.com/forces/): Newton's laws,
  "Weight vs. Mass", "Force Accumulation" (the forces summed, and the acceleration cleared before each update),
  "Factoring In Mass". A wind and gravity applied to bodies of different mass, gravity scaled by the mass so that its
  effect cancels. The same build as Tier 2's, in JavaScript. <https://natureofcode.com/forces/>
- Bureau International des Poids et Mesures, *The International System of Units (SI Brochure)*, 9th edition (2019): "The
  kilogram, symbol kg, is the SI unit of mass. It fixes the Planck constant h at $6.626 070 15 \times  10^{-34}$ J s,
  which is equal to $\mathrm{kg} \mathrm{m}^2 \mathrm{s}^{-1}$. The metre and the second are defined in terms of c and
  $\Delta \nu_{\mathrm{Cs}}$" (quoted from bipm.org/en/si-base-units/kilogram).
  <https://www.bipm.org/en/publications/si-brochure>
- NASA Space Science Data Coordinated Archive, *Moon Fact Sheet*
  (nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html): surface gravity $1.62 \mathrm{m}/\mathrm{s}^2$, the field of
  the crate on the Moon. <https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html>
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for
  y'=$f(x,y)$": the forward Euler step, reused unchanged from Tiers 0 and 1.
  <https://ocw.mit.edu/courses/18-03-differential-equations-spring-2010/>
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day: a ball on a downward slope
  speeds up, and on an upward slope slows.

On a level plane, with every hindrance removed, it moves on without end.

*Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638).

The translation is by Henry Crew and Alfonso de Salvio (1914). Third Day: a body rises to the height it fell from. The
opening of the Fourth Day: a body projected along a level plane without friction moves uniformly and perpetually. The
first law's ancestry.
  <https://archive.org/details/cu31924012322701> (Two New Sciences, Crew and de Salvio, 1914)
- Isaac Newton, *Principia* (1687), in Motte's translation, as above: Corollary IV of the Laws of Motion.

The corollary says the common centre of gravity of bodies acting on one another does not change its state of motion.

Book III, Proposition VI, Theorem VI: the pendulums of gold, silver, lead, glass, sand, common salt, wood, water and
wheat. Each sat in a round wooden box on a thread of eleven feet, and the pendulums swung together "for a long time,
with equal vibrations". The sentence "I could manifestly have discovered a difference of matter less than the thousandth
part of the whole, had any such been".
  <https://en.wikisource.org/wiki/The_Mathematical_Principles_of_Natural_Philosophy_(1729)/Proposition_6:_Gravitation_towards_every_Planet>
- Ernst Mach, *Die Mechanik in ihrer Entwickelung historisch-kritisch dargestellt* (1883), translated by T. J. McCormack
  as *The Science of Mechanics*, Chapter II: mass defined as the negative inverse ratio of the accelerations two bodies
  give each other. <https://archive.org/details/scienceofmechani005860mbp>
- Ludwig Lange, "Ueber die wissenschaftliche Fassung des Galilei'schen Beharrungsgesetzes", *Philosophische Studien* 2,
  266–297 (1885): the term *inertial system*. It is a frame in which three bodies left to themselves move in straight
  lines, defined without Newton's absolute space. <https://doi.org/10.1007/978-3-211-49300-7_4>
- Albert Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", *Jahrbuch der
  Radioaktivität und Elektronik* 4, 411–462 (1907), its closing part. It states that a uniform pull and a uniformly
  accelerated frame are equivalent, the principle behind the falling elevator.
  <https://einsteinpapers.press.princeton.edu/vol2-doc/468>
- J. P. Allen, "Summary of Scientific Results", in NASA SP-289, *Apollo 15 Preliminary Science Report* (1972), p. 2-11:
  the 1.32 kg hammer and the 0.03 kg feather released from about 1.6 m. The report says the two objects:

> "were observed to undergo the same acceleration and strike the lunar surface simultaneously". The date from the *Apollo 15 Lunar Surface Journal*, ed. E.

  M. Jones. <https://ntrs.nasa.gov/citations/19720015164>. The Lunar Surface Journal
  <https://www.nasa.gov/history/alsj/a15/a15.clsout3.html>
- P. Touboul et al. (MICROSCOPE Collaboration), "MICROSCOPE Mission: Final Results of the Test of the Equivalence
  Principle", *Physical Review Letters* 129, 121102 (2022), the abstract: η(Ti, Pt) = [−1.5 ± 2.3 (stat) ± 1.5 (syst)]
  $\times  10^{-15}$. <https://doi.org/10.1103/PhysRevLett.129.121102>
- Pierre-Simon Laplace, *Traité de mécanique céleste*, vol. IV (1805), Book X, Chapter VII, translated by Nathaniel
  Bowditch: a gravitating fluid moving at a finite speed would slow the Moon. From the Moon's motion, "the gravitating
  fluid has a velocity which is at least 100,000,000 times that of light".
- S. Carlip, "Aberration and the speed of
  gravity", *Physics Letters A* 267, 81 (2000). It explains why the delayed pull of general relativity points almost at
  the source's present place. <https://archive.org/details/traitdemcaniquec04lapl> (the French original, vol. IV);
  Carlip
  <https://doi.org/10.1016/S0375-9601(00)00101-8>
- B. P. Abbott et al. (LIGO Scientific Collaboration, Virgo Collaboration, Fermi Gamma-ray Burst Monitor and INTEGRAL).
  "Gravitational Waves and Gamma-Rays from a Binary Neutron Star Merger: GW170817 and GRB 170817A", *The Astrophysical
  Journal Letters* 848, L13 (2017).

  The gamma rays arrived (1.74 ± 0.05) s after the merger's waves. They bound the
  speed of gravity to within $-3 \times  10^{-15}$ and $+7 \times  10^{-16}$ of the speed of light.
  <https://doi.org/10.3847/2041-8213/aa920c>
- F. W. Bessel, "Versuche über die Kraft, mit welcher die Erde Körper von verschiedener Beschaffenheit anzieht",
  *Annalen der Physik* 101, 401–417 (1832), from *Astronomische Nachrichten* 10, 97 (1833). It gives the hollow brass
  cylinder, the twelve substances, the residuals of p. 414, the seconds pendulum at Königsberg of 440.8154 Paris lines.
  No difference of a sixty-thousandth part <https://doi.org/10.1002/andp.18321010702>. The text read in the scan at
  <https://archive.org/details/sim_annalen-der-physik_1832_25>.
- H. Kater, "An account of experiments for determining the length of the pendulum vibrating seconds in the latitude of
  London", *Philosophical Transactions of the Royal Society* 108, 33–102 (1818).
  It describes the reversible pendulum
  <https://doi.org/10.1098/rstl.1818.0006>.
- R. v. Eötvös, D. Pekár and E. Fekete, "Beiträge zum Gesetze der Proportionalität von Trägheit und Gravität", *Annalen
  der Physik* 373, 11–66 (1922) <https://doi.org/10.1002/andp.19223730903>.
- E. Fischbach, "The Eötvös paradox: the enduring significance of Eötvös' most famous paper", arXiv 1901.11163 (2019),
  Table 1 and eq. (2.2) <https://arxiv.org/abs/1901.11163>; E. Fischbach and others, "Generalized analysis of the Eötvös
  experiment", arXiv 2001.03752 (2020): the balance's geometry and its four readings <https://arxiv.org/abs/2001.03752>;
  G. Tóth, "Explanation of the EPF experiment in terms of gravity gradients", arXiv 1803.04720
  <https://arxiv.org/abs/1803.04720>.
- P. G. Roll, R. Krotkov and R. H. Dicke, "The equivalence of inertial and passive gravitational mass", *Annals of
  Physics* 26, 442–517 (1964) <https://doi.org/10.1016/0003-4916(64)90259-3>.
- S. Schlamminger, K.-Y. Choi, T. A. Wagner, J.

  H. Gundlach and E. G. Adelberger, "Test of the equivalence principle using a rotating torsion balance", *Physical
  Review Letters* 100, 041101 (2008): η(Be, Ti) $= (0.3 \pm  1.8) \times  10^{-13}$
  <https://doi.org/10.1103/PhysRevLett.100.041101>.
- P. Touboul et al., "MICROSCOPE mission: first results of a space test of the Equivalence Principle", *Physical Review
  Letters* 119, 231101 (2017), Table I: the test masses' properties <https://arxiv.org/abs/1712.01176>. The final
  paper's text read at <https://arxiv.org/abs/2209.15487>.
- L. B. Kreuzer, "Experimental measurement of the equivalence of active and passive gravitational mass", *Physical
  Review* 169, 1007–1012 (1968) <https://doi.org/10.1103/PhysRev.169.1007>.
- D. F. Bartlett and D. Van Buren, "Equivalence of active and passive gravitational mass using the Moon", *Physical
  Review Letters* 57, 21–24 (1986) <https://doi.org/10.1103/PhysRevLett.57.21>.
- C. M. Will, "The confrontation between general relativity and experiment", *Living Reviews in Relativity* 17, 4
  (2014), §3.1 (tests of the weak equivalence principle) and §3.7.3 (the third law for gravitating systems)
  <https://doi.org/10.12942/lrr-2014-4>.
- T. M. Niebauer, G. S. Sasagawa, J.

  E. Faller, R. Hilt and F. Klopping, "A new generation of absolute gravimeters", *Metrologia* 32, 159–180 (1995)
  <https://doi.org/10.1088/0026-1394/32/3/004>.
- G. Petit and B. Luzum (eds.), *IERS Conventions (2010)*, IERS Technical Note 36, Table 1.1: the Earth's G M
  <https://www.iers.org/IERS/EN/Publications/TechnicalNotes/tn36>; H. Moritz, "Geodetic Reference System 1980", *Journal
  of Geodesy* 74, 128 (2000): the mean radius <https://doi.org/10.1007/s001900050278>.
- E. Tiesinga, P. J. Mohr, D. B.

  Newell and B. N. Taylor, "CODATA recommended values of the fundamental physical constants: 2018", *Reviews of Modern
  Physics* 93, 025010 (2021): the charges over masses of the electron and the proton, G
  <https://doi.org/10.1103/RevModPhys.93.025010>.
- JCGM 100:2008, *Evaluation of measurement data: Guide to the expression of uncertainty in measurement*, §5.1.2:
  uncertainties added in quadrature <https://www.bipm.org/en/committees/jc/jcgm/publications>.

### Re-openings

Tier 2 is closed. We log each change made to it since here, in a commit of its own.

1. The third law, registered and checked (2026-10-06, Newton's laws made explicit). The engine kept the third law by
   construction. `set_force_pair` set a force and its negative (A2.15). Tier 4's closed forms, Tier 5's pairs and Tier
   7's impulses each gave both bodies their shares.

   No assumption stated it. The momentum check, the law table's A5.16,
   would catch a broken pair only where the scene promises momentum. A2.18 now states it, with its domain;
   `physics/dynamics/pairs.py` makes a reaction and sums a pair. Each place that makes an interaction cites A2.18 on its
   line.

   And `simulation/interactions.py` lists every pair after every step and fails the step on one whose sum is not zero
   within its ranges. The engine refuses one end of a push set as a pair when set alone. A scene whose named forces are
   all pairs now promises momentum. Departure 5 above, "the third law lives in the scene", is the state before this
   re-opening.
2. The third law switched off (2026-10-06, Newton's laws made explicit). A2.18 made every interaction a pair, with no
   way to see what the pair does. A2.19 adds the switch, `Scene.set_third_law`, chosen before a run and a box in the
   toolbar. A push set as a pair then acts on its first body alone.

   The check on A2.18's line changes with it.
   `simulation.interactions.check` now needs that a push carry no reaction while the law is off. `promises` withdraws
   momentum, energy and angular momentum, with the reason. Presets:
   [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW),
   [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF).
3. A frame that accelerates (2026-10-06, Newton's laws made explicit). A2.10 said the frame is inertial and nothing
   could read the scene from any other. A2.20 keeps the stepping in the scene's frame and adds frames read from it,
   riding a body. Its parts are:

- `physics/dynamics/frames.py`: the place, velocity and acceleration seen, the frame force −m A, and what the counted
  forces leave unexplained;
- `simulation/frames.py`: every body's row, and the check after every step;
- `Scene.set_frame` and `Scene.set_fictitious_forces`;
- the Frame tab. A2.10's statement now names the re-opening. Preset:
   [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR).

4. The third law fails between moving charges, stated (2026-10-06, Tier 11a). A2.18 said the two forces between moving
   charges are unequal and left the case to Tier 11c. Tier 11a computes them. A charge moving at v makes the magnetic
   field $B = (\mu_0/4\pi) q v \times  \hat{r}/r^2$ at a place $\hat{r} r$ away.

   Feynman's example (*Lectures* Vol. II, ch. 26): $q_2 = 1 \mu{}C$ at the origin moving along y at
   $10^6 \mathrm{m}/\mathrm{s}, q_1 = 1 \mu{}C$ at (−1, 0) m moving along x at $10^6 \mathrm{m}/\mathrm{s}$, toward
   $q_2$. The field of $q_1$ at $q_2$ is zero, since $v_1$ points along the line between them. The field of $q_2$ at
   $q_1$ points across the plane. The charge $q_1$ feels
   $k q_1 q_2 \beta_1 \beta_2/d^2 = 8.98755 \times  10^{-3} \mathrm{N} \times  1.1127 \times  10^{-5} = 1.0001 \times  10^{-7} \mathrm{N}$
   along −y.

   One force is zero and the other is not, and neither lies along the line. The scene makes these forces as no
   pair. Where a charge moves in another's magnetic field (`Scene.set_magnetism_between_charges`), it withholds momentum
   and angular momentum. It names A11.13 (`simulation.charges.Charges.withheld`, which cites A2.18). The statement of
   A2.18 now names momentum and angular momentum as withheld.

   Tier 11c finds the missing momentum in the field
   (`tests/test_simulation_charges.py::test_two_moving_charges_feel_magnetic_forces_that_are_no_pair`).
5. The third law, a bend of the universe (2026-10-06, the alternate universes). A2.19's switch was a flag of its own on
   the scene. It was `_third_law`, outside the universe that every other bent rule lives in (A0.43). It is now the bend
   of A2.19 registered in `simulation/bends.py`, a switch whose value in our universe is on.

   `scene.set_third_law(on)`
   keeps its refusal after a run and is otherwise `scene.bend("A2.19", on)`; `scene.third_law` reads
   `scene.rule("A2.19")`. The bend's `changed` remakes or takes away each pair's reaction (`Scene.remake_reactions`).
   Its `withholds` gives the Laws table momentum, energy and angular momentum. Each reason ends "(A2.19 bent)", where
   the scene's named forces are all pairs.

   The Universe panel shows the switch beside the other bends. The Assumptions panel colours A2.19 purple while it is
   off. The flag is gone, so no line still reads the old rule. The step's pair check, the scheduled reaction and the
   laws all read the universe.
6. The frame is inertial. Turning coordinates are a choice of coordinates (2026-10-07, Tier 10). Tier 10 writes systems
   in coordinates that turn with a turntable or with the ground of a turning planet. Its examples are Foucault's
   pendulum and the eastward fall. A2.10 said the frame is inertial and said nothing of such coordinates. So a reader
   could take them for a frame the scene steps in.

   A2.10's statement now says the scene steps in its own inertial frame. Turning coordinates are only a way of naming
   places, whose Coriolis and centrifugal terms come from L (A10.12). The check that can fail is `frames.unexplained`,
   which now cites A2.10 on its line. Take a 3 kg body at rest at (2, 0) m, read in axes turning at 0.5 rad/s. It moves
   on a circle with no force counted, so the first law fails there. Counting $m \Omega^2 x'$ and
   $-2 m \Omega  k \times  v'$ leaves nothing unexplained within the ranges
   (`tests/test_tier2_dynamics.py::test_a_body_at_rest_read_in_turning_coordinates_breaks_the_first_law_until_its_terms_count`).

7. Masses of either sign, a bend of the universe (2026-10-07, the alternate universes). A2.2 refused every mass that is
   not surely positive, on the line of `closed_form.checked_mass`. No scene could ask what a negative mass would do. The
   check now reads the universe.

   `checked_mass(mass, signs)` takes `"positive"`, our universe's rule and the default, or
   `"either"`. The latter takes a mass surely nonzero of either sign. The engine refuses a range that holds zero in
   every universe, since 1/m must exist. `acceleration`, `weight`, Tier 3's `kinetic` and Tier 4's `momentum.of` and
   `total_momentum` take the same argument, and `Particle(signs)` steps with it.

   The scene and its readings pass `scene.rule("A2.2")` on every line that checks a mass of a body with one.
   `simulation/bends.py` registers the bend. The engine refuses our universe's rule while the scene holds a negative
   mass. `bends.negative_mass_reach` refuses a step where a negative mass has a radius or a shape, or meets springs,
   charges, joints, a frame or relativity.

   Those checks keep masses positive. The bend withdraws no law: gravitation's
   forces stay a pair, so momentum, energy and angular momentum are still promised and checked. Preset, in Tier 5's
   lesson since the chase needs gravitation between bodies:
   [A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY), its fall set beside ALPHA-g's antihydrogen.

8. Every check of a mass reads the bend (2026-10-08, the alternate universes). Re-opening 7 made A2.2 bendable where a
   body steps. It left the rest of the engine on our universe's rule. `checked_mass(mass)` defaulted to positive masses,
   and these called it so, whatever the scene had bent:

- Tier 4's collisions;
- Tier 5's gravitation formulas;
- Tier 3's potential energy;
- the frame forces of Tiers 2 and 6;
- Tier 6's shapes and Tier 12's gas. `bends.negative_mass_reach`
   refused a negative mass with a radius or on a spring. `checked_mass(mass, signs, meaning=None)` now takes the signs
   with no default. So every check states the universe on its own line, citing A2.2. Each engine function that takes a
   mass passes a `signs` argument through. The scene passes `scene.rule("A2.2")`.

   Where a formula has no meaning for a negative mass, `meaning` names what it lacks, and the check refuses one in every
   universe. Examples: a circular orbit about a mass that pushes (`gravity.circular_speed`, `gravity.period`), and a gas
   whose Maxwell-Boltzmann spread has no total (`gas.Disc`, `Scene.add_gas`, Einstein's pairs). A rigid body, whose
   contacts divide by an effective mass $1/m + (r \times  n)^2 / I$ that a negative mass may bring to zero
   (`RigidBody`).

   `checked_total` refuses a sum of masses that a formula divides by where it may be zero:
   $m_1 + \lambda  m_2$ in `collisions.elastic` and `collisions.stuck`. The mass of a lump of bodies that met in Tier
   9's `SpringSystem` and `system.stuck`. Tier 5's laws for a World (`uniform_field`, `fixed_masses`,
   `mutual_gravitation`) take the signs as well. The World reads each body's own for its energy;
   `SpringSystem(masses, signs)` carries them to the kinetic energy of bodies that meet
   (`tests/test_simulation_universe.py::test_the_worlds_energy_and_a_lump_of_springs_read_the_bend`).

   A pair of +m and −m that collides has no outcome: the momentum line gives $v_1 - v_2 = u_1 - u_2$, the energy line
   $v_1 - v_2 = -(u_1 - u_2)$. The scene's spring calculator gives no closed form for a negative mass, since
   $\omega_0 = \sqrt{k / m}$ has no real value, and the stepper runs it. `negative_mass_reach` now refuses charges,
   joints, a frame riding a body and relativity alone.

   Tier 6's body turning in three axes (`SpinningBody`,
   `Ellipsoid.moments`, `InertiaTensor.oblate`) merged later. It takes the signs too and refuses a negative mass by
   name, its principal moments $m (b^2 + c^2) / 5$ then negative. The propagation table's widening of an orbit,
   $8\pi  m_1 m_2 v / ((m_1 + m_2)^2 c)$, is withheld beside a negative mass, which keeps no body on a circle
   (`tests/test_simulation_universe.py::test_the_propagation_table_gives_no_orbit_widening_beside_a_negative_mass`). Our
   universe refuses exactly what it refused before: the default signs at each function are `"positive"`.

   Presets:

- [A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY) (Bondi 1957);
- [Forward's negative-matter drive, its masses unequal](preset:FORWARD_DRIVE) (Forward 1990);
- [A negative mass strikes a positive one](preset:NEGATIVE_MASS_COLLISION);
- [A negative mass on a spring runs away](preset:NEGATIVE_MASS_ON_A_SPRING).
9. Aristotle's law checks its medium (2026-10-14, the rigour sweep, `docs/notes/rigor/archive/tier2_4_audit.md` D2).
   `closed_form.aristotle_velocity` divided by R with neither its dimension nor its bounds checked. A plain number 2
   gave a "velocity" in newtons. The engine accepted $10^9 \mathrm{kg}/\mathrm{s}$, above `THICKEST`.

   It now calls
   `checked_resistance` and then refuses our universe's exact zero. Each check cites A2.3 on its line, and names A2.3 in
   the message. The engine refuses a range that reaches zero, whatever its midpoint.
10. The anisotropy checked where it is used (2026-10-14, the rigour sweep, D3). `closed_form.acceleration` trusted its
    caller for $\delta$: $\delta  = -0.9$ gave $10 \mathrm{m}/\mathrm{s}^2$ from 1 N on 1 kg. It now calls
    `checked_anisotropy` after the test for our universe and before any arithmetic with $\delta$, citing A2.21. The
    engine refuses $a \delta$ whose range reaches −0.5.
11. The frame's dimensions (2026-10-14, the rigour sweep, D4). `frames.frame_force` took a velocity as the frame's
    acceleration and returned kg m/s as a force. It now needs A in $m/\mathrm{s}^2$, and `frames.seen` needs its two
    vectors in one dimension. Each raises `DimensionError` with A2.20 named. The question whether a frame keeps masses
    positive (`signs`) waits for the owner (the audit, section 7, item 4).
12. The anisotropic acceleration with each input once (2026-10-15, the rigour sweep, G1, Sprint 9).
    `closed_form.acceleration` computed $a_y$ as $F_y - F_y \delta /(1 + \delta)$, so $F_y$ and $\delta$ each entered
    twice. It now computes $(F_\perp  + (F_y / (1 + \delta))$ ŷ) / m, with $F_\perp$ the components other than y's, and
    each input once. On the test's boxes
    $(F_y 2 \pm  0.1 \mathrm{N}, \delta  0.5 \pm  0.01, m 2 \pm  0.01 \mathrm{kg}) a_y$'s width fell from 0.158 to about
    $0.10 \mathrm{m}/\mathrm{s}^2$.

    That is the exact hull's width. $a_x$ is bit for bit as before.
    `DIRECTIONAL_INERTIA` reads the same figures. Its calculator radius moves in the sixteenth digit (1.2e-15 to 8.9e-16
    m). Checked by
    `tests/test_tier2_dynamics.py::test_the_anisotropic_acceleration_holds_each_input_once_within_one_point_oh_one_of_the_hull`,
    failing on main at the width assertion.
