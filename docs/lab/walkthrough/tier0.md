# Tier 0 in the sandbox: bodies on one line, on one clock

Tier 0 adds the first thing the engine can do: move bodies along one straight line, each with a position, a velocity and an acceleration it is given, all on one clock, every number carrying its unit and a range that provably holds the truth. It is the first tier, so no earlier tier failed a scene before it. Its opening scene is the spec's first: a ball let go from rest 20 m above the ground. Where is it at each moment, when does it land, how fast is it going then, and how sure is each of those numbers? This walkthrough answers each question in the sandbox, preset by preset, and at every moment that matters sets the number worked by hand from the formula beside the number the sandbox prints.

## Terms

*The sandbox* is the window `python3 -m viz` opens; *the lessons window* is `python3 -m viz.lessons`. *A preset* is a ready-made scene, and *its explainer* is the page that explains it, shown in the sandbox's Guide panel. *The simulation* is the scene stepped forward, step by step, by an integrator; at Tier 0 the integrator is forward Euler. *A step* is one advance of the clock and *dt* its length. *The calculator* is the closed-form answer the scene works out beside the simulation for each body, from x = x₀ + v₀t + ½at² and v = v₀ + at; after every step each body's simulated state is checked against it. *A range* is the interval a number carries, value ± radius, holding every value its inputs allow, rounding included; two ranges *agree* when they overlap. *The declared error* is what an integrator leaves out of a step, added to the ranges so that they still hold the true motion. *A watch* is a question the scene asks as it runs: when does a body reach a place or a velocity, when do two bodies meet. *An event* is a watch's answer, noticed in a step, and *its window* is the stretch of time it surely lies in; an event is *validated* when its window holds the calculator's moment for it. Every Tier 0 body is *a body without a mass*: its acceleration is given directly.

## Reading the numbers

Text in `code` is copied from the sandbox or from a run of the preset's program, exactly as it prints it, at the moment named. Numbers outside code are worked by hand. The sandbox writes a value and its range's radius, `15.0948 ± 0.0049 m`; a program's run (`python tools/world.py ask worlds/tier0/KEY.scene EXPR`) writes the value and the two ends of its range, `15.094827978889056 m (15.089917781596733 to 15.099738176181379)`, each end rounded outward to the nearest binary64 number. The sandbox's own numbers are in the Readings and Events panels, which open from Panels in the top bar as tabs under the view, and in the Guide beside the view, whose moments are read from the preset's run. A decimal that binary arithmetic cannot hold exactly carries the gap as its range from the start: 9.8 has no exact binary64 value, so a given acceleration of 9.8 m/s² is written `-9.8 ± 8.9e-16 m/s^2`. Twenty is exact, and is written `20 m`. The presets that stand on the Earth take its surface pull from its G M and radius, 9.82022 m/s², with a radius of 6 × 10⁻⁸ m/s².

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
10. A push added to gravity: [A push added to gravity](preset:ADDED_ACCELERATION)
11. No acceleration, no truncation: [Cruising at constant velocity](preset:CRUISING)
12. Meetings: [Police car and speeder](preset:CHASE), [Two trains closing head-on](preset:HEAD_ON), [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN)
13. Accelerations that change on schedule: [Rocket: burn, then coast](preset:ROCKET) and [Accelerate, cruise, brake](preset:TRIP)
14. A scene built by hand, edits mid-run, and the run written out
15. Thought experiments on a line: [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE), [A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK), [One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS)
16. Historical apparatus: [The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK), [Galileo's folio 107v, in punti](preset:GALILEOS_FOLIO_107V), [A speed in proportion to the distance](preset:SPEED_PROPORTIONAL_TO_DISTANCE), [Leibniz's living force](preset:LEIBNIZ_LIVING_FORCE), [Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER)
17. Alternate universes, bent on a line: [Cruising on a lattice](preset:CRUISING_ON_A_LATTICE), [Zeno's race on a lattice](preset:ZENO_ON_A_LATTICE), [Time run backwards](preset:TIME_RUN_BACKWARDS), [A clock that rounds](preset:CLOCK_THAT_ROUNDS), [A clock without a least count](preset:CLOCK_WITHOUT_A_LEAST_COUNT), [Ranges that miss the truth](preset:RANGES_THAT_MISS)
18. Speeds, meetings and finishes: [Cruising at five speeds](preset:CRUISING_SWEEP), [Two cars that may have met](preset:TWO_CARS_THAT_MAY_HAVE_MET), [The meeting of two ranges](preset:MEETING_OF_RANGES), [A chase at equal speeds](preset:CHASE_AT_EQUAL_SPEEDS), [Zeno's race at four speed ratios](preset:ZENO_SPEED_RATIOS), [The tortoise speeds up](preset:TORTOISE_SPEEDS_UP), [A timed finish](preset:TIMED_FINISH)
19. Ranges in motion and a folio's roots: [A range in motion](preset:RANGE_IN_MOTION), [Range by its input](preset:RANGE_BY_ITS_INPUT), [Galileo's own roots on folio 116v](preset:GALILEOS_TRUNCATED_ROOTS)
20. Galileo's ship: [Galileo's cabin: the jump fore and aft](preset:GALILEOS_SHIP_CABIN), [The deck jump at five ship speeds](preset:DECK_SPEED_SWEEP), [A ship that flutters](preset:SHIP_THAT_FLUTTERS)
21. Galileo's plane, the Third Day: [Galileo's inclined plane, the Third Day](preset:GALILEOS_INCLINED_PLANE)
22. The limit: a thrown ball

## 1. A body on a line and its clock: [Ball dropped from 20 m](preset:BALL_DROP)

### Load it

Start the sandbox with `python3 -m viz --preset BALL_DROP`, or press Presets at the left of the top bar and choose Tier 0, Ball dropped from 20 m. The top bar names the scene, `Ball dropped from 20 m`, with the line `Tier 0, scalar kinematics · The spec's first scenario: a ball let go 20 m up lands at 2.018 s at 19.8 m/s.`, and the status bar says `Loaded Ball dropped from 20 m.`

### What is on screen

The view is the plane of the scene, `2D` chosen at the right of the top bar, with the height on the axis `y (m)` and the ground at y = 0, shaded and labelled `ground, y = 0: nothing stops a body here`. The ball is a disc at 20 m labelled `Ball · 1 kg`; under it hang two arrows, its velocity and its weight, whose scales the legend at the top right gives (`10 m/s: velocity`, `10 N: its weight m g, a field's force`). A dashed line at the ground carries the watch's label, `Ball reaches y = 0 m`. The run bar along the bottom holds Reset, Play, Step, the clock `t = 0 s`, the speed `1×`, the step `0.001 s` and Stop. Beside the view the Guide shows the preset's explainer, its moments marked as the clock passes them, and below it the program `worlds/tier0/BALL_DROP.scene` the scene is built from. The Readings, Events and Graphs panels open from Panels in the top bar, as tabs under the view.

The ball has a mass of 1 kg and the scene stands on the Earth (`planet earth`), so its acceleration is the planet's pull, G M / r² toward the Earth's centre, which weakens with height by 2h/R, 6 parts in a million over the 20 m. At the surface the pull is g_R = G M / R² = 9.82022 m/s².

### One step

Press Step. Forward Euler moves the position at the velocity the step began with, then moves the velocity:

y ← y + v·dt = 20 + 0 × 0.001 = 20 m,  v ← v + a·dt = 0 − 9.82016 × 0.001 = −0.00982016 m/s,

where 9.82016 m/s² is the pull at 20 m, 9.82022 × (1 − 2 × 20 / 6 371 009). The true ball has fallen ½ × 9.82016 × 0.001² = 4.9 × 10⁻⁶ m in that millisecond. Euler moved it at the speed it had at the start of the step, zero, so it missed the true fall by ½·|a|·dt² = 4.9 × 10⁻⁶ m, and it adds that much to the height's range: the declared error (A0.16). The program, asked for the height at 0.001 s, answers `20.0 m (19.999995089919061 to 20.000004910080939)`: the range reaches down by 4.91 × 10⁻⁶ m, to the true height, and no further. That check, the simulated range against the calculator's, runs after every step (A0.29); a step whose ranges stopped overlapping would stop the run with `Validation failed:` in the status bar.

### Play to t = 1

Press Play. At `1×` the clock runs at the speed of real time; the speed list offers slower and faster speeds and `as fast as it can`. Pause at `t = 1 s`. The Guide marks its moment: `At t = 1 s, it has fallen 4.9 m (y = 15.09 m) and moves down at 9.82 m/s.`

By hand, the true ball is at 20 − ½ × 9.82022 × 1² = 15.0899 m, falling at 9.8202 m/s. Forward Euler's height after n steps under a constant pull is y₀ − ½·g·t·(t − dt) (`docs/notes/tier_notes/tier0.md`, *Forward Euler and its declared error*), here 20 − 4.91011 × 0.999 = 15.0948 m: above the true ball by ½·g·t·dt = 0.0049 m. Each step declared its ½·g·dt², and a thousand of them sum to the same 0.0049 m. The run gives `15.094827978889056 m (15.089917781596733 to 15.099738176181379)` and a velocity of `-9.820166726666416 m/s`, whose range is its rounding alone: Euler's velocity is exact under a constant acceleration. The range's lower end, 15.08992 m, is the true height, the pull's weakening with height included: the declared error is the error itself.

At t = 2 s, by hand with the pull uniform, 20 − ½ × 9.82022 × 4 = 0.35955 m; the pull's weakening with height leaves the true ball 0.0001 m higher, at 0.35966 m, the lower end of the range below. Euler's lag has doubled with the time, ½ × 9.82022 × 2 × 0.001 = 0.0098 m. The run gives `0.36947664751222525 m (0.35965590904636225 to 0.37929738597808826)`, falling at `-19.640363696344085 m/s`; the Guide reads `At t = 2 s, it is 0.37 m above the ground, moving at 19.64 m/s.`

### Run to the stop

Choose Run > Run to stop (Ctrl+R). The scene steps until its stop and the status bar says `Stopped when Ball reaches y = 0 m; the clock reads 2.019 ± 8.9e-16 s.`

By hand, the ball lands at t = √(2 × 20 / 9.82022) = 2.01822 s, falling at 9.82022 × 2.01822 = 19.8194 m/s. Euler's ball lags, so the scene notices the landing at the end of the first step whose nominal height is below zero (A0.27): at 2.019 s. Near the ground the height's range is ½·g·t·dt = 0.0099 m either side, and the ball falls 0.0198 m in a step, so one step boundary has a height range that holds zero. The window runs from the last boundary surely above the ground to the first surely below: `2.0179999999999994 to 2.0200000000000009` s, two steps, holding the calculator's 2.01823 s. The landing is validated (A0.30). The ground was passed between the two boundaries by continuity (A0.21, A0.28), and the scene ran a copy of itself one step ahead to find the second boundary, standing still itself. Panels > Events lists the event with its window, the calculator's moment and the verdict `validated`.

The Guide's moment reads `At t = 2.019 s, it reaches the ground at 19.83 m/s and the run stops.` The run's velocity at the landing, `-19.81712770546006 m/s (-19.836768819296096 to -19.797486591624022)`, holds the hand value of 19.8194 m/s: its range is wide because the landing moment is known to its window of two steps, in which the speed changes by 0.0196 m/s.

The program also states two model errors, which the run prints beside its answers: the uniform field's, 2 g_R h / R = 6.17 × 10⁻⁵ m/s² over the 20 m, and the air's share of a fall, estimated from Riccioli's paired balls of 1651. Its evidence line sets the law's power of the time, 2, against Riccioli's fitted 1.992 ± 0.059: 0.09 standard uncertainties apart, so the two agree.

### What it shows

Galileo's naturally accelerated motion, the velocity gaining 9.82 m/s each second and the height falling as the square of the time, stepped by an integrator that lags a body speeding up by ½·|a|·t·dt and carries that lag in every range. The landing is noticed late, by between half a step and a step and a half, and the window around it is a proof of where the true landing lies.

## 2. Position, velocity and acceleration on the graphs: [Car accelerating from rest](preset:CAR_FROM_REST)

### Load it

Presets in the top bar, Tier 0, Car accelerating from rest, or `python3 -m viz --preset CAR_FROM_REST`. The program sets `view horizontal`, so the line is drawn across, titled `x (m) →`, and the top bar's view switch reads `Line`; View > Track upright turns it back. The car is at 0 m, at rest, with a = `2 m/s^2`, an exact decimal, so its range is zero. The stop is `at t = 10 s`, as the Readings' heading says (`stop: at t = 10 s`): no watch this time.

### The graphs

Panels > Graphs opens the graphs as a tab under the view. Its tab Motion: x, v, a plots three graphs on one time axis: `x (m)`, `v (m/s)` and `a (m/s²)`. Each body's run is a solid line in its colour inside a faint band, its range; the calculator's curve is dashed, and the legend along the top names the body and `calculator`. With View > Slopes on the graphs (on by default), the selected body gets a tangent at the present moment: on x(t) it is labelled `slope = v`, on v(t) `slope = a`, the derivative read off the graph. Moving the pointer over the graphs writes the record at the nearest step beneath them.

#### One step

Press Step. By hand, x = 0 + 0 × 0.001 = 0 m and v = 0.002 m/s; the true car is at ½ × 2 × 0.001² = 10⁻⁶ m. The Readings (Panels > Readings, with `± ranges` on): x `|x| ≤ 1.1e-6 m`, a range about zero that reaches the true 10⁻⁶ m, v `0.002 ± 4.4e-19 m/s`, and the calculator's x `1e-6 ± 6.4e-22 m`.

At t = 1 s, by hand, ½ × 2 × 1² = 1 m at 2 m/s; Euler's lag is ½ × 2 × 1 × 0.001 = 0.001 m. The Readings: x `0.999 ± 0.0011 m`, v `2 ± 1.5e-13 m/s`, calculator `1 ± 1.2e-15 m`. The radius is the lag, 0.001 m, with the rounding of a thousand steps, written outward to two digits.

