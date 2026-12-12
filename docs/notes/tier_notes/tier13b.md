# Tier 13b: special relativity

## The question

A field of 1 MV/m between two plates a metre apart pushes an electron from rest. Newton's
mechanics gives it the acceleration $e E/m = 1.75882 \times 10^{17}$ m/s², and the electron reaches the
speed of light after 1.70451 ns, 0.255499 m into the field. It leaves the far plate at
1.97836 c. Nothing in Tiers 0 to 12 stops it, and nothing warns: [Galileo's universe](preset:GALILEOS_UNIVERSE)
runs that scene, and its velocity watch at c fires, validated.

In 1962 William Bertozzi timed electrons of 0.5 to 15 MeV over a flight path of 8.4 m at MIT.
Every one was slower than light. From 0.5 to 15 MeV the energy grew thirty times and the speed
16%. Newton's ½ m v² predicts $(v/c)^2 = 1.957$ at 0.5 MeV; Bertozzi measured 0.752.

Seventy-five years earlier Michelson and Morley had looked for the Earth's motion through the
ether, the medium light was thought to move in. Their interferometer, turned through a right
angle, should have moved its fringes by 0.4 of a fringe. They saw "certainly less than the
twentieth part of this". Two measurements, one law missing: what keeps a pushed body below
light's speed, and what keeps light's speed the same for a moving apparatus?

## Two postulates

Einstein (1905) kept Galileo's principle of relativity: the laws of physics are the same in
every frame that moves steadily, the frame of a ship on calm water as much as the quay's. He
counted one more law among them: light in vacuum moves at $c = 299$ 792 458 m/s in every such
frame, whatever its source's motion (A13.1). Alväger and colleagues timed $\gamma$-rays sent by pions
moving at 0.99975 c in 1964 and found them at $(2.9977 \pm 0.0004) \times 10^8$ m/s, the speed of light
from a source at rest.

The two postulates together forbid Galileo's rule for adding velocities. A ball thrown at
0.5 c from a train moving at 0.5 c would move at c by that rule, and light sent from the train
would move at 1.5 c, against the second postulate. Something in the transformation from the
train's frame to the ground's must change.

## Time runs slow on a moving clock

A light clock is two mirrors a distance L apart, a pulse of light between them. It ticks each time the pulse returns,
every 2L/c. Set it moving at v across the mirrors' line. In the ground's frame the pulse runs along a diagonal: in a
half tick of length $\Delta t/2$ it covers $c \Delta t/2$ along the diagonal while the clock moves $v \Delta t/2$, so


$$
(c \Delta t/2)^2 = L^2 + (v \Delta t/2)^2, \Delta t = (2L/c)/\sqrt{1 - v^2/c^2} = \gamma (2L/c).
$$


The moving clock's tick lasts $\gamma = 1/\sqrt{1 - \beta^2}$ times longer, $\beta = v/c$. Every clock moving with it
runs at the same rate, or the clocks' disagreement would tell the frame's speed, against the
first postulate. A body's own clock, its proper time $\tau$, advances by $d\tau = \mathrm{dt}/\gamma$ (A13.10).

The mirrors stay L apart in the ground's frame. A boost along v changes the part of a displacement along v and leaves
the part across it as it was (the Lorentz transformation below). So a clock whose mirrors lie across its motion keeps
its length. The engine's `LightClock` takes mirrors at any angle to the motion (A13.28).
[Two light clocks, one moving](preset:LIGHT_CLOCK) runs a 1 m clock at rest beside one at 0.6 c: 6.67128 ns a tick
against 8.33910 ns. In 55 ns the first ticks 8 times and the second 6.

The moving clock's sixth tick, at 50.0346 ns, is the event at which its own mirror's clock has aged six ticks of the
resting clock, 40.0277 ns. The ticks are 6.6712819 ns and 8.3391024 ns with ranges of $4 \times 10^{-25}$ s and
$1 \times 10^{-23}$ s. The moving flash's speed is $2.9979246 \times 10^8$ m/s within $6 \times 10^{-7}$ m/s, c
(`python tools/run_preset.py LIGHT_CLOCK`).

`scene.add_light_clock(name, at, across, velocity)` makes the two mirrors bodies of the scene, and
`scene.light_clock(name)` builds the clock from their starts and the scene's speed of light each time it is read. Drag a
mirror, or choose another c (A13.25), and the clock follows. Give the two mirrors different velocities, or push one. The
clock is refused, its row in `readings.relativity` naming A13.28, since two mirrors that part are no clock.

A clock whose mirrors lie along its motion keeps time at the same rate. In the ground's frame its length is
$L_0/\gamma$, by the contraction derived below. The pulse runs out at c against mirrors receding at v and back toward
mirrors approaching, so a tick lasts


$$
(L_0/\gamma)/(c - v) + (L_0/\gamma)/(c + v) = (L_0/\gamma) 2c/(c^2 - v^2) = \gamma (2L_0/c),
$$


the same $\gamma$. The engine's `LightClock` takes the mirrors' displacement as given in the scene's frame, at any angle
to the motion, and reads their rest length $L_0$ from it. An arm along the motion built at its rest length in the
scene's frame is the rigid arm of the ether theory, and lags (see Michelson and Morley below, A13.28).

[Muons at γ = 29.33 live 29 times longer](preset:MUONS_AT_GAMMA_29): a muon's clock reaches its
mean life at rest, $2.1969803 \mu s$ (MuLan, 2013), when the lab's reads $64.4374 \mu s$. Bailey and
colleagues measured $64.419 \pm 0.058 \mu s$ for positive muons in the CERN storage ring in 1977,
$0.3\sigma$ away. Newton's single clock predicts $2.197 \mu s$, over a thousand standard uncertainties off.

## Length contracts along the motion

[Muons from Mount Washington reach the sea](preset:MOUNT_WASHINGTON_MUONS) reads one event in two frames. Frisch and
Smith counted 563 muons an hour at 0.9952 c on Mount Washington, 1907 m up. The ground's clocks give the fall
$6.39176 \mu s$. The muon's clock, at $\gamma = 10.2185$, gives $0.62551 \mu s$, and $e^{(-0.62551/2.19698)} = 0.752$ of
the muons survive: 423.5 an hour, where one clock for all would leave 30.7. In the muon's frame the muon is at rest and
the mountain moves up at 0.9952 c.

The muon'$s 0.62551 \mu s$ carries the sea level 186.62 m. So the mountain is $1907 m/\gamma$ tall in that frame. A
length along the motion is shorter by $\gamma$. A length across it is unchanged.

Frisch and Smith's Table I gives $563 \pm 10$ muons an hour on the summit and $408 \pm 9$ at sea level. Less the
accidental coincidences, $13 \pm 2$ and $11 \pm 2$, the share that reached the sea was $397/550 = 0.722 \pm 0.021$.
Three predictions stand beside it:

| Prediction | Share at sea level | Against $0.722 \pm 0.021$ |
|---|---|---|
| Newton, one clock: $e^{(-6.39176/2.19698)}$ | 0.0545 | disagrees, $31.8\sigma$ |
| Frisch and Smith, 1963: $\exp(-1907 m/(\gamma c \tau))$, $\gamma = 8.4 \pm 2$, $\tau = 2.211 \mu s$ | 0.638 to 0.758 | agrees, $0.57\sigma$ |
| Einstein at a constant 0.9952 c, the scene's muon | 0.751954 | agrees, $1.43\sigma$ |

Their own prediction of 1963 is the theory of its day run as they made it: the mean life then known,
$2.211 \pm 0.003 \mu s$. An effective $\gamma$ lowered from 10.2 to allow for the muons slowing from 10.2 to 6.8 rest
energies in the air. Its $\pm 2$ they call "essentially only guessed at". The scene's muon keeps 0.9952 c all the way
down, which is why its share lies a little above the measured one. The measured dilation factor, $8.8 \pm 0.8$, is
$1.77\sigma$ from $\gamma = 10.2185$, a statistical error the authors call "probably an underestimate".

The modern measurement holds the muons at one speed. Bailey and colleagues stored muons at
$\gamma = 29.33$ in CERN's ring in 1977 and timed their decays: $64.419 \pm 0.058 \mu s$ for $\mu^{+}$ and
$64.368 \pm 0.029 \mu s$ for $\mu^{-}$, against $\gamma \tau0 = 64.4374 \mu s$ from MuLan'$s \tau0$ =
$2.1969803 \mu s$ ([Muons at γ = 29.33](preset:MUONS_AT_GAMMA_29)): $0.3\sigma$ and $2.4\sigma$.

## Michelson and Morley

In 1887 Michelson and Morley set out to measure the Earth's speed through the ether, the medium
in which light was held to run at c. Their interferometer split light into two arms at right
angles, each folded into a path of $D = 11$ m, "or $2 \times 10^7$ wave-lengths of yellow light". In the
ether's frame an arm across the motion returns its flash after $\gamma$ 2D/c and an arm along it after
D/$(c - v) + D/(c + v) = \gamma^2$ 2D/c. The paths differ by

$$
2D(\gamma^2 - \gamma) \approx D \beta^2,
$$

and turning the
instrument through 90° swaps the arms, so the fringes move by


$$
\text{shift} = 4 (D/\lambda)(\gamma^2 - \gamma) \approx 2 (D/\lambda) \beta^2 = 2 \times 2 \times 10^7 \times (10^{-4})^2 = 0.40 \text{fringe},
$$


their "displacement to be expected", with $\beta = 10^{-4}$ the Earth's orbital speed over light's. They
saw "certainly less than the twentieth part of this, and probably less than the fortieth part".

[Michelson and Morley's interferometer](preset:MICHELSON_AND_MORLEY) builds the arms as light
clocks moving at $10^{-4}$ c (A13.28). The general light clock, mirrors d apart in the scene's frame,
returns its flash after t1 + t2, where $|d + v t1| = c t1$ and $|-d + v t2| = c t2$:


$$
t1 + t2 = 2√\Delta/(c^2 - v^2), \Delta = (d \cdot v)^2 + (c^2 - v^2) d \cdot d.
$$


Across the motion this is $\gamma$ 2D/c. Along it, with the arm contracted to $D/\gamma$, $\sqrt{\Delta} = c D/\gamma$
and the round trip is $\gamma$ 2D/c again. Every orientation ticks every $\gamma$ 2L0/c, L0 the rest length, since the
start and the return are two events on the first mirror's world line. The scene's arm across ticks every 73.384101 ns,
the contracted arm along every 73.384101 ns. The rigid arm the ether theory assumed, 11 m in the ether's frame, every
73.384102 ns: 0.366920 fs later. The Evidence panel sets the rigid arm's 0.40000 fringe beside the bound 0.02 (excluded,
at 20 times it) and the contracted arm's zero, within $\pm1.3 \times 10^{-7}$ fringe (allowed).

The rigid arm's rest length is $\gamma \times 11 m = 11.000000055$ m: 55 nm longer, a tenth of a wavelength. The ether
theory of 1887 kept Galileo's transformation and lengths that no motion changes. Its prediction failed by a factor of
twenty at least. FitzGerald (1889) and Lorentz (1892) proposed the contraction to keep the ether. Einstein (1905)
derived it from the two postulates. The ether's frame became one frame among all the others.

## Simultaneity depends on the frame

A flash at the middle of a train 300 m long, moving at 0.6 c, reaches both ends at once in the
train's frame, after $0.500346 \mu s$. On the ground the rear runs toward the light and the front
away from it: the rear is lit at $0.250173 \mu s$ and the front at $1.000692 \mu s$. Two events that one
frame calls simultaneous are $0.750519 \mu s$ apart in another. The Lorentz transformation below
gives these numbers, and `tests/test_tier13b_spacetime.py` checks them.

## The pole in the barn

A rod's length is the distance between its two ends at one moment of the frame that measures
it. The Lorentz transformation along x, for a frame moving at v,


$$
t' = \gamma (t - v x/c^2), x' = \gamma (x - v t),
$$


sends two events at one moment t and $\Delta x$ apart to

$$
\Delta t' = -\gamma v \Delta x/c^2
$$

and $\Delta x' = \gamma \Delta x$: the moments
differ, and the rod's rest length is $\gamma$ times its length in the frame where it moves. A rod of
rest length $L_0$ is $L_0/\gamma$ long in a frame where it moves along its length.

[A 20 m pole inside a 10 m barn](preset:BARN_AND_POLE) carries a pole of rest length 20 m at $\gamma = 2$,
$v = 0.8660254$ c, into a barn 10 m long. The pole is two bodies, its ends, 10 m apart in the barn's frame. Its front
reaches the far door, 10 m in, at $10 m/v = 38.516664$ ns, the moment its rear reaches the near door. Both watches fire
within the step 38.0 to 39.0 ns, each validated. Two named events, the doors shutting at that moment, are read in the
pole's frame by `scene.events(v)`: the near door shuts at $t' = 77.033328$ ns at $x' = -20$ m, the far door at 19.258332
ns at $x' = 0$.

They are $\gamma v (10 m)/c^2 = 57.775$ ns apart, at the pole's two ends, 20 m apart, each range below
$2 \times 10^{-21}$ s and $5 \times 10^{-13}$ m (`python tools/run_preset.py BARN_AND_POLE --frame "Pole's front"`). The
barn's frame has the doors shut together on a 10 m pole. The pole's frame has the far door shut on its front first. The
barn, 5 m long, run 15 m along the pole before the near door shuts behind the rear. The interval between the two
shuttings is spacelike, and `scene.order` marks their order "depends on the frame" (A13.22).

Each frame is right about its own simultaneity. The paradox is the assumption that both share one.

If the far door stays shut, the front stops there at 38.516664 ns. The rear can hear of it no
sooner than by light run back along the pole, which meets the rear, still running at v, after


$$
10 m/(c + v) = 17.875646 \mathrm{ns},
$$


at 56.39231 ns and 4.6410162 m: the preset's third event, "Rear first hears". Until then the rear runs on as if nothing
had happened. So the pole, 10 m long in the barn's frame, is squeezed to $10 m - 4.6410162 m = 5.3589838$ m at the
moment the rear can first hear that the front has stopped, and shorter after. In the pole's frame the same event comes
at 85.971151 ns, 20 m/c after the far door shut, and after the near door. The event lies on the light cone of the far
door's shutting.

Their order is "undecided": their interval is zero within its range. A rigid pole would stop its rear in the instant its
front stops, a signal through it faster than light. Seen from a frame moving fast enough, such a signal arrives before
it is sent. The scene refuses one: `add_rigid_body` in a relativistic scene raises, naming A13.14. The pole is built
from pieces.

## The twins

A twin flies 4 light-years out at 0.8 c and back while the other waits. The two are in different situations: the
traveller turns round, and an accelerometer on board shows it. The home twin's reads zero throughout. A clock's proper
time is the length of its world line, $\int \mathrm{dt}/\gamma$ (A13.10), and of two world lines between the same two
events the straight one is the longest. In [The twins](preset:TWIN_PARADOX) the turnaround lasts 0.1 year of the home
frame at a steady proper acceleration $\alpha$.

Along the motion dp/$\mathrm{dt} = m \alpha$. So the proper velocity $u = \gamma v$ falls at the steady rate $\alpha$,
from +4c/3 to −4c/3 in $T = (8/3) c/\alpha$. The clock on board advances by


$$
\int \mathrm{dt}/\gamma = \int \mathrm{du}/(\alpha \sqrt{1 + u^2/c^2}) = 2 (c/\alpha) \text{asinh}(4/3) = 0.75 T \ln 3 = 0.0823959 \text{year}.
$$


With 5.94 years of coasting on board, the traveller ages 6.02240 years against the home twin's
10; an instant turnaround is the limit $T \to 0$, 6 years. The run reads $1.90052 \times 10^8$ s within
$5 \times 10^{-6}$ s for the traveller and $3.15576 \times 10^8$ s for home, and the twins meet within 1.5 km
(`python tools/run_preset.py TWIN_PARADOX --signals 31557600`). The turnaround is declared:
$\alpha = (8/3) c/T = 253.3$ m/s², 25.8 times standard gravity, 9.80665 m/s², for 0.0824 year of the
traveller's clock, and the traveller's accelerometer reads it (A13.27).

The traveller's account of the home clock uses the line of simultaneity of the traveller's
momentary rest frame. From

$$
c t' = \gamma (c t - (v/c) \cdot x),
$$

the home clock at $x_h$ is read at


$$
t_h = t - v \cdot (x - x_h)/c^2
$$


(`readings.simultaneous_reading`, A13.21). Coasting out, it reaches 1.782 years when the
traveller's clock reads 2.97: the home clock runs slow by 0.6, as the home clock says of the
traveller's. During the turnaround v reverses, and the line of simultaneity swings across the
home world line from 1.782 to 8.218 years. Coasting back adds another 1.782. The sum, 10 years,
is the home clock's own reading at the meeting.

Signals need no line of simultaneity. A flash sent each year of the sender's own clock arrives
every 3 years while the twins separate, the Doppler factor

$$
\sqrt{(1 + \beta)/(1 - \beta)} = 3,
$$

and three
times a year while they close. The traveller's six reach home at 3, 6, 8.97, 9.33, 9.66 and
9.99 years; home's first nine reach the traveller by its 5.69th year, and the tenth leaves at
the meeting. Counting birthdays, both twins agree on both ages.

## The Lorentz transformation and the interval

The transformation that keeps c the same in every frame is Lorentz's. For a frame moving at v
along x, with $\beta = v/c$ and $\gamma = 1/\sqrt{1 - \beta^2}$, an event at time t and place x is at


$$
c t' = \gamma (c t - \beta x), x' = \gamma (x - \beta c t), y' = y, z' = z.
$$


In vector form, with $w = \gamma \beta$, the engine writes it with no unit vector (`lorentz.Boost`):


$$
c t' = \gamma c t - w \cdot x, x' = x + ((w \cdot x)/(\gamma + 1)) w - c t w.
$$


Robertson showed in 1949 that three experiments fix this transformation among all those a
universe could have: Michelson and Morley's null fringe shift, Kennedy and Thorndike's null
shift with unequal arms as the Earth's velocity changed (1932), and Ives and Stilwell's red
shift of the moving hydrogen atom's light by $\lambda\beta^2/2$ (1938).

One combination of t and x is the same in every frame. The interval between two events,


$$
s^2 = -(c \Delta t)^2 + |\Delta x|^2,
$$


is negative between two events a body can join (timelike), zero between the two ends of light's path (lightlike), and
positive between events no signal reaches across (spacelike). A timelike pair keeps its order in every frame. A
spacelike pair's order depends on the frame (A13.22). An event is a 4-vector (ct, x). The interval is its Minkowski
product, signature (−, +, +, +) (A13.2): `spacetime.minkowski`. Its Euclidean length differs from frame to frame and the
engine refuses it.

## Velocities compose below c

A body moving at u in a frame that moves at v moves, in the ground's frame, at


$$
w = (u + v)/(1 + u v/c^2).
$$


The ball thrown forward at 0.5 c from the train at 0.5 c moves at 0.8 c. Ten boosts of 0.5 c,
each from the last frame, reach 0.999966 c: rapidities $\phi$ = atanh$(\beta)$ add, $10 \times 0.549306$ =
5.49306, and $\tanh 5.49306 = 0.999966$. Galileo's sum u + v is the limit of the rule for
$u v \ll c^2$ (A13.11).

## Momentum and energy

Newton's momentum m v is kept by collisions in one frame and broken in another once speeds are
comparable to c. The momentum every frame keeps is $p = \gamma m v = m u$, with $u = \gamma v$ the proper
velocity, the displacement per second of the body's own clock (A13.6). A force changes it:
F = dp/dt (A13.7). Its partner is the energy $E = \gamma m c^2$, and together they form the 4-momentum
(E/c, p), whose Minkowski square is −(m c)² in every frame:


$$
E^2 = (p c)^2 + (m c^2)^2.
$$


The kinetic energy is $K = (\gamma - 1) m c^2$, which the engine computes as
$(u \cdot u/c^2)/(\gamma + 1) m c^2$ so that no two nearly equal numbers are subtracted (A13.5). For
$u \ll c$ it is ½ m v².

The proper velocity grows in a straight line under a constant force, $u = u_0 + (F/m) t$, and the
speed $v = u/\sqrt{1 + u^2/c^2}$ stays below c at every u. That is why
[An electron through a megavolt stays below c](preset:ELECTRON_THROUGH_A_MEGAVOLT): it gains
1 MeV over the metre, so $\gamma = 2.95695$ and $v = 0.941079$ c, at 4.74318 ns.
[Bertozzi's electrons never pass c](preset:ELECTRONS_AT_THE_ULTIMATE_SPEED) runs his five energies
and reads each flight over 8.4 m. Bertozzi printed the flight times in his Table I, and their
error on p. 553: "an absolute error of less than $7 \times 10^{-10} \sec$". A bound the error stays within
is read as a rectangular distribution, $\sigma = a$/$\sqrt{3} = 0.404$ ns (DATA.md).

| K | Newton, (v/c)² | Einstein, (v/c)² | Einstein's time | Newton's time | Bertozzi's time |
|---|---|---|---|---|---|
| 0.5 MeV | 1.95695 | 0.744531 | 32.473 ns | 20.029 ns | 32.3 ns |
| 1.0 MeV | 3.91390 | 0.885630 | 29.774 ns | 14.163 ns | 30.8 ns |
| 1.5 MeV | 5.87085 | 0.935432 | 28.970 ns | 11.564 ns | 29.2 ns |
| 4.5 MeV | 17.6126 | 0.989601 | 28.166 to 28.262 ns | 6.676 to 7.259 ns | 28.4 ns |
| 15 MeV | 58.7085 | 0.998915 | 28.03 to 28.970 ns | 3.657 to 11.564 ns | 28.0 ns |

The last two runs did not coast, and their predictions are windows. At 4.5 MeV the first metre of the linear accelerator
added 3 MeV to the Van de Graaff's 1.5. So the burst crossed that metre no slower than v(1.5) and the remaining 7.4 m at
v(4.5). At 15 MeV the energy grew over most of the path. So the speed lay between v(1.5) and v(15).

Einstein's times agree with all five runs, the farthest the 1.0 MeV run at $2.54\sigma$. Newton's disagree with all
five, by $30\sigma$ to $53\sigma$.

The calorimeter answers a second question: is the energy the field gave the energy the burst carries? The burst stopped
in an aluminium disc, a thermocouple read its warming, about 0.80 J a galvanometer division. The disc's charge counted
the electrons. At the 1.5 MeV setting 12½ divisions over 80 counts of $7.6 \times 10^{-8}$ C give 1.64 MeV an electron,
printed "about 1.6". At 4.5 MeV, 36½ divisions give 4.80 MeV, printed 4.8, each within "the experimental error (about
10%)".

The field's work e V agrees with both at $0.63\sigma$. Newton's ½ m v² at the timed speed, 0.235 and 0.249 MeV,
disagrees by $8.5\sigma$ and $9.5\sigma$: the electrons carry six times the energy his formula gives their speed. The
work of an electric field on an electron does not depend on its speed, the assumption every energy in the table rests
on, and the calorimeter confirms it directly.

## A constant force

Under a constant force F a body's proper acceleration $\alpha = F/m$ is constant, and its motion has a
closed form (`closed_form.ConstantForce`). With u∥ and u⊥ the proper velocity's parts along and
across $\alpha$, and

$$
W = \gamma c = \sqrt{c^2 + u\perp \cdot u\perp + u\parallel^2}:
$$


$$
u(t) = u_0 + \alpha t,
$$

$$
x(t) = x_0 + (c t (u\parallel + u\parallel_0)/((W + W_0) \alpha)) \alpha + \tau(t) u\perp,
$$

$$
\tau(t) = (c/\alpha) \text{asinh}(D), D = \alpha t (W_0 - u\parallel_0 (u\parallel + u\parallel_0)/(W + W_0))/(c^2 + u\perp \cdot u\perp).
$$


Along the force the path is a hyperbola in spacetime. Across it a catenary, since the proper velocity across the force
stays fixed while $\gamma$ grows, so the sideways speed falls. An electron entering a field of 1 MV/m at 0.9 c across it
slows sideways to 0.5 c once it has gained 0.937850 MeV, with no sideways force. The forms are arranged so that no two
nearly equal numbers are subtracted. Each step of the simulation moves a body along this closed form for the force held
through the step. So the step adds rounding alone (A13.7).

[A year at one g](preset:ONE_G_FOR_A_YEAR): a ship whose accelerometer reads 9.82022 m/s² for
a year of the Earth's reaches 0.718733 c and 0.423960 light-years, and its crew ages 0.875495
years. Newton reads the proper velocity $u = \alpha t = 1.03372$ c as the speed.

## Mass is the energy of a body at rest

[Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK): two balls of 1 kg meeting
head-on at 0.6 c have a total 4-momentum (2.5 kg c, 0). It is kept (A13.9), so the pair is at
rest with energy 2.5 $c^2 J$ and rest mass $M = \sqrt{(E/c)^2 - |p|^2}/c = 2.5$ kg (A13.8). The kinetic
energy $0.5 c^2 J = 4.49378 \times 10^{16}$ J is now heat in the pair, and heat weighs. Tier 4's sticking
collision gives 2 kg and loses the energy; here the system's energy, rest energy included,
reads $2.24689 \times 10^{17}$ J before and after. The spec's assumption A9, that mass is kept apart
from energy, is relaxed here.

[A fast ball sticks to one at rest](preset:FAST_BALL_STICKS_TO_ONE_AT_REST) makes the composite 2.12132 kg at c/3, with
$\gamma M v = 0.75$ kg c before and after. Newton's m v reads 0.6 kg c before and 0.707 after.

A body that sends out two equal flashes of light, 0.05 $c^2 J$ each, in opposite directions stays
at rest and its rest mass falls from 1 kg to 0.9 kg (`collisions.emit`): Einstein's 1905
argument for $E = m c^2$.

## No force at once: rigid bodies, springs and gravity

Every force of Tiers 2 to 9 that acts between separated places acts at once (spec A5): a rigid body moves its far side
in the step its near side is pushed, a massless spring pushes both its ends in the same instant, and Newton's pull turns
the moment its source moves. Each is a signal at infinite speed. Relativity forbids it: a signal from event A to event B
faster than light joins a spacelike pair. A frame moving at $v = c^2\Delta t/\Delta x$ along the signal sees B before A
(the section on simultaneity). A relativistic scene therefore refuses each, and names what it stands for.

A rigid body is the limit of infinite sound speed (A7.21, A13.14). A push crosses a thin rod at its bar speed of sound
$c_s = \sqrt{E/\rho}$: 5200 m/s for mild steel, the CRC Handbook's row "Steel, mild", column V_ext (extensional, thin
rods), read as $5200 \pm 50$ m/s, a bound from its printed digits, a standard uncertainty of 29 m/s. The spread between
grades of mild steel is wider and unstated (the SOUND dataset). The bar speed holds for a rod much thinner than the
pulse is long, as here, where the rod's sides are free to bulge as it is squeezed. The bulk speed, 5960 m/s in the same
row, holds for a body much wider than the wavelength, whose sides are held by the material around them.

