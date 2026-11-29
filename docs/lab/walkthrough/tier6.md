# Tier 6 in the sandbox: rotation and rigid bodies

Up to Tier 5 every body was a point: it had a place and a velocity, and no way to face anywhere or turn. Tier 6 gives a body with a mass a shape, and with it a moment of inertia, an angle and a spin, turned by torques. This walkthrough takes the eight Tier 6 presets in order, the last three read from a frame that turns, then builds rigid bodies by hand, then takes the five presets of a body turning in three axes, and ends with what Tier 6 cannot do. At each moment it sets the number the sandbox prints beside the number worked from the formula. The physics is argued in `docs/notes/tier_notes/tier6.md`.

## Terms

The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md` and used here as there. Tier 6 adds these. *A rigid body* is a body with a mass and a shape that keeps its shape. *Its angle* θ is the direction of its own x axis, in radians counterclockwise from the scene's. *Its spin* ω is its angular velocity, in rad/s. *A torque* τ, in newton metres, is the turning effect of a force applied off the centre, r × F. *The moment of inertia* I, in kg m², is the body's resistance to a change of spin, set by its mass and its shape. *Angular momentum* is I ω.

## Where the turning is shown

Select a rigid body: the Inspector's readout adds rows for its `shape`, `angle θ` (in radians and degrees), `spin ω`, `angular acceleration α = τ/I`, `moment of inertia I`, each named torque, `angular momentum I ω`, `rotational energy ½ I ω²`, and the turning calculator's `calculator angle` and `calculator spin`. Below the forces, the Inspector's Turning section types the angle and the spin and sets or ends a named torque. The view draws each rigid body at its true size, turned to its angle; a disc carries a line from its centre along its own x, so its turning shows.

## The path

1. Turning with no torque: [A wheel keeps its spin](preset:SPINNING_WHEEL)
2. A torque spins a body up: [A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL)
3. A torque against the spin: [A braked flywheel](preset:BRAKED_FLYWHEEL)
4. The shape decides the moment of inertia: [One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES)
5. Moving and turning at once: [A spinning baton thrown up](preset:SPINNING_BATON)
6. A frame that turns: [A ball across a merry-go-round](preset:BALL_ACROSS_A_MERRY_GO_ROUND)
7. The turning Earth: [Foucault's pendulum on the turning Earth](preset:FOUCAULT_PENDULUM_AT_BLUMENAU)
8. The turning Earth at Paris: [Foucault's 11 m pendulum at the Paris Observatory](preset:FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE)
9. Thought experiments: [A satellite turns itself](preset:REACTION_WHEEL), [A couple and a push](preset:COUPLE_AND_PUSH), [Where the mass is](preset:WHERE_THE_MASS_IS)
10. Rigid bodies built by hand
11. Bodies turning in three axes: the engine
12. The middle axis is unstable: [A racket flips over its middle axis](preset:TENNIS_RACKET_FLIP)
13. The three polhodes: [Poinsot's polhodes](preset:POINSOT_CONSTRUCTION)
14. A free tumble: [Toutatis tumbles](preset:TOUTATIS_TUMBLES)
15. A swing about the line to the Earth: [The Moon's free libration](preset:MOON_LIBRATION)
16. The turning of the spin axis: [The precession of the equinoxes](preset:PRECESSION_OF_THE_EQUINOXES)
17. The limit: boxes that strike at a corner

## 1. Turning with no torque: [A wheel keeps its spin](preset:SPINNING_WHEEL)

Load Tier 6: A wheel keeps its spin. The title reads `Physics engine sandbox: Tier 6, rotation and rigid bodies: A wheel keeps its spin`. The Wheel, a 2 kg disc of radius 0.5 m, sits at the origin spinning at 3 rad/s. By hand, I = ½ m r² = ½ × 2 × 0.25 = 0.25 kg m², its angular momentum I ω = 0.75 kg m²/s and its rotational energy ½ I ω² = 1.125 J. Press Play and watch the line on the disc go round, once every 2π/3 = 2.09 s.

At t = 1 s, the readout gives `angle θ` `3 ± 8.5e-15 rad  (171.887°)` beside the `calculator angle` `3 ± 3.2e-16 rad`, `spin ω` `3 rad/s`, `angular acceleration α = τ/I` `0 rad/s²`, `angular momentum I ω` `0.75 kg m^2/s`, `rotational energy ½ I ω²` `1.125 J`. With no angular acceleration forward Euler leaves nothing out, and the angle's range is rounding alone.

At t = 5 s, `15 ± 2e-13 rad  (859.437°)`, 2.39 turns, beside the calculator's `15 ± 1.6e-15 rad`. The system's line reads `Mechanical energy 1.125 J, at the start 1.125 J: kept.`: the system's kinetic energy now counts the spin.

## 2. A torque spins a body up: [A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL)

A 4 kg disc of radius 0.5 m at rest, with a named torque "motor" of 5 N m, stepped every 1 ms. By hand: I = 0.5 kg m², α = τ / I = 10 rad/s², ω = α t and θ = ½ α t².

At t = 1 s, `angle θ` `4.995 ± 0.005 rad`, `spin ω` `10 ± 1.7e-13 rad/s`, `torque motor` `5 N m`, `calculator angle` `5 ± 1.3e-15 rad`. Forward Euler turns the wheel each step at the spin the step began with, so it lags the true angle by ½ α t dt = ½ × 10 × 1 × 0.001 = 0.005 rad, and declares exactly that in the range, whose top end is the calculator's 5 rad. The torque is written in newton metres: its dimension is a joule's, and the sandbox names it by what it is.

At t = 2 s, `19.99 ± 0.01 rad`, `20 ± 9.3e-13 rad/s`, `angular momentum I ω` `10 ± 4.6e-13 kg m^2/s`, `rotational energy ½ I ω²` `100 ± 9.3e-12 J`. By hand, the angular momentum gained is τ t = 10 kg m²/s, and the motor's work, τ θ = 5 × 20 = 100 J, is the rotational energy. The system's line says the energy *changed*: the motor drives from outside.

Reset, choose *Velocity Verlet* in the toolbar and run again: the angle at 2 s reads 20 rad, its range rounding alone. Under a torque constant through each step, Verlet's turn is exact.

## 3. A torque against the spin: [A braked flywheel](preset:BRAKED_FLYWHEEL)

A 20 kg flywheel of radius 0.3 m spinning at 50 rad/s, braked by −9 N m. By hand: I = ½ × 20 × 0.09 = 0.9 kg m², α = −10 rad/s², ω = 50 − 10t, and it would stop at 5 s.

At t = 2 s, `angle θ` `80.01 ± 0.01 rad` against the calculator's `80 ± 2.9e-14 rad`; `spin ω` `30 ± 3.9e-12 rad/s`; `angular momentum I ω` `27 ± 3.5e-12 kg m^2/s`. Euler's angle now leads the true one, by ½ |α| t dt = 0.01 rad: slowing down, it turns each step at the faster spin the step began with.

At t = 4.5 s, the scene stops: `123.7725 ± 0.023 rad` against `123.75 ± 9.7e-14 rad`, spinning at `5 ± 6.3e-12 rad/s`, with `11.25 ± 2.9e-11 J` of rotational energy. The system's line: `Mechanical energy 11.25 ± 2.9e-11 J, at the start 1125 ± 4.4e-13 J: CHANGED.` The brake took 1113.75 J, its torque times the angle, 9 × 123.75.

The time to stop is I ω / τ = 0.9 × 50 / 9 = 5 s: the angular momentum over the torque, as a car's stopping time is its momentum over the braking force.

## 4. The shape decides the moment of inertia: [One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES)

Three bodies of 6 kg each, a Disc of radius 0.5 m, a Square 1 m on a side and a Rod 1 m long, each twisted by 1 N m. Select each in turn at the stop:

| Body | `moment of inertia I` | `angular acceleration α = τ/I` | `spin ω` at 2 s | `angular momentum I ω` |
|---|---|---|---|---|
| Disc | `0.75 kg m^2` | `1.333333333 ± 1.1e-16 rad/s²` | `2.666666667 ± 1.5e-13 rad/s` | `2 ± 1.1e-13 kg m^2/s` |
| Square | `1 kg m^2` | `1 rad/s²` | `2 ± 1.1e-13 rad/s` | `2 ± 1.1e-13 kg m^2/s` |
| Rod | `0.5 kg m^2` | `2 rad/s²` | `4 ± 2.2e-13 rad/s` | `2 ± 1.1e-13 kg m^2/s` |

By hand: ½ m r² = 0.75, m (w² + h²)/12 = 6 × 2/12 = 1 and m L²/12 = 0.5 kg m². The farther the mass lies from the centre, the larger I and the slower the body turns: the square's corners put mass farther out than the disc's rim. Each gains the same angular momentum, the torque times the time, 2 kg m²/s, and turns at the rate its shape allows.

## 5. Moving and turning at once: [A spinning baton thrown up](preset:SPINNING_BATON)

A 0.5 kg baton, a rod 0.8 m long, thrown up at (2, 9.8) m/s from 1.5 m, spinning at 12.566 rad/s, two turns a second, on the Earth, under *Velocity Verlet*. Turn on View > Trace path and the strobe: the centre's marks trace a parabola while the baton turns at each. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0353 m/s² to a body's acceleration, 0.36% of its pull, at 10 m/s, the fastest a body moves; the ranges are the model's and leave it out.

At t = 1 s, the centre just past its top, `(1.99999949 ± 6.2e-13, 6.38989441 ± 3e-8) m`; by hand 1.5 + 9.8²/(2 × 9.82022) = 6.3899 m at 0.99794 s. `angle θ` `12.566 ± 2.7e-13 rad  (719.979°)`, two full turns.

At t = 1.996 s, the centre is back at 1.5 m: the Events row reads `Baton reaches y = 1.5 m`, noticed `1.996 ± 2.6e-16 s`, window `1.995 to 1.996 s`, calculator `1.99588222 ± 4.2e-6 s`, `validated`; by hand 2 × 9.8/9.82022 = 1.99588 s. The angle reads `25.081736 ± 6.4e-13 rad` beside the calculator's `25.081736 ± 6.6e-15 rad`: just short of four turns, and the spin never changed. The engine applies the weight at the centre of mass, with no torque about it, so the throw and the spin go on separately. The centre reads `(3.99199591 ± 1.5e-12, 1.49886574 ± 1.2e-7) m`: under the Earth's pull, which varies, Verlet carries the World's estimate of its error. The system's line says the momentum *changed*, by the weight's impulse, and the energy, kinetic (both kinds) plus potential, `34.4805572 ± 1.8e-6 J`, is *kept*.

## 6. A frame that turns: [A ball across a merry-go-round](preset:BALL_ACROSS_A_MERRY_GO_ROUND)

Newton's laws hold in a frame that does not accelerate (A2.10). Tier 2's frame rode a body with its axes parallel to the scene's. This frame turns with a rigid body (A6.13), and the turning is the point: read from it, a ball that no force touches curves.

Load it. Presets > Tier 6: A ball across a merry-go-round. A `Merry-go-round`, a disc of 200 kg and radius 2 m, sits at the origin turning counterclockwise at 1 rad/s with no torque. A `Ball` of 0.5 kg starts at (−2, 0) m, on the ride's edge, moving at (2, 0) m/s. The step is 10 ms; the run stops at 2 s. No planet and no field are set, so no weight and no ground enter. In the scene's own frame, which is inertial, the ball has no force on it and runs straight: its velocity stays `(2, 0) m/s`.

Where the frame is. Open the Frame tab. Its `Frame:` list reads `riding Merry-go-round`, its boxes `turning with it` and `count the frame's forces` are ticked, and the heading reads `Read from a frame riding Merry-go-round: the first two laws hold for every body.` The table lists for each body its place x', velocity v' and acceleration a' as the ride sees them, the real force, the frame's forces by name (`frame`, `centrifugal`, `Coriolis`, `Euler`), what they leave `unexplained`, and a `yes` or `no` for the laws. Tier 2's frame force −m A is zero here, since the ride's centre does not move; the axes turn instead.

