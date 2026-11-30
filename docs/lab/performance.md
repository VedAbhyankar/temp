# The sandbox's frame time

Measured 2026-11-15 with `tools/frame_profile.py` on every preset of `simulation.presets.ALL` (558). Nothing in `engine/`, `simulation/` or `viz/` was changed. This page gives the measurements, the hot spots they show, and the fixes proposed; no fix is built yet.

## 1. How it was measured, and what the numbers can claim

Each preset is loaded in its own process into an offscreen `SandboxWindow` of 1600 x 980 (as `viz/__main__.py` opens it), and 30 frames are played as `Clock._tick` plays them at the sandbox's own speed, 1 simulated second per second: the steps one 16 ms frame asks for, `min(STEPS_PER_FRAME, 0.016 s / dt)` with the debt carried, then `refresh`. Per frame: the time in `scene.step` (summed over the frame's steps; look-ahead copies' steps count inside the step that makes them), the time in `refresh`, and the total, all by `time.perf_counter`. After the frames, one step alone and one refresh alone are timed from the reset state. The 25 slowest presets are run again under `cProfile` for 10 frames. Presets that reach their stop are reset and played on.

Three limits, stated before the numbers:

1. The machine was shared. The load average read 10 to 185 during the three passes (other agents ran at the same time on 10 cores), so every wall time here is an upper bound, inflated by a factor that is not known and varied between passes. Where a preset was measured in more than one pass the table takes the smallest frame time, the pass least contended. The ten slowest differ by up to 1.7 times between passes (CROWDED_WALLS 62.9 s and 85.4 s; MAGNETIC_BOTTLE 68.8 s and 45.1 s). Orders of magnitude and the shares between step and refresh are firm; a figure to better than a factor of two is not claimed. The ratio of two presets in the same pass is more reliable than either's absolute time.
2. Refresh here is the reading and the redrawing the program does inside `refresh`; Qt's own painting of the widgets runs in the event loop between frames and is not in the measure (no event loop turns between frames in this harness). The drawing share is therefore a lower bound. A paint-inclusive measure (`window.grab()` per frame) is the next thing to add.
3. 18 presets have no frames: they refused to load (the three alternate-universe and step-bound refusals are by design: CAVITY_OF_NEGATIVE_VISCOSITY, CHANNEL_POISEUILLE_STEP_PAST_BOUND, DYE_IN_A_STREAM_COURANT_TWO) or did not load inside the limit of 200 s (several Ising and counting presets, among them ISING_IN_SPACE, ISING_FOUR_AXES, COUNTS_IN_SPACE). Their load time is itself a lag: the click on the preset freezes the window. They are listed in `logs/frame_profile_final/summary.md` and in the preset's raw file. CHANNEL_POISEUILLE and CHANNEL_POISEUILLE_COARSE end the process with "Pure virtual function called" while the window closes; their frames were taken.

Raw data: `logs/frame_profile_20261115_loaded/` (first pass, load above 100), `logs/frame_profile_load50/`, `logs/frame_profile_final/` (third pass, stopped at about 420 of 558 presets in the preset order; raw per-preset files only); the first two passes each have `frames.tsv`, `summary.md` and `profiles/` of their 25 slowest. The tables above merge the three passes, taking each preset's smallest frame time. The logs folder is not committed. The target is 60 frames a second, 16.7 ms a frame; `docs/project/plans/platforms.md` sets no frame time.

## 2. Where the time is, in one finding

The frame time is almost always steps per frame times the cost of one step, and the steps per frame is set by the step size and leaves the cost out of it.