Born (1909) asked what rigid could mean in relativity. Herglotz and Noether (1910) showed that a body keeping each
element's proper distance to its neighbours has, a uniform rotation aside, the freedom of one point's world line. A
rigid body in a relativistic scene raises, naming A7.21 and Tier 9's chain (`scene.add_chain`), whose push crosses at
$a\sqrt{k/m}$. [A kilometre of steel pushed at one end](preset:PUSHED_STEEL_ROD) is that chain in a Newtonian scene, 20
masses 52.6 m apart with $a\sqrt{k/m} = 5200$ m/s, beside a rigid rod of the same mass: the far end moves at
$L/c_s = 0.1923$ s, where light would have taken $3.336 \mu s$ and the rigid rod took no time. Relativity asks $c_s$ < c
of every material, $E/\rho$ < c². Steel's $c_s/c$ is $1.73 \times 10^{-5}$.

A spring is a body (A13.15). Tier 9's massless spring is the limit of a spring whose own mass is zero, and with no mass
its sound speed is infinite. A relativistic scene refuses a spring, a dashpot, a chain and a slinky, and names the chain
at $a\sqrt{k/m}$, where a is the spacing, k each link's stiffness and m each mass. The chain still holds massless links.
So it runs in a Newtonian scene, where Newton's model error goes as ($c_s/c$)², $3 \times 10^{-10}$ for steel. Its trace
shows the instantaneous links: at 0.1 s, with the pulse 480 m from the far end, the far end of the steel rod already
moves at $9.1 \times 10^{-9}$ m/s.