t = 0. The ball reads `x' = (-2, 0) m`, `v' = (2, 2) m/s` and `a' = (2, -4) m/s^2`; its real force is `(0, 0) N` and the frame's forces are `centrifugal (-1, 0) N`, `Coriolis (2, -2) N` and `Euler (0, 0) N`. By hand the ride's axes lie along the scene's at θ = 0. The velocity on the ride is v' = v − ω k × x' = (2, 0) − 1 × (0, −2) = (2, 2) m/s, the ride's own motion under the ball. The centrifugal force is m ω² x' = 0.5 × 1 × (−2, 0) = (−1, 0) N, out from the axis. The Coriolis force is −2 m ω k × v' = −1 × (−2, 2) = (2, −2) N. Their sum over the mass, (1, −2)/0.5 = (2, −4) m/s², is a'. The row ends `unexplained (0, 0) m/s^2` and `yes`: the forces counted account for a'.

t = 0.5. In the scene the ball is at `(-1 ± 9.5e-16, 0) m`, and the ride has turned 0.5 rad. Read from the ride: `x' = (-0.877583, 0.479426) m`, `v' = (2.23459, -0.0812685) m/s`, `a' = (-1.04012, -3.98976) m/s^2`. By hand x' = (−cos 0.5, sin 0.5) = (−0.877583, 0.479426) m: the ball has left the line through the centre. Its forces are `centrifugal (-0.438791, 0.239713) N`, which is 0.5 × x', and `Coriolis (-0.0812685, -2.23459) N`. Their sum over 0.5 kg is (−1.04012, −3.98976) m/s², a' to six figures. The unexplained acceleration reads `(0 ± 1e-14, 4.44089e-16 ± 9.5e-15) m/s^2`.

