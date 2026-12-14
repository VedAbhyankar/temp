# Tier 9: the spring, the swing, and a push that takes time

Tier 8's joint holds a block rigidly. From Tier 6 on, every body passes a push from one end to the other within the step
that applies it. A real block bounces on a spring. A real slinky let go at its top keeps its bottom still for about a
quarter of a second. Its bottom waits for the news of the release to arrive. The measured wait is 0.27 ± 0.01 s for the
slinky Cross and Wheatland filmed (R. C.

Cross and M. S. Wheatland, "Modeling a falling slinky", Am. J. Phys. 80, 1051, 2012).

Tier 9 adds:

- the spring as a force between bodies, Hooke's law, the first term of any smooth potential near its minimum;
- damping by a force against the velocity;
- a driving force, resonance, and resonance's counterfeit, self-excitation;
- a chain of masses on springs, which carries a push at a finite speed, the speed of sound of the continuum it
  approaches;
- a string, the first field with a state of its own.

With the chain the engine can say what a rigid body is. It is the limit of an elastic body whose speed of sound grows
without bound, and how far the limit is from the truth.

## Scope

In.

- A spring between two bodies or a body and a fixed point, $F = -k(\ell - \ell_0)$ along the line between them. It may
  have a cubic term where a scene asks.
- A dashpot, $F = -b\,v$ along its line, and drag, $-b\,v$ on a body.
- A driving force $F_0\cos(\Omega t + \varphi)$.
- A chain of masses joined by springs, with its normal modes as its calculator.
- An ideal slinky.
- Contact by a spring, by Hooke's law or Hertz's, $F \propto x^{3/2}$.
- A string on a grid, stepped by leapfrog.
- A body's material, its bar speed of sound and the rigid limit's band.
- The arithmetic-geometric mean and the exact period of a finite swing.

Out, until a later tier.