Gravity's change travels at c (A13.16, A13.30). A relativistic scene refuses Newton's
gravitation between bodies, a planet's pull and a uniform field, and offers
`scene.set_gravity_at_light_speed(True)`: each body with a mass is pulled by each other with
G M m/r², toward the place the other had at its retarded moment $t_r$,


$$
c (t - t_r) = |x(t) - x_s(t_r)|.
$$


The gap $g(t_r) = c$ (t − $t_r$) − |x − $x_s(t_r)$| falls as $t_r$ rises, with slope at most −(c − |$v_s$|), since by
the triangle inequality the distance changes no faster than the source moves. A source slower than light (A13.4) gives
one root. At $t_r = t$ the gap is −|x − $x_s(t)$|, surely negative. Far enough back it is surely positive. Bisection
keeps one moment of each sign.

So the root lies between them, a proven range (`physics/relativity/special/gravity.py`). Before the start each body is
taken to have moved uniformly at its start velocity.

[The Sun moved: the Earth hears it 499 s later](preset:SUNS_MOVE_REACHES_THE_EARTH) pushes the Sun $2.5 \times 10^7$ m
sideways in 100 s, a what if, with the Earth at rest one astronomical unit away (149 597 870 700 m, exact). The news
takes $d/c = 499.004784$ s. Until then the Earth's sideways velocity is exactly zero. After the news of the whole move
has passed the pull leans by $2.5 \times 10^7/1.496 \times 10^{11} = 1.671 \times 10^{-4}$ rad, a sideways pull of
$9.910 \times 10^{-7}$ m/s². At 1500 s the Earth moves sideways at $9.400 \times 10^{-4}$ m/s. Its twin,
[Newton's Earth hears it at once](preset:SUNS_MOVE_FELT_AT_ONCE), already moves sideways at $4.46 \times 10^{-5}$ m/s at
100 s and at $1.432 \times 10^{-3}$ m/s at 1500 s. The two pulls' leans have one shape, shifted by the 499 s of the
news. So the two velocities differ by 499 s of the sideways pull,
$499 \times 9.910 \times 10^{-7} = 4.945 \times 10^{-4}$ m/s. The runs differ by $4.92 \times 10^{-4}$ m/s, within their
ranges $(\pm 9 \times 10^{-6} m/s)$.

The pull toward the retarded place is a model. Its limits are named with it. For a source at rest before and after a
move, both the pull before the news and the pull after it are Newton's, toward the old place and the new, and general
relativity's weak field agrees with both.

For an orbit the two models part. Newton's pull at once lies along the line joining the two bodies' present places, a
central force: the pair's angular momentum is kept. Two bodies trace Kepler's closed ellipses about their centre of
mass. The pull toward the retarded place is not central. A source moving at $v_s$ has gone on by $v_s d/c$ since the
news left it.

So the pull on each body leans by $v_s/c$ and gains a part F $v_s/c$ across the line of centres. In an orbit about the
centre of mass the two bodies move in opposite directions. So each is pulled toward a place behind its partner, which
lies ahead of itself: each pull leans forward along its own motion. The two leans make a couple (Eddington, 1920) that
adds angular momentum, and the orbit spirals outward. For two stars of one solar mass each, 1 AU apart, the angular
momentum grows on a time of order $c d^2/(G m) = 1602$ years (the plan's RETARDED_NEWTON_ORBIT).

The model also gives different orbits in different frames, since the lean is set by the source's speed in the scene's
frame: in the Earth's own frame, where the Sun moves at 29.8 km/s, the lean is $10^{-4}$ and the forward pull $10^{-4}$
g. A circular orbit's radius then grows at the rate 2 g/c, from dL/$\mathrm{dt} = m d$ (g v/c) and $L = m \sqrt{G M d}$:
an e-folding time of $c/(2g) = 801$ years with $g = 5.93 \times 10^{-3}$ m/s², an estimate at the start. Carlip (2000),
after Lightman et al., problem 12.4, puts the shift of Solar System orbits at a time of order a hundred years. The
planets keep their orbits over millennia. So a pull of finite speed aimed at the retarded place is excluded by the
planets themselves.

Laplace made the same kind of argument with a different model (Mécanique céleste IV, 1805, Livre X, ch. VII, no. 22).
His gravitation is the impulse of a fluid streaming toward the attracting body at a speed $c_g$. A body moving at v
across the stream meets it at an angle v/$c_g$, as a walker meets falling rain. So the pull gains a part F v/$c_g$
against the motion: a drag.

A drag lowers the orbit and quickens it, a secular acceleration of the mean motion. Laplace set this acceleration beside
the Moon's secular equation, 31.424757″ in a century, in the centesimal division of the circle he used throughout (400
grades to the circle, so 1″ centesimal is 0.324″ and the equation is 10.18″ in sexagesimal seconds). His speed of light
enters through the aberration, 62.5″ centesimal (20.25″), the Earth's speed over light's. His result is a ratio,
$c_g/c$, with no unit of length or time: were the whole equation due to the fluid, $c_g$ would be about $7 \times 10^6$
c ("environ sept millions de fois plus grande que celle de la lumière"), and since the effect falls as 1/$c_g$, the
fluid's speed is at least $7 \times 10^6$ c. His lunar theory gave almost the whole equation to the slow change of the
Earth's eccentricity.

So he required at least $10^8$ c ("au moins cent millions de fois") and concluded that geometers may take the speed as
infinite (the GRAVITY_SPEED dataset). His drag and the retarded place's forward pull have one size, F v/$c_g$, and
opposite signs. So his bound is set beside the model here by analogy.

General relativity carries gravity's changes at c and keeps orbits. Its field of a source in steady motion points at the
source's present place, extrapolated from its retarded place and velocity, as Heaviside's field of a steadily moving
charge points at the charge's present place. For an accelerated source the extrapolation takes in the acceleration too.
So the aberration cancels beyond first order in v/c. The remainder is of the order of the radiation reaction of
gravitational waves (Carlip, 2000). The speed of gravity's changes was measured in 2017: the waves of GW170817 and the
gamma rays of its merger arrived 1.74 ± 0.05 s apart after 130 million years. So the two speeds differ by at most
$3 \times 10^{-15}$ of c.

Electromagnetism already travels at c in Tier 11c's retarded fields and grid. The three
refusals complete the table of every force the engine has: contact at the speed of sound,
gravity at the speed of light, the electric and magnetic forces by retarded fields.

## Newton as the slow limit

Newton's velocity after an impulse J on a mass m is J/m: relativity's proper velocity u. The two
mechanics agree on the momentum and differ on the speed by the share


$$
|u|/|v| - 1 = \gamma - 1 = (u \cdot u/c^2)/(\sqrt{1 + u \cdot u/c^2} + 1),
$$


exact at every speed (`limits.speed_error`, A13.13). It passes $10^{-3}$ at $u = 0.044733$ c. Newton's momentum m v
leaves out $1 - 1/\gamma$ of $\gamma m v$. His kinetic energy ½ m v² leaves out $(2\gamma + 1)(\gamma - 1)/(2\gamma^2)$
of $(\gamma - 1) m c^2$, 0.28 at 0.6 c. His one clock runs ahead of a moving one by $\gamma - 1$.

A Newtonian scene's readings declare each body's model error from its recorded velocities and the moment it passed the
scene's model tolerance, $10^{-3}$ unless the scene sets another (A13.19). In
[Galileo's universe](preset:GALILEOS_UNIVERSE) the electron is flagged at 0.08 ns, at 0.0469 c, the first step past the
tolerance.

At everyday speeds the bound is far below every printed digit: a car at 30 m/s has

$$
\gamma - 1 = 5.0 \times 10^{-15}.
$$

## The GPS clocks

[A GPS clock loses 7.2 μs a day to its speed](preset:GPS_CLOCK). A satellite on a circular
orbit of semi-major axis $a0 = 26$ 561.75 km moves at $\sqrt{G M/a} = 3873.83$ m/s, and its clock loses
$v^2/(2c^2) = G M/(2 a c^2)$ of each day, $7.2131 \mu s$. The run reads $7.2104 \pm 0.0031 \mu s$, a range that
holds it.

Ashby (2003) prints the whole rate. His equation (35) gives the satellite's terms,

$$
3 G M/(2 a c^2) = 2.5046 \times 10^{-10},
$$

of which a third is the speed's, and the geoid's effective
potential

$$
\Phi0/c^2 = -6.9693 \times 10^{-10}.
$$

The rest,

$$
-G M/(a c^2) - \Phi0/c^2 = +5.29957 \times 10^{-10},
$$

is the clock's height in the Earth's potential, $+45.788 \mu s a$ day. In all the clock gains $38.575 \mu s a$ day and
is set before launch to 10.22999999543 MHz. The height's part is general relativity's, outside this tier. The scene
names it as left out (A13.29): for a sphere, a clock at r runs faster than one at r_ref by G M (1/r_ref − 1/r)/c²,
$5.28378 \times 10^{-10}$ from the equator to a0, $45.652 \mu s a$ day. The $0.136 \mu s a$ day between that and Ashby's
is the Earth's flattening and the ground clock's rotation, the limit of the sphere.

The first test came before GPS. NTS-2, launched on 23 June 1977 with the first caesium clock in orbit, ran for about 20
days before its rate was corrected. Its clock was found fast of the ground's by +442.5 parts in $10^{12}$, with general
relativity predicting +446.5. Tier 13b's speed alone gives −81.8 to −83.8 parts in $10^{12}$ for its orbit of 4.2 Earth
radii: the wrong sign. With the height left out (A13.29) added, +444.0 to +450.0.

Ashby prints no uncertainty for the measured rate. So the comparison is undecided (docs/project/sources/TO_READ.md names
the report that holds it). Its sign alone shows that a clock in orbit runs fast, against the speed's part.

## A wire seen from two frames

A straight wire holds positive ions at rest and electrons drifting along it at V. Each species has the charge λ per
metre, so the wire is neutral in the lab. A charge q moves beside it at V, at the distance r from its axis. The wire's
electric field is zero, and the charge feels the magnetic part of the electrons' fields:

$$
F_r = q V B = \frac{2 k q \lambda V^2}{c^2 r}, \qquad B = \frac{2 k \lambda V}{c^2 r} = \frac{\mu_0 \lambda V}{2 \pi r}.
$$

In the frame moving at V the charge is at rest, and a magnetic force on it is zero. The ions move at −V there, and
their spacing contracts from a to a/γ. The electrons stand still, and their spacing is γ b, longer than the b of the
lab, where they move. The wire holds

$$
\lambda' = \lambda \gamma - \frac{\lambda}{\gamma} = \lambda \frac{\gamma^2 - 1}{\gamma} = \lambda \gamma \beta^2
$$

per metre, and the pull is electric: $F'_r = 2 k q \lambda' / r = \gamma F_r$. A transverse force on a body at rest in
S' is γ times the force on the same body in S, where it moves. The engine works λ' from the proper speed w = γ V,
γ − 1/γ = (w/c)²/γ, with no subtraction of nearly equal numbers (`physics/relativity/special/wire.py`).

Purcell made this argument the centre of his course (Electricity and Magnetism, Berkeley Physics Course 2, 1965,
chapter 5). Feynman gives it in the Lectures, volume II, section 13-6.

The film's programs (`worlds/films/MAGNETISM_IS_RELATIVITY.scene` and its twin with our c) state the wire as a lattice
of 3208 point charges (`charged_wire`, A11.54) and a negative muon (`test_charge`, A13.31). No magnetic field is given.
The frame check sums each charge's Heaviside field, which is Liénard and Wiechert's for a uniform motion (A11.48), with
proven ranges, in the lab and in the muon's frame (`simulation/wire_readings.frame_check`):

| Quantity | Lab | Muon's frame |
|---|---|---|
| light slowed to 30 km/s (A13.25), V = 20 km/s | γ = 1.34164079 | |
| ion spacing | 1 µm | 0.745356 µm |
| electron spacing | 0.25 µm | 0.33541 µm |
| net charge per metre | 0 | $3.82141 \times 10^{-13}$ C/m |
| F_y, sum of 3208 fields | $-2.56296 \times 10^{-16}$ N | $-3.43857 \times 10^{-16}$ N |
| F'_y / (γ F_y) | | $1 \pm 4.3 \times 10^{-9}$ |
| F_x, along the wire | $4.96525 \times 10^{-19}$ N | the same |

The sum of a finite lattice differs from the infinite wire's closed form by 2 parts in $10^4$ in the slow-light world.
With our c the magnetic pull is $(c'/c)^2 = 10^{-8}$ of it, $2.57 \times 10^{-24}$ N for the infinite wire. The
lattice's own unevenness (its ions on a ring, its electrons on the axis, its two ends) pulls harder, $6.6 \times
10^{-21}$ N: the sum then measures the lattice's unevenness and hides the magnetism. The frames still agree, $1 \pm 1.7 \times 10^{-4}$.

A copper wire of 1 mm² carrying 10 A holds $8.47 \times 10^{28}$ free electrons per cubic metre (Ashcroft and Mermin,
Table 1.1, `simulation/datasets/conduction.py`). They drift at $7.37 \times 10^{-4}$ m/s, and the contraction is
$3.02 \times 10^{-24}$. Each species has $1.357 \times 10^{4}$ C per metre. An electron drifting beside the wire sees a
net $8.20 \times 10^{-20}$ C per metre, one elementary charge every 1.95 m. At 1 cm the pull is $2.36 \times 10^{-26}$
N in either frame.

## Alternate universes

- [Galileo's universe](preset:GALILEOS_UNIVERSE): Newton's mechanics and Galileo's sum of
  velocities kept at every speed. The electron passes c at 1.70 ns and leaves at 1.98 c. The
  ether's 0.40 fringe stands beside Michelson and Morley's bound of 0.02 and is excluded;
  Lorentz's zero is allowed.
- [Mr Tompkins's town](preset:MR_TOMPKINS_TOWN): light at 10 m/s (Gamow, 1940), a Scene switch, `set_speed_of_light`, on
  the assumption it bends (A13.1, A13.25). A cyclist at 5 m/s is 13.4% shorter and her watch reads 8.66025 s after 10 s.
  A rider pushing at 1 m/s² by her own accelerometer reaches 7.07107 m/s in 10 s and stays below 10 m/s at every moment.
  Our universe hides relativity behind a large c: a cyclist's watch here loses $1.4 \times 10^{-16}$ of each second.

## Each theory beside the data

| Measurement | Galileo | Einstein | Measured | Verdict |
|---|---|---|---|---|
| Michelson and Morley, fringe shift on turning | 0.40 (the rigid arm) | $0 \pm 1.3 \times 10^{-7}$ (the contracted arm) | below 0.02, probably below 0.01 (D13.2) | the ether of 1887 excluded, Einstein allowed |
| Muons in the CERN ring, mean life | $2.19698 \mu s$ | $64.4374 \mu s$ | $64.419 \pm 0.058 \mu s (\mu^{+})$, $64.368 \pm 0.029 \mu s (\mu^{-})$ | Einstein agrees $(0.3\sigma, 2.4\sigma)$; Newton disagrees |
| Mount Washington, dilation factor | 1 | 10.2185 | $8.8 \pm 0.8$ | Einstein agrees $(1.8\sigma)$; Newton disagrees $(9.7\sigma)$ |
| Mount Washington, share reaching the sea | 0.0545 | 0.752 | $0.722 \pm 0.021$ | Einstein agrees $(1.4\sigma)$; Newton disagrees $(31.8\sigma)$ |
| Bertozzi, flight times over 8.4 m | 20.0 to 3.7 ns | 32.47 to 28.03 ns | 32.3 to $28.0 \pm 0.40$ ns | Einstein agrees $(0.08\sigma \text{to} 2.54\sigma)$; Newton disagrees $(30\sigma \text{to} 53\sigma)$ |
| Bertozzi, calorimetric energy at 1.5 MeV | $½ m v^2 = 0.235$ MeV | $e V = 1.5$ MeV | $1.6 \pm 0.16$ MeV | e V agrees $(0.63\sigma)$; ½ m v² disagrees $(8.5\sigma)$ |
| GPS clock, the speed's part | 0 | $-7.2131 \mu s a$ day | $-7.2131 \mu s a$ day, a third of Ashby's 3 G M/(2 a c²) | a computed figure |
| NTS-2's rate over the ground's, 1977 | 0 | $-8.28 \times 10^{-11}$ (speed); $+4.47 \times 10^{-10}$ with the height (A13.29) | $+4.425 \times 10^{-10}$ | undecided, no uncertainty printed |

## The simulation

A scene chooses Newton's or Einstein's mechanics before a run, `scene.set_relativity(True)` (A13.19). In Einstein's each
body is a `RelativisticParticle`: its place, its proper velocity, its rest mass and its clock. Its calculator is the
closed form of the force held through the stretch, checked every step against the body. Every body's clock is checked
against its calculator's (A13.20). A watch on a body's own clock, `watch_proper_time`, finds its moment by bisecting the
closed form where its sign surely changes.

A flash of light, `add_flash`, moves at c and carries a lightlike 4-momentum (A13.18). Collisions keep the 4-momentum.
Two bodies that stick share the composite's rest mass in proportion to their own (A13.8, A13.9). Named events,
`add_event`, are read in any frame, `events(frame)`, and `order` says whether a pair keeps its order in every frame
(A13.21, A13.22). `readings.relativity`, `readings.newtonian_domain` and `readings.spacetime` give the views their
numbers.

## Reference

### Assumptions

| Id | Statement | Enforced at |
|---|---|---|
| A13.1 | Light moves at c in every inertial frame | `spacetime.C`, `separation_kind` |
| A13.2 | A 4-vector is measured by the Minkowski product | `FourVector.magnitude`, `minkowski`, `collisions.rest_mass` |
| A13.3 | A separation's kind is decided on its range | `spacetime.separation_kind` |
| A13.4 | Frames are related by Lorentz's transformation, below c | `lorentz.gamma_of_speed`, `RelativisticParticle` |
| A13.5 | $\gamma$ and the hyperbolic functions carry proven ranges | `lorentz.gamma`, `functions`, `closed_form` |
| A13.6 | A body's state is its place and proper velocity | `RelativisticParticle.momentum`, `.energy` |
| A13.7 | F = dp/dt; a held force moves a body along its closed form | `RelativisticParticle.apply_force`, `.step` |
| A13.8 | Rest mass includes internal energy | `dynamics.checked_rest_mass`, `collisions.rest_mass` |
| A13.9 | Collisions keep the 4-momentum | `collisions.sticking`, `.elastic` |
| A13.10 | Each body carries a proper time | `ConstantForce.proper_time`, `RelativisticParticle.step` |
| A13.11 | Velocities compose by Lorentz's rule | `lorentz.relative_velocity`, `add_proper_velocities` |
| A13.13 | Newton's mechanics is the slow limit | `limits.speed_error` |
| A13.14 | No rigid body in a relativistic scene: it is the limit of infinite sound speed | `Relativity.refusals`, `Scene.add_rigid_body` |
| A13.15 | No spring at once in a relativistic scene | `Scene._refuse_at_once`, `add_spring`, `add_chain` |
| A13.16 | No gravitation at once in a relativistic scene | `Scene.set_gravitation`, `set_planet`, `set_gravity` |
| A13.18 | A flash of light moves at c | `dynamics.Flash` |
| A13.19 | Newton's or Einstein's mechanics, chosen before a run | `Scene.set_relativity`, `newtonian_domain` |
| A13.20 | The scene's clock is its frame's; each body keeps its own | `Scene.proper_time`, `watch_proper_time` |
| A13.21 | An event is read in any inertial frame | `Scene.events` |
| A13.22 | A pair's order is kept when it is surely timelike | `Scene.order` |
| A13.25 | A what-if speed of light | `Scene.set_speed_of_light` |
| A13.27 | A body without a mass keeps a given proper acceleration | `Scene.add_object` |
| A13.28 | A light clock's mirrors move together, at any angle to the motion (re-opened for Michelson and Morley's arm along it) | `LightClock`, `Scene.light_clock` |
| A13.29 | A clock's rate is set by its speed alone; its height in a planet's potential is named as left out | `relativity.gravity_left_out` |
| A13.30 | Gravity's change travels at c, a what if of its direction | `gravity.retarded_moment`, `retarded_pull`, `Scene.set_gravity_at_light_speed` |

### Left out

Electric and magnetic fields seen from a moving frame (A13.12) wait for Tier 11c. Jüttner's distribution and the hot
electron gas (A13.17) wait for Tier 12. The spacetime diagram's view, the view as seen by an observer (Terrell's
rotation, A13.24), the animated light clock and the crushed pole simulated as pieces joined at their speed of sound are
planned. Bertozzi's error bars, Frisch and Smith's sea-level count and Kennedy and Thorndike's arms are still to be read
from the papers (`docs/project/sources/TO_READ.md`).

### Re-openings

Tier 13b is closed. Each change made to it since is logged here, in a commit of its own.

1. $\exp$ proves its slope and its floor without libm (2026-10-14, the rigour sweep S6 of
   `docs/notes/rigor/archive/elementary_functions_audit.md`, D5). `functions.exp` bounded the slope of $2^k e^r$ over
   the range of r by `math.exp(|r| + ρ + 1e-12)` and the range below e^−700 by `0.5 math.exp(−700)`, resting on a libm
   whose accuracy IEEE 754 leaves to the platform, with a bare margin of 1e-12. Over the range of r the slope is
   $2^k e^{\xi} \le 2^k e$^(|r_mid$| + \rho$). The sum is rounded once, so its next float up lies at or above it. That
   point lies below 0.36, where the series at an exact point bounds $e^{\xi}$ with no reduction. The series is called
   directly: the worker's first version called `exp_upper` there.

   An exact point within an ulp of $(k + ½) \ln$ 2, such as 659.5295423027883, sent it between k and k + 1 without end
   (`test_exp_at_a_point_halfway_between_powers_of_two_returns`). Below −700 every $e^x$ lies in [0, U], U =
   `exp_upper(−700)` at or above e^−700. The range is written as its midpoint U/2 and its radius U/2, both exact. A13.5
   and A0.2 are cited on the lines; `test_exp_uses_no_libm` refuses `math.exp` and holds $e^{2.9}$, $e^{3.1}$ and e^−800
   to 60 significant places.

2. A planet's pull in a relativistic scene, A13.16 re-opened by Tier 15a (2026-10-16, owner's item 112, decided by the
   coordinator under item 94). A13.16 refused every planet's pull and every uniform field in a relativistic scene, since
   Newton's pull acts at once. Tier 15a's weak field (A15a.1) gives a planet's potential at first order, the metric's
   first-order term: each planet's pull in a relativistic scene is now accepted where its weak field holds (|G M / r c²|
   below one half, the check of A15a.1 on the line of `Scene.planet_refusal`) and where its next order, (G M / r c²)²,
   does not surely pass the model tolerance (A15a.3, the same line). The next order is carried as the planet's model
   error (`Scene.carry_model_error`, "first omitted term"). A uniform field stays refused, as before.

   The re-opening is `simulation/scene.py` (`planet_refusal`, `set_planet`), `simulation/relativity.py` (`refusals`) and
   the registry's A13.16 row, with `tests/test_tier15a_relaxation.py` (the refusal still fires for a strong field:
   GM/$(r c^2) = 0.05$ past the tolerance, and at 0.6 past A15a.1) and the 13b tests that asserted the old refusal, now
   asserting the new one. Checked by the 15a presets and `tests/test_tier13b_scene.py`,
   `tests/test_tier13b_finite_propagation.py`.