t = 1. The ball crosses the centre, `x' = (8.13555e-16 ± 9.5e-16, -1.26704e-15 ± 1.5e-15) m`, so the centrifugal force is zero and only the Coriolis force acts: `(-1.68294, -1.0806) N`. By hand 2 m ω |v'| = 2 × 0.5 × 1 × 2 = 2 N, the length of that vector, and a' = 4 m/s², read as `(-3.36588, -2.16121) m/s^2`. The speed on the ride is still 2 m/s, `v' = (1.0806, -1.68294) m/s`, the scene's (2, 0) turned through −1 rad.

t = 2. `Stopped at t = 2 s.` The ball is on the far edge, at `(2 ± 3.8e-15, 0) m` in the scene. Read from the ride, `x' = (-0.832294, -1.81859) m`, which by hand is 2 (cos 2, −sin 2). Its velocity is `v' = (-2.65089, -0.986301) m/s` and the centrifugal force `(-0.416147, -0.909297) N`, 0.5 × x'. What the four forces leave unexplained reads `(0 ± 4.4e-14, 0 ± 5.2e-14) m/s^2`, so the laws hold at every step the check makes.

Uncount the forces. Untick `count the frame's forces`. At 1 s the ball's row reads `unexplained (-3.36588 ± 5.5e-15, -2.16121 ± 6.2e-15) m/s^2` and `no`: with no real force, a' is the whole of what the frame's turning does, 4 m/s². The heading reads `the first two laws fail for Ball`. Tick the box and the verdict returns. The merry-go-round's own row reads `yes` throughout: it rides the frame, so x' stays (0, 0) m there.

A motor spins the ride up. The Euler force enters when the ride's spin changes. Select the merry-go-round and set a torque named `motor` of 400 N m in the Inspector's Turning section, before pressing Play. Its moment of inertia is ½ × 200 × 2² = 400 kg m², so α = 1 rad/s², added to the 1 rad/s it has. At 0.5 s the ball reads `x' = (-0.812423 ± 0.0025, 0.583068 ± 0.0025) m` and the frame's forces `centrifugal (-0.913976, 0.655952) N`, `Coriolis (0.0787484, -3.74917) N` and `Euler (0.291534, 0.406212) N`. By hand ω = 1.5 rad/s, so the centrifugal force is 0.5 × 2.25 × x' = (−0.91398, 0.65595) N, and the Euler force −m α k × x' = −0.5 × (−0.583068, −0.812423) = (0.291534, 0.406212) N. The unexplained acceleration is `(0 ± 0.058, 0 ± 0.058) m/s^2`: the check holds, with a wider range than the unmotored ride's.

## 7. The turning Earth: [Foucault's pendulum on the turning Earth](preset:FOUCAULT_PENDULUM_AT_BLUMENAU)

The Earth is such a ride. Tier 5's planet does not turn (A5.27); this preset reads a pendulum from the floor of a laboratory that does, and the turning is the point.

Load it. Presets > Tier 6: Foucault's pendulum on the turning Earth. A `Floor`, a disc of 1000 kg and radius 1 m, turns at the vertical share of the Earth's spin at Blumenau, 26.9208° S: ω = Ω sin λ with Ω = 7.292115 × 10⁻⁵ rad/s (IERS Conventions, 2010, Table 1.2). The south sets the sign: the floor turns clockwise seen from above. The `Bob`, 7 kg, starts at rest at (0.1, 0) m. A spring named `String's pull`, 28.64 N/m, anchored at the origin with zero rest length, stands for the string's horizontal pull in small swings, m g / L = 7 × 9.8202 / 2.4 = 28.64 N/m for a pendulum 2.4 m long (Scatena and Cammarosano, 2026, the source of the 2.4 m and the 7 kg). The step is 1 ms and the run stops at 0.5 s. The frame is the floor's, turning, with its forces counted. In the scene's own frame, fixed among the stars, the bob swings along x and its plane never turns.

t = 0. The spring reads `stretch 0.1 ± 2.9e-17 m, tension 2.864 ± 1.1e-15 N`, which is 28.64 × 0.1. The Frame tab reads for the bob `x' = (0.1, 0) m`, `v' = (0, 3.30157e-6) m/s`, `a' = (-0.409143, 0) m/s^2`, the real force `(-2.864, 0) N`, a Coriolis force of `(-1.52605e-9, 0) N` and a centrifugal force of `(7.63024e-10, 0) N`. By hand the bob at rest in the scene moves in the floor's frame at v' = −ω k × x'. With ω = −3.30157 × 10⁻⁵ rad/s and x' = (0.1, 0) that is (0, 3.30157 × 10⁻⁶) m/s: the floor turns under the bob. The acceleration is −2.864 N over 7 kg, −0.409143 m/s².

