# Tier 3 in the sandbox: work, energy and power

Tier 2 moved bodies with forces and ended with two billiard balls that passed through each other; contact waits for Tier 4. Tier 3 measures what Tier 2's forces do: the work each force does over a displacement, the kinetic energy a body carries, the potential energy the field gives it, and the rate of a force's work, its power. Energy is read from the scene after each step, and nothing in a step uses it (A3.9): every scene here is a Tier 2 scene, read a new way. This walkthrough takes the seventeen Tier 3 presets in an order where each builds on the last: a fall, a push, energy turning from one kind to the other, energy that fixes a speed, the weight's work by any path, work along a slant, power, negative work, two forces and a pair, the third axis, and last the drift of forward Euler's energy. It then keeps an energy account by hand and ends with what Tier 3 cannot do. At every moment that matters it sets the number worked by hand beside the number the sandbox prints. The physics is argued in `docs/notes/tier_notes/tier3.md`; each preset's explainer gives its own moments in more detail.

## Terms

The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md` and used here as there; Tier 1 added a vector and *a component*, Tier 2 *a body with a mass*, *a named force*, *the net force*, the field and a pair. Tier 3 adds these. *The dot product* of two vectors is the sum of the products of their components, F · d = F_x d_x + F_y d_y (+ F_z d_z). *Work* is a force dotted with the displacement it acts over, W = F · d, in joules (1 J = 1 N m). *Kinetic energy* is K = ½ m v · v. *Potential energy* in the field is U = −m g · (x − x_ref), zero at the scene's origin (A3.8): m g h at a height h above it. *Mechanical energy* is E = K + U. *Power* is a force dotted with the velocity, P = F · v, in watts (1 W = 1 J/s). *The work–energy theorem* says the total work done on a body is the change in its kinetic energy, W = ΔK.

## Reading the numbers

Text in `code` is copied from the sandbox, exactly as it prints it, read from a run of the preset at the moment named; numbers outside code are worked by hand. The Energy tab gives every energy, work and power to 10 significant digits and its radius to 2; the energy graph's line gives the mechanical energy to 8. The Readings, the Inspector and the Events table read as at Tier 2.

## Where energy is shown

Once a scene has a body with a mass, the Readings dock gains an Energy tab and the graphs gain an Energy tab. Select a body. The Readings' Energy tab heads itself with the body and its mass, then gives three tables: its energy now (`kinetic K`, `potential U`, `mechanical E = K + U`); the work done on it since the account began (`by` each named force, `by its weight`, `total work W` and `change in kinetic energy ΔK`), with a verdict beneath, `W = ΔK  ✓ agrees within their ranges, since t = 0 s`; and its power now, F · v (`of` each named force, `of its weight`, `of the net force`). The Energy graph draws K, U and E against time above, and below, at a scale of its own, E alone beside a dashed line at its value at the start, with a line giving it now and at the start and the change between their nominal values.

## The path

1. The energy of a fall: [Energy of a dropped ball](preset:DROP_ENERGY)
2. A push's work, and its power: [Work on a pushed block](preset:BLOCK_WORK)
3. Kinetic into potential and back: [Energy of a ball thrown up](preset:THROWN_UP_ENERGY), [Energy of a launched ball](preset:LAUNCH_ENERGY)
4. Energy fixes a speed: [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION), [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY)
5. The weight's work, by any path, from any zero: [The weight's work, by two paths](preset:WORK_BY_WEIGHT), [Where potential energy is zero](preset:ZERO_OF_POTENTIAL)
6. Work along a displacement: [Work done by a sideways push](preset:SIDEWAYS_WORK)
7. Power: [A car's power](preset:CAR_POWER), [One work, two powers](preset:SAME_WORK_TWO_RATES)
8. Negative work: [Braking: work taken away](preset:BRAKING_WORK)
9. Two forces, and a pair: [The work on a rocket](preset:ROCKET_WORK), [Skaters pushing apart](preset:PUSH_APART)
10. Three axes: [Kicks in three directions](preset:KICKS_IN_SPACE), [A drone's slanted thrust](preset:DRONE_CLIMB)
11. Forward Euler's drift: [Euler's energy drift](preset:EULER_ENERGY_DRIFT)
12. Thought experiments: a crash as a fall, work seen from a train, the pull switched on mid-flight
13. An energy account kept by hand
14. The limit: a hundred seconds of drift

## 1. The energy of a fall: [Energy of a dropped ball](preset:DROP_ENERGY)

### Load it

Presets > Tier 3: Energy of a dropped ball, or `python3 -m viz --preset DROP_ENERGY`. The title reads `Physics engine sandbox: Tier 3, work and energy: Energy of a dropped ball`. A 2 kg ball hangs at (0, 20) m, on the Earth, stepped every 0.1 ms: the spec's first Tier 3 scenario. The Readings' tab bar now offers Energy, and so do the graphs. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

At t = 0 s, choose the Readings' Energy tab: `kinetic K` `0 J`, `potential U` `392.8077012 ± 2.4e-6 J`, `mechanical E = K + U` `392.8077012 ± 2.4e-6 J`; the work account reads `by its weight` `0 ± 4.7e-6 J`, `total work W` `0 ± 4.7e-6 J`, `change in kinetic energy ΔK` `0 J`, and the verdict `W = ΔK  ✓ agrees within their ranges, since t = 0 s`. By hand the Earth's potential energy 20 m up is m G M (1/R − 1/(R + h)) = m g₀ h R/(R + h) = 2 × 9.82022 × 20 × (1 − 3.1 × 10⁻⁶) = 392.8077 J; its range is the range of the Earth's G M. Beneath the clock the Readings read the ball as a system: `Mechanical energy 392.807701 ± 2.4e-6 J, at the start 392.807701 ± 2.4e-6 J: kept.`

### One step

By hand the ball moves at 9.82016 × 0.0001 = 0.000982016 m/s, so K = ½ × 2 × 0.000982016² = 9.6436 × 10⁻⁷ J, and Euler left it at 20 m. The Energy tab: `kinetic K` `9.643557588e-7 ± 3.5e-14 J`, `potential U` `392.8077012 ± 4.3e-6 J`, `mechanical E = K + U` `392.8077022 ± 4.3e-6 J`, `by its weight` `0 ± 6.7e-6 J`. Euler moved the ball at the velocity the step began with, none, so the weight did no work over its displacement. The power of the weight, F · v, reads `0.01928711518 ± 4.6e-10 W`: 19.6403 N × 0.000982016 m/s.

At t = 0.5 s, by hand the true ball falls at 4.91008 m/s, K = ½ × 2 × 4.91008² = 24.1089 J, and is 1.2275 m down. The Readings: `(0, 18.7727252 ± 0.00025) m` against the calculator's `(0, 18.7724798 ± 1e-7) m`. The Energy tab: `kinetic K` `24.10890016 ± 9e-7 J`, `potential U` `368.7036229 ± 0.0096 J`, `mechanical E = K + U` `392.812523 ± 0.0096 J`, whose range holds 392.8077 J; `by its weight` `24.10407838 ± 0.0096 J` against `change in kinetic energy ΔK` `24.10890016 ± 9e-7 J`. Euler's position runs high by the 0.000245 m it declares, so the weight's work runs short by 19.64 × 0.000245 = 0.0048 J and the energy's nominal value high by as much. The potential energy's range, ± 0.0096 J, is twice that: the potential is worked out from the distance to the Earth's centre, a square root, whose range the engine bounds at twice the least it could be. The verdict still reads `W = ΔK  ✓`. The power: `of its weight` `96.43562541 ± 2.4e-6 W`, 19.6403 × 4.91008.

At t = 1 s, `kinetic K` `96.43567494 ± 3.7e-6 J`, `potential U` `296.3816699 ± 0.019 J`, `mechanical E = K + U` `392.8173448 ± 0.019 J`; the weight's power `192.8715481 ± 5.1e-6 W`, twice as large at twice the speed.

At t = 2 s, `kinetic K` `385.7438888 ± 1.6e-5 J`, by hand ½ × 2 × 19.6404²; `potential U` `7.083099547 ± 0.039 J`; `mechanical E = K + U` `392.8269883 ± 0.039 J`.

At t = 2.0183 s, `Stopped when Ball reaches y = 0 m; the clock reads 2.0183 ± 2.5e-16 s.` The Events row: `Ball reaches y = 0 m`, `2.0183 ± 2.5e-16 s`, window `2.0182 to 2.0184 s`, calculator `2.01823009 ± 2.2e-6 s`, `validated`; v_y over the window `-19.821056 to -19.819091 m/s`. By hand the calculator, keeping the pull at 20 m, lands the ball at √(2 × 9.82016 × 20) = 19.8193 m/s, K = ½ × 2 × 19.8193² = 392.806 J: all the potential energy it started with, to the calculator's own ± 0.002 J. One step past the ground the Energy tab reads `kinetic K` `392.8353271 ± 1.6e-5 J`, `potential U` `-0.008162275124 ± 0.039 J` and `mechanical E = K + U` `392.8271648 ± 0.039 J`, still holding 392.8077 J.

### The Energy graph

Choose the graphs' Energy tab. The upper plot, titled `Ball · 2 kg: energy (J)`, draws `kinetic K` rising as `potential U` falls, and `mechanical E = K + U` level between them. The lower plot, `mechanical energy E (J), at a scale of its own`, magnifies E alone beside the dashed `E at the start`, and its line reads `now 392.82716 ± 0.039 J;  at the start 392.8077 ± 2.4e-6 J;  change +0.0194636 J (nominal)`. By hand forward Euler's drift is ½ m g² t dt = ½ × 2 × 9.8202² × 2.0183 × 0.0001 = 0.0195 J: the line climbs while its band, the error declared, still reaches the start.

## 2. A push's work, and its power: [Work on a pushed block](preset:BLOCK_WORK)

Load it. A 1 kg block on a frictionless floor, no field, a `push` of (5, 0) N, stepped every 1 ms: the spec's third Tier 3 scenario. By hand a = 5 m/s²; at 2 s the block moves at 10 m/s, 10 m on, so W = (5, 0) N · (10, 0) m = 50 J and K = ½ × 1 × 10² = 50 J. With no field the Energy tab reads `potential U` `none (no field)` and `by its weight` `none (no field)`.

At t = 1 s, `kinetic K` `12.5 ± 4.4e-13 J`, `by push` `12.4875 ± 0.013 J`, `change in kinetic energy ΔK` `12.5 ± 4.4e-13 J`; `of push` `25 ± 4.4e-13 W`. By hand ½ × 5 × 1 = 2.5 m, so 5 × 2.5 = 12.5 J of work, a quarter of the end's in half the time; Euler's displacement, 2.4975 m, is 0.0025 m short, and its work 0.0125 J. The power is 5 N × 5 m/s = 25 W. The watch `Block reaches v_x = 5 m/s` answers one step on, `1.001 ± 2e-16 s`, window `0.999 to 1.001 s`, calculator `1 s`, `validated`.

At t = 2 s, `Stopped at t = 2 s; the clock reads 2 ± 2.6e-16 s.` The block is at `(9.995 ± 0.005, 0) m` at `(10 ± 4.6e-13, 0) m/s`. The Energy tab: `kinetic K` `50 ± 4.6e-12 J`, `by push` `49.975 ± 0.025 J`, `change in kinetic energy ΔK` `50 ± 4.6e-12 J`, `of push` `50 ± 2.3e-12 W`, and the verdict `W = ΔK  ✓ agrees within their ranges, since t = 0 s`. The work's range reaches 50 J at its upper end: 5 N times Euler's displacement, short of 10 m by the 0.005 m it declares. The 50 J is 25 W, the average power, times 2 s.

## 3. Kinetic into potential and back: [Energy of a ball thrown up](preset:THROWN_UP_ENERGY), [Energy of a launched ball](preset:LAUNCH_ENERGY)

### [Energy of a ball thrown up](preset:THROWN_UP_ENERGY)

Load it. A 1 kg ball thrown up at 14.7 m/s from the origin, on the Earth. At t = 0: `kinetic K` `108.045 ± 1.5e-14 J`, `potential U` `0 ± 4.8e-9 J`, and the weight's power `-144.3572834 ± 8.7e-7 W`. By hand K = ½ × 14.7² = 108.045 J and F · v = −9.82022 × 14.7 = −144.357 W: the weight takes energy from a rising ball.

At t = 0.5 s, the ball is at `(0, 6.124928 ± 0.0025) m`, rising at 9.78989 m/s. `kinetic K` `47.92100587 ± 1.5e-6 J`, `potential U` `60.14810316 ± 0.048 J`, `mechanical E = K + U` `108.069109 ± 0.048 J`; `by its weight` `-60.14810316 ± 0.048 J` against `change in kinetic energy ΔK` `-60.12399413 ± 1.5e-6 J`; `of its weight` `-96.13875447 ± 2.5e-6 W`. By hand 9.82022 × 6.12247 = 60.124 J, the calculator's height.

At t = 1.497 s, the top: `Ball reaches v_y = 0 m/s`, `1.497 ± 2.4e-16 s`, window `1.496 to 1.497 s`, calculator `1.49691096 ± 7e-6 s`, `validated`, y over the window `11.002309 to 11.017017 m`. `kinetic K` `3.532343001e-7 ± 4.7e-10 J`, the ball 0.84 mm/s past its top; `potential U` `108.1171821 ± 0.14 J`, holding 108.045 J; the weight's power `0.008254034822 ± 5.4e-6 W`: just past the top, the weight has begun to give energy back. By hand 14.7/9.82022 = 1.49691 s and 14.7²/(2 × 9.82022) = 11.0023 m.

At t = 2.5 s, `kinetic K` `48.51613159 ± 1.1e-5 J` and `of its weight` `96.73388234 ± 1.4e-5 W`: now it gives the energy back. The top came at 1.4969 s, so 2.5 s lies 6 ms past the mirror image of 0.5 s, the ball 5 cm lower and faster than it was then.

At t = 2.995 s, the return: window `2.993 to 2.996 s`, calculator `2.99382193 ± 1.4e-5 s`, `validated`. The ball reads `(0, -0.00251731702 ± 0.015) m`, back at the ground a step late, and the weight's work over the round trip reads `0.02472061936 ± 0.29 J`: zero. The weight's work depends only on where the ball starts and ends.

### [Energy of a launched ball](preset:LAUNCH_ENERGY)

Load it. A 1 kg ball launched at 20 m/s and 45°, on the Earth. At t = 0, `kinetic K` `200 ± 1.5e-13 J`, ½ × 20², and the weight's power `-138.8789306 ± 8.4e-7 W`, −9.82022 × 14.1421 W.

At t = 0.5 s, `kinetic K` `142.615139 ± 1.6e-6 J`, `potential U` `57.4089701 ± 0.048 J`, `mechanical E = K + U` `200.0241091 ± 0.048 J`; `of its weight` `-90.6605722 ± 2.4e-6 W`, (0, −9.82021) N · (14.1421, 9.23203) m/s, where only the upward part of the velocity counts.

At t = 1.44 s, `of its weight` `-0.01069740552 ± 5.1e-6 W`: v_y is down to 0.00104 m/s.

At t = 1.441 s, the top is noticed (`1.441 ± 1.8e-16 s`, window `1.44 to 1.441 s`, calculator `1.44010326 ± 6.2e-6 s`, `validated`), and the weight's power has turned: `0.08573845603 ± 5.1e-6 W`. `kinetic K` `99.99971867 ± 4.5e-7 J` and `potential U` `100.0697638 ± 0.14 J`. By hand at the top K = ½ × 14.1421² = 100 J, the part of the energy that carries the ball along, and U = 100 J at 14.1421²/(2 × 9.82022) = 10.1831 m. At 45° the energy splits half and half; the kinetic energy at the top is not zero. The 0.28 mJ it lacks the Earth's pull took from the motion along, leaning back toward the Earth's centre by x/R of itself.

At t = 2.882 s, the landing, window `2.88 to 2.883 s`, calculator `2.88020651 ± 1.2e-5 s`, `validated`; one step past it `kinetic K` `200.2470988 ± 2.1e-5 J`.

## 4. Energy fixes a speed: [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION), [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY)

### [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION)

Load it. Three 1 kg balls leave a 30 m cliff at 15 m/s, on the Earth: thrown down 30°, level, and up 30°. At t = 0 each reads `kinetic K` `112.5 J` and `potential U` `294.6053135 ± 1.8e-6 J`. By hand the potential energy 30 m up is m g₀ h R/(R + h) = 9.82022 × 30 × (1 − 4.7 × 10⁻⁶) = 294.605 J, so each starts with 407.105 J and reaches the ground at √(2 × 407.105) = 28.5343 m/s, whatever its direction.

At t = 1.824 s, the ball thrown down lands: `Thrown down reaches y = 0 m`, `1.824 ± 2.3e-16 s`, window `1.823 to 1.825 s`, calculator `1.82338329 ± 3e-6 s`, `validated`. Select the ball thrown up, past its top at `(23.6944348 ± 5e-8, 27.3532955 ± 0.009) m`: `kinetic K` `138.5785113 ± 7.7e-6 J`, `potential U` `268.614751 ± 0.18 J`. The level one, `13.6732722 ± 0.009` m up: `272.918387 ± 1.4e-5 J` and `134.2748755 ± 0.18 J`. Each of the three reads `mechanical E = K + U` `407.193262 ± 0.18 J` to the last digit but one: one number, three places.

The other landings: `Thrown level` at `2.473 ± 4.5e-16 s` (`2.471 to 2.473 s`, `2.47182083 ± 4e-6 s`), `Thrown up` at `3.352 ± 5.6e-16 s` (`3.35 to 3.353 s`, `3.35085784 ± 4.9e-6 s`), both `validated`. Over their windows the balls thrown down and up fall at `-25.421809 to -25.402167 m/s` and `-25.426961 to -25.397496 m/s` with v_x 12.990348 and 12.990268 m/s, and the level ball at `-24.285261 to -24.265618 m/s` with v_x 14.99993 m/s. By hand √(12.9904² + 25.4059²) = √(15² + 24.2736²) = 28.5343 m/s.

### [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY)

Load it. A 2 kg and a 10 kg ball dropped from 20 m, on the Earth. t = 1: `kinetic K` `96.43567467 ± 6e-6 J` and `482.1783734 ± 3e-5 J`, the weight working at `192.8715475 ± 8.8e-6 W` and `964.3577377 ± 4.4e-5 W`: five times the energy for five times the mass. t = 2.019: both land in one step, window `2.018 to 2.02 s`; the weight has done `392.9131613 ± 0.39 J` and `1964.565806 ± 1.9 J`, by hand the potential energies they started with, 392.8077 J and 1964.0385 J, and both fall at `-19.836769 to -19.817127 m/s` over the window. The mass cancels from the speed and stays in the energy.

## 5. The weight's work, by any path, from any zero: [The weight's work, by two paths](preset:WORK_BY_WEIGHT), [Where potential energy is zero](preset:ZERO_OF_POTENTIAL)

### [The weight's work, by two paths](preset:WORK_BY_WEIGHT)

Load it. Two 2 kg balls leave 20 m together, on the Earth, one dropped and one thrown level at 10 m/s. The weight is (0, −19.6403) N 20 m up, so its work over (Δx, Δy) is −19.6403 N × Δy: only the drop counts.

At t = 1 s, select each: the dropped ball reads `by its weight` `96.3392391 ± 0.19 J` and the thrown one `96.33908496 ± 0.19 J`, the two the same to 0.2 mJ, against `change in kinetic energy ΔK` `96.43567467 ± 6e-6 J` and `96.43552069 ± 6.3e-6 J`. The dropped ball has `kinetic K` `96.43567467 ± 6e-6 J` and the thrown one `196.4355207 ± 6.3e-6 J`, its 100 J of motion along added.

At t = 2.019 s, both land in one step. The thrown ball is at `(20.1899789 ± 4.7e-8, -0.00536953467 ± 0.0099) m`: its displacement, (20.19, −20.005) m, is 28.42 m long against the dropped ball's 20.005 m. Yet the weight's work on each reads `392.9131613 ± 0.39 J` and `392.912533 ± 0.39 J`, both holding the 392.8077 J of potential energy each started with. They differ by 0.6 mJ: 20 m along, the sphere of the Earth's ground lies x²/2R = 32 µm below the level y = 0, so the thrown ball lands that much higher in the Earth's potential. The weight is a conservative force: its work depends on where a body starts and ends.

### [Where potential energy is zero](preset:ZERO_OF_POTENTIAL)

Load it. This scene keeps a uniform field, (0, −9.8) m/s², typed as an idealisation: its lower ball falls to 20 m below the ground, beneath the sphere outside which the Earth's real pull is G M / r² (its explainer says why). Two 2 kg balls fall 20 m: one from 20 m above the origin down to it, one from the origin to 20 m below. Select the lower one at t = 0: `potential U` `0 J`. t = 1: the upper ball reads `potential U` `296.05604 ± 0.096 J`, the lower one `-95.94396 ± 0.096 J`: still 392 J apart. Their mechanical energies read `392.09604 ± 0.096 J` and `0.09604 ± 0.096 J`, each holding its own start. *t = 2.021:* both arrivals noticed, window `2.02 to 2.022 s`; the potential energies read `-0.0756168 ± 0.19 J` and `-392.0756168 ± 0.19 J`, and the weight's work on each `392.0756168 ± 0.19 J`. Moving the zero of potential energy shifts every U by one constant and changes no difference, no work and no motion (A3.8).

## 6. Work along a displacement: [Work done by a sideways push](preset:SIDEWAYS_WORK)

Load it. A 1 kg probe glides at (10, 0) m/s; a `push` of (0, 2) N acts on it from 2 s to 7 s, square to its motion at first. It is stepped every 1 ms. By hand, by 7 s it has moved (50, 25) m since 2 s and moves at (10, 10) m/s, so the push's work is (0, 2) N · (50, 25) m = 50 J, and K grows from 50 J to 100 J.

At t = 2.001 s, `by push` `0 ± 2e-6 J`, and `of push` `0.004 ± 4.3e-19 W`: the first step of the push gave v_y = 0.002 m/s, and F · v = 2 N × 0.002 m/s. The push works only on the sideways speed it has made.

At t = 4.5 s, `kinetic K` `62.5 ± 1.7e-12 J`, `by push` `12.495 ± 0.005 J`, `change in kinetic energy ΔK` `12.5 ± 1.7e-12 J`, `of push` `10 ± 6.7e-13 W`. By hand y = (t − 2)² = 6.25 m, so 2 × 6.25 = 12.5 J, and the power 2 N × 5 m/s. The watch `Probe reaches v_y = 5 m/s` answers at `4.501 ± 7.3e-16 s`, window `4.499 to 4.501 s`, `validated`.

At t = 7 s, the probe is at `(70 ± 1.2e-11, 24.995 ± 0.005) m`, moving at `(10, 10 ± 1.3e-12) m/s`: `kinetic K` `100 ± 1.3e-11 J`, `by push` `49.99 ± 0.01 J`. Force times the distance travelled, 2 N × 55.9 m = 111.8 J, would be wrong: work counts only the displacement along the force. *t = 12:* `(120 ± 3.8e-11, 74.995 ± 0.005) m`, the work still `49.99 ± 0.01 J`: with no force there is no work and no change.

## 7. Power: [A car's power](preset:CAR_POWER), [One work, two powers](preset:SAME_WORK_TWO_RATES)

### [A car's power](preset:CAR_POWER)

Load it. A `drive` of (2000, 0) N on a 1000 kg car from rest, stepped every 1 ms. By hand a = 2 m/s², and the power F · v grows with the speed: 4 kW at 1 s, 20 kW at 5 s, 40 kW at 10 s.

At t = 1 s, `(0.999 ± 0.001, 0) m` at 2 m/s: `kinetic K` `2000 ± 5.3e-12 J`, `by drive` `1998 ± 2 J`, `of drive` `4000 ± 5.3e-12 W`.

At t = 5 s, `Car reaches v_x = 10 m/s` at `5 ± 6.5e-16 s`, window `4.999 to 5.001 s`, calculator `5 ± 6.5e-16 s`, `validated`. `kinetic K` `50000 ± 1.3e-8 J`, a quarter of the end's at half the speed; `by drive` `49990 ± 10 J`; `of drive` `20000 ± 2.7e-9 W`.

At t = 10 s, `Stopped at t = 10 s; the clock reads 10 ± 1.3e-15 s.` `(99.99 ± 0.01, 0) m` at `(20 ± 5.6e-12, 0) m/s`: `kinetic K` `200000 ± 1.1e-7 J`, `by drive` `199980 ± 20 J`, `of drive` `40000 ± 1.1e-8 W`. By hand 2000 N × 100 m = 200 kJ = ½ × 1000 × 20². The average power is 200 kJ / 10 s = 20 kW, half the final 40 kW: a constant force needs more power the faster its body goes.

### [One work, two powers](preset:SAME_WORK_TWO_RATES)

Load it. Two 1 kg blocks: the Slow push, 5 N for 2 s, and the Fast push, 20 N for 0.5 s, stepped every 0.5 ms. By hand each moves its block to 10 m/s and does ½ × 1 × 10² = 50 J: 5 N × 10 m and 20 N × 2.5 m.

At t = 0.5 s, the fast push ends: its block's `kinetic K` `50 ± 1.7e-12 J`, `by push` `49.95 ± 0.05 J`. The slow block's `kinetic K` `3.125 ± 1.1e-13 J`, `by push` `3.121875 ± 0.0031 J`, `of push` `12.5 ± 2.2e-13 W`. The fast push delivered 50 J in a quarter of the time: on average 100 W against 25 W, and at its end 20 N × 10 m/s = 200 W.

At t = 0.7505 and 1.4145 s, the blocks reach x = 5 m: the fast one at `0.7505 ± 1.2e-16 s` (window `0.7495 to 0.751 s`, calculator `0.75 ± 1.6e-16 s`), the slow one at `1.4145 ± 2.1e-16 s` (window `1.414 to 1.415 s`, calculator `1.41421356 ± 2e-16 s`, √2 s), both `validated`.

At t = 2 s, `Stopped at t = 2 s; the clock reads 2 ± 2.6e-16 s.` The slow block: `kinetic K` `50 ± 1.1e-11 J`, `by push` `49.9875 ± 0.013 J`. The fast block, gliding since 0.5 s, is at `(17.4975 ± 0.0025, 1) m` with its `50 ± 1.7e-12 J`. One work, done at two rates.

## 8. Negative work: [Braking: work taken away](preset:BRAKING_WORK)

Load it. A 1000 kg car at (20, 0) m/s with `brakes` of (−5000, 0) N, stepped every 1 ms. At t = 0: `kinetic K` `200000 J` and `of brakes` `-100000 W`, −5000 N × 20 m/s. By hand all 200 kJ must go to the brakes' work: −5000 N × d = −200 kJ, d = 40 m, in 4 s.

At t = 1 s, `kinetic K` `112500 ± 1.4e-8 J` at 15 m/s; `by brakes` `-87512.5 ± 13 J` against `change in kinetic energy ΔK` `-87500 ± 1.4e-8 J`; `of brakes` `-75000 ± 4.8e-9 W`.

At t = 2 s, `(30.005 ± 0.005, 0) m` at 10 m/s, half the speed, with `kinetic K` `50000 ± 1.7e-8 J`, a quarter of the energy: three quarters gone in 30 m.

At t = 4 s, `Stopped when Car reaches v_x = 0 m/s; the clock reads 4 ± 5.2e-16 s.` The event: window `3.999 to 4.001 s`, calculator `4 ± 5.2e-16 s`, `validated`, x over the window `39.999997 to 40.020003 m`. The car reads `(40.01 ± 0.01, 0) m`, and `by brakes` `-200050 ± 50 J` against `change in kinetic energy ΔK` `-200000 ± 3.1e-21 J`. A force against the motion takes kinetic energy away; stopping distance, ½ m v²/F, grows as the square of the speed.

## 9. Two forces, and a pair: [The work on a rocket](preset:ROCKET_WORK), [Skaters pushing apart](preset:PUSH_APART)

### [The work on a rocket](preset:ROCKET_WORK)

Load it. Tier 2's model rocket, read for energy: 2 kg, a `thrust` of (0, 50) N until 2 s, on the Earth, stepped every 1 ms. By hand the weight at the ground is 2 × 9.82022 = 19.6404 N, a = 30.3596/2 = 15.1798 m/s², and at burnout the rocket is 30.3596 m up at 30.3596 m/s: the thrust has done 50 × 30.3596 = 1517.98 J and the weight −596.27 J, the potential energy gained, together the 921.71 J of K = ½ × 2 × 30.3596².

At t = 1 s, `(0, 7.58230037 ± 0.0076) m`: `by thrust` `379.1150185 ± 0.38 J`, `by its weight` `-148.9195892 ± 0.3 J`, `kinetic K` `230.425855 ± 1.1e-5 J`; `of thrust` `758.9892209 ± 1.9e-5 W` and `of its weight` `-298.1370374 ± 1.3e-5 W`.

At t = 2 s, Burnout: `(0, 30.3444046 ± 0.015) m`, `kinetic K` `921.7062584 ± 7e-5 J`, `by thrust` `1517.220231 ± 0.76 J`, `by its weight` `-595.9748233 ± 1.8 J`. The system line: `Mechanical energy 1517.68108 ± 0.6 J, at the start 0 ± 9.5e-9 J: CHANGED.` A force other than the weight changes the mechanical energy, by its work.

At t = 5.092 s, the top: `Rocket reaches v_y = 0 m/s`, window `5.091 to 5.092 s`, calculator `5.09156334 ± 6.8e-5 s`, `validated`, y over the window `77.258991 to 77.319737 m`. `potential U` `1517.979234 ± 1.2 J`, `kinetic K` `1.542577558e-5 ± 3.7e-8 J`: the thrust's work, stored. By hand the calculator's top, 30.3596 + 30.3596²/(2 × 9.82013) = 77.289 m, with the pull 30 m up.

At t = 9.06 s, `Stopped when Rocket reaches y = 0 m; the clock reads 9.06 ± 1.3e-15 s.` The weight's work over the whole flight reads `0.2946040792 ± 3.2 J`, zero, and `kinetic K` `1518.656496 ± 0.00094 J`. The Energy graph's line: `now 1518.3619 ± 2 J;  at the start 0 ± 9.5e-9 J;  change +1518.36 J (nominal)`; the curve rises through the burn and stays level after it, while the weight alone acts.

### [Skaters pushing apart](preset:PUSH_APART)

Load it. A 50 kg and a 100 kg skater push apart with 100 N for 1 s, a pair. By hand 2 and 1 m/s²: in 1 s the light skater moves 1 m and the heavy one 0.5 m, so the equal and opposite pushes do 100 J and 50 J.

At t = 0.5 s, the light skater: `kinetic K` `25 ± 6.5e-14 J`, `of push` `100 ± 1.3e-13 W`; the heavy one: `12.5 ± 3.2e-14 J`, `50 ± 6.5e-14 W`. Equal forces, unequal powers: F · v, and the light skater moves twice as fast.

At t = 1 s, the push ends: `by push` `99.9 ± 0.1 J` and `49.95 ± 0.05 J`, against `kinetic K` `100 ± 2.6e-13 J` and `50 ± 1.3e-13 J`. The system line reads the pair's momentum, `(0 ± 2.7e-13, 0) kg m/s`, `kept`, and its mechanical energy, `150 ± 4e-13 J, at the start 0 J: CHANGED`: the two forces add to zero, and their works add to 150 J. *t = 3:* `(-5.499 ± 0.001, 0) m` and `(2.9995 ± 0.0005, 0) m`, gliding apart with their energies unchanged.

## 10. Three axes: [Kicks in three directions](preset:KICKS_IN_SPACE), [A drone's slanted thrust](preset:DRONE_CLIMB)

### [Kicks in three directions](preset:KICKS_IN_SPACE)

Load it: a solid scene on the Earth, its centre straight below the origin along −y. Three 0.45 kg balls kicked at 20 m/s, 30°, 45° and 60° up, turned 0°, 30° and −45°. By hand each starts with ½ × 0.45 × 20² = 90 J and lands at the height it left, so with 90 J, at 20 m/s.

At t = 1 s, the balls are `5.0948023 ± 0.0049`, `9.23694005 ± 0.0049` and `12.4153141 ± 0.0049` m up, with `kinetic K` `67.50716882 ± 2.3e-7 J`, `49.20272154 ± 7.9e-7 J` and `35.15724933 ± 1.3e-6 J`; they read `mechanical E = K + U` `90.02169831 ± 0.043 J`, `90.02169821 ± 0.043 J` and `90.0216981 ± 0.043 J`, the same to 2 × 10⁻⁷ J: the pull leans each toward the Earth's centre by its own x/R and z/R. Kinetic energy is ½ m (v_x² + v_y² + v_z²): turning a kick changes nothing in it.

The landings: `2.038 ± 4.3e-16 s` (window `2.036 to 2.039 s`, calculator `2.03661355 ± 4.4e-6 s`), `2.882 ± 3.7e-16 s` (`2.88 to 2.883 s`, `2.88020651 ± 1.2e-5 s`) and `3.529 ± 5.4e-16 s` (`3.527 to 3.53 s`, `3.52751815 ± 2.3e-5 s`), all `validated`; the high kick's z over its window is `-24.96079 to -24.939576 m`, turned back 45°.

### [A drone's slanted thrust](preset:DRONE_CLIMB)

Load it. A 1 kg drone with a `thrust` of (3, 14.8, 4) N for 2 s, on the Earth. By hand the net force is (3, 14.8 − 9.82022, 4) = (3, 4.97978, 4) N; at 2 s the drone is at (6, 9.95955, 8) m, and the thrust's work is 3 × 6 + 14.8 × 9.95955 + 4 × 8 = 197.401 J along all three axes, the weight's −9.82022 × 9.95955 = −97.805 J.

At t = 1 s, `(1.49849981 ± 0.0015, 2.48739907 ± 0.0025, 1.99799974 ± 0.002) m`: `by thrust` `49.30100461 ± 0.049 J`, `by its weight` `-24.4268097 ± 0.049 J`, `of thrust` `98.70072564 ± 3.6e-6 W` (3 × 3 + 14.8 × 4.97978 + 4 × 4), `of its weight` `-48.90252501 ± 2.9e-6 W`.

At t = 2 s, `(5.99699693 ± 0.003, 9.95458371 ± 0.005, 7.9959959 ± 0.004) m`: `kinetic K` `99.59645175 ± 6.5e-6 J`, `by thrust` `197.3028133 ± 0.099 J`, holding 197.401 J at its upper end, `by its weight` `-97.75615972 ± 0.29 J`.

At t = 3.015 s, the top, window `3.014 to 3.015 s`, calculator `3.01419123 ± 4.4e-6 s`, `validated`: `kinetic K` `49.999693 ± 7.9e-7 J`, `potential U` `147.4018598 ± 0.2 J`. By hand at the top the drone moves at (6, 0, 8) m/s, ½ × (36 + 64) = 50 J: the 50 J the sideways thrust gave is kept as horizontal motion, and 147.40 J is potential.

At t = 4.764 s, `Stopped when Drone reaches y = 0 m; the clock reads 4.764 ± 6.5e-16 s.` `kinetic K` `197.6339821 ± 4.4e-5 J`; the calculator lands it at (6, −17.1698, 8) m/s, √394.80 = 19.8696 m/s, with all the thrust's 197.40 J.

## 11. Forward Euler's drift: [Euler's energy drift](preset:EULER_ENERGY_DRIFT)

Load it. A 1 kg ball 490 m up, stepped every 0.1 s, a step chosen large so that the drift shows: the spec's second Tier 3 scenario. The scene keeps a uniform field, (0, −9.8) m/s², the condition under which Euler's drift is exactly ½ m g² t dt (its explainer gives the run on the Earth's real pull). By hand it starts with 9.8 × 490 = 4802 J, and Euler's position stays above the true one by ½ g t dt, so its energy climbs by ½ m g² t dt.

### One step

`(0, 490 ± 0.049) m` at `(0, -0.98 ± 1.9e-16) m/s`: `kinetic K` `0.4802 ± 2.1e-16 J`, `potential U` `4802 ± 0.48 J`, `mechanical E = K + U` `4802.4802 ± 0.48 J`. The first step moved the ball at the velocity it began with, none.

At t = 1 s, `kinetic K` `48.02 ± 3.8e-14 J`, `potential U` `4758.782 ± 4.8 J`, `mechanical E = K + U` `4806.802 ± 4.8 J`: 4.802 J above the start, ½ × 9.8² × 1 × 0.1. *t = 5:* `4826.01 ± 24 J`, 24.01 J above.

At t = 10 s, `Stopped at t = 10 s; the clock reads 10 ± 1.2e-15 s.` The calculator's ball is at the ground; Euler's reads `(0, 4.9 ± 4.9) m` at `(0, -98 ± 2.7e-13) m/s`. `kinetic K` `4802 ± 2.7e-11 J`, all of the start's, and on top of it `potential U` `48.02 ± 48 J`. The Energy graph's line: `now 4850.02 ± 48 J;  at the start 4802 ± 7.8e-13 J;  change +48.02 J (nominal)`. The range still holds the start; the nominal value has climbed.

### Compare

The field holds `0.1, 0.001`. Run comparison: the drift table reads `4802 ± 7.8e-13 J`, `4850.02 ± 48 J`, `+48.02 J`, `100×` at 0.1 s, and `4802 ± 7.8e-13 J`, `4802.4802 ± 0.48 J`, `+0.4802 J`, `1×` at 1 ms; the error table, `4.9 m` and `0.049 m`. A step a hundred times smaller, a drift a hundred times smaller: the drift comes from the integrator, and the physics keeps the energy.

## 12. Thought experiments: [A crash as a fall](preset:CRASH_AS_A_FALL), [Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN), [The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT)

These three presets earn the lesson's laws: the speed counts twice in the energy, work belongs to a frame, and energy is kept because the law keeps no calendar. Each explainer gives the full account; here is what to watch for.

### [A crash as a fall](preset:CRASH_AS_A_FALL)

Load it and press Play. Two 1500 kg cars fall in the Earth's real pull, from 39.29 m and from 157.15 m. At 1 s both have fallen 4.9 m at about 9.82 m/s, the lower car a little faster, 9.82011 m/s against 9.81974 m/s, since the pull is stronger nearer the Earth. The first car reaches 100 km/h and the ground at 2.83 s, both windows holding the calculator's moments, *validated*, with ½ × 1500 × 27.78² = 578 751 J of kinetic energy, the potential energy it started with. The second reaches 200 km/h and the ground at 5.66 s: twice the speed, four times the height, twice the time.

### [Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN)

Play it and open the Readings' Energy tab. At 1 s select the ball thrown on the platform: the hand did 99.5 ± 0.5 J and the ball gained 100 J, agree. Select the ball thrown on the train: 699.5 ± 0.5 J done and 700 J gained, agree. Select the train: −599.995 J done and −599.995 J of kinetic energy lost. One push, two works, each equal to its own kinetic energy gained; the 600 J between them is u · Δp = 30 m/s × 20 kg m/s, and it came out of the train.

### [The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT)

Play it and open the Environment panel. Until 1 s the ball climbs at a steady 10 m/s with 50 J of kinetic energy and the Laws table reads energy kept. At 1 s the pull comes on, the ball 10 m up: the mechanical energy reads 148.202 J, 50 J of kinetic energy and 98.2021 J of potential energy the place now has, and the line above the Laws table reads *Checked from t = 1 s, when the environment changed*. The ball tops out at 2.019 s and passes its starting height at 3.773 s, both events *validated*, the calculator's velocity there −17.2164 m/s. The work account reads 98.33 ± 0.27 J done by the weight against 98.46 J of kinetic energy gained, *agree*: the theorem holds, while the energy of the old law and of the new are two different sums.

## 13. An energy account kept by hand

### The account

New scene > A plane, 2 axes, step `0.001`. Add a body with a mass, `Block`, 1 kg at (0, 10) m: the Readings and the graphs gain their Energy tabs. Choose `A uniform field g, an idealisation...` and keep its `0, -9.8`, for round numbers to work by hand, and set a force `push` of (2, 0) N. The Energy tab: `potential U` `98 ± 1.6e-14 J`, `by push` `0 J`, `by its weight` `0 J`.

At t = 1 s, the block is at `(0.999 ± 0.001, 5.1049 ± 0.0049) m` at `(2 ± 2.4e-15, -9.8 ± 2e-13) m/s`. The account: `by push` `1.998 ± 0.002 J`, `by its weight` `47.97198 ± 0.048 J`, `total work W` `49.96998 ± 0.05 J`, `change in kinetic energy ΔK` `50.02 ± 1.9e-12 J`, the verdict `W = ΔK  ✓`. By hand the push did 2 × 1 = 2 J and the weight 9.8 × 4.9 = 48.02 J: K = ½ × (2² + 9.8²) = 50.02 J.

### A velocity set by hand

Type the velocity (2, 0) in the Inspector. The heading now reads the account `since t = 1 ± 1.3e-16 s`: `total work W` `0 ± 0.1 J`, `change in kinetic energy ΔK` `0 J`. A velocity typed is no work, and the account starts over from it (A3.11).

At t = 2 s, `(3.998 ± 0.002, 0.2098 ± 0.0098) m`: `by push` `5.998 ± 0.006 J`, `by its weight` `47.97198 ± 0.14 J`, `change in kinetic energy ΔK` `54.02 ± 2.8e-12 J`, since 1 s. By hand the push did 2 × 3 = 6 J over the 3 m it moved the block, and the weight 9.8 × 4.9 = 48.02 J again: 54.02 J.

### A jump by hand

Type the position (0, 10). The block jumps back up: `potential U` `98 ± 1.6e-14 J`, `mechanical E = K + U` `154.02 ± 2.8e-12 J`, and the work account is unchanged, `by its weight` `47.97198 ± 0.14 J`. A jump is no displacement and does no work (A3.10). t = 2.5: the weight has done `107.97297 ± 0.17 J` since 1 s: 47.97 J before the jump and, by hand, 9.8 × 6.125 = 60.03 J over the 6.125 m it fell after it.

## 14. The limit: a hundred seconds of drift

The spec's trigger: take off forward Euler's mask. A 1 kg ball dropped from 20 m, stepped every 0.1 s for 100 s, ought to keep the 196 J it starts with. Build it: New scene > A plane, 2 axes, step `0.1`; a body with a mass, 1 kg at (0, 20) m; the uniform field `0, -9.8`; the stop at `100` s; run. `Stopped at t = 100 s; the clock reads 100 ± 1.2e-14 s.` The ball is at `(0, -48931 ± 49) m`, falling through a ground that stops nothing, at `(0, -980 ± 1.5e-11) m/s`. The Energy tab: `kinetic K` `480200 ± 1.5e-8 J`, `potential U` `-479523.8 ± 4.8e2 J`, `mechanical E = K + U` `676.2 ± 4.8e2 J`. The Energy graph's line: `now 676.2 ± 4.8e2 J;  at the start 196 ± 3.2e-14 J;  change +480.2 J (nominal)`. By hand ½ m g² t dt = ½ × 96.04 × 100 × 0.1 = 480.2 J. Compare at `0.1, 0.01` gives `+480.2 J` and `+48.02 J`, `10×` and `1×`. The range still holds 196 J, since the engine declares Euler's error; an integrator that kept the energy would have nothing to declare.

`tests/test_tier3_energy_drift.py` asks Tier 3 to keep that energy to a millionth over the 100 s and fails on that assertion. It is marked as an expected failure, strictly. Run it:

```
python3 -m pytest tests/test_tier3_energy_drift.py -rx
XFAIL tests/test_tier3_energy_drift.py::test_a_ball_falling_for_100s_at_dt_0_1s_keeps_its_mechanical_energy_to_a_millionth - forward Euler's energy climbs by 1/2 m g^2 t dt: 480.2 J of 196 J over 100 s
```

The cure is a symplectic integrator, Tier 5's. First, at [Tier 4](tier4.md), bodies with a radius collide, and the momentum the Readings have listed since Tier 2 is kept through the collisions; [Tier 5](tier5.md) then answers this drift.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 11 (work, kinetic and potential energy, conservative forces, the conservation of mechanical energy) and Lecture 3 (the dot product); MIT 18.03 Spring 2010 (Mattuck), Lecture 2 (forward Euler's first-order error, which the drift measures); as cited in `docs/notes/tier_notes/tier3.md`.
