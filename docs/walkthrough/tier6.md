# Tier 6 in the sandbox: rotation and rigid bodies

Up to Tier 5 every body was a point: it had a place and a velocity, and no way to face anywhere or turn. Tier 6 gives a body with a mass a shape, and with it a moment of inertia, an angle and a spin, turned by torques. This walkthrough takes the five Tier 6 presets in order, then builds rigid bodies by hand, and ends with what Tier 6 cannot do. At each moment it sets the number the sandbox prints beside the number worked from the formula. The physics is argued in `docs/tier_notes/tier6.md`.

**Terms.** The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md` and used here as there. Tier 6 adds these. *A rigid body* is a body with a mass and a shape that keeps its shape. *Its angle* θ is the direction of its own x axis, in radians counterclockwise from the scene's. *Its spin* ω is its angular velocity, in rad/s. *A torque* τ, in newton metres, is the turning effect of a force applied off the centre, r × F. *The moment of inertia* I, in kg m², is the body's resistance to a change of spin, set by its mass and its shape. *Angular momentum* is I ω.

**Where the turning is shown.** Select a rigid body: the Inspector's readout adds rows for its `shape`, `angle θ` (in radians and degrees), `spin ω`, `angular acceleration α = τ/I`, `moment of inertia I`, each named torque, `angular momentum I ω`, `rotational energy ½ I ω²`, and the turning calculator's `calculator angle` and `calculator spin`. Below the forces, the Inspector's **Turning** section types the angle and the spin and sets or ends a named torque. The view draws each rigid body at its true size, turned to its angle; a disc carries a line from its centre along its own x, so its turning shows.

**The path.**

1. Turning with no torque: [A wheel keeps its spin](preset:SPINNING_WHEEL)
2. A torque spins a body up: [A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL)
3. A torque against the spin: [A braked flywheel](preset:BRAKED_FLYWHEEL)
4. The shape decides the moment of inertia: [One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES)
5. Moving and turning at once: [A spinning baton thrown up](preset:SPINNING_BATON)
6. Rigid bodies built by hand
7. The limit: boxes that strike at a corner

## 1. Turning with no torque: [A wheel keeps its spin](preset:SPINNING_WHEEL)

Load **Tier 6: A wheel keeps its spin**. The title reads `Physics engine sandbox: Tier 6, rotation and rigid bodies: A wheel keeps its spin`. The **Wheel**, a 2 kg disc of radius 0.5 m, sits at the origin spinning at 3 rad/s. By hand, I = ½ m r² = ½ × 2 × 0.25 = 0.25 kg m², its angular momentum I ω = 0.75 kg m²/s and its rotational energy ½ I ω² = 1.125 J. Press **Play** and watch the line on the disc go round, once every 2π/3 = 2.09 s.

*t = 1.* The readout gives `angle θ` `3 ± 8.5e-15 rad  (171.887°)` beside the `calculator angle` `3 ± 3.2e-16 rad`, `spin ω` `3 rad/s`, `angular acceleration α = τ/I` `0 rad/s²`, `angular momentum I ω` `0.75 kg m^2/s`, `rotational energy ½ I ω²` `1.125 J`. With no angular acceleration forward Euler leaves nothing out, and the angle's range is rounding alone.

*t = 5.* `15 ± 2e-13 rad  (859.437°)`, 2.39 turns, beside the calculator's `15 ± 1.6e-15 rad`. The system's line reads `Mechanical energy 1.125 J, at the start 1.125 J: kept.`: the system's kinetic energy now counts the spin.

## 2. A torque spins a body up: [A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL)

A 4 kg disc of radius 0.5 m at rest, with a named torque "motor" of 5 N m, stepped every 1 ms. By hand: I = 0.5 kg m², α = τ / I = 10 rad/s², ω = α t and θ = ½ α t².

*t = 1.* `angle θ` `4.995 ± 0.005 rad`, `spin ω` `10 ± 1.7e-13 rad/s`, `torque motor` `5 N m`, `calculator angle` `5 ± 1.3e-15 rad`. Forward Euler turns the wheel each step at the spin the step began with, so it lags the true angle by ½ α t dt = ½ × 10 × 1 × 0.001 = 0.005 rad, and declares exactly that in the range, whose top end is the calculator's 5 rad. The torque is written in newton metres: its dimension is a joule's, and the sandbox names it by what it is.

*t = 2.* `19.99 ± 0.01 rad`, `20 ± 9.3e-13 rad/s`, `angular momentum I ω` `10 ± 4.6e-13 kg m^2/s`, `rotational energy ½ I ω²` `100 ± 9.3e-12 J`. By hand, the angular momentum gained is τ t = 10 kg m²/s, and the motor's work, τ θ = 5 × 20 = 100 J, is the rotational energy. The system's line says the energy *changed*: the motor drives from outside.

**Reset**, choose *Velocity Verlet* in the toolbar and run again: the angle at 2 s reads 20 rad, its range rounding alone. Under a torque constant through each step, Verlet's turn is exact.

## 3. A torque against the spin: [A braked flywheel](preset:BRAKED_FLYWHEEL)

A 20 kg flywheel of radius 0.3 m spinning at 50 rad/s, braked by −9 N m. By hand: I = ½ × 20 × 0.09 = 0.9 kg m², α = −10 rad/s², ω = 50 − 10t, and it would stop at 5 s.

*t = 2.* `angle θ` `80.01 ± 0.01 rad` against the calculator's `80 ± 2.9e-14 rad`; `spin ω` `30 ± 3.9e-12 rad/s`; `angular momentum I ω` `27 ± 3.5e-12 kg m^2/s`. Euler's angle now leads the true one, by ½ |α| t dt = 0.01 rad: slowing down, it turns each step at the faster spin the step began with.

*t = 4.5.* The scene stops: `123.7725 ± 0.023 rad` against `123.75 ± 9.7e-14 rad`, spinning at `5 ± 6.3e-12 rad/s`, with `11.25 ± 2.9e-11 J` of rotational energy. The system's line: `Mechanical energy 11.25 ± 2.9e-11 J, at the start 1125 ± 4.4e-13 J: CHANGED.` The brake took 1113.75 J, its torque times the angle, 9 × 123.75.

The time to stop is I ω / τ = 0.9 × 50 / 9 = 5 s: the angular momentum over the torque, as a car's stopping time is its momentum over the braking force.

## 4. The shape decides the moment of inertia: [One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES)

Three bodies of 6 kg each, a **Disc** of radius 0.5 m, a **Square** 1 m on a side and a **Rod** 1 m long, each twisted by 1 N m. Select each in turn at the stop:

| Body | `moment of inertia I` | `angular acceleration α = τ/I` | `spin ω` at 2 s | `angular momentum I ω` |
|---|---|---|---|---|
| Disc | `0.75 kg m^2` | `1.333333333 ± 1.1e-16 rad/s²` | `2.666666667 ± 1.5e-13 rad/s` | `2 ± 1.1e-13 kg m^2/s` |
| Square | `1 kg m^2` | `1 rad/s²` | `2 ± 1.1e-13 rad/s` | `2 ± 1.1e-13 kg m^2/s` |
| Rod | `0.5 kg m^2` | `2 rad/s²` | `4 ± 2.2e-13 rad/s` | `2 ± 1.1e-13 kg m^2/s` |

By hand: ½ m r² = 0.75, m (w² + h²)/12 = 6 × 2/12 = 1 and m L²/12 = 0.5 kg m². The farther the mass lies from the centre, the larger I and the slower the body turns: the square's corners put mass farther out than the disc's rim. Each gains the same angular momentum, the torque times the time, 2 kg m²/s, and turns at the rate its shape allows.

## 5. Moving and turning at once: [A spinning baton thrown up](preset:SPINNING_BATON)

A 0.5 kg baton, a rod 0.8 m long, thrown up at (2, 9.8) m/s from 1.5 m, spinning at 12.566 rad/s, two turns a second, on the Earth, under *Velocity Verlet*. Turn on View > **Trace path** and the strobe: the centre's marks trace a parabola while the baton turns at each. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0353 m/s² to a body's acceleration, 0.36% of its pull, at 10 m/s, the fastest a body moves; the ranges are the model's and leave it out.

*t = 1.* The centre just past its top, `(1.99999949 ± 6.2e-13, 6.38989441 ± 3e-8) m`; by hand 1.5 + 9.8²/(2 × 9.82022) = 6.3899 m at 0.99794 s. `angle θ` `12.566 ± 2.7e-13 rad  (719.979°)`, two full turns.

*t = 1.996.* The centre is back at 1.5 m: the Events row reads `Baton reaches y = 1.5 m`, noticed `1.996 ± 2.6e-16 s`, window `1.995 to 1.996 s`, calculator `1.99588222 ± 4.2e-6 s`, `validated`; by hand 2 × 9.8/9.82022 = 1.99588 s. The angle reads `25.081736 ± 6.4e-13 rad` beside the calculator's `25.081736 ± 6.6e-15 rad`: just short of four turns, and the spin never changed. The engine applies the weight at the centre of mass, with no torque about it, so the throw and the spin go on separately. The centre reads `(3.99199591 ± 1.5e-12, 1.49886574 ± 1.2e-7) m`: under the Earth's pull, which varies, Verlet carries the World's estimate of its error. The system's line says the momentum *changed*, by the weight's impulse, and the energy, kinetic (both kinds) plus potential, `34.4805572 ± 1.8e-6 J`, is *kept*.

## 6. Thought experiments: [A satellite turns itself](preset:REACTION_WHEEL), [A couple and a push](preset:COUPLE_AND_PUSH), [Where the mass is](preset:WHERE_THE_MASS_IS)

[A satellite turns itself](preset:REACTION_WHEEL). Play it and select the Satellite. In 56 s its angle reaches −1.568 rad, 89.84°, while the Wheel inside it reaches 56 rad/s the other way. The Inspector reads their angular momenta, −28 and +28 kg m²/s; the system's reads zero within ± 8.1 × 10⁻¹² kg m²/s, and the Laws table angular momentum kept. Reset, end the satellite's torque, and play again: the system's angular momentum climbs to 28 kg m²/s, from a torque with no reaction.

[A couple and a push](preset:COUPLE_AND_PUSH). Play it. The upper plank turns in place, 4.5 rad and 3 rad/s at 3 s, its centre at (0, 2) m throughout; the lower one slides up to (0, −0.5) m at 1 m/s and does not turn. The same two 1 N thrusters give a torque of 2 N m and no net force, or a net force of 2 N and no torque.

[Where the mass is](preset:WHERE_THE_MASS_IS). Play it. At 2 s the 20 kg disc and the 2.5 kg dumbbell 2 m long both read 0.8 rad/s: their moments of inertia are both 2.5 kg m². The dumbbell 1 m long reads 3.2 rad/s, its I a quarter. All three read 2 kg m²/s of angular momentum, the torque times the time.

## 7. Rigid bodies built by hand

1. **File > New scene > A plane, 2 axes.** Rigid bodies turn in a plane; in a scene of three axes the Objects panel's **Shape** stays at *a point*.
2. In the Objects panel type a mass of 4 kg, choose **Shape** *a disc* and type 0.5 into the size field, then press **Add body with mass**: a wheel at the origin. Add a box: mass 2, position (2, 0), shape *a box*, size 1.2 and height 0.2. Add a dumbbell: position (−2, 0), shape *a dumbbell*, size 1.
3. Select the wheel. In the Inspector's **Turning** section type a torque name, motor, and a torque of 5, and press **Set torque**. Select the box and type a spin of 1 rad/s; select the dumbbell and type an angle of 0.7 rad.
4. Press **Play**. The wheel spins up, the box turns steadily, and the dumbbell stays at 0.7 rad. Every step checks each body's angle and spin against its own calculator; the readout shows them side by side.

Mid-run, press **End torque** for the wheel: it coasts at the spin it reached, and the readout's angular momentum stops growing. Every step here is a call in code: `add_rigid_body(..., shape=Disc(...))`, `set_torque(id, "motor", ...)`, `set_omega`, `set_orientation`.

## 8. The limit: boxes that strike at a corner

Drop a spinning box onto another and the outcome depends on where they touch: a blow through the centre moves a box, and a blow at a corner moves and spins it. Tier 6's bodies have shapes, but nothing finds where two shapes touch, and a rigid body with a radius still collides by Tier 4's rule, along the line of centres, without turning. `tests/test_tier6_spinning_boxes.py` records the limit: it asks for the point where the boxes touch and fails, as expected. Contact points and the impulses at them are Tier 7's.

The engine also answers Tier 5's limit, the tumbling asteroid, where the sandbox cannot yet: a dumbbell pulled by a planet is turned toward the line between them, its spin and its orbit keeping their angular momentum together (`tests/test_tier6_rotation.py`, `engine/tier6_rotation/turning.py`).

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia, rotational kinetic energy) and Lecture 20 (angular momentum, torques), as archive.org/details/MIT8.01F99 lists them.