At t = 5 s, by hand, 25 m at 10 m/s, lag 0.005 m. The Readings: `24.995 ± 0.0051 m` and `10 ± 2.3e-12 m/s`. The tangent on x(t) has the slope of the v(t) line's value at 5 s, 10 m/s, and the tangent on v(t) the slope 2 m/s², the a(t) line's height.

At t = 10 s, choose Run > Run to stop (Ctrl+R): `Stopped at t = 10 s; the clock reads 10 ± 3.6e-15 s.` By hand, ½ × 2 × 10² = 100 m at 20 m/s, and Euler's lag ½ × 2 × 10 × 0.001 = 0.01 m. The Readings: x `99.99 ± 0.011 m`, v `20 ± 9.4e-12 m/s`, calculator `100 ± 8.6e-14 m`; the label on the view reads `Car  x = 99.99 ± 0.011 m  v = 20 m/s`. The calculator's 100 m lies at the upper edge of the range. Hover over the graphs at 5 s: `Car at t = 5 s: x = 24.995 m, v = 10 m/s, a = 2 m/s²`.

### What it shows

The three graphs are one motion read three ways: a(t) level at 2 m/s², v(t) a straight line whose slope is a, x(t) a parabola whose slope is v. The area under v(t), a triangle ½ × 10 s × 20 m/s, is the 100 m travelled. Under a constant acceleration Euler's velocity is exact and its position short by ½·a·t·dt, which the range declares to the last digit.

## 3. Euler's error, step by step: [Euler's error, step by step](preset:EULER_ERROR_GROWS)

### Load it

Presets, Tier 0, Euler's error, step by step, or `python3 -m viz --preset EULER_ERROR_GROWS`. The car of the last section, stepped every 0.1 s, a step chosen large so that the error shows; the Readings' heading reads `step = 0.1 ± 1.4e-17 s    stop: at t = 10 s`. A watch asks when it reaches 25 m (`Car reaches x = 25 m`).

### The Error tab

The program's line `show error_graph, compare_steps` opens the Graphs panel at its tab Error and the Compare panel as the preset loads (Panels > Graphs, tab Error, opens it by hand). The Error tab draws the selected body's simulated position less the calculator's at every step, as a line inside the band of the range the step declared, with the calculator as a dashed line at zero; below it, the same for the velocity. The top plot is titled `Car: x simulated less calculated (m), with the range the step declared`, and a line beneath the title gives the value now.

At t = 0.1 s, one step, by hand, Euler leaves the car at 0 m; the true car is at ½ × 2 × 0.1² = 0.01 m. The Readings: x `|x| ≤ 0.011 m`, calculator `0.01 ± 5.3e-18 m`; the Error tab, `now -0.01 ± 0.01 m; the dashed line at 0 is the calculator`.

At t = 1 s, by hand, the error is −½ × 2 × 1 × 0.1 = −0.1 m. The Readings: x `0.9 ± 0.11 m` against `1 ± 6.7e-16 m`, and the Error tab `now -0.1 ± 0.1 m`. The velocity's error reads `now -2.22045e-16 ± 2e-15 m/s`: rounding alone.

At t = 5 s, by hand, Euler's position after n steps is ½·a·t·(t − dt) = 5 × 4.9 = 24.5 m, half a metre short of 25 m. The Readings: `24.5 ± 0.51 m`, the Error tab `now -0.5 ± 0.5 m`. The watch has not answered: 24.5 m is below 25 m.

At t = 5.1 s, by hand, 5.1 × 5.0 = 25.5 m: the 25 m is crossed in the step ending here, a step late. Panels > Events: `Car reaches x = 25 m`, noticed `5.1 ± 1.8e-15 s`, window `4.9 to 5.2 s`, calculator `5 s`, `validated`. The window's ends follow the ranges. At 5.0 s the range, 23.99 to 25.01 m, still touches 25 m, so the last boundary surely below is 4.9 s (`23.52 ± 0.5 m`); at 5.1 s the range, 24.98 to 26.02 m, still touches it, so the first boundary surely above is 5.2 s (`26.52 ± 0.53 m`).

At t = 10 s, by hand, the error is −½ × 2 × 10 × 0.1 = −1 m. The run stops at `99 ± 1.1 m` against the calculator's `100 ± 8.6e-14 m`, at `20 ± 1.5e-13 m/s`. The Error tab's line has fallen straight from 0 to `now -1 ± 1 m`, and the upper edge of its band has ridden the zero line the whole way: at every step the declared error is the error.

### Compare

The Compare panel, opened from Panels as a tab under the view, runs the scene again from its start at other step sizes, each to its stop, and leaves the scene shown untouched. For this preset its field already holds `0.1, 0.05, 0.01, 0.001`. Press Run comparison. The first table gives each run's stop and events:

| step | stopped at | event | noticed at | proven window | calculator | verdict |
|---|---|---|---|---|---|---|
| `0.1 ± 1.4e-17 s` | `10 ± 3.6e-15 s` | `Car reaches x = 25 m` | `5.1 ± 1.8e-15 s` | `4.9 to 5.2 s` | `5 s` | `validated` |
| `0.05 ± 7e-18 s` | `10 ± 3.6e-15 s` | `Car reaches x = 25 m` | `5.05 ± 1.8e-15 s` | `4.95 to 5.1 s` | `5 s` | `validated` |
| `0.01 ± 1.8e-18 s` | `10 ± 3.6e-15 s` | `Car reaches x = 25 m` | `5.01 ± 1.8e-15 s` | `4.99 to 5.02 s` | `5 s` | `validated` |
| `0.001 ± 2.2e-19 s` | `10 ± 3.6e-15 s` | `Car reaches x = 25 m` | `5.001 ± 1.8e-15 s` | `4.999 to 5.002 s` | `5 s` | `validated` |

The second table gives each body's position error at the end of each run beside the error its steps declared, and its ratio to the smallest step's: `-1 m`, `± 1 m`, `100×`; `-0.5 m`, `± 0.5 m`, `50×`; `-0.1 m`, `± 0.1 m`, `10×`; `-0.01 m`, `± 0.01 m`, `1×`. By hand, ½·a·t·dt at t = 10 s is 1, 0.5, 0.1 and 0.01 m. A tenth of the step, a tenth of the error: forward Euler is a first-order method (MIT 18.03, Lecture 2).

### The step size

Press the run bar's reset button (or R), type `0.001` into its step field and press Return, then Run > Run to stop. The car ends at `99.99 ± 0.011 m`, as the car of section 2 did, and the 25 m is noticed at `5.001 ± 1.8e-15 s` in the window `4.999 to 5.002 s`. A step size typed mid-run takes effect from the next step.

## 4. The step size and the landing: [Halving the time step](preset:HALVING_THE_STEP)

### Load it

Presets, Tier 0, Halving the time step, or `python3 -m viz --preset HALVING_THE_STEP`: the ball of section 1, stepped every 0.1 s. This is the spec's third Tier 0 scenario.

The ball falls under the Earth's surface pull, given as `-surface_pull(earth)` in the program; the Readings write its acceleration `-9.82022335 ± 6e-8 m/s^2`.

At t = 1 s, by hand, Euler's height is 20 − ½ × 9.82022 × 1 × 0.9 = 15.581 m and its lag ½ × 9.82022 × 1 × 0.1 = 0.491 m, a hundred times the 1 ms run's. The Readings: `15.5808995 ± 0.5 m`, and the calculator's ball `15.0898883 ± 3e-8 m`, at the range's lower end.

At t = 2 s, by hand, 20 − 4.91011 × 2 × 1.9 = 1.342 m, the lag 0.982 m: still well above the ground, where the true ball is 0.360 m from it. The Readings: `1.34157563 ± 0.99 m` against the calculator's `0.359553297 ± 1.2e-7 m`.

At t = 2.1 s, by hand, t* = (0.1 + √(0.01 + 160/9.82022))/2 = 2.0688 s, so the landing is noticed at the end of the step to 2.1 s, at 20 − 4.91011 × 2.1 × 2.0 = −0.622 m, with a radius of ½ × 9.82022 × 2.1 × 0.1 = 1.031 m. The Readings write that range, −1.653 to 0.409 m, as `|x| ≤ 1.7 m`, at `-20.622469 ± 1.3e-7 m/s`. The status bar: `Stopped when Ball reaches x = 0 m; the clock reads 2.1 ± 4.5e-16 s.` The window runs from 2.0 s, where the height's range, 0.35 to 2.33 m, lies above the ground, to 2.2 s, where it lies below: Panels > Events gives `2 to 2.2 s`, the calculator's `2.01822375 ± 1.9e-8 s`, `validated`.

### Compare, and the runs on the graph

The Compare panel (Panels > Compare) runs the scene again from its start at other step sizes, each to its stop, and leaves the scene shown untouched; its field holds `0.1, 0.05`, and with its box Draw the runs on the position graph ticked, each run is drawn on the Graphs panel's position graph. By hand, at 0.05 s, t* = (0.05 + √(0.0025 + 16.2929))/2 = 2.0433 s, so the landing is noticed at 2.05 s, in the window 2.0 to 2.1 s; the table gives `2.05 ± 4.5e-16 s` and `2 to 2.1 s`. The two declared errors at the landing are ½ × 9.82022 × 2.1 × 0.1 = 1.031 m and ½ × 9.82022 × 2.05 × 0.05 = 0.503 m; the second table gives `1.03112 m`, `± 1.03112 m` and `0.503286 m`, `± 0.503287 m`.

Type `0.1, 0.05, 0.025, 0.0125` and press Run comparison: the landings are noticed at `2.1`, `2.05`, `2.05` and `2.025` s, and the windows narrow to `2 to 2.05 s` and `2.0125 to 2.0375 s`: two steps wide. By hand at 0.0125 s, t* = 2.0245 s, and the next boundary of 0.0125 s at or after it is 2.025 s. Every window holds 2.01822 s.

Last, type `0.5` into the run bar's step field, press reset and run to the stop: by hand t* = 2.284 s, so the landing is noticed at `2.5 s`, in the window `2 to 3 s`, still `validated`. Coarse as the run is, the range around it is honest.

## 5. Several bodies on one clock, and the strobe: [Heights as the squares of the times](preset:TIMES_SQUARED)

### Load it

Presets, Tier 0, Heights as the squares of the times, or `python3 -m viz --preset TIMES_SQUARED`. Three balls hang at 4.9, 19.6 and 44.1 m, heights as 1 : 4 : 9, each under the Earth's surface pull, `-9.82022335 ± 6e-8 m/s^2`, and each with its own watch for x = 0. The program sets `view vertical`: the line stands upright, titled `x (m), up is +x`, and with more than one body each body has a lane of its own beside the line, so bodies at one height stay visible; the lanes are drawing only, with no second axis, and each disc carries its name above it. Panels > Events lists the three watches and marks the one the scene stops at, `Ball from 44.1 m reaches x = 0 m   (the scene stops here)`. The program also says `rest "Ball from 4.9 m" from w1`: a ball that has landed stays on the ground, at rest, while the others fall on.

### The strobe

This preset sets a strobe of 0.5 s: faint dots mark where each body was at every half second of the run, taken from its record. View > Strobe interval... asks `Mark each body every (s), 0 for none:`.

At t = 0.5 s, by hand, each ball has fallen ½ × 9.82022 × 0.25 = 1.2275 m, and Euler 4.91011 × 0.5 × 0.499 = 1.2251 m. The Readings show `3.67492714 ± 0.0025 m`, `18.3749271 ± 0.0025 m` and `42.8749271 ± 0.0025 m`, each 1.2251 m below its start, at `-4.91011168 ± 3e-8 m/s`: every ball falls alike, wherever it starts.

By hand, the lowest ball lands at √(2 × 4.9/9.82022) = 0.99897 s; Euler's ball lags, and the landing is noticed at the end of the step to 1 s. Panels > Events: `Ball from 4.9 m reaches x = 0 m`, noticed `1 ± 4.5e-16 s`, window `0.998 to 1 s`, calculator `0.998969791 ± 9.1e-9 s`, `validated`. From then on its row reads `|x| ≤ 0.02 m`, `0 m/s`, `0 m/s^2`: at rest on the ground.

The middle ball lands at `1.999 ± 6.7e-16 s` (window `1.997 to 1.999 s`, calculator `1.99793958 ± 1.9e-8 s`) and the top ball at `2.998 ± 8.9e-16 s` (window `2.996 to 2.998 s`, calculator `2.99690937 ± 2.8e-8 s`), both validated, and the scene stops: `Stopped when Ball from 44.1 m reaches x = 0 m; the clock reads 2.998 ± 8.9e-16 s.` By hand, √(2 × 19.6/9.82022) = 1.99794 s and √(2 × 44.1/9.82022) = 2.99691 s: heights as the squares 1 : 4 : 9, times as 1 : 2 : 3, whatever the pull.

The strobe dots of the top ball sit, by hand from Euler's 44.1 − 4.91011·t·(t − 0.001), at 44.1, 42.8749, 39.1948, 33.0596, 24.4694 and 13.4241 m: the drops between them, 1.2251, 3.6801, 6.1352, 8.5902 and 11.0453 m, grow by the same 2.455 m every half second, g × 0.5².

### Choosing the stop

Stop ▸ at the right of the run bar opens the stop controls: a list offering `none`, `at a time`, and one entry per watch, and a button that runs to the stop. Choose `when Ball from 4.9 m reaches x = 0 m`, reset, and run to the stop: the scene stops at t = 1 s, with the other balls at `14.6947984 ± 0.005 m` and `39.1947984 ± 0.005 m`. Stop at this, under the watches in the Events panel, does the same for the watch selected in its list. With `none` chosen, Run to stop answers `Choose a stop first: a time, or a watch to wait for.`