- The double pendulum's equations, which need both rods' tensions as unknowns (Tier 10's Lagrangian, the trigger below).
- A gas's stiffness and the ratio of its heat capacities (Tier 12).
- A speed of sound bounded by the speed of light from relativity (Tier 13b). Tier 9 enforces the bound as A9.26 and lets
  a scene bend it.

## The lesson

### Units

A stiffness $k$ is a force per metre of stretch, $\mathrm{N/m} = \mathrm{kg/s^2}$. A damping coefficient $b$ is a force
per unit of velocity, $\mathrm{N\,s/m} = \mathrm{kg/s}$. An angular frequency $\omega$ is in rad/s, which is
$1/\mathrm{s}$, and a frequency $f = \omega/(2\pi)$ in Hz.

The combination $\sqrt{k/m}$ has the unit

$$\sqrt{\frac{\mathrm{kg/s^2}}{\mathrm{kg}}} = \frac{1}{\mathrm{s}}:$$

a spring and a mass make a clock, and nothing else in the pair has a time in it.

### Why Hooke's law is everywhere

Take any body at rest in balance, a block on a spring, a bob below its pivot, an atom in a crystal. Its potential energy
$U(x)$ has a minimum at the balance $x_0$, so $U'(x_0) = 0$ and $U''(x_0) \ge 0$. Taylor's theorem with the remainder
gives, for a displacement $\delta = x - x_0$,

$$U(x) = U(x_0) + \frac{1}{2}U''(x_0)\,\delta^2 + R, \qquad |R| \le \frac{\max|U'''|\,|\delta|^3}{6},$$

and the force

$$-U'(x) = -U''(x_0)\,\delta + R', \qquad |R'| \le \frac{1}{2}\max|U'''|\,\delta^2.$$

Near any minimum, every force is Hooke's, with $k = U''(x_0)$, and the error of Hooke's law grows as the square of the
displacement. That is why one law describes springs, pendulums, bridges and molecules: it is what every smooth potential
looks like near its bottom (A9.1, A9.23).

A spring $F = -kx - cx^3$ with $k = 100\ \mathrm{N/m}$ and $c = 10^4\ \mathrm{N/m^3}$ shows the limit fail. The cubic
term is $10^{-4}$ of Hooke's at 1 mm and equals it at 10 cm. Its exact period, by the arithmetic-geometric mean below,
is $3.75\times10^{-5}$ shorter than the harmonic 0.628319 s at 1 mm, and 24.1% shorter at 10 cm.

What breaks without it. With $k$ below zero the balance is a maximum. A body nudged off it leaves as
$\cosh\sqrt{|k|/m}\,t$. In a universe that allows it ([Springs that push away](preset:NEGATIVE_STIFFNESS)) a 1 kg block
on −100 N/m nudged 1 mm. It is 74.2099 mm out at 0.5 s, and its energy stays at $-5\times10^{-5}\,\mathrm{J}$ the whole
way. Matter that holds a shape sits at minima of its energy, so its springs pull back.

A negative mass on a positive spring has the same $k/m$ below zero. In
[A negative mass on a spring runs away](preset:NEGATIVE_MASS_ON_A_SPRING). In a universe that bends A2.2, a −1 kg block
on 100 N/m let go 1 mm out runs away as $1\ \mathrm{mm}\cdot\cosh 10t$. It reaches 74.2 mm by 0.5 s, and its kinetic
energy −0.275 J beside the spring's +0.275 J, the sum kept at $5\times10^{-5}\,\mathrm{J}$. $\omega_0 = \sqrt{k/m}$ has
no real value. So the scene gives it no calculator.

### The spring

A 1 kg block hung from a 100 N/m spring in the Earth's pull rests where the spring's pull meets its weight. Pulled 0.1 m
below that place and let go, it swings about it as $x = -0.1\cos\omega t$ m, with $\omega = \sqrt{k/m} = 10$ rad/s and a
period $2\pi/\omega = 0.62832$ s.

The weight moves the centre of the swing and leaves its period as it was. The reason is that a constant force shifts the
minimum of $\frac{1}{2}kx^2 - mgx$ and leaves its curvature alone. [A block bounces on a spring](preset:SPRING_AND_MASS)
runs it beside its closed form, checked every step (A9.25).

### Damping

A dashpot's force $-b\,v$ takes energy at the rate $b\,v^2$. Newton's second law,

$$m\ddot x = -kx - b\dot x,$$

with $\gamma = b/(2m)$ and $\omega_0 = \sqrt{k/m}$, has the solutions $e^{\lambda t}$ with

$$\lambda = -\gamma \pm \sqrt{\gamma^2 - \omega_0^2}.$$

Three regimes follow.

- Below critical, $\gamma < \omega_0$, the block rings down at $\omega_d = \sqrt{\omega_0^2 - \gamma^2}$ inside the
  envelope $e^{-\gamma t}$.
- At $\gamma = \omega_0$ the two roots meet, and the motion is $\bigl(x_0 + (v_0 + \gamma x_0)\,t\bigr)e^{-\gamma t}$,
  the fastest return with no overshoot.
- Above it, both roots are real and negative, and the block creeps back.

The engine decides the regime on the range of $\gamma - \omega_0$. Where that range holds zero, it uses the series in
$(\gamma^2 - \omega_0^2)\,t^2$ that is valid on both sides (A9.15).

With $m = 1$ kg and $k = 100$ N/m the critical damping is $2\sqrt{km} = 20$ kg/s.
[Damped three ways](preset:DAMPED_THREE_WAYS) runs 4, 20 and 50 kg/s side by side: the first rings down inside
$e^{-2t}$, the second returns with no overshoot, the third creeps. The heat the dashpots make, summed by the trapezoid
over each step, balances the energy the blocks lose (A9.18).

### Driving and resonance

A force $F_0\cos\Omega t$ at the block's own frequency, $\Omega = \omega_0 = 10$ rad/s, does work on every swing, in
step with the velocity. The undamped swing grows without bound,

$$x = \frac{F_0}{2m\omega_0}\,t\sin\omega_0 t,$$

by $F_0/(2m\omega_0) = 0.05$ m each second.

Off resonance, at $\Omega = 8$ rad/s, the drive and the swing drift in and out of step. The swing beats, within
$2F_0/\bigl(m(\omega_0^2 - \Omega^2)\bigr) = 0.0556$ m, once every $2\pi/(\omega_0 - \Omega) = \pi$ s.
[Driven at its own frequency](preset:RESONANCE) runs both. The drives' work and the blocks' energy agree within their
ranges (A9.4, A9.18).

### Resonance's counterfeit

Histories tell two famous bridges as resonance, but they were something else.

On 10 June 2000 the Millennium Bridge in London swayed sideways under its opening crowd. Its south span's first lateral
mode, as measured, is at 0.80 Hz (Dallard et al., 2001, p. 33). Arup's tests found that each walker on a swaying deck
pushes sideways in step with the deck's velocity. That is a damping of −300 N s/m per walker (Dallard et al., p. 27).

With $N$ walkers standing at the mode's antinode the net damping is $c - N c_w$. The sway grows from any small start
once $N$ passes $2\zeta\omega M/c_w$. Dallard's $N_L = 8\pi f M\zeta/k$ (pp. 27–28), for walkers spread evenly over a
sinusoidal mode, is twice that. No outside rhythm drives it: the deck feeds itself through the walkers. Its growth is
exponential, where a drive at resonance grows a swing linearly.

[The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD) runs 120 walkers, below the model's threshold of 161, and
200 above it. The first sway dies to 4.76 mm in 60 s, the second grows to 20.1 mm.

[The Millennium Bridge as measured](preset:MILLENNIUM_BRIDGE_AS_MEASURED) takes Dallard et al.'s south span instead, at
0.80 Hz, 160 t and 0.6 to 0.8% damping: their limiting number is 64 to 86 walkers. The opening day's 1.3 to 1.5 walkers
per $\mathrm{m^2}$ over the span, if spread evenly, was 6.5 to 10 times that.

The Tacoma Narrows bridge twisted itself apart on 7 November 1940, its twist timed by Farquharson at 12 cycles a minute,
0.2 Hz. The vortices a steady wind sheds came at about 1 Hz, five times the mode's frequency, and a drive at $5\omega_0$
moves a mode by

$$\frac{F_0}{k}\times\frac{1}{1 - 25},$$

a twenty-fourth of its static twist. What fed the twist was the wind's push in step with the twisting rate itself, a
damping below zero: flutter (Billah and Scanlan, 1991).

[Tacoma Narrows twists](preset:TACOMA_TWIST) runs the three cases: the vortex-driven deck barely moves, the wind-fed one
grows by $e^{0.0187\,t}$. One damped eight times harder dies. The engine allows a damping below zero only where the
scene names the outside source that feeds it. The Laws table flags the energy as fed from outside (A9.3).

### Why the period does not care, and when it does

A pendulum of length $L$ obeys

$$\ddot\theta = -\frac{g}{L}\sin\theta.$$

Its period depends on $L$ and $g$ alone by dimensions: the only time they make is $\sqrt{L/g}$. For small swings
$\sin\theta \approx \theta$ and

$$T_0 = 2\pi\sqrt{\frac{L}{g}}$$

whatever the arc, Galileo's isochronism. For a finite swing the energy gives the exact period,

$$T = \frac{2T_0}{\pi}\,K\bigl(\sin(\theta_0/2)\bigr),$$

with $K$ the complete elliptic integral of the first kind.

Gauss's arithmetic-geometric mean computes it: start with $a_0 = 1$ and $b_0 = \cos(\theta_0/2)$, and step

$$a_{n+1} = \frac{a_n + b_n}{2}, \qquad b_{n+1} = \sqrt{a_n b_n}.$$

Every $b_n$ is at most the mean $M$ and every $a_n$ at least it. The gap squares each step, so in five or six steps the
bracket $[b_n, a_n]$ is narrower than a double's rounding. Then

$$\frac{T}{T_0} = \frac{1}{M\bigl(1, \cos(\theta_0/2)\bigr)}$$

exactly, with the bracket as its range (A9.23, mathematics/elliptic_period.py).

| $\theta_0$ | $T/T_0$ |
| ---------- | ------- |
| 2°         | 1.00008 |
| 30°        | 1.01741 |
| 80°        | 1.13749 |

Galileo wrote that two pendulums of one length, swung through 80° and through a few degrees, keep the same count
(Discorsi, 1638; Drake, Isis 66, 1975). [Galileo's pendulums at 80 and 2 degrees](preset:GALILEO_AT_EIGHTY_DEGREES) runs
both on stiff cords in the Earth's pull, $g = 9.82022\ \mathrm{m/s^2}$. The wide bob's crossings give a period of 2.2810
± 0.0005 s, holding the exact 2.28070 s. The narrow bob's give 2.0055 ± 0.0005 s, holding the exact 2.00518 s and the
harmonic 2.00502 s alike. The wide pendulum falls a whole swing behind after 7.28 swings.

Every check in Tier 9 that sets a linear frequency beside a finite swing states its amplitude correction, exact by the
mean where it applies (A9.23).

### Waves, from Newton's second law

$N$ equal masses $m$, $a$ apart, joined by springs of stiffness $k$. Newton's second law on mass $j$, for displacements
$u_j$ along the line, is

$$m\ddot u_j = k(u_{j+1} - u_j) - k(u_j - u_{j-1}).$$

Try $u_j = A\cos(qja - \omega t)$: the law gives

$$m\omega^2 = 2k(1 - \cos qa) = 4k\sin^2\frac{qa}{2},$$

so

$$\omega(q) = 2\sqrt{\frac{k}{m}}\,\Bigl|\sin\frac{qa}{2}\Bigr|,$$

the chain's dispersion relation.

For waves long beside the spacing, $qa \ll 1$, $\sin(qa/2) \approx qa/2$ and $\omega = a\sqrt{k/m}\,q$: every long wave
travels at one speed, $v = a\sqrt{k/m}$.

A pulse travels at the group speed $d\omega/dq = a\sqrt{k/m}\cos(qa/2)$, which falls short of $v$ by at most $(qa)^2/8$
of itself, since $1 - \cos x \le x^2/2$.

No wave travels above $\omega_{\max} = 2\sqrt{k/m}$, which is also the bound on Verlet's step: $\omega_{\max}\,dt < 2$
(A9.7).

Fixed walls or free ends pick out standing waves, the normal modes.

- With both ends free, $\omega_n = 2\sqrt{k/m}\,\sin\dfrac{n\pi}{2N}$, with shapes $\cos\dfrac{n\pi(2j - 1)}{2N}$.
- With both fixed, $\omega_n = 2\sqrt{k/m}\,\sin\dfrac{n\pi}{2(N + 1)}$.

The shapes are orthogonal, so a state's share in each mode is its projection. The sum of the modes, each a harmonic
closed form, is the chain's calculator (A9.16).

A thin bar is such a chain with $ka = EA$ and $m/a = \rho A$. So its sound travels at $v = \sqrt{E/\rho}$, the bar
speed. The value is 5200 ± 50 m/s for mild steel (CRC Handbook, V_ext, its printed precision read as a rectangular
bound, $\sigma = 28.9$ m/s).

[A pulse along a chain](preset:CHAIN_WAVE_SPEED) builds chains of 10 and 25 masses over 5 m with $ka = 25$ N and
$\mu = 1$ kg/m. The push crosses at 5.34 and 5.04 m/s, nearer the continuum's 5 m/s the finer the chain.

[How many beads make a bar](preset:A_MILLION_BEADS) asks the same of a steel bar's note: 6 beads ring at 2570.40 Hz, 24
at 2598.14 Hz. Against $c/(2L) = 2600$ Hz, the shortfall at most $(\pi/(2N))^2/6$. A million beads would miss by
$4.11\times10^{-13}$. Stepping them through one ring would take 1,270 years at the engine's speed. The continuum is the
calculator for a chain too fine to step.

### A push takes time

A push on one end of a chain reaches mass $j$ near $ja/v$. A rigid body, as Tiers 6 to 8 build it, passes the push to
every point within the step: its speed of sound is infinite (A6.14, A7.21). Tier 9 simulates both and can say how far
apart they are.

The falling slinky. A slinky hung from its top carries, at a point with a mass fraction $\xi$ of the slinky below it, a
tension $Mg\xi$. Let go, the top falls and the turns collapse onto it, but below the collapse front the tension is still
the weight below. So every turn there is in balance and stays still. For an ideal slinky, of zero rest length, the lump
at the front carries the whole weight's impulse, $Mgt$. The front reaches the bottom at

$$t_c = \sqrt{\frac{M}{3k}}.$$

[The falling slinky](preset:FALLING_SLINKY): 0.25 kg and 1 N/m, the bottom still until 0.2885 ± 0.0005 s against the
continuum's 0.2887 s, while a rigid body's bottom falls 0.409 m in that time.

The time does not depend on $g$. The pull stretches the slinky in proportion to $g$ and drives the front's lump in
proportion to $g$, and the two cancel. With the slinky's lowest period hanging, $T_0 = 4\sqrt{M/k}$, the collapse time
is $T_0/\sqrt{48}$.

[A slinky dropped on the Moon](preset:SLINKY_ON_THE_MOON) takes Cross and Wheatland's plastic slinky, 48.7 g with
$T_0 = 1.77$ s. to the Moon. It hangs a sixth as long as on the Earth. Its bottom waits 0.25525 ± 0.00025 s, holding
$T_0/\sqrt{48} = 0.255477$ s, against the 0.27 ± 0.01 s filmed on the Earth, $1.45\,\sigma$ apart: they agree.

The rigid body as a limit, with its error proven. Take a uniform bar of length $L$, mass $M$, sound speed $c$, and the
crossing time $\tau = L/c$. Its displacement $u(s, t)$ obeys the wave equation

$$u_{tt} = c^2 u_{ss},$$

free at the far end.

Pushed from rest by a steady force $F$ at one end, so that the rigid bar would move as $\frac{1}{2}at^2$, $a = F/M$:
write

$$u = \frac{1}{2}at^2 + \varphi(s) + w(s, t).$$

The quasi-static profile $\varphi$ carries the push, $\varphi'' = a/c^2$ with $\varphi'(0) = -aL/c^2$ and
$\varphi'(L) = 0$, so $\varphi = a(s - L)^2/(2c^2)$ less its mean, and

$$\max|\varphi| = \frac{aL^2}{3c^2}.$$

The rest, $w$, starts at $-\varphi$ and at rest, with free ends. By d'Alembert's formula it is the mean of two copies of
its start running apart, reflected at the ends. So it never leaves the range of $-\varphi$. Then every point stays
within

$$2\max|\varphi| = \frac{2}{3}a\tau^2$$

of the rigid motion, and its velocity within $c\max|\varphi'| = a\tau$. (The two ranges are uneven, $\varphi$ from
$-a\tau^2/6$ to $a\tau^2/3$, and a sharper count gives $\frac{1}{2}a\tau^2$; the engine declares the simpler
$\frac{2}{3}a\tau^2$, which holds both.)

Struck by a blow that gives the bar the velocity $\Delta v$: the blow's velocity pulse crosses the bar and reflects.
Each point's displacement from the rigid motion is the running integral of the pulse less $\Delta v$. It is a sawtooth
within the pulse's area over the bar, $\Delta v\,\tau$. Every point stays within $\Delta v\,\tau$ of the rigid motion
(A9.14).

As $c$ grows without bound both bands vanish as $\tau^2$ and $\tau$: the rigid body is the limit. The error of the limit
is proven for a bar. Set beside a step: the steady push's band $\frac{2}{3}a\tau^2$ is below forward Euler's own
truncation $\frac{1}{2}a\,dt^2$ when $\tau < (\sqrt{3}/2)\,dt$. At $dt = 1$ ms in mild steel, a body shorter than
$0.87\,c\,dt = 4.5$ m is rigid within the integrator's error. A slinky is rigid at no usable step.

[A steel bar pushed at one end](preset:STEEL_ROD_PUSHED) builds a 1 m, 1 kg bar of 20 cells of 5 cm. Each cell's centre
has a 50 g mass joined by springs of $k = EA/a$. The engine pushes one end with 1000 newtons. Its far mass, 2.5 cm short
of the end, moves its first micrometre at 188.5 ± 1.9 µs, as sound reaches it at 187.5 µs. Every mass keeps within 17.68
µm of the rigid bar, inside $\frac{1}{2}a\tau^2 = 18.49$ µm and the proven 24.65 µm.

A body given a material in the
Scene carries $\tau$ and, after each contact, the band $\Delta v\,\tau$ in its record. The engine flags a body with no
material as rigid by assumption (A9.20, A7.21).

What breaks without the bound $c$. In our universe no speed of sound reaches the speed of light (A9.26). The fastest in
the engine's dataset, aluminium's bulk wave at 6420 m/s, is $2.1\times10^{-5}\,c$.

[A rod to the Moon, its sound faster than light](preset:SOUND_FASTER_THAN_LIGHT) bends the bound. A rod of 384,400 km
carrying sound at $10c$, struck at one end, moves its far end at 0.1235 ± 0.0005 s. Light takes 1.28 s and the
sound of steel 20.5 hours. Newton's laws are all kept. A frame moving along the rod faster than $c^2/u = 0.1c$ sees the
far end move before the strike, at

$$t' = \gamma L\left(\frac{1}{u} - \frac{w}{c^2}\right):$$

−0.592 s at $w = 0.5c$. Causes would follow their effects. The rigid bodies of Tiers 6 to 8 are this rod at $u$ without
bound, harmless in Newton's world and forbidden in Einstein's.

### A collision that takes time

Tier 7's impulse acts in no time. A real contact is a stiff spring that pushes for a while and cannot pull (A9.12). Two
elastic spheres press on each other by Hertz's law, $F = \frac{4}{3}E^*\sqrt{R}\,x^{3/2}$, and a Hooke contact by
$F = kx$. With no other force a Hooke contact lasts $\pi\sqrt{m^*/k}$, half a swing of the reduced mass.

In a pull $g$, a body arriving at $v$ is in harmonic motion about the place where the spring holds its weight. The
contact lasts

$$\frac{\pi + 2\operatorname{atan}\bigl(g/(\omega v)\bigr)}{\omega}, \qquad \omega = \sqrt{k/m^*}.$$

[A ball on a soft floor](preset:SOFT_FLOOR): 1 kg dropped 0.5 m onto 1000 N/m stays in contact 0.1056 s, 6.3% longer
than $\pi\sqrt{m/k} = 0.0994$ s. The instant bounce is the limit of a floor whose stiffness has no bound. During the
contact the ball moves at most $|v|\tau$ and other forces change its velocity by at most $|a|\tau$. The error Tier 4's
and Tier 7's instant impulses leave out (A4.5, A7.5).

Two equal balls exchange their velocities exactly, whatever the law of their contact: in one dimension, momentum and
kinetic energy kept leave no other answer. Three do not: the push reaches the far ball as a wave whose tail drags the
middle ball along. [A Newton's cradle on springs](preset:SPRINGY_NEWTONS_CRADLE): three balls part at
$(-0.130,\ 0.150,\ 0.980)\,v$ under Hooke's law and $(-0.071,\ 0.076,\ 0.995)\,v$ under Hertz's, whose stiffening
contact keeps the pulse compact.

Collisions that take time. A rigid collision is one impulse in no time. A real one is a force spread over a contact
time. The rigid answer holds when the contact outlasts sound's crossing of the bodies.

In [Rigid against deformable](preset:RIGID_AGAINST_DEFORMABLE) two 25 mm steel balls meet at 1 m/s through Hertz's
contact. It lasts $t_c = 2.94324\,d_{\max}/u = 76.7$ µs, peaks at 1540 newtons. The balls leave with the rigid
velocities, the struck ball trailing a rigid one by 38.1 µm, within the bound $u\,t_c$.

A short steel bar striking a bar twice its length. The contact, as stiff as the bars, lasts as long as sound takes to
cross the striker and back. The striker's centre of mass leaves at −0.038 m/s where rigid bars give $-1/3$ m/s. Of the
energy, 46% stays in the bars as vibration, Saint-Venant's half for continuous bars.

A cradle of steel. In [A cradle of steel balls](preset:STEEL_CRADLE) five 25 mm steel balls struck at 0.5 m/s . They
have Hertz's contacts and 0.1 mm gaps, and pass the blow as four clean exchanges of 88 µs each. The last ball leaves at
0.499999 m/s, as rigid balls do. Touching, they share it: $(-0.0711,\ -0.0303,\ -0.0145,\ 0.127,\ 0.9888)\,u$, ball 5
carrying 97.77% of the energy, the spread that makes a real cradle's row swing together after a minute.

A stack of balls. In [A tennis ball on a basketball](preset:BALL_STACK) the pair falls 1 m. Apart, so that they meet
after the basketball's bounce, the tennis ball rises 6.04 m above its release, the rigid order's

$$\frac{(3m_1 - m_2)^2}{(m_1 + m_2)^2} = 7.04\ \mathrm{m}$$

above their meeting place less the pull's share during the contacts. Touching, the floor's 9.9 ms contact and the balls'
5.1 ms contact overlap and it gains 1.46 m. With the balls' contact a hundred times stiffer the stack bounces as one
body and the tennis ball gains 5.2 mm. Every contact is elastic: the ratio of contact times alone shares the energy.

A crumple zone. The wall's impulse on a car is fixed by its momentum; its front sets the time. In
[A crumple zone](preset:CRUMPLE_ZONE) a 1500 kg car at 56 km/h meets a wall through an elastic front:

- one of $3.6\times10^7$ N/m crushes 0.100411 m and peaks at 245.7 g;
- one of $10^6$ N/m crushes 0.602464 m over 61 ms and peaks at 40.96 g;

with $a_{\max} = u^2/d_{\max}$. A front that holds a constant force over the same crush would give $u^2/(2d) = 20.5$ g.
The plastic crush of a real front, which keeps the energy, is not in the model: the elastic fronts give it back.

### Drag that grows as the square of the speed

A small sphere crawling through oil feels Stokes's drag, proportional to its speed. A globe falling 220 ft through air,
a bladder or a skydiver does not. Their drag grows as the square of the speed. A dashpot's $-b\,v$ gives the wrong
terminal speed for any $b$ that serves two weights.

Newton found this himself. In Book II of the *Principia* he set the
resistance of a globe in a fluid. It is proportional to the fluid's density, the globe's cross-section and the square of
its speed. He tested it by dropping glass globes and bladders from the dome of St Paul's in 1710 and 1719.

The force. Air that moves past a body pushes on every patch of its surface, with a pressure and a shear. The drag is
their sum over the surface, an integral over a continuum of air. That model holds while the mean free path of air's
molecules, about 68 nm, is small beside the body. For a globe 5 inches across the ratio, the Knudsen number, is
$5\times10^{-7}$.

Dimensional analysis fixes the form. The drag can depend on the air's density $\rho$, its viscosity $\mu$, the speed $v$
and the body's size $L$. The one combination with the units of a force that does not involve $\mu$ is $\rho v^2 L^2$.
Through a single pure number, $\mu$ enters, the Reynolds number

$$\mathrm{Re} = \frac{\rho v L}{\mu}.$$

So

$$F = \frac{1}{2}\rho v^2 A\,C_d(\mathrm{Re}),$$

with $A$ the cross-section and $C_d$ a pure number for each shape. Its direction is against the motion, so as a vector

$$\mathbf{F} = -\frac{1}{2}\rho C_d A\,|\mathbf{v}|\,\mathbf{v} = -\kappa\,|\mathbf{v}|\,\mathbf{v}, \qquad \kappa =
\frac{1}{2}\rho C_d A,$$

a scalar, $-\kappa|\mathbf{v}|$, times the velocity vector (A9.27). Its power is
$\mathbf{F}\cdot\mathbf{v} = -\kappa|\mathbf{v}|^3$, always below zero: the drag turns the motion's energy to heat, and
the Scene books that heat (A9.18).

The regime. For a smooth sphere $C_d$ is a measured function of $\mathrm{Re}$.

- Below $\mathrm{Re} \approx 1$ it is Stokes's $24/\mathrm{Re}$ and the drag is linear.
- Between about $10^3$ and $2\times10^5$, the Newton regime, it stays within 0.39 to 0.48 (Morrison's correlation of
  Schlichting's data), and holding it constant is A9.27's idealization.
- Near $3\times10^5$ the boundary layer turns turbulent, the wake narrows and $C_d$ falls to about 0.1, the drag crisis.

Outside the span the run flags the span with its Reynolds numbers and keeps the constant $C_d$ it was given (A9.28).

The fall. Under a steady pull $W$ (the weight, less the air's lift $\rho V g$ where the scene names it). With mass $m$,
Newton's second law along the fall is

$$m\frac{dv}{dt} = W - \kappa v^2.$$

The right side is zero at the terminal speed $v_t = \sqrt{W/\kappa}$, for a weight $mg$ with no lift
$v_t = \sqrt{2mg/(\rho C_d A)}$. With $a_0 = W/m$ and $s = a_0 t/v_t$, separating the variables,

$$\frac{dv}{v_t^2 - v^2} = \frac{a_0}{v_t^2}\,dt, \qquad \frac{1}{v_t}\operatorname{artanh}\frac{v}{v_t} = \frac{a_0
t}{v_t^2}, \qquad v = v_t\tanh s,$$

and integrating $\tanh$,

$$x = \frac{v_t^2}{a_0}\ln\cosh s.$$

The time to fall $h$ from rest inverts the second:

$$t = \frac{v_t}{a_0}\operatorname{arccosh}\bigl(e^u\bigr), \qquad u = \frac{a_0 h}{v_t^2} = \frac{\kappa h}{m}.$$

For $s \gg 1$, $\ln\cosh s = s - \ln 2 + O(e^{-2s})$, so

$$x = v_t t - \frac{v_t^2}{a_0}\ln 2:$$

the terminal speed's distance less a fixed lead, which is Newton's own rule ("subduct 1,3863 F", with
$F = v_t^2/(2a_0)$).

In the run, Tier 9's world steps the body under velocity Verlet, the drag at the step's end taken at a predicted
velocity. The reading sets its speed beside $v_t\tanh s$ at every moment, over every value the planet's pull took on the
way down. The closed form's ranges pass through the corners of its inputs, since the time grows with $\kappa$ and
$m$ and shrinks with $W$.

Newton's $C_d$. His Prop. 38 gives a globe in a continuous fluid  a resistance. It equals the force that would take away
its motion while it moves 8/3 of its diameter. Its scale is the fluid's density over the globe's:

$$F = \rho\,\frac{\pi d^2}{16}\,v^2,$$

which is $C_d = \frac{1}{2}$. A smooth sphere in the Newton regime has 0.4 to 0.5.

[Newton's globes](preset:NEWTONS_DROPS_FROM_ST_PAULS) sets his reduction of 1710 beside the run. The air globes' lags
behind their quicksilver partners, 4.0 to 4.5 s. They agree with his $C_d = \frac{1}{2}$ in five pairs of six (the third
in tension at $3.0001\,\sigma$, on the line) and ask a $C_d$ of 0.52 to 0.55. A smooth sphere's 0.39 to 0.42 falls 0.7 s
short, and no drag 4 s short.

[Desaguliers's bladders](preset:NEWTONS_BLADDERS_FROM_THE_LANTERN) agree with Newton's theory for four of five, the
fifth the wrinkled one he says slowed. $\sigma$ there comes from Newton's stated timing, and the analysis uses it with
caution. The table's release and the bladders' flutter only lengthen the times, by amounts nobody recorded.
[A skydiver](preset:SKYDIVER_REACHES_TERMINAL_SPEED) nears 55 m/s within 15 s, beside the same jumper in a vacuum at 196
m/s after 20 s.

### The string

A string under tension $T$ with mass per length $\mu$ is the chain's continuum:

$$u_{tt} = c^2 u_{xx}, \qquad c = \sqrt{T/\mu}.$$

On a grid of spacing $\Delta x$ stepped at $\Delta t$, the leapfrog scheme

$$u_j^{n+1} = 2u_j^{n} - u_j^{n-1} + r^2\bigl(u_{j+1}^{n} - 2u_j^{n} + u_{j-1}^{n}\bigr)$$

is stable for the Courant number $r = c\,\Delta t/\Delta x$ at most 1, and at $r = 1$ it is d'Alembert's solution on the
nodes exactly:

$$u_j^{n+1} = u_{j+1}^{n} + u_{j-1}^{n} - u_j^{n-1},$$

two copies of the start running apart one node a step (A9.8, A9.9). The string's displacements are floats with one
rounding radius, which at $r = 1$ grows by at most one rounding a step.

Plucked at $p$, its shape is a sum of harmonics $\sin(n\pi x/L)$, each with the weight $\sin(n\pi p/L)/n^2$.
[A string plucked at a fifth](preset:PLUCKED_AT_A_FIFTH): a 0.65 m string plucked at $L/5$ keeps its 5th, 10th and 15th
harmonics silent. Every node keeps to d'Alembert's solution. The engine reads its slopes every step, and outside
$|\partial u/\partial x| \le 0.1$ the engine flags the linear wave equation (A9.11).

## The simulation

A spring, a dashpot, drag or a drive acts on point bodies with a mass, named, added or taken away at any moment. Each
change begins a new stretch for the laws and the closed forms (A9.17). Tier 9's world steps the bodies they hold
together under the scene's integrator.

A body held alone on one line by springs and dashpots to fixed points carries the damped, driven oscillator's closed
form. The engine checks it every step against its ranges (A9.25). A chain carries its normal modes, read by
Scene.chain_modes. A string steps on the scene's clock, whose step must be its own (A9.8). A wave's arrival is a watch
on a body's displacement (A9.22). The energy account books the springs' stored energy, the heat of dashpots, drag and
meetings, and the drives' work (A9.18).

In the sandbox the Springs page lists every spring's stiffness, rest length, length, stretch, tension, energy and
provenance. It also lists each chain's lowest modes and each string's Courant number and energy. Its controls add a
spring between two bodies and take one away. The plane and solid views draw every spring as a coil, blue while it pulls
and red while it pushes. Contact springs appear dashed, and every string runs through its nodes.

### Every scenario, and the preset that shows it

| Scenario                                                     | Preset                    |
| ------------------------------------------------------------ | ------------------------- |
| A block on a spring beside its closed form                   | SPRING_AND_MASS           |
| Under, critical and over damping                             | DAMPED_THREE_WAYS         |
| Resonance and beats                                          | RESONANCE                 |
| A pulse's speed on chains of two spacings                    | CHAIN_WAVE_SPEED          |
| A chain's lowest note against the bar's                      | A_MILLION_BEADS           |
| The falling slinky                                           | FALLING_SLINKY            |
| The falling slinky on the Moon, against the film             | SLINKY_ON_THE_MOON        |
| A steel bar against the rigid body                           | STEEL_ROD_PUSHED          |
| Contact springs, Hooke's and Hertz's                         | SPRINGY_NEWTONS_CRADLE    |
| A contact that takes time                                    | SOFT_FLOOR                |
| Rigid against deformable: Hertz's balls, Saint-Venant's bars | RIGID_AGAINST_DEFORMABLE  |
| A cradle of steel balls, rigid, with gaps and touching       | STEEL_CRADLE              |
| A tennis ball on a basketball, the contacts' timing          | BALL_STACK                |
| A crumple zone: the front sets the time                      | CRUMPLE_ZONE              |
| A string at $r = 1$                                          | PLUCKED_AT_A_FIFTH        |
| The exact period of a finite swing                           | GALILEO_AT_EIGHTY_DEGREES |
| Self-excitation by walkers                                   | MILLENNIUM_BRIDGE_CROWD   |
| Flutter against vortex resonance                             | TACOMA_TWIST              |
| A stiffness below zero (A9.1 bent)                           | NEGATIVE_STIFFNESS        |
| A speed of sound above $c$ (A9.26 bent)                      | SOUND_FASTER_THAN_LIGHT   |

## Assumptions

Engine:

- A9.27 air drag as the square of the speed, a smooth sphere's $C_d$ held constant between $\mathrm{Re} = 10^3$ and
  $2\times10^5$ (a re-opening, below);
- A9.1 Hooke's law, its stiffness surely positive in our universe and bendable to either sign;
- A9.2 a spring has no mass;
- A9.3 damping is linear, below zero only where the scene names its source;
- A9.4 a drive comes from outside;
- A9.5 exp and log with proven ranges;
- A9.6 a linear oscillator's truncation proven;
- A9.7 a step past the stable limit refused;
- A9.8 the string a field with a state of its own;
- A9.9 the Courant number at most 1;
- A9.10 a string's ends fixed, free or joined;
- A9.11 small slopes;
- A9.12 a contact spring pushes and cannot pull;
- A9.13 masses that meet stick;
- A9.14 the rigid body the limit of an elastic one;
- A9.15 damping's regime decided on ranges;
- A9.16 a chain's normal modes its calculator;
- A9.23 the linear model the small-amplitude limit.

Simulation:

- A9.28 a drag outside its regime flagged, and the run going on;
- A9.17 springs named and changed at any moment;
- A9.18 the springs' energy account;
- A9.19 a string's energy read;
- A9.20 a body's material gives its speed of sound;
- A9.21 a parameter measured with its source, or labelled chosen;
- A9.22 a wave's arrival a watch;
- A9.24 a harmonic closed form only where the law is linear. So that the engine checks no finite swing against a linear
  formula (a cubic spring has none. The engine does not build the planned widening of a harmonic stretch by its
  amplitude correction, since no stretch needs it);
- A9.25 a body on springs on a line keeps to the oscillator's closed form;
- A9.26 a speed of sound below the speed of light, bendable.

Each check cites its source on the line of the check, and tests/test_tier9_assumptions.py and tests/test_tier9_scene.py
find every citation.

## Measured and logged

### Measured data

| Figure                                                  | Value                                                                                              | Source                                                     | Used by                                                    |
| ------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------- |
| Mild steel's bar speed                                  | 5200 ± 50 m/s (bound), $\sigma = 28.9$ m/s                                                         | CRC Handbook, "Speed of sound in various media", V_ext     | STEEL_ROD_PUSHED, A_MILLION_BEADS, SOUND_FASTER_THAN_LIGHT |
| Slinky B's mass, period, collapse time                  | 48.7 g; 1.77 s; 0.27 ± 0.01 s                                                                      | Cross and Wheatland (2012), Tables I and III, section IV C | SLINKY_ON_THE_MOON                                         |
| Millennium Bridge, lateral modes (centre, south, north) | 0.48, 0.80, 1.03 Hz (no uncertainty printed); damping 0.6 to 0.8% measured, 0.5% assumed in design | Dallard et al. (2001), Table 3, p. 33; p. 21               | MILLENNIUM_BRIDGE_CROWD                                    |
| Damping per walker                                      | −300 N s/m                                                                                         | Dallard et al. (2001), p. 27                               | MILLENNIUM_BRIDGE_CROWD                                    |
| Tacoma Narrows, twist                                   | 0.2 Hz, 12 a minute by stopwatch                                                                   | Farquharson (1949), via Olson et al. (2015)                | TACOMA_TWIST                                               |

A figure printed with no uncertainty decides nothing against a model (A0.40): the bridges' frequencies sit beside their
models, and the verdict is "undecided". The comparison that carries weight is the kind of growth. The slinky's collapse
time is the one figure here with a standard uncertainty. The model agrees with it at $1.45\,\sigma$.

### Logged

The integrator's error stays below every quoted figure: symplectic Euler's phase error on SPRING_AND_MASS at $dt = 1$ ms
is

$$\frac{(\omega\,dt)^2}{24} = 4\times10^{-6}$$

of a swing, and the proven line bound (A9.6) widens each closed form's body by it. In NEGATIVE_STIFFNESS the run falls
short of $\cosh 10t$ by at most $1.5\times10^{-8}$ m at 0.5 s.

## Deliberately left out

- The double pendulum's equations, joint by joint (Tier 10).
- A ring's normal modes, which a bell would need: a closed loop of beads has modes the chain module does not yet carry.
- A phase-plane view and a space-time view of a chain in the sandbox.
- Air's sound speed from its stiffness, which needs $\gamma = c_p/c_v$ (Tier 12).
- An escapement for Huygens's clocks.

## Departures from the spec

A6.14, "a rigid body passes a push across itself at once". The overview planned it for Tier 13b. The engine registers it
at Tier 6 and bounds it here. Tier 9's chain is the first class in the engine that carries a push at a finite speed
(CLAUDE.md, rule 8).

The overview also gives the bound $c$ on a speed of sound to 13b. The engine enforces it here as
A9.26 on chains, since the chain is where a speed of sound first exists in code. Tier 13b supplies the reason.

## The trigger to leave

tests/test_tier9_double_pendulum.py builds two 1 kg disc bobs on Tier 8's distance joints of 1 m. It puts them in the
Earth's pull, released in the slow normal mode, $\theta_1 = 2°$ and $\theta_2 = \sqrt{2}\times2°$. It asks for:

- the energy kept within $10^{-9}$ of the 0.023928 J above rest over 20 s;
- each joint's length within $10^{-9}$ m;
- the first bob's angular frequency within $2\times10^{-4}$ of the slow mode's $\sqrt{(2 - \sqrt{2})\,g/L} = 2.39845$
  rad/s. The exact solution at 2° swings at 2.39820 rad/s, $1.04\times10^{-4}$ below it, inside that tolerance (A9.23).

Tier 8's joints hold each length by correcting the velocities and moving the bodies back by projection. Each correction
moves the energy: the joints leak, and the test is a strict expected failure. Writing the double pendulum's equations by
hand needs both rods' tensions as unknowns. A third link triples the work. Tier 10 gives the equations of any such
system from one function, $L = T - U$, and passes the same scene.

## Concepts and code

| Concept                                                               | Code                                                |
| --------------------------------------------------------------------- | --------------------------------------------------- |
| A spring, a dashpot, drag, a contact spring                           | physics/oscillation/spring.py                  |
| The oscillator's closed forms, the slinky's collapse, the cubic clock | physics/oscillation/closed_form.py             |
| The arithmetic-geometric mean and the exact period                    | mathematics/elliptic_period.py                |
| exp and log with ranges                                               | mathematics/functions.py               |
| Bodies stepped together on springs                                    | physics/oscillation/system.py, stepping.py     |
| The proven bound for a linear oscillator                              | physics/oscillation/linear.py                  |
| A chain's modes, dispersion and impedance                             | physics/oscillation/chain.py                   |
| The string                                                            | physics/oscillation/string.py                  |
| The rigid limit's bounds                                              | physics/oscillation/rigid_limit.py             |
| Springs in the Scene, chains, slinkies, strings, the bends            | simulation/oscillation.py, simulation/oscillator.py |
| A body's material                                                     | simulation/rigidity.py                              |
| The Springs page and the coils drawn                                  | viz/springs_panel.py, viz/spring_overlay.py         |

### Two bridges

A span's sideways swing is a mode with a frequency and a damping. A force in step with the motion adds to the damping or
takes from it. On London's Millennium Bridge a walker's step feeds the sway like a damping of −300 N s/m. So the crowd's
total pushes against the span's own loss.

[The Millennium Bridge sways](preset:MILLENNIUM_BRIDGE_CROWD) sets a 0.77 Hz mode (the south span's measured 0.80 Hz,
Dallard et al., p. 33) beside 120 walkers. Its sum leaves the net damping positive, and the sway dies. With 200 walkers,
whose sum makes it negative, the sway grows. The threshold, for walkers all at the antinode, lies near 161 (Dallard's
$N_L$ for walkers spread over the mode would be 322.5). It rests on a modal mass of 500 t and a damping ratio of 1%
chosen here. Measurement put the bridge's at 0.6 to 0.8% (assumed 0.5% in design; Dallard et al., p. 21).

A critical crowd of about 165 walkers, which the dataset once held, is in none of Dallard's, Strogatz's or Belykh's
papers as read. No paper traces it (docs/project/sources/TO_READ.md) and the engine sets it against nothing.

The Tacoma Narrows bridge's twist has a mode of 0.2 Hz. [Tacoma Narrows twists](preset:TACOMA_TWIST) drives it at the 1
Hz of the vortices the wind shed. The vortices move it by 1/24 of its static twist. Then the wind feeds it by a wind
moment in step with the twist's rate, its angular velocity, a damping below zero.

The moment does positive work each
cycle. So the twist grows by a fixed factor each period without a drive at its frequency. With damping added the twist
dies.

## Presets: the weighted slinky and the chains

[A slinky with a weight at its end](preset:HANGING_SLINKY_WITH_WEIGHT) lets go of a 0.215 kg slinky of 20 coils with a
0.1 kg weight at its end. Its run prints the weight's start of fall in the window 0.33725 ± 0.00026 s and its arrival at
y = 0.409521 m in the window 0.56325 ± 0.00026 s. A rigid body of the same mass reaches the same height in the window
0.45125 ± 0.00026 s, validated.

This note leaves the slinky's own events unvalidated, because a body on springs has no
closed-form moment. [A chain becomes a string](preset:CHAIN_BECOMES_STRING) starts chains of 4, 8, 16 and 32 masses on
springs in their lowest three normal modes. Its run prints the start positions of the four-mass chain. The run gives its
frequencies once it has stopped.

## Presets: a linear drag that holds a weight at a steady speed

[Joule's paddle-wheel, 1849](preset:JOULES_PADDLE) holds weights that fall 63 inches at 2.42 inches a second by a linear
drag, $b = m g / v$ (A9.3). Its heat bath warms by the work the drag takes. The preset belongs to the lesson of work and
heat (Tier 3's notes link it too). Its program writes the drag as the body's `drag` line, a row of this tier, so the
program states `tier 9`.

## Literature

- MIT 8.01 Fall 1999 (W. Lewin), Lecture 10: Hooke's law, springs, pendulums, simple harmonic motion.
- MIT 8.03 Fall 2004 (W. Lewin), Lectures 1 to 7: damped and driven oscillations, resonance, coupled oscillators, normal
  modes, waves on a chain and on a string.
- A. P. French, Vibrations and Waves (Norton, 1971), chapters 3 to 6.
- R. Hooke, "Lectures de Potentia Restitutiva, or of Spring" (London, 1678).
- G. Galileo, Discorsi e dimostrazioni matematiche intorno a due nuove scienze (Leiden, 1638), First Day; S. Drake, "New
  light on a Galilean claim about pendulums", Isis 66, 92 (1975).
- L. Brillouin, Wave Propagation in Periodic Structures (McGraw-Hill, 1946), chapter 1.
- R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", Am.

  J. Phys. 80, 1051 (2012); M. G. Calkin, "Motion of a falling spring", Am. J.

  Phys. 61, 261 (1993).
- P. Dallard et al., "The London Millennium Footbridge", The Structural Engineer 79(22) (2001); S. H. Strogatz et al.,
  "Crowd synchrony on the Millennium Bridge", Nature 438, 43 (2005); I. Belykh et al., Nature Communications 12, 7223
  (2021).
- K. Y. Billah and R. H. Scanlan, "Resonance, Tacoma Narrows bridge failure, and undergraduate physics textbooks", Am.

  J. Phys. 59, 118 (1991); D. W. Olson, S. F.

  Wolf and J. M. Hook, Physics Today 68(11), 64 (2015).
- H. Hertz, "Über die Berührung fester elastischer Körper", J. reine angew. Math. 92, 156 (1882).
- I. Newton, Principia, Book II, Props. 35 to 40 and the Scholium to Prop. 40, Exper. 13 and 14 (3rd ed. 1726; tr. A.
  Motte, 1729): the resistance of globes, and the drops from St Paul's.
- MIT 8.01 Fall 1999 (W. Lewin), Lecture 12: resistive forces, air drag as the square of the speed, terminal speed.
- F. A. Morrison, "Data Correlation for Drag Coefficient for Sphere" (Michigan Technological University, 2013); H.
  Schlichting, Boundary-Layer Theory (McGraw-Hill, 1955), the sphere's $C_d$ against $\mathrm{Re}$.
- R. C. Tolman, The Theory of the Relativity of Motion (1917), pp. 54 to 55: a signal faster than light and the order of
  cause and effect.

## Re-openings

- Tier 0: a stated maximum uncertainty becomes a standard uncertainty, $a/\sqrt{3}$ (the handbook's sound speeds), and a
  figure printed with none is undecided.
- Tier 1: angles reduced by whole turns before their series (an oscillator's phase passes 8 rad within a second).
- Tier 6: A6.14, a rigid body passes a push across itself at once, stated and cited where a rigid body moves.
- Tier 7: A7.21, the rigid limit's band in a contact's record for a body with a material.
- Tier 9 itself (2026-10-09): A9.27, air drag that grows as the square of the speed, beside A9.3's linear drag. A
  falling globe in air moves at $\mathrm{Re}$ of $10^4$ to $10^5$, where no constant $b$ gives the terminal speeds of
  two weights. `air_drag.AirDrag` holds the law; `SpringSystem.forces` adds $-\kappa|\mathbf{v}|\mathbf{v}$, a scalar
  times the velocity, on the line that cites A9.27. The Scene's `set_air_drag`, `air_drag_reading` and `air_drag_flags`
  and the Springs page's air drag row are its controls (A9.28). A9.3 is unchanged: linear drag stays linear where a
  scene sets it.
- Tier 9 (2026-10-13, the rigour sweep S5 of `docs/notes/rigor/archive/elementary_functions_audit.md`, D5): A9.5, exp
  proves its spread without libm. `functions.exp` bounded the spread of $e^r$ over the range $\rho$ of $r$ with
  `math.expm1`, whose accuracy IEEE 754 leaves to the platform. Now $e^{m \pm \rho}$ lies within $e^m(e^\rho - 1)$ of
  $e^m$, $e^m$ is at most the upper end of the partial sum plus its tail. The mean value theorem gives
  $e^\rho - 1 = \rho\,e^\xi \le \rho U$ for some $\xi$ in $[0, \rho]$.

With $U \ge e^\rho$ from the module's own exp at
  the exact point $\rho$ (radius zero, so the recursion ends there). The roundings fall within the margin of $2^{-50}$
  in `widened_by`. `tests/test_tier9_functions.py::test_exp_spread_uses_no_libm` refuses `math.expm1` and holds
  $e^{0.1}$ and $e^{0.5}$ to 60 decimal places of precision.
- Tier 9 (2026-10-19, slice 26, the passage from discrete to continuous, `docs/project/plans/discrete_to_continuous.md`,
  section 3, item 2): A9.32, a chain of N masses as a string at long wavelengths. The chain's frequency 2 sqrt(K/m)
  sin(k a/2) falls short of the string's c k by (k a)^2/24 - (k a)^4/1920 + (k a)^6/322560 - .... Beside it stands the
  first omitted term (k a)^4/1920. The expansion refused at k a at or past pi, the zone edge (Brillouin, 1946, chapter
  1; MIT 8.03 Fall 2004, Lectures 1 to 7). Velocity Verlet raises the chain's frequency by w (w dt)^2/24, which lowers
  the gap by that much: carried beside it. `chain.string_error` enforces the expansion. The failing test
  (`tests/test_tier9_continuum_chain.py`): the test did not compute a chain's gap to the string beside its run.

  So the passage had no criterion and no error. Added: A9.32, `chain.string_error`, the preset `CHAIN_BECOMES_STRING`, a
  saved run (0.27 s, 576 steps, `simulation/presets/saved/CHAIN_BECOMES_STRING.json`) so the sandbox does not wait. The
  engine reads its frequencies from the saved frames with the recurrence u(m+1) + u(m-1) = 2 cos(W D) u(m). It is exact
  for a pure mode at a uniform frame spacing D = 20 steps, with the bound sum_m |dW/du_m| r_m from each frame's own
  radius. The engine counts no period by hand.

Read this way the run resolves the leading term to 0.03 to 7 per cent of
  itself at every $N$. The bound grows with N against the leading term. Its cause is that the amplitude, a hundredth of
  a cell, falls as 1/N, and the leading term as 1/N².

  The first omitted term at N = 4 and for n = 2 and 3 at N = 8. An earlier reading from the watch's crossings, on a
  half-step window (0.24 ms), resolved only N = 4 and 8 and the engine replaced it. Excluded: a finer step, which the
  frame reading does not need.

- Tier 9 (2026-12-14, the collision of two lattice blocks, `worlds/collision/`, with the owner's yes of 2026-12-12):
  springs, dashpots and contact springs read the scene's distance (A1.3). A scene bent to the taxicab metric measured
  its fields and its collisions by $|dx| + |dy|$, and its bonds by Euclid's length (`.magnitude()` in
  `physics/oscillation/system.py`). A lattice whose rest lengths were taxicab lengths then started stressed. Now
  `spring.measured(s, metric)` gives the length $L(s)$ by the metric and its gradient $\nabla L$, along which a bond
  pulls: $s/|s|$ in Euclid's metric, the signs of $s_i$ in the taxicab one, the sign along the largest axis in
  Chebyshev's. A spring pulls with $T(L)\,\nabla L$. A zero-rest-length spring pulls with $k L\,\nabla L$ and stores
  $\tfrac12 k L^2$ in a bent metric; in Euclid's it keeps $k\,s$ and $\tfrac12 k\,s\cdot s$. A dashpot resists the rate
  $\dot L = (v_2 - v_1)\cdot\nabla L$ with $b\,\dot L\,\nabla L$, and the heat ledger reads the same force (A9.18). A
  contact pushes along $-\nabla L$. Where a component's range holds zero, the kink of $|s_i|$, the slope is 0, the
  centre of the slopes $[-1, 1]$: a bond along an axis pulls along that axis alone. Excluded: a curved metric; the
  metric's effect on Tier 5's World, which A1.3 already reaches.

  Tested by `tests/test_tier9_universes.py::test_springs_dashpots_and_contacts_read_the_bent_distance_of_a_taxicab_world`:
  ends 0.3 m and 0.4 m apart, a spring of rest length 0.5 m stretched 0.2 m and pulling 20 N along each axis; a
  zero-rest-length spring of 100 N/m pulling 70 N along each axis and storing 24.5 J.
- Tier 9 (2026-12-14, the same worlds): A9.33, friction at a contact. A contact spring (A9.12) pushed along the line
  between its ends and gave no grip across it, so two lattice blocks met off-centre slid on each other without
  friction. Now a contact may carry Coulomb's coefficient $\mu$ and a creep speed $v_c$, given together:
  $\mathbf F = \mu N\,\mathbf w / \sqrt{|\mathbf w|^2 + v_c^2}$, $\mathbf w$ the part of the ends' relative velocity
  across the normal and $N$ the push. $|\mathbf F| \le \mu N$ always. Above $v_c$ it is Coulomb's kinetic friction;
  below it a viscous grip $\mu N / v_c$, so a resting contact creeps at about $v_c F_s / (\mu N)$ where Coulomb's would
  stick. That creep is the model error, named in A9.33. The two forces of a pair are equal and opposite: momentum is
  kept. They act across the line between the ends, so the angular momentum is not kept, and the readings withhold that law (A9.18). The
  sliding's power joins the heat (A9.18). `ContactSpring.rub` holds the law; `SpringSystem.forces` adds it on the line
  that cites A9.33; the language's `contact_spring` takes `friction` and `creep`. Excluded: a static coefficient apart
  from the kinetic one (Tier 8's A8.3 holds both for a block on a surface), and rolling resistance.

  Tested by `tests/test_tier9_contacts.py::test_friction_at_a_contact_is_at_most_mu_n_against_the_sliding_and_creeps_below_v_c`:
  pressed with 100 N at $\mu = 0.5$, $v_c = 1$ mm/s, the ends sliding across at 1 m/s rub with 49.99998 N, and at
  0.1 mm/s with 4.975 N.

  Source for the regularised law: Oden and Martins, *Models and computational methods for dynamic friction
  phenomena*, Comput. Methods Appl. Mech. Engrg. 52 (1985) 527-634, section 4 (Coulomb's law regularised).
- Tier 9 (2026-12-14, the same worlds): A9.12's nominal push. Where a contact's distance range holds the moment of
  touching, the push's range runs from zero to the law at the largest compression; its nominal value was that
  range's midpoint. In the lattice collision the ranges of the places grew to centimetres by 0.5 s, and the midpoint
  pushed apart particles whose nominal places were out of reach: the nominal kinetic and stored energy rose from
  3.258 J to 3.62 J by 0.7 s, and the step was refused at 0.7974 s. The nominal push is now the law at the nominal
  compression, zero where the nominal ends are apart; the range is unchanged. The taxicab slope at a kink takes the
  nominal side in the same way (`spring._sign`).
- Tier 9 (2026-12-15, the same worlds): A9.34, the Stormer-Verlet split. The lattice collision's ledger (kinetic +
  stored + heat) grew from 3.258 J to 4.26 J by 0.7 s, and to 6.13 J by 0.8 s in the taxicab twin. The cause was
  measured, on a float copy of the forces that gives the engine's own numbers (3.33 J at 0.4 s, 4.26 J at 0.7 s):

  | Study (contacts 3000 N/m, as merged) | Euclid's world, drift by 0.8 s | Taxicab twin, drift by 0.8 s |
  |---|---|---|
  | explicit Euler (the scene's default), dt = 0.2 / 0.1 / 0.05 ms | +1.25 / +0.39 / +0.16 J | +2.87 / +0.78 / +0.30 J |
  | velocity Verlet, the same three steps | below 1e-4 J at each | -1.3e-3 / +3.5e-4 / +1.2e-3 J |
  | the split, kinks cut, the same three steps | below 1e-4 J at each | -1.5e-4 / -4.7e-5 / -1.4e-5 J |

  | Study (contacts 20000 N/m, the worlds now) | Euclid's world, drift by 0.8 s | Taxicab twin, drift by 0.8 s |
  |---|---|---|
  | explicit Euler, dt = 0.2 / 0.1 / 0.05 ms | +2.10 / +0.64 / +0.27 J | +4.94 / +1.23 / +0.48 J |
  | velocity Verlet | -3.2e-4 / -2.7e-5 / +1.4e-5 J | +1.8e-3 / +1.1e-3 / +2.1e-4 J |
  | the split, kinks not cut | -1.6e-4 / -7.9e-5 / +1.3e-5 J | -5.2e-3 / -7.2e-4 / -1.3e-3 J |
  | the split, kinks cut | (no kinks) | +7.1e-4 / +4.6e-5 / -8.1e-6 J |

  Each term's work against its energy, explicit Euler at 0.2 ms, Euclid's world to 0.8 s, contacts 3000 N/m: Euler's
  kinetic term $\tfrac12 m |\mathbf a|^2 h^2$ summed is +0.63 J; the bonds' work $\mathbf F(\mathbf x_n)\cdot\Delta\mathbf x$
  against their energy's change, +0.57 J; the contacts', +0.05 J; the heat's trapezoid against the dissipative forces'
  work, +0.0004 J (at 20000 N/m: +1.06, +0.76, +0.28 and +0.0004 J). The friction's grip $\kappa \mu N / v_c\,\Delta t$
  reached 0.26 (0.91 at 20000 N/m), below explicit Euler's limit 2 for a damper; the contact push's $\omega \Delta t$ is
  0.06 (0.15). The cause: forward Euler on the bonds' and contacts' oscillations, whose energy it multiplies by
  $1 + \omega^2 h^2$ each step. In the taxicab twin before any touch (0.35 s), the drift is
  +0.095 J, all of it the bonds' under Euler. Velocity Verlet removes Euler's growth but leaves an error near 1e-3 J
  that does not fall with the step: $|dx| + |dy|$ has a kink where a component is zero, the force jumps there, and a
  step across the kink loses a symplectic step's energy bound (its error is first order in the step at each crossing).
  The exact flow of a potential with kinks keeps the energy: the potential does not depend on time. The twin's growth
  was the integrator's.

  The fix, the integrator `stormer verlet` (`stepping.SPLIT`): the forces of places alone (springs, contacts' pushes,
  drives, outside forces) kick, drift, kick; dashpots, the contacts' friction and drag act for half a step before and
  after, each pair's as the exact flow of its own law with the places held, in one order and then the reverse
  (Strang's splitting). A dashpot's rate along its line decays as $e^{-b\,g\cdot g\,\kappa\,\tau}$,
  $\kappa = 1/m_1 + 1/m_2$; the heat is $(r^2 - r'^2)/(2\,g\cdot g\,\kappa)$, at least zero. A contact's sliding
  decays as $e^{-\kappa c \tau}$, $c = \mu N/\sqrt{|\mathbf w|^2 + v_c^2}$ at the sliding half the flow on; the heat is
  $|\mathbf w|^2 (1 - f^2)/(2\kappa)$. Each factor lies in $(0, 1]$, so the flow lowers the kinetic energy and the
  sliding keeps its direction; a negative heat stops the step (A9.34). In a metric with kinks the step is cut where its
  drift $\mathbf s + \dot{\mathbf s} t + \ddot{\mathbf s} t^2/2$ crosses a kink of a link's length (a root of a quadratic),
  and each piece takes the branch of its middle (`measured(..., side)`): one smooth law a piece. With the cut the
  twin's error falls about fourfold when dt halves (above), second order.

  The worlds now step by `integrator stormer_verlet` and run to 0.9 s; their contacts are 20000 N/m (3000 N/m let
  two particles come 42 mm apart against a reach of 60 mm; now 54 mm). Excluded: meetings (A9.13) under the split,
  which is refused; a proven bound for the split's error (linear.py's bound writes the three older schemes; the split
  carries its shadow run's estimate, A9.6).

  Tested by `tests/test_tier9_contacts.py::test_the_split_closes_the_energy_ledger_of_a_bonded_pair_rubbing_on_a_third`
  and `::test_cutting_the_step_at_taxicab_kinks_makes_the_energy_error_fall_as_dt_squared`.

  Sources: Hairer, Lubich and Wanner, *Geometric Numerical Integration*, 2nd ed. (Springer, 2006), II.5 (splitting
  and composition) and VIII.4 (non-smooth problems need their switching points located); Strang, *On the construction
  and comparison of difference schemes*, SIAM J. Numer. Anal. 5 (1968) 506-517.

The velocity-dependent forces and the springs' energy account. The plan set them as re-openings of Tiers 5 and 3. They
live in Tier 9's own world (physics/oscillation/stepping.py) and the Scene's ledger (A9.18). Tier 5's World and Tier 3's
account stay unchanged. A body a spring holds leaves Tier 5's World (A9.17).