At speed 1 the clock asks for `0.016 s / dt` steps. For a preset of step 1 ms that is 16 steps; for a charge or a gas at dt = 1e-11 s it is 1.6e9, which `STEPS_PER_FRAME` cuts to 4000. The window then does 4000 steps before it draws or answers a click, whatever they cost. A step of 2 ms (AURORA) makes a frame of 4000 x 2 ms = 8 s; a step of 170 ms (RADIO_ANTENNA_RADIATES) makes 13 s. The sandbox plays 4000 dt of simulated time per frame (1.2e-4 s for AURORA's 3e-8 s step), a tiny span of motion in many seconds of freeze. This one rule, in `viz/clock.py`, is the lag the owner reads as "extremely laggy"; the step cost decides only how long each freeze lasts.

Across the 540 presets with frames (smallest frame time over the passes):

| measure | value |
|---|---|
| median of the presets' median frame times | 58.8 ms |
| presets within 16.7 ms | 159 of 540 |
| share of all frame time in `scene.step` | 79.8 % |
| share in `refresh` (readings and redrawing, paint excluded) | 20.2 % |

## 3. Frame time by tier

Median, 90th percentile and slowest of the presets' median frame times in each tier; "within" counts presets at or under 16.7 ms; "step" is the share of that tier's frame time spent stepping.

| tier | presets | median (ms) | 90th pct (ms) | slowest (ms) | within 16.7 | step |
|---|---|---|---|---|---|---|
| 0 | 22 | 10.6 | 46.0 | 62 | 15 | 23 % |
| 1 | 38 | 16.8 | 99.9 | 798 | 19 | 39 % |
| 2 | 26 | 79.9 | 177.5 | 195 | 0 | 39 % |
| 3 | 22 | 65.0 | 263.4 | 657 | 0 | 62 % |
| 4 | 31 | 256.7 | 1633.7 | 1950 | 0 | 86 % |
| 5 | 60 | 65.9 | 259.2 | 1014 | 14 | 43 % |
| 6 | 18 | 34.3 | 263.2 | 522 | 6 | 48 % |
| 7 | 22 | 427.8 | 5006.1 | 14941 | 0 | 90 % |
| 8 | 22 | 861.6 | 2799.5 | 12725 | 0 | 73 % |
| 9 | 27 | 1034.0 | 23159.2 | 116346 | 0 | 94 % |
| 10 | 11 | 24.9 | 73.2 | 88 | 3 | 12 % |
| 11a | 23 | 266.1 | 2976.6 | 45120 | 2 | 93 % |
| 11b | 6 | 382.1 | 4222.0 | 4222 | 0 | 90 % |
| 11c | 13 | 149.4 | 2749.3 | 13053 | 2 | 88 % |
| 11d | 23 | 7.4 | 211.6 | 240 | 13 | 3 % |
| 12 | 47 | 1855.3 | 33889.9 | 163245 | 16 | 96 % |
| 13a | 22 | 31.5 | 171.9 | 1714 | 9 | 90 % |
| 13b | 17 | 402.0 | 1947.6 | 2101 | 0 | 76 % |
| 14a | 5 | 9.8 | 13.5 | 14 | 5 | 0 % |
| 14b | 17 | 15.0 | 38.7 | 40 | 12 | 0 % |
| 14c | 4 | 281.5 | 3902.1 | 3902 | 1 | 100 % |
| 14d | 4 | 6.5 | 15.9 | 16 | 4 | 0 % |
| 14e | 9 | 23.1 | 34.7 | 35 | 4 | 0 % |
| 15a | 2 | 32.5 | 44.6 | 45 | 0 | 0 % |
| 15b | 2 | 36.7 | 43.8 | 44 | 0 | 4 % |
| 15c | 2 | 40.0 | 50.4 | 50 | 0 | 3 % |
| 15d | 3 | 5385.3 | 5393.9 | 5394 | 1 | 100 % |
| 16a | 5 | 6.6 | 9.7 | 10 | 5 | 0 % |
| 16b | 3 | 6.8 | 7.8 | 8 | 3 | 0 % |
| 16c | 2 | 6.4 | 6.5 | 6 | 2 | 0 % |
| 17a | 1 | 293.1 | 293.1 | 293 | 0 | 12 % |
| 17b | 5 | 6.5 | 14.2 | 14 | 5 | 0 % |
| 17c | 6 | 2.8 | 6692.6 | 6693 | 5 | 90 % |
| 17d | 6 | 6.7 | 6.9 | 7 | 6 | 0 % |
| 18a | 7 | 13.5 | 92.4 | 92 | 4 | 0 % |
| 18c | 2 | 33.9 | 37.6 | 38 | 0 | 0 % |
| 18d | 2 | 34.4 | 41.5 | 42 | 0 | 0 % |
| 19 | 3 | 7.1 | 7.5 | 8 | 3 | 0 % |

Tiers 14 to 19 are replays of saved runs and tables: they do no stepping and cost only `refresh` (6 to 50 ms), apart from BELL_CHSH (14c: one step alone takes 0.014 ms, yet a frame of 16 steps takes 3.9 s, so a step on the frame's path costs about 240 ms where the calibration reads 0.014 ms; an outlier to look at, perhaps a watch or a law check that runs after the first steps) and the GW150914 pair (15d, 80 ms a step, 160 steps a frame).

## 4. The families, and how far each is from 16.7 ms

| family | presets | median | 90th pct | slowest | within 16.7 ms | median / 16.7 ms |
|---|---|---|---|---|---|---|
| charges, 11a and 11b | 29 | 347 ms | 4.2 s | 45.1 s (MAGNETIC_BOTTLE) | 2 | 21 times |
| light and fields that move, 11c and 11d | 36 | 21 ms | 490 ms | 13.1 s (RADIO_ANTENNA_RADIATES) | 15 | 1.3 times; 11c alone 9 times |
| gases and statistical systems, 12 | 47 | 1.86 s | 33.9 s | 163 s (ISING_CRITICAL_SLOWING_DOWN) | 16 | 111 times |
| oscillation, springs, chains, 9 | 27 | 1.03 s | 23.2 s | 116 s (STEEL_CRADLE) | 0 | 62 times |
| contacts and constraints, 4, 7, 8 | 75 | 462 ms | 2.2 s | 14.9 s (THE_BREAK) | 0 | 28 times |
| the speed of light, 13b | 17 | 402 ms | 1.9 s | 2.1 s | 0 | 24 times |
| gravitation, 5 | 60 | 66 ms | 259 ms | 1.0 s | 14 | 4 times |
| flow, 13a | 22 | 31.5 ms | 172 ms | 1.7 s | 9 | 1.9 times |
| replays, 14 to 19 | about 120 | 6 to 40 ms | | 5.4 s (GW150914, 3) | most | 0.4 to 2.4 times |

The owner's three families are all far off: charges by a factor of 21 at the median and 2700 at the worst, thermodynamics by 111 and 9800, light by 9 within tier 11c (the Yee grid) and fine in 11d (drawn rays, 7 ms median).

## 5. The 25 slowest presets

(Frame time in ms is the median of 30 frames at speed 1; "one step" is the median of 100 steps timed alone; "x" is frame time over 16.7 ms.)

| preset | tier | steps / frame | dt (s) | one step (ms) | step (ms) | refresh (ms) | frame (ms) | x |
|---|---|---|---|---|---|---|---|---|
| ISING_CRITICAL_SLOWING_DOWN | 12 | 4000 | | | 159319 | 1335 | 163245 | 9775 |
| STEEL_CRADLE | 9 | 4000 | 5e-07 | 13.8 | 115410 | 548 | 116346 | 6967 |
| PISTON_SLOW_AND_SLAMMED | 12 | 4000 | 2e-11 | 1650 | 105054 | 65 | 105194 | 6299 |
| CROWDED_WALLS | 12 | 4000 | | | 62182 | 327 | 62885 | 3766 |
| MAGNETIC_BOTTLE | 11a | 4000 | 1e-08 | 15.9 | 41583 | 149 | 45120 | 2702 |
| FOURIERS_LAW | 12 | 4000 | 5e-11 | 173 | 41604 | 648 | 42922 | 2570 |
| NEWTON_AGAINST_LAPLACE | 12 | 4000 | 1e-11 | 1030 | 33388 | 213 | 33890 | 2029 |
| CHAIN_BECOMES_STRING | 9 | 34 | 4.7e-04 | 899 | 18682 | 4968 | 23650 | 1416 |
| RIGID_AGAINST_DEFORMABLE | 9 | 4000 | 2e-07 | 35.6 | 22941 | 117 | 23159 | 1387 |
| SOUND_IN_A_NARROW_TUBE | 12 | 4000 | 1e-11 | 672 | 20395 | 130 | 20692 | 1239 |
| BOYLES_J_TUBE | 12 | 4000 | 5e-11 | 223 | 19838 | 131 | 20092 | 1203 |
| BALL_STACK | 9 | 800 | 2e-05 | 9.75 | 16920 | 84 | 17006 | 1018 |
| THE_BREAK | 7 | 800 | 2e-05 | 12.9 | 14418 | 464 | 14941 | 895 |
| RADIO_ANTENNA_RADIATES | 11c | 4000 | 5e-10 | 168 | 12867 | 81 | 13053 | 782 |
| COULOMBS_REPOSE | 8 | 160 | 1e-04 | 92 | 10621 | 1307 | 12725 | 762 |
| STEEL_ROD_PUSHED | 9 | 4000 | 1.92e-06 | 34.9 | 11631 | 438 | 12495 | 748 |
| A_MILLION_BEADS | 9 | 4000 | 1.6e-06 | 37.4 | 11561 | 304 | 12162 | 728 |
| IDEAL_GAS_LAW | 12 | 4000 | 2e-11 | 68.7 | 10702 | 56 | 10887 | 652 |
| ICE_LAW_BESIDE_CONSTANT_E | 7 | 4000 | 1e-06 | 3.69 | 8307 | 123 | 8563 | 513 |
| STACK_OF_TEN | 8 | 16 | 1e-03 | 457 | 6199 | 1012 | 8150 | 488 |
| SPRINGY_NEWTONS_CRADLE | 9 | 3200 | 5e-06 | 9.25 | 7419 | 33 | 7499 | 449 |
| AURORA | 11a | 4000 | 3e-08 | 2.04 | 7067 | 12 | 7122 | 426 |
| ISING_CRITICAL_COUPLING_BY_MONTE_CARLO | 17c | 4000 | 1e-11 | 2.07 | 6004 | 278 | 6693 | 401 |
| REVERSED_GAS | 12 | 4000 | 2e-12 | 16.1 | 6254 | 93 | 6417 | 384 |
| HOT_ELECTRON_GAS | 12 | 4000 | 1e-20 | 88.2 | 903 | 2743 | 5967 | 357 |

The preset with the fewest steps a frame among these, CHAIN_BECOMES_STRING (34 steps), still takes 18.7 s: 550 ms a step.

## 6. The hot spots, with their cause and the fix

Shares are of the profile's cumulative time in the preset named; the profiles are in `logs/frame_profile_*/profiles/KEY.txt` (15 functions by cumulative time and 15 by own time) and `refresh_profiles/`.

### Hot spot 1: the steps per frame the clock asks for (all families; about 80 % of all frame time)

`viz/clock.py` `_tick` takes `STEPS_PER_FRAME = 4000` steps before it returns to the event loop (section 2). A frame is as long as 4000 steps, 8 s for a 2 ms step.

Fix: step against a deadline; the count of steps stops being the limit. `_advance` takes steps until the speed's quota is met or about 10 ms of wall time has passed (checked every few steps with one `perf_counter`), and keeps the unmet debt. The window then answers at 60 frames a second whatever a step costs; the simulation runs as fast as the machine allows, reported as "x real time" (the scene's speed read-out). Gain: every frame of every preset falls to about 10 ms of stepping plus the refresh, so a 163 s freeze becomes a smooth, slow run. Changes a number on screen: no. The scene takes the same steps in the same order with the same ranges; only the number of steps between two drawings changes, and it is already variable. The coordinator's rule holds: any drawing made between steps (an interpolated position for smoothness) must be labelled as drawing; this fix draws the state after a whole step only, so none arises. This fix does not make a heavy preset play at real time: at the measured step costs a charge at dt = 3e-8 s runs at 1.5e-5 of real time (AURORA), which is the next hot spots' job.

### Hot spot 2: the proven-range arithmetic in the inner loops (steps of charges, springs, contacts, collisions; 40 to 70 % of those profiles)

`Quantity.__mul__` (`mathematics/quantity.py:527`) is called 1.05 million times in 10 frames of AURORA (28 s of the 51 s profile, 55 %); with its helpers `_two_product`, `_make_from_ends`, `_set` and `_exponents` it is the top own-time entry in every non-gas profile: RIGID_AGAINST_DEFORMABLE 1.47 million calls (36 s of 107 s, 34 %), COULOMBS_REPOSE 1.1 million (28 of 55 s, 51 %), A_MILLION_BEADS 0.83 million (21 of 57 s, 36 %), COLLISION_IN_SPACE 0.52 million (10 of 30 s, 35 %). Each multiplication builds a new `Quantity`, computes the error-free product, and tracks the unit exponents in a dict. `Vector.__mul__` and `Vector.magnitude` add a generator expression per call (`vector.py:149`, `:156`, `:217`: 0.14 million and 0.56 million calls in AURORA, 13 s, 26 %). AURORA's charge step also runs the main advance and the two half-step shadow advances (`charges.py:338`, the estimate behind the declared error), three times the work of one pass.

Fix: a fast path inside the stepper and leaving the Quantity type alone: carry (value, radius) as plain float pairs with the same rounding steps (`two_product` and the next-float widening) through the inner loop, check units once at the step's entry and exit, and build the `Quantity` for the scene's trace only at the end of the step. The results are the same floats and the same radii by construction; a test that runs both paths on the presets and compares values and radii bit for bit gates it. Expected gain: 3 to 5 times on the step of charges, springs, contacts and collisions (the object creation and exponent bookkeeping are most of the multiplication's time, the float operations a small part). Changes a number on screen: no, by the bit-for-bit gate; a mismatch anywhere forbids the fast path there. It does not drop or narrow a range.

### Hot spot 3: the gases' event prediction (tier 12; 85 to 95 % of those profiles)

`gas.py` `advance_to` calls `_take` 0.81 million times in 240 steps of FOURIERS_LAW (91.6 s of 100 s) and 0.47 million in 24 steps of NEWTON_AGAINST_LAPLACE (84 of 87 s). Inside `_take`: `_predict` (79 of 100 s), then `_pair_time` 3.8 million calls (45 s), `_cross` 0.57 million (46 s) and `_meet` 81 thousand (32 s). Each event re-predicts a disc against every neighbour in its cell block with the range arithmetic (`discs_meet`), though most pairs plainly miss.

Fix: a plain-float prefilter before `discs_meet`. Compute the closest approach of the pair with plain floats and a margin set above the largest range the pair can carry (`RANGES.radius`); a pair that misses by more than the margin is dropped without the range arithmetic, a pair near the margin goes to `discs_meet` as now. Every outcome that was MISSES stays MISSES with the same absent entry, every other outcome is computed by the same proven code, so the events, their times and ranges are identical. Expected gain: 2 to 3 times (the profile shows `_pair_time` at 45 % and its caller `_predict` at 79 %). The same holds for `_cross` (the cell crossings): cache a disc's crossing times per cell edge until it changes course. Changes a number on screen: no.

### Hot spot 4: the calculator curves, recomputed over the whole history every refresh (the refresh of 1-axis and 2-axis lessons; tiers 5, 9, 11a)

`Refresh._calculator_samples` (`viz/refresh.py:433`) calls `readings.calculator_samples` for each body, 200 closed-form evaluations spread evenly over the whole run to now (`readings.py:818`). The spacing changes whenever the run grows, so every evaluation is new every frame, and each is a proven-range evaluation (`closed_form.position_at`, `damped`). Measured with 6 frames: WIRE_FIELD_FALLS_AS_ONE_OVER_R 5.8 of 7.4 s of refresh (78 %) with 7179 `position_at` calls; MILLENNIUM_BRIDGE_CROWD 5.5 of 6.3 s (86 %) in `closed_form.damped`. The curve is plain numbers for a graph.

Fix: put the sample moments on a fixed grid (the nth sample at n times a spacing that doubles when the run outgrows 200 samples), and cache each sample by (body, moment, phase): a past moment's closed form never changes, so each frame adds only the new samples. The curve drawn is the closed form at the same kind of moments with the same proven arithmetic; the moments sit at different places than today (a drawing difference, labelled "drawn at these moments" in the graph's tooltip). Gain: refresh falls from 200 to about 2 evaluations a body a frame, 20 to 100 times on those presets. Changes a number on screen: no reading changes; the drawn curve's sample points move, which is drawing.

### Hot spot 5: readings recomputed from the state each refresh (gravitation, gases)

`readings.snapshot` re-reads the accelerations of every body each refresh through `Scene.reading` -> `World.applied_accelerations` -> `fields.pair_force`: 17,424 pair-force calls in 6 frames of ADAMS_PLANET (11 of 14 s of the refresh, 79 %), the pairs' Quantity arithmetic. On the gas page, `gas.energy` (`gas.py:578`, called by `gas_readings.temperature` and `gauges`) sums a `Vector.dot` over every disc each refresh: HOT_ELECTRON_GAS spends 2.7 s a refresh there (800 thousand Quantity multiplications over 4 refreshes), 46 % of its frame.

Fix, three parts. (a) The step already computes the accelerations; keep the last step's and hand them to `snapshot` (the scene's step stores the `shared` accelerations it builds for `_record`), so a refresh after a step reads them from memory and skips the pair forces. (b) Cache `gas.energy` and the other gauges by the gas's event count: a refresh with no event since the last reads the stored figure; during play the gauges are refreshed at 5 a second, the rest of the frame reusing the last, and the panel shows the time of the reading beside it (a drawing-rate choice, labelled). (c) The same for the readings panels that change slowly (assumptions, environment, evidence): refresh them when the scene's step count has moved by one second of the panel's own time, or on a click. Gain: 2 to 5 times on the refresh of N-body presets, 5 to 10 times on gas pages. Changes a number on screen: none on the face of it; a gauge shown at 5 a second shows a figure up to 0.2 s old, with its time stamped, which says when it was read and leaves its value unchanged.