## 6. A stop at a time: [Distances as the odd numbers](preset:ODD_NUMBERS)

### Load it

Presets, Tier 0, Distances as the odd numbers, or `python3 -m viz --preset ODD_NUMBERS`. A ball at 80 m under the Earth's surface pull, 9.82022 m/s², a strobe every second, and the stop `at a time`, at 4 s: the Readings' heading ends `stop: at t = 4 s`.

| t | the calculator, by hand | Euler, by hand | the Readings show | fallen in that second (Readings) |
|---|---|---|---|---|
| 1 s | 80 − 4.91011 = 75.0899 m | 80 − 4.91011 × 1 × 0.999 = 75.0948 m | `75.0947984 ± 0.005 m` | 4.9052 m |
| 2 s | 80 − 19.6404 = 60.3596 m | 60.3694 m | `60.3693735 ± 0.0099 m` | 14.7254 m |
| 3 s | 80 − 44.1910 = 35.8090 m | 35.8237 m | `35.8237253 ± 0.015 m` | 24.5456 m |
| 4 s | 80 − 78.5618 = 1.4382 m | 1.4579 m | `1.45785363 ± 0.02 m` | 34.3659 m |

The run stops with `Stopped at t = 4 s; the clock reads 4 ± 1.8e-15 s.` The true distances in successive seconds are ½g(2k − 1): 4.9101, 14.7303, 24.5506 and 34.3708 m, as 1 : 3 : 5 : 7, Galileo's corollary. Euler covers each second ½·g·dt·2 = 0.0049 m short, the same shortfall every second, so its ratios are 1 : 3.002 : 5.004 : 7.006. The radii, written to two digits, are ½ × 9.82022 × t × 0.001 with the rounding: 0.0049, 0.0098, 0.0147 and 0.0196 m, written `0.005`, `0.0099`, `0.015` and `0.02` m.

Open Stop ▸ on the run bar, type `2` into the stop's time field and run from a reset: the scene stops at t = 2 s, the clock reading `2 ± 8.9e-16 s`, with the ball at `60.3693735 ± 0.0099 m`. Set the strobe to `0.5` (View > Strobe interval...) and the marks fall, by hand from Euler's heights, at 80, 78.7749, 75.0948, 68.9596, 60.3694, 49.3241, 35.8237, 19.8683 and 1.4579 m: half-second distances as 1 : 3 : 5 : 7 : 9 : 11 : 13 : 15.

## 7. A watch on the velocity: [Ball thrown straight up](preset:THROWN_UP)

### Load it

Presets, Tier 0, Ball thrown straight up, or `python3 -m viz --preset THROWN_UP`. The ball leaves x = 0 at `14.7 ± 1.8e-15 m/s`, under the Earth's surface pull, `-9.82022335 ± 6e-8 m/s^2`, stepped every 0.1 ms (`step = 0.0001 ± 1.4e-20 s`). Two watches, listed in Panels > Events: `Ball reaches v = 0 m/s`, the top, and `Ball reaches x = 0 m`, the return, where the scene stops. Leaving the hand at t = 0 is no event: an event is a crossing, and the ball starts on the mark (A0.27).

At t = 1 s, by hand, 14.7 − 4.91011 = 9.78989 m, rising at 14.7 − 9.82022 = 4.87978 m/s; Euler's height runs above by ½ × 9.82022 × 1 × 0.0001 = 0.00049 m. The Readings: `9.79037934 ± 0.0005 m`, `4.87977665 ± 6e-8 m/s`.

By hand, v = 14.7 − 9.82022·t is zero at 14.7/9.82022 = 1.496911 s, at 14.7²/(2 × 9.82022) = 11.00230 m. Euler's velocity is exact up to rounding, and its sign changes in the step ending at 1.497 s, where the Readings give `-0.000874357432 ± 8.9e-8 m/s`. The Events row: `Ball reaches v = 0 m/s`, noticed `1.497 ± 4.5e-16 s`, window `1.4969 to 1.497 s`, calculator `1.49691096 ± 9.1e-9 s`, `validated`. Euler's height there is `11.0030306 ± 0.00074 m`: high by ½ × 9.82022 × 1.497 × 0.0001 = 0.000735 m, so the calculator's `11.0022955 ± 6.7e-8 m` sits at the range's lower edge.

At t = 2 s, `9.76053532 ± 0.00099 m`, `-4.9404467 ± 1.2e-7 m/s`. The arc is symmetric about the top at 1.4969 s, a little before 1.5 s: 2 s lies 0.006 s further from the top than 1 s does, so the true ball is 9.78989 − 9.75955 = 0.0303 m lower than it was at 1 s, falling at a speed 0.06 m/s greater than it rose.

By hand, 14.7t − 4.91011t² = 0 again at t = 2.993822 s, at −14.7 m/s. The return is noticed at `2.994 ± 8.9e-16 s` in the window `2.9938 to 2.9941 s`, calculator `2.99382193 ± 1.9e-8 s`, `validated`, and the scene stops: `Stopped when Ball reaches x = 0 m; the clock reads 2.994 ± 8.9e-16 s.` The Readings there give `|x| ≤ 0.0027 m` at `-14.7017487 ± 1.8e-7 m/s`, just past the return.

## 8. Both roots of the quadratic: [Ball thrown up from a ledge](preset:LEDGE_THROW)

### Load it

Presets, Tier 0, Ball thrown up from a ledge, or `python3 -m viz --preset LEDGE_THROW`. The ball starts on a ledge at `9.8 ± 1.8e-15 m`, thrown up at `4.9 ± 8.9e-16 m/s` under the Earth's surface pull, and is stepped every 0.1 ms, the Readings' heading reading `step = 0.0001 ± 1.4e-20 s`: the whole climb lasts half a second, and a step this fine keeps Euler's lag at the top to a fiftieth of a percent of the 1.22 m it climbs.

By hand, it reaches the ground when 9.8 + 4.9t − 4.91011t² = 0, with roots t = (4.9 ± √(4.9² + 4 × 4.91011 × 9.8))/(2 × 4.91011) = (4.9 ± 14.71348)/9.82022: 1.997254 s and −0.999314 s. The calculator returns both. The scene watches forward from t = 0, so only the landing can be an event. The negative root is a moment of the same parabola, when a ball on the same arc left the ground.

The top: by hand at 4.9/9.82022 = 0.498970 s, at 9.8 + 4.9²/(2 × 9.82022) = 11.022477 m. Euler's height runs above it by ½ × 9.82022 × 0.499 × 0.0001 = 0.000245 m. Panels > Events: `Ball reaches v = 0 m/s`, noticed `0.499 ± 1.2e-16 s`, window `0.4989 to 0.499 s`, calculator `0.498970321 ± 3.1e-9 s`, `validated`, and the Readings at 0.499 s show `11.0227223 ± 0.00025 m` against the calculator's `11.0224773 ± 7.4e-9 m`: the top of the ball of section 7, 1.2225 m higher than its start, on the same arc.

At t = 1 s, `9.79037934 ± 0.0005 m` at `-4.92022335 ± 6e-8 m/s`: just below the ledge, which it passed at 2 × 0.498970 = 0.99794 s, falling a little faster than it was thrown.

The landing: noticed `1.9974 ± 4.5e-16 s`, window `1.9972 to 1.9974 s`, calculator `1.99725356 ± 1.7e-8 s`, `validated`, and the scene stops, `Stopped when Ball reaches x = 0 m; the clock reads 1.9974 ± 4.5e-16 s.` By hand the ball lands at 4.9 − 9.82022 × 1.997254 = −14.7136 m/s; the Readings, a step past the landing, give `-14.7149141 ± 1.2e-7 m/s`.

## 9. Slowing down, and a scheduled change: [Car braking to a stop](preset:BRAKING_CAR)

### Load it

Presets, Tier 0, Car braking to a stop, or `python3 -m viz --preset BRAKING_CAR`. The car moves at `30 m/s` with a = `-6 m/s^2`; a watch for v = 0 stops the scene.

At t = 1 s, by hand, 30 − 3 = 27 m at 24 m/s. Slowing down, Euler moves the car each step at the speed the step began with, a little fast, so this time it runs ahead, by ½ × 6 × 1 × 0.001 = 0.003 m. The Readings: `27.003 ± 0.0031 m` against the calculator's `27 ± 1.8e-14 m`.

At t = 3 s, by hand, 90 − 27 = 63 m at 12 m/s. The Readings: `63.009 ± 0.0091 m`.

At t = 5 s, by hand, the car stops when 30 − 6t = 0, at 5 s, after 30 × 5 − 3 × 25 = 75 m. The status bar: `Stopped when Car reaches v = 0 m/s; the clock reads 5 ± 1.8e-15 s.` Panels > Events: noticed `5 ± 1.8e-15 s`, window `4.999 to 5.001 s`, calculator `5 s`, `validated`. The Readings: x `75.015 ± 0.016 m`, Euler ahead by ½ × 6 × 5 × 0.001 = 0.015 m, and v `|x| ≤ 1.3e-11 m/s`, a range about zero.

### After the stop

Press Play again. Tier 0's car does not stay stopped: its −6 m/s² goes on acting, and the car reverses. At 6 s the Readings show `72.018 ± 0.019 m` at `-6 ± 1.2e-11 m/s` (by hand, 75 − 3 = 72 m); at 10 s, `|x| ≤ 0.061 m` at `-30 ± 2.3e-11 m/s`, back where it started. What lets real brakes go when the wheels stop is friction, a later tier's.

### A scheduled change

To keep the car stopped, add 6 m/s² to its acceleration at 5 s: a scheduled change adds to the acceleration the body has, so −6 + 6 = 0 from then on (A0.26). Reload the preset and click the car on the view: the Body panel opens beside the Guide, with the Bodies list above and the car's values below. Open its section Scheduled changes of acceleration, type `6` in the field after adds and `5` in from t =, leave until t = empty, and press Add change. The table lists `5 s` and `adds 6 m/s^2; total 0 m/s^2` under `at t` and `acceleration added`. The program's line for the same change is `accelerate Car by 6.0 m/s^2 from 5.0 s`. Run to the stop and play on: at 6 s the car still reads `75.015 ± 0.016 m`, its acceleration `0 m/s^2`. A change lands on the first step boundary that reaches its moment (A0.26). Remove change takes the selected row away before the change has taken effect; once it has, it is refused until Reset.

## 10. A push added to gravity: [A push added to gravity](preset:ADDED_ACCELERATION)

### Load it

Presets, Tier 0, A push added to gravity, or `python3 -m viz --preset ADDED_ACCELERATION`. A ball at rest at 100 m, with the Earth's pull at its surface, `-9.82022335 ± 6e-8 m/s^2`, stepped every 0.001 s. The push is a scheduled change, `accelerate Ball by 6.0 m/s^2 from 3.0 s` in the program: click the ball, and the Body panel's Scheduled changes of acceleration lists it at `3 s`, adding `6 m/s^2`. A watch stops the scene when the ball reaches `x = 0 m`.

### Look

At t = 1 s, by hand, 100 − ½ × 9.820223 × 1² = 95.0899 m, falling at 9.820223 m/s. The Readings give `95.0947984 ± 0.005 m` at `-9.82022335 ± 6e-8 m/s`, against the calculator's `95.0898883 ± 3e-8 m`. The difference is Euler's lag, ½ × 9.820223 × 1 × 0.001 = 0.0049 m, inside the range.

At t = 3 s, by hand, the ball is at 100 − 4.910112 × 9 = 55.8090 m, falling at 29.46067 m/s. The Readings give `55.8237253 ± 0.015 m` at `-29.4606701 ± 1.8e-7 m/s`, against the calculator's `55.8089949 ± 2.7e-7 m`, and the acceleration now reads `-3.82022335 ± 6e-8 m/s^2`. The change takes effect at the first step whose time reaches 3 s, and from that step on the acceleration is the sum of the two.

At t = 3.5 s, by hand, the speed is 29.46067 + 3.820223 × 0.5 = 31.37078 m/s. The Readings give `40.6168174 ± 0.016 m` at `-31.3707817 ± 2.1e-7 m/s`, against the calculator's `40.601132 ± 3.7e-7 m`.

At t = 4.5 s, the Readings give `7.33783407 ± 0.018 m` at `-35.1910051 ± 2.7e-7 m/s`, against the calculator's `7.32023856 ± 6e-7 m`.

At the stop, `Stopped when Ball reaches x = 0 m; the clock reads 4.707 ± 1.8e-15 s.` The event's window is `4.705 to 4.707 s`, and it holds the calculator's moment, `4.70571743 ± 2e-8 s`, so the event is `validated`. At the noticed step the ball reads `-0.0281549672 ± 0.018 m` at `-35.9817913 ± 2.8e-7 m/s`. The program's labelled model error for the uniform field over the fall is 2 g_R h / R = 3.08 × 10⁻⁴ m/s² over the 100 m, the first omitted term of the planet's pull expanded about its surface. Without the push the ball lands at √(2 × 100 / 9.820223) = 4.5129 s, falling at 44.3 m/s, by hand.

### What it shows

One body with two stretches of constant acceleration, joined where position and velocity carry over. The velocity graph bends at 3 s from the slope −9.82 m/s² to the slope −3.82 m/s². The change adds to the acceleration the body already has, so the −9.82 m/s² from the start is still in the sum after 3 s (A0.26).

## 11. No acceleration, no truncation: [Cruising at constant velocity](preset:CRUISING)

### Load it

Presets, Tier 0, Cruising at constant velocity, or `python3 -m viz --preset CRUISING`. A bike at `5 m/s`, a = `0 m/s^2`, stepped every 0.01 s (`step = 0.01 ± 1.8e-18 s`), watched for x = 100 m.