t = 0.25. The bob is at `x = (0.0875292 ± 5.1e-5, 0) m` in the scene, with the calculator's `(0.0874844 ± 5.6e-17, 0) m`. The swing has angular frequency sqrt(28.64/7) = 2.0227 rad/s, and 0.1 cos(2.0227 × 0.25) = 0.087484 m. Read from the floor it has left the x axis: `x' = (0.0875292 ± 5.1e-5, 7.22459e-7 ± 4.2e-10) m`, `v' = (-0.0980318 ± 0.0001, 2.08069e-6 ± 2.5e-9) m/s`, and the Coriolis force is `(-9.61735e-10 ± 1.2e-12, -4.53122e-5 ± 4.8e-8) N`, across the velocity.

t = 0.5. `Stopped at t = 0.5 s.` The bob is at `x = (0.0531249 ± 0.0001, 0) m` in the scene, by hand 0.1 cos(1.01135) = 0.05307 m. On the floor `x' = (0.0531249 ± 0.0001, 8.76978e-7 ± 1.7e-9) m` and `v' = (-0.171613 ± 0.00021, -1.079e-6 ± 6.8e-9) m/s`. The Coriolis force is `(4.98736e-10 ± 3.1e-12, -7.93228e-5 ± 9.6e-8) N`; by hand 2 m |ω| k × v' = 2 × 7 × 3.30157 × 10⁻⁵ × (1.079 × 10⁻⁶, −0.171613) has y component −7.9323 × 10⁻⁵ N. The bearing of the bob on the floor, the angle of x' from the floor's x axis, turns at x' × v' / |x'|². By hand that is (0.0531249 × (−1.079 × 10⁻⁶) − 8.76978 × 10⁻⁷ × (−0.171613)) / 0.0531249² = 3.30 × 10⁻⁵ rad/s. For a swing through the centre, x × v = 0 in the scene, and the rate is exactly Ω sin λ = 3.30157 × 10⁻⁵ rad/s, which is 6.81 degrees an hour, counterclockwise: the sense opposite to the floor's.

The Evidence table. Below the run it reads this rate beside Scatena and Cammarosano's four runs at Blumenau (Table 5 of their paper), each a stated 0.3 degrees an hour, 1.45 × 10⁻⁶ rad/s, as a standard uncertainty. The prediction `Newton's laws read on the turning Earth: 3.30157e-05` rad/s agrees with `Blumenau, run 1 3.29673e-05 ± 1.45e-06` at 0.03σ and with run 2 at 0.03σ; run 3, `3.3937e-05`, at 0.63σ; run 4, `3.44218e-05`, at 0.97σ. The runs read 6.8, 6.8, 7.0 and 7.1 degrees an hour, and 3σ is agreement.

Uncount the forces. Untick `count the frame's forces`. At 0.5 s the bob's row reads `unexplained (1.29156e-10 ± 0.00084, -1.13318e-5 ± 2.7e-8) m/s^2` and `no`: the Coriolis acceleration, 7.93 × 10⁻⁵ N over 7 kg, 1.13 × 10⁻⁵ m/s², lies across the swing and is left over. It is small, and the range across the swing, 2.7 × 10⁻⁸ m/s², excludes zero. The range along the swing, 8.4 × 10⁻⁴ m/s², is the string's pull through the place range. The heading reads `the first two laws fail for Bob`.

The model's limits. The frame turns in the plane, so only the vertical share Ω sin λ of the Earth's spin enters (A6.5). The horizontal share's Coriolis force is vertical and the string takes it up, a change in the tension of 2 Ω v / g = 2 × 7.292 × 10⁻⁵ × 0.2 / 9.82, 3 × 10⁻⁶ of the weight at 0.2 m/s. The centrifugal force of the spin is folded into g. The string's pull is its small-angle share, m g / L per metre, so the tension departs from m g by a share of order θ², 9 × 10⁻⁴ at 0.042 rad; that changes the period and leaves the plane's turning alone.

## 8. The turning Earth at Paris: [Foucault's 11 m pendulum at the Paris Observatory](preset:FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE)

The same floor, read at Foucault's own latitude and set beside the one statement his note of 1851 prints about the plane's turning. Section 7 had measured rates to compare with; here the comparison is a bound.

Load it. Presets > Tier 6: Foucault's 11 m pendulum at the Paris Observatory. A `Floor`, a disc of 1000 kg and radius 1 m, turns at the vertical share of the Earth's spin at the Observatoire, 48° 50′ 11″ N: ω = Ω sin λ with Ω = 7.292115 × 10⁻⁵ rad/s (IERS Conventions, 2010, Table 1.2), which is 5.48975 × 10⁻⁵ rad/s. The north sets the sign: the floor turns counterclockwise seen from above. The `Bob`, 5 kg, starts at rest at (0.1, 0) m. Foucault's note prints the 11 m wire and no mass for that bob; the 5 kg is the brass sphere of his 2 m cellar pendulum, borrowed, and the preset's explainer names the 5 kg as borrowed. The turning does not depend on the mass, since the pull scales with it. A spring named `Wire's pull`, 4.464 N/m, anchored at the origin with zero rest length, stands for the wire's horizontal pull in small swings, m g / L = 5 × 9.8202 / 11 = 4.464 N/m. The latitude is a secondary-source input (`docs/project/sources/TO_READ.md`). The step is 1 ms and the run stops at 0.5 s. The frame is the floor's, turning, with its forces counted. In the scene's own frame, fixed among the stars, the bob swings along x and its plane never turns.

