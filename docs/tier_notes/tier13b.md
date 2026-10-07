# Tier 13b: special relativity

## The question

A field of 1 MV/m between two plates a metre apart pushes an electron from rest. Newton's
mechanics gives it the acceleration e E/m = 1.75882 × 10¹⁷ m/s², and the electron reaches the
speed of light after 1.70451 ns, 0.255499 m into the field. It leaves the far plate at
1.97836 c. Nothing in Tiers 0 to 12 stops it, and nothing warns: [Galileo's universe](preset:GALILEOS_UNIVERSE)
runs that scene, and its velocity watch at c fires, validated.

In 1962 William Bertozzi timed electrons of 0.5 to 15 MeV over a flight path of 8.4 m at MIT.
Every one was slower than light. From 0.5 to 15 MeV the energy grew thirty times and the speed
16%. Newton's ½ m v² predicts (v/c)² = 1.957 at 0.5 MeV; Bertozzi measured 0.752.

Seventy-five years earlier Michelson and Morley had looked for the Earth's motion through the
ether, the medium light was thought to move in. Their interferometer, turned through a right
angle, should have moved its fringes by 0.4 of a fringe. They saw "certainly less than the
twentieth part of this". Two measurements, one law missing: what keeps a pushed body below
light's speed, and what keeps light's speed the same for a moving apparatus?

## Two postulates

Einstein (1905) kept Galileo's principle of relativity: the laws of physics are the same in
every frame that moves steadily, the frame of a ship on calm water as much as the quay's. He
counted one more law among them: light in vacuum moves at c = 299 792 458 m/s in every such
frame, whatever its source's motion (A13.1). Alväger and colleagues timed γ-rays sent by pions
moving at 0.99975 c in 1964 and found them at (2.9977 ± 0.0004) × 10⁸ m/s, the speed of light
from a source at rest.

The two postulates together forbid Galileo's rule for adding velocities. A ball thrown at
0.5 c from a train moving at 0.5 c would move at c by that rule, and light sent from the train
would move at 1.5 c, against the second postulate. Something in the transformation from the
train's frame to the ground's must change.

## Time runs slow on a moving clock

A light clock is two mirrors a distance L apart, a pulse of light between them; it ticks each
time the pulse returns, every 2L/c. Set it moving at v across the mirrors' line. In the
ground's frame the pulse runs along a diagonal: in a half tick of length Δt/2 it covers
c Δt/2 along the diagonal while the clock moves v Δt/2, so

    (c Δt/2)² = L² + (v Δt/2)²,    Δt = (2L/c)/√(1 − v²/c²) = γ (2L/c).

The moving clock's tick lasts γ = 1/√(1 − β²) times longer, β = v/c. Every clock moving with it
runs at the same rate, or the clocks' disagreement would tell the frame's speed, against the
first postulate. A body's own clock, its proper time τ, advances by dτ = dt/γ (A13.10).

The mirrors stay L apart in the ground's frame. A boost along v changes the part of a
displacement along v and leaves the part across it as it was (the Lorentz transformation
below), so a clock whose mirrors lie across its motion keeps its length; the engine's
`LightClock` refuses one whose mirrors lean along it (A13.28). [Two light clocks, one
moving](preset:LIGHT_CLOCK) runs a 1 m clock at rest beside one at 0.6 c: 6.67128 ns a tick
against 8.33910 ns. In 55 ns the first ticks 8 times and the second 6, and the moving
clock's sixth tick, at 50.0346 ns, is the event at which its own mirror's clock has aged six
ticks of the resting clock, 40.0277 ns. The ticks are 6.6712819 ns and 8.3391024 ns with ranges
of 4 × 10⁻²⁵ s and 1 × 10⁻²³ s, and the moving flash's speed is 2.9979246 × 10⁸ m/s within
6 × 10⁻⁷ m/s, c (`python tools/run_preset.py LIGHT_CLOCK`).

`scene.add_light_clock(name, at, across, velocity)` makes the two mirrors bodies of the scene,
and `scene.light_clock(name)` builds the clock from their starts and the scene's speed of light
each time it is read. Drag a mirror, or choose another c (A13.25), and the clock follows; give
the two mirrors different velocities, or push one, and the clock is refused, its row in
`readings.relativity` naming A13.28, since two mirrors that part are no clock.

A clock whose mirrors lie along its motion keeps time at the same rate, and the refusal is the
code's limit, not nature's. In the ground's frame its length is L₀/γ, by the contraction derived
below; the pulse runs out at c against mirrors receding at v and back toward mirrors
approaching, so a tick lasts

    (L₀/γ)/(c − v) + (L₀/γ)/(c + v) = (L₀/γ) 2c/(c² − v²) = γ (2L₀/c),

the same γ. The engine's `LightClock` takes the length as given in the scene's frame, and that
length is the rest length only across the motion; a clock along it would need its rest length
declared, so it waits (A13.28).

[Muons at γ = 29.33 live 29 times longer](preset:MUONS_AT_GAMMA_29): a muon's clock reaches its
mean life at rest, 2.1969803 μs (MuLan, 2013), when the lab's reads 64.4374 μs. Bailey and
colleagues measured 64.419 ± 0.058 μs for positive muons in the CERN storage ring in 1977,
0.3σ away. Newton's single clock predicts 2.197 μs, over a thousand standard uncertainties off.

## Length contracts along the motion

[Muons from Mount Washington reach the sea](preset:MOUNT_WASHINGTON_MUONS) reads one event in two
frames. Frisch and Smith counted 563 muons an hour at 0.9952 c on Mount Washington, 1907 m up.
The ground's clocks give the fall 6.39176 μs; the muon's clock, at γ = 10.2185, gives
0.62551 μs, and e^(−0.62551/2.19698) = 0.752 of the muons survive: 423.5 an hour, where one clock
for all would leave 30.7. In the muon's frame the muon is at rest and the mountain moves up at
0.9952 c; the muon's 0.62551 μs carries the sea level 186.62 m, so the mountain is 1907 m/γ
tall in that frame. A length along the motion is shorter by γ; a length across it is unchanged.

Frisch and Smith measured a dilation factor of 8.8 ± 0.8, 1.8σ from γ, with the muons' slowing
in the air bringing their own prediction to 8.4 ± 2.

## Simultaneity depends on the frame

A flash at the middle of a train 300 m long, moving at 0.6 c, reaches both ends at once in the
train's frame, after 0.500346 μs. On the ground the rear runs toward the light and the front
away from it: the rear is lit at 0.250173 μs and the front at 1.000692 μs. Two events that one
frame calls simultaneous are 0.750519 μs apart in another. The Lorentz transformation below
gives these numbers, and `tests/test_tier13b_spacetime.py` checks them.

## The pole in the barn

A rod's length is the distance between its two ends at one moment of the frame that measures
it. The Lorentz transformation along x, for a frame moving at v,

    t′ = γ (t − v x/c²),    x′ = γ (x − v t),

sends two events at one moment t and Δx apart to Δt′ = −γ v Δx/c² and Δx′ = γ Δx: the moments
differ, and the rod's rest length is γ times its length in the frame where it moves. A rod of
rest length L₀ is L₀/γ long in a frame where it moves along its length.

[A 20 m pole inside a 10 m barn](preset:BARN_AND_POLE) carries a pole of rest length 20 m at
γ = 2, v = 0.8660254 c, into a barn 10 m long. The pole is two bodies, its ends, 10 m apart in
the barn's frame. Its front reaches the far door, 10 m in, at 10 m/v = 38.516664 ns, the moment
its rear reaches the near door; both watches fire within the step 38.0 to 39.0 ns, each
validated. Two named events, the doors shutting at that moment, are read in the pole's frame by
`scene.events(v)`: the near door shuts at t′ = 77.033328 ns at x′ = −20 m, the far door at
19.258332 ns at x′ = 0. They are γ v (10 m)/c² = 57.775 ns apart, at the pole's two ends, 20 m
apart, each range below 2 × 10⁻²¹ s and 5 × 10⁻¹³ m (`python tools/run_preset.py BARN_AND_POLE
--frame "Pole's front"`). The barn's frame has the doors shut together on a 10 m pole; the
pole's frame has the far door shut on its front first, and the barn, 5 m long, run 15 m along
the pole before the near door shuts behind the rear. The interval between the two shuttings is
spacelike, and `scene.order` marks their order "depends on the frame" (A13.22). Each frame
is right about its own simultaneity, and the paradox is the assumption that both share one.

If the far door stays shut, the front stops there at 38.516664 ns. The rear can hear of it no
sooner than by light run back along the pole, which meets the rear, still running at v, after

    10 m/(c + v) = 17.875646 ns,

at 56.39231 ns and 4.6410162 m: the preset's third event, "Rear first hears". Until then the rear
runs on as if nothing had happened, so the pole, 10 m long in the barn's frame, is squeezed to
10 m − 4.6410162 m = 5.3589838 m at the moment the rear can first hear that the front has stopped, and shorter after. In the
pole's frame the same event comes at 85.971151 ns, 20 m/c after the far door shut, and after
the near door. The event lies on the light cone of the far door's shutting, and their order is
"undecided": their interval is zero within its range. A rigid pole would stop its rear in the
instant its front stops, a signal through it faster than light; seen from a frame moving fast
enough, such a signal arrives before it is sent. The scene refuses one: `add_rigid_body` in a
relativistic scene raises, naming A13.14, and the pole is built from pieces.

## The twins

A twin flies 4 light-years out at 0.8 c and back while the other waits. The two are in
different situations: the traveller turns round, and an accelerometer on board shows it; the
home twin's reads zero throughout. A clock's proper time is the length of its world line,
∫ dt/γ (A13.10), and of two world lines between the same two events the straight one is the
longest. In [The twins](preset:TWIN_PARADOX) the turnaround lasts 0.1 year of the home frame at
a steady proper acceleration α. Along the motion dp/dt = m α, so the proper velocity u = γ v
falls at the steady rate α, from +4c/3 to −4c/3 in T = (8/3) c/α, and the clock on board
advances by

    ∫ dt/γ = ∫ du/(α √(1 + u²/c²)) = 2 (c/α) asinh(4/3) = 0.75 T ln 3 = 0.0823959 year.

With 5.94 years of coasting on board, the traveller ages 6.02240 years against the home twin's
10; an instant turnaround is the limit T → 0, 6 years. The run reads 1.90052 × 10⁸ s within
5 × 10⁻⁶ s for the traveller and 3.15576 × 10⁸ s for home, and the twins meet within 1.5 km
(`python tools/run_preset.py TWIN_PARADOX --signals 31557600`). The turnaround is declared:
α = (8/3) c/T = 253.3 m/s², 25.8 times standard gravity, 9.80665 m/s², for 0.0824 year of the
traveller's clock, and the traveller's accelerometer reads it (A13.27).

The traveller's account of the home clock uses the line of simultaneity of the traveller's
momentary rest frame. From c t′ = γ (c t − (v/c) · x), the home clock at x_h is read at

    t_h = t − v · (x − x_h)/c²

(`readings.simultaneous_reading`, A13.21). Coasting out, it reaches 1.782 years when the
traveller's clock reads 2.97: the home clock runs slow by 0.6, as the home clock says of the
traveller's. During the turnaround v reverses, and the line of simultaneity swings across the
home world line from 1.782 to 8.218 years. Coasting back adds another 1.782. The sum, 10 years,
is the home clock's own reading at the meeting.

Signals need no line of simultaneity. A flash sent each year of the sender's own clock arrives
every 3 years while the twins separate, the Doppler factor √((1 + β)/(1 − β)) = 3, and three
times a year while they close. The traveller's six reach home at 3, 6, 8.97, 9.33, 9.66 and
9.99 years; home's first nine reach the traveller by its 5.69th year, and the tenth leaves at
the meeting. Counting birthdays, both twins agree on both ages.

## The Lorentz transformation and the interval

The transformation that keeps c the same in every frame is Lorentz's. For a frame moving at v
along x, with β = v/c and γ = 1/√(1 − β²), an event at time t and place x is at

    c t′ = γ (c t − β x),    x′ = γ (x − β c t),    y′ = y,  z′ = z.

In vector form, with w = γ β, the engine writes it with no unit vector (`lorentz.Boost`):

    c t′ = γ c t − w · x,    x′ = x + ((w · x)/(γ + 1)) w − c t w.

Robertson showed in 1949 that three experiments fix this transformation among all those a
universe could have: Michelson and Morley's null fringe shift, Kennedy and Thorndike's null
shift with unequal arms as the Earth's velocity changed (1932), and Ives and Stilwell's red
shift of the moving hydrogen atom's light by λβ²/2 (1938).

One combination of t and x is the same in every frame. The interval between two events,

    s² = −(c Δt)² + |Δx|²,

is negative between two events a body can join (timelike), zero between the two ends of light's
path (lightlike), and positive between events no signal reaches across (spacelike). A
timelike pair keeps its order in every frame; a spacelike pair's order depends on the frame
(A13.22). An event is a 4-vector (ct, x), and the interval is its Minkowski product, signature
(−, +, +, +) (A13.2): `spacetime.minkowski`. Its Euclidean length differs from frame to frame
and the engine refuses it.

## Velocities compose below c

A body moving at u in a frame that moves at v moves, in the ground's frame, at

    w = (u + v)/(1 + u v/c²).

The ball thrown forward at 0.5 c from the train at 0.5 c moves at 0.8 c. Ten boosts of 0.5 c,
each from the last frame, reach 0.999966 c: rapidities φ = atanh(β) add, 10 × 0.549306 =
5.49306, and tanh 5.49306 = 0.999966. Galileo's sum u + v is the limit of the rule for
u v ≪ c² (A13.11).

## Momentum and energy

Newton's momentum m v is kept by collisions in one frame and broken in another once speeds are
comparable to c. The momentum every frame keeps is p = γ m v = m u, with u = γ v the proper
velocity, the displacement per second of the body's own clock (A13.6). A force changes it:
F = dp/dt (A13.7). Its partner is the energy E = γ m c², and together they form the 4-momentum
(E/c, p), whose Minkowski square is −(m c)² in every frame:

    E² = (p c)² + (m c²)².

The kinetic energy is K = (γ − 1) m c², which the engine computes as
(u · u/c²)/(γ + 1) m c² so that no two nearly equal numbers are subtracted (A13.5). For
u ≪ c it is ½ m v².

The proper velocity grows in a straight line under a constant force, u = u₀ + (F/m) t, and the
speed v = u/√(1 + u²/c²) stays below c at every u. That is why
[An electron through a megavolt stays below c](preset:ELECTRON_THROUGH_A_MEGAVOLT): it gains
1 MeV over the metre, so γ = 2.95695 and v = 0.941079 c, at 4.74318 ns.
[Bertozzi's electrons never pass c](preset:ELECTRONS_AT_THE_ULTIMATE_SPEED) runs his five energies
and reads each flight over 8.4 m:

| K | Newton, (v/c)² | Einstein, (v/c)² | flight time | Bertozzi, (v/c)² |
|---|---|---|---|---|
| 0.5 MeV | 1.95695 | 0.744531 | 32.473 ns | 0.752 |
| 1.0 MeV | 3.91390 | 0.885630 | 29.774 ns | 0.828 |
| 1.5 MeV | 5.87085 | 0.935432 | 28.970 ns | 0.922 |
| 4.5 MeV | 17.6126 | 0.989601 | 28.166 ns | 0.974 |
| 15 MeV | 58.7085 | 0.998915 | 28.035 ns | 1.0 |

Bertozzi's error bars are drawn in a figure of his paper and are still to be read, so the
Evidence panel gives each verdict as undecided (DATA.md). Newton's numbers lie 2.6 to 59 times
above every reading. Einstein's lie within 0.058 of each; whether the bars at 1.0 and 4.5 MeV
cover the gap is read from the figure before any verdict is printed.

## A constant force

Under a constant force F a body's proper acceleration α = F/m is constant, and its motion has a
closed form (`closed_form.ConstantForce`). With u∥ and u⊥ the proper velocity's parts along and
across α, and W = γ c = √(c² + u⊥ · u⊥ + u∥²):

    u(t) = u₀ + α t,
    x(t) = x₀ + (c t (u∥ + u∥₀)/((W + W₀) α)) α + τ(t) u⊥,
    τ(t) = (c/α) asinh(D),   D = α t (W₀ − u∥₀ (u∥ + u∥₀)/(W + W₀))/(c² + u⊥ · u⊥).

Along the force the path is a hyperbola in spacetime; across it a catenary, since the proper
velocity across the force stays fixed while γ grows, so the sideways speed falls. An electron
entering a field of 1 MV/m at 0.9 c across it slows sideways to 0.5 c once it has gained
0.937850 MeV, with no sideways force. The forms are arranged so that no two nearly equal numbers
are subtracted, and each step of the simulation moves a body along this closed form for the
force held through the step, so the step adds rounding alone (A13.7).

[A year at one g](preset:ONE_G_FOR_A_YEAR): a ship whose accelerometer reads 9.82022 m/s² for
a year of the Earth's reaches 0.718733 c and 0.423960 light-years, and its crew ages 0.875495
years. Newton reads the proper velocity u = α t = 1.03372 c as the speed.

## Mass is the energy of a body at rest

[Two balls that stick weigh 2.5 kg](preset:HEAVIER_WHEN_STUCK): two balls of 1 kg meeting
head-on at 0.6 c have a total 4-momentum (2.5 kg c, 0). It is kept (A13.9), so the pair is at
rest with energy 2.5 c² J and rest mass M = √((E/c)² − |p|²)/c = 2.5 kg (A13.8). The kinetic
energy 0.5 c² J = 4.49378 × 10¹⁶ J is now heat in the pair, and heat weighs. Tier 4's sticking
collision gives 2 kg and loses the energy; here the system's energy, rest energy included,
reads 2.24689 × 10¹⁷ J before and after. The spec's assumption A9, that mass is kept apart
from energy, is relaxed here.

[A fast ball sticks to one at rest](preset:FAST_BALL_STICKS_TO_ONE_AT_REST) makes the composite
2.12132 kg at c/3, with γ M v = 0.75 kg c before and after; Newton's m v reads 0.6 kg c before
and 0.707 after.

A body that sends out two equal flashes of light, 0.05 c² J each, in opposite directions stays
at rest and its rest mass falls from 1 kg to 0.9 kg (`collisions.emit`): Einstein's 1905
argument for E = m c².

## No rigid bodies: a push travels at most at c

Tier 7's rigid body moves its far side in the same step the near side is pushed. A rigid body is
the limit of an elastic one whose speed of sound is infinite, and no signal outruns light: a
rod 1 light-second long, pushed at one end, cannot move its far end within the second. A steel
rod's push travels at its bar speed of sound, 5200 m/s for mild steel with a standard
uncertainty of 29 m/s (the CRC Handbook's printed figure, read as a bound of 50 m/s; the SOUND
dataset), about 57 700 times slower than light. In a
relativistic scene the engine refuses a rigid body until its contraction, its lag and its rim
speed are declared (A13.14). The same holds for every force that acts at once across a
distance, a massless spring along its length (A13.15) and Newton's gravitation (A13.16):
gravity travels at c, as GW170817 and the light of its merger showed in 2017 (they arrived
1.74 ± 0.05 s apart after 130 million years).

## Newton as the slow limit

Newton's velocity after an impulse J on a mass m is J/m: relativity's proper velocity u. The two
mechanics agree on the momentum and differ on the speed by the share

    |u|/|v| − 1 = γ − 1 = (u · u/c²)/(√(1 + u · u/c²) + 1),

exact at every speed (`limits.speed_error`, A13.13). It passes 10⁻³ at u = 0.044733 c. Newton's
momentum m v leaves out 1 − 1/γ of γ m v; his kinetic energy ½ m v² leaves out
(2γ + 1)(γ − 1)/(2γ²) of (γ − 1) m c², 0.28 at 0.6 c; his one clock runs ahead of a moving one
by γ − 1. A Newtonian scene's readings declare each body's model error from its recorded
velocities and the moment it passed the scene's model tolerance, 10⁻³ unless the scene sets
another (A13.19). In [Galileo's universe](preset:GALILEOS_UNIVERSE) the electron is flagged at
0.08 ns, at 0.0469 c, the first step past the tolerance.

At everyday speeds the bound is far below every printed digit: a car at 30 m/s has
γ − 1 = 5.0 × 10⁻¹⁵.

## The GPS clocks

[A GPS clock loses 7.2 μs a day to its speed](preset:GPS_CLOCK). A satellite on a circular
orbit of semi-major axis 26 561.75 km moves at √(G M/a) = 3873.83 m/s, and its clock loses
v²/(2c²) of each day, 7.2131 μs. The run reads 7.2104 ± 0.0031 μs, a range that holds it. Ashby
(2003) reports that the satellites' clocks gain about 38 μs a day in all, and are set before
launch to 10.22999999543 MHz to tick 10.23 MHz on orbit. The other 45.7 μs a day comes from the
clock's height in the Earth's potential, which special relativity does not hold.

## Alternate universes

- [Galileo's universe](preset:GALILEOS_UNIVERSE): Newton's mechanics and Galileo's sum of
  velocities kept at every speed. The electron passes c at 1.70 ns and leaves at 1.98 c. The
  ether's 0.40 fringe stands beside Michelson and Morley's bound of 0.02 and is excluded;
  Lorentz's zero is allowed.
- [Mr Tompkins's town](preset:MR_TOMPKINS_TOWN): light at 10 m/s (Gamow, 1940), a Scene switch,
  `set_speed_of_light`, on the assumption it bends (A13.1, A13.25). A cyclist at 5 m/s is
  13.4% shorter and her watch reads 8.66025 s after 10 s; a rider pushing at 1 m/s² by her own
  accelerometer reaches 7.07107 m/s in 10 s and stays below 10 m/s at every moment. Our universe hides relativity
  behind a large c: a cyclist's watch here loses 1.4 × 10⁻¹⁶ of each second.

## Each theory beside the data

| Measurement | Galileo | Einstein | Measured | Verdict |
|---|---|---|---|---|
| Michelson and Morley, fringe shift on turning | 0.40 | 0 | below 0.02 (D13.2) | Galileo excluded, Einstein allowed |
| Muons in the CERN ring, mean life | 2.19698 μs | 64.4374 μs | 64.419 ± 0.058 μs (μ⁺), 64.368 ± 0.029 μs (μ⁻) | Einstein agrees (0.3σ, 2.4σ); Newton disagrees |
| Mount Washington, dilation factor | 1 | 10.2185 | 8.8 ± 0.8 | Einstein agrees (1.8σ); Newton disagrees (9.7σ) |
| Bertozzi, (v/c)² at 0.5 MeV | 1.957 | 0.7445 | 0.752 | undecided until his bars are read |
| GPS clock, the speed's part | 0 | −7.2131 μs a day | about −7 μs a day (Ashby) | stated without uncertainty |

## The simulation

A scene chooses Newton's or Einstein's mechanics before a run, `scene.set_relativity(True)`
(A13.19). In Einstein's each body is a `RelativisticParticle`: its place, its proper velocity,
its rest mass and its clock. Its calculator is the closed form of the force held through the
stretch, checked every step against the body, and every body's clock is checked against its
calculator's (A13.20). A watch on a body's own clock, `watch_proper_time`, finds its moment by
bisecting the closed form where its sign surely changes. A flash of light, `add_flash`, moves at
c and carries a lightlike 4-momentum (A13.18). Collisions keep the 4-momentum; two bodies that
stick share the composite's rest mass in proportion to their own (A13.8, A13.9). Named events,
`add_event`, are read in any frame, `events(frame)`, and `order` says whether a pair keeps its
order in every frame (A13.21, A13.22). `readings.relativity`, `readings.newtonian_domain` and
`readings.spacetime` give the views their numbers.

## Reference

### Assumptions

| Id | Statement | Enforced at |
|---|---|---|
| A13.1 | Light moves at c in every inertial frame | `spacetime.C`, `separation_kind` |
| A13.2 | A 4-vector is measured by the Minkowski product | `FourVector.magnitude`, `minkowski`, `collisions.rest_mass` |
| A13.3 | A separation's kind is decided on its range | `spacetime.separation_kind` |
| A13.4 | Frames are related by Lorentz's transformation, below c | `lorentz.gamma_of_speed`, `RelativisticParticle` |
| A13.5 | γ and the hyperbolic functions carry proven ranges | `lorentz.gamma`, `functions`, `closed_form` |
| A13.6 | A body's state is its place and proper velocity | `RelativisticParticle.momentum`, `.energy` |
| A13.7 | F = dp/dt; a held force moves a body along its closed form | `RelativisticParticle.apply_force`, `.step` |
| A13.8 | Rest mass includes internal energy | `dynamics.checked_rest_mass`, `collisions.rest_mass` |
| A13.9 | Collisions keep the 4-momentum | `collisions.sticking`, `.elastic` |
| A13.10 | Each body carries a proper time | `ConstantForce.proper_time`, `RelativisticParticle.step` |
| A13.11 | Velocities compose by Lorentz's rule | `lorentz.relative_velocity`, `add_proper_velocities` |
| A13.13 | Newton's mechanics is the slow limit | `limits.speed_error` |
| A13.14 | No rigid body in a relativistic scene yet | `Relativity.refusals`, `Scene.add_rigid_body` |
| A13.15 | No force at a distance in a relativistic scene yet | `Relativity.refusals` |
| A13.16 | Gravitation stays Newton's, outside a relativistic scene | `Relativity.refusals` |
| A13.18 | A flash of light moves at c | `dynamics.Flash` |
| A13.19 | Newton's or Einstein's mechanics, chosen before a run | `Scene.set_relativity`, `newtonian_domain` |
| A13.20 | The scene's clock is its frame's; each body keeps its own | `Scene.proper_time`, `watch_proper_time` |
| A13.21 | An event is read in any inertial frame | `Scene.events` |
| A13.22 | A pair's order is kept when it is surely timelike | `Scene.order` |
| A13.25 | A what-if speed of light | `Scene.set_speed_of_light` |
| A13.27 | A body without a mass keeps a given proper acceleration | `Scene.add_object` |
| A13.28 | A light clock's mirrors lie across its motion | `LightClock`, `Scene.light_clock` |

### Left out

Electric and magnetic fields seen from a moving frame (A13.12) wait for Tier 11c; Jüttner's
distribution and the hot electron gas (A13.17) wait for Tier 12. The spacetime diagram's view,
the view as seen by an observer (Terrell's rotation, A13.24), the animated light clock and the
crushed pole simulated as pieces joined at their speed of sound are planned. Bertozzi's error bars, Frisch and Smith's
sea-level count and Kennedy and Thorndike's arms are still to be read from the papers
(`docs/sources/TO_READ.md`).

### Departures from the spec

The spec builds the 4-vector by generalising Tier 1's `Vector`. `FourVector` is a subclass of
`Vector` that keeps its addition and scaling and refuses its Euclidean length (A13.2); Tier 1's
re-opening made every vector operation return its operand's kind. Rigid bodies, springs and
gravitation are refused in a relativistic scene; the plan flags them, and the flags are the next
commits' work.

### The trigger to leave

`tests/test_tier13b_gps_clock.py`: a GPS clock gains about 38 μs a day (Ashby, 2003). Tier 13b
gives the speed's loss, 7.2131 μs a day. The remaining 45.7 μs a day is the clock's height in
the Earth's potential, G M (1/R − 1/r)/c² of a day, the weak-field term of general relativity,
which the spec forbids until its own trigger. The plan beyond Tier 13
(`docs/plans/beyond_tier_13.md`) names that tier 15a, clocks in gravity, on the gravitation line
that runs beside the quantum line of Tiers 14a to 14d; the test is its trigger, kept as a strict
expected failure. Mercury's perihelion, 43″ a century beyond Newton's planets, is the second.

### Concept to code

| Concept | Code |
|---|---|
| Event, 4-vector, interval | `engine/tier13b_relativity/spacetime.py` |
| Lorentz boost, γ, rapidity, composition, Doppler | `engine/tier13b_relativity/lorentz.py` |
| Constant force, steady motion, proper time | `engine/tier13b_relativity/closed_form.py` |
| A body at any speed, a flash | `engine/tier13b_relativity/dynamics.py` |
| Sticking, bouncing, emitting | `engine/tier13b_relativity/collisions.py` |
| Newton's model error | `engine/tier13b_relativity/limits.py` |
| The light clock | `engine/tier13b_relativity/light_clock.py`, `Scene.add_light_clock` |
| Lines of simultaneity, signals between world lines | `simulation/relativity.py`: `simultaneous_reading`, `signals` |
| The scene's support | `simulation/relativity.py` |
| The data | `simulation/datasets/relativity.py`, `simulation/datasets/particles.py` |

### Literature

- L. Susskind and A. Friedman, Special Relativity and Classical Field Theory (The Theoretical
  Minimum, Stanford Continuing Studies): lecture 1, the Lorentz transformation; lecture 2,
  velocities and 4-vectors; lecture 3, relativistic laws of motion.
- MIT 8.033 (Relativity), lecture notes: the Lorentz transformation, 4-momentum.
- E. F. Taylor and J. A. Wheeler, Spacetime Physics (2nd edition, 1992), chapters 1 to 8.
- W. Rindler, Relativity: Special, General and Cosmological (2006), section 3.8.
- A. Einstein, "Zur Elektrodynamik bewegter Körper", Ann. Phys. 17, 891 (1905), and "Ist die
  Trägheit eines Körpers von seinem Energieinhalt abhängig?", Ann. Phys. 18, 639 (1905).
- H. P. Robertson, "Postulate versus observation in the special theory of relativity", Rev.
  Mod. Phys. 21, 378 (1949).

### Re-openings

Tier 13b is closed. Each change made to it since is logged here.

1. **One result on every interpreter (2026-10-07, with Tier 0's re-opening 11).** Python's builtin `sum()` of floats is compensated on CPython from 3.12 and plain on PyPy 3.11, so a run gave different last bits on the two. Every float sum in this tier's simulation now goes through Tier 0's `compensated_sum`: the component along the motion in `simulation/relativity.py` (1 call). On CPython `compensated_sum` is the builtin itself, so no CPython result changed; on PyPy it is CPython 3.13's sum written out, and the two interpreters give the same bits (A0.44).
