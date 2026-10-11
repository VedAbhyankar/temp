# Tier 0 in the sandbox: bodies on one line, on one clock

Tier 0 adds the first thing the engine can do: move bodies along one straight line, each with a position, a velocity and an acceleration it is given, all on one clock, every number carrying its unit and a range that provably holds the truth. It is the first tier, so no earlier tier failed a scene before it. Its opening scene is the spec's first: a ball let go from rest 20 m above the ground. Where is it at each moment, when does it land, how fast is it going then, and how sure is each of those numbers? This walkthrough answers each question in the sandbox, preset by preset, and at every moment that matters sets the number worked by hand from the formula beside the number the sandbox prints.

## Terms

*The sandbox* is the window `python3 -m viz` opens; *the lessons window* is `python3 -m viz.lessons`. *A preset* is a ready-made scene, and *its explainer* is the page that explains it, shown in the sandbox's Explainer panel. *The simulation* is the scene stepped forward, step by step, by an integrator; at Tier 0 the integrator is forward Euler. *A step* is one advance of the clock and *dt* its length. *The calculator* is the closed-form answer the scene works out beside the simulation for each body, from x = x₀ + v₀t + ½at² and v = v₀ + at; after every step each body's simulated state is checked against it. *A range* is the interval a number carries, value ± radius, holding every value its inputs allow, rounding included; two ranges *agree* when they overlap. *The declared error* is what an integrator leaves out of a step, added to the ranges so that they still hold the true motion. *A watch* is a question the scene asks as it runs: when does a body reach a place or a velocity, when do two bodies meet. *An event* is a watch's answer, noticed in a step, and *its window* is the stretch of time it surely lies in; an event is *validated* when its window holds the calculator's moment for it. Every Tier 0 body is *a body without a mass*: its acceleration is given directly.

## Reading the numbers

Text in `code` is copied from the sandbox, exactly as it prints it; every such figure below was read from a run of the preset at the moment named. Numbers outside code are worked by hand. The sandbox writes a value and its range's radius separately, `15.1049 ± 0.0049 m`: the Readings table gives the value to 9 significant digits and the radius to 2, the Inspector's fields give 10 digits, the Events table gives the moment noticed and the window to 7 digits and the calculator's moment to 9. A decimal that binary arithmetic cannot hold exactly carries the gap as its range from the start: 9.8 has no exact binary64 value, so the sandbox writes the given acceleration as `-9.8 ± 8.9e-16 m/s^2`, and the step 0.001 s as `0.001 ± 1.1e-19 s`. Twenty is exact, and is written `20 m`.

## The path

1. A body on a line and its clock: [Ball dropped from 20 m](preset:BALL_DROP)
2. Position, velocity and acceleration on the graphs: [Car accelerating from rest](preset:CAR_FROM_REST)
3. Euler's error, step by step, and the Error tab: [Euler's error, step by step](preset:EULER_ERROR_GROWS)
4. The step size and the landing, and Compare: [Halving the time step](preset:HALVING_THE_STEP)
5. Several bodies on one clock, and the strobe: [Heights as the squares of the times](preset:TIMES_SQUARED)
6. A stop at a time: [Distances as the odd numbers](preset:ODD_NUMBERS)
7. A watch on the velocity: [Ball thrown straight up](preset:THROWN_UP)
8. Both roots of the quadratic: [Ball thrown up from a ledge](preset:LEDGE_THROW)
9. Slowing down, and a scheduled change: [Car braking to a stop](preset:BRAKING_CAR)
10. No acceleration, no truncation: [Cruising at constant velocity](preset:CRUISING)
11. Meetings: [Police car and speeder](preset:CHASE), [Two trains closing head-on](preset:HEAD_ON), [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN)
12. Accelerations that change on schedule: [Rocket: burn, then coast](preset:ROCKET), [Accelerate, cruise, brake](preset:TRIP)
13. A scene built by hand, edits mid-run, and the run written out
14. Thought experiments on a line: [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE), [A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK), [One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS)
15. The limit: a thrown ball

## 1. A body on a line and its clock: [Ball dropped from 20 m](preset:BALL_DROP)

### Load it

Start the sandbox with `python3 -m viz`. The Presets panel, on the right, lists every preset by tier: highlight Tier 0: Ball dropped from 20 m and its one-line description appears beneath the list while its explainer fills the Explainer panel. Press Load (replaces the current scene), or double-click the name, or start the sandbox on it directly with `python3 -m viz --preset BALL_DROP`. The status bar says `Loaded Ball dropped from 20 m.` and the window's title becomes `Physics engine sandbox: Tier 0, scalar kinematics: Ball dropped from 20 m`.

### What is on screen

The track is the line the ball moves along, drawn upright for this preset (View > Track upright), titled `x (m), up is +x`. The ball is a disc at 20 m with its label beside it, `Ball  x = 20 m  v = 0 m/s`; a dotted ring around it is the calculator's position for it, and a dashed level line at 0 m carries the watch's label, `Ball reaches x = 0 m`. The time bar along the top holds Reset, Step, Play, Run to stop, the playing speed (`1×`), the step (`0.001` s), the stop (`when Ball reaches x = 0 m`) and the clock, `t = 0 s`. The Readings panel, below the graphs, heads its table `t = 0 s    step = 0.001 ± 1.1e-19 s    stop: when Ball reaches x = 0 m`, and gives one row per body:

| Body | x | v | a | calculator x | calculator v | agrees |
|---|---|---|---|---|---|---|
| Ball | `20 m` | `0 m/s` | `-9.8 ± 8.9e-16 m/s^2` | `20 m` | `0 m/s` | `yes` |

### One step

Press Step (or the Right arrow key). Forward Euler moves the position at the velocity the step began with, then moves the velocity:

x ← x + v·dt = 20 + 0 × 0.001 = 20 m,  v ← v + a·dt = 0 − 9.8 × 0.001 = −0.0098 m/s.

The true motion over that millisecond is x = 20 − ½ × 9.8 × 0.001² = 19.9999951 m. Euler moved the ball at the speed it had at the start of the step, zero, so it missed the true fall by exactly ½·|a|·dt² = 4.9 × 10⁻⁶ m, and it adds that much to the position's range: the declared error (A0.16). The Readings now show x `20 ± 4.9e-6 m` and v `-0.0098 ± 2.5e-18 m/s`, beside the calculator's `19.9999951 ± 4.2e-16 m` and `-0.0098 ± 2.5e-18 m/s`, and `agrees` still reads `yes`: the simulated range reaches down to 19.9999951 m, the calculator's value, and no further. That check runs after every step (A0.29); a step whose ranges stopped overlapping the calculator's would stop the run with `Validation failed:` in the status bar.

### Play to t = 1

Press Play (or Space). At `1×` the clock runs at the speed of real time; the speed list offers `0.1×`, `0.25×`, `0.5×`, `1×`, `2×`, `5×`, `10×`, `100×` and `as fast as it can`. Pause near 1 s, or press Step until the clock reads `t = 1 s`. The Explainer marks its paragraph t = 1. with a pale band as the clock passes 1 s.