t = 0. The spring reads `stretch 0.1 ± 2.9e-17 m, tension 0.4464 ± 1.8e-16 N`, which is 4.464 × 0.1. The Frame tab reads for the bob `x' = (0.1, 0) m`, `v' = (0, -5.48975e-6) m/s`, `a' = (-0.08928, 0) m/s^2`, the real force `(-0.4464, 0) N`, a Coriolis force of `(-3.01373e-9, 0) N` and a centrifugal force of `(1.50687e-9, 0) N`. By hand the bob at rest in the scene moves in the floor's frame at v' = −ω k × x' = −5.48975 × 10⁻⁵ × (0, 0.1) = (0, −5.48975 × 10⁻⁶) m/s. The acceleration is −0.4464 N over 5 kg, −0.08928 m/s².

t = 0.25. The bob is at `x = (0.0972338 ± 1.1e-5, 0) m` in the scene, with the calculator's `(0.0972229 ± 4.5e-17, 0) m`. The swing has angular frequency sqrt(4.464/5) = 0.94488 rad/s, and 0.1 cos(0.94488 × 0.25) = 0.097223 m. Read from the floor it has left the x axis: `x' = (0.0972338 ± 1.1e-5, -1.33447e-6 ± 1.5e-10) m`, `v' = (-0.0221155 ± 1.1e-5, -5.03437e-6 ± 7.6e-10) m/s`, and the Coriolis force is `(-2.76374e-9 ± 4.2e-13, 1.21408e-5 ± 5.8e-9) N`, across the velocity.

t = 0.5. `Stopped at t = 0.5 s.` The bob is at `x = (0.0890659 ± 2.2e-5, 0) m` in the scene, by hand 0.1 cos(0.47244) = 0.089046 m. On the floor `x' = (0.0890659 ± 2.2e-5, -2.44475e-6 ± 6.1e-10) m` and `v' = (-0.0430074 ± 2.1e-5, -3.70899e-6 ± 1.8e-9) m/s`. The Coriolis force is `(-2.03614e-9 ± 9.9e-13, 2.361e-5 ± 1.2e-8) N`; by hand −2 m ω k × v' = −2 × 5 × 5.48975 × 10⁻⁵ × (3.70899 × 10⁻⁶, −0.0430074) has y component +2.361 × 10⁻⁵ N. The bearing of the bob on the floor turns at x' × v' / |x'|². By hand that is (0.0890659 × (−3.70899 × 10⁻⁶) − (−2.44475 × 10⁻⁶) × (−0.0430074)) / 0.0890659² = −5.4897 × 10⁻⁵ rad/s. For a swing through the centre, x × v = 0 in the scene, and the rate is exactly −Ω sin λ = −5.48975 × 10⁻⁵ rad/s, which is 11.3234 ± 0.014 degrees an hour, clockwise: the sense opposite to the floor's. A full turn takes 360 / 11.3234 = 31.79 hours.

The Evidence table. Below the run it reads this rate beside Foucault's cave, the one measured statement of the note: the cellar's plane turns less than once in 24 hours, 15 degrees an hour, 7.27221 × 10⁻⁵ rad/s, an upper limit with no standard uncertainty. The row for `Foucault's sine law on the turning Earth` gives the prediction `-5.4897455e-5 ± 6.8e-8 1/s` beside `Foucault's cave: the plane's turning, below a full turn in 24 hours`, measured `below 7.27220522e-5 1/s`; the separation reads `0.755 of the limit`, the least separation `0.754 of the limit`, and the verdict `allowed`. By hand 11.3234 / 15 = 0.755. A bound has no σ, so the separation is the size of the prediction over the bound, a share of it and no count of standard uncertainties (`docs/guides/data.md`); every rate from zero to 15 degrees an hour passes. The sine law is Foucault's prediction and has no row of measured values; the measured rates are the Blumenau runs of section 7, where the same law at 26.9° S gives 6.81 degrees an hour.

Uncount the forces. Untick `count the frame's forces`. At 0.5 s the bob's row reads `unexplained (-1.38808e-10 ± 4e-5, 4.72199e-6 ± 3.4e-9) m/s^2` and `no`: the Coriolis acceleration, 2.361 × 10⁻⁵ N over 5 kg, 4.72 × 10⁻⁶ m/s², lies across the swing and is left over. The range across the swing, 3.4 × 10⁻⁹ m/s², excludes zero. The range along the swing, 4 × 10⁻⁵ m/s², is the wire's pull through the place range. The heading reads `the first two laws fail for Bob`.

The model's limits. The 5 kg is borrowed, and the turning is the same for any mass. The frame turns in the plane, so only the vertical share Ω sin λ of the Earth's spin enters (A6.5). The wire's pull is its small-angle share, m g / L per metre, so the swing of 0.0091 rad (0.1 / 11) leaves the Airy precession of a finite swing, which grows with the amplitude, out. The floor turns as one rigid body and the pull acts at once (A5).

## 9. Thought experiments: [A satellite turns itself](preset:REACTION_WHEEL), [A couple and a push](preset:COUPLE_AND_PUSH), [Where the mass is](preset:WHERE_THE_MASS_IS)

[A satellite turns itself](preset:REACTION_WHEEL). Play it and select the Satellite. In 56 s its angle reaches −1.568 rad, 89.84°, while the Wheel inside it reaches 56 rad/s the other way. The Inspector reads their angular momenta, −28 and +28 kg m²/s; the system's reads zero within ± 8.1 × 10⁻¹² kg m²/s, and the Laws table angular momentum kept. Reset, end the satellite's torque, and play again: the system's angular momentum climbs to 28 kg m²/s, from a torque with no reaction. The run ends with the satellite still turning, at −0.056 rad/s: braking the wheel at the same torque turns it on, to 179.68° at 112 s, as the explainer reads.

[A couple and a push](preset:COUPLE_AND_PUSH). Play it. The upper plank turns in place, 4.5 rad and 3 rad/s at 3 s, its centre at (0, 2) m throughout; the lower one slides up to (0, −0.5) m at 1 m/s and does not turn. The same two 1 N thrusters give a torque of 2 N m and no net force, or a net force of 2 N and no torque.

[Where the mass is](preset:WHERE_THE_MASS_IS). Play it. At 2 s the 20 kg disc and the 2.5 kg dumbbell 2 m long both read 0.8 rad/s: their moments of inertia are both 2.5 kg m². The dumbbell 1 m long reads 3.2 rad/s, its I a quarter. All three read 2 kg m²/s of angular momentum, the torque times the time.