At t = 10 s, by hand, 50 m. With no acceleration, the speed at the start of a step is the speed throughout it, so Euler's step is the exact motion and the particle declares a truncation of exactly zero. The Readings: `50 ± 2.7e-12 m`. The 2.7 × 10⁻¹² m is rounding alone: a thousand steps, each adding v·dt to the position, with the step's own range and each sum rounded to the nearest binary64 number, where half a unit in the last place is at most about 3.6 × 10⁻¹⁵ m below 64 m, every one of those roundings counted.

At t = 20.01 s, by hand, 100/5 = 20 s. After two thousand roundings the bike at 20 s stands 3.5 × 10⁻¹² m short of 100 m (the program gives `99.99999999999646 m (99.9999999999816 to 100.00000000001132)`; the Readings write it `100 ± 1.5e-11 m`), so the step ending at 20.01 s is the one that notices the mark. Panels > Events: noticed `20.01 ± 7.2e-15 s`, window `19.99 to 20.01 s`, calculator `20 s`, `validated`. The window covers either step, as rounding alone may decide between them.

## 12. Meetings: [Police car and speeder](preset:CHASE), [Two trains closing head-on](preset:HEAD_ON), [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN)

A meeting watch asks when two bodies are at one place: the moment their positions' difference crosses zero, answered by the calculator from the difference of two closed forms. In Panels > Events, under Ask a question, choose the Question `meets` and an Other body, then press Add watch.

### [Police car and speeder](preset:CHASE)

Load it (`python3 -m viz --preset CHASE`). The police car at rest with `3 m/s^2`, the speeder at `30 m/s` beside it, one clock, a step of 0.01 s, and the watch `Police car meets Speeder`. Starting side by side is no meeting.

At t = 10 s, by hand, the police car is at 1.5 × 100 = 150 m and the speeder at 300 m, and the gap is widest where their velocities are equal, 30 m/s. Euler lags the police car by ½ × 3 × 10 × 0.01 = 0.15 m. The Readings give the police car at `149.85 ± 0.16 m` at `30 ± 1.8e-12 m/s`, and the speeder at `300 ± 2.1e-11 m`.

At t = 20 s, by hand, 1.5t² = 30t at t = 20 s, 600 m on, with the police car at 60 m/s. The Readings give the police car at `599.7 ± 0.31 m` at `60 ± 8.7e-12 m/s`, against the calculator's `600 ± 4.6e-13 m`.

At the stop, `Stopped when Police car meets Speeder; the clock reads 20.01 ± 7.2e-15 s.`, the police car reads `600.3 ± 0.31 m` at `60.03 ± 8.7e-12 m/s`, and the speeder `600.3 ± 6.1e-11 m` at 30 m/s. The Events row is `Police car meets Speeder`, noticed at `20.01 ± 7.2e-15 s`, with the window `19.99 to 20.03 s`, four steps wide. The window holds the calculator's 20 s, so the event is `validated`.

### [Two trains closing head-on](preset:HEAD_ON)

Load it (`python3 -m viz --preset HEAD_ON`). The eastbound train at 0 m moving at `20 m/s`, the westbound at `300 m` moving at `-10 m/s`: a velocity's sign is its direction along the line. By hand, 20t = 300 − 10t at t = 10 s, at 200 m. At t = 5 s the Readings give the eastbound train at `100 ± 3.8e-12 m`, against the calculator's `100 ± 4.3e-14 m`. Neither train accelerates, so the ranges are rounding alone.

At the stop, `Stopped when Eastbound train meets Westbound train; the clock reads 10 ± 3.6e-15 s.` The eastbound train reads `200 ± 1.1e-11 m` and the westbound `200 ± 2.5e-11 m`, so the two places agree within their ranges. The event's window, `9.99 to 10.01 s`, holds the calculator's `10 s`, and the event is `validated`. Run on, the trains pass through each other, since nothing at Tier 0 knows what a collision is (A0.31).

### [A dropped ball and a thrown ball meet](preset:DROPPED_AND_THROWN)

Load it (`python3 -m viz --preset DROPPED_AND_THROWN`). One ball let go from 20 m and another thrown up from 0 at 20 m/s, both given the same `-9.82022335 ± 6e-8 m/s^2`, the Earth's pull at its surface, stepped every 0.1 ms. By hand, the −4.910112t² drops out of the difference: 20 − 20t = 0 at t = 1 s, 15.09 m up.

At t = 0.5 s, the dropped ball reads `18.7727176 ± 0.00025 m` at `-4.91011168 ± 3e-8 m/s`, and the thrown ball reads `8.77271759 ± 0.00025 m` at `15.0898883 ± 3e-8 m/s`, against the calculator's `18.7724721 ± 7.4e-9 m` and `8.77247208 ± 7.4e-9 m`. The two are 10 m apart, and each is high by ½ × 9.820223 × 0.5 × 0.0001 = 0.000245 m.

At the stop, `Stopped when Dropped ball meets Thrown ball; the clock reads 1 ± 2.3e-16 s.`, both balls read `15.0903793 ± 0.0005 m`, against the calculator's `15.0898883 ± 3e-8 m`. The dropped ball moves at `-9.82022335 ± 6e-8 m/s` and the thrown ball at `10.1797766 ± 6e-8 m/s`. The event's window, `0.9999 to 1.0001 s`, holds the calculator's `1 s`, and the event is `validated`. The program's labelled model error for the uniform field over the fall is 2 g_R h / R = 6.28 × 10⁻⁵ m/s², over the 20.37 m the thrown ball climbs. The calculator finds the moment because −9.820223 less −9.820223 is exactly zero (A0.20).

## 13. Accelerations that change on schedule: [Rocket: burn, then coast](preset:ROCKET) and [Accelerate, cruise, brake](preset:TRIP)

### [Rocket: burn, then coast](preset:ROCKET)

Load it (`python3 -m viz --preset ROCKET`). The rocket at rest under the Earth's surface pull, stepped every 0.01 s, with one scheduled change: `accelerate Rocket by 20.0 m/s^2 + surface_pull(earth) from 0.0 s to 10.0 s`, the burn, which cancels the pull and adds 20 m/s². Click the rocket and the Body panel's Scheduled changes of acceleration lists it at `0 s`, until 10 s; the Readings give the acceleration as `20 ± 1.2e-7 m/s^2` during the burn. When it ends the pull alone is left: the coast. Watches for the top (v = 0) and the return (x = 0), the scene stopping at the return.

At t = 10 s, by hand, 200 m/s at 1000 m; Euler's lag ½ × 20 × 10 × 0.01 = 1 m. The Readings: `999 ± 1.1 m` at `200 ± 1.2e-6 m/s`, and the acceleration now reads `-9.82022335 ± 6e-8 m/s^2`: the change ended at this step, and the calculator began its second stretch of closed form here (A0.32).

At t = 20 s, by hand, 1000 + 2000 − 4.91011 × 100 = 2508.989 m at 200 − 98.2022 = 101.798 m/s. Coasting, Euler runs ahead by ½ × 9.82022 × 10 × 0.01 = 0.491 m, which offsets part of the 1 m it lost in the burn: 2508.989 − 1 + 0.491 = 2508.480 m. The declared radius adds both, 1 + 0.491 = 1.491 m. The Readings: `2508.47984 ± 1.5 m` against the calculator's `2508.98883 ± 2.1e-5 m`. Errors may cancel; bounds add.

By hand, the top comes at 10 + 200/9.82022 = 30.366136 s, at 1000 + 200²/(2 × 9.82022) = 3036.614 m. Panels > Events: `Rocket reaches v = 0 m/s`, noticed `30.37 ± 7.2e-15 s`, window `30.36 to 30.37 s`, calculator `30.3661356 ± 2.5e-7 s`, `validated`.

By hand, the fall from 3036.614 m takes √(2 × 3036.614/9.82022) = 24.8685 s, so the rocket is back at 55.2346 s, moving at −9.82022 × 24.8685 = −244.214 m/s. The return: noticed `55.24 ± 1.5e-14 s`, window `55.22 to 55.26 s`, calculator `55.2346062 ± 5.5e-7 s`, `validated`, and the status bar reads `Stopped when Rocket reaches x = 0 m; the clock reads 55.24 ± 1.5e-14 s.` The Readings there give `|x| ≤ 3.4 m` at `-244.266904 ± 3.9e-6 m/s`, half a step past the return. The v(t) graph is two straight lines with a corner at 10 s; x(t) is two parabolas joined smoothly there.

### [Accelerate, cruise, brake](preset:TRIP)

Load it (`python3 -m viz --preset TRIP`). The car starts with 2 m/s², stepped every 0.01 s, and two changes add to it: `accelerate Car by -2.0 m/s^2 from 10.0 s` and `accelerate Car by -4.0 m/s^2 from 30.0 s`, listed in the Body panel as `10 s`, `adds -2 m/s^2; total 0 m/s^2` and `30 s`, `adds -4 m/s^2; total -4 m/s^2`.

| t | the calculator, by hand | the Readings show |
|---|---|---|
| 10 s | 100 m at 20 m/s; Euler 0.1 m behind | `99.9 ± 0.11 m`, a `0 m/s^2` |
| 20 s | 300 m; cruising adds no error | `299.9 ± 0.11 m` |
| 30 s | 500 m; the brakes go on | `499.9 ± 0.11 m`, a `-4 m/s^2` |
| 35 s | 500 + 20²/(2 × 4) = 550 m, at rest | `550 ± 0.21 m` |

The stop is noticed at `35 ± 7.2e-15 s` in the window `34.99 to 35.01 s`, calculator `35 ± 1.5e-14 s`, `validated`. While braking, Euler ran ahead by the same 0.1 m it lagged while accelerating, so the nominal position came back to 550 m; the declared range is ± 0.2 m, both errors' bounds added, written outward as `± 0.21 m`. The 550 m is the area under the v(t) graph, a trapezoid: ½ × 10 × 20 + 20 × 20 + ½ × 5 × 20.

## 14. A scene built by hand, edits mid-run, and the run written out

### The dropped ball, built by hand