### Further hot spots seen, smaller

- A lookup that is linear in the bodies (CHAIN_BECOMES_STRING): `oscillation.py:66` `holds` is called 1.47 million times in 34 steps and builds the held list each time (`held` at line 76, 41 of 80 s, 51 %). Fix: a set built once when the chain changes. Changes no number.
- The Yee grid (RADIO_ANTENNA_RADIATES, 11c; 99 % in `yee.py:315` `half_step`): already on plain floats, so Python list comprehensions over every cell are the cost (168 ms a step on the grid of that preset). Fix: split the update by row into a precomputed list of slices and use `zip` over row slices to cut the per-cell indexing, expected 1.5 to 2 times; further gain needs the numpy backend of Phase R, which `engine/` does not allow today. The grid's floating rounding bound (`grid_rounding.largest`, `fsum`, 3 s) is kept.
- The Ising sweeps (`ising.py:106` `metropolis_sweep`, 99 % of ISING_SPONTANEOUS_MAGNETIZATION): the spins are updated one at a time in Python; the same deadline fix as hot spot 1 caps the freeze. The rest waits for Phase R.
- Loading is itself a freeze: `load_preset` runs the preset's preview before drawing; 18 presets did not load inside 200 s under load. A preview that runs in a worker thread (`SandboxWindow.previews_in_background` exists and the screenshot tool does not set it) would keep the window alive; not measured separately here.