At t = 1 s, by hand, the calculator's ball is at 20 − ½ × 9.8 × 1² = 15.1 m, falling at 9.8 m/s. Forward Euler's position after n steps under a constant acceleration is x₀ − ½·g·t·(t − dt) (`docs/tier_notes/tier0.md`, *Forward Euler and its declared error*), here 20 − 4.9 × 1 × 0.999 = 15.1049 m: above the true ball by ½·g·t·dt = 0.0049 m. Each step declared its ½·g·dt², and a thousand of them sum to the same 0.0049 m. The sandbox shows x `15.1049 ± 0.0049 m` beside the calculator's `15.1 ± 1.7e-15 m`, and v `-9.8 ± 2e-13 m/s`: Euler's velocity is exact, its range rounding alone. The label on the track reads `Ball  x = 15.105 m  v = -9.8 m/s`. The range's lower end, 15.1049 − 0.0049 = 15.1 m, is the calculator's value: the declared error is the error itself, no more.

At t = 2 s, by hand, 20 − 19.6 = 0.4 m, and Euler's lag has doubled with the time, ½ × 9.8 × 2 × 0.001 = 0.0098 m. The sandbox: `0.4098 ± 0.0098 m` against `0.4 ± 6.8e-15 m`, falling at `-19.6 ± 9.2e-13 m/s`.

### Run to the stop

Press Run to stop (Ctrl+R). The scene steps until its stop is reached and the status bar says `Stopped when Ball reaches x = 0 m; the clock reads 2.021 ± 3.5e-16 s.`

At t = 2.021 s, by hand, the true ball reaches the ground when 20 − 4.9t² = 0: t = √(40/9.8) = 2.0203051 s, falling at √(2 × 9.8 × 20) = 19.79899 m/s. Euler's ball lags, so it gets there later: its height h − ½·g·t·(t − dt) is zero at t* = (dt + √(dt² + 8h/g))/2 = (0.001 + √(0.000001 + 16.3265306))/2 = 2.0208051 s, and the scene notices a crossing only at the end of the step whose nominal values cross it (A0.27), so at 2.021 s. There Euler's height is 20 − 4.9 × 2.021 × 2.020 = −0.003858 m, with a declared radius of ½ × 9.8 × 2.021 × 0.001 = 0.0099029 m. The Readings show x `-0.003858 ± 0.0099 m` and v `-19.8058 ± 9.5e-13 m/s`; the calculator, at the same moment, `-0.0137609 ± 1e-14 m`.

The Events panel holds one row:

| Event | # | noticed at | proven window | calculator | verdict |
|---|---|---|---|---|---|
| `Ball reaches x = 0 m` | `1` | `2.021 ± 3.5e-16 s` | `2.02 to 2.022 s` | `2.02030509 ± 9.2e-16 s` | `validated` |

The window is proven, step by step. At 2.020 s Euler's height was 20 − 4.9 × 2.020 × 2.019 = 0.016098 m, ± 0.009898 m: its whole range, 0.0062 to 0.0260 m, above the ground. At 2.021 s the range straddles zero. At 2.022 s the height is 20 − 4.9 × 2.022 × 2.021 = −0.023664 m, ± 0.009908 m: all of it below. The ground was passed between 2.020 s and 2.022 s, by continuity (A0.21, A0.28); the scene ran a copy of itself one step ahead to find the second boundary, and stood still itself. The calculator's 2.0203051 s lies inside, so the landing is validated (A0.30). Select the row and the line beneath the table gives the body's ranges over the window: `Ball: x over the window -0.033572825 to 0.025837225 m, calculator 3.55271368e-15 ± 2.2e-14 m; v over the window -19.8156 to -19.796 m/s, calculator -19.7989899 ± 1.2e-14 m/s`. The velocity window holds the calculator's −19.79899 m/s, and the spec's −19.8 m/s besides.

### What it shows

Galileo's naturally accelerated motion, the velocity gaining 9.8 m/s each second and the height falling as the square of the time, stepped by an integrator that lags a body speeding up by ½·|a|·t·dt and carries that lag in every range. The landing is noticed late, by between half a step and a step and a half, and the window around it is a proof of where the true landing lies.

## 2. Position, velocity and acceleration on the graphs: [Car accelerating from rest](preset:CAR_FROM_REST)

### Load it

Presets > Tier 0: Car accelerating from rest, or `python3 -m viz --preset CAR_FROM_REST`. The track is drawn across for this preset, titled `x (m) →`; View > Track upright turns it back. The car is at 0 m, at rest, with a = `2 m/s^2`, an exact decimal, so its range is zero. The stop reads `at t = 10 s`: no watch this time.

### The graphs

Below the track, the tab Motion: x, v, a plots three graphs on one time axis: `x (m)`, `v (m/s)` and `a (m/s²)`. Each body's run is a solid line in its colour inside a faint band, its range; the calculator's curve is dashed, and the legend along the top names the body and `calculator`. With View > Slopes on the graphs (on by default), the selected body gets a tangent at the present moment: on x(t) it is labelled `slope = v`, on v(t) `slope = a`, the derivative read off the graph. Moving the pointer over the graphs writes the record at the nearest step beneath them.

#### One step

By hand, x = 0 + 0 × 0.001 = 0 m and v = 0.002 m/s; the true car is at ½ × 2 × 0.001² = 10⁻⁶ m. The sandbox: x `0 ± 1e-6 m`, calculator `1e-6 ± 3e-22 m`, v `0.002 ± 2.2e-19 m/s`.

At t = 1 s, by hand, ½ × 2 × 1² = 1 m at 2 m/s; Euler's lag is ½ × 2 × 1 × 0.001 = 0.001 m. The sandbox: x `0.999 ± 0.001 m`, v `2 ± 2.4e-15 m/s`, calculator `1 ± 2.6e-16 m`. The track label reads `Car  x = 0.999 m  v = 2 m/s`.

At t = 5 s, by hand, 25 m at 10 m/s, lag 0.005 m. The sandbox: `24.995 ± 0.005 m` and `10 ± 1.3e-12 m/s`. The tangent on x(t) has the slope of the v(t) line's value at 5 s, 10 m/s, and the tangent on v(t) the slope 2 m/s², the a(t) line's height.

At t = 10 s, press Run to stop: `Stopped at t = 10 s; the clock reads 10 ± 1.3e-15 s.` By hand, ½ × 2 × 10² = 100 m at 20 m/s, and Euler's lag ½ × 2 × 10 × 0.001 = 0.01 m. The sandbox: x `99.99 ± 0.01 m`, v `20 ± 5.6e-12 m/s`, calculator `100 ± 2.6e-14 m`. The calculator's 100 m lies exactly at the upper edge of the range. Hover over the graphs at 5 s: `Car at t = 5 s: x = 24.995 m, v = 10 m/s, a = 2 m/s²`.