### Departures from the spec

The spec builds the 4-vector by generalising Tier 1's `Vector`. `FourVector` is a subclass of `Vector` that keeps its
addition and scaling and refuses its Euclidean length (A13.2). Tier 1's re-opening made every vector operation return
its operand's kind. The plan flags rigid bodies, springs and Newton's gravitation in a relativistic scene. The engine
refuses them instead, each refusal naming what stands for it, since a flag would let a signal faster than light run.
Gravity at light's speed (A13.30) is Newton's pull aimed at the retarded place, a what if beside the plan's
RETARDED_NEWTON_ORBIT.

General relativity is outside the spec. A chain carried by the relativistic pusher, springs and all, is left out.

### The trigger to leave

`tests/test_tier13b_gps_clock.py`: a GPS clock gains about $38 \mu s a$ day (Ashby, 2003). Tier 13b gives the speed's
loss, $7.2131 \mu s a$ day. The remaining $45.7 \mu s a$ day is the clock's height in the Earth's potential, G M (1/R −
1/r)/c² of a day, the weak-field term of general relativity, which the spec forbids until its own trigger. The plan
beyond Tier 13 (`docs/project/plans/archive/beyond_tier_13.md`) names that tier 15a, clocks in gravity, on the
gravitation line that runs beside the quantum line of Tiers 14a to 14d. The test is its trigger, kept as a strict
expected failure. Mercury's perihelion, 43″ a century beyond Newton's planets, is the second.