## 10. Rigid bodies built by hand

1. File > New scene > A plane, 2 axes. Rigid bodies turn in a plane; in a scene of three axes the Objects panel's Shape stays at a point.
2. In the Objects panel type a mass of 4 kg, choose Shape a disc and type 0.5 into the size field, then press Add body with mass: a wheel at the origin. Add a box: mass 2, position (2, 0), shape *a box*, size 1.2 and height 0.2. Add a dumbbell: position (−2, 0), shape *a dumbbell*, size 1.
3. Select the wheel. In the Inspector's Turning section type a torque name, motor, and a torque of 5, and press Set torque. Select the box and type a spin of 1 rad/s; select the dumbbell and type an angle of 0.7 rad.
4. Press Play. The wheel spins up, the box turns steadily, and the dumbbell stays at 0.7 rad. Every step checks each body's angle and spin against its own calculator; the readout shows them side by side.

Mid-run, press End torque for the wheel: it coasts at the spin it reached, and the readout's angular momentum stops growing. Every step here is a call in code: `add_rigid_body(..., shape=Disc(...))`, `set_torque(id, "motor", ...)`, `set_omega`, `set_orientation`.

## 11. Bodies turning in three axes: the engine

A body in the plane has one angle. In space its orientation takes three, and its spin need not stay about one axis: a racket's spin can swing over while its angular momentum keeps its direction in space. Tier 6's plane body refuses a scene of three axes (A6.5), so Tier 6 adds a second kind of body, which turns in three axes about a centre that stays put. The scene holds it as a system on its own clock (A6.21).

### Terms

*The principal axes* are the three axes through the centre along which the inertia tensor is diagonal. *The principal moments* I₁ ≤ I₂ ≤ I₃, in kg m², are the moments of inertia about those axes. *The inertia tensor* I gives the angular momentum from the spin, L = I ω, in the body's own axes (A6.15). *The spin* ω is the angular velocity read along those axes, in rad/s. *A polhode* is the curve, seen from the body, where the sphere of constant |L| meets the ellipsoid of constant energy: the tip of L runs round it. *The separatrix* is the polhode through the middle axis. *A quaternion* q, a unit one, holds the orientation and turns a vector of the body's axes into the scene's (A6.17).

With no torque, Euler's equations give the spin's rate in the body's axes (A6.16):

I ω̇ = −ω × (I ω)

and the angular momentum in space and the energy E = ½ ω · I ω are kept.

### Where the turning is shown

The five presets are in the Presets panel under Tier 6. Each opens its explainer in the Guide panel, and the Guide marks the paragraph for the moment the clock has reached. The sandbox does not yet draw a body in space: the main view reads `No systems in the scene`, and the Readings tab's Bodies table has no rows. The numbers in sections 12 to 16 are the explainers', each read from a run of its preset.

### Stepping

Each body is stepped by the Runge-Kutta method of order four in sub-steps of its own (A6.18). The error a step leaves out is estimated from a run at half the step, and the estimate is declared in the ranges. After every step the angular momentum and the energy must keep their values at the start, or the step fails (A6.21). The racket needs 1 ms sub-steps: at 5 ms the length of its quaternion drifts past 10⁻⁹, the check's limit (A6.17), within 4 s.

### The calculator

Jacobi solved Euler's equations with elliptic functions. The period of a polhode is T = 4 K(k) / p = 2π / (p M(1, k′)), where M is the arithmetic-geometric mean of 1 and k′. Its two iterates bracket M at every step, so the period has a proven range (A6.20). The growth rate of a spin about the middle axis is λ = Ω √((I₂ − I₁)(I₃ − I₂) / (I₁ I₃)).

The Scene call that makes such a body is `add_body_in_space(name, mass, moments, omega, sub_step, orientation=, orbiters=, shape=, watch=)`. Its `watch` names what its readings measure: the flip of the spin, a tumble, a swing or a pole.

## 12. The middle axis is unstable: [A racket flips over its middle axis](preset:TENNIS_RACKET_FLIP)

Load Tier 6: A racket flips over its middle axis. The title reads `Physics engine sandbox: Tier 6, rotation and rigid bodies: A racket flips over its middle axis`. Press Play: the run stops at 4 s, as the stop field reads. The racket is a solid ellipsoid of 0.3 kg with semi-axes 0.34 m along the handle, 0.14 m across the strings and 0.012 m through the face (the explainer's chosen figures). Its principal moments follow from m (b² + c²) / 5 and its kin: I₁ = 0.00118464, I₂ = 0.00694464 and I₃ = 0.008112 kg m². The handle's axis is the least moment, the axis across the strings the middle one and the normal to the face the greatest. The spin is 2 turns a second, 12.5664 rad/s about the middle axis, with a slip of 0.125664 rad/s about the handle. The calculator gives the polhode's period as 2.27758713 ± 8.4 × 10⁻⁸ s, and the slip about the middle axis grows at first as e^{λt}, with λ = 10.5115 s⁻¹.

At t = 0.569 s, the spin about the strings' axis passes through zero at 0.56939 ± 0.01 s, by the line between two samples. The sample at 0.57 s reads ω = (12.4903, −0.0797, −10.6020) rad/s: the racket turns about an axis between its handle and the normal to its face. Its angular momentum keeps its size, 0.087269 kg m²/s, now carried mostly about the face's normal, I₃ ω₃.

At t = 1.14 s, ω = (0.125674, −12.5664, 0.00135) rad/s: the spin about the strings' axis has the same size and the opposite sign. The face has turned over. Half the calculator's period is 1.13879 s.

At t = 4 s, the spin has changed sign four times, at 0.5694, 1.7082, 2.8470 and 3.9858 s. Their spacing gives the period 2.27758743 ± 0.013 s, beside the calculator's 2.27758713 s. L reads (0.000148866273, 0.08726892, −3.6 × 10⁻¹¹) kg m²/s against (0.000148866253, 0.08726892, 0) at the start, and the energy stays 0.54833615 J. The status line reads `Stopped at t = 4 s; the clock reads 4 ± 4.3e-16 s.`

### What it shows

The flip is free motion. The angular momentum stays fixed in space while the racket turns over around it, because the polhode through the middle axis runs to the far side of the body before it returns. About the least and the greatest axes the polhodes are small loops, and a slip stays small (section 13).

### Try

In the explainer's code, change the handle's slip, `turns * 0.01`, to `turns * 0.001`: the flips come later and farther apart, as the period grows with the logarithm of 1/k′. Put the whole spin on the handle or on the face's axis: the spin stays put.

## 13. The three polhodes: [Poinsot's polhodes](preset:POINSOT_CONSTRUCTION)

Load Tier 6: Poinsot's polhodes. Three bodies of 1 kg, with moments of 1, 2 and 3 kg m², start with spins near their least, middle and greatest axes: ω = (0.95, 0, 0.104083) rad/s, (0.03, 0.4995, 0) rad/s and (0, 0.15, 0.317980) rad/s. Their angular momenta are 1, 0.99945 and 1 kg m²/s. The calculator gives their periods as 11.5608496 ± 3.9 × 10⁻⁸ s, 58.197261 ± 2 × 10⁻⁷ s and 19.4078238 ± 6.4 × 10⁻⁸ s. Seen from each body, the tip of L runs on the sphere |L| = const and on the ellipsoid L₁²/I₁ + L₂²/I₂ + L₃²/I₃ = 2E, so it runs along their meeting (Poinsot's construction, A6.16).