### What it shows

The three graphs are one motion read three ways: a(t) level at 2 m/s², v(t) a straight line whose slope is a, x(t) a parabola whose slope is v. The area under v(t), a triangle ½ × 10 s × 20 m/s, is the 100 m travelled. Under a constant acceleration Euler's velocity is exact and its position short by ½·a·t·dt, which the range declares to the last digit.

## 3. Euler's error, step by step: [Euler's error, step by step](preset:EULER_ERROR_GROWS)

### Load it

Presets > Tier 0: Euler's error, step by step, or `python3 -m viz --preset EULER_ERROR_GROWS`. The car of the last section, stepped every 0.1 s, a step chosen large so that the error shows. A watch asks when it reaches 25 m (`Car reaches x = 25 m`), and the stop is `at t = 10 s`.

### The Error tab

Choose the tab Error: simulated less calculated under the track. It draws the selected body's simulated position less the calculator's at every step, as a line inside the band of the range the step declared, with the calculator as a dashed line at zero; below it, the same for the velocity. The top plot is titled `Car: x simulated less calculated (m), with the range the step declared`, and a line beneath the title gives the value now.

At t = 0.1 s, one step, by hand, Euler leaves the car at 0 m; the true car is at ½ × 2 × 0.1² = 0.01 m. The sandbox: x `0 ± 0.01 m`, calculator `0.01 ± 2.2e-18 m`; the Error tab, `now -0.01 ± 0.01 m; the dashed line at 0 is the calculator`.

At t = 1 s, by hand, the error is −½ × 2 × 1 × 0.1 = −0.1 m. The sandbox: x `0.9 ± 0.1 m` against `1 ± 2.5e-16 m`, and the Error tab `now -0.1 ± 0.1 m`. The velocity's error reads `now -2.22045e-16 ± 8.3e-16 m/s`: rounding alone.

At t = 5 s, by hand, Euler's position after n steps is ½·a·t·(t − dt) = 5 × 4.9 = 24.5 m, half a metre short of 25 m. The sandbox: `24.5 ± 0.5 m`, error `now -0.5 ± 0.5 m`. The watch has not answered: 24.5 m is below 25 m.

At t = 5.1 s, by hand, 5.1 × 5.0 = 25.5 m: the 25 m is crossed in the step ending here, a step late. The Events panel: `Car reaches x = 25 m`, noticed `5.1 ± 6e-16 s`, window `4.9 to 5.2 s`, calculator `5 s`, `validated`. The window's ends follow the ranges. At 5.0 s the range, 24.0 to 25.0 m, still touches 25 m, so the last boundary surely below is 4.9 s (23.52 ± 0.49 m); at 5.1 s the range, 24.99 to 26.01 m, still touches it, so the first boundary surely above is 5.2 s (26.52 ± 0.52 m).

At t = 10 s, by hand, the error is −½ × 2 × 10 × 0.1 = −1 m. The sandbox stops at `99 ± 1 m` against the calculator's `100 ± 2.5e-14 m`, at `20 ± 5.1e-14 m/s`. The Error tab's line has fallen straight from 0 to `now -1 ± 1 m`, and the upper edge of its band has ridden the zero line the whole way: at every step the declared error is the error.

### Compare

The Compare panel, tabbed with the Explainer on the right, runs the scene again from its start at other step sizes, each to its stop, and leaves the scene shown untouched. For this preset its field already holds `0.1, 0.05, 0.01, 0.001`. Press Run comparison. The first table gives each run's stop and events:

| step | stopped at | event | noticed at | proven window | calculator | verdict |
|---|---|---|---|---|---|---|
| `0.1 ± 6.9e-18 s` | `10 ± 1.2e-15 s` | `Car reaches x = 25 m` | `5.1 ± 6e-16 s` | `4.9 to 5.2 s` | `5 s` | `validated` |
| `0.05 ± 3.5e-18 s` | `10 ± 1.2e-15 s` | `Car reaches x = 25 m` | `5.05 ± 7.8e-16 s` | `4.95 to 5.1 s` | `5 s` | `validated` |
| `0.01 ± 8.7e-19 s` | `10 ± 1.1e-15 s` | `Car reaches x = 25 m` | `5.01 ± 7.5e-16 s` | `4.99 to 5.02 s` | `5 s` | `validated` |
| `0.001 ± 1.1e-19 s` | `10 ± 1.3e-15 s` | `Car reaches x = 25 m` | `5.001 ± 7.7e-16 s` | `4.999 to 5.002 s` | `5 s` | `validated` |

The second table gives each body's position error at the end of each run beside the error its steps declared, and its ratio to the smallest step's: `-1 m`, `± 1 m`, `100×`; `-0.5 m`, `± 0.5 m`, `50×`; `-0.1 m`, `± 0.1 m`, `10×`; `-0.01 m`, `± 0.01 m`, `1×`. By hand, ½·a·t·dt at t = 10 s is 1, 0.5, 0.1 and 0.01 m. A tenth of the step, a tenth of the error: forward Euler is a first-order method (MIT 18.03, Lecture 2).

### The step size

Press Reset (or R), type `0.001` into the time bar's step field and press Return, then Run to stop. The car ends at `99.99 ± 0.01 m`, as the car of section 2 did, and the 25 m is noticed at `5.001 ± 7.7e-16 s` in the window `4.999 to 5.002 s`. A step size typed mid-run takes effect from the next step.

## 4. The step size and the landing: [Halving the time step](preset:HALVING_THE_STEP)

### Load it

Presets > Tier 0: Halving the time step, or `python3 -m viz --preset HALVING_THE_STEP`: the ball of section 1, stepped every 0.1 s. This is the spec's third Tier 0 scenario.

At t = 1 s, by hand, Euler's lag is ½ × 9.8 × 1 × 0.1 = 0.49 m, a hundred times the 1 ms run's. The sandbox: `15.59 ± 0.49 m` against `15.1 ± 1.7e-15 m`.

At t = 2 s, by hand, 20 − 4.9 × 2 × 1.9 = 1.38 m, the lag 0.98 m. The sandbox: `1.38 ± 0.98 m` against `0.4 ± 6.7e-15 m`: still well above the ground, where the true ball is 0.4 m from it.

At t = 2.1 s, by hand, t* = (0.1 + √(0.01 + 16.3265306))/2 = 2.0709 s, so the landing is noticed at the end of the step to 2.1 s, at 20 − 4.9 × 2.1 × 2.0 = −0.58 m. The sandbox stops with `Stopped when Ball reaches x = 0 m; the clock reads 2.1 ± 1.7e-16 s.`, x `-0.58 ± 1 m` (the radius, ½ × 9.8 × 2.1 × 0.1 = 1.029 m, written to two digits) and v `-20.58 ± 1.1e-14 m/s`. The Events row: noticed `2.1 ± 1.7e-16 s`, window `2 to 2.2 s`, calculator `2.02030509 ± 9.2e-16 s`, `validated`.