### Concept to code

| Concept | Code |
|---|---|
| Event, 4-vector, interval | `mathematics/spacetime.py` |
| Lorentz boost, $\gamma$, rapidity, composition, Doppler | `physics/relativity/special/lorentz.py` |
| Constant force, steady motion, proper time | `physics/relativity/special/closed_form.py` |
| A body at any speed, a flash | `physics/relativity/special/dynamics.py` |
| Sticking, bouncing, emitting | `physics/relativity/special/collisions.py` |
| Newton's model error | `physics/relativity/special/limits.py` |
| Gravity's change at c, the retarded moment | `physics/relativity/special/gravity.py`, `Scene.set_gravity_at_light_speed` |
| The light clock | `physics/relativity/special/light_clock.py`, `Scene.add_light_clock` |
| Lines of simultaneity, signals between world lines | `simulation/relativity.py`: `simultaneous_reading`, `signals` |
| The scene's support | `simulation/relativity.py` |
| The data | `simulation/datasets/relativity.py`, `simulation/datasets/particles.py` |

### Literature

- L. Susskind and A. Friedman, Special Relativity and Classical Field Theory (The Theoretical Minimum, Stanford
  Continuing Studies): lecture 1, the Lorentz transformation. Lecture 2, velocities and 4-vectors. Lecture 3,
  relativistic laws of motion.