At t = 70 s, the run reads each period from the sign changes of ω₂: 11.5608498 ± 0.018 s, 58.1972608 ± 0.2 s and 19.4078238 ± 0.033 s, each beside its calculator's period. The body near the middle axis keeps L = (0.030000004, 0.999, 3.2 × 10⁻⁹) kg m²/s against (0.03, 0.999, 0) at the start: |L| stays 0.99945 to 4 × 10⁻⁹, the size its start gave it, √(0.03² + 0.999²). The body near the greatest axis keeps L = (−9.2 × 10⁻¹⁰, 0.3, 0.953939202) kg m²/s against (0, 0.3, 0.953939201). The status line reads `Stopped at t = 70 s; the clock reads 70 ± 8.7e-15 s.`

### What it shows

Near the least and the greatest axes the polhodes are small loops, and the spin keeps close to its axis. The polhode through a start near the middle axis runs to the other side of the body, and its period, 58.2 s, is five times the least axis's: near the separatrix the period grows without bound. The racket's flip is this (section 12).

### Try

In the explainer's code, move the middle body's start closer to its axis, ω₁ from 0.03 to 0.003 rad/s: its period grows by a few tens of seconds.

## 14. A free tumble: [Toutatis tumbles](preset:TOUTATIS_TUMBLES)

Load Tier 6: Toutatis tumbles. In December 1992 the asteroid 4179 Toutatis passed close to the Earth, and R. S. Hudson and S. J. Ostro turned its radar echoes into a shape and a motion (Science, 1995). The preset takes Toutatis as a uniform solid ellipsoid of its three sides, 4.60 × 2.40 × 1.92 km, with semi-axes 2.30, 1.20 and 0.96 km. Its moments stand as 2.3616 : 6.2116 : 6.73, the long axis least. Its mass, 5 × 10¹³ kg, is chosen. The two observed periods set the state: 5.41 days about the long axis, and 7.35 days on average for the long axis to circle the angular momentum.

At t = 0 s, L = (5.04126945, 0, 3.92353695) × 10¹⁴ kg m²/s, and the long axis stands 37.89° from L. The spin is ω = (2.13468 × 10⁻⁵, 0, 5.82992 × 10⁻⁶) rad/s along the long, middle and short axes. The calculator gives the polhode's period from this state as 467424 ± 0.0019 s, 5.41000 days.

At t = 40 days, the run's polhode period, from the sign changes of the middle spin, is 467424.018 ± 1100 s. The long axis's azimuth round L, over whole periods of the polhode, gives 635038.7 ± 7200 s, 7.34998 days. L reads (5.04127016, −2.1 × 10⁻⁷, 3.92353569) × 10¹⁴ kg m²/s. The status line reads `Stopped at t = 3.456e+06 s; the clock reads 3456000 s.`

The Evidence tab sets both periods beside the abstract's 5.41 and 7.35 days, with no standard uncertainty for either, so both verdicts read "undecided": the two periods are the preset's inputs, read back.

### What it shows

A tumble is free motion: a body whose spin lies off its principal axes keeps L fixed and lets its axes wander round it. A real rock flexes as it turns and loses energy, which carries it in time to a spin about its greatest axis; the rigid body loses none.

### Try

In the explainer's code, change the ratio of the two periods: below about 1.4, the long-axis loops need L²/(2E) nearer I₁, and the long axis stands closer to L.

## 15. A swing about the line to the Earth: [The Moon's free libration](preset:MOON_LIBRATION)

Load Tier 6: The Moon's free libration. The Moon keeps one face to the Earth, its long axis held near the line to the Earth by the pull that differs across it. Lunar laser ranging finds a free swing in longitude, with a period of 1056.13 days and an amplitude of 1.296 arcseconds (N. Rambaux and J. G. Williams, 2011). The Moon is a body in space whose moments are C(1 − 2γ), C(1 − γ) and C, with C = 8.7 × 10³⁴ kg m² (chosen) and γ = (B − A)/C = (227.7317 ± 0.0042) × 10⁻⁶. The Earth circles it at the sidereal month, on the radius that Kepler's third law gives with the IERS GM. The Moon starts turning at the orbit's rate n with its long axis 1.296″ from the line to the Earth.

The calculator's period is T = 2π / (√(GM/r³) √(3γ)) (A6.20). With the Earth's own pull it is 90866482.3 s, 1051.6954 days; with n² in place of GM/r³, as the textbook form writes it, 90312754.7 s, 1045.2865 days.

At t = 1600 days, the swing angle crosses zero three times. Their spacing gives the period 90866475.7 ± 170000 s, 1051.695 ± 2 days, beside the calculator's 1051.6954. The greatest swing is 6.28322 × 10⁻⁶ rad, 1.2960″, as it started. The status line reads `Stopped at t = 1.3824e+08 s; the clock reads 1.3824e8 s.`