## 7. What no fix may do

- No fix changes a reading, its range, or the arithmetic that proves it. Each fix above is either a change in how often something is computed (hot spots 1, 4 in part and 5), a cache of a value that cannot change (hot spots 4, 5, the set lookup), or a faster evaluation that gives bit-identical floats and radii, gated by a comparison test on the presets (hot spots 2 and 3). A fast path that disagrees with the proven path anywhere is turned off there.
- Anything drawn between steps is labelled as drawing, and no fix interpolates the state: the scene's states are the steps, and a frame shows a whole step.
- A reading shown at a lower rate carries the time it was read.
- Fixes change drawing only where said: the calculator curve's sample moments (hot spot 4).

## 8. The order to build them in, and the target

1. Hot spot 1 (the deadline in `_tick` and `run_to_stop`'s chunking, one file): every preset answers at 60 frames a second at once, whatever its steps cost. Frame time for the worst presets from minutes to the 10 ms deadline plus refresh.
2. Hot spots 4 and 5 (refresh): the refresh share falls from 20 % of all time; presets of tiers 2 to 6 and 9 come to 5 to 20 ms of refresh, within or near 16.7 ms with the deadline.
3. Hot spots 2 and 3 (the step's arithmetic): the simulated seconds per wall second rise 3 to 5 times for charges, springs, contacts and 2 to 3 times for gases; they do not bring a 1e-11 s step to real time, which no change of constant factor does (RADIO_ANTENNA at 168 ms a step is 3.4e11 steps per simulated second). For those presets the honest target is the deadline of hot spot 1 and a "x real time" read-out beside the clock.

After step 1 alone, the frame time of every preset is about 10 ms plus its refresh: within 16.7 ms for presets whose refresh is under 7 ms (tiers 0, 14d, 16, 17b, 17d, 19 and about half of the rest by the table above) and within 2 to 10 times for the others, which steps 2 and 3 address.


## 9. Speed sprint 4 (2026-11-30): forces cached per state, the phase portrait at the slow rate, and the remaining costs

Branch `perf/sprint4`. No reading's value or range changes: `tools/compare_runs.py` against a snapshot of `main` before the sprint, 558 presets, 0 differences.

### What changed

- `simulation/state_cache.py` `state_value`: a value taken once for each state of the scene under a name. `readings.forces_of`, `pulls_of`, `net_force_of` and `agrees_of` use it, so the snapshot, the power readings and the agreement test take each body's forces, pulls and net force once a state, and `agrees_of` reads the state's one reading of the body (`handedness.about_origin` reads `reading_of`; its own `Scene.reading` had repeated the charges' forces and the pair forces).
- `oscillation.acceleration` takes the held bodies and their accelerations once for a state's readings (`readings._readings_now` marks its dict `"fixed"`); before, each body rebuilt the held list and its key, quadratic in the bodies (CHAIN_BECOMES_STRING: 202,680 calls of `holds`). A recording loop's dict is not marked, so the step's own calls are as before.
- `viz.phase_view.model(scene, focus, kept)`: while playing, the phase plane (the grid of H, 625 evaluations of `hamiltonian`), the sections and the trajectory are read at the slow panels' rate (5 a second) and the frames between show the last read; the row, twins and laws are read every frame. Paused, every refresh reads all. This is a drawing rate, as the slow panels already are. The portrait is rebuilt whole at that rate; appending points is of no use, since the grid of H is taken on the slice through the state now, and every new point changes it.
- `Vector.magnitude` is worked once for each vector (the vector never changes, A1.11); `Dimension.__str__` is worked once for each dimension, and `Dimension.__eq__` answers at once for the same object. BELL_CHSH's step fell from 171 ms to 30 ms (the same measurement axes are measured again and again).
- `Disc.nominal_floats`: the gas drawing's places by the same binary64 operations without the intermediate `Floats` (10,000 discs checked equal to `nominal_place`, 0 different).

A value-keyed cache of vector lengths (the same numbers, the same length) was tried and withdrawn: `compare_runs` showed 57 differences in RIGID_AGAINST_DEFORMABLE, so a `Quantity` carries more than its value and ends, and the same numbers do not always give the same Quantity. A cache of a range result is keyed by the object and by nothing weaker.

### The steps

STEEL_CRADLE, ISING_CRITICAL_SLOWING_DOWN and BELL_CHSH, one step each, from `frame_profile` profiles:

- STEEL_CRADLE (about 20 ms a step unloaded): the range arithmetic, `Quantity.__mul__` with `__init__`, `_set`, `_make_from_ends`, `_two_product` and `_exponents`, about 45 % of the step; `Dimension.__eq__` 15 % (now short-circuited for the same object). No computation repeats within the step with the same inputs; what is left is the proven arithmetic, the next sprint's (a faster path needs the proof of bit equality).
- ISING_CRITICAL_SLOWING_DOWN (about 214 ms a step): 96 % in `ising.wolff_step` (own time; 904,000 `list.append`, 808,000 `random.random`, 453,000 `list.pop` for 1,010 cluster steps). Plain floats and integers; no `Quantity`; the cost is the algorithm in Python, which only numpy (Phase R) shortens.
- BELL_CHSH (171 ms before, 30 ms after): `spin.local._sign_along` through `Vector.magnitude` (now once for each axis vector), then `two_spin.joint_probabilities` and `pauli.along` (Quantity arithmetic).

### The frame times, all 558 presets

`frame_profile`, 20 frames each, speed 1, 8 at a time, time limit 400 s. These numbers were taken while the machine carried a load average of 120 to 160 on 10 cores (other agents' jobs), so every time is several times its unloaded value; before-and-after pairs below were taken at load averages of 20 to 50 (before) and 120 or more (after), which favours the before. Read them as upper bounds.

presets with frames 549 median 16.3 p90 105.2 within 16.7 278. Presets without frames (timed out at the limit or failed to start under that load): 20 (BALLS_PULL_AS_THEY_FALL, CAVITY_OF_NEGATIVE_VISCOSITY, CHANNEL_POISEUILLE, CHANNEL_POISEUILLE_COARSE, CHANNEL_POISEUILLE_FINE, CHANNEL_POISEUILLE_STEP_PAST_BOUND, DAMPED_THREE_WAYS, DYE_IN_A_STREAM_COURANT_TWO, ISING_FINITE_SIZE_DRIFT, ISING_IN_SPACE, MILLENNIUM_BRIDGE_AS_MEASURED, MILLENNIUM_BRIDGE_CROWD, NEWTONS_CANNON, RESONANCE, ROLLING_RACE, TACOMA_TWIST, TAYLOR_GREEN_COURANT_TWO, THE_EARTH_RECOILS, THREE_RESTITUTIONS, UNIFORM_FIELD_FROM_NEWTON).

The twenty slowest, by median frame:

| preset | step (ms) | refresh (ms) | frame (ms) |
|---|---|---|---|
| CHANNEL_POISEUILLE_FINE | 1972 | 8 | 2000 |
| ISING_FOUR_AXES | 1731 | 3 | 1741 |
| SCHIEHALLION | 1493 | 32 | 1565 |
| CROWDED_WALLS | 1435 | 3 | 1439 |
| PISTON_SLOW_AND_SLAMMED | 1310 | 9 | 1313 |
| CHAIN_BECOMES_STRING | 500 | 783 | 1294 |
| CYLINDER_BLOCKAGE_EIGHTH | 1200 | 13 | 1233 |
| STACK_OF_TEN | 630 | 292 | 918 |
| NEWTON_AGAINST_LAPLACE | 811 | 10 | 837 |
| COUNTS_IN_SPACE | 801 | 4 | 810 |
| TUNNELLING_THROUGH_A_BARRIER | 727 | 3 | 745 |
| WAVE_PACKET_SPREADS | 695 | 3 | 698 |
| SOUND_IN_A_NARROW_TUBE | 569 | 5 | 585 |
| PUSH_A_LONG_ROD | 209 | 307 | 533 |
| COUNTS_IN_HALF_A_BOX | 512 | 4 | 517 |
| ISING_CRITICAL_SLOWING_DOWN | 371 | 3 | 374 |
| FOUR_AXES_ORBITS | 302 | 36 | 356 |
| ISING_EVERY_STATE_COUNTED | 10 | 333 | 350 |
| COLOURLESS_RAINBOW | 6 | 321 | 348 |
| GALILEOS_FOLIO_116V | 197 | 144 | 338 |

### Before and after (median frame, ms, under the loads above)

| preset | before: step / refresh / frame | after |
|---|---|---|
| THE_BREAK | 156 / 718 / 875 | 22 / 63 / 103 |
| MAGNETIC_BOTTLE | 320 / 389 / 709 | 49 / 15 / 88 |
| HOT_ELECTRON_GAS | 455 / 340 / 796 | 106 / 49 / 219 |
| DOUBLE_PENDULUM_TWINS | 23 / 492 / 515 | 3 / 1 / 4 |
| ADAMS_PLANET | 0 / 730 / 730 | 0 / 20 / 20 |
| CHAIN_BECOMES_STRING | 3869 / 7040 / 10910 | 500 / 783 / 1294 |

Measured alone on one process (refresh after one step, load average about 20 for both): THE_BREAK 84 to 64 ms, MAGNETIC_BOTTLE 35 to 12 ms, HOT_ELECTRON_GAS 50 to 34 ms, CHAIN_BECOMES_STRING 686 to about 420 ms.

### What is left

- CHAIN_BECOMES_STRING: the snapshot reads 1,000 bodies' vectors, each figure with its proven length (`Vector.magnitude`, `_square`: 60 % of the refresh); `readings.system` calls `_system_energies` four times a snapshot, each summing `energies.kinetic` over every body. Next: one kinetic energy for each body for a state; the steps (500 ms) are the springs' range arithmetic.
- THE_BREAK, MAGNETIC_BOTTLE: the figure of each vector with its length, and `magnetic.field_at` (elliptic integrals by the arithmetic-geometric mean, `_agm`) at the charges' places: proven range arithmetic.
- HOT_ELECTRON_GAS: the gas's own event prediction (`_take`, `_cross`) in the step, and the drawing's 10,000 places.
- STEEL_CRADLE, ISING_CRITICAL_SLOWING_DOWN, BELL_CHSH, CROWDED_WALLS, SCHIEHALLION, CHANNEL_POISEUILLE_FINE: the steps, as above.

## 10. Stop 1, step 9: the Tier 0 and 1 sandbox, measured again

Measured 2026-11-30 and 12-01 with `tools/frame_profile.py` on the 69 presets of Tiers 0 and 1, through `tools/queue_run.py`, four presets at a time, each in its own process with a 240 s limit (CRUISING_ON_A_LATTICE timed out at 90 s on the first pass, and was run again with the longer limit). The base is `origin/stop01/build-bends` (517df0ec), run from its archive; the branch is `stop01/sandbox`, which carries main at 47e818fd (sections 1 to 9 of this page) and one drawing fix. The two passes were taken at the machine's load, which the table gives: the base pass at 58 to 67 (the one-minute average at its start and end), the branch pass at 34 to 60. Both loads are far above the quiet machine's 8 that the coordinator recorded later, so the figures below carry the contention of section 1: a frame time to better than a factor of two is not claimed, and the difference between the two medians is inside that noise.

### What changed

1. The base is the sandbox as the branch was given it. Its speed sprints 1 to 4 of main (sections 1 to 9) are not in it, so the base's frames predate section 9. The branch merges main at 47e818fd (commit c1af188c, clean, no conflicts), so the branch's "after" includes sprints 1 to 4. The merge is the only change to stepping, refresh and readings in this step.
2. The component labels and the selected body's values line print each value with its range (`formatting.value_with_range`, commit b29b6187): `v_y = 20 ± 1e-12` where the reading has a range, as the hover and the readings panel give it. This is drawing text; no reading, range or frame count changed. The arrow legend's scale numbers (`20 m/s: velocity`, `pale 0.1 to deep 2 m/s`) still print without a range, because they are the drawing's scale, carried as plain floats and not as readings; this needs a design decision (section "What is left").

### The frame times, Tiers 0 and 1

| pass | load (start to end) | tier | presets | median of medians (ms) | median of p90 (ms) | slowest median (ms) | within 16.7 ms |
|---|---|---|---|---|---|---|---|
| base, build-bends | 58 to 67 | 0 | 29 | 2.9 | 10.3 | 18.2 | 26 of 29 |
| base, build-bends | 58 to 67 | 1 | 40 | 7.3 | 21.6 | 69.1 | 33 of 40 |
| branch, main merged | 34 to 60 | 0 | 29 | 3.2 | 8.5 | 19.5 | 27 of 29 |
| branch, main merged | 34 to 60 | 1 | 40 | 8.3 | 25.4 | 87.4 | 32 of 40 |

Each row is the per-preset median and p90 of 30 frames (`logs/frames_before.tsv`, `logs/frames_after.tsv`), then the median and the 90th percentile of those presets. The before and after passes differ by less than the load can explain, and the branch pass ran at the lower load, so no improvement of the merge is claimed. The passes of section 1 and of the first attempt at this step ran at loads of 100 to 200 and are not comparable with these.

### Presets still over the 16.7 ms budget, and why

By median frame time, ten presets are over budget in the base pass and ten in the branch pass. Six are over in both: ONE_MEETING_ON_THREE_WORLDS, SPEED_PROPORTIONAL_TO_DISTANCE, CATCH_ON_A_TRAIN, COMPLEMENTARY_ANGLES, STONE_FROM_THE_MAST and GALILEOS_FOLIO_116V_FLIGHTS (87 ms in the branch, 69 ms in the base, the worst). Four are over only in the base (BALL_DROP, GALILEOS_CHORDS, MONKEY_AND_HUNTER, ROLLED_OFF_A_TABLE) and four only in the branch (BALL_FROM_A_MOVING_CART, FIRED_BACKWARDS_FROM_A_TRAIN, HUYGENS_CENTRIFUGA, ONE_BALL_TWO_TRAINS), each by 1 to 6 ms, which is the load's range. The causes come from cProfile of the same presets in the base (`logs/prof_before/`, 10 frames each, taken at the load of section 1 rather than the queue's); the frame split is from `logs/frames_before.tsv`.

- The stepping is at its budget, and the first step of a frame always runs. `viz/clock.py` `_advance` takes steps until FRAME_BUDGET (10 ms) and always takes the first. Presets whose single step costs 10 to 15 ms (BALL_DROP, ONE_MEETING_ON_THREE_WORLDS, SPEED_PROPORTIONAL_TO_DISTANCE, ZENO_ON_A_LATTICE) therefore step 10 to 15 ms before their refresh. A cheaper step is hot spot 2 of section 6 (the Quantity fast path, bit-for-bit gated), an engine change left for its own sprint.
- Prescribed curved paths read every refresh. HUYGENS_CENTRIFUGA spends 14 ms of its 17 ms refresh in `readings.snapshot` -> `prescribed.rows` -> `path_state`, `curvilinear.intrinsic`, `polar_split`; each is a `mathematics/angles.py` sin series evaluated with `Quantity.__mul__` (400 series calls in 10 frames). Fix: a per-state reading of the rows as `state_cached` already does for the snapshot; not made here, because it changes what is read when and needs its own gate.
- Gravitation's whole-state reading, and a harness artefact. GALILEOS_FOLIO_116V_FLIGHTS: `readings._whole_snapshot` takes about 0.48 s in the harness (`potential_at` 2,230 calls, `metric.length` 3,980 in 10 frames), and a single step is 54 ms. The harness reads the whole snapshot in every frame because its frames are 0.5 s apart in wall time, so every frame is a slow-panel frame; play at 60 frames a second reads the slow panels at 5 Hz, once in twelve frames. The harness is therefore pessimistic for every preset whose snapshot is slow. It is recorded and left: a harness that advances its clock by the nominal 16 ms would measure play as it is.
- Vector lengths. CATCH_ON_A_TRAIN: `Vector.magnitude` and `figure` are 0.42 s of 1.12 s over 10 frames in its profile. Sprint 4 of main worked the lengths once per vector (dd0035d5); the branch carries that fix, and the branch pass still shows the preset over budget at the higher load of its pass.

### What is left

- The step's Quantity arithmetic (hot spot 2 of section 6), the prescribed paths' per-state rows, and the gravitation readings: the three causes above, none a sandbox change.
- The harness's slow-panel timing (above): the reading of the play frames should advance the harness's clock.
- The arrow legend's scale numbers carry no range. Decided by the coordinator (item 94): a drawing scale is a definition of the drawing, exact by choice, and no reading, so it carries no range; the legend labels it "drawing scale" so it is never read as a measured figure.
- CRUISING_ON_A_LATTICE timed out at 90 s on the first pass and ran in 240 s in both passes (6.9 ms median in the branch pass): its load time under the machine's load is not measured here.

### The gates of this step

- `tools/compare_runs.py --against` the base snapshot (517df0ec, through `tools/base_snapshot.py`): 567 presets, 0 differences.
- `tests/test_architecture.py` and `tests/test_style.py`: pass; `tools/style.py scan`: 0 hits.
- The viz and sandbox tests, `-m "not slow"` (`tests/test_viz_*.py` and `test_four_axes_projection.py`): 218 passed, 4 failed. Three of the four and the plane test fail identically on the base (`test_viz_momentum_and_gravitation`: a time reading's range, `test_viz_sandbox`: a broken error bound and the later tiers' overlay, `test_viz_plane`: `set_axes(1)` accepts a body in two axes). They are older than this step and are listed for the owner. `test_play_runs_the_clock_on_its_timer_to_the_stop` failed in the full run and passed on two reruns alone: its 2000-pass loop depends on the play timer's wall time, so it is a flake under load; it passes alone.