File > New scene > A line, 1 axis (or New in the top bar) starts an empty line; the status bar says `A new scene of 1 axis: add a body to it.` Type `0.001` in the run bar's step field. Open Panels > Body, the tab beside the Guide, and press Add above its Bodies list: a body appears at 0 m, at rest, with no acceleration, and the panel shows its values below the list, its note reading `At t = 0 an edit sets this body's start.` Type `Ball` in the name field at the top of the values, `20` in Position x and `-9.8` in Acceleration a, pressing Return after each. The Readings row is now `Ball`, `20 m`, `0 m/s`, `-9.8 ± 1.8e-15 m/s^2`. In Panels > Events, under Ask a question, choose Body `Ball`, Question `reaches a position`, type `0` in Value and press Add watch; select the watch in the list and press Stop at this. The list now reads `Ball reaches x = 0 m   (the scene stops here)`. Run to stop: `Stopped when Ball reaches x = 0 m; the clock reads 2.021 ± 8.9e-16 s.`, the event `2.021 ± 8.9e-16 s` in `2.02 to 2.022 s`, calculator `2.02030509 ± 1.8e-15 s`, `validated`. By hand, √(2 × 20/9.8) = 2.020305 s. This ball falls at a typed 9.8 m/s²; the preset of section 1 stands on the Earth, at 9.82022 m/s² and weakening with height, and lands at 2.01822 s. A preset is Scene calls of the same kind, made several in a row, written as a program.

Text the scene cannot take is refused, and nothing changes: `twenty` typed as the position gives `The position refused: could not convert string to float: 'twenty'`, and `3 s` typed as the velocity gives `The velocity refused: could not convert string to float: '3 s'`. A typed value is the exact decimal written, in the field's SI unit. The colour swatch beside the name chooses the body's colour, and Remove above the Bodies list (or Delete) removes the selected body, with its watches and scheduled changes (A0.37).

### An edit mid-run

Load [Ball dropped from 20 m](preset:BALL_DROP) again and step to 1 s. It is a scene of a plane, so the Body panel's Position has a field for each of x and y, and its note now reads `Mid-run, an edit changes the motion from this moment on; Reset discards it.` Type `20` into Position's y field. The ball jumps back to `(0, 20) m`, keeping its `(0, -9.82016673 ± 2.6e-7) m/s`, and the calculator starts a new stretch from there: its position reads `(0, 20) m` too. A jump is no motion: the watch starts over from this moment, so the jump crosses nothing (A0.36). By hand, the ball now lands when 20 − 9.82017t′ − 4.91008t′² = 0, at t′ = (−9.82017 + √(9.82017² + 4 × 4.91008 × 20))/9.82016 = 1.252383 s, that is at 2.252383 s. Run to stop: noticed `2.253 ± 8.9e-16 s`, window `2.252 to 2.253 s`, calculator `2.25238822 ± 1.5e-6 s`, `validated`. Reset (R) returns the scene to t = 0 with the ball at its start, `(0, 20) m`, and the edit is gone (A0.24, A0.25).

### The pointer

On the view, pressing on a body selects it, and dragging it moves it along the line: the drag types the position to the decimal place one pixel spans and makes the same call the Body panel's Position x makes, and Play pauses while a body is dragged. A right click on a body offers Set Ball at rest and Remove Ball; on empty track, Add a body at x = … m, the place written as the view reads it. Load [Ball thrown straight up](preset:THROWN_UP), step to 1 s, and right-click the ball: Set Ball at rest makes its velocity `0 m/s` at `9.79037934 ± 0.0005 m`. The calculator keeps its own position, `9.78988832 ± 3e-8 m`, and by hand the ball now lands at 1 + √(2 × 9.78989/9.82022) = 2.412028 s. Run to the stop: noticed `2.4122 ± 8.9e-16 s`, window `2.412 to 2.4122 s`, calculator `2.41202759 ± 1.5e-8 s`, `validated`. The wheel zooms the view, dragging empty track pans it, and a double-click (or F, View > Fit the view, or Fit on the run bar) fits it again.

### The run written out

File > Export run as CSV... (Ctrl+E) writes the whole run, a row per body per recorded step, every value beside its radius and the calculator's, the unit in every heading: `object,name,time_s,time_radius_s,x_m,x_radius_m,v_m_per_s,v_radius_m_per_s,a_m_per_s2,a_radius_m_per_s2,calculator_x_m,calculator_x_radius_m,calculator_v_m_per_s,calculator_v_radius_m_per_s`. For the thrown ball the first step's row begins `obj1,Ball,0.0001,1.3552527156068805e-20,0.00147,4.910111705441235e-08`: 14.7 × 0.0001 = 0.00147 m, with the declared ½ × 9.82022 × 0.0001² = 4.91 × 10⁻⁸ m.

### The assumptions

The Assumptions panel (Panels > Assumptions, a tab beside the Guide) lists every assumption the engine and the simulation hold, in a tree by layer: `A0.16  Forward Euler, its error declared`, `A0.29  Every step is checked`, and the rest, each with its statement, and a tooltip naming the code that enforces it and the tests that check it. Help > The tiers gives each tier in a paragraph, and Help > Keyboard and mouse (F1) the shortcuts. The View menu's Calculator ring and curves and Error ranges hide or show the calculator's ring and dashed curves and the range bars and bands, and the Panels menu in the top bar shows or hides each panel.

## 15. Thought experiments on a line: [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE), [A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK), [One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS)

Three scenes put the tier's ideas to work on old puzzles. Each is a preset with its own explainer in the Guide, and each is run here moment by moment.

### [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE)

Load it (`python3 -m viz --preset ACHILLES_AND_THE_TORTOISE`). Achilles at `0 m` moving at `10 m/s`, the tortoise at `100 m` moving at `1 m/s`, stepped every millisecond. Panels > Events lists four of Zeno's places, `Achilles reaches x = 100 m`, `110 m`, `111 m` and `111.1 m`, and `Achilles meets Tortoise   (the scene stops here)`.

At t = 10 s, by hand, Achilles reaches the tortoise's start at 100/10 = 10 s, when the tortoise has crawled 10 m on. The Readings give Achilles at `100 ± 5.7e-11 m` and the tortoise at `110 ± 1.5e-10 m`. The event `Achilles reaches x = 100 m` has the window `9.999 to 10.001 s`, and it is validated.

At t = 11 s, 11.1 s and 11.11 s the Readings give Achilles at `110 ± 7.2e-11 m`, `111 ± 7.3e-11 m` and `111.1 ± 7.3e-11 m`, and the tortoise at `111 ± 1.6e-10 m`, `111.1 ± 1.6e-10 m` and `111.11 ± 1.6e-10 m`. Each of the next places is reached a tenth as long after the last. The windows are `10.999 to 11.001 s`, `11.099 to 11.101 s` and `11.109 to 11.111 s`, each validated.

At t = 11.112 s, by hand, 10 + 1 + 0.1 + … = 10/(1 − 1/10) = 100/9 = 11.1111 s, at 1000/9 = 111.111 m. The status bar: `Stopped when Achilles meets Tortoise; the clock reads 11.112 ± 3.6e-15 s.` The meeting's window is `11.111 to 11.112 s`, holding the calculator's `11.1111111 ± 1.8e-15 s`, `validated`, and Achilles reads `111.12 ± 7.3e-11 m` and the tortoise `111.112 ± 1.6e-10 m`. Zeno's infinite sum has a value, and the clock reaches it in 11 112 steps of 1 ms. The ranges here are rounding alone, about 10⁻¹⁰ m, since with no acceleration Euler's step is the exact motion.

### [A chase on a moving deck](preset:CHASE_ON_A_MOVING_DECK)

Load it (`python3 -m viz --preset CHASE_ON_A_MOVING_DECK`). Five bodies on one line, stepped every 0.01 s: the `Mast` moving at `5 m/s`; on deck a cat at `5 m/s` with `1 m/s^2` and a mouse at `7 m/s`; on the quay a cat at rest with `1 m/s^2` and a mouse at `2 m/s`. Two meeting watches, and the scene stops at 5 s.

At t = 2 s, the Readings give the Mast at `10 ± 9.1e-14 m`, the deck cat at `11.99 ± 0.011 m` (calculator `12 m`), the deck mouse at `14 ± 2.1e-13 m`, the quay cat at `1.99 ± 0.011 m` (calculator `2 ± 1.4e-15 m`) and the quay mouse at `4 ± 5.9e-14 m`. The quay's numbers are the deck's numbers less the mast's 10 m. The ± 0.011 m is Euler's lag, ½ × 1 × 2 × 0.01 = 0.01 m, with its rounding, and it is the same on both cats.

By hand, ½t² = 2t on the quay and 5t + ½t² = 7t on the deck: both cats meet their mice at 4 s, at 8 m and at 28 m. Euler's cats lag by 0.02 m, so both meetings are noticed a step or two late. At 4.01 s the Readings give the quay cat at `8.02 ± 0.021 m` and its mouse at `8.02 ± 1.8e-13 m`, and `Cat on the quay meets Mouse on the quay` is noticed at `4.01 ± 1.8e-15 s`. The deck cat at that moment also reads `28.07 ± 0.021 m` beside its mouse's `28.07 ± 8.7e-13 m`, but the difference of the two larger numbers has not yet changed sign in binary64, and `Cat on deck meets Mouse on deck` is noticed one step on, at `4.02 ± 1.8e-15 s`. Both windows are `3.99 to 4.03 s`, both hold the calculator's `4 s`, and both are validated: the rounding chose the step, and the window covers either.

At t = 5 s, the Mast is at `25 ± 9.3e-13 m`, the deck cat at `37.475 ± 0.026 m` (calculator `37.5 m`), its mouse at `35 m`, the quay cat at `12.475 ± 0.026 m` (calculator `12.5 m`) and its mouse at `10 m`. The chase on the deck is the chase on the quay, carried along at 5 m/s.

### [One meeting on three worlds](preset:ONE_MEETING_ON_THREE_WORLDS)

Load it (`python3 -m viz --preset ONE_MEETING_ON_THREE_WORLDS`). Six bodies, upright: on each of the Earth, the Moon and Jupiter, a ball dropped from `20 m` and one thrown up from `0 m` at `20 m/s`. The Readings give the pulls as `-9.82022335 ± 6e-8`, `-1.62421887 ± 1e-7` and `-24.7865198 ± 0.0084 m/s^2`; Jupiter's wider range comes from the measured figures its pull is built from; its turning and flattening, 1.67 m/s², the program carries apart, as a sourced model error. Three meeting watches, and the scene stops at 1.2 s.

At t = 0.5 s, the Earth's pair reads `18.7749271 ± 0.0025 m` and `8.77492714 ± 0.0025 m`, the Moon's `19.7973787 ± 0.00041 m` and `9.7973787 ± 0.00041 m`, and Jupiter's `16.9078816 ± 0.0073 m` and `6.90788165 ± 0.0073 m`. Each pair is 10 m apart: the gap is 20 − 20t on every world, because a shared acceleration drops out of every relative motion.

At t = 1 s, each pair meets. The Earth's and the Moon's events are noticed at `1 ± 4.5e-16 s` with windows `0.999 to 1.001 s`, Jupiter's at `1.001 ± 4.5e-16 s` with the window `0.998 to 1.002 s`, wider by its pull's range; each holds the calculator's `1 s`, and all three are validated. At t = 1 s both balls of the Earth's pair read `15.0947984 ± 0.005 m`, both of the Moon's `19.1887027 ± 0.00082 m`, and both of Jupiter's `7.61913334 ± 0.017 m`. By hand, 20 − ½g gives 15.0899, 19.1879 and 7.6067 m, the calculator's values.

At the stop, `Stopped at t = 1.2 s; the clock reads 1.2 ± 4.5e-16 s.`, the three pairs have passed through each other: each thrown ball is 4 m above its dropped ball. The program's labelled model errors for the uniform field over each fall are 2 g_R h / R over the 20 m: 6.17 × 10⁻⁵ m/s² on the Earth, 3.74 × 10⁻⁵ m/s² on the Moon and 1.39 × 10⁻⁵ m/s² on Jupiter.

## 16. Historical apparatus: [The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK), [Galileo's folio 107v, in punti](preset:GALILEOS_FOLIO_107V), [A speed in proportion to the distance](preset:SPEED_PROPORTIONAL_TO_DISTANCE), [Leibniz's living force](preset:LEIBNIZ_LIVING_FORCE), [Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER)

Five presets rebuild an old apparatus. Each has its own explainer in the Guide, its figures come from the record it names, and the Evidence panel (Panels > Evidence) sets the run beside the record's figure, with the columns `theory`, `measured`, `prediction`, `measured value ± σ`, `separation`, `least separation` and `verdict (statistical)`.

### [The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK)

Load it (`python3 -m viz --preset PATRIOT_CLOCK`). The scene is drawn in the frame of the Scud, which stands at `0 m`. The clock adds 0.1 s per tick, held in a register of 23 binary places (`clock register 0.1 s places 23`), and the Range gate, where the radar looks for the Scud, drifts back at the Scud's speed, 3750 mph = 1676.4 m/s, times the fraction of a tick the register drops, 2⁻²⁰: the Readings give its velocity as `-0.00159873962 ± 6.6e-19 m/s`. The step is 360 s, a tenth of an hour, and the run stops at 100 h (360000 s).

At t = 1 h, by hand, the register loses 36000 × 0.1 × 2⁻²⁰ = 0.0034332 s, and the gate trails the Scud by 1676.4 × 0.0034332 = 5.7555 m. The Readings give the gate at `-5.75546265 ± 6.3e-15 m`.

At t = 8 h, the gate reads `-46.0437012 ± 3.1e-13 m`.

At the stop, the gate reads `-575.546265 ± 4.7e-11 m`, and the status bar adds the register: `Stopped at t = 360000 s; the clock reads 360000 s; the register reads 359999.6567 s, 0.3433 ± 5e-11 s behind.` By hand, 1676.4 × 0.343323 = 575.55 m.

The Evidence panel sets the GAO's table beside these, at 1, 8, 20, 48, 72 and 100 h. The lags agree with the printed figures, each read to its least count: `0.00343322754 ± 5e-13 s` against `0.0034 ± 2.89e-5 s (least count)`, `1.15σ`, `agrees`; at 100 h `0.343322754 ± 5e-11 s` against `0.3433 ± 2.89e-5 s`, `0.788σ`, `agrees`. The gate shifts, `5.75546265`, `46.0437012`, ... `575.546265 m`, stand beside the report's `7`, `55`, `137`, `330`, `494` and `687 m`, each `undecided`: the report gives these with no uncertainty (`σ unknown`); they run about a fifth above the run's.

### [Galileo's folio 107v, in punti](preset:GALILEOS_FOLIO_107V)

Load it (`python3 -m viz --preset GALILEOS_FOLIO_107V`). A ball rolls from rest on a line at `0.204893949 ± 2.5e-16 m/s^2` and is stepped to 4.4 s. Eight watches each notice one of the folio's eight distances, converted to metres by the preset's scale (from `x = 0.03008 m` to `x = 1.97776 m`), at its own moment, and the run goes on to 4.4 s. The Events panel gives them noticed at `0.543`, `1.093`, `1.655`, `2.198`, `2.751`, `3.308`, `3.856` and `4.395` s, each in a window two steps wide (the first `0.541 to 0.543 s`, the last `4.393 to 4.395 s`), and every one is validated. The moments lie about 0.55 s apart, the beats of Drake's reading.

At t = 1 s, the Readings give the ball at `0.102344527 ± 0.00011 m` at `0.204893949 ± 1.3e-14 m/s`, against the calculator's `0.102446974 ± 2.1e-16 m`. The speed is twice the distance over the time, as the calculator's speed of 0.204894 m/s shows.

At t = 2 s, `0.409583004 ± 0.00021 m` at `0.409787898 ± 6.2e-14 m/s`, against the calculator's `0.409787898 ± 8.4e-16 m`.

At t = 4.4 s, `1.98292266 ± 0.00046 m` at `0.901533375 ± 2.3e-13 m/s`, against the calculator's `1.98337342 ± 4.3e-15 m`. The calculator lies inside the range, at its upper end.

The Evidence panel sets the folio's eight distances, 32, 130, 298, 526, 824, 1192, 1620 and 2104 punti, each read to its least count, `± 0.289`, beside d = k n²/2: n = 1 gives `32.9683083` against `32 ± 0.289`, `3.35σ`, `in tension`; n = 5 gives `824.207706` against `824 ± 0.289`, `0.72σ`, `agrees`; n = 8 gives `2109.97173` against `2104 ± 0.289`, `20.7σ`, `disagrees`. A least count of a third of a punto is tighter than the folio's own scatter. Fitted as d = c nᵇ, the folio's power of the time is `2.01413775 ± 0.00365`, with the σ from the scatter about the fit, since the folio states no uncertainty of its own: the square law's 2 is `3.88σ` from it, `in tension`, and uniform speed's 1 is `278σ` from it, `disagrees`.

### [A speed in proportion to the distance](preset:SPEED_PROPORTIONAL_TO_DISTANCE)

Load it (`python3 -m viz --preset SPEED_PROPORTIONAL_TO_DISTANCE`). Three bodies on a line, stepped to 3 s: Sagredo's ball from rest, Sagredo's ball nudged to 0.001 m, and Galileo's ball, which has `1 m/s^2` of its own. The rule for Sagredo's balls is that the speed is the distance fallen, so `v = x` per second, and the Readings show the nudged ball's x, v and a as one number, `0.001 ± 2.2e-19` in each unit.

The ball from rest stays at `0 m` at every moment, because the rule gives it no speed to begin with.

At t = 1 s, the nudged ball reads `0.00271692393 ± 1.4e-6 m` at `0.00271692393 ± 1.4e-6 m/s`, against the calculator's `0.00271828183 ± 5.6e-16 m`, which is 0.001 e¹. At t = 2 s it reads `0.00738167565 ± 7.4e-6 m`, against `0.0073890561 ± 3.1e-15 m`, which is 0.001 e². At t = 3 s, the stop, it reads `0.0200554512 ± 3.1e-5 m`, against `0.0200855369 ± 7e-15 m`, which is 0.001 e³.

Galileo's ball at the same moments reads `0.4995 ± 0.00051 m` at 1 s, `1.999 ± 0.0011 m` at 2 s and `4.4985 ± 0.0016 m` at 3 s, with speeds of 1, 2 and 3 m/s. Its calculator gives ½ × 1 × 3² = 4.5 m at 3 s.

By hand, a speed proportional to distance doubles the distance in ln 2 / 1 s = 0.6931 s from any start. A ball needs the same time to go from 1 mm to 2 mm as from 2 mm to 4 mm. Salviati's refutation in the Third Day of *Two New Sciences* rests on this doubling time.

### [Leibniz's living force](preset:LEIBNIZ_LIVING_FORCE)

Load it (`python3 -m viz --preset LEIBNIZ_LIVING_FORCE`). Two bodies in a plane, stepped every 0.1 ms on the Earth. A, one pound, starts four feet up at `(0, 1.2192) m`, and B, four pounds, starts one foot up at `(0.5, 0.3048) m`. One pound is 0.45359237 kg and one foot 0.3048 m, so the masses are 0.45359 kg and 1.81437 kg. The run stops when A reaches `y = 0 m`.

Each body starts with m g h = 0.45359 × 9.820223 × 1.2192 = 5.4308 J for A, and 1.81437 × 9.820223 × 0.3048 = 5.4308 J for B. The line above the Readings' table gives the pair as one system: `Mechanical energy 10.8615553 ± 1.3e-7 J`, the sum of the two.

At t = 0.2 s, A reads `(0, 1.02289381 ± 9.9e-5) m` at `(0, -1.96404396 ± 3.6e-8) m/s`, against the calculator's `(0, 1.02279561 ± 5.6e-9) m`. B falls at the same speed. Its x falls too, by 1.5 × 10⁻⁸ m: B stands 0.5 m from the vertical through the Earth's centre that A falls along, and the pull points at that centre, 0.5/6.371 × 10⁶ of the way sideways, `-7.70696043e-7` m/s² along x.

At t = 0.4 s, A reads `(0, 0.433778805 ± 0.0002) m` at `(0, -3.92808816 ± 7.3e-8) m/s`, and B is below the floor, at y `-0.480621421 ± 0.0002` m, since nothing at Tier 0 stops it. B passed `y = 0 m` at `0.2493 ± 5.6e-17 s` (window `0.2491 to 0.2493 s`, calculator `0.249150531 ± 9.3e-9 s`), and A reaches it at `0.4984 ± 1.2e-16 s` (window `0.4983 to 0.4985 s`, calculator `0.498301134 ± 4.3e-8 s`). Both events are validated.

At the stop, `Stopped when A: one pound from four feet reaches y = 0 m; the clock reads 0.4984 ± 1.2e-16 s.`, A reads y `|x| ≤ 0.00049` m at `-4.89439807 ± 9.1e-8 m/s`, and B y `-0.914639551 ± 0.00025` m at about the same speed.

At the floor, A has the speed √(2 × 9.820223 × 1.2192) = 4.8944 m/s, and B has √(2 × 9.820223 × 0.3048) = 2.4472 m/s. Their quantities of motion, m v, are 0.45359 × 4.8944 = 2.2202 kg m/s for A and 1.81437 × 2.4472 = 4.4404 kg m/s for B, which differ. Their living forces, m v², are both 0.45359 × 4.8944² = 10.8616 J and 1.81437 × 2.4472² = 10.8616 J, which agree.

The system line at the stop gives `momentum (-6.969264e-7 ± 1.3e-14, -11.10031 ± 2.1e-7) kg m/s, at the start (0, 0) kg m/s: CHANGED`, already `CHANGED` after the first step, because the planet's pull acts from outside the two bodies; the energy is `kept`. By hand, (0.45359 + 1.81437) × 4.8944 = 11.1 kg m/s, the momentum the pull adds to the pair. The Evidence panel sets 's Gravesande's balls dropped into clay, 1742, beside the two measures: the power of the speed in the effect m vⁿ is `2.00801808 ± 0.0248`, `0.323σ` from living force's 2, `agrees`, and `40.6σ` from the quantity of motion's 1, `disagrees`.

### [Mars Climate Orbiter: pounds read as newtons](preset:MARS_CLIMATE_ORBITER)

Load it (`python3 -m viz --preset MARS_CLIMATE_ORBITER`). Two readings of one set of impulses, in a plane, one above the other. `As flown: the file's figures in lbf s` takes the file's figures in pound-force seconds, and `As navigated: the same figures read as N s` reads the same figures as newton seconds, drawn one metre lower. The run stops at 10 s.