- MIT 8.033 (Relativity), lecture notes: the Lorentz transformation, 4-momentum.
- E. F. Taylor and J. A. Wheeler, Spacetime Physics (2nd edition, 1992), chapters 1 to 8.
- W. Rindler, Relativity: Special, General and Cosmological (2006), section 3.8.
- A. Einstein, "Zur Elektrodynamik bewegter Körper", Ann. Phys. 17, 891 (1905), and "Ist die
  Trägheit eines Körpers von seinem Energieinhalt abhängig?", Ann. Phys. 18, 639 (1905).
- H. P. Robertson, "Postulate versus observation in the special theory of relativity", Rev.
  Mod. Phys. 21, 378 (1949).
- M. Born, Ann. Phys. 30, 1 (1909), on rigidity in relativity; G. Herglotz and F. Noether (1910),
  the rigid body's freedom of one world line, as Born's successors give it (not read here).
- P.-S. Laplace, Traité de mécanique céleste, Tome IV (1805), Livre X, ch. VII, no. 22, pp. 325-326
  (read in the scan: the GRAVITY_SPEED dataset, LAPLACE_1805).
- O. Heaviside, Phil. Mag. 27, 324 (1889), the field of a charge in uniform motion (as Tier 11c's
  notes give it).
- S. Carlip, "Aberration and the speed of gravity", Phys. Lett. A 267, 81 (2000), arXiv
  gr-qc/9909087 (read in the arXiv copy).
- A. S. Eddington, Space, Time and Gravitation (Cambridge, 1920), the couple of two bodies
  pulled toward each other's retarded places (not read here).
- A. P. Lightman, W. H. Press, R.

  H. Price and S. A. Teukolsky, Problem Book in Relativity and Gravitation (Princeton, 1975), problem 12.4 (as Carlip
  cites it).
- B. P. Abbott et al., "GW170817 and GRB 170817A", Astrophys. J. Lett. 848, L13 (2017), section
  4.1, eq. (1) (read in the arXiv copy, 1710.05834; the GRAVITY_SPEED dataset).
- D. R. Lide (ed.), CRC Handbook of Chemistry and Physics, "Speed of sound in various media",
  the row 'Steel, mild' and its bar column V_ext (the SOUND dataset, read as $5200 \pm 50$ m/s).