The Evidence tab sets the calculator's period beside the laser data's 1056.13 days, which carry no uncertainty, so the verdict reads "undecided". The calculator's 1051.70 days lies 4.43 days short of 1056.13. The textbook form lies 10.84 days short, and 6.41 of those days are the Moon's own mass, which shortens the month for a given distance and leaves the Earth's pull alone. The rest comes from what the model leaves out: the orbit's eccentricity, 0.0549, which changes the mean torque by terms of order e², and the Sun's pull on the orbit. γ's σ of 0.0042 × 10⁻⁶ moves the prediction by 0.0097 days.

### Try

In the explainer's code, start the swing at 1000 times 1.296″: the period grows as a pendulum's does with its amplitude, here in 2φ.

## 16. The turning of the spin axis: [The precession of the equinoxes](preset:PRECESSION_OF_THE_EQUINOXES)

Load Tier 6: The precession of the equinoxes. Hipparchus, comparing his star places with those of Timocharis, found the equinoxes moving backward along the zodiac. Ptolemy quotes his rate as "not less than 1/100th of a degree" a year, 36 arcseconds. The Earth is a body in space whose moments come from J₂ = 1.0826359 × 10⁻³ and the dynamical flattening H = 3273795 × 10⁻⁹ (IERS Conventions, 2010). Its spin axis is tilted by ε = 84381.406″ from the pole of the ecliptic, and it spins at ω = 7.292115 × 10⁻⁵ rad/s. The Sun, at 1 au, and the Moon, at the sidereal month, circle it in the ecliptic. The step is 900 s, and the samples are a quarter day apart, so that the 1461st ends the run on a Julian year, 365.25 days.

The calculator's averaged rate is dψ/dt = −(3/2) Σ (GM/a³) H cos ε / ω (A6.20). The Sun's GM/a³ is 3.964 × 10⁻¹⁴ s⁻², the Moon's 8.608 × 10⁻¹⁴ s⁻², two thirds of the whole. The calculator gives −7.76783169 × 10⁻¹² ± 2.8 × 10⁻²⁴ rad/s, 50.5625″ a year.

At t = 365.25 days, the fitted rate is −7.76781096 × 10⁻¹² rad/s, 50.5624″ a year, three parts in a million from the calculator's averaged rate. L has turned from (0, −2.33047136, 5.37528823) × 10³³ to (−5.74 × 10²⁹, −2.33046878, 5.37528933) × 10³³ kg m²/s, and its size is unchanged within 2 × 10⁻⁹. The clock reads 31557600 s, 365.25 days, the end that was set.

The Evidence tab sets the rate against IERS's, 7.74052769 × 10⁻¹² rad/s with a standard uncertainty of 6.15 × 10⁻¹⁹ rad/s: the separation is 4.44 × 10⁴σ, and the verdict reads "disagrees". Hipparchus's bound has no uncertainty, so its row reads "undecided".

### The corrections

The rate, 50.56″ a year, lies 0.18″ above IERS's 50.385″ a year, and four corrections close nearly all of the gap. Each is counted by hand from NASA's fact sheets, a hand estimate. The Moon's mean distance is 384 400 km, 348 km inside Kepler's radius for its month, since the Sun's pull on its orbit weakens the Earth's hold: +0.094″ a year. The Moon's orbit is tilted 5.145° to the ecliptic, and averaged over the 18.6-year turning of its nodes its share falls by the factor 1 − (3/2) sin² i = 0.98795: −0.419″. Its eccentricity, 0.0549, raises its mean torque by (1 − e²)^(−3/2) = 1.00454: +0.156″. The Earth's eccentricity, 0.0167, raises the Sun's share by 1.00042: +0.007″. The sum, 50.400″ a year, lies 0.015″ above IERS's rate: the size of the terms of the next order, which this count leaves out, among them the planets' pull and the relativistic precession of the Earth's frame.

### Try

In the explainer's code, remove the Moon from the build: the rate falls to a third, 15.9″ a year, the Sun's share. Set H to zero: a round Earth does not precess.

## 17. The limit: boxes that strike at a corner

Drop a spinning box onto another and the outcome depends on where they touch: a blow through the centre moves a box, and a blow at a corner moves and spins it. Tier 6's bodies have shapes, but nothing finds where two shapes touch, and a rigid body with a radius still collides by Tier 4's rule, along the line of centres, without turning. `tests/test_tier6_spinning_boxes.py` records the limit: it asks for the point where the boxes touch and fails, as expected. Contact points and the impulses at them are Tier 7's.

The engine also answers Tier 5's limit, the tumbling asteroid, where the sandbox cannot yet: a dumbbell pulled by a planet is turned toward the line between them, its spin and its orbit keeping their angular momentum together (`tests/test_tier6_rotation.py`, `physics/rotation/turning.py`).

The three-axis presets have limits of their own. Their bodies are rigid (A6.14), so Toutatis loses no energy by flexing, and its spin does not settle about its greatest axis. Their centres stay put, and their orbiters run on circles in fixed planes: the Moon's eccentricity, 0.0549, and the turning of its nodes are left out of the libration and the precession. The sandbox does not yet draw any of them (section 11).

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy) and Lecture 20 (angular momentum, torques), as archive.org/details/MIT8.01F99 lists them. For the three-axis presets, as their explainers cite them: L. Euler, Mémoires de l'Académie des sciences de Berlin 14 (1765); L. Poinsot, Théorie nouvelle de la rotation des corps (1834); L. D. Landau and E. M. Lifshitz, Mechanics, §37; H. Goldstein, C. P. Poole and J. L. Safko, Classical Mechanics, chapter 5; R. S. Hudson and S. J. Ostro, Science 270 (1995); N. Rambaux and J. G. Williams, Celestial Mechanics and Dynamical Astronomy 109 (2011); J. G. Williams et al., Journal of Geophysical Research: Planets 119 (2014); IERS Conventions (2010); Ptolemy's Almagest VII.2 and Newton's Principia, Book III, Proposition 39; NASA's Moon and Earth Fact Sheets.

Next: Tier 7, shapes that touch.