At t = 5 s, the flown body reads x `0.0222366599 ± 4.5e-6` m at `0.00889644323 ± 9.7e-16` m/s, against the calculator's `0.0222411081` m. The navigated body reads x `0.004999 ± 1.1e-6` m at `0.002` m/s, against the calculator's `0.005` m.

At the stop, t = 10 s, the flown body reads x `0.0978519791 ± 8.9e-6` m at `0.0177928865` m/s, and the navigated body `0.021998 ± 2.1e-6` m at `0.004` m/s. The ratio of the two positions, 0.0978520 / 0.021998 = 4.448, is the ratio of the two units. By hand, 1 lbf = 4.4482216 N exactly.

The Evidence panel sets the factor `4.44822162 ± 1.8e-15` beside the report's `4.45`, read to its least count as `4.45 ± 0.00289`: `0.616σ`, `agrees`.

## 17. Alternate universes, bent on a line: [Cruising on a lattice](preset:CRUISING_ON_A_LATTICE), [Zeno's race on a lattice](preset:ZENO_ON_A_LATTICE), [Time run backwards](preset:TIME_RUN_BACKWARDS), [A clock that rounds](preset:CLOCK_THAT_ROUNDS), [A clock without a least count](preset:CLOCK_WITHOUT_A_LEAST_COUNT), [Ranges that miss the truth](preset:RANGES_THAT_MISS)

Six worlds each bend one assumption of our universe, each with a `bend` line in its program. A bent rule shows in purple in the Universe panel (Panels > Universe, a tab beside the Guide, which opens by itself when such a preset loads), in the group of its assumption (A0.2, A0.8, A0.17, A0.44), and the group's row gives our rule beside this universe's. To see our rule, load the preset, press Ours in the group's row before the run begins (a bend is greyed out once the run has begun), and then press Play or Run to stop. The Readings then give our rule's numbers, which the stages set beside the bent world's.

### [Cruising on a lattice](preset:CRUISING_ON_A_LATTICE)

Load it (`python3 -m viz --preset CRUISING_ON_A_LATTICE`). The bent assumption is A0.2, the continuity of space and time (`bend A0.2 0.001 m`): this universe has cells of 1 mm and ticks of 1 ms, so a speed is a whole number of cells a tick. Our universe has no lattice, and a speed is any real number. The two carts are `Fast`, at 10 m/s from 0 m, and `Slow`, at 1 m/s from 0 m. Both speeds are whole numbers of cells a tick (10 cells and 1 cell), so the lattice admits them; `Fast` comes to rest when it reaches 100 m (`rest Fast from w1`).

The run stops when `Slow` reaches 100 m, `Stopped when Slow reaches x = 100 m; the clock reads 100 ± 2.9e-14 s.`, after 100000 steps. The Readings give `Fast` at rest at `100 ± 0.011 m` and `Slow` at `100 ± 5.8e-10 m` against the calculator's `100 ± 2.9e-14 m`. The event `Fast reaches x = 100 m` has the window `9.999 to 10.001 s`, and `Slow reaches x = 100 m` the window `99.999 to 100.001 s`; both are `validated`.

By hand, the arrival times are 100 m / 10 m/s = 10 s and 100 m / 1 m/s = 100 s. Run with Ours, our universe gives the same readings to every printed digit: on speeds the lattice admits, the bent law moves nothing. It shows in what it refuses. Write `v 0.5 m/s` for `Slow` in the program and run it: `error E801: a velocity of ... 0.5 m/s ... is ... 0.5 ... cells a tick, and only whole cells a tick exist (A0.2`. Half a cell a tick has no place on the lattice.

### [Zeno's race on a lattice](preset:ZENO_ON_A_LATTICE)

Load it (`python3 -m viz --preset ZENO_ON_A_LATTICE`). Achilles starts at 0 m at 10 m/s and the tortoise at 100 m at 1 m/s. The bent assumption is again A0.2, with cells of 1 mm. The run stops when they meet, `the clock reads 11.112 ± 3.6e-15 s`, after 11112 steps. Achilles is at `111.12 ± 7.3e-11 m` and the tortoise at `111.112 ± 1.6e-10 m`. The event `Achilles meets Tortoise` has the window `11.111 to 11.112 s`, holding the calculator's `11.1111111 ± 1.8e-15 s`, `validated`.

By hand, in our universe the gap closes at 10 − 1 = 9 m/s from 100 m, so the meeting falls at 100 / 9 = 11.1111 s, and Ours gives the same window. On the lattice the meeting is pinned between two ticks, and the window's width of 0.001 s is the tick: Zeno's endless halving stops at the cell, and the race of section 15 is unchanged.

### [Time run backwards](preset:TIME_RUN_BACKWARDS)

Load it (`python3 -m viz --preset TIME_RUN_BACKWARDS`). The bent assumption is A0.17, which fixes a step as a positive time; this world allows a negative one (`bend A0.17 backward`). The Readings' heading reads `step = -0.001 ± 2.2e-19 s    stop: at t = -2 s`, and the ball starts from the forward run's end, `20.36938 ± 3.6e-15 m` and `0.35956 ± 5.6e-17 m/s`, under the Earth's surface pull, `-9.82022335 ± 6e-8 m/s^2`.

At t = −0.001 s, by hand, the position moves back by 0.35956 × 0.001 m, to 20.36902 m, and the velocity rises by 9.82022 × 0.001 = 0.00982 m/s, to 0.36938 m/s. At the stop, `Stopped at t = -2 s; the clock reads -2 ± 8.9e-16 s.`, the Readings give the ball at `0.01963352 ± 0.0099 m`, with `20.0000067 ± 1.2e-7 m/s`. The calculator's closed form gives `0.00981329668 ± 1.2e-7 m`. The difference, 0.0098202 m, is by hand ½ × 9.82022 × 2 × 0.001 = 0.0098202 m: Euler's lag over a backward run of 2 s. The ball ends 0.0196 m above the origin, and the equations' own answer is 0.0098 m above it.

### [A clock that rounds](preset:CLOCK_THAT_ROUNDS)

Load it (`python3 -m viz --preset CLOCK_THAT_ROUNDS`). The bent assumption is A0.44, the register's rounding of its tick. The register holds a tenth of a second in 23 binary places, and this world rounds to the nearest place where ours cuts toward zero. The scene is drawn from the ground: the Scud runs at `1676.4 ± 6.9e-13 m/s` and the range gate at the speed the register implies, `1676.4004 ± 1.4e-12 m/s`. The run stops at 360000 s, 100 h.

At t = 1 h the Readings give the Scud at `6035040 ± 6.6e-9 m` and the gate at `6035041.44 ± 8.4e-9 m`; at 8 h, `48280320` and `48280331.5 m`; at the stop, `603504000 ± 4.9e-5 m` and `603504144 ± 4.9e-5 m`. The status bar adds the register: `the register reads 360000.0858 s, -0.08583 ± 5e-11 s behind`, the clock 0.0858 s ahead.

By hand, the gate's lead is the speed times the lag, 1676.4 × 0.0858307 = 143.887 m ahead of the Scud, the 144 m between the two readings. Our universe cuts the tick toward zero: its clock lags 0.343323 s and its gate falls 575.546 m behind the Scud at 100 h (section 16). The rounding world's lag is a quarter of ours, on the other side of zero, and its gate still misses the intercept by 143.9 m.

### [A clock without a least count](preset:CLOCK_WITHOUT_A_LEAST_COUNT)

Load it (`python3 -m viz --preset CLOCK_WITHOUT_A_LEAST_COUNT`). The bent assumption is A0.44 set to "exact": the register keeps the tenth of a second as the real number it is. The run stops at 100 h. The Scud and the gate both read `603504000 ± 4.9e-5 m`, both at `1676.4` m/s, and the status bar gives `the register reads 360000 ± 1.2e-10 s, 0 s behind`, so the gate never falls behind.

By hand, 1676.4 × 360000 = 603 504 000 m, with no lag term. Our universe's 575.546 m is the price of the 23 places: 0.1 × 2⁻²⁰ = 9.54 × 10⁻⁸ s cut from each of 3.6 million ticks, 0.3433 s in all.

### [Ranges that miss the truth](preset:RANGES_THAT_MISS)

Load it (`python3 -m viz --preset RANGES_THAT_MISS`). The bent assumption is A0.8, the outward rounding of every range (`bend A0.8 off`). Without it, a range's ends are where the floating-point arithmetic put them. The run has one body at 0 m moving at 1 m/s, stepped by 0.1 s and stopped at 1.3 s after 13 steps.

The bent run reads `1.3 ± 2.3e-16 m`. The float 1.3 is 1.3000000000000000444, 4.4 × 10⁻¹⁷ above the exact 1.3, so the bent range [1.3, 1.3000000000000003] lies above the exact answer and does not hold it. With Ours, the ends rounded outward, it reads `1.3 ± 8.9e-16 m`, a range that holds 1.3. The bent range is 3.9 times narrower, and it is wrong.

