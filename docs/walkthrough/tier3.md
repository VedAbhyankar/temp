# Tier 3 in the sandbox: work, energy and power

Tier 2 moved bodies with forces and ended with two billiard balls that passed through each other; contact waits for Tier 4. Tier 3 measures what Tier 2's forces do: the work each force does over a displacement, the kinetic energy a body carries, the potential energy the field gives it, and the rate of a force's work, its power. Energy is read from the scene after each step, and nothing in a step uses it (A3.9): every scene here is a Tier 2 scene, read a new way. This walkthrough takes the seventeen Tier 3 presets in an order where each builds on the last: a fall, a push, energy turning from one kind to the other, energy that fixes a speed, the weight's work by any path, work along a slant, power, negative work, two forces and a pair, the third axis, and last the drift of forward Euler's energy. It then keeps an energy account by hand and ends with what Tier 3 cannot do. At every moment that matters it sets the number worked by hand beside the number the sandbox prints. The physics is argued in `docs/tier_notes/tier3.md`; each preset's explainer gives its own moments in more detail.

**Terms.** The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md` and used here as there; Tier 1 added *a vector* and *a component*, Tier 2 *a body with a mass*, *a named force*, *the net force*, *the field* and *a pair*. Tier 3 adds these. *The dot product* of two vectors is the sum of the products of their components, F · d = F_x d_x + F_y d_y (+ F_z d_z). *Work* is a force dotted with the displacement it acts over, W = F · d, in joules (1 J = 1 N m). *Kinetic energy* is K = ½ m v · v. *Potential energy* in the field is U = −m g · (x − x_ref), zero at the scene's origin (A3.8): m g h at a height h above it. *Mechanical energy* is E = K + U. *Power* is a force dotted with the velocity, P = F · v, in watts (1 W = 1 J/s). *The work–energy theorem* says the total work done on a body is the change in its kinetic energy, W = ΔK.

**Reading the numbers.** Text in `code` is copied from the sandbox, exactly as it prints it, read from a run of the preset at the moment named; numbers outside code are worked by hand. The Energy tab gives every energy, work and power to 10 significant digits and its radius to 2; the energy graph's line gives the mechanical energy to 8. The Readings, the Inspector and the Events table read as at Tier 2.

**Where energy is shown.** Once a scene has a body with a mass, the Readings dock gains an **Energy** tab and the graphs gain an **Energy** tab. Select a body. The Readings' Energy tab heads itself with the body and its mass, then gives three tables: its energy now (`kinetic K`, `potential U`, `mechanical E = K + U`); the work done on it since the account began (`by` each named force, `by its weight`, `total work W` and `change in kinetic energy ΔK`), with a verdict beneath, `W = ΔK  ✓ agrees within their ranges, since t = 0 s`; and its power now, F · v (`of` each named force, `of its weight`, `of the net force`). The Energy graph draws K, U and E against time above, and below, at a scale of its own, E alone beside a dashed line at its value at the start, with a line giving it now and at the start and the change between their nominal values.

**The path.**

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

**Load it.** Presets > **Tier 3: Energy of a dropped ball**, or `python3 -m viz --preset DROP_ENERGY`. The title reads `Physics engine sandbox: Tier 3, work and energy: Energy of a dropped ball`. A 2 kg ball hangs at (0, 20) m in Earth's field, stepped every 0.1 ms: the spec's first Tier 3 scenario. The Readings' tab bar now offers **Energy**, and so do the graphs.

*t = 0.* Choose the Readings' **Energy** tab: `kinetic K` `0 J`, `potential U` `392 ± 6.4e-14 J`, `mechanical E = K + U` `392 ± 6.4e-14 J`; the work account reads `by its weight` `0 J`, `total work W` `0 J`, `change in kinetic energy ΔK` `0 J`, and the verdict `W = ΔK  ✓ agrees within their ranges, since t = 0 s`. By hand U = m g h = 2 × 9.8 × 20 = 392 J. Beneath the clock the Readings read the ball as a system: `Mechanical energy 392 ± 6.4e-14 J, at the start 392 ± 6.4e-14 J: kept.`

**One step.** By hand the ball moves at 9.8 × 0.0001 = 0.00098 m/s, so K = ½ × 2 × 0.00098² = 9.604 × 10⁻⁷ J, and Euler left it at 20 m. The Energy tab: `kinetic K` `9.604e-7 ± 4.4e-22 J`, `potential U` `392 ± 9.6e-7 J`, `mechanical E = K + U` `392.000001 ± 9.6e-7 J`, `by its weight` `0 ± 9.6e-7 J`. Euler moved the ball at the velocity the step began with, none, so the weight did no work over its displacement; the range of the work, ± 9.6 × 10⁻⁷ J, is the declared error, ½ × 9.8 × 0.0001² m, times the 19.6 N weight. The power of the weight, F · v, reads `0.019208 ± 7.4e-18 W`: 19.6 N × 0.00098 m/s.

*t = 0.5.* By hand the ball falls at 4.9 m/s, K = ½ × 2 × 4.9² = 24.01 J, and the true ball is 1.225 m down, U = 392 − 24.01 = 367.99 J. The Readings: `(0, 18.775245 ± 0.00025) m` against `(0, 18.775 ± 1.7e-15) m`. The Energy tab: `kinetic K` `24.01 ± 6.2e-12 J`, `potential U` `367.994802 ± 0.0048 J`, `mechanical E = K + U` `392.004802 ± 0.0048 J`, whose range holds 392 J at its lower end; `by its weight` `24.005198 ± 0.0048 J` against `change in kinetic energy ΔK` `24.01 ± 6.2e-12 J`. Euler's position runs high by the 0.000245 m it declares, so the weight's work runs short by 19.6 × 0.000245 = 0.0048 J and the energy's nominal value high by as much. The verdict still reads `W = ΔK  ✓`. The power: `of its weight` `96.04 ± 1.2e-11 W`, 19.6 × 4.9.

*t = 1.* `kinetic K` `96.04 ± 3.2e-11 J`, `potential U` `295.969604 ± 0.0096 J`, `mechanical E = K + U` `392.009604 ± 0.0096 J`; the weight's power `192.08 ± 3.2e-11 W`, twice as large at twice the speed.

*t = 2.* `kinetic K` `384.16 ± 3.4e-10 J`, by hand ½ × 2 × 19.6²; `potential U` `7.859208 ± 0.019 J`; `mechanical E = K + U` `392.019208 ± 0.019 J`.

*t = 2.0204.* `Stopped when Ball reaches y = 0 m; the clock reads 2.0204 ± 2.6e-16 s.` The Events row: `Ball reaches y = 0 m`, `2.0204 ± 2.6e-16 s`, window `2.0203 to 2.0205 s`, calculator `2.02030509 ± 9.2e-16 s`, `validated`; v_y over the window `-19.8009 to -19.79894 m/s`. By hand √(2gh) = 19.799 m/s, K = ½ × 2 × 19.799² = 392 J: all of m g h. One step past the ground the Energy tab reads `kinetic K` `392.036832 ± 3.6e-10 J`, `potential U` `-0.01742808484 ± 0.019 J` and `mechanical E = K + U` `392.0194039 ± 0.019 J`, still holding 392 J.

**The Energy graph.** Choose the graphs' **Energy** tab. The upper plot, titled `Ball · 2 kg: energy (J)`, draws `kinetic K` rising as `potential U` falls, and `mechanical E = K + U` level between them. The lower plot, `mechanical energy E (J), at a scale of its own`, magnifies E alone beside the dashed `E at the start`, and its line reads `now 392.0194 ± 0.019 J;  at the start 392 ± 6.4e-14 J;  change +0.0194039 J (nominal)`. By hand forward Euler's drift is ½ m g² t dt = ½ × 2 × 96.04 × 2.0204 × 0.0001 = 0.0194 J: the line climbs while its band, the error declared, still reaches the start.

## 2. A push's work, and its power: [Work on a pushed block](preset:BLOCK_WORK)

Load it. A 1 kg block on a frictionless floor, no field, a `push` of (5, 0) N, stepped every 1 ms: the spec's third Tier 3 scenario. By hand a = 5 m/s²; at 2 s the block moves at 10 m/s, 10 m on, so W = (5, 0) N · (10, 0) m = 50 J and K = ½ × 1 × 10² = 50 J. With no field the Energy tab reads `potential U` `none (no field)` and `by its weight` `none (no field)`.

*t = 1.* `kinetic K` `12.5 ± 4.4e-13 J`, `by push` `12.4875 ± 0.013 J`, `change in kinetic energy ΔK` `12.5 ± 4.4e-13 J`; `of push` `25 ± 4.4e-13 W`. By hand ½ × 5 × 1 = 2.5 m, so 5 × 2.5 = 12.5 J of work, a quarter of the end's in half the time; Euler's displacement, 2.4975 m, is 0.0025 m short, and its work 0.0125 J. The power is 5 N × 5 m/s = 25 W. The watch `Block reaches v_x = 5 m/s` answers one step on, `1.001 ± 2e-16 s`, window `0.999 to 1.001 s`, calculator `1 s`, `validated`.

*t = 2.* `Stopped at t = 2 s; the clock reads 2 ± 2.6e-16 s.` The block is at `(9.995 ± 0.005, 0) m` at `(10 ± 4.6e-13, 0) m/s`. The Energy tab: `kinetic K` `50 ± 4.6e-12 J`, `by push` `49.975 ± 0.025 J`, `change in kinetic energy ΔK` `50 ± 4.6e-12 J`, `of push` `50 ± 2.3e-12 W`, and the verdict `W = ΔK  ✓ agrees within their ranges, since t = 0 s`. The work's range reaches 50 J at its upper end: 5 N times Euler's displacement, short of 10 m by the 0.005 m it declares. The 50 J is 25 W, the average power, times 2 s.

## 3. Kinetic into potential and back: [Energy of a ball thrown up](preset:THROWN_UP_ENERGY), [Energy of a launched ball](preset:LAUNCH_ENERGY)

**[Energy of a ball thrown up](preset:THROWN_UP_ENERGY).** Load it. A 1 kg ball thrown up at 14.7 m/s from the origin. At t = 0: `kinetic K` `108.045 ± 1.5e-14 J`, `potential U` `0 J`, and the weight's power `-144.06 ± 2.3e-14 W`. By hand K = ½ × 14.7² = 108.045 J and F · v = −9.8 × 14.7 = −144.06 W: the weight takes energy from a rising ball.

*t = 0.5.* The ball is at `(0, 6.12745 ± 0.0025) m`, rising at 9.8 m/s. `kinetic K` `48.02 ± 1.3e-12 J`, `potential U` `60.04901 ± 0.024 J`, `mechanical E = K + U` `108.06901 ± 0.024 J`; `by its weight` `-60.04901 ± 0.024 J` against `change in kinetic energy ΔK` `-60.025 ± 1.3e-12 J`; `of its weight` `-96.04 ± 1.3e-12 W`. By hand 9.8 × 6.125 = 60.025 J.

*t = 1.5.* The top: `Ball reaches v_y = 0 m/s`, `1.5 ± 1.9e-16 s`, window `1.499 to 1.501 s`, `validated`, y over the window `11.024994 to 11.039706 m`. `kinetic K` `2.924779518e-26 ± 1.3e-25 J`, zero; `potential U` `108.11703 ± 0.072 J`, holding m g h = 9.8 × 11.025 = 108.045 J; the weight's power `2.370214441e-12 ± 3.2e-12 W`, zero within its range: at the top the weight neither takes energy nor gives it.

*t = 2.5.* `kinetic K` `48.02 ± 5.1e-12 J` again, at the height of 0.5 s, and `of its weight` `96.04 ± 5.1e-12 W`: now it gives the energy back.

*t = 3.001.* The return: window `2.999 to 3.003 s`, calculator `3 ± 8.9e-16 s`, `validated`. The ball reads `(0, -7.25895039e-13 ± 0.015) m`, back at the ground a step late, and the weight's work over the round trip reads `7.113771378e-12 ± 0.14 J`: zero. The weight's work depends only on where the ball starts and ends.

**[Energy of a launched ball](preset:LAUNCH_ENERGY).** Load it. A 1 kg ball launched at 20 m/s and 45°. At t = 0, `kinetic K` `200 ± 1.5e-13 J`, ½ × 20², and the weight's power `-138.5929291 ± 7.8e-14 W`, −9.8 × 14.1421 W.

*t = 0.5.* `kinetic K` `142.7085354 ± 1.3e-12 J`, `potential U` `57.31547456 ± 0.024 J`, `mechanical E = K + U` `200.02401 ± 0.024 J`; `of its weight` `-90.57292911 ± 1.3e-12 W`, (0, −9.8) N · (14.1421, 9.2421) m/s, where only the upward part of the velocity counts.

*t = 1.443.* `of its weight` `-0.007209112561 ± 3.1e-12 W`: v_y is down to 0.00074 m/s.

*t = 1.444.* The top is noticed (`1.444 ± 2.4e-16 s`, window `1.443 to 1.444 s`, `validated`), and the weight's power has turned: `0.08883088744 ± 3.1e-12 W`. `kinetic K` `100.0000411 ± 7.9e-14 J` and `potential U` `100.0692998 ± 0.069 J`. By hand at the top K = ½ × 14.1421² = 100 J, the part of the energy that carries the ball along, and U = 9.8 × 10.204 = 100 J. At 45° the energy splits half and half; the kinetic energy at the top is not zero.

*t = 2.888.* The landing, window `2.886 to 2.889 s`, `validated`; one step past it `kinetic K` `200.2565436 ± 8.9e-12 J`.

## 4. Energy fixes a speed: [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION), [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY)

**[One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION).** Load it. Three 1 kg balls leave a 30 m cliff at 15 m/s: thrown down 30°, level, and up 30°. By hand each starts with ½ × 15² + 9.8 × 30 = 112.5 + 294 = 406.5 J, so each reaches the ground at √(2 × 406.5) = 28.513 m/s, whatever its direction.

*t = 0.765.* The ball thrown up is near its top, `(9.93764151 ± 1.7e-13, 32.873646 ± 0.0037) m`; select it: `kinetic K` `84.3750045 ± 7.3e-14 J`, `potential U` `322.1617308 ± 0.037 J`. The ball thrown down, at `21.398646 ± 0.0037` m up: `kinetic K` `196.8300045 ± 3.1e-12 J`, `potential U` `209.7067308 ± 0.037 J`. The level one: `140.6025045 ± 1e-12 J` and `265.9342308 ± 0.037 J`. Each reads `mechanical E = K + U` `406.5367353 ± 0.037 J`: one number, three places.

The landings: `Thrown down reaches y = 0 m` at `1.826 ± 2.3e-16 s` (window `1.824 to 1.826 s`, calculator `1.82470207 ± 7.9e-16 s`), `Thrown level` at `2.475 ± 3.1e-16 s` (`2.474 to 2.476 s`, `2.4743583 ± 1e-15 s`), `Thrown up` at `3.356 ± 5.6e-16 s` (`3.355 to 3.357 s`, `3.35531432 ± 1.8e-15 s`), all `validated`. Over their windows the balls thrown down and up fall at `-25.3948 to -25.3752 m/s` and `-25.3986 to -25.379 m/s` with v_x 12.990381 m/s, and the level ball at `-24.2648 to -24.2452 m/s` with v_x 15 m/s: by hand √(12.9904² + 25.3821²) = √(15² + 24.2487²) = 28.513 m/s.

**[Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY).** Load it. A 2 kg and a 10 kg ball dropped from 20 m. *t = 1:* `kinetic K` `96.04 ± 3.8e-12 J` and `480.2 ± 1.9e-11 J`, the weight working at `192.08 ± 3.9e-12 W` and `960.4 ± 2e-11 W`: five times the energy for five times the mass. *t = 2.021:* both land in one step, window `2.02 to 2.022 s`; the weight has done `392.0756168 ± 0.19 J` and `1960.378084 ± 0.97 J`, by hand m g h = 392 J and 1960 J, and both fall at `-19.8156 to -19.796 m/s` over the window. The mass cancels from the speed and stays in the energy.

## 5. The weight's work, by any path, from any zero: [The weight's work, by two paths](preset:WORK_BY_WEIGHT), [Where potential energy is zero](preset:ZERO_OF_POTENTIAL)

**[The weight's work, by two paths](preset:WORK_BY_WEIGHT).** Load it. Two 2 kg balls leave 20 m together, one dropped and one thrown level at 10 m/s. The weight is (0, −19.6) N, so its work over (Δx, Δy) is −19.6 N × Δy: only the drop counts.

*t = 1.* Select each: both read `by its weight` `95.94396 ± 0.096 J` and `change in kinetic energy ΔK` `96.04 ± 3.8e-12 J`; the dropped ball has `kinetic K` `96.04 ± 3.8e-12 J` and the thrown one `196.04 ± 3.8e-12 J`, its 100 J of motion along added.

*t = 2.021.* Both land in one step. The thrown ball is at `(20.21 ± 9.6e-13, -0.003858 ± 0.0099) m`: its displacement, (20.21, −20.004) m, is 28.44 m long against the dropped ball's 20.004 m. Yet the weight's work on each reads `392.0756168 ± 0.19 J`, holding m g h = 392 J, and each has gained `392.2697136 ± 3.8e-11 J`. The weight is a conservative force: its work depends on where a body starts and ends.

**[Where potential energy is zero](preset:ZERO_OF_POTENTIAL).** Load it. Two 2 kg balls fall 20 m: one from 20 m above the origin down to it, one from the origin to 20 m below. Select the lower one at t = 0: `potential U` `0 J`. *t = 1:* the upper ball reads `potential U` `296.05604 ± 0.096 J`, the lower one `-95.94396 ± 0.096 J`: still 392 J apart. Their mechanical energies read `392.09604 ± 0.096 J` and `0.09604 ± 0.096 J`, each holding its own start. *t = 2.021:* both arrivals noticed, window `2.02 to 2.022 s`; the potential energies read `-0.0756168 ± 0.19 J` and `-392.0756168 ± 0.19 J`, and the weight's work on each `392.0756168 ± 0.19 J`. Moving the zero of potential energy shifts every U by one constant and changes no difference, no work and no motion (A3.8).

## 6. Work along a displacement: [Work done by a sideways push](preset:SIDEWAYS_WORK)

Load it. A 1 kg probe glides at (10, 0) m/s; a `push` of (0, 2) N acts on it from 2 s to 7 s, square to its motion at first. It is stepped every 1 ms. By hand, by 7 s it has moved (50, 25) m since 2 s and moves at (10, 10) m/s, so the push's work is (0, 2) N · (50, 25) m = 50 J, and K grows from 50 J to 100 J.

*t = 2.001.* `by push` `0 ± 2e-6 J`, and `of push` `0.004 ± 4.3e-19 W`: the first step of the push gave v_y = 0.002 m/s, and F · v = 2 N × 0.002 m/s. The push works only on the sideways speed it has made.

*t = 4.5.* `kinetic K` `62.5 ± 1.7e-12 J`, `by push` `12.495 ± 0.005 J`, `change in kinetic energy ΔK` `12.5 ± 1.7e-12 J`, `of push` `10 ± 6.7e-13 W`. By hand y = (t − 2)² = 6.25 m, so 2 × 6.25 = 12.5 J, and the power 2 N × 5 m/s. The watch `Probe reaches v_y = 5 m/s` answers at `4.501 ± 7.3e-16 s`, window `4.499 to 4.501 s`, `validated`.

*t = 7.* The probe is at `(70 ± 1.2e-11, 24.995 ± 0.005) m`, moving at `(10, 10 ± 1.3e-12) m/s`: `kinetic K` `100 ± 1.3e-11 J`, `by push` `49.99 ± 0.01 J`. Force times the distance travelled, 2 N × 55.9 m = 111.8 J, would be wrong: work counts only the displacement along the force. *t = 12:* `(120 ± 3.8e-11, 74.995 ± 0.005) m`, the work still `49.99 ± 0.01 J`: with no force there is no work and no change.

## 7. Power: [A car's power](preset:CAR_POWER), [One work, two powers](preset:SAME_WORK_TWO_RATES)

**[A car's power](preset:CAR_POWER).** Load it. A `drive` of (2000, 0) N on a 1000 kg car from rest, stepped every 1 ms. By hand a = 2 m/s², and the power F · v grows with the speed: 4 kW at 1 s, 20 kW at 5 s, 40 kW at 10 s.

*t = 1.* `(0.999 ± 0.001, 0) m` at 2 m/s: `kinetic K` `2000 ± 5.3e-12 J`, `by drive` `1998 ± 2 J`, `of drive` `4000 ± 5.3e-12 W`.

*t = 5.* `Car reaches v_x = 10 m/s` at `5 ± 6.5e-16 s`, window `4.999 to 5.001 s`, calculator `5 ± 6.5e-16 s`, `validated`. `kinetic K` `50000 ± 1.3e-8 J`, a quarter of the end's at half the speed; `by drive` `49990 ± 10 J`; `of drive` `20000 ± 2.7e-9 W`.

*t = 10.* `Stopped at t = 10 s; the clock reads 10 ± 1.3e-15 s.` `(99.99 ± 0.01, 0) m` at `(20 ± 5.6e-12, 0) m/s`: `kinetic K` `200000 ± 1.1e-7 J`, `by drive` `199980 ± 20 J`, `of drive` `40000 ± 1.1e-8 W`. By hand 2000 N × 100 m = 200 kJ = ½ × 1000 × 20². The average power is 200 kJ / 10 s = 20 kW, half the final 40 kW: a constant force needs more power the faster its body goes.

**[One work, two powers](preset:SAME_WORK_TWO_RATES).** Load it. Two 1 kg blocks: the **Slow push**, 5 N for 2 s, and the **Fast push**, 20 N for 0.5 s, stepped every 0.5 ms. By hand each moves its block to 10 m/s and does ½ × 1 × 10² = 50 J: 5 N × 10 m and 20 N × 2.5 m.

*t = 0.5.* The fast push ends: its block's `kinetic K` `50 ± 1.7e-12 J`, `by push` `49.95 ± 0.05 J`. The slow block's `kinetic K` `3.125 ± 1.1e-13 J`, `by push` `3.121875 ± 0.0031 J`, `of push` `12.5 ± 2.2e-13 W`. The fast push delivered 50 J in a quarter of the time: on average 100 W against 25 W, and at its end 20 N × 10 m/s = 200 W.

*t = 0.7505 and 1.4145.* The blocks reach x = 5 m: the fast one at `0.7505 ± 1.2e-16 s` (window `0.7495 to 0.751 s`, calculator `0.75 ± 1.6e-16 s`), the slow one at `1.4145 ± 2.1e-16 s` (window `1.414 to 1.415 s`, calculator `1.41421356 ± 2e-16 s`, √2 s), both `validated`.

*t = 2.* `Stopped at t = 2 s; the clock reads 2 ± 2.6e-16 s.` The slow block: `kinetic K` `50 ± 1.1e-11 J`, `by push` `49.9875 ± 0.013 J`. The fast block, gliding since 0.5 s, is at `(17.4975 ± 0.0025, 1) m` with its `50 ± 1.7e-12 J`. One work, done at two rates.

## 8. Negative work: [Braking: work taken away](preset:BRAKING_WORK)

Load it. A 1000 kg car at (20, 0) m/s with `brakes` of (−5000, 0) N, stepped every 1 ms. At t = 0: `kinetic K` `200000 J` and `of brakes` `-100000 W`, −5000 N × 20 m/s. By hand all 200 kJ must go to the brakes' work: −5000 N × d = −200 kJ, d = 40 m, in 4 s.

*t = 1.* `kinetic K` `112500 ± 1.4e-8 J` at 15 m/s; `by brakes` `-87512.5 ± 13 J` against `change in kinetic energy ΔK` `-87500 ± 1.4e-8 J`; `of brakes` `-75000 ± 4.8e-9 W`.

*t = 2.* `(30.005 ± 0.005, 0) m` at 10 m/s, half the speed, with `kinetic K` `50000 ± 1.7e-8 J`, a quarter of the energy: three quarters gone in 30 m.

*t = 4.* `Stopped when Car reaches v_x = 0 m/s; the clock reads 4 ± 5.2e-16 s.` The event: window `3.999 to 4.001 s`, calculator `4 ± 5.2e-16 s`, `validated`, x over the window `39.999997 to 40.020003 m`. The car reads `(40.01 ± 0.01, 0) m`, and `by brakes` `-200050 ± 50 J` against `change in kinetic energy ΔK` `-200000 ± 3.1e-21 J`. A force against the motion takes kinetic energy away; stopping distance, ½ m v²/F, grows as the square of the speed.

## 9. Two forces, and a pair: [The work on a rocket](preset:ROCKET_WORK), [Skaters pushing apart](preset:PUSH_APART)

**[The work on a rocket](preset:ROCKET_WORK).** Load it. Tier 2's model rocket, read for energy: 2 kg, a `thrust` of (0, 50) N until 2 s, Earth's field, stepped every 1 ms. By hand at burnout the rocket is 30.4 m up at 30.4 m/s: the thrust has done 50 × 30.4 = 1520 J and the weight −19.6 × 30.4 = −595.84 J, together the 924.16 J of K = ½ × 2 × 30.4².

*t = 1.* `(0, 7.5924 ± 0.0076) m`: `by thrust` `379.62 ± 0.38 J`, `by its weight` `-148.81104 ± 0.15 J`, `kinetic K` `231.04 ± 3e-12 J`; `of thrust` `760 ± 5e-12 W` and `of its weight` `-297.92 ± 2e-12 W`.

*t = 2.* Burnout: `(0, 30.3848 ± 0.015) m`, `kinetic K` `924.16 ± 1.2e-11 J`, `by thrust` `1519.24 ± 0.76 J`, `by its weight` `-595.54208 ± 0.89 J`. The system line: `Mechanical energy 1519.70208 ± 0.3 J, at the start 0 J: CHANGED.` A force other than the weight changes the mechanical energy, by its work.

*t = 5.103.* The top: `Rocket reaches v_y = 0 m/s`, window `5.102 to 5.103 s`, calculator `5.10204082 ± 1.8e-15 s`, `validated`, y over the window `77.520615 to 77.581427 m`. `potential U` `1520.000004 ± 0.6 J`, `kinetic K` `8.835999996e-5 ± 5.3e-14 J`: the thrust's work, stored. By hand 2 × 9.8 × 77.551 = 1520 J.

*t = 9.081.* `Stopped when Rocket reaches y = 0 m; the clock reads 9.081 ± 1.7e-15 s.` The weight's work over the whole flight reads `0.1342991997 ± 1.6 J`, zero, and `kinetic K` `1520.516438 ± 5.3e-10 J`. The Energy graph's line: `now 1520.3821 ± 0.98 J;  at the start 0 J;  change +1520.38 J (nominal)`; the curve rises through the burn and stays level after it, while the weight alone acts.

**[Skaters pushing apart](preset:PUSH_APART).** Load it. A 50 kg and a 100 kg skater push apart with 100 N for 1 s, a pair. By hand 2 and 1 m/s²: in 1 s the light skater moves 1 m and the heavy one 0.5 m, so the equal and opposite pushes do 100 J and 50 J.

*t = 0.5.* The light skater: `kinetic K` `25 ± 6.5e-14 J`, `of push` `100 ± 1.3e-13 W`; the heavy one: `12.5 ± 3.2e-14 J`, `50 ± 6.5e-14 W`. Equal forces, unequal powers: F · v, and the light skater moves twice as fast.

*t = 1.* The push ends: `by push` `99.9 ± 0.1 J` and `49.95 ± 0.05 J`, against `kinetic K` `100 ± 2.6e-13 J` and `50 ± 1.3e-13 J`. The system line reads the pair's momentum, `(0 ± 2.7e-13, 0) kg m/s`, `kept`, and its mechanical energy, `150 ± 4e-13 J, at the start 0 J: CHANGED`: the two forces add to zero, and their works add to 150 J. *t = 3:* `(-5.499 ± 0.001, 0) m` and `(2.9995 ± 0.0005, 0) m`, gliding apart with their energies unchanged.

## 10. Three axes: [Kicks in three directions](preset:KICKS_IN_SPACE), [A drone's slanted thrust](preset:DRONE_CLIMB)

**[Kicks in three directions](preset:KICKS_IN_SPACE).** Load it: a solid scene. Three 0.45 kg balls kicked at 20 m/s, 30°, 45° and 60° up, turned 0°, 30° and −45°. By hand each starts with ½ × 0.45 × 20² = 90 J and lands at the height it left, so with 90 J, at 20 m/s.

*t = 1.* The balls are `5.1049 ± 0.0049`, `9.24703562 ± 0.0049` and `12.4254081 ± 0.0049` m up, with `kinetic K` `67.509 ± 8.5e-14 J`, `49.2421819 ± 5.9e-13 J` and `35.22555939 ± 1.6e-12 J`; each reads `mechanical E = K + U` `90.021609 ± 0.022 J`. Kinetic energy is ½ m (v_x² + v_y² + v_z²): turning a kick changes nothing in it.

The landings: `2.042 ± 4.4e-16 s` (window `2.04 to 2.043 s`), `2.888 ± 4.7e-16 s` (`2.886 to 2.889 s`) and `3.536 ± 4.3e-16 s` (`3.534 to 3.537 s`), all `validated`; the high kick's z over its window is `-25.010367 to -24.989154 m`, turned back 45°.

**[A drone's slanted thrust](preset:DRONE_CLIMB).** Load it. A 1 kg drone with a `thrust` of (3, 14.8, 4) N for 2 s in Earth's field. By hand the net force is (3, 5, 4) N; at 2 s the drone is at (6, 10, 8) m, and the thrust's work is 3 × 6 + 14.8 × 10 + 4 × 8 = 198 J along all three axes, the weight's −9.8 × 10 = −98 J.

*t = 1.* `(1.4985 ± 0.0015, 2.4975 ± 0.0025, 1.998 ± 0.002) m`: `by thrust` `49.4505 ± 0.05 J`, `by its weight` `-24.4755 ± 0.025 J`, `of thrust` `99 ± 1.6e-12 W` (3 × 3 + 14.8 × 5 + 4 × 4), `of its weight` `-49 ± 8.7e-13 W`.

*t = 2.* `(5.997 ± 0.003, 9.995 ± 0.005, 7.996 ± 0.004) m`: `kinetic K` `100 ± 9.4e-12 J`, `by thrust` `197.901 ± 0.099 J`, `by its weight` `-97.951 ± 0.15 J`.

*t = 3.021.* The top, window `3.02 to 3.021 s`, calculator `3.02040816 ± 1.2e-15 s`, `validated`: `kinetic K` `50.00001682 ± 4.7e-12 J`, `potential U` `148.0000116 ± 0.098 J`. By hand at the top the drone moves at (6, 0, 8) m/s, ½ × (36 + 64) = 50 J: the 50 J the sideways thrust gave is kept as horizontal motion, and 148 J is potential.

*t = 4.777.* `Stopped when Drone reaches y = 0 m; the clock reads 4.777 ± 5.5e-16 s.` `kinetic K` `198.1712266 ± 2.6e-11 J`: all the thrust's work, √396 = 19.900 m/s.

## 11. Forward Euler's drift: [Euler's energy drift](preset:EULER_ENERGY_DRIFT)

Load it. A 1 kg ball 490 m up, stepped every 0.1 s, a step chosen large so that the drift shows: the spec's second Tier 3 scenario. By hand it starts with 9.8 × 490 = 4802 J, and Euler's position stays above the true one by ½ g t dt, so its energy climbs by ½ m g² t dt.

**One step.** `(0, 490 ± 0.049) m` at `(0, -0.98 ± 1.9e-16) m/s`: `kinetic K` `0.4802 ± 2.1e-16 J`, `potential U` `4802 ± 0.48 J`, `mechanical E = K + U` `4802.4802 ± 0.48 J`. The first step moved the ball at the velocity it began with, none.

*t = 1.* `kinetic K` `48.02 ± 3.8e-14 J`, `potential U` `4758.782 ± 4.8 J`, `mechanical E = K + U` `4806.802 ± 4.8 J`: 4.802 J above the start, ½ × 9.8² × 1 × 0.1. *t = 5:* `4826.01 ± 24 J`, 24.01 J above.

*t = 10.* `Stopped at t = 10 s; the clock reads 10 ± 1.2e-15 s.` The calculator's ball is at the ground; Euler's reads `(0, 4.9 ± 4.9) m` at `(0, -98 ± 2.7e-13) m/s`. `kinetic K` `4802 ± 2.7e-11 J`, all of the start's, and on top of it `potential U` `48.02 ± 48 J`. The Energy graph's line: `now 4850.02 ± 48 J;  at the start 4802 ± 7.8e-13 J;  change +48.02 J (nominal)`. The range still holds the start; the nominal value has climbed.

**Compare.** The field holds `0.1, 0.001`. **Run comparison**: the drift table reads `4802 ± 7.8e-13 J`, `4850.02 ± 48 J`, `+48.02 J`, `100×` at 0.1 s, and `4802 ± 7.8e-13 J`, `4802.4802 ± 0.48 J`, `+0.4802 J`, `1×` at 1 ms; the error table, `4.9 m` and `0.049 m`. A step a hundred times smaller, a drift a hundred times smaller: the drift comes from the integrator, and the physics keeps the energy.

## 12. Thought experiments: [A crash as a fall](preset:CRASH_AS_A_FALL), [Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN), [The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT)

These three presets earn the lesson's laws: the speed counts twice in the energy, work belongs to a frame, and energy is kept because the law keeps no calendar. Each explainer gives the full account; here is what to watch for.

**[A crash as a fall](preset:CRASH_AS_A_FALL).** Load it and press **Play**. Two 1500 kg cars fall in the Earth's real pull, from 39.29 m and from 157.15 m. At 1 s both have fallen 4.9 m at about 9.82 m/s, the lower car a little faster, 9.82011 m/s against 9.81974 m/s, since the pull is stronger nearer the Earth. The first car reaches 100 km/h and the ground at 2.83 s, both windows holding the calculator's moments, *validated*, with ½ × 1500 × 27.78² = 578 751 J of kinetic energy, the potential energy it started with. The second reaches 200 km/h and the ground at 5.66 s: twice the speed, four times the height, twice the time.

**[Work seen from a train](preset:WORK_SEEN_FROM_A_TRAIN).** Play it and open the Readings' Energy tab. At 1 s select the ball thrown on the platform: the hand did 99.5 ± 0.5 J and the ball gained 100 J, *agree*. Select the ball thrown on the train: 699.5 ± 0.5 J done and 700 J gained, *agree*. Select the train: −599.995 J done and −599.995 J of kinetic energy lost. One push, two works, each equal to its own kinetic energy gained; the 600 J between them is u · Δp = 30 m/s × 20 kg m/s, and it came out of the train.

**[The pull switched on mid-flight](preset:PULL_SWITCHED_ON_MID_FLIGHT).** Play it and open the Environment panel. Until 1 s the ball climbs at a steady 10 m/s with 50 J of kinetic energy and the Laws table reads energy *kept*. At 1 s the pull comes on, the ball 10 m up: the mechanical energy reads 148.202 J, 50 J of kinetic energy and 98.2021 J of potential energy the place now has, and the line above the Laws table reads *Checked from t = 1 s, when the environment changed*. The ball tops out at 2.019 s and passes its starting height at 3.773 s, both events *validated*, the calculator's velocity there −17.2164 m/s. The work account reads 98.33 ± 0.27 J done by the weight against 98.46 J of kinetic energy gained, *agree*: the theorem holds, while the energy of the old law and of the new are two different sums.

## 13. An energy account kept by hand

**The account.** **New scene** > **A plane, 2 axes**, step `0.001`. Add a body with a mass, `Block`, 1 kg at (0, 10) m: the Readings and the graphs gain their **Energy** tabs. Choose Earth's field and set a force `push` of (2, 0) N. The Energy tab: `potential U` `98 ± 1.6e-14 J`, `by push` `0 J`, `by its weight` `0 J`.

*t = 1.* The block is at `(0.999 ± 0.001, 5.1049 ± 0.0049) m` at `(2 ± 2.4e-15, -9.8 ± 2e-13) m/s`. The account: `by push` `1.998 ± 0.002 J`, `by its weight` `47.97198 ± 0.048 J`, `total work W` `49.96998 ± 0.05 J`, `change in kinetic energy ΔK` `50.02 ± 1.9e-12 J`, the verdict `W = ΔK  ✓`. By hand the push did 2 × 1 = 2 J and the weight 9.8 × 4.9 = 48.02 J: K = ½ × (2² + 9.8²) = 50.02 J.

**A velocity set by hand.** Type the velocity (2, 0) in the Inspector. The heading now reads the account `since t = 1 ± 1.3e-16 s`: `total work W` `0 ± 0.1 J`, `change in kinetic energy ΔK` `0 J`. A velocity typed is no work, and the account starts over from it (A3.11).

*t = 2.* `(3.998 ± 0.002, 0.2098 ± 0.0098) m`: `by push` `5.998 ± 0.006 J`, `by its weight` `47.97198 ± 0.14 J`, `change in kinetic energy ΔK` `54.02 ± 2.8e-12 J`, since 1 s. By hand the push did 2 × 3 = 6 J over the 3 m it moved the block, and the weight 9.8 × 4.9 = 48.02 J again: 54.02 J.

**A jump by hand.** Type the position (0, 10). The block jumps back up: `potential U` `98 ± 1.6e-14 J`, `mechanical E = K + U` `154.02 ± 2.8e-12 J`, and the work account is unchanged, `by its weight` `47.97198 ± 0.14 J`. A jump is no displacement and does no work (A3.10). *t = 2.5:* the weight has done `107.97297 ± 0.17 J` since 1 s: 47.97 J before the jump and, by hand, 9.8 × 6.125 = 60.03 J over the 6.125 m it fell after it.

## 14. The limit: a hundred seconds of drift

The spec's trigger: take off forward Euler's mask. A 1 kg ball dropped from 20 m, stepped every 0.1 s for 100 s, ought to keep the 196 J it starts with. Build it: **New scene** > **A plane, 2 axes**, step `0.1`; a body with a mass, 1 kg at (0, 20) m; Earth's field; the stop at `100` s; run. `Stopped at t = 100 s; the clock reads 100 ± 1.2e-14 s.` The ball is at `(0, -48931 ± 49) m`, falling through a ground that stops nothing, at `(0, -980 ± 1.5e-11) m/s`. The Energy tab: `kinetic K` `480200 ± 1.5e-8 J`, `potential U` `-479523.8 ± 4.8e2 J`, `mechanical E = K + U` `676.2 ± 4.8e2 J`. The Energy graph's line: `now 676.2 ± 4.8e2 J;  at the start 196 ± 3.2e-14 J;  change +480.2 J (nominal)`. By hand ½ m g² t dt = ½ × 96.04 × 100 × 0.1 = 480.2 J. Compare at `0.1, 0.01` gives `+480.2 J` and `+48.02 J`, `10×` and `1×`. The range still holds 196 J, since the engine declares Euler's error; an integrator that kept the energy would have nothing to declare.

`tests/test_tier3_energy_drift.py` asks Tier 3 to keep that energy to a millionth over the 100 s and fails on that assertion. It is marked as an expected failure, strictly. Run it:

```
python3 -m pytest tests/test_tier3_energy_drift.py -rx
XFAIL tests/test_tier3_energy_drift.py::test_a_ball_falling_for_100s_at_dt_0_1s_keeps_its_mechanical_energy_to_a_millionth - forward Euler's energy climbs by 1/2 m g^2 t dt: 480.2 J of 196 J over 100 s
```

The cure is a symplectic integrator, Tier 5's. First, at [Tier 4](tier4.md), bodies with a radius collide, and the momentum the Readings have listed since Tier 2 is kept through the collisions; [Tier 5](tier5.md) then answers this drift.

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11 (work, kinetic and potential energy, conservative forces, the conservation of mechanical energy) and Lecture 3 (the dot product); MIT 18.03 Spring 2010 (Mattuck), Lecture 2 (forward Euler's first-order error, which the drift measures); as cited in `docs/tier_notes/tier3.md`.