### Compare, and the runs on the graph

The Compare field holds `0.1, 0.05`. Press Run comparison: the 0.1 s run lands at `2.1 ± 1.7e-16 s` in `2 to 2.2 s`, the 0.05 s run at `2.05 ± 2.9e-16 s` in `2 to 2.1 s`, both validated. By hand, at 0.05 s, t* = (0.05 + √(0.0025 + 16.3265306))/2 = 2.0455 s, so the landing is noticed at 2.05 s. With Draw the runs on the position graph ticked (the default), each run is drawn over the x(t) graph, dashed, and labelled at its end `dt = 0.1 ± 6.9e-18 s` and `dt = 0.05 ± 3.5e-18 s`. The error table gives `1.029 m` and `0.50225 m`, each equal to its declared error: ½ × 9.8 × 2.1 × 0.1 and ½ × 9.8 × 2.05 × 0.05.

Now type `0.1, 0.05, 0.025, 0.0125` and run the comparison again. The landings are noticed at 2.1, 2.05, `2.05 ± 2.9e-16 s` and `2.0375 ± 1.7e-16 s`, and the windows narrow to `2 to 2.05 s` and `2.0125 to 2.0375 s`: two steps wide. By hand at 0.0125 s, t* = 2.02657 s, and the next boundary of 0.0125 s at or after it is 2.0375 s. Every window holds 2.0203051 s.

Last, set the scene's own step to `0.5`, press Reset and Run to stop: `Stopped when Ball reaches x = 0 m; the clock reads 2.5 s.`, the window `2 to 3 s`, still `validated`. Coarse as the run is, the range around it is honest.

## 5. Several bodies on one clock, and the strobe: [Heights as the squares of the times](preset:TIMES_SQUARED)

### Load it

Presets > Tier 0: Heights as the squares of the times, or `python3 -m viz --preset TIMES_SQUARED`. Three balls hang at 4.9, 19.6 and 44.1 m, heights as 1 : 4 : 9, each with its own watch for x = 0. On an upright track with more than one body, each body has a lane of its own beside the line, so bodies at one height stay visible; the lanes are drawing only, with no second axis, and each disc carries its name above it. The Watches panel lists the three watches and marks the one the scene stops at, `Ball from 44.1 m reaches x = 0 m   (the scene stops here)`.

### The strobe

This preset sets a strobe of 0.5 s: faint dots mark where each body was at every half second of the run, taken from its record. View > Strobe interval... asks `Mark each body every (s), 0 for none:`.

At t = 0.5 s, by hand, each ball has fallen ½ × 9.8 × 0.25 = 1.225 m, and Euler 4.9 × 0.5 × 0.499 = 1.22255 m. The sandbox shows `3.67745 ± 0.0025 m`, `18.37745 ± 0.0025 m` and `42.87745 ± 0.0025 m`, each 1.22255 m below its start: every ball falls alike, wherever it starts.

At t = 1.001 s, by hand, the lowest ball lands at √(2 × 4.9/9.8) = 1 s; at 1 s Euler has it at 0.0049 ± 0.0049 m, still above, so the landing is noticed one step on. The Events row: `Ball from 4.9 m reaches x = 0 m`, noticed `1.001 ± 2e-16 s`, window `0.999 to 1.002 s`, calculator `1 ± 4.3e-16 s`, `validated`, its velocity over the window `-9.8196 to -9.7902 m/s`.

At t = 2.001 and t = 3.001 s, the middle ball lands at `2.001 ± 3.7e-16 s` (window `1.999 to 2.002 s`, calculator `2 ± 8.6e-16 s`) and the top ball at `3.001 ± 5e-16 s` (window `2.999 to 3.002 s`, calculator `3 ± 1.1e-15 s`), both validated, and the scene stops. By hand, √(2 × 19.6/9.8) = 2 s and √(2 × 44.1/9.8) = 3 s: heights as the squares 1 : 4 : 9, times as 1 : 2 : 3.

The strobe dots of the top ball sit at `44.1`, `42.8774`, `39.2049`, `33.0823`, `24.5098`, `13.4873` and `0.0147` m: the gaps between them grow by the same amount every half second, 2.45 m.

### Choosing the stop

The time bar's stop list offers `none`, `at a time`, and one entry per watch. Choose `when Ball from 4.9 m reaches x = 0 m` and run to the stop from a reset: the scene stops at `t = 1.001 ± 2e-16 s`, with the other balls at `14.6951 ± 0.0049 m` and `39.1951 ± 0.0049 m`. The Watches panel's Stop at this does the same for the watch selected in its list. With `none` chosen, Run to stop answers `Choose a stop first: a time, or a watch to wait for.`

## 6. A stop at a time: [Distances as the odd numbers](preset:ODD_NUMBERS)

### Load it

Presets > Tier 0: Distances as the odd numbers, or `python3 -m viz --preset ODD_NUMBERS`. A ball at 80 m, a strobe every second, and the stop `at a time`, at 4 s: the Readings' heading ends `stop: at t = 4 s`.

| t | the calculator, by hand | Euler, by hand | the sandbox shows | fallen in that second (sandbox) |
|---|---|---|---|---|
| 1 s | 80 − 4.9 = 75.1 m | 80 − 4.9 × 1 × 0.999 = 75.1049 m | `75.1049 ± 0.0049 m` | 4.8951 m |
| 2 s | 80 − 19.6 = 60.4 m | 60.4098 m | `60.4098 ± 0.0098 m` | 14.6951 m |
| 3 s | 80 − 44.1 = 35.9 m | 35.9147 m | `35.9147 ± 0.015 m` | 24.4951 m |
| 4 s | 80 − 78.4 = 1.6 m | 1.6196 m | `1.6196 ± 0.02 m` | 34.2951 m |

The run stops with `Stopped at t = 4 s; the clock reads 4 ± 5.2e-16 s.` The true distances in successive seconds are ½g(2k − 1): 4.9, 14.7, 24.5 and 34.3 m, as 1 : 3 : 5 : 7, Galileo's corollary. Euler covers each second 0.0049 m short, the same shortfall every second, so its ratios are 1 : 3.002 : 5.004 : 7.006. The radii, written to two digits, are ½ × 9.8 × t × 0.001: 0.0049, 0.0098, 0.0147 and 0.0196 m.

Type `2` into the stop's time field and run from a reset: `Stopped at t = 2 s; the clock reads 2 ± 2.6e-16 s.` with the ball at `60.4098 ± 0.0098 m`. Set the strobe to `0.5` and the marks fall at `80`, `78.7774`, `75.1049`, `68.9823`, `60.4098`, `49.3873`, `35.9147`, `19.9922` and `1.6196` m: half-second distances as 1 : 3 : 5 : 7 : 9 : 11 : 13 : 15.

## 7. A watch on the velocity: [Ball thrown straight up](preset:THROWN_UP)