Play on past the stop in this world and the run is refused at 1.8 s, the status bar beginning `Validation failed:` and naming `Body at t = 1.8 ± 2.7e-16 s: simulated x = 1.8 ± 7.2e-16 m, v = 1 m/s; calculator x = 1.8 ± 2.7e-16 m, v = 1 m/s: the declared error ranges do not overlap`. Our universe runs to 1.8 s with the two ranges overlapping (`1.8 ± 1.8e-15 m` against `1.8 ± 4.5e-16 m`), so the refusal falls on a motion that is correct.

## 18. Speeds, meetings and finishes: [Cruising at five speeds](preset:CRUISING_SWEEP), [Two cars that may have met](preset:TWO_CARS_THAT_MAY_HAVE_MET), [The meeting of two ranges](preset:MEETING_OF_RANGES), [A chase at equal speeds](preset:CHASE_AT_EQUAL_SPEEDS), [Zeno's race at four speed ratios](preset:ZENO_SPEED_RATIOS), [The tortoise speeds up](preset:TORTOISE_SPEEDS_UP), [A timed finish](preset:TIMED_FINISH)

Seven presets, each about bodies that move at constant speeds, or at a speed that changes steadily, and when they reach a place or one another. Each loads with its ranges in place: a speed written as `hull(2.95 m/s, 3.05 m/s)` in the program is the range [2.95, 3.05] m/s, and the Readings print it as `3 ± 0.051 m/s`. Each preset is our universe's law, so no bend needs undoing.

### [Cruising at five speeds](preset:CRUISING_SWEEP)

Load it (`python3 -m viz --preset CRUISING_SWEEP`). Five carts start at 0 m with speeds 2, 5, 10, 20 and 40 m/s, and the step is 0.01 s. Each cart has a watch for its arrival at 100 m, each but the slowest comes to rest there (`rest "Cart 5 m/s" from w2`, and so on), and the scene stops at the slowest's arrival, `Cart 2 m/s reaches x = 100 m`. Press Play, or Run to stop, and watch the view: the 40 m/s cart reaches the 100 m mark first, and the 2 m/s cart last.

The run stops at `50.01 ± 1.5e-14 s`, after 5001 steps. At the stop the 2 m/s cart reads `100.02 ± 3e-11 m`, a step past the mark, and the others stand at rest at 100 m, each with the range of the step that carried it there: `100 ± 0.051 m` (5 m/s), `100 ± 0.11 m` (10 m/s), `100 ± 0.21 m` (20 m/s) and `100 ± 0.41 m` (40 m/s). Each calculator agrees within its range.

Panels > Events gives the five arrivals, each validated: noticed at `50.01`, `20.01`, `10.01`, `5` and `2.5` s, in the windows `49.99 to 50.01 s`, `19.99 to 20.01 s`, `9.99 to 10.01 s`, `4.99 to 5.01 s` and `2.49 to 2.51 s`, the calculator's `50 s`, `20 s`, `10 s`, `5 s` and `2.5 s` in each. By hand, each time is 100 m / v. Doubling the speed halves the time, and the product of speed and time stays at 100 m.

### [Two cars that may have met](preset:TWO_CARS_THAT_MAY_HAVE_MET)

Load it (`python3 -m viz --preset TWO_CARS_THAT_MAY_HAVE_MET`). `Car ahead` starts at 5 m and `Car behind` at 0 m, both at `3 ± 0.051 m/s`. The step is 0.01 s, and the scene stops at 80 s. The meeting watch `Car behind meets Car ahead` is set before the run.

The watch cannot be answered. The velocity between the two cars is `0 ± 0.1 m/s`, which may be zero within its range (A0.11), so the ranges cannot decide whether the gap closes, and the calculator refuses to give a meeting moment. The refusal is written to the terminal the sandbox was started from, `the calculator cannot answer Watch('meeting', ...): the velocity Quantity(0.0, m/s, radius=0.10000000000000053) may be zero within its error range (A0.11)`; the window itself shows only that no event comes. The run goes on to the stop regardless, `Stopped at t = 80 s; the clock reads 80 ± 2.9e-14 s.`, and the Readings give `Car ahead` at `245 ± 4.1 m` and `Car behind` at `240 ± 4.1 m`, each at `3 ± 0.051 m/s`. By hand, the gap is 5 m at every moment, and each position's range is 80 s times its speed's range, 4 m, with the rounding.

The calculator gives the same `245 ± 4.1 m` and `240 ± 4.1 m`. The two ranges overlap by 3.2 m, so the cars may stand at one place, and the meeting stays undecided: two ranges that overlap keep a meeting undecided until the gap's own range excludes zero or holds only zero.

### [The meeting of two ranges](preset:MEETING_OF_RANGES)

Load it (`python3 -m viz --preset MEETING_OF_RANGES`). Achilles starts at 0 m at `10 ± 0.11 m/s`, and the tortoise at `100 ± 0.5 m` at `1 ± 0.051 m/s`. The step is 0.001 s, and the scene stops when they meet.

The run stops at `11.112 ± 3.6e-15 s`, after 11112 steps. Achilles is at `111.12 ± 1.2 m` and the tortoise at `111.112 ± 1.1 m`. The event `Achilles meets Tortoise` has the window `10.874 to 11.356 s`, around the calculator's `11.1111111 ± 0.25 s`, and is `validated`.

By hand, the gap of 100 ± 0.5 m closes at 9 ± 0.15 m/s, so the meeting is at 100 / 9 = 11.111 s, its range set by the ranges of the gap and of the speeds: about ± 0.25 s. The window is about half a second wide because each range carries its own error into the meeting moment. Compare this with Zeno's race at four speed ratios below, whose speeds carry only the rounding of binary arithmetic and whose meetings have windows of a step.

### [A chase at equal speeds](preset:CHASE_AT_EQUAL_SPEEDS)

Load it (`python3 -m viz --preset CHASE_AT_EQUAL_SPEEDS`). Achilles starts at 0 m and the tortoise at 100 m, both at `10 m/s`. The step is 0.01 s, and the scene stops at 30 s.

The gap is 100 m at every moment, since both bodies move at 10 m/s. At the stop, `Stopped at t = 30 s; the clock reads 30 ± 7.2e-15 s.`, the Readings give Achilles at `300 ± 4.6e-11 m` and the tortoise at `400 ± 8.2e-11 m`, and the calculator agrees with each. The Events table is empty: the meeting watch has no moment, because the gap never closes. By hand, the tortoise is 100 m ahead at every time, 400 m − 300 m.

### [Zeno's race at four speed ratios](preset:ZENO_SPEED_RATIOS)

Load it (`python3 -m viz --preset ZENO_SPEED_RATIOS`). Achilles starts at 0 m at 10 m/s, and four tortoises start at 100 m at 5, 2, 1 and 0.1 m/s, named by their ratio to his speed, `Tortoise r=0.5` to `Tortoise r=0.01`. The step is 0.001 s, and the scene stops at 21 s. Each tortoise has its own meeting watch.

The four meetings, each validated, are noticed at `20`, `12.5`, `11.112` and `10.102` s, in the windows `19.999 to 20.001 s`, `12.499 to 12.501 s`, `11.111 to 11.112 s` and `10.101 to 10.102 s`. By hand, each meeting is at 100 / (10 − v) s: 100 / 5 = 20 s, 100 / 8 = 12.5 s, 100 / 9 = 11.111 s and 100 / 9.9 = 10.101 s, the calculator's figures. The meeting falls toward 10 s as the tortoise's speed falls toward 0.

At 21 s the Readings give Achilles at `210 ± 2.6e-10 m`, the 5 m/s tortoise at `205 ± 5.2e-10 m`, the 2 m/s at `142 ± 2e-10 m`, the 1 m/s at `121 ± 3e-10 m` and the 0.1 m/s at `102.1 ± 3e-10 m`. By hand, the 0.1 m/s tortoise is at 100 + 0.1 × 21 = 102.1 m.

### [The tortoise speeds up](preset:TORTOISE_SPEEDS_UP)

Load it (`python3 -m viz --preset TORTOISE_SPEEDS_UP`). Achilles starts at 0 m at 10 m/s, and the tortoise at 100 m at 1 m/s, gaining `0.1 ± 1.4e-17 m/s^2`. The step is 0.001 s, and the scene stops at 200 s. With one body accelerating, the gap's equation is a quadratic.

The Events table gives two meetings of the one watch, numbered `1` and `2`, both validated: noticed at `11.898 ± 3.6e-15 s` (window `11.897 to 11.898 s`, calculator `11.8975032 ± 5.4e-15 s`) and at `168.104 ± 5.7e-14 s` (window `168.102 to 168.105 s`, calculator `168.102497 ± 8.6e-14 s`). By hand, the tortoise is at x = 100 + t + 0.05 t² and Achilles at 10 t. Equal positions give 0.05 t² − 9 t + 100 = 0, with roots t = (9 ± √61) / 0.1 = 11.8975 s and 168.1025 s. Achilles reaches the tortoise at 11.8975 s. The tortoise then speeds past 10 m/s at 90 s, pulls ahead, and passes Achilles at 168.1025 s.

At the stop the Readings give Achilles at `2000 ± 3e-8 m` and the tortoise at `2299.99 ± 0.011 m`, at `21 ± 3.6e-10 m/s`. By hand, the tortoise is at 100 + 200 + 0.05 × 200² = 2300 m with v = 1 + 0.1 × 200 = 21 m/s.

### [A timed finish](preset:TIMED_FINISH)

Load it (`python3 -m viz --preset TIMED_FINISH`). Runner `A` starts at `10 ± 0.0051 m/s` and runner `B` at `10.03 ± 0.0051 m/s` (`hull(9.995 m/s, 10.005 m/s)` and `hull(10.025 m/s, 10.035 m/s)`), both from 0 m. The step is 0.01 s, and the scene stops when A reaches 100 m: `Stopped when A reaches x = 100 m; the clock reads 10.01 ± 3.6e-15 s.`, after 1001 steps.

At the stop, `A` is at `100.1 ± 0.051 m` and `B` at `100.4003 ± 0.051 m`. The Events table gives `A reaches x = 100 m` with the window `9.99 to 10.01 s` and the calculator's `10 ± 0.0051 s`, and `B reaches x = 100 m` with the window `9.96 to 9.98 s` and the calculator's `9.97008973 ± 0.005 s`, both validated. By hand, the finish times are 100 / 10 = 10 s and 100 / 10.03 = 9.970 s, each uncertain by 100 m × 0.005 m/s / v² = 0.005 s. The two windows, each two steps wide, are 0.01 s apart and do not overlap: the step of 0.01 s and the speeds' ranges still tell the finishes apart, and B finishes first.

## 19. Ranges in motion and a folio's roots: [A range in motion](preset:RANGE_IN_MOTION), [Range by its input](preset:RANGE_BY_ITS_INPUT), [Galileo's own roots on folio 116v](preset:GALILEOS_TRUNCATED_ROOTS)

Three presets whose starting values are ranges. Each range is carried through the motion by the engine, and the readings give the value and the radius at each moment. The step is `0.001 s` in each.

### [A range in motion](preset:RANGE_IN_MOTION)

Load it (`python3 -m viz --preset RANGE_IN_MOTION`). The program gives the cart its place as `0.0 m +- 0.01 m`, its speed as `3.0 m/s +- 0.05 m/s` and its acceleration as `hull(1.9 m/s^2, 2.1 m/s^2)`. The Readings print the place as `|x| ≤ 0.011 m`, the speed as `3 ± 0.051 m/s` and the acceleration as `2 ± 0.11 m/s^2`. The run stops at 5 s: `Stopped at t = 5 s; the clock reads 5 ± 1.8e-15 s.`

At 5 s the Readings give the cart at `39.995 ± 1.6 m` and `13 ± 0.56 m/s`, and the calculator at `40 ± 1.6 m`. By hand, the centre of the place is 3 × 5 + ½ × 2 × 5² = 40 m, and the centre of the speed is 3 + 2 × 5 = 13 m/s. The radius of the speed is 0.05 + 5 × 0.1 = 0.55 m/s, which the run rounds outward to 0.56 m/s. The radius of the place is 0.01 + 5 × 0.05 + ½ × 5² × 0.1 = 1.51 m, which the run rounds outward to 1.6 m.

The lesson is the one the preset names: the range of the acceleration reaches the place through the square of the time. Over 5 s a 0.1 m/s² range in the acceleration moves the place by up to 0.1 × 5² / 2 = 1.25 m, and that is the largest part of the 1.6 m.

### [Range by its input](preset:RANGE_BY_ITS_INPUT)

Load it (`python3 -m viz --preset RANGE_BY_ITS_INPUT`). Four carts start with the same place and speed as the cart above, and their accelerations are 2 m/s² with ranges of 0, 0.05, 0.1 and 0.2 m/s², which the Readings print `2 m/s^2`, `2 ± 0.051 m/s^2`, `2 ± 0.11 m/s^2` and `2 ± 0.21 m/s^2`: the carts are named `Cart, a +-0`, `Cart, a +-0.05`, `Cart, a +-0.1` and `Cart, a +-0.2`. The run stops at `t = 5 s`.

At 5 s the readings give the place `39.995 ± 0.27 m`, `± 0.9 m`, `± 1.6 m` and `± 2.8 m`, in the order of the carts. The speeds are `13 ± 0.051 m/s`, `± 0.31 m/s`, `± 0.56 m/s` and `± 1.1 m/s`. The calculator gives the same radii to the printed rounding, `40 ± 0.27 m`, `40 ± 0.89 m`, `40 ± 1.6 m` and `40 ± 2.8 m`.

