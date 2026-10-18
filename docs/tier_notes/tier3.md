# Tier 3: work, energy and power

A car that hits a wall at 100 km/h is wrecked as badly as one dropped from 39.29 m, the height of a thirteen-storey building; at 200 km/h it is wrecked as badly as one dropped from 157.15 m, four times as high. Tier 2 can follow either fall step by step and find the speed at the ground. It has no quantity that is the same at the top as at the bottom, no reason why the speed counts twice, and no way to answer without first working out when the car lands. Tier 3 supplies that quantity. A force that moves a body does *work* on it; a moving body carries *kinetic energy*; a body in a field has *potential energy*, which depends on where it is. The work done on a body is the kinetic energy it gains: that is Newton's second law, summed along the path. That kinetic plus potential energy stays the same is a different claim and a deeper one. It holds because the laws of motion are the same at every moment, and the sandbox can break that symmetry: switch the Earth's pull on halfway up a ball's climb, and the ball comes back faster than it was thrown.

Tier 3 adds no force and moves nothing in a new way. Energy is read from the scene after its steps and used by nothing (A3.5, A3.9): a diagnostic, and a law to check the simulation against.

## Terms

The terms of Tiers 0 to 2 hold unchanged: *the simulation*, a step of length *dt*, *the calculator*, a range and two ranges that *agree*, *the declared error*, *a watch*, its event and *its window*, *validated*, *a body with a mass*, a named force and a pair. *Work* is a force dotted with the displacement it acts over, in joules. *Kinetic energy* is ½ m v · v; *potential energy* is the work a field would do on a body moving from where it is to a reference place; *mechanical energy* is their sum. *Power* is work per second, in watts. A force is *conservative* when its work between two places is the same along every path. *The work account*, in the sandbox's Energy tab, sets the work each force has done beside the kinetic energy its body has gained. *The Laws table*, in the Environment panel, reads the system's energy, momentum and angular momentum after every step against their values when the present stretch began, and says whether each is kept.

## 1. The work–energy theorem: the second law, summed along the path

A body of mass m moves from $x_0$ to $x_1$ while the net force F acts on it. The work the force does is the sum, along the path, of the force dotted with each small displacement, and it equals the kinetic energy the body gains:

$$ W = \int  F \cdot  \mathrm{d}x = \frac{1}{2} m v_1 \cdot  v_1 - \frac{1}{2} m v_0 \cdot  v_0. $$ {#eq:work-energy}

### Why it must be so

The theorem is the second law, dotted with the velocity and added up over the motion. Dot $F = m a$ with v:

$$ F \cdot  v = m (\mathrm{d}v/\mathrm{d}t) \cdot  v = d(\frac{1}{2} m v \cdot  v)/\mathrm{d}t. $$ {#eq:net-power}

The right side is the rate the kinetic energy $K = \frac{1}{2} m v \cdot  v$ changes, since $d(v \cdot  v)/\mathrm{d}t = 2 v \cdot  \mathrm{d}v/\mathrm{d}t$. The left side, F · v, is the rate the force does work: over a time dt the body moves $\mathrm{d}x = v \mathrm{d}t$, and the force does $F \cdot  \mathrm{d}x = F \cdot  v \mathrm{d}t$. Adding up over the motion from $t_0$ to $t_1$ gives {{ref:eq:work-energy}}. The dot product picks out the part of the force along the motion. A force at right angles to the velocity does no work at that moment: it turns the motion and leaves the speed as it was. [Work done by a sideways push](preset:SIDEWAYS_WORK) shows it: a 2 N push across a 1 kg probe gliding at 10 m/s does 50 J in 5 s, 2 N over the 25 m the probe moves along the push, while the probe travels 55.9 m in all.

### The numbers

[Work on a pushed block](preset:BLOCK_WORK), the spec's third scenario: 5 N on a 1 kg block for 2 s moves it 10 m, so the push does $5 \mathrm{N} \times  10 \mathrm{m} = 50 \mathrm{J}$, and the block reaches $10 \mathrm{m}/\mathrm{s}, \frac{1}{2} \times  1 \mathrm{kg} \times  (10 \mathrm{m}/\mathrm{s})^2 = 50 \mathrm{J}$. The run's work is 49.75 J at its nominal value, with a range that holds 50 J: forward Euler moves the block at the velocity each step begins with, so it lags the calculator by ½ a t dt and the work counted from its displacement is short by F × ½ a t dt, an error it declares (A1.7, A3.10). [A crash as a fall](preset:CRASH_AS_A_FALL) answers the opening question in the Earth's real pull. A car falling from rest gains the kinetic energy $\frac{1}{2} m v^2$ that the pull's work gives it, m g h near the ground, so $v^2 = 2 g h$. With $g = 9.82022 \mathrm{m}/\mathrm{s}^2$ at the ground, 100 km/h, 27.7778 m/s, needs $h = 39.287 \mathrm{m}$; 200 km/h needs 157.146 m, four times as high. In the scene the cars, dropped from 39.29 m and 157.15 m, reach the ground at 2.828772 s and 5.657469 s, both landings validated, with the 578 751 J and 2 314 815 J of potential energy they started with. The time of the fall, $\sqrt{2h/g}$, doubles while the height quadruples: energy answers "how fast at the bottom" without the time. {{ref:fig:speed-twice}} draws both falls.

::: figure speed-twice
{{svg:tier3.speed_counts_twice}}
The speed counts twice, from a run of $\mathrm{CRASH}_{\mathrm{AS}}_A_{\mathrm{FALL}}$ in the Earth's real pull. Each car's $v^2$ against the height it has fallen, read every 0.1 s until it reaches the ground: the first car as rings, the second as dots. Their ranges, under 0.06 m and $0.002 \mathrm{m}^2/s^2$, are smaller than the marks. Both runs lie on one line through the origin, $v^2 = 2 g h$, whose slope is twice the pull at the ground, $9.820223 \mathrm{m}/\mathrm{s}^2$: the first car ends at 39.29 m with $v^2 = 771.7 \mathrm{m}^2/s^2 (100 \mathrm{km}/h)$, the second at 157.15 m with four times as much (200 km/h).
:::

### Seen from a train

Kinetic energy depends on the frame it is measured in, and so does work. [Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN) gives two 2 kg balls the same 100 N push for 0.2 s, one thrown on a platform and one on a train running at 30 m/s. Each ball gains 10 m/s. The platform's ball moves 1 m during the push, so the push does 100 J on it, and it gains $\frac{1}{2} \times  2 \times  10^2 = 100 \mathrm{J}$. The train's ball moves $30 \times  0.2 + 1 = 7 \mathrm{m}$ during the same push, so the push does 700 J, and it gains $\frac{1}{2} \times  2 \times  (40^2 - 30^2) = 700 \mathrm{J}$. The theorem holds in both cases, with two different amounts. In a frame moving at the steady velocity u, every velocity is v − u, and the work and the kinetic energy gained both change by the same amount:

$$ W' = W - u \cdot  \Delta{}p, \Delta{}K' = \Delta{}K - u \cdot  \Delta{}p, $$ {#eq:work-frames}

where $\Delta{}p = \int  F \mathrm{d}t$ is the change of the ball's mass times its velocity, 20 kg m/s here (Tier 4 names it momentum). So $u \cdot  \Delta{}p = 30 \mathrm{m}/\mathrm{s} \times  20 \mathrm{kg} \mathrm{m}/\mathrm{s} = 600 \mathrm{J}$: the train's ball, seen from the train, gains 100 J. The 600 J comes from the train. The thrower stands on it, the ball pushes back on the thrower's hand with 100 N, and the floor takes that push; the train, 40 t, moves 6 m forward against it during the throw and gives up 599.995 J. The pair of forces between ball and train does $700 - 599.995 = 100.005 \mathrm{J}$ in all, the same in every frame: a pair's work depends only on how far its two bodies move relative to each other. {{ref:fig:frames}} sets out the accounts.

::: figure frames
{{svg:tier3.work_in_two_frames}}
One push, two works, from a run of $\mathrm{WORK}_{\mathrm{SEEN}}_{\mathrm{FROM}}_A_{\mathrm{TRAIN}}$. Left: the kinetic energy of each ball against time, the platform's (solid) from 0 to 100 J and the train's (dashed) from 900 to 1600 J, gained during the 0.2 s of the push. Right: the work account at 1 s for each body, the work the hand did (bar, with its range) beside the kinetic energy gained (ring): 99.5 ± 0.5 J against 100 J, 699.5 ± 0.5 J against 700 J, and −599.995 J on the train against −599.995 J.
:::

::: figure frames-applet
{{applet:tier3.work_frames}}
Work in a frame of your choice. A 100 N push acts for 0.2 s on a 2 kg ball at rest on a train; choose the train's speed seen from where you stand. The work done, F times the displacement during the push, and the kinetic energy gained are worked out with their ranges by the port of the engine's arithmetic: they change with the frame, by $u \cdot  \Delta{}p$, and they always agree.
:::

### Where it holds

The theorem holds for a point body in an inertial frame, whatever the forces. A body with parts that move relative to one another needs more. A skater who pushes off a wall gains kinetic energy, yet the wall's force acts at a hand that does not move while it pushes, and does no work: the energy comes from the skater's muscles, an internal energy that Tier 12 counts. For the centre of mass the theorem still holds in the form

$$
F \cdot  \Delta{}x_\mathrm{cm} = \Delta (\frac{1}{2} M v_\mathrm{cm} \cdot  v_\mathrm{cm}),
$$

with M the total mass. A rigid body that turns carries $\frac{1}{2} I \omega^2$ besides (Tier 6, A6.12). And ½ m v · v is the kinetic energy of speeds far below c: Tier 13b's $(\gamma  - 1) m c^2$ expands as $\frac{1}{2} m v^2 (1 + \frac{3}{4} v^2/c^2 + \ldots), a$ correction of $7.5 \times  10^{-9}$ at the Earth's orbital speed of 30 km/s.

## 2. Potential energy: work that depends only on where the path ends

A ball dropped from 20 m and a ball thrown level from 20 m travel different paths, and the weight does the same work on both. In a uniform field g, the weight m g is constant, so its work over any path from $x_0$ to $x_1$ is $m g \cdot  (x_1 - x_0)$: with g pointing down, $-m g \Delta{}y$, the drop times the weight, whatever the path. Work that depends only on the ends of the path can be written as the loss of a *potential energy*, a function of place alone:

$$ U(x) = -m g \cdot  (x - x_{\mathrm{ref}}), W = U(x_0) - U(x_1), $$ {#eq:potential}

zero at a reference place $x_{\mathrm{ref}}$, chosen once (A3.4, A3.8); for g pointing down, $U = m g h$ at a height h above it. With {{ref:eq:work-energy}}, when such forces alone act, the kinetic energy gained is the potential energy lost, and their sum, the *mechanical energy*, stays the same:

$$ \frac{1}{2} m v_1 \cdot  v_1 + U(x_1) = \frac{1}{2} m v_0 \cdot  v_0 + U(x_0). $$ {#eq:energy-kept}

### Why it must be so

For the uniform field the reason is the dot product: the work of a constant force is the force dotted with the total displacement, and the displacement depends on the ends alone. For a field in general the reason is an argument Richard Feynman gives (*The Feynman Lectures on Physics*, Vol. I, Chapter 4): if raising one weight by lowering another could, by some clever machine and some path, end with more raised than lowered, the machine run over and over would lift weights for nothing, a perpetual motion that no one has built. A force without such machines is one whose work round every closed path is zero, so that its work from $x_0$ to $x_1$ is one number, the difference of a potential energy, and the force is minus its gradient, $F = -\nabla{}U$. In the engine a field's force is written either way (A5.12), and the gradient is worked out exactly by dual numbers (Tier 5). [The weight's work, by two paths](preset:WORK_BY_WEIGHT) drops a 2 kg ball 20 m in the Earth's real pull and throws another level from the same height. The weight does 392.913 ± 0.39 J on each, holding the potential energy lost, $m G M (1/R - 1/(R + h)) = 392.8077 \mathrm{J}$; the two works differ by 0.6 mJ, since 20 m along the Earth's ground curves down by $x^2/2R = 32$ µm. [Energy of a ball thrown up](preset:THROWN_UP_ENERGY) turns its 108.045 J of kinetic energy into potential energy at the top, 108.117 ± 0.14 J at 1.497 s, and back again; [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION) throws three balls from a cliff at one speed in three directions, and all three land at one speed.

### What breaks without it

A force whose work round a loop is not zero keeps no mechanical energy, since there is no potential energy to keep it with. The engine has one, and the sandbox makes it: Tier 5's gravitation, given as a force law in taxicab space, where a distance is $|\Delta{}x| + |\Delta{}y|. [A$ taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE) pulls a moon toward its planet along the line between them with $G M m/r^2, r$ measured by taxi. Along a diagonal that pull is weaker than along an axis at the same straight distance, so it does work round a closed loop: its curl, computed where the moon is, is not zero (A5.19). The Laws table reads energy *changes, as the environment allows*, with the curl as its reason: the energy reading falls from −1.43021 J to −2.352 J in the first 2 s. Friction is the everyday case: it does negative work on every path, more on a longer one (Tier 8). Other universes whose laws keep no energy are run by `scene.bend`, one assumption at a time (`docs/UNIVERSES.md`): in Tier 4's $\mathrm{MOMENTUM}_{\mathrm{FROM}}_{\mathrm{NOWHERE}} a$ collision that makes momentum gains energy seen from the table and loses it seen from a moving frame.

### Where it holds

m g h is the potential energy of a uniform field, and no pull in nature is uniform. The planet's pull at a distance r from its centre has the potential energy −G M m/r, and taken from the ground, $r = R$, to a height h,

$$ U(h) = G M m (1/R - 1/(R + h)) = m g h/(1 + h/R), $$ {#eq:planet-potential}

with $g = G M/R^2$. The uniform field's m g h is the first term of this in h/R, and too large by the fraction h/R: $2.5 \times  10^{-5}$ at 157.15 m, where the car of $\mathrm{CRASH}_{\mathrm{AS}}_A_{\mathrm{FALL}}$ has 2 314 815 J of potential energy against the 2 314 872 J of m g h with the ground's $g, 9.820223 \mathrm{m}/\mathrm{s}^2$: 57 J less. Near the ground the scene uses the planet's pull, `scene.set_planet("earth")` (A5.27).

## 3. Energy is kept because the laws do not change with time

Emmy Noether proved in 1918 that each continuous symmetry of the laws of motion keeps a quantity. A law the same at every moment keeps energy; a law the same at every place keeps momentum (Tier 4); a law the same in every direction keeps angular momentum (Tier 5). For one body in a field whose potential energy $U(x, t)$ may change with time, the mechanical energy $E = \frac{1}{2} m v \cdot  v + U$ changes at the rate

$$ \mathrm{d}E/\mathrm{d}t = v \cdot  (m a + \nabla{}U) + \partial{}U/\partial{}t = \partial{}U/\partial{}t, $$ {#eq:noether}

since the second law with $F = -\nabla{}U$ makes $m a + \nabla{}U$ zero. The energy changes only where the potential energy at the body's place changes with the clock, and it is kept exactly when the law does not depend on the time.

The Earth's pull in every scene of this tier is the planet's real pull, $9.82022 \mathrm{m}/\mathrm{s}^2$ at the ground from the Earth's measured G M and mean radius; Tier 2, Section 5, tells how g is measured, from Bessel's seconds pendulum to the absolute gravimeter.

### Why it must be so

Suppose the Earth's pull were weaker on Mondays. Pump water up a hill on a Monday, when it weighs less, and let it run down through a turbine on a Tuesday, when it weighs more: each week the turbine yields more work than the pump took. A law that changes with the clock is a source of energy, and a law that does not is none. Conservation of energy is the statement that the laws keep no calendar.

### What breaks without it

[The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT) changes the law at one moment. A 1 kg ball is thrown up at 10 m/s with the Earth's pull switched off, and climbs at a steady 10 m/s with 50 J of kinetic energy. At 1 s, 10 m up, the pull comes on (A5.15): the place 10 m up, whose potential energy was zero, now has $m \phi  = 98.2021 \mathrm{J}$, and $\partial{}U/\partial{}t$ is a jump of 98.2021 J at the ball. The ball tops out at 15.0915 m at 2.018310 s and passes its starting height at 3.771471 s moving at 17.2164 m/s, with $\frac{1}{2} \times  1 \times  17.2164^2 = 148.202 \mathrm{J}$ of kinetic energy: 98.2 J more than it was thrown with. Both events are validated. The work–energy theorem holds throughout: the work account reads 98.33 ± 0.27 J done by the weight, which acted only after 1 s, against 98.46 J of kinetic energy gained, and the two agree. The Laws table judges energy over each stretch in which the environment stays the same (A5.16), so it reads energy kept before the switch and kept after it, and marks the account opened anew at 1 s, "when the environment changed": the energy of one law and the energy of the other are two different sums, and nothing joins them. The Energy graph counts every recorded step by the law in force now, and shows what the switch did: the mechanical energy climbs from 50 J to 148.2 J over the first second, while the ball rose through places whose potential energy the old law did not count, and stays level from then on. {{ref:fig:switch}} draws the flight.

::: figure switch
{{svg:tier3.pull_switched_on}}
The law changed at 1 s, from a run of $\mathrm{PULL}_{\mathrm{SWITCHED}}_{\mathrm{ON}}_{\mathrm{MID}}_{\mathrm{FLIGHT}}$. Left: the ball's speed against its height, read every 0.05 s. Up at a steady 10 m/s with no pull (dashed); after 1 s it slows to rest at 15.09 m, and comes down along a curve that reaches 17.22 m/s at its starting height. At one height, two speeds. Right: the mechanical energy counted by the law in force at the end, against time, with its range: 50 J at the throw, 148.2 J from 1 s on.
:::

::: figure switch-applet
{{applet:tier3.pull_switched_on}}
Choose the moment the pull comes on and the speed of the throw. The ball climbs at its throw speed until then; from then on its mechanical energy is kept, and it returns to its starting height at $\sqrt{v_0^2 + 2 g v_0 t_{\mathrm{on}}}$, worked with its range by the port of the engine's arithmetic, the pull taken as uniform at the ground's $9.82022 \mathrm{m}/\mathrm{s}^2$ over these 15 m (it varies by $3.1 \times  10^{-6}$ of itself per metre). Only a pull on from the start returns the ball at the speed it was thrown.
:::

### Where it holds

In the engine the environment is the same through each stretch of a run, and the Laws table checks energy over each (A5.16). The integrator must respect the symmetry too. Forward Euler moves a body at the velocity each step begins with, and run backward it does not retrace its path; under a constant pull its energy climbs by $\frac{1}{2} m g^2 t \mathrm{d}t, 48.02 \mathrm{J}$ in 10 s at dt = 0.1 s ([Euler's energy drift](preset:EULER_ENERGY_DRIFT), {{ref:fig:drift}}). That is this tier's trigger to leave, and Tier 5's symplectic integrators answer it. In nature, energy is kept wherever the laws keep no calendar, once every store of it is counted: heat (Tier 12, Joule's paddle wheel), the energy that is mass (Tier $13b, E = m c^2)$, and the energy of fields. The last matters wherever a force crosses a distance at a finite speed. The engine's forces act at once (the spec's A5): a pair's two forces in one step (A2.15), gravitation between bodies at once (Tier 5). In nature gravity travels at the speed of light (GW170817 bounds the difference to parts in $10^{15}$, Tier 2), and a pair of stars in orbit sends energy away in gravitational waves: the binary pulsar PSR B1913+16, found by Hulse and Taylor in 1974, spirals inward as general relativity predicts for that loss. The energy of the bodies alone is then not kept; the bodies' and the field's together is. Tier 11c shows the same for electric charges, whose field carries energy at c.

::: figure drift
{{svg:tier3.energy_drift}}
Forward Euler breaks the symmetry its law keeps, from a run of $\mathrm{EULER}_{\mathrm{ENERGY}}_{\mathrm{DRIFT}}$: a 1 kg ball falling from 490 m, stepped every 0.1 s. Its mechanical energy less the 4802 J it started with, against time, with its range shaded, beside ½ m g² t dt (dashed), which it follows step for step to 48.02 J at 10 s. The range reaches down to zero at every step: the engine declares the drift it makes, and its energy still holds the start.
:::

### m v and $m v^2$: the clay that told them apart

Leibniz's *Brevis demonstratio* of 1686 (Reference, *Perpetual motion, and why the potential energy of a weight is m g h*) set two measures of a motion against each other: Descartes's quantity of motion, m v, and Leibniz's living force, $m v^2$. The argument was settled at the bench by Willem 's Gravesande, in Leiden around 1722, and Émilie du Châtelet told his experiment in her *Institutions de physique* ([1740, Chapter XXI, §584, pp. 441–442](https://archive.org/details/institutionsdeph00duch)). In Mariotte's machine, a frame for letting balls fall or swing onto a target, he fixed a ball of potter's clay and struck it in turn with two copper balls: one of mass 3 at speed 1, one of mass 1 at speed 3, in units of his choosing. The two carry the same quantity of motion, $3 \times  1 = 1 \times  3$. The dent made by the light, fast ball "fut toujours beaucoup plus grand", was always much larger, than the dent of the heavy, slow one. Their living forces are $1 \times  3^2 = 9$ and $3 \times  1^2 = 3$, and the clay, which a ball deforms by pushing through it, measures the work the ball can do before it stops: by the work–energy theorem {{ref:eq:work-energy}}, $\frac{1}{2} m v^2$.

He then hung the clay ball free on a thread and let the two copper balls strike it at the same moment from opposite sides. The clay ball did not move, and the two copper balls stopped in it, "également enfoncées", equally sunk. Here the quantity of motion decides: $3 \times  1 - 1 \times  3 = 0$, so the three bodies together have none before and none after. Each measure was right about its own question. m v, momentum, says what motion a collision leaves, and Tier 4 makes it a law; $\frac{1}{2} m v^2$, the kinetic energy, says how much work a moving body can do, and this tier makes it a law. Du Châtelet prints no depths and no uncertainty, so the experiment enters no comparison here; its result is the pattern, "beaucoup plus grand" against "également". In modern form: the depth of a dent in a plastic target grows with $\frac{1}{2} m v^2$ at equal m v, and the momenta of bodies that stop together sum to zero.

### Joule's paddle wheel: energy kept when heat is counted

A body that strikes clay stops, and its $\frac{1}{2} m v^2$ seems lost. James Joule measured where it goes ([*Philosophical Transactions* 140, 61–82, 1850](https://doi.org/10.1098/rstl.1850.0004), read in the scan at <https://archive.org/details/philtrans00608634>). His question: does a given amount of work always make the same amount of heat?

The setup: a brass paddle-wheel turning in a copper vessel of water, with fixed vanes inside to stop the water turning with it, so that the paddles churned the water and warmed it by friction. Two leaden weights of about 29 lb each, hung by strings from wooden rollers, drove the wheel's axis as they fell. A wooden screen kept the experimenter's own warmth from the vessel. The procedure, in his words: the weights fell "about 63 inches" to the flagged floor of his laboratory; "the roller was then removed to the stand, the weights wound up again, and the friction renewed. After this had been repeated twenty times, the experiment was concluded with another observation of the temperature." Each experiment was paired with a trial of the same length with the apparatus at rest, to measure what the room's air gave or took.

The means of the first series, the friction of water, as recorded: the weights with their strings 203 066 and 203 086 grains, less 2837 grains for the friction of the pulleys and the string, 403 315 grains pulling; the mean total fall 1260.248 inches, less 0.152 inch for the speed the weights still had on landing, 2.42 inches per second; the work, 6050.186 foot-pounds, plus 16.928 for the string's stretch, 6067.114 foot-pounds; the heat, 0.563209 °F in the water and the vessel's equivalent in water, 97 470.2 grains, "1° Fahr. in 7.842299 lbs. of water". Their ratio is $6067.114/7.842299 = 773.64$ foot-pounds for 1 °F in a pound of water, weighed in air.

The reduction: the work is the weights' m g h, which this tier proves equal to the kinetic energy they would have gained falling freely, less the small $\frac{1}{2} m v^2$ they kept on landing, which Joule subtracted as a height, $v^2/2\mathrm{g}$. The paddles turned that work into motion of the water, and the water's friction turned it into heat. Reduced to water weighed in vacuo, his summary table gives 772.692 foot-pounds for the water series, and he concluded that "the quantity of heat capable of increasing the temperature of a pound of water (weighed in vacuo, and taken at between 55° and 60°) by 1° Fahr., requires for its evolution the expenditure of a mechanical force represented by the fall of 772 lbs. through the space of one foot." He judged it "slightly in excess", since the paddles also made some vibration and sound, and gave no uncertainty.

In SI units: 772.692 ft lbf

$$
= 772.692 \times  1.355 818 \mathrm{J} = 1047.6 \mathrm{J},
$$

and a pound of water warmed by 1 °F is 453.592 37 g warmed by 5/9 K, 251.996 g K, so Joule's figure is $1047.6 \mathrm{J} / 251.996 g K = 4.157 \mathrm{J}/(g K)$. Water's specific heat near 14 °C, the middle of his 55° to 60 °F, is about 4.186 J/(g K), so Joule is 0.7% low. His five series, of water, mercury and cast iron, ran from 772.692 to 776.045 foot-pounds in vacuo, a spread of 0.4%, smaller than that gap; he gave no uncertainty, so the comparison stays undecided (`docs/DATA.md`). In modern form: heat is energy, the joule its unit, and the energy of {{ref:eq:noether}} is kept once the water's heat is counted with the weights' m g h. Tier 12 counts it.

## 4. Power: the rate of doing work

The rate a force does work on a body is its *power*,

$$ P = F \cdot  v, $$ {#eq:power}

in watts, joules per second (A3.6). By {{ref:eq:net-power}}, the net force's power is the rate the kinetic energy grows. A constant force on a body that speeds up does work ever faster: [A car's power](preset:CAR_POWER) drives a 1000 kg car with 2000 N, and at 20 m/s the force delivers $2000 \mathrm{N} \times  20 \mathrm{m}/\mathrm{s} = 40$ kW, having done 200 kJ in 10 s. The same work can be done fast or slow: [One work, two powers](preset:SAME_WORK_TWO_RATES) does 50 J with 5 N over 2 s and with 20 N over 0.5 s, at a quarter and at four times the power. The weight's power on a falling body is m g v: zero at the top of a throw, where the velocity is level, and growing as the body falls.

## 5. Where energy runs out at this tier

Two billiard balls, the trigger Tier 2 could not handle, show the limit. A 0.17 kg ball at 2 m/s strikes an identical ball at rest. If the collision keeps kinetic energy, $\frac{1}{2} m (2 \mathrm{m}/\mathrm{s})^2 = \frac{1}{2} m v_1^2 + \frac{1}{2} m v_2^2$: one equation for two unknown velocities, satisfied by the first ball stopping and the second leaving at 2 m/s, and equally by the first passing through at 2 m/s and the second staying put, which is what Tier 2 shows. Energy cannot pick between them. A second law is needed, the one Tier 4 earns from the symmetry of space: momentum.

- Euler's drift. Forward Euler does not keep a falling ball's energy: the measured drift is the trigger to leave (*The trigger to leave*), cured by Tier 5's symplectic integrators.
- Every surface is frictionless: Tier 8. Heat enters only through the bath of the re-opening for Joule (section 6, A3.12); temperature as the motion of molecules is Tier 12's.
- Interactions act at once. Energy passes between bodies instantly; the field that carries it at a finite speed is Tier 11c's.
- Bodies are points. A body's turning carries energy from Tier 6 on; its internal energy, Tier 12's.
- Speeds far below $c. \frac{1}{2} m v^2$ is the low-speed limit of Tier 13b's kinetic energy.

## 6. Joule's paddle-wheel: work that becomes heat

A sliding block stops and a pendulum dies down: mechanical energy is lost. Whether it is destroyed or turned into something else is a question of measurement, and James Prescott Joule answered it in the paper to the Royal Society he dated at Oak Field, Manchester, on 4 June 1849.

### The experiment as Joule made it

Two leaden weights of about 29 lb each hung from strings wound on wooden rollers. As they fell, about 63 inches, they turned a brass paddle-wheel with eight sets of arms revolving between four sets of fixed vanes in a copper vessel of water. The vanes kept the water from turning with the paddles, so the weights' work went into churning it, and the churning held the weights to a steady 2.42 inches a second. At the floor the weights were wound up again and let fall again: twenty falls made one experiment. Joule read the water's temperature before and after, and ran a trial of the same length with the weights at rest to measure what the vessel gained or lost to the room. From the fall he took away the work lost to the friction of the rollers and the energy the weights still had at the floor. In the mean of his experiments on water the corrected work was 6067.114 foot-pounds, and the water, with the vessel and paddle counted as the weight of water that takes the same heat, 97470.2 grains, rose 0.563209 °F (Phil. Trans. 140, 1850, pp. 64 to 70). Divided out, a pound of water warmed 1 °F by 773.640 foot-pounds, or 772.692 when the weighings in air are reduced to a vacuum. He repeated the measure with mercury, twice, and with two cast-iron rings rubbed together under mercury, twice; his Table IX gives the five in-vacuo values 772.692, 772.814, 775.352, 776.045 and 773.930, and he chose the first.

He printed no uncertainty. The five values measure one equivalent, so their scatter about their mean, 1.4995 ft lb about 774.1666 with four degrees of freedom, is the $\sigma$ of repeated determinations (`docs/DATA.md`, rule 2), 0.19 % of the value. It measures how well the method reproduced, and an error all five shared, in the thermometers' scale above all, passes through it unseen.

### The law and its derivation

A bath that is closed, takes in heat Q and does no work changes its internal energy by Q, the first law: $\mathrm{d}U = \mathrm{d}Q$. While its heat capacity $C = \Sigma  m_i c_i$ stays constant over the rise, $U = C T$ up to a constant, and

$$
\Delta{}T = Q / C. (A3.12)
$$

The weights' heat follows from Tier 3's own law. The drag of the paddles is a force against the motion, −b v; once it balances the weight, $b v = m g$, the speed holds and the kinetic energy stops changing, so the work–energy theorem gives the drag's work as the negative of the weight's. Over a fall of h from rest to a steady speed v, the weight does m g h, the weights keep $\frac{1}{2} m v^2$, and the rest, $m g h - \frac{1}{2} m v^2$, is the heat the drag makes. It is Joule's corrected work, since he took the $\frac{1}{2} m v^2$ away. The drag's heat is Tier 9's account (A9.18); the bath and its rise are Tier 3's first re-opening (A3.12, A3.13).

Joule's units come first. His foot-pound is a pound's weight at Oak Field, Manchester, raised a foot: $0.3048 \mathrm{m} \times  0.45359237 \mathrm{kg} \times  9.81374 \mathrm{m}/\mathrm{s}^2$, the normal gravity of GRS80 at 53.45° N, 1.356798 J. Twenty falls' 6067.114 ft lb are 8231.85 J. The water's 97470.2 grains are 6.31596 kg as weighed in air, 6.32371 kg after Joule's own reduction to a vacuum $(773.640/772.692 = 1.0012269)$. Water's specific heat at 59 °F is the British thermal unit over a pound and 5/9 K, 1054.80 J/(0.45359237 kg × 5/9 K) = 4185.78 J/(kg K) (NIST SP 811), so the bath's C is 26469.7 J/K, and the rise

$$
\Delta{}T = 8231.85 \mathrm{J} / 26469.7 \mathrm{J}/\mathrm{K} = 0.310993 \mathrm{K} = 0.559787 \circ{}F,
$$

$3.14\sigma$ below Joule's 0.563209 °F.

Caloric's prediction follows from its own law. In the caloric theory heat is a substance, neither made nor destroyed, and a body's temperature measures the caloric it holds over its capacity for it: $T = Q_c / C$. Friction's heat was caloric pressed out of a body whose capacity for heat the rubbing had lowered, as a cannon's borings were held to hold less than the solid metal. Joule's vessel is closed, and he measured its exchange with the room and took it away, so no caloric enters: $Q_c$ is constant. Stirring leaves the water the same water, at the same capacity C. With $Q_c$ and C both unchanged, $\Delta{}T = \Delta (Q_c / C) = 0$: caloric has no source for the rise, whatever the work done.

### The run

[Joule's paddle-wheel, 1849](preset:JOULES_PADDLE) holds one body for the weights less the rollers' friction, the 26.1954 kg whose fall of 63 in in the Earth's pull at the floor, $9.82022 \mathrm{m}/\mathrm{s}^2$, less $\frac{1}{2} (0.061468 \mathrm{m}/\mathrm{s})^2$, does one fall's corrected 411.593 J; two weights of about 29 lb are 26.3 kg. The paddles are a drag of 4185.01 kg/s, m g over 2.42 in/s, which brings the weights to their steady speed in $m/b = 6.26 \mathrm{ms}$, twelve steps of 0.5 ms. The weights reach the floor at 26.0392 ± 0.00025 s with 411.602 ± 0.081 J of heat made, the calculator's 411.593 J and 0.0030 J for the 11.6 µm they fall past the floor before the step that notices it; the ledger of heat and mechanical energy is kept. The bath rises 0.0155499 K a fall. Twenty falls give $0.559797 \pm  0.00011 \circ{}F, 3.13\sigma$ below Joule's, and every value the run's range allows lies beyond $3.03\sigma$: the verdict, statistical, is tension, the calculator's $3.14\sigma$. The step sets how far past the floor the weights go before the watch stops the run. At 1 ms they go 42 µm, 0.011 J a fall, and the twenty falls' 0.559816 ± 0.00012 °F reach down to $2.996\sigma$, across into agreement by $0.004\sigma$; at 0.25 ms the twenty falls give 0.559793 ± 0.00010 °F, the low edge $3.04\sigma$. From 0.5 ms down the verdict no longer depends on the step. Caloric predicts no rise, $516\sigma$ away: it disagrees.

::: figure joule-paddle
{{svg:tier3.joule_paddle}}
Joule's paddle-wheel, from a run of $\mathrm{JOULES}_{\mathrm{PADDLE}}$: one fall's energy against time, read at 60 moments from the start to the floor. The weights' potential energy above the floor (solid) falls in a straight line to zero; the heat the paddles have made in the water (solid) rises as its mirror image, 411.6 J at the floor; the weights' kinetic energy (dashed) stays at 0.0495 J throughout. The right-hand scale reads the heat as the water's rise over the bath's heat capacity, 15.55 mK at the floor.
:::

The figure draws one fall's energy along its path: the potential energy above the floor falls in a straight line at $m g v = 15.81 \mathrm{W}$, the heat in the water rises in its mirror image, the kinetic energy stays at 0.0495 J, and the right-hand scale reads the heat as the water's rise, 15.55 mK at the floor.

### What it shows, and its limits

The run reproduces Joule's rise to 0.60 %. The gap of three of his $\sigma$ is his own: read as the modern foot pound-force, with standard gravity in place of Manchester's, his work would leave a gap of $3.48\sigma$, the $3.5\sigma$ by which his 772.692 falls short of the modern 777.98 ft lb (the British thermal unit at 59 °F over the foot pound-force). A gap of three times the scatter says that his systematic error, most likely his thermometers', was larger than his scatter; the equivalent itself stands, and later measurements found it at the modern figure.

The bath is closed: no heat leaves it, as Joule's correction for the room left none to account for. Its heat capacity is constant: water's specific heat changes by about 0.3 % between 10 and 30 °C (IAPWS-95, as NIST's Chemistry WebBook gives it, a figure not re-read here), some $5 \times  10^{-5}$ of itself over a rise of 0.3 K. The paddles' drag is linear in the speed, which at a steady speed is no restriction, since only the balance $b v = m g$ enters; a real paddle's drag grows faster than the speed, and changes only the 6 ms the weights take to reach it. Oak Field's latitude, 53.45° N, is read from a map and untraced to a printed source; 0.1° moves the rise by $10^{-5}$ of itself.

The rest of these notes is reference: the scope, the mathematics, the physics worked in full, the simulation, the assumptions, the measured results, what was left out, the departures from the spec, the trigger to leave, the concepts and their code, and the literature.

## Reference

### Scope

#### In

Work as force dot displacement, $W = F \cdot  d$. Kinetic energy, ½ m v · v. The potential energy of a uniform field, $-m g \cdot  (x - x_{\mathrm{ref}}), m g h$ for a height h above the reference. The work–energy theorem. Conservation of mechanical energy, as a diagnostic computed after a step. Power, F · v. Joules and watts.

Forbidden at this tier (spec, Tier 3). Energy used to solve for a motion (Tier 10). Momentum (Tier 4). Any potential not known in closed form yet: springs (Tier 9), gravitation between bodies (Tier 5).

#### Trigger to leave

Forward Euler does not keep a falling ball's energy: the spec's own trigger, measured, and recorded as `tests/test_tier3_energy_drift.py` (see *The trigger to leave*).

### The mathematics

#### The dot product

Work needs a force dotted with a displacement, and Tier 1 closed with no product of two vectors (A1.6). The dot product therefore entered Tier 1's vectors as a logged re-opening (`tier1.md`, *Re-openings*, item 1): `Vector.dot` sums the products of the components, $\Sigma  a_ib_i$, each product's and each sum's rounding counted (A0.8), and multiplies the dimensions: newtons dotted with metres give $\mathrm{kg} \mathrm{m}^2/s^2 (A3.1). A$ test of three hundred random pairs holds the exact answer, in fractions, in every range.

#### Joules and watts

A joule is a newton metre, $\mathrm{kg} \mathrm{m}^2/s^2$, and a watt a joule per second, $\mathrm{kg} \mathrm{m}^2/s^3 (A3.7)$. The units algebra prints them as they are, `kg m^2/s^2` and `kg m^2/s^3`; the sandbox writes them J and W. Work, energy and power add only to their own kind: a joule and a watt cannot be added, nor a joule and a newton.

#### The formulas

- Work, $W = F \cdot  d$: only the part of the force along the displacement does work (A3.2).
- Kinetic energy, $K = \frac{1}{2} m v \cdot  v (A3.3)$.
- Potential energy in a uniform field $g, U = -m g \cdot  (x - x_{\mathrm{ref}})$, zero at a reference point $x_{\mathrm{ref}}$ chosen for it. With g pointing down, $U = m |g| h$ for a height h above the reference (A3.4). Only differences of U are physical.
- Power, $P = F \cdot  v (A3.6)$.
- Mechanical energy, $E = K + U$.

Each is the engine's arithmetic on quantities with ranges, so each energy carries its own range: a kinetic energy's from the velocity's, a potential energy's from the position's, which holds Euler's declared error.

#### The work–energy theorem, under a constant force

Under a constant force F on a mass m, from $x_0$ at $v_0$, the exact motion has $v = v_0 + (F/m)t$ and $x - x_0 = v_0t + \frac{1}{2}(F/m)t^2$. Then

$$
F \cdot  (x - x_0) = m v_0 \cdot  (F/m) t + \frac{1}{2} m |F/m|^2 t^2,
$$

and $\frac{1}{2} m v \cdot  v - \frac{1}{2} m v_0 \cdot  v_0$ is the same expression. The work done is the kinetic energy gained, exactly. Forward Euler's velocity is the exact one, but its position lags by ½ a t dt, so the work worked out from its displacement is short of the kinetic energy gained by exactly F · (½ a t dt). That is inside the range Euler declares for its position (A1.7), so the two agree within their ranges, which is what the readings check (A3.10).

#### Euler's energy drift

Dropped from rest at height h, forward Euler's height after n steps of dt, at $t = n \mathrm{d}t$, is h − ½ g t (t − dt). Its velocity, −g t, is exact. Its mechanical energy is then

$$
E_n = \frac{1}{2} m g^2 t^2 + m g (h - \frac{1}{2} g t^2 + \frac{1}{2} g t \mathrm{d}t) = m g h + \frac{1}{2} m g^2 t \mathrm{d}t.
$$

It climbs by $\frac{1}{2} m g^2 t \mathrm{d}t$, in proportion to the time and to the step, and it only rises. At $\mathrm{d}t = 0.1 \mathrm{s}, a 1 \mathrm{kg}$ ball gains 48.02 J in 10 s; at 0.001 s, 0.4802 J. The position's declared radius is ½ g t dt, so the potential energy's range is $m g \cdot  \frac{1}{2} g t \mathrm{d}t = \frac{1}{2} m g^2 t \mathrm{d}t$ wide each way: exactly the drift. The energy's range therefore always holds the m g h it started with, and the engine claims nothing it does not know. An integrator that keeps the energy itself would not need that admission; Tier 5 brings one.

### The physics

#### The work–energy theorem for any force

Section 1 gave the theorem from F · v = dK/dt, {{ref:eq:net-power}}. In full: for a body of fixed mass $m (A2.1), K = \frac{1}{2} m v \cdot  v$ has dK/

$$
\mathrm{d}t = \frac{1}{2} m (\mathrm{d}v/\mathrm{d}t \cdot  v + v \cdot  \mathrm{d}v/\mathrm{d}t) = m a \cdot  v,
$$

and the second law makes this F · v. Integrating from $t_0$ to $t_1$, with $\mathrm{d}x = v \mathrm{d}t$ along the path,

$$
K(t_1) - K(t_0) = \int  F \cdot  v \mathrm{d}t = \int  F \cdot  \mathrm{d}x.
$$

No property of the force entered: it may change with place, time or velocity, and the theorem holds. Under a constant force the integral is $F \cdot  (x_1 - x_0)$, the case the engine's work account counts stretch by stretch (A3.10).

#### Work and kinetic energy in two frames

A frame moving at the steady velocity u relative to an inertial frame is inertial too (Tier 2), and in it every velocity is $v' = v - u$. The kinetic energy there is

$$
K' = \frac{1}{2} m (v - u) \cdot  (v - u) = K - u \cdot  m v + \frac{1}{2} m u \cdot  u,
$$

so over any motion $\Delta{}K' = \Delta{}K - u \cdot  \Delta (m v)$. The work there is

$$
\int  F \cdot  v' \mathrm{d}t = \int  F \cdot  v \mathrm{d}t - u \cdot  \int  F \mathrm{d}t = W - u \cdot  \int  F \mathrm{d}t,
$$

and by the second law $\int  F \mathrm{d}t = \Delta (m v)$. Both sides of the theorem change by $u \cdot  \Delta (m v)$, {{ref:eq:work-frames}}, so the theorem holds in every inertial frame, with amounts that differ. For a pair of forces, +F on one body and −F on the other, the two changes are $u \cdot  \Delta{}p$ and $-u \cdot  \Delta{}p$, which cancel: the pair's total work, $F \cdot  (\Delta{}x_1 - \Delta{}x_2)$, depends on the bodies' relative displacement alone, the same in every frame. In $\mathrm{WORK}_{\mathrm{SEEN}}_{\mathrm{FROM}}_A_{\mathrm{TRAIN}}$ that total is

$$
100 \mathrm{N} \times  (7 \mathrm{m} - 5.99995 \mathrm{m}) = 100.005 \mathrm{J}.
$$

#### Conservative forces, paths and the curl

A force field $F(x)$ is conservative when its work from $x_0$ to $x_1$ is the same along every path; equivalently, its work round every closed path is zero. Then $U(x) = -\int  F \cdot  \mathrm{d}x$ from a reference place to x is a function of x alone, and $F = -\nabla{}U. A$ gradient's curl is zero, $\nabla  \times  \nabla{}U = 0$, so a force with a curl that is not zero somewhere is conservative nowhere around that place: by Stokes' theorem its work round a small loop there is its curl times the loop's area. The converse holds in a region where every loop can be shrunk to a point. The uniform field is conservative in every metric (A5.13): its work $m g \cdot  \Delta{}x$ depends on the ends alone. The planet's pull and gravitation between bodies are conservative in Euclidean space; in taxicab space a force law along the line between the bodies has a curl, $0.0104 \mathrm{s}^{-2}$ at (6, 8) m from $10^{12} \mathrm{kg} (A5.19)$, and keeps no energy.

#### The uniform field as the limit of the planet's pull

The planet's potential energy at a distance r from its centre is −G M m/r. Taken from the ground, $r = R$, to a height h, the difference is $G M m (1/R - 1/(R + h)) = G M m h/(R (R + h))$. With $g = G M/R^2$ this is

$$
m g h/(1 + h/R) = m g h (1 - h/R + h^2/R^2 - \ldots),
$$

{{ref:eq:planet-potential}}. The uniform field's m g h is the first term, too large by the fraction h/R to first order. For the Earth, $R = 6 371 008.8 \mathrm{m}$ and $g = G M/R^2 = 9.820223 \mathrm{m}/\mathrm{s}^2$, the fraction is $1.57 \times  10^{-7}$ per metre: over the 157.15 m of $\mathrm{CRASH}_{\mathrm{AS}}_A_{\mathrm{FALL}}, 2.47 \times  10^{-5}$ of $m g h = 2 314 872 \mathrm{J}$, which is 57 J, the difference between that and the scene's 2 314 815 J. The engine works the exact potential, GM (r − R)/(r R) per kilogram, written with G M once so its range carries G M's share alone (A5.27).

#### Noether's theorem for one body, and for many

For one body, {{ref:eq:noether}}. For n bodies with masses $m_k$ at places $x_k$ and a potential energy $U(x_1, \ldots, x_n, t)$ that holds every force among them and from outside, the mechanical energy $E = \Sigma  \frac{1}{2} m_k v_k \cdot  v_k + U$ changes at

$$
\mathrm{d}E/\mathrm{d}t = \Sigma_k v_k \cdot  (m_k a_k + \nabla_k U) + \partial{}U/\partial{}t = \partial{}U/\partial{}t,
$$

since the second law for body k, with $F_k = -\nabla_k U$, makes each bracket zero. The energy is kept exactly when U has no explicit time in it. In $\mathrm{PULL}_{\mathrm{SWITCHED}}_{\mathrm{ON}}_{\mathrm{MID}}_{\mathrm{FLIGHT}}, U(x, t)$ is zero for t < 1 s and $m \phi (x)$ after, so $\partial{}U/\partial{}t$ is a jump of $m \phi (x)$ at 1 s, and E jumps by $m \phi (10 \mathrm{m}) = 98.2021 \mathrm{J}$. Noether's theorem in its general form, for a Lagrangian $L(q, \dot{q}, t)$, says the energy function $\Sigma  \dot{q} \partial{}L/\partial \dot{q} - L$ changes at $-\partial{}L/\partial{}t$; it needs Tier 10's generalised coordinates. The one-body and many-body forms above need only the second law.

#### Perpetual motion, and why the potential energy of a weight is m g h

Feynman's argument (*The Feynman Lectures on Physics*, Vol. I, Section 4-2) runs as follows. Take a machine that lowers one weight to raise another, with no loss: a reversible machine. Suppose a reversible machine lowers one unit of weight by one metre and raises three units by X. Any other machine that lowers one unit by one metre can raise three units no higher than X: if it raised them higher, run it forward and the reversible one backward, and the pair would end with every weight where it began except some raised, a perpetual motion. Running the reversible machine through any cycle of moves, the sum of each weight times its height is the same at the end as at the start. The weight times the height, m g h, is therefore the quantity a lossless machine keeps, the potential energy of {{ref:eq:potential}}.

##### Two measures of a motion

In 1686 Leibniz set one pound fallen four feet beside four pounds fallen one foot: lifting either takes the same work, so each arrives able to do the same. [Leibniz's living force](preset:LEIBNIZ_LIVING_FORCE) drops them in the Earth's pull, 0.45359237 kg from 1.2192 m and 1.81436948 kg from 0.3048 m. Both landings are validated, at 0.249151 s for B and 0.498301 s for A. Four times the height gives twice the speed, $\sqrt{2gh} = 4.89343$ and 2.44671 m/s, so the quantities of motion m v stand as 2.21962 to 4.43924 kg m/s, 1 : 2, and the products $m v^2$ are both $10.8616 \mathrm{kg} \mathrm{m}^2/s^2$, twice m g h. The run reads 4.8944 and 2.4472 m/s at the steps that notice the landings, 0.05 ms late, and $10.866 \mathrm{kg} \mathrm{m}^2/s^2$ for both. Descartes's measure differs between the two; Leibniz's *vis viva* agrees, and the work–energy theorem says why.

### The simulation

The readings (`simulation/readings.py`). Energy is read from the scene after each step, and nothing in a step uses it (A3.9).

- `energy(scene, id)`: a body's kinetic, potential and mechanical energy now, each a figure; potential energy is zero at the scene's origin (A3.8), and there is none without a field; None for a body without a mass.
- `energy_history(scene, id)`: the same at every recorded step, for a graph, each potential energy counted by the fields in force now.
- `work_done(scene, id)`: the work each named force and the weight have done, their total, the kinetic energy's change, and whether the two agree. Each force does F · d over each stretch of the calculator's motion in which it is constant, d the body's simulated displacement over the steps that stretch drove (A3.10). A jump by hand has no displacement and does no work; a velocity set by hand starts the account over (A3.11).
- `power(scene, id)`: each force's F · v now, the weight's, and the net force's.
- A snapshot gives each body with a mass its energies, and its telemetry gains its kinetic energy.

Every calculator stretch keeps the forces in force through it (`Phase.forces`, `Phase.weight`) and what began it (`Phase.cause`), so the work can be counted force by force.

The sandbox (`python3 -m viz`) gains, once a body has a mass, an Energy tab in the Readings and an Energy tab in the graphs. The tab in the Readings gives the selected body's energies now, the work account force by force with its verdict, and each force's power, each with its range. The graph plots kinetic, potential and mechanical energy against time, and the mechanical energy also at a scale of its own beside a dashed line at its starting value: forward Euler's drift shows there, the line climbing while its band still reaches the start. Compare, at two step sizes, gives each run's change in mechanical energy: 100 times larger at 0.1 s than at 0.001 s (`tests/test_viz_energy.py`). The Environment panel's Laws table, since Tier 5, reads the system's energy against its value when the present stretch began, and its *on* boxes and schedule switch a field at any moment: the sandbox's switch for the symmetry in time. The sandbox never imports the engine: every number comes from `simulation.readings`.

The lessons (`python3 -m viz.lessons --lesson 3`) set these notes beside a live scene, each preset below a link that loads it.

The presets (`simulation/presets/tier3.py`), each built by the Scene's public calls alone, each with an explainer whose code builds the very same scene and whose every Try is run by a test:

1. [Energy of a dropped ball](preset:DROP_ENERGY): the spec's first scenario
2. [Euler's energy drift](preset:EULER_ENERGY_DRIFT): the spec's second, and the trigger to leave
3. [Work on a pushed block](preset:BLOCK_WORK): the spec's third
4. [Energy of a ball thrown up](preset:THROWN_UP_ENERGY)
5. [Energy of a launched ball](preset:LAUNCH_ENERGY)
6. [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION)
7. [The weight's work, by two paths](preset:WORK_BY_WEIGHT)
8. [Work done by a sideways push](preset:SIDEWAYS_WORK)
9. [A car's power](preset:CAR_POWER)
10. [The work on a rocket](preset:ROCKET_WORK)
11. [Braking: work taken away](preset:BRAKING_WORK)
12. [One work, two powers](preset:SAME_WORK_TWO_RATES)
13. [Skaters pushing apart](preset:PUSH_APART)
14. [Where potential energy is zero](preset:ZERO_OF_POTENTIAL)
15. [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY)
16. [Kicks in three directions](preset:KICKS_IN_SPACE): a solid scene, three axes
17. [A drone's slanted thrust](preset:DRONE_CLIMB): a solid scene, three axes
18. [Leibniz's living force](preset:LEIBNIZ_LIVING_FORCE): one pound from four feet and four pounds from one foot, m v as 1 : 2 and $m v^2$ equal

The thought experiments (`simulation/presets/tier3_thought.py`), each a law bent or tested, near the ground in the Earth's real pull:

19. [The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT): a law that changes with time keeps no energy
20. [Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN): work and kinetic energy belong to a frame, the theorem to every inertial one
21. [A crash as a fall](preset:CRASH_AS_A_FALL): twice the speed, four times the height

The history of dissipation (`simulation/presets/tier3_history.py`), on Tier 3's re-opening:

22. [Joule's paddle-wheel, 1849](preset:JOULES_PADDLE): twenty falls' 6067.114 ft lb warm 13.92 lb of water 0.5598 °F, against his 0.563209 °F

At every stop of every preset the work done on each body agrees with the kinetic energy it gained, and wherever the weight alone acts its mechanical energy holds its start in range at every recorded step (`tests/test_tier3_presets.py`).

#### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| A dropped ball lands with kinetic energy m g h | the spec's first Tier 3 scenario | [Energy of a dropped ball](preset:DROP_ENERGY) |
| Euler's energy drift, measured, and smaller at a smaller step | the spec's second; the trigger | [Euler's energy drift](preset:EULER_ENERGY_DRIFT) |
| $W = F \cdot  d$ on a frictionless floor is the kinetic energy gained | the spec's third; A3.2 | [Work on a pushed block](preset:BLOCK_WORK) |
| Kinetic energy into potential and back, straight up | conservation in a uniform field | [Energy of a ball thrown up](preset:THROWN_UP_ENERGY) |
| Kinetic energy left at the top of a launch, $\frac{1}{2} m v_x^2$ | A3.3 | [Energy of a launched ball](preset:LAUNCH_ENERGY) |
| One launch speed, any direction, one landing speed | conservation in a uniform field | [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION), [Kicks in three directions](preset:KICKS_IN_SPACE) |
| The weight's work does not depend on the path | a conservative field | [The weight's work, by two paths](preset:WORK_BY_WEIGHT) |
| Only the displacement along a force counts | A3.2, the dot product | [Work done by a sideways push](preset:SIDEWAYS_WORK) |
| Power, F · v, grows with the speed | A3.6 | [A car's power](preset:CAR_POWER) |
| A thrust and a weight together; negative work by the weight | the work–energy theorem | [The work on a rocket](preset:ROCKET_WORK) |
| Negative work takes kinetic energy away | the work–energy theorem | [Braking: work taken away](preset:BRAKING_WORK) |
| One work at two rates | A3.6 | [One work, two powers](preset:SAME_WORK_TWO_RATES) |
| Equal and opposite forces doing unequal work | A3.2 with Tier 2's pairs | [Skaters pushing apart](preset:PUSH_APART) |
| The zero of potential energy is a choice | A3.4, A3.8 | [Where potential energy is zero](preset:ZERO_OF_POTENTIAL) |
| Energy in proportion to mass, speed not | A3.3 | [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY) |
| Work along three axes by a slanted force | A3.1, A3.2 | [A drone's slanted thrust](preset:DRONE_CLIMB) |
| Energy, a scalar, the same whichever way a body moves | A3.3 | [Kicks in three directions](preset:KICKS_IN_SPACE) |
| A law that changes with time: the pull switched on mid-flight makes 98.2 J | Noether (1918); A5.15, A5.16 | [The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT) |
| Work and kinetic energy in two frames; a pair's work the same in both | Galileo's ship; A2.15, A3.10 | [Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN) |
| Kinetic energy grows as the square of the speed, in the Earth's real pull | A3.3, A5.27 | [A crash as a fall](preset:CRASH_AS_A_FALL) |
| One pound fallen four feet beside four pounds fallen one foot: m v as 1 : $2, m v^2$ equal | Leibniz, *Acta Eruditorum*, March 1686 | [Leibniz's living force](preset:LEIBNIZ_LIVING_FORCE) |
| Work lost to drag warms water by W/(M c) | Joule, *Phil. Trans.* 140 (1850); A3.12, A3.13 | [Joule's paddle-wheel, 1849](preset:JOULES_PADDLE) |

### Assumptions

Every assumption is stated in code, beside the code that enforces it and the tests that check it, and the enforcing code cites the assumption back by its id. Tests fail if an entry names missing code or a missing test, if the code does not cite its entry, or if an entry is missing here. The registries in `engine/tier3_energy/assumptions.py` and `simulation/assumptions.py` (`TIER3_ASSUMPTIONS`) are authoritative. The assumptions of Tiers 0, 1 and 2 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A3.1 | The dot product | Two vectors of one number of axes multiply by the dot product, the sum of their components' products, its dimension the product of theirs, every rounding counted; it entered Tier 1's vectors when Tier 3's work needed it. Checked by Tier 1's refusals in Vector._match: another kind, another number of axes and another dimension are refused before the products are taken. | `tier1_vectors.vector.Vector.dot` |
| A3.2 | Work is force dot displacement | The work a constant force does on a body over a displacement is F . d, in joules: only the part of the force along the motion does work. Checked by $\mathrm{checked}_{\mathrm{vector}}$ in energy.work for the force and the displacement, vectors of newtons and metres; the law itself is the function. | `tier3_energy.energy.work` |
| A3.3 | Kinetic energy is half m v dot v | A body's kinetic energy is 1/2 m v . v; with the work-energy theorem, the work done on a body is the kinetic energy it gains. Checked by Tier 1's _square in energy.kinetic: each component's square has a range at or above zero, so K's range never falls below zero for a positive mass. | `tier3_energy.energy.kinetic` |
| A3.4 | A uniform field's potential energy | In a uniform field g a mass's potential energy is $-m g . (x - x_{\mathrm{ref}})$, zero at a reference point chosen for it: m |g| h for a height h above the reference. Only a difference of potential energy is physical; the reference is a choice. Checked by $\mathrm{checked}_{\mathrm{vector}}$ and $\mathrm{checked}_{\mathrm{mass}}$ in energy.potential for the inputs; no line can check the reference, a choice of zero, so every reference is accepted. | `tier3_energy.energy.potential` |
| A3.5 | Energy is a diagnostic of the motion | Energy is worked out from a body's state after a step, and nothing uses it to move the body: the functions read a particle and leave it as it was, and no step calls them. In the exact motion under a uniform field alone the mechanical energy is constant; the simulated energy's range holds that constant, and its nominal value drifts by Euler's error. Checked by test_architecture's import rule (tests/test_architecture.py::$\mathrm{test}_{\mathrm{no}}_{\mathrm{tier}}_{\mathrm{imports}}_a_{\mathrm{later}}_{\mathrm{tier}})$: Tier 2's step cannot import energy, which is Tier 3's. | `tier3_energy.energy.total_mechanical_energy`, `tier3_energy.energy` |
| A3.6 | Power is force dot velocity | The rate a force does work on a body is F . v, in watts. Checked by $\mathrm{checked}_{\mathrm{vector}}$ in energy.power for the force and the velocity; the law itself is the function. | `tier3_energy.energy.power` |
| A3.7 | Joules and watts | A joule is a newton metre, $\mathrm{kg} \mathrm{m}^2/s^2$; a watt is a joule per second. Work, energy and power carry these dimensions and add only to their own kind. Checked by Tier 0's dimension algebra: a sum of quantities of two dimensions is refused by Quantity's _same_dimension (A0.5). | `tier3_energy.units` |
| A3.8 | Potential energy is zero at the scene's origin | A body's potential energy in the scene's field is measured from the scene's origin, where a ground at $y = 0$ would be: only its changes are physical, and the origin is the one reference every reading shares. | `simulation.readings._energies`, `simulation.readings.energy` |
| A3.9 | Energy is read after each step, and nothing in a step uses it | The scene never consults an energy: the readings work energies out with Tier 3's functions from the scene's states after its steps, and reading them changes nothing in the run. | `simulation.readings.energy`, `simulation.readings.energy_history`, `simulation.readings.power` |
| A3.10 | Work is counted stretch by stretch | Each named force and the weight do work F . d over every stretch of the calculator's motion in which they are constant, d the body's simulated displacement over the steps that stretch drove; a body moved by hand jumps at one moment, with no displacement and no work. | `simulation.readings.work_done`, `simulation.scene.Scene._phase`, `simulation.scene.Phase` |
| A3.11 | A velocity set by hand is no work | Setting a body's velocity by hand changes its kinetic energy with no force: the work-energy account starts over from that moment. | `simulation.readings.work_done` |
| A3.12 | Heat warms a closed bath at its heat capacity | Mechanical energy lost to a fluid is heat Q, and a closed bath of heat capacity C, surely positive and constant over the rise, that does no work warms by Q / C: the first law, $\mathrm{d}U = \mathrm{d}Q$, with $U = C T$. No heat leaves the bath. Added when Tier 3 was re-opened for Joule's paddle-wheel (re-opening 1). | `tier3_energy.heat.warming`, `tier3_energy.heat.heat_capacity` |
| A3.13 | A scene's dissipated heat warms its bath | A scene may hold one closed bath of a given heat capacity: the heat its dashpots, drag and meetings make (A9.18) all goes into it, and its rise is that heat over the capacity (A3.12). A scene without a bath has no rise to read (re-opening 1). | `simulation.history.HistoryMixin.bath_warming`, `simulation.history.HistoryMixin.set_heat_bath` |

### Measured and logged

Each figure is also checked by a test (`tests/test_tier3_energy.py`, `tests/test_simulation_energy.py`, `tests/test_tier3_presets.py`, `tests/test_viz_energy.py`).

| Run | Measured | Exact |
|---|---|---|
| 1 kg falling $10 \mathrm{s}, \mathrm{d}t = 0.1 \mathrm{s}$ | mechanical energy 48.02 J above its start, range ± 48.02 J holding it | $\frac{1}{2} m g^2 t \mathrm{d}t = 48.02 \mathrm{J}$ |
| Same, $\mathrm{d}t = 0.05, 0.01, 0.001 \mathrm{s}$ | 24.01 J, 4.802 J, 0.4802 J above the start | in proportion to dt |
| 1 kg falling $100 \mathrm{s}, \mathrm{d}t = 0.1 \mathrm{s}$ and 0.001 s | 480.2 J and 4.802 J above the start, a ratio of 100 within rounding | $\frac{1}{2} m g^2 t \mathrm{d}t$ |
| 2 kg falling $10 \mathrm{s}, \mathrm{d}t = 0.1 \mathrm{s}$, in the sandbox | 488.04 ± 96 J against 392 J at the start: +96.04 J | $\frac{1}{2} m g^2 t \mathrm{d}t = 96.04 \mathrm{J}$ |
| 2 kg dropped from $20 \mathrm{m}, \mathrm{d}t = 10 \mathrm{ms}$ | kinetic plus potential holds 392 J at every one of 202 steps | $m g h = 392 \mathrm{J}$ |
| 1 kg pushed by 5 N for $2 \mathrm{s}, \mathrm{d}t = 10 \mathrm{ms}$ | work 49.75 J nominal, its range holding 50 J; kinetic energy 50 J; power 50 W | $W = \Delta{}K = 50 \mathrm{J}$ |
| 2 kg rocket on the Earth, 50 N for 2 s then coasting (`ROCKET_WORK`) | the thrust's work 1517.22 ± 0.76 J, 50 N over Euler's 30.3444 m of the burn, holding 1517.98 J; potential energy at the top 1517.98 ± 1.2 J; the weight's work over the flight 0.29 ± 3.2 J | $50 \mathrm{N} \times  30.3596 \mathrm{m} = 1517.98 \mathrm{J}$ |
| 2 kg dropped from 20 m on the Earth, dt = 0.1 ms (`DROP_ENERGY`) | kinetic plus potential holds 392.8077 J at every one of 20 183 steps; +0.0195 J nominal at the landing, its range ± 0.039 J | $m G M (1/R - 1/(R + h)) = 392.8077 \mathrm{J}$; $\frac{1}{2} m g^2 t \mathrm{d}t = 0.0195 \mathrm{J}$ |
| 1 kg dropped from 490 m on the Earth, $\mathrm{d}t = 0.1 \mathrm{s}, 10 \mathrm{s}$ | mechanical energy 48.2035 J above its start, 4811.5394 J, its range ± 97 J | $\frac{1}{2} m g^2 t \mathrm{d}t$ with $g = 9.81871 \mathrm{m}/\mathrm{s}^2$ at 490 m: 48.2036 J |
| One step of 1 ms from rest, 2 kg | kinetic energy gained $= m g$ × the fall Euler declares | $\frac{1}{2} m (g \mathrm{d}t)^2$ |
| The pull switched on at 1 s, 1 kg thrown up at $10 \mathrm{m}/\mathrm{s}, \mathrm{d}t = 1 \mathrm{ms}$ | top at 15.0966 ± 0.005 m, window 2.018 to 2.019 s; landing window 3.771 to 3.774 s; the weight's work 98.33 ± 0.27 J against 98.46 J of kinetic energy gained; mechanical energy 148.202 J from 1 s | top 15.0915 m at 2.018310 s; landing 3.771471 s at 17.2164 m/s; $50 + 98.2021 = 148.202 \mathrm{J}$ |
| One 100 N push for 0.2 s on 2 kg at rest and at 30 m/s, the second paired with a 40 t train | the hand's work 99.5 ± 0.5 J and 699.5 ± 0.5 J, the train's −599.995 J; kinetic energy gained 100 J, 700 J, −599.995 J | 100 J and 700 J; −599.995 J; the pair 100.005 J |
| 1500 kg cars dropped 39.29 m and 157.15 m in the Earth's real pull, $\mathrm{d}t = 2 \mathrm{ms}$ | landings noticed at 2.83 s and 5.66 s, windows 2.828 to 2.832 s and 5.656 to 5.660 s | 2.828772 s at 27.779 m/s and 5.657469 s at 55.5556 m/s; potential energies 578 751 J and 2 314 815 J |

Cost on this machine: reading a body's energy now takes about 68 µs, its work account about 0.15 ms, and its energy at each of 1001 recorded steps about 30 ms, which is why the sandbox reads the history at most a few times a second while it plays.

### Measured data

[Energy of a dropped ball](preset:DROP_ENERGY) sets energy kept beside Galileo's folio 116v (`simulation/datasets/galileo.py`; A0.40). On it Galileo let a ball roll down a ramp from five heights, 300 to 1000 punti above a table; a horizontal shelf at the ramp's foot sent it off the table level, and he marked where it landed: 800, 1172, 1328, 1340 and 1500 punti out (Ms. Gal. 72, folio 116v, as Drake read it; Dickey and Arnold, Journal of Statistics Education 3, no. 1, 1995, Table 1b, [the data](https://jse.amstat.org/v3n1/datasets.dickey.html)). The punto is Galileo's finest division of length, 29/30 mm by Drake's reading of a line on folio 166r, so the heights run from about 0.29 to 0.97 m. No clock enters: the time of the fall from the table is the same for every ball, so the distances alone measure the speeds, and the folio needs neither g nor the table's height. Each ball falls the same height from the table, so the distance is in proportion to the speed the ball left with. Energy kept, $\frac{1}{2} m v^2 = m g h$, gives that speed as $h^{1/2}$; the ball's rolling takes a fixed share of the energy, whatever h, and leaves the power unchanged. A speed in proportion to the height fallen, the rule Galileo first held (Two New Sciences, pp. 167 to 168), gives $h^1$.

The folio prints no uncertainty. The power b of $d = c h^b$ fitted in logarithms is 0.5152 ± 0.0148, its $\sigma$ estimated from the scatter about that power law with a free power, three degrees of freedom: $a \sigma$ that tests any one power. Energy kept agrees at $1.03\sigma$; a speed in proportion to height disagrees at $32.7\sigma$.

### Deliberately left out

- Momentum and collisions: Tier 4. Equal and opposite forces doing unequal work (`PUSH_APART`) is as far as Tier 3 goes with two bodies.
- The potential energy of a spring, $\frac{1}{2} k x^2$: Tier 9. Gravitational potential energy between bodies, −G M m / r: Tier 5.
- Friction, drag and the heat they make: Tiers 8, 9 and 12. Every surface here is frictionless.
- Energy used to find a motion, as a Lagrangian or Hamiltonian method would: Tier 10. Here energy is read after the steps, and no step uses it. Noether's theorem in its general form needs Tier 10's Lagrangian; these notes prove its one-body and many-body forms from the second law.
- Any cure for Euler's drift: Tier 5's symplectic integrator. The drift is measured, logged and admitted in the ranges, and left uncorrected.
- Work by a force that varies within a stretch: no such force exists yet; every force is constant between changes.
- A Laws-table account that runs across a change of the environment: the table judges each law over a stretch in which the environment stays the same (A5.16), so a law that changes with time shows as an account opened anew and as the energy history counted by the law in force now.
- The energy carried by a field that travels at a finite speed: Tier 11c's.

### Departures from the spec

1. The potential's reference is a point. The spec names `gravitational_pe(particle, g, reference_height)`. The engine's field is a vector of any direction, so the reference is a position: $U = -m g \cdot  (x - x_{\mathrm{ref}})$. For g pointing down it is m g h, h the height above the reference's.
2. Energy in the simulation. The spec keeps energy to tests and diagnostics. The simulation reads it too, after the steps and at no point inside one (A3.9), so the sandbox can show the drift the spec asks to be measured.
3. The dot product as a re-opening of Tier 1. The spec says `Vector2.dot()` is added here. Tier 1 is closed, so it entered as a logged re-opening, in its own commit, with its failing test in Tier 1's own test file (`tier1.md`, *Re-openings*).
4. The thought presets use Tier 5's environment. A field switched on mid-run and the planet's real pull are Tier 5's (A5.15, A5.27); Tier 3's lesson uses them, as the owner asks for every scene near the ground.

### The trigger to leave

`tests/test_tier3_energy_drift.py` asks Tier 3 for what it cannot do: keep a falling ball's mechanical energy to a millionth over 100 s at $\mathrm{d}t = 0.1 \mathrm{s}$. Under forward Euler the energy's nominal value climbs by $\frac{1}{2} m g^2 t \mathrm{d}t, 480.2 \mathrm{J}$ above the 196 J the ball started with, while its declared range still holds the 196 J. The test fails on that assertion and is marked as an expected failure, strictly: the lasting record of the drift. The spec gives the cure to Tier 5, an integrator that keeps the energy error bounded over any length of run.

### Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| The dot product | $\Sigma  a_ib_i$ with every rounding counted (A3.1) | `tier1_vectors.vector.Vector.dot` (engine) |
| Work | F · d over a stretch of constant force (A3.2, A3.10) | `tier3_energy.energy.work` (engine); `readings.work_done` (simulation); the Energy tab's work account (sandbox) |
| Kinetic energy | ½ m v · v (A3.3) | `tier3_energy.energy.kinetic` (engine); `readings.energy` (simulation) |
| Potential energy | $-m g \cdot  (x - x_{\mathrm{ref}})$ in a uniform field; $m \phi$ in the planet's pull (A3.4, A3.8, A5.27) | `tier3_energy.energy.potential` (engine); `Scene.field_potential` (simulation) |
| The work–energy theorem | the work done is the kinetic energy gained, checked stretch by stretch | `readings.work_done` (simulation); `BLOCK_WORK`, `WORK_SEEN_FROM_A_TRAIN` (presets) |
| Mechanical energy kept | under conservative fields that keep no calendar; read after every step (A3.5, A5.16) | `readings.energy_history`, `readings.system`, `readings.laws` (simulation); the Laws table (sandbox) |
| A law that changes with time | a field switched on or off at a moment (A5.15) | `Scene.schedule_field`, `set_field_on` (simulation); `PULL_SWITCHED_ON_MID_FLIGHT` (preset) |
| A force that is no gradient | a force law with a curl keeps no energy (A5.19) | `TAXICAB_ORBIT_BY_FORCE` (preset, Tier 5) |
| Power | F · v (A3.6) | `tier3_energy.energy.power` (engine); `readings.power` (simulation) |
| Euler's energy drift | $\frac{1}{2} m g^2 t \mathrm{d}t$, held by the ranges (A3.5) | `EULER_ENERGY_DRIFT` (preset); `tests/test_tier3_energy_drift.py` (trigger) |

### Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 11 (its recording is titled "Work - Kinetic Energy - Potential Energy - Conservative Forces - Conservation of Mechanical Energy - Newton's Law of Universal Gravitation"): work, kinetic and potential energy, conservative forces, and the conservation of mechanical energy. The spec's range for Tier 3 starts at Lecture 10, whose recording is "Hooke's Law - Springs - Simple Harmonic Motion - Pendulum - Small Angle Approximation": springs, left to Tier 9. Lecture 12, "Non-Conservative Forces - Resistive Forces - Air Drag - Terminal Velocity", lies beyond Tier 3. The recordings are at archive.org/details/MIT8.01F99. <https://archive.org/details/MIT8.01F99>
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=$f(x,y)$": the first-order error of forward Euler, which the energy drift measures. <https://ocw.mit.edu/courses/18-03-differential-equations-spring-2010/>
- MIT 8.01 Fall 1999 (Lewin), Lecture 3, "Vectors": the dot product, shown there and built here when work needed it. <https://archive.org/details/MIT8.01F99>
- Emmy Noether, "Invariante Variationsprobleme", *Nachrichten von der Gesellschaft der Wissenschaften zu Göttingen, Mathematisch-Physikalische Klasse* (1918), 235–257: each continuous symmetry of the laws keeps a quantity; symmetry in time keeps energy. <https://de.wikisource.org/wiki/Invariante_Variationsprobleme>
- Richard P. Feynman, Robert B. Leighton and Matthew Sands, *The Feynman Lectures on Physics*, Vol. I (1963), Chapter 4, "Conservation of Energy": Section 4-2, the weight-lifting machines and the argument from perpetual motion to m g h; Section 4-4, other forms of energy. <https://www.feynmanlectures.caltech.edu/I_04.html>
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day: the ship, on which everything shares one motion; the frame of $\mathrm{WORK}_{\mathrm{SEEN}}_{\mathrm{FROM}}_A_{\mathrm{TRAIN}}$. <https://archive.org/details/dialogueconcerni00gali_0>
- R. A. Hulse and J. H. Taylor, "Discovery of a pulsar in a binary system", *The Astrophysical Journal* 195, L51 (1975): PSR B1913+16, the pair of neutron stars whose orbit, measured since, shrinks as gravitational waves carry its energy away. <https://doi.org/10.1086/181708>
- J. P. Joule, "On the mechanical equivalent of heat", *Philosophical Transactions of the Royal Society* 140, 61–82 (1850): the paddle-wheel, the water series' means, 773.640 foot-pounds in air and 772.692 in vacuo, and the conclusion <https://doi.org/10.1098/rstl.1850.0004>; the text read in the scan at <https://archive.org/details/philtrans00608634>; pp. 64–70 and Table IX, p. 82, for the paddle-wheel preset, `JOULES_PADDLE`, `simulation/datasets/joule.py`.
- É. du Châtelet, *Institutions de physique* (Paris, 1740), Chapter XXI, §584, pp. 441–442: 's Gravesande's copper balls in clay <https://archive.org/details/institutionsdeph00duch>.
- S. Drake, *Galileo at Work* (Chicago, 1978), and D. A. Dickey and J. T. Arnold, "Teaching statistics with data of historic significance: Galileo's gravity and motion experiments", *Journal of Statistics Education* 3, no. 1 (1995), Table 1b: folio 116v <https://jse.amstat.org/v3n1/datasets.dickey.html>.
- A. Thompson and B. N. Taylor, *Guide for the Use of the International System of Units (SI)*, NIST Special Publication 811 (2008), Appendix B.8: the British thermal unit and the foot pound-force <https://www.nist.gov/pml/special-publication-811>; H. Moritz, "Geodetic Reference System 1980", *Journal of Geodesy* 74, 128–133 (2000): normal gravity at Oak Field.
- MIT 8.01 Fall 1999 (Lewin), Lecture 12, "Non-Conservative Forces - Resistive Forces - Air Drag - Terminal Velocity": the drag that holds Joule's weights to a steady speed. <https://archive.org/details/MIT8.01F99>

### Re-openings

1. Heat in a bath (2026-10-09, for the history presets). Joule's paddle-wheel turns a weight's work into the warming of water, and Tier 3 kept mechanical energy alone. `tier3_energy.heat` gives a bath's heat capacity, $C = m c$, and its rise, $\Delta{}T = Q/C$, refused unless C is surely positive (A3.12); `tier3_energy.units` names the kelvin's J/K and J/(kg K) beside the joule. The Scene holds one closed bath that the heat of its dashpots, drag and meetings (Tier 9's account, A9.18) warms, `set_heat_bath` and `bath_warming`, refused without a bath (A3.13). Tier 3's module imports nothing of Tier 9: the Scene joins the two. Checked by `tests/test_tier3_heat.py`, written first.
2. A heat capacity surely positive (2026-10-14, the rigour sweep, `docs/rigor/tier2_4_audit.md` D6). A3.12 states the bath's heat capacity surely positive, and only `heat.warming` checked it: `heat.heat_capacity` returned −4186 J/K for −1 kg of water. It now refuses a mass or a specific heat whose range reaches zero or below, citing A3.12 on each line and in each message. Joule's paddle-wheel runs as before.
3. A kinetic energy never below zero (2026-10-15, the rigour sweep, `docs/rigor/tier2_4_audit.md` D1, Sprint 8). A3.3's $K = \frac{1}{2} m v \cdot  v$ multiplied each component by itself as two independent ranges, so a body at (0 ± 1, 0) m/s had K from −0.50 J; the range of a square is now Tier 1's `_square` of each component (A1.3), and `kinetic` takes the norm's square by `_square` too. For a positive mass the range is the exact one; the nominal value is unchanged (2000 random inputs). Checked by `tests/test_tier3_energy.py::test_a_kinetic_energy_is_never_below_zero_where_a_velocity_is_uncertain`, written first and failing on `main` at its first lower-end assertion $(-0.5 \ge  0.0)$.