### Load it

Presets > Tier 0: Ball thrown straight up, or `python3 -m viz --preset THROWN_UP`. The ball leaves x = 0 at `14.7 ± 8.9e-16 m/s`. Two watches: `Ball reaches v = 0 m/s`, the top, and `Ball reaches x = 0 m`, the return, where the scene stops. Leaving the hand at t = 0 is no event: an event is a crossing, and the ball starts on the mark (A0.27).

At t = 1 s, by hand, 14.7 − 4.9 = 9.8 m, rising at 4.9 m/s; Euler's height runs above by 0.0049 m. The sandbox: `9.8049 ± 0.0049 m`, `4.9 ± 2.5e-13 m/s`.

At t = 1.5 s, by hand, v = 14.7 − 9.8 × 1.5 = 0 at 1.5 s, at 14.7²/19.6 = 11.025 m. Euler's velocity is exact up to rounding, and the rounding leaves it at `-2.41858616e-13 ± 3.2e-13 m/s` at 1.5 s, nominally past zero, so the top is noticed in the step ending at 1.5 s. The Events row: `Ball reaches v = 0 m/s`, noticed `1.5 ± 1.9e-16 s`, window `1.499 to 1.501 s`, calculator `1.5 ± 3.4e-16 s`, `validated`. Over the window the height lies in `11.024994 to 11.039706 m`. Euler's height is 14.7 × 1.5 − 4.9 × 1.5 × 1.499 = 11.03235 m, shown `11.03235 ± 0.0074 m`: high by ½ × 9.8 × 1.5 × 0.001 = 0.00735 m, so the calculator's 11.025 m sits at the range's lower edge.

At t = 2 s, `9.8098 ± 0.0098 m`, `-4.9 ± 3.9e-13 m/s`: the height it had at 1 s, the same speed the other way.

At t = 3.001 s, by hand, 14.7t − 4.9t² = 0 again at t = 3 s, at −14.7 m/s. The return is noticed at `3.001 ± 5e-16 s` in the window `2.999 to 3.003 s`, calculator `3 ± 8.9e-16 s`, `validated`, the velocity over the window `-14.7294 to -14.6902 m/s`. The scene stops.

## 8. Both roots of the quadratic: [Ball thrown up from a ledge](preset:LEDGE_THROW)

### Load it

Presets > Tier 0: Ball thrown up from a ledge, or `python3 -m viz --preset LEDGE_THROW`. The ball starts on a ledge at `9.8 ± 8.9e-16 m`, thrown up at `4.9 ± 4.4e-16 m/s`, and is stepped every 0.1 ms, the step reading `0.0001 ± 6.8e-21 s`: the whole climb lasts 0.5 s, and a step this fine keeps Euler's lag at the top to a fiftieth of a percent of the 1.225 m it climbs.

By hand, it reaches the ground when 9.8 + 4.9t − 4.9t² = 0, that is t² − t − 2 = 0, with roots 2 s and −1 s. The calculator returns both. The scene watches forward from t = 0, so only the landing at 2 s can be an event. The −1 s root is a moment of the same parabola, when a ball on the same arc left the ground.

At t = 0.5 s, the top: by hand at 4.9/9.8 = 0.5 s, 9.8 + 4.9²/19.6 = 11.025 m. Euler's height runs above it by ½ × 9.8 × 0.5 × 0.0001 = 0.000245 m, and the Readings show `11.025245 ± 0.00025 m`. Noticed at `0.5 ± 5.8e-17 s`, window `0.4999 to 0.5001 s`, calculator `0.5 ± 9.1e-17 s`, `validated`, the height over the window `11.025 to 11.02549 m`: the same top as the ball of section 7, the same arc.

At t = 1 s, `9.80049 ± 0.00049 m` at `-4.9 ± 1.3e-12 m/s`: back at the ledge, as fast as it was thrown, falling.

At t = 2.0001 s, the landing: noticed `2.0001 ± 2.5e-16 s`, window `1.9999 to 2.0002 s`, calculator `2 ± 7.9e-16 s`, `validated`, the velocity over the window `-14.70196 to -14.69902 m/s`, holding 4.9 − 9.8 × 2 = −14.7 m/s.

## 9. Slowing down, and a scheduled change: [Car braking to a stop](preset:BRAKING_CAR)

### Load it

Presets > Tier 0: Car braking to a stop, or `python3 -m viz --preset BRAKING_CAR`. The car moves at `30 m/s` with a = `-6 m/s^2`; a watch for v = 0 stops the scene.

At t = 1 s, by hand, 30 − 3 = 27 m at 24 m/s. Slowing down, Euler moves the car each step at the speed the step began with, a little fast, so this time it runs ahead, by ½ × 6 × 1 × 0.001 = 0.003 m. The sandbox: `27.003 ± 0.003 m` against `27 ± 4.7e-15 m`.

At t = 3 s, by hand, 90 − 27 = 63 m at 12 m/s. The sandbox: `63.009 ± 0.009 m`.

At t = 5 s, by hand, the car stops when 30 − 6t = 0, at 5 s, after 30 × 5 − 3 × 25 = 75 m. The status bar: `Stopped when Car reaches v = 0 m/s; the clock reads 5 ± 6.5e-16 s.` The Events row: noticed `5 ± 6.5e-16 s`, window `4.999 to 5.001 s`, calculator `5 s`, `validated`, the position over the window `74.999996 to 75.030004 m`. The Readings: x `75.015 ± 0.015 m`, Euler ahead by ½ × 6 × 5 × 0.001 = 0.015 m.

### After the stop

Press Play again. Tier 0's car does not stay stopped: its −6 m/s² goes on acting, and the car reverses. At 6 s the Readings show `72.018 ± 0.018 m` at `-6 ± 1.2e-12 m/s` (by hand, 75 − 3 = 72 m); at 10 s, `0.03 ± 0.03 m` at `-30 ± 2.1e-12 m/s`, back where it started. What lets real brakes go when the wheels stop is friction, a later tier's.

### A scheduled change

To keep the car stopped, add 6 m/s² to its acceleration at 5 s: a scheduled change adds to the acceleration the body has, so −6 + 6 = 0 from then on (A0.26). Reload the preset, select the car (click it on the track, or in the Objects list), and in the Inspector's Scheduled changes of acceleration type `6` in the acceleration field and `5` in the from t field, leave until t empty, then press Add change. The table lists `5 s` and `adds 6 m/s^2; total 0 m/s^2` under `at t` and `acceleration added`. Run to the stop and play on: at 6 s the car still reads `75.015 ± 0.015 m`, its acceleration `0 m/s^2`. A change lands on the first step boundary that reaches its moment (A0.26). Remove change takes the selected row away before the change has taken effect; once it has, it is refused until Reset.

## 10. No acceleration, no truncation: [Cruising at constant velocity](preset:CRUISING)

### Load it