By hand, the place's radius is 0.01 + 5 × 0.05 + 12.5 × Δa, where Δa is the acceleration's range, and 12.5 = 5² / 2. For Δa = 0 that is 0.26 m, for 0.05 it is 0.885 m, for 0.1 it is 1.51 m and for 0.2 it is 2.76 m. Each is the printed radius after the outward rounding. The radius grows in step with the range of the input, and a range of 0.2 m/s² makes a place of 2.8 m uncertain at 5 s.

### [Galileo's own roots on folio 116v](preset:GALILEOS_TRUNCATED_ROOTS)

Load it (`python3 -m viz --preset GALILEOS_TRUNCATED_ROOTS`). Five bodies at rest, one for each of the five roots Galileo wrote on folio 116v: 1306, 1329, 1460, 1131 and 1159 punti. Each body's place is the range [n, n + 1) punti, with the punto between 0.94 mm and 29/30 mm = 0.96667 mm (the dataset's two readings): the program writes `x hull(1306 * 0.00094 m, 1307 * 0.000966666666666667 m)`. The step is 0.001 s, and the scene stops at once, `Stopped at t = 0.001 s; the clock reads 0.001 ± 2.2e-19 s.`: the bodies are a record, and no motion is needed.

The Readings give the five places as `1.24553667 ± 0.018 m` (1306 punti), `1.26746333 ± 0.019 m` (1329), `1.39235 ± 0.02 m` (1460), `1.07870333 ± 0.016 m` (1131) and `1.10539667 ± 0.016 m` (1159), each at `0 m/s`. The calculator agrees with each.

By hand, the interval of 1306 punti runs from 1306 × 0.94 mm = 1.22764 m to 1307 × 0.96667 mm = 1.26343 m. Its midpoint is 1.24554 m and its radius 0.01790 m, which the Readings print as `1.24553667 ± 0.018 m`. The root's exact value, 1306.39 punti, lies inside. The five intervals show what Galileo's roots are: a written whole number of punti, and a range of about 0.018 m that the punto's own uncertainty sets.

## 20. Galileo's ship: [Galileo's cabin: the jump fore and aft](preset:GALILEOS_SHIP_CABIN), [The deck jump at five ship speeds](preset:DECK_SPEED_SWEEP), [A ship that flutters](preset:SHIP_THAT_FLUTTERS)

Galileo's ship in the Second Day of the *Dialogue*: a ship moves at a steady speed, a mark sits on its deck, and two jumpers leap along the deck, one forward and one aft. The question is whether the jumps differ for a man in the cabin and for a man on the shore. Each preset is a ship in our universe, with no bend. The Readings of every body are at 0.8 s, and the step is `0.001 s`. Each body's place is measured from the shore, where the ship's origin is at 0 m at t = 0.

### [Galileo's cabin: the jump fore and aft](preset:GALILEOS_SHIP_CABIN)

Load it (`python3 -m viz --preset GALILEOS_SHIP_CABIN`). The mark on the deck moves at `5 m/s`, the forward jumper at `7 m/s` and the aft jumper at `3 m/s`; each jumper's speed is the deck's 5 m/s plus or minus 2 m/s. The run stops at 0.8 s: `Stopped at t = 0.8 s; the clock reads 0.8 ± 2.3e-16 s.`

The Readings give the forward jumper at `5.6 ± 2.4e-13 m`, the aft jumper at `2.4 ± 8.4e-14 m` and the mark at `4 ± 2.3e-13 m`. The calculator agrees with each. By hand, 7 × 0.8 = 5.6 m, 3 × 0.8 = 2.4 m and 5 × 0.8 = 4 m.

The two jumps are equal on the deck: the forward jumper stands 5.6 − 4 = 1.6 m ahead of the mark, and the aft jumper 2.4 − 4 = −1.6 m, 1.6 m behind it. From the shore, the forward jump is 5.6 m and the aft jump is 2.4 m, and they are unequal. The same two jumps measured in the two frames differ, and the deck frame is the one in which they are equal.

### [The deck jump at five ship speeds](preset:DECK_SPEED_SWEEP)

Load it (`python3 -m viz --preset DECK_SPEED_SWEEP`). Five ships, at 0, 2, 5, 10 and 20 m/s, each carry a mark and two jumpers at 2 m/s forward and 2 m/s aft of the deck: the forward jumper's speed is the ship's plus 2 m/s, and the aft jumper's is the ship's minus 2 m/s. The run stops at `t = 0.8 s`, and the Readings give fifteen bodies, three to a ship.

The marks stand at `0`, `1.6`, `4`, `8` and `16 m`, which is the ship's speed times 0.8 s. The forward jumpers stand at `1.6`, `3.2`, `5.6`, `9.6` and `17.6 m`. The aft jumper of the 0 m/s ship stands at `-1.6 m`, and the aft jumper of the 2 m/s ship at `0 m`; the calculator agrees with each to the printed range.

By hand, the forward jumper's place from the shore is (ship speed + 2) × 0.8 s, and the aft jumper's is (ship speed − 2) × 0.8 s. The deck jumps are the same for every ship: 1.6 m forward and 1.6 m aft, since the jumpers' 2 m/s is measured on the deck. The shore jumps change with the ship: the forward jumper's displacement from the shore is 1.6 m at 0 m/s and 17.6 m at 20 m/s.

### [A ship that flutters](preset:SHIP_THAT_FLUTTERS)

Load it (`python3 -m viz --preset SHIP_THAT_FLUTTERS`). The cabin of the first stage, with the deck accelerating at `0.5 m/s^2` from its 5 m/s. The run stops at `t = 0.8 s`.

The mark reads `4.1598 ± 0.00021 m` at `5.4 ± 7.2e-13 m/s`, and the calculator `4.16 ± 1.8e-15 m`. By hand, the mark is at 5 × 0.8 + ½ × 0.5 × 0.8² = 4.16 m, and its speed is 5 + 0.5 × 0.8 = 5.4 m/s. The jumpers are unchanged from the cabin, at `5.6 m` and `2.4 m`, since they carry their own speeds.

The deck jumps are no longer equal. The forward jumper is 5.6 − 4.1598 = 1.4402 m ahead of the mark, and the aft jumper is 2.4 − 4.1598 = −1.7598 m behind it. Their sum is −0.3196 m, and by hand −a t² = −0.5 × 0.8² = −0.32 m, the sum the preset names. The sum is the deck's extra displacement, ½ a t² = 0.16 m, counted twice and with the sign reversed, so it vanishes when the deck's acceleration vanishes.

## 21. Galileo's plane, the Third Day: [Galileo's inclined plane, the Third Day](preset:GALILEOS_INCLINED_PLANE)

In the Third Day of *Two New Sciences* Salviati describes the plank: a channel of about 12 cubits, one end raised by one or two cubits, and a bronze ball rolling down it. The ball slows the fall enough to time it, and the record gives the times of the distances. This preset builds that apparatus and Drake's plane of folio 107v together. Each pull along the plank is the Earth's surface pull times the slope, `sin(theta) = lift / length`.

### [Galileo's inclined plane, the Third Day](preset:GALILEOS_INCLINED_PLANE)

Load it (`python3 -m viz --preset GALILEOS_INCLINED_PLANE`). Three balls start at rest at 0 m. `Ball, plank lifted 1 cubit` and `Ball, plank lifted 2 cubits` are on the Third Day's plank of 12 cubits, with slopes 1/12 and 2/12. `Ball, folio 107v's plane (60 in 2100 punti)` is on Drake's plane, with slope 60/2100. The Readings give their accelerations as `0.818351946 ± 5e-9`, `1.63670389 ± 9.9e-9` and `0.28057781 ± 1.7e-9 m/s^2`. Each ball on the plank has watches at the quarter, half, two thirds, three quarters and whole of the plank, and the folio's ball a watch at each of the folio's eight distances; the 2-cubit ball comes to rest at the plank's end, and the folio's ball at its last distance (`rest ... from w10`, `from w18`). The step is 0.001 s, and the run stops when the 1-cubit ball reaches the end, 6.8052 m.

The run stops with `Stopped when Ball, plank lifted 1 cubit reaches x = 6.8052 m; the clock reads 4.079 ± 1.8e-15 s.`, after 4079 steps. The Readings give the 1-cubit ball at `6.80629942 ± 0.0017 m` with `3.33805759 ± 2.1e-8 m/s`, against the calculator's `6.80796845 ± 4.1e-8 m`; the 2-cubit ball at rest at the end, `6.8057945 ± 0.21 m`, and the folio's ball at rest at `2.00567463 ± 0.03 m`, the ranges those of the cubit and the punto the ends are measured in.

By hand, the 1-cubit slope gives a = 9.82022 / 12 = 0.818352 m/s². At 4.079 s, ½ × 0.818352 × 4.079² = 6.80797 m and the speed is 0.818352 × 4.079 = 3.33806 m/s. The ball reaches the end at √(2 × 6.8052 / 0.818352) = 4.07817 s. The 2-cubit ball has twice the acceleration, 1.63670 m/s², and reaches the end at 2.88370 s. The folio's plane has a = 9.82022 × 60 / 2100 = 0.280578 m/s².

Panels > Events holds the watches, each validated, their windows wide because the plank's lengths carry the cubit's range: the calculator gives the 1-cubit ball's whole run as `4.07817056 ± 0.19 s`. The 1-cubit ball reaches its quarter, 1.7013 m, at `2.04 ± 8.9e-16 s` (window `2.009 to 2.07 s`, calculator `2.03908528 ± 0.091 s`), its half, 3.4026 m, at `2.885 ± 8.9e-16 s`, and its whole at `4.079 ± 1.8e-15 s` (window `4.018 to 4.139 s`). The quarter takes 2.03909 / 4.07817 = 0.500 of the whole, the Third Day's "one half" of the quarter's time. The 2-cubit ball reaches the whole at `2.885 ± 8.9e-16 s` (calculator `2.88370206 ± 0.13 s`), and 4.07817 / 2.88370 = 1.41421, the square root of two: doubling the slope divides the time by √2.

The folio's ball passes its eight distances at `0.467`, `0.941`, `1.424`, `1.892`, `2.367`, `2.847`, `3.319` and `3.782` s, the calculator's moments 0.466322, 0.939902, 1.423046, 1.890617, 2.366325, 2.846091, 3.317938 and 3.781234 s. Divided by the distance's number 1 to 8, these are 0.4663, 0.4700, 0.4743, 0.4727, 0.4733, 0.4743, 0.4740 and 0.4727 s. The equal times of the folio's table are the times the plank gives, to a part in a hundred.

The Evidence panel is meant to set the folio's eight distances beside the law of squares and the plank's implied beat beside Drake's 0.55 s. At the stop it reads `The evidence could not be read: 0.0628777 ± 0.00088 m divided by exactly zero.`: one of its rows divides by a speed or a time that the rests have set to zero. Folio 107v's own evidence is read in section 16.

The program carries its model error for the uniform field over the plank, `uniform_field_model_error(1 m, earth)`, the first omitted term 2 g_R Δh / R, which by hand is 2 × 9.82 × 1 m / 6.37 × 10⁶ m = 3.08 × 10⁻⁶ m/s².

## 22. The limit: a thrown ball

A ball thrown at 20 m/s and 45° up from level ground lands 40.8 m away: R = v² sin 2θ / g = 400/9.8 = 40.816 m with g taken as 9.8 m/s², and 400/9.82022 = 40.732 m on the Earth's surface pull. Where is it as it flies? Two numbers at once: how far along, and how high. Tier 0 has one number per body.

Build the two motions side by side in the sandbox. File > New scene > A line, 1 axis, step `0.001`; with Add in the Body panel, add a body named `Along` with velocity `14.142135624` (20 cos 45°) and no acceleration, and a body named `Up` with the same velocity and acceleration `-9.8`; add the watch `Up reaches x = 0 m` and stop at it. Run to stop: `Stopped when Up reaches x = 0 m; the clock reads 2.888 ± 8.9e-16 s.` The event is noticed at `2.888 ± 8.9e-16 s`, window `2.886 to 2.889 s`, calculator `2.88615013 ± 1.8e-15 s`, `validated`, and `Along` reads `40.8424877 ± 8.8e-12 m`. By hand, 2 × 14.1421/9.8 = 2.886150 s, and Along's place then is 14.1421 × 2.886150 = 40.816 m; at 2.888 s it is 14.1421 × 2.888 = 40.842 m. That is Galileo's independence of the horizontal and the vertical, and Tier 0 runs it. But no one body is the ball: nothing holds its position, nothing can say how far it is from the thrower, and nothing moves it as one thing.

`tests/test_tier0_thrown_ball.py` asks Tier 0 for the ball as one object and fails in Tier 0's vocabulary: a `Particle1D` refuses a position that is a pair of lengths. It is marked as an expected failure, strictly. Run it:

```
python3 -m pytest tests/test_tier0_thrown_ball.py -rx
XFAIL tests/test_tier0_thrown_ball.py::test_a_ball_thrown_at_20m_per_s_45_degrees_up_lands_40_8m_away - Tier 0's position is one number on one line: a thrown ball needs two at once
```

### Next

[Tier 1](tier1.md) gives each body a position, a velocity and an acceleration that are vectors, in a plane of two axes or a space of three, and launches that ball as one body. The physics of this tier, its derivations and its assumptions are argued in `docs/notes/tier_notes/tier0.md`; each preset's own page is its explainer, in `simulation/presets/explainers/`.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 1 (units, dimensions) and Lecture 2 (kinematics, motion under a constant acceleration); MIT 18.03 Spring 2010 (Mattuck), Lecture 2, "Euler's Numerical Method for y'=f(x,y)" (the first-order error of forward Euler); Galileo, *Two New Sciences* (1638), Third Day, Theorem II, Proposition II and its Corollary I; as cited in `docs/notes/tier_notes/tier0.md`.