Presets > Tier 0: Cruising at constant velocity, or `python3 -m viz --preset CRUISING`. A bike at `5 m/s`, a = `0 m/s^2`, stepped every 0.01 s, watched for x = 100 m.

At t = 10 s, by hand, 50 m. With no acceleration, the speed at the start of a step is the speed throughout it, so Euler's step is the exact motion and the particle declares a truncation of exactly zero. The sandbox: `50 ± 1.4e-12 m`. The 1.4 × 10⁻¹² m is rounding alone: a thousand additions of 0.05 m, each rounded to the nearest binary64 number near 50 m, where half a unit in the last place is about 3.6 × 10⁻¹⁵ m, and each of those roundings counted exactly.

At t = 20.01 s, by hand, 100/5 = 20 s. After two thousand roundings the bike at 20 s stands 3.5 × 10⁻¹² m short of 100 m (the Readings write it `100 ± 4.2e-12 m`), so the step ending at 20.01 s is the one that notices the mark. The Events row: noticed `20.01 ± 2.9e-15 s`, window `19.99 to 20.01 s`, calculator `20 s`, `validated`. The window covers either step, as rounding alone may decide between them.

## 11. Meetings: three presets

A meeting watch asks when two bodies are at one place: the moment their positions' difference crosses zero, answered by the calculator from the difference of two closed forms. In the Watches panel choose the question meets and an Other body.

### [Police car and speeder](preset:CHASE)

Load it (`python3 -m viz --preset CHASE`). The police car at rest with `3 m/s^2`, the speeder at `30 m/s` beside it, one clock, a step of 0.01 s, and the watch `Police car meets Speeder`. Starting side by side is no meeting.

At t = 10 s, by hand, the police car is at 1.5 × 100 = 150 m and the speeder at 300 m: the gap is widest when their velocities are equal, 30 m/s. Euler lags the police car by ½ × 3 × 10 × 0.01 = 0.15 m. The sandbox: `149.85 ± 0.15 m` and `300 ± 7.5e-12 m`, the police car at `30 ± 7.5e-13 m/s`.

At t = 20.01 s, by hand, 1.5t² = 30t at t = 20 s, 600 m on, the police car at 60 m/s. At 20 s Euler's police car is 0.3 m behind, `599.7 ± 0.3 m` against the speeder's `600 ± 2.9e-11 m`; the gap closes in the step ending at 20.01 s. The Events row: noticed `20.01 ± 2.9e-15 s`, window `19.99 to 20.03 s`, calculator `20 s`, `validated`. The window is four steps wide: at 20.00 s and at 20.02 s the gap, −0.3 ± 0.3 m and +0.3003 ± 0.3003 m, touches zero, so the last boundary surely behind is 19.99 s and the first surely ahead is 20.03 s. Over the window the police car lies in `598.80041 to 601.80139 m` and moves at `59.97 to 60.09 m/s`.

### [Two trains closing head-on](preset:HEAD_ON)

Load it (`--preset HEAD_ON`). The eastbound train at 0 m moving at `20 m/s`, the westbound at `300 m` moving at `-10 m/s`: a velocity's sign is its direction along the line. By hand, 20t = 300 − 10t at t = 10 s, at 200 m. At 5 s the sandbox shows `100 ± 1.1e-12 m` and `250 ± 1e-11 m`, exact up to rounding. The meeting is noticed at `10 ± 1.1e-15 s`, window `9.99 to 10.01 s`, calculator `10 s`, `validated`; over the window the eastbound train lies in `199.8 to 200.2 m` and the westbound in `199.9 to 200.1 m`. Run on, they pass through each other: nothing at Tier 0 knows what a collision is (A0.31).

### [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN)

Load it (`--preset DROPPED_AND_THROWN`). One ball let go from 20 m, another thrown up from 0 at 20 m/s, both given the same −9.8 m/s², stepped every 0.1 ms. By hand, the −4.9t² drops out of the difference: 20 − 20t = 0 at t = 1 s, 15.1 m up.

At t = 0.5 s, `18.775245 ± 0.00025 m` and `8.775245 ± 0.00025 m`, against the calculator's `18.775 ± 1.7e-15 m` and `8.775 ± 2e-15 m`: 10 m apart, both high by the same 4.9 × 0.5 × 0.0001 = 0.000245 m.

At t = 1 s, both read `15.10049 ± 0.00049 m`, and the meeting is noticed in the step ending at 1 s itself: noticed `1 ± 1.2e-16 s`, window `0.9999 to 1.0001 s`, calculator `1 s`, `validated`. Both balls run high by one Euler lag, so their gap is exact. The calculator could find the moment because one decimal written twice is one number, and −9.8 less −9.8 is exactly zero (A0.20).

## 12. Accelerations that change on schedule: [Rocket: burn, then coast](preset:ROCKET) and [Accelerate, cruise, brake](preset:TRIP)

### [Rocket: burn, then coast](preset:ROCKET)

Load it (`--preset ROCKET`). The rocket at rest with no given acceleration, stepped every 0.01 s; select it and the Inspector's schedule lists two additions, `0 s` `adds 20 m/s^2 until 10 s; total 20 m/s^2`, the burn, and `10 s` `adds -9.8 ± 8.9e-16 m/s^2; total -9.8 ± 8.9e-16 m/s^2`, the coast. Watches for the top (v = 0) and the return (x = 0), the scene stopping at the return.

At t = 10 s, by hand, 200 m/s at 1000 m; Euler's lag ½ × 20 × 10 × 0.01 = 1 m. The sandbox: `999 ± 1 m` at `200 ± 5.6e-12 m/s`, and the acceleration now reads `-9.8 ± 8.9e-16 m/s^2`: the change took effect at this step, and the calculator began its second stretch of closed form here (A0.32).

At t = 20 s, by hand, 1000 + 2000 − 490 = 2510 m at 102 m/s. Coasting, Euler runs ahead by ½ × 9.8 × 10 × 0.01 = 0.49 m, which offsets part of the 1 m it lost in the burn: 2510 − 1 + 0.49 = 2509.49 m. The declared radius adds both, 1 + 0.49 = 1.49 m. The sandbox: `2509.49 ± 1.5 m` against `2510 ± 1.5e-12 m`. Errors may cancel; bounds add.

At t = 30.41 s, by hand, the top comes at 10 + 200/9.8 = 30.408163 s, at 1000 + 200²/19.6 = 3040.816 m. The Events row: noticed `30.41 ± 3.1e-15 s`, window `30.4 to 30.41 s`, calculator `30.4081633 ± 6.9e-15 s`, `validated`, the height over the window `3038.8159 to 3042.8166 m`.

At t = 55.33 s, by hand, the fall from 3040.816 m takes √(2 × 3040.816/9.8) = 24.9114 s, so the rocket is back at 55.3195 s, moving at −9.8 × 24.9114 = −244.131 m/s. The return: noticed `55.33 ± 7.7e-15 s`, window `55.31 to 55.34 s`, calculator `55.3195013 ± 1.9e-14 s`, `validated`, the velocity over the window `-244.332 to -244.038 m/s`. The v(t) graph is two straight lines with a corner at 10 s; x(t) is two parabolas joined smoothly there.

### [Accelerate, cruise, brake](preset:TRIP)

Load it (`--preset TRIP`). The car starts with 2 m/s², and two changes add to it: `10 s` `adds -2 m/s^2; total 0 m/s^2` and `30 s` `adds -4 m/s^2; total -4 m/s^2`.

| t | the calculator, by hand | the sandbox shows |
|---|---|---|
| 10 s | 100 m at 20 m/s; Euler 0.1 m behind | `99.9 ± 0.1 m`, a `0 m/s^2` |
| 20 s | 300 m; cruising adds no error | `299.9 ± 0.1 m` |
| 30 s | 500 m; the brakes go on | `499.9 ± 0.1 m`, a `-4 m/s^2` |
| 35 s | 500 + 20²/(2 × 4) = 550 m, at rest | `550 ± 0.2 m` |

The stop is noticed at `35 ± 3.8e-15 s` in the window `34.99 to 35.01 s`, calculator `35 ± 3.8e-15 s`, `validated`. While braking, Euler ran ahead by the same 0.1 m it lagged while accelerating, so the nominal position came back to 550 m; the declared range is ± 0.2 m, both errors' bounds added. The 550 m is the area under the v(t) graph, a trapezoid: ½ × 10 × 20 + 20 × 20 + ½ × 5 × 20.

## 13. A scene built by hand, edits mid-run, and the run written out

### The dropped ball, built by hand

File > New scene > A line, 1 axis (or the New scene button in the scene toolbar) starts an empty line; the status bar says `A new scene of 1 axis: add a body to it.` Type `0.001` in the time bar's step field. In the Objects panel press Add body: `Body 1` appears at 0 m, at rest, with no acceleration, and the Inspector shows it, its note reading `At t = 0 an edit sets this body's start.` In the Inspector type `Ball` in Name, `20` in Position x and `-9.8` in Acceleration a, pressing Return after each. The Readings row is now `Ball`, `20 m`, `0 m/s`, `-9.8 ± 8.9e-16 m/s^2`. In the Watches panel (tabbed with the Inspector) choose Body `Ball`, Question `reaches a position`, type `0` in Value and press Add watch; select the watch in the list and press Stop at this. The list now reads `Ball reaches x = 0 m   (the scene stops here)`. Run to stop: `Stopped when Ball reaches x = 0 m; the clock reads 2.021 ± 3.5e-16 s.`, the event `2.021 ± 3.5e-16 s` in `2.02 to 2.022 s`, calculator `2.02030509 ± 9.2e-16 s`, `validated`: the preset's landing, number for number. A preset is the same Scene calls, made several in a row.

Text the scene cannot take is refused, and nothing changes: `twenty` typed as the position gives `The position refused: could not convert string to float: 'twenty'`, and `3 s` typed as the velocity gives `The velocity refused: could not convert string to float: '3 s'`. A typed value is the exact decimal written, in the field's SI unit. Colour... chooses the body's colour and Remove in the Objects panel removes the selected body, with its watches and scheduled changes (A0.37).

### An edit mid-run

Load [Ball dropped from 20 m](preset:BALL_DROP) again and step to 1 s. The Inspector's note now reads `Mid-run, an edit changes the motion from this moment on; Reset discards it.` Type `20` into Position x. The ball jumps back to `20 m`, keeping its `-9.8 ± 2e-13 m/s`, and the calculator starts a new stretch from there: its position reads `20 m` too. A jump is no motion: the watch starts over from this moment, so the jump crosses nothing (A0.36). By hand, the ball now lands when 20 − 9.8t′ − 4.9t′² = 0, at t′ = −1 + √(1 + 40/9.8) = 1.254248 s, that is at 2.254248 s. Run to stop: noticed `2.255 ± 4e-16 s`, window `2.254 to 2.255 s`, calculator `2.25424769 ± 8.2e-16 s`, `validated`. Reset (R) returns the scene to t = 0 with the ball at its start, `20 m`, and the edit is gone (A0.24, A0.25).

### The pointer

On the track, pressing on a body selects it, and dragging it moves it along the line: the drag types the position to the decimal place one pixel spans and makes the same call the Inspector's Position x makes, and Play pauses while a body is dragged. A right click on a body offers Set Ball at rest and Remove Ball; on empty track, Add a body at x = … m, the place written as the view reads it. Load [Ball thrown straight up](preset:THROWN_UP), step to 1 s, and right-click the ball: Set Ball at rest makes its velocity `0 m/s` at `9.8049 ± 0.0049 m`. The calculator keeps its own position, 9.8 m, and by hand the ball now lands at 1 + √(2 × 9.8/9.8) = 2.414214 s. Run to the stop: noticed `2.416 ± 3.9e-16 s`, window `2.414 to 2.416 s`, calculator `2.41421356 ± 1.3e-15 s`, `validated`. The wheel zooms the track, dragging empty track pans it, and a double-click (or F, View > Fit the view) fits it again.

### The run written out

File > Export run as CSV... (Ctrl+E) writes the whole run, a row per body per recorded step, every value beside its radius and the calculator's, the unit in every heading: `object,name,time_s,time_radius_s,x_m,x_radius_m,v_m_per_s,v_radius_m_per_s,a_m_per_s2,a_radius_m_per_s2,calculator_x_m,calculator_x_radius_m,calculator_v_m_per_s,calculator_v_radius_m_per_s`. For the thrown ball the first step's row begins `obj1,Ball,0.001,1.0842021724855068e-19,0.0147,4.90000000000256e-06`.

### The assumptions

The Assumptions panel (tabbed with the Explainer) lists every assumption the engine and the simulation hold, under Engine and Simulation: `A0.16  Forward Euler, its error declared`, `A0.29  Every step is checked`, and the rest, each with its statement, and a tooltip naming the code that enforces it and the tests that check it. Help > About Tier 0 gives the tier in one paragraph. The View menu's Calculator ring and curves and Error ranges hide or show the calculator's ring and dashed curves and the range bars and bands, and the Panels menu shows or hides each panel.

## 14. Thought experiments on a line: three presets

Three scenes put the tier's ideas to work on old puzzles. Each is a preset with its own explainer, and each is run here moment by moment.

### [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE)

Load it (`--preset ACHILLES_AND_THE_TORTOISE`). Achilles at `0 m` moving at `10 m/s`, the tortoise at `100 m` moving at `1 m/s`, stepped every millisecond. The Watches panel lists four of Zeno's places, `Achilles reaches x = 100 m`, `110 m`, `111 m` and `111.1 m`, and `Achilles meets Tortoise   (the scene stops here)`.

At t = 10 s, by hand, Achilles reaches the tortoise's start at 100/10 = 10 s; the tortoise has crawled 10 m on. The Events row: noticed `10 ± 1.3e-15 s`, window `9.999 to 10.001 s`, calculator `10 s`, `validated`. The Readings: Achilles `100 ± 2.8e-11 m`, the tortoise `110 ± 4.8e-11 m`.

At t = 11, 11.1, 11.11 s, each of the next three events is noticed a tenth as long after the last: `11 ± 1.4e-15 s`, `11.1 ± 1.8e-15 s`, `11.11 ± 2e-15 s`, each in a window 2 ms wide around it, each `validated`. At 11.11 s the tortoise reads `111.11 ± 5.3e-11 m`, one centimetre ahead.

At t = 11.112 s, by hand, 10 + 1 + 0.1 + … = 10/(1 − 1/10) = 100/9 = 11.1111 s, at 1000/9 = 111.111 m. The meeting: noticed `11.112 ± 1.3e-15 s`, window `11.111 to 11.112 s`, calculator `11.1111 ± 8.9e-16 s`, `validated`, Achilles over the window within `111.115 ± 0.005 m`. Zeno's sum of infinitely many steps has a value, and the clock reaches it in 11 112 steps of 1 ms. Every range here is rounding alone, about 10⁻¹¹ m: with no acceleration, Euler's step is the exact motion.

### [A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK)

Load it (`--preset CHASE_ON_A_MOVING_DECK`). Five bodies on one line, stepped every 0.01 s: the `Mast` moving at `5 m/s`; on deck a cat at `5 m/s` with `1 m/s^2` and a mouse at `7 m/s`; on the quay a cat at rest with `1 m/s^2` and a mouse at `2 m/s`. Two meeting watches; the scene stops at 5 s.

At t = 2 s, the Readings: the mast `10 ± 5.2e-14 m`; the deck cat `11.99 ± 0.01 m` and the deck mouse `14 ± 4.8e-14 m`; the quay cat `1.99 ± 0.01 m` and the quay mouse `4 ± 4.2e-15 m`. Take the mast's 10 m from the deck's numbers: 1.99 m and 4 m, the quay's numbers exactly. The ± 0.01 m is Euler's lag, ½ × 1 × 2 × 0.01 m, the same on both cats.

At t = 4.01 s, by hand, ½t² = 2t on the quay and 5t + ½t² = 7t on the deck: both at 4 s, at 8 m and at 28 m. The Events rows: `Cat on deck meets Mouse on deck`, noticed `4.02 ± 7.3e-16 s`, window `3.99 to 4.03 s`, calculator `4 s`, `validated`, the cat over the window within `28.0703 ± 0.2 m`; `Cat on the quay meets Mouse on the quay`, noticed `4.01 ± 6.4e-16 s`, the same window and calculator, `validated`, the cat within `8.0203 ± 0.1 m`. Euler's nominal gap is exactly zero at 4.01 s in both chases, and rounding put the deck's on the other side; the windows agree.

At t = 5 s, the deck cat `37.475 ± 0.025 m`, its mouse `35 m`, the mast `25 m`; the quay cat `12.475 ± 0.025 m`, its mouse `10 m`. The chase on the deck is the chase on the quay, carried along at 5 m/s.

### [One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS)

Load it (`--preset ONE_MEETING_ON_THREE_WORLDS`). Six bodies, upright: on each of the Earth, the Moon and Jupiter a ball dropped from `20 m` and one thrown up from `0 m` at `20 m/s`, given `-9.82`, `-1.62` and `-24.79 m/s^2`. Three meeting watches; the scene stops at 1.2 s.

At t = 0.5 s, the Readings: on the Earth `18.775 ± 0.0025 m` and `8.77495 ± 0.0025 m`; on the Moon `19.7979 ± 0.00041 m` and `9.79791 ± 0.00041 m`; on Jupiter `16.9074 ± 0.0062 m` and `6.90745 ± 0.0062 m`. Each pair is 10 m apart: the gap is 20 − 20t on every world.

At t = 1 s, all three meetings, noticed at `1 s` (the Moon's and Jupiter's) and `1.001 s` (the Earth's), each window holding the calculator's `1 s`, each `validated`. The meeting places over the windows: `15.0949 ± 0.015 m`, `19.1908 ± 0.0024 m` and `7.61732 ± 0.062 m`; by hand 20 − ½g: 15.09, 19.19 and 7.605 m. A shared acceleration drops out of every relative motion.

## 15. The limit: a thrown ball

A ball thrown at 20 m/s and 45° up from level ground lands 40.8 m away, R = v² sin 2θ / g = 400/9.8 = 40.816 m. Where is it as it flies? Two numbers at once: how far along, and how high. Tier 0 has one number per body.

Build the two motions side by side in the sandbox. File > New scene > A line, 1 axis, step `0.001`; add a body named `Along` with velocity `14.142135624` (20 cos 45°) and no acceleration, and a body named `Up` with the same velocity and acceleration `-9.8`; add the watch `Up reaches x = 0 m` and stop at it. Run to stop: `Stopped when Up reaches x = 0 m; the clock reads 2.888 ± 4.7e-16 s.` The event is noticed at `2.888 ± 4.7e-16 s`, window `2.886 to 2.889 s`, calculator `2.88615013 ± 9e-16 s`, `validated`, and `Along` reads `40.8424877 ± 2.6e-12 m`. By hand, 2 × 14.1421/9.8 = 2.886150 s, and Along's place then is 14.1421 × 2.886150 = 40.816 m; at 2.888 s it is 14.1421 × 2.888 = 40.842 m. That is Galileo's independence of the horizontal and the vertical, and Tier 0 runs it. But no one body is the ball: nothing holds its position, nothing can say how far it is from the thrower, and nothing moves it as one thing.

`tests/test_tier0_thrown_ball.py` asks Tier 0 for the ball as one object and fails in Tier 0's vocabulary: a `Particle1D` refuses a position that is a pair of lengths. It is marked as an expected failure, strictly. Run it:

```
python3 -m pytest tests/test_tier0_thrown_ball.py -rx
XFAIL tests/test_tier0_thrown_ball.py::test_a_ball_thrown_at_20m_per_s_45_degrees_up_lands_40_8m_away - Tier 0's position is one number on one line: a thrown ball needs two at once
```

### Next

[Tier 1](tier1.md) gives each body a position, a velocity and an acceleration that are vectors, in a plane of two axes or a space of three, and launches that ball as one body. The physics of this tier, its derivations and its assumptions are argued in `docs/tier_notes/tier0.md`; each preset's own page is its explainer, in `simulation/presets/explainers/`.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 1 (units, dimensions) and Lecture 2 (kinematics, motion under a constant acceleration); MIT 18.03 Spring 2010 (Mattuck), Lecture 2, "Euler's Numerical Method for y'=f(x,y)" (the first-order error of forward Euler); Galileo, *Two New Sciences* (1638), Third Day, Theorem II, Proposition II and its Corollary I; as cited in `docs/tier_notes/tier0.md`.
