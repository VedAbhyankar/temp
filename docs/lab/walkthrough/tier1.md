# Tier 1 in the sandbox: motion in a plane and in space

Tier 0 ended with a ball thrown at 20 m/s and 45° up from level ground. It lands 40.8 m away, and Tier 0 could run its motion only as two bodies on two lines, one for along and one for up, neither of them the ball. Tier 1 gives each body a position, a velocity and an acceleration that are vectors, in a scene of two axes (x along, y up) or three (z across), and launches that ball as one body. This walkthrough takes the eighteen Tier 1 presets in an order where each builds on the last: the launch itself, the independence of the axes, the shape of the path, targets, accelerations along no axis, a change of acceleration mid-flight, relative motion, and last the third axis. It then builds a launch by hand and ends with what Tier 1 cannot do. At every moment that matters it sets the number worked by hand beside the number the sandbox prints. The physics is argued in `docs/notes/tier_notes/tier1.md`; each preset's explainer gives its own moments in more detail.

## Terms

The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md` and used here as there: *the sandbox*, a preset and *its explainer*, *the simulation*, a step and *dt*, *the calculator*, a range and *agrees*, *the declared error*, *a watch*, an event and *its window*, validated. Every Tier 1 body is still *a body without a mass*: its acceleration is given directly. Tier 1 adds these. *A vector* is one number per axis, each with its own range; each of those numbers is *a component*, written x and y for a position, v_x and v_y for a velocity, a_x and a_y for an acceleration. *A plane* is a scene of two axes and a solid scene one of three. *Relative motion* is one body's velocity and position less another's: the first body as the second sees it.

## Reading the numbers

Text in `code` is copied from the sandbox, exactly as it prints it, read from a run of the preset at the moment named; numbers outside code are worked by hand. A vector is written component by component, each component with its range: `(7.07106781 ± 1e-13, 5.84851781 ± 0.0025) m`. The Readings give each component to 9 significant digits and its radius to 2; the Inspector's readout gives 12 digits; the Events table gives the moment noticed and the window to 7 digits and the calculator's moment to 9; the line beneath it gives each body's ranges over the window to 8 digits, axis by axis; the Relative motion tab gives 12 digits.

## The path

1. A ball as one body in a plane: [Ball launched at 45 degrees](preset:LAUNCH_45)
2. The axes are independent: [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED), [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE)
3. The shape of the path: [Galileo's semi-parabola](preset:SEMI_PARABOLA), [Angles that land together](preset:COMPLEMENTARY_ANGLES)
4. A launch from a height: [Thrown from a cliff](preset:CLIFF_LAUNCH)
5. A target at a given x, and a watch along x: [Thrown at a wall](preset:THROWN_AT_A_WALL), [The monkey and the hunter](preset:MONKEY_AND_HUNTER)
6. Accelerations along no axis: [Galileo's chords](preset:GALILEOS_CHORDS), [Acceleration at a slant](preset:SLANTED_ACCELERATION)
7. A change of acceleration mid-flight: [A sideways burn](preset:SIDEWAYS_BURN)
8. Velocities that add, and the Relative motion tab: [Crossing a river](preset:RIVER_CROSSING), [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Rain seen from a moving car](preset:RAIN_AND_CAR), [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART), [Ships passing](preset:PASSING_SHIPS)
9. A third axis, and the solid view: [A kick turned to the side](preset:KICK_TO_THE_SIDE), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND)
10. A launch built by hand, and the pointer
11. Galileo's ship, put on rails: [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN), [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN), [One ball, two trains](preset:ONE_BALL_TWO_TRAINS)
12. The limit: one push, a cart and a car

## 1. A ball as one body in a plane: [Ball launched at 45 degrees](preset:LAUNCH_45)

### Load it

In the Presets panel highlight Tier 1: Ball launched at 45 degrees and press Load (replaces the current scene), or start the sandbox on it with `python3 -m viz --preset LAUNCH_45`. The status bar says `Loaded Ball launched at 45 degrees.` and the title becomes `Physics engine sandbox: Tier 1, vector kinematics: Ball launched at 45 degrees`. This is the spec's first Tier 1 scenario.

### What is on screen

The track of Tier 0 gives way to the plane, titled `x (m) along, y (m) up: one scale on both axes`, so a circle stays a circle and an angle drawn is the angle meant. The ground, y = 0, is a solid line labelled `ground, y = 0: nothing stops a body here`. The ball sits at the origin with its velocity arrow, and with the ball selected a caption under the title reads `Ball: x = 0 m, y = 0 m;  v_x = 14.142 m/s, v_y = 14.142 m/s, speed 20 m/s`. A watch on y is drawn as a level dashed line, labelled with its question. The Readings table now gives every vector component by component:

| Body | position (x, y) | velocity (v_x, v_y) | acceleration (a_x, a_y) | calculator (x, y) | agrees | speed \|v\| |
|---|---|---|---|---|---|---|
| Ball | `(0, 0) m` | `(14.1421356 ± 5.1e-15, 14.1421356 ± 5.3e-15) m/s` | `(0, -9.8 ± 8.9e-16) m/s^2` | `(0, 0) m` | `yes` | `20 ± 1.7e-14 m/s` |

The table has a column for the calculator's velocity too, and the lengths of all three vectors, `length |x|`, `speed |v|` and `length |a|`. By hand, the preset gives the velocity as `polar(20 m/s, 45°)`, (20 cos 45°, 20 sin 45°) = (14.1421356, 14.1421356) m/s. The engine sums sin and cos from their series with proven ranges (A1.8), which is where the ± 5.1e-15 and ± 5.3e-15 come from. The length is √(2 × 14.1421356²) = √400 = 20 m/s. Select the ball and the Inspector's readout lists each component on a row of its own, `v_x` `14.1421356237 ± 5.1e-15 m/s` and `v_y` `14.1421356237 ± 5.3e-15 m/s`, then `speed |v|` `20 ± 1.7e-14 m/s`, the calculator's position and velocity, and the telemetry the body reports. The Watches panel lists `Ball reaches v_y = 0 m/s` and `Ball reaches y = 0 m   (the scene stops here)`: in a plane every question names its axis (A1.15).

### One step

Press Step. Forward Euler steps each axis on its own (A1.5), as Tier 0 steps one line. Along x there is no acceleration: x ← 0 + 14.1421356 × 0.001 = 0.0141421356 m, and the step is the exact motion. Up, y ← 0 + 14.1421356 × 0.001 = 0.0141421356 m and v_y ← 14.1421356 − 9.8 × 0.001 = 14.1323356 m/s, while the true height is 0.0141421356 − 4.9 × 0.001² = 0.0141372356 m. Euler declares the gap, ½ × 9.8 × 0.001² = 4.9 × 10⁻⁶ m, on y alone (A1.7). The sandbox: position `(0.0141421356 ± 7.2e-18, 0.0141421356 ± 4.9e-6) m`, velocity `(14.1421356 ± 5.1e-15, 14.1323356 ± 5.6e-15) m/s`, calculator `(0.0141421356 ± 7.2e-18, 0.0141372356 ± 7.8e-18) m`. The x range is rounding alone.

At t = 0.5 s, press Play, or step on to 0.5 s. By hand, x = 14.1421356 × 0.5 = 7.0710678 m and y = 7.0710678 − 4.9 × 0.25 = 5.8460678 m; Euler's height runs above it by ½ × 9.8 × 0.5 × 0.001 = 0.00245 m, to 5.8485178 m. The sandbox: `(7.07106781 ± 1e-13, 5.84851781 ± 0.0025) m` against the calculator's `(7.07106781 ± 3.4e-15, 5.84606781 ± 4.5e-15) m`. The velocity is `(14.1421356 ± 5.1e-15, 9.24213562 ± 1.3e-13) m/s` and its length `16.8942911 ± 1.6e-13 m/s`: √(200 + 9.2421356²) = √285.417 = 16.894 m/s. The caption follows: `Ball: x = 7.07107 m, y = 5.84852 m;  v_x = 14.142 m/s, v_y = 9.2421 m/s, speed 16.894 m/s`.

At t = 1.444 s, by hand, v_y = 14.1421356 − 9.8t is zero at t = 1.4430751 s, at height v_y²/(2g) = 200/19.6 = 10.2040816 m and 14.1421356 × 1.4430751 = 20.4081633 m along. At 1.444 s the Readings give v_y `-0.00906437627 ± 3.1e-13 m/s`, nominally past zero, so the top is noticed in the step ending here. The Events row:

| Event | # | noticed at | proven window | calculator | verdict |
|---|---|---|---|---|---|
| `Ball reaches v_y = 0 m/s` | `1` | `1.444 ± 2.4e-16 s` | `1.443 to 1.444 s` | `1.44307506 ± 7.9e-16 s` | `validated` |

Select the row, and the line beneath the table gives the ball's ranges over the window, axis by axis: `Ball: position over the window x 20.407102 to 20.421244 m, y 10.204076 to 10.21823 m; calculator x = 20.4081633 ± 1.9e-14 m, y = 10.2040816 ± 3.2e-14 m; velocity over the window v_x 14.142136 to 14.142136 m/s, v_y -0.0090643763 to 0.00073562373 m/s`. The box holds the calculator's top. At the top the ball still moves along at 14.142 m/s, the smallest speed of its flight.

At t = 2 s, by hand, x = 28.2842712 m and y = 28.2842712 − 19.6 = 8.6842712 m; Euler is 0.0098 m high. The sandbox: `(28.2842712 ± 1.6e-12, 8.69407125 ± 0.0098) m` against `(28.2842712 ± 1.4e-14, 8.68427125 ± 2.1e-14) m`, falling at v_y `-5.45786438 ± 4e-13 m/s`.

### Run to the stop

Press Run to stop: `Stopped when Ball reaches y = 0 m; the clock reads 2.888 ± 4.7e-16 s.` By hand, the ball is back at y = 0 at twice the time of the top, 2.8861501 s, at R = v² sin 2θ / g = 400/9.8 = 40.8163265 m, moving at (14.1421, −14.1421) m/s. The row reads `Ball reaches y = 0 m`, noticed `2.888 ± 4.7e-16 s`, window `2.886 to 2.889 s`, calculator `2.88615013 ± 2.3e-15 s`, `validated`; over the window the ball is at x `40.814203 to 40.85663 m`, which holds 40.816 m, and v_y `-14.170064 to -14.140664 m/s`, which holds −14.1421 m/s. The Readings show where the step past the ground left it, `(40.8424877 ± 3.3e-12, -0.0120267187 ± 0.014) m`: 14.1421356 × 2.888 = 40.8424877 m along.

### The strobe

The preset marks the ball every 0.25 s, each mark at the place the record holds for that moment: (3.53553, 3.23051), (7.07107, 5.84852), (10.6066, 7.85403), … (21.2132, 10.1956), … (38.8909, 1.8481) m, to six digits: equal steps of 3.5355 m along, as a constant v_x gives, and heights that rise and fall by a parabola.

### Compare

The Compare panel's field holds `0.01, 0.001`. Press Run comparison:

| step | stopped at | event | noticed at | proven window | calculator | verdict |
|---|---|---|---|---|---|---|
| `0.01 ± 8.7e-19 s` | `2.9 ± 4e-16 s` | `Ball reaches v_y = 0 m/s` | `1.45 ± 2e-16 s` | `1.44 to 1.45 s` | `1.44307506 ± 7.9e-16 s` | `validated` |
| `0.01 ± 8.7e-19 s` | `2.9 ± 4e-16 s` | `Ball reaches y = 0 m` | `2.9 ± 4e-16 s` | `2.88 to 2.91 s` | `2.88615013 ± 2.3e-15 s` | `validated` |
| `0.001 ± 1.1e-19 s` | `2.888 ± 4.7e-16 s` | `Ball reaches v_y = 0 m/s` | `1.444 ± 2.4e-16 s` | `1.443 to 1.444 s` | `1.44307506 ± 7.9e-16 s` | `validated` |
| `0.001 ± 1.1e-19 s` | `2.888 ± 4.7e-16 s` | `Ball reaches y = 0 m` | `2.888 ± 4.7e-16 s` | `2.886 to 2.889 s` | `2.88615013 ± 2.3e-15 s` | `validated` |

The error table gives the height error at each run's end: `0.1421 m`, `± 0.1421 m`, `10.04×` at 10 ms, and `0.0141512 m`, `± 0.0141512 m`, `1×` at 1 ms. By hand, ½·g·t·dt is ½ × 9.8 × 2.9 × 0.01 = 0.1421 m and ½ × 9.8 × 2.888 × 0.001 = 0.0141512 m: Tier 0's first-order error, now on the one axis that accelerates.

### What it shows

One body, two motions: along, steady at 14.142 m/s; up, Tier 0's thrown ball. Neither reads the other, and together they draw a parabola, y = x − 0.0245x².

## 2. The axes are independent: [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED), [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE), [Components of a launch](preset:PROJECTILE_IN_COMPONENTS)

### [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED)

Load it (`--preset SAME_UPWARD_SPEED`). A slow ball and a fast ball leave the origin at (5, 14.7) and (25, 14.7) m/s, the spec's second Tier 1 scenario. Up, both are Tier 0's ball thrown at 14.7 m/s: by hand at the top at 1.5 s, 14.7²/19.6 = 11.025 m up, and back at 3 s.

At t = 1.5 s, both rows read y `11.03235 ± 0.0074` m (Euler high by ½ × 9.8 × 1.5 × 0.001 = 0.00735 m), and both v_y read `-2.41858616e-13 ± 3.2e-13 m/s`, zero within rounding. Along, the slow ball is at `7.5 ± 1.4e-13` m and the fast one at `37.5 ± 1.4e-12` m: 5 × 1.5 and 25 × 1.5.

At t = 3.001 s, both landings are noticed in one step: `Slow ball reaches y = 0 m` and `Fast ball reaches y = 0 m`, each `3.001 ± 5e-16 s`, window `2.999 to 3.003 s`, calculator `3 ± 8.9e-16 s`, `validated`. Over the window the slow ball is at x `14.995 to 15.015 m` and the fast one at `74.975 to 75.075 m`, holding 15 m and 75 m. The status bar: `Stopped when Fast ball reaches y = 0 m; the clock reads 3.001 ± 5e-16 s.` The strobe, every 0.5 s, marks the fast ball at (12.5, 6.12745), (25, 9.8049), (37.5, 11.0323), (50, 9.8098), (62.5, 6.13725) and (75, 0.0147) m, its recorded places to six digits. The two balls' heights are one and the same binary64 number at every step, ranges and all: the y axis never reads the x axis (A1.5).

### [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE)

Load it. A ball rolls off a table 1.225 m high at 3 m/s as another is let go from its edge. Both are stepped every 0.1 ms, the clock line reading `step = 0.0001 ± 6.8e-21 s`: the whole fall lasts half a second, and a step this fine keeps Euler's lag to a fiftieth of a percent of the drop. By hand both fall as y = 1.225 − 4.9t² and reach the floor at 0.5 s, the rolled one 1.5 m out.

At t = 0.25 s, both read y `0.9188725 ± 0.00012` m: by hand 1.225 − 4.9 × 0.0625 = 0.91875 m, and Euler's ½ × 9.8 × 0.25 × 0.0001 = 0.0001225 m above it. The rolled ball is at x `0.75 ± 5e-14` m.

At t = 0.5001 s, both landings: noticed `0.5001 ± 6.9e-17 s`, window `0.4999 to 0.5002 s`, calculator `0.5 ± 2.2e-16 s`, `validated`. Over the window the rolled ball is at x `1.4997 to 1.5006 m` and the dropped one at `0 to 0 m`. The strobe, every 0.1 s, marks both balls at the same recorded heights, 1.17605, 1.0291, 0.784147, 0.441196 and 0.000245 m, the rolled one at 0.3, 0.6, 0.9, 1.2 and 1.5 m along. Moving along does not keep a ball up.

### [Components of a launch](preset:PROJECTILE_IN_COMPONENTS)

Load it (`python3 -m viz --preset PROJECTILE_IN_COMPONENTS`). A ball leaves the ground at v = (15, 20) m/s under a = (0, -9.820223) m/s^2, stepped every 0.001 s. The scene opens with the velocity and the acceleration as arrows, and with x-t and y-t beside the path. The vector bar's Components button draws each arrow resolved along x and y from its tail, with dotted lines to the tip, and the selected ball's components are named.

At t = 1 s the ball reads `(15 ± 9e-13, 15.0948 ± 0.005) m` and `v = (15, 10.1798 ± 6e-8) m/s`, against the calculator's `(15 ± 7.2e-15, 15.0899 ± 3e-8) m`. The rise is Tier 0's thrown ball: y = 20t - 4.9101115t^2, and by hand at 1 s, 20 - 4.9101115 = 15.0898885 m, with v_y = 20 - 9.820223 = 10.179777 m/s. The velocity arrow's components are 15 m/s along and 10.18 m/s up, and its length is √(15² + 10.1798²) = 18.13 m/s. The acceleration arrow points straight down at every moment, and its length stays 9.820223 m/s^2.

At t = 2 s the ball reads `(30 ± 4.4e-12, 20.3694 ± 0.0099) m` and `v = (15, 0.359553 ± 1.2e-7) m/s`, against the calculator's `(30 ± 1.5e-14, 20.3596 ± 1.2e-7) m`. By hand the top falls at 20/9.820223 = 2.036613 s, and the watch `Ball reaches v_y = 0 m/s` is validated at `2.0365 ± 0.00051 s`, a window that holds it. The top is 20²/(2 × 9.820223) = 20.366 m high. There the velocity arrow lies along x, with length 15 m/s, the least speed of the flight.

At t = 3 s the ball reads `(45 ± 1.1e-11, 15.8237 ± 0.015) m` and `v = (15, -9.46067 ± 1.8e-7) m/s`, against the calculator's `(45 ± 1.5e-14, 15.809 ± 2.7e-7) m`. The Δr button, with the start box set to 1 s, draws the arrow from the ball's place at 1 s to its place at 3 s. The run prints no number for that arrow, so the stage gives none.

At the stop, `Stopped when Ball reaches y = 0 m: t = 4.075 ± 1.8e-15 s`. The ball reads `x = (61.125 ± 1.9e-11, |y| ≤ 0.036) m` and `v = (15, -20.0174 ± 2.5e-7) m/s`, and the event `Ball reaches y = 0 m` is validated with the window `4.0745 ± 0.0016 s`, which holds the calculator's root. The x-t graph is a straight line of slope 15 m/s, and the y-t graph a parabola peaking near 2.04 s. Read together at one moment, they give one point of the path: x-t gives the place along, and y-t the place up.

## 3. The shape of the path: [Galileo's semi-parabola](preset:SEMI_PARABOLA), [Angles that land together](preset:COMPLEMENTARY_ANGLES)

### [Galileo's semi-parabola](preset:SEMI_PARABOLA)

Load it. A ball leaves a 44.1 m tower moving level at 10 m/s, marked once a second by the strobe. By hand, it covers 10 m along each second while it falls 4.9, 19.6 and 44.1 m by 1, 2 and 3 s, so y = 44.1 − 0.049x².

At t = 1 s, `(10 ± 1.7e-13, 39.2049 ± 0.0049) m` against `(10 ± 1.3e-15, 39.2 ± 7e-15) m`.

At t = 2 s, `(20 ± 9.3e-13, 24.5098 ± 0.0098) m` against `(20 ± 2.6e-15, 24.5 ± 1e-14) m`: twice as far along, four times as far down.

At t = 3.001 s, `Ball reaches y = 0 m`, noticed `3.001 ± 5e-16 s`, window `2.999 to 3.002 s`, calculator `3 ± 1.1e-15 s`, `validated`; x over the window `29.99 to 30.02 m`, holding 30 m. The strobe marks it at (10, 39.2049), (20, 24.5098) and (30, 0.0147) m, its recorded places: equal steps along and drops of 4.8951, 14.6951 and 24.4951 m, Tier 0's odd numbers 1 : 3 : 5 laid on their side.

### [Angles that land together](preset:COMPLEMENTARY_ANGLES)

Load it. Five balls leave the origin together at 20 m/s, at 15°, 30°, 45°, 60° and 75°, stepped every 0.5 ms (`step = 0.0005 ± 5.4e-20 s`). By hand, a ball at θ stays up for T = 2v sin θ / g and lands R = v² sin 2θ / g away:

| angle | T, by hand | R, by hand | the sandbox's landing | x over the window |
|---|---|---|---|---|
| 15° | 1.0564 s | 20.408 m | `1.057 ± 2e-16 s`, window `1.056 to 1.0575 s` | `20.400353 to 20.429331 m` |
| 30° | 2.0408 s | 35.348 m | `2.0415 ± 2.7e-16 s`, window `2.0405 to 2.042 s` | `35.342497 to 35.368477 m` |
| 45° | 2.8862 s | 40.816 m | `2.887 ± 3.6e-16 s`, window `2.886 to 2.8875 s` | `40.814203 to 40.835417 m` |
| 60° | 3.5348 s | 35.348 m | `3.5355 ± 5.9e-16 s`, window `3.5345 to 3.536 s` | `35.345 to 35.36 m` |
| 75° | 3.9426 s | 20.408 m | `3.9435 ± 5.7e-16 s`, window `3.9425 to 3.944 s` | `20.407882 to 20.415646 m` |

Every one is `validated`. Since sin 2θ = sin(180° − 2θ), 15° and 75° land at one place, and so do 30° and 60°.

At t = 0.5 s, the 15° ball is near the top of its low arc, at `(9.65925826 ± 2.7e-13, 1.36441545 ± 0.0012) m`: by hand 19.3185 × 0.5 = 9.6593 m along and 5.1764 × 0.5 − 1.225 = 1.3632 m up, Euler 0.0012 m above that. The 75° ball is at `(2.58819045 ± 5.5e-14, 8.43548326 ± 0.0012) m`, high and barely along.

The scene stops at the last landing: `Stopped when 75 degrees reaches y = 0 m; the clock reads 3.9435 ± 5.7e-16 s.` Nothing stopped the others at the ground. The 15° ball reads `(76.1825699 ± 1.6e-11, -55.7781224 ± 0.0097) m`, 55.78 m below its launch.

## 4. A launch from a height: [Thrown from a cliff](preset:CLIFF_LAUNCH)

Load it. A ball leaves the top of a 30 m cliff at 15 m/s, 30° above level: (12.9903811, 7.5) m/s.

At t = 0.766 s, by hand it stops rising at 7.5/9.8 = 0.7653061 s, at 30 + 7.5²/19.6 = 32.8699 m, 12.9903811 × 0.7653061 = 9.9416 m out. The Events row: `Ball reaches v_y = 0 m/s`, noticed `0.766 ± 8.5e-17 s`, window `0.765 to 0.766 s`, calculator `0.765306122 ± 4.6e-16 s`, `validated`; over the window x `9.9376415 to 9.9506319 m` and y `32.869894 to 32.877404 m`.

At t = 2 s, `(25.9807621 ± 5.3e-13, 25.4098 ± 0.0098) m`: by hand 30 + 15 − 19.6 = 25.4 m, below the clifftop now, falling at v_y = 7.5 − 19.6 = −12.1 m/s, which the Readings give as `-12.1 ± 4e-13 m/s`.

At t = 3.356 s, by hand the ball reaches y = 0 when 30 + 7.5t − 4.9t² = 0, at t = (7.5 + √(7.5² + 4 × 4.9 × 30))/9.8 = (7.5 + 25.3821)/9.8 = 3.3553143 s, 43.5868 m out. The row: noticed `3.356 ± 5.6e-16 s`, window `3.355 to 3.357 s`, calculator `3.35531432 ± 1.8e-15 s`, `validated`, x over the window `43.582728 to 43.608709 m`, v_y `-25.3986 to -25.379 m/s`. The quadratic's other root, −1.8247 s, is a moment of the same parabola run backward, as at Tier 0's ledge.

## 5. A target at a given x, and a watch along x: [Thrown at a wall](preset:THROWN_AT_A_WALL), [The monkey and the hunter](preset:MONKEY_AND_HUNTER)

A watch on x asks when along; the reading on y then says where up. In the Watches panel, Axis offers `x` and `y`, y first, since heights are watched most.

### [Thrown at a wall](preset:THROWN_AT_A_WALL)

Load it. The ball leaves the ground at (5, 14.7) m/s toward a wall 10 m away. The wall is a watch, `Ball reaches x = 10 m   (the scene stops here)`, drawn as an upright dashed line; a second watch asks for the top. By hand it reaches the wall when 5t = 10, at 2 s, at y = 14.7 × 2 − 4.9 × 4 = 9.8 m, moving at v_y = −4.9 m/s.

At t = 1 s, `(5 ± 8.7e-14, 9.8049 ± 0.0049) m`.

At t = 1.5 s, the top: noticed `1.5 ± 1.9e-16 s`, window `1.499 to 1.501 s`, calculator `1.5 ± 3.4e-16 s`, `validated`, with x `7.495 to 7.505 m` and y `11.024994 to 11.039706 m` over the window: the top comes 2.5 m short of the wall.

At t = 2 s, the wall: `Ball reaches x = 10 m`, noticed `2 ± 2.6e-16 s`, window `1.999 to 2.001 s`, calculator `2 s`, `validated`; over the window y `9.7950939 to 9.8244865 m` and v_y `-4.9098 to -4.8902 m/s`, surely falling. The wall stops nothing: step on and x passes 10 m.

### [The monkey and the hunter](preset:MONKEY_AND_HUNTER)

Load it. A dart leaves the origin at (20, 10) m/s, aimed at a monkey hanging at (20, 10) m, which lets go at the shot. Both fall at 9.8 m/s². Both are stepped every 0.1 ms. The one watch asks when they line up along x; no watch looks at the heights.

### The Relative motion tab

In a plane the Readings dock has two tabs, Bodies and Relative motion. Choose Relative motion, then The motion of `Dart` seen from `Monkey`. The note reads `The first body's velocity minus the second's, and its position minus the second's.` At t = 0: `relative v_x` `20 m/s`, `relative v_y` `10 m/s`, `speed` `22.360679775 ± 1.8e-15 m/s`, `relative x` `-20 m`, `relative y` `-10 m`, `distance` `22.360679775 ± 1.8e-15 m`. By hand, (20, 10) − (0, 0) = (20, 10) m/s, √500 = 22.3607 m/s; the dart is (−20, −10) m from the monkey.

At t = 0.5 s, by hand the line of aim is 5 m up at x = 10 m, and the dart has fallen 1.225 m below it, to 3.775 m; the monkey has fallen the same 1.225 m from its branch, to 8.775 m. The Bodies tab: the dart `(10 ± 1.3e-12, 3.775245 ± 0.00025) m`, the monkey `(20, 8.775245 ± 0.00025) m`, each Euler's 0.000245 m above the calculator. The Relative motion tab: `relative v_x` `20 m/s`, `relative v_y` `10 ± 1.7e-12 m/s`, `relative x` `-10 ± 1.3e-12 m`, `relative y` `-5 ± 0.00049 m`, `distance` `11.1803398875 ± 0.00044 m`. Seen from the monkey the dart has no acceleration: it is halfway along the straight 22.36 m line, moving at the launch velocity.

At t = 1.0001 s, the status bar: `Stopped when Dart meets Monkey along x; the clock reads 1.0001 ± 1.3e-16 s.` By hand, 20t = 20 at 1 s, when both are 10 − 4.9 = 5.1 m up. The row: `Dart meets Monkey along x`, noticed `1.0001 ± 1.3e-16 s`, window `0.9999 to 1.0001 s`, calculator `1 s`, `validated`. The line beneath gives both bodies: the dart at y `5.0999799 to 5.1010001 m` and the monkey at y `5.0990199 to 5.1019599 m`, each holding 5.1 m and each other. The relative position now reads `relative x` `0.00199999999979 ± 5.6e-12 m` and `relative y` `0.000999999999635 ± 0.00098 m`: one 0.1 ms step past the meeting at the relative velocity, (20, 10) × 0.0001 = (0.002, 0.001) m.

## 6. Accelerations along no axis: [Galileo's chords](preset:GALILEOS_CHORDS), [Acceleration at a slant](preset:SLANTED_ACCELERATION)

### [Galileo's chords](preset:GALILEOS_CHORDS)

Load it. Three balls leave the top of a vertical circle 19.6 m tall at rest: one down the diameter, and two down chords 30° and 60° from the vertical, each given the acceleration along its chord, g cos θ. Select Chord 30 degrees from the vertical: the Inspector reads `a_x` `4.24352447854 ± 5.4e-15 m/s^2`, `a_y` `-7.35 ± 8e-15 m/s^2` and `length |a|` `8.48704895709 ± 2e-14 m/s^2`. By hand, 9.8 cos 30° = 8.48705 m/s², pointing 60° below level: (8.48705 cos 60°, −8.48705 sin 60°) = (4.24352, −7.35) m/s². By hand every chord takes the same time: the chord is 19.6 cos θ long, so 19.6 cos θ = ½ × 9.8 cos θ × t², and t = 2 s.

At t = 1 s, each ball has covered a quarter of its chord. The diameter ball reads `(0, 14.7049 ± 0.0049) m`; the 30° ball `(2.11964048 ± 0.0021, 15.928675 ± 0.0037) m` against the calculator's `(2.12176224 ± 3.2e-15, 15.925 ± 7.2e-15) m`; the 60° ball `(2.11964048 ± 0.0021, 18.376225 ± 0.0012) m` against `(2.12176224 ± 3.3e-15, 18.375 ± 5.2e-15) m`. By hand ½·a·t² is (2.12176, −3.675) m on the 30° chord. From rest Euler moves ½·a·t·(t − dt), 0.999 of that, on every axis alike, so each ball lags by the same 0.1% of the way it has come.

At t = 2.001 s, all three ends are noticed in one step, each at `2.001 ± 3.7e-16 s` in the window `1.999 to 2.002 s`, `validated` against calculators of `2 ± 8.6e-16 s`, `2 ± 5e-15 s` and `2 ± 7.3e-15 s`. Over the window the 30° ball is at x `8.4700807 to 8.5040321 m` and y `4.8705844 to 4.9293899 m`, holding (8.487, 4.9) m, and the 60° ball at y `14.690195 to 14.709797 m`. The strobe marks the 30° ball at (0.52938, 18.6831), (2.11964, 15.9287), (4.77078, 11.3368) and (8.48281, 4.90735) m, its recorded places, on one straight line: from rest under a constant acceleration a body moves along that acceleration, whatever its direction.

### [Acceleration at a slant](preset:SLANTED_ACCELERATION)

Load it. A ball leaves the origin at (10, 14.7) m/s with a = (−5, −9.8) m/s², which slants back as well as down: `length |a|` reads `11.001818 ± 3.1e-15 m/s^2`, √(25 + 96.04). By hand each axis is a Tier 0 motion of its own: x = 10t − 2.5t², y = 14.7t − 4.9t².

At t = 1 s, `(7.5025 ± 0.0025, 9.8049 ± 0.0049) m` against `(7.5, 9.8) m`. Each axis declares its own error: ½ × 5 × 1 × 0.001 = 0.0025 m along, ½ × 9.8 × 1 × 0.001 = 0.0049 m up. Along, the ball slows, so Euler runs ahead there.

At t = 1.5 s, the top: `Ball reaches v_y = 0 m/s`, `1.5 ± 1.9e-16 s`, window `1.499 to 1.501 s`, `validated`; over the window x `9.3724969 to 9.3850031 m` and y `11.024994 to 11.039706 m`, holding (9.375, 11.025) m. By hand x = 15 − 5.625 = 9.375 m: the ball still moves forward, at 2.5 m/s.

At t = 2 s, farthest along: `Ball reaches v_x = 0 m/s`, `2 ± 2.6e-16 s`, window `1.999 to 2.001 s`, calculator `2 s`, `validated`, x over the window `9.9999969 to 10.010003 m`. By hand x = 20 − 10 = 10 m.

At t = 2.5 s, `(9.38125 ± 0.0063, 6.13725 ± 0.012) m` against `(9.375 ± 7.3e-15, 6.125 ± 2.2e-14) m`, moving at `(-2.5 ± 5e-13, -9.8 ± 5.2e-13) m/s`: coming back.

At t = 3.001 s, the landing: `3.001 ± 5e-16 s`, window `2.999 to 3.003 s`, calculator `3 ± 8.9e-16 s`, `validated`, x over the window `7.4849769 to 7.5199931 m` and v_x `-5.015 to -4.995 m/s`. By hand x = 30 − 22.5 = 7.5 m: 2.5 m short of its farthest point. The path is a parabola whose axis lies along a, tilted back.

## 7. A change of acceleration mid-flight: [A sideways burn](preset:SIDEWAYS_BURN)

Load it. A probe glides at (10, 0) m/s, stepped every 1 ms. Select it: the Inspector's Scheduled changes of acceleration table lists one row, `2 s` `adds (0, 2) m/s^2 until 7 s; total (0, 2) m/s^2`: the burn adds to the probe's acceleration of (0, 0) from 2 s and ends at 7 s. In a plane a change is typed component by component in the fields under the table, beside its from t and its optional until t, and Add change adds it.

At t = 2 s, `(20 ± 9.3e-13, 0) m`, and the acceleration now reads `(0, 2) m/s^2`: the change took effect at the step that reached 2 s, and the calculator began a new stretch there (A0.32).

At t = 3 s, by hand, y = (t − 2)² = 1 m and v_y = 2 m/s; Euler lags by ½ × 2 × 1 × 0.001 = 0.001 m. The sandbox: `(30 ± 2.5e-12, 0.999 ± 0.001) m` against `(30 ± 9e-15, 1 ± 1.3e-15) m`; the speed `10.198039 ± 2.3e-15 m/s`, √104.

At t = 4.501 s, `Probe reaches v_y = 5 m/s`, noticed `4.501 ± 7.3e-16 s`, window `4.499 to 4.501 s`, calculator `4.5 ± 2.6e-16 s`, `validated`; over the window y `6.2400027 to 6.2550013 m`, holding 2.5² = 6.25 m.

At t = 7 s, `(70 ± 1.2e-11, 24.995 ± 0.005) m`, acceleration `(0, 0) m/s^2`, speed `14.1421356 ± 1.9e-12 m/s`: (10, 10) m/s, turned 45° from where it began.

At t = 12 s, `Stopped at t = 12 s; the clock reads 12 ± 1.6e-15 s.` The probe is at `(120 ± 3.8e-11, 74.995 ± 0.005) m` against `(120, 75)` m. Euler's 0.005 m was all made during the burn; with no acceleration it adds nothing.

## 8. Velocities that add, and the Relative motion tab: [Crossing a river](preset:RIVER_CROSSING), [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Rain seen from a moving car](preset:RAIN_AND_CAR), [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART), [Ships passing](preset:PASSING_SHIPS)

Five presets of velocities that add. Each body without acceleration moves with a velocity that forward Euler carries exactly, so its ranges are rounding alone, about 10⁻¹² m at these times. The Relative motion tab takes one body as the reference and gives the other's position and velocity from it, each as the difference of the two readings.

### [Crossing a river](preset:RIVER_CROSSING)

Load it (`python3 -m viz --preset RIVER_CROSSING`). A boat heads straight across a river 100 m wide at 4 m/s through the water, in a 3 m/s current, and a float drifts with the current. Over the ground the boat moves at (3, 4) m/s, a speed of 5 m/s by hand. Seen from the float, the boat's velocity is (0, 4) m/s at every moment.

At t = 1 s the float reads `(3 ± 1.6e-14, 0) m` and the boat `(3 ± 1.6e-14, 4 ± 2.9e-14) m`. At t = 10 s the float reads `(30 ± 1.8e-12, 0) m` and the boat `(30 ± 1.8e-12, 40 ± 3.2e-12) m`, with the calculator's `(30 ± 1.1e-14, 40 ± 1.5e-14) m` for the boat. Seen from the float at 10 s, the boat's place reads `(0 ± 2.3e-12, 39.999999999999325 ± 3.2e-12) m`, at a distance of `39.999999999999325 ± 3.2e-12 m`: straight across.

At t = 25 s the boat reaches y = 100 m. The watch `Boat reaches y = 100 m` is validated with the window `25 ± 0.011 s`, and the float reads `(75 ± 1.5e-11, 0) m` and the boat `(75 ± 1.5e-11, 100 ± 1.3e-11) m`. By hand 4t = 100 at t = 25 s, and the current carries the boat 3 × 25 = 75 m downstream.

### [Crossing straight over](preset:CROSSING_STRAIGHT_OVER)

Load it. The same river, with the boat heading upstream at (-3, 4) m/s through the water, so over the ground it moves at (0, 4) m/s. At t = 10 s the boat reads `(0, 40 ± 3.2e-12) m` and the float `(30 ± 1.8e-12, 0) m`. Seen from the float at 10 s, the boat's place reads `(-30 ± 1.8e-12, 40 ± 3.2e-12) m`, at a distance of `50 ± 2.9e-12 m`, and its velocity reads `(-3 ± 0, 4 ± 0) m/s`, a speed of `5 ± 0 m/s`.

At t = 25 s the boat reaches y = 100 m, validated with the window `25 ± 0.011 s`, and reads `(0, 100 ± 1.3e-11) m`. Its x stays at 0 m through the crossing. The float is at 75 m downstream, so at the far bank the boat stands 75 m upstream of the float. Both crossings take 25 s, since the 4 m/s across sets the time in both.

### [Rain seen from a moving car](preset:RAIN_AND_CAR)

Load it. Rain falls at (0, -8) m/s, and a car drives at (6, 0) m/s from x = 0 m. The raindrop starts at (37.5, 50) m. The Relative motion tab reads the drop's velocity from the car as `(-6 ± 0, -8 ± 0) m/s`, a speed of `10 ± 0 m/s`. Choose the Raindrop seen from the Car in the Relative motion tab.

At t = 1 s the drop reads `(37.5, 42 ± 7.2e-13) m` and the car `(6 ± 3.1e-14, 0) m`. At t = 3 s the drop reads `(37.5, 26 ± 1.9e-12) m` and the car `(18 ± 2.6e-13, 0) m`. From the car, at t = 3 s, the drop reads `(19.5 ± 2.6e-13, 26 ± 1.9e-12) m`, at a distance of `32.5 ± 1.6e-12 m`.

The drop reaches y = 0 m at t = 6.25 s. The watch `Raindrop reaches y = 0 m` is validated with the window `6.25 ± 0.011 s`. By hand the car is then at 6 × 6.25 = 37.5 m, so the drop lands where the car was at that moment. The run's stop at 6.26 s reads the drop at `(37.5, -0.08 ± 2.4e-12) m`.

### [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART)

Load it. A cart rolls at (2, 0) m/s and a ball is thrown straight up from it at 9.8 m/s as the cart sees it, so the ball's velocity over the ground starts at (2, 9.8) m/s. The scene steps every 0.0005 s.

At t = 0.5 s the cart reads `(1 ± 7.4e-14, 0) m` and the ball `(1 ± 7.4e-14, 3.6737 ± 0.0013) m`, against the calculator's `(1 ± 4.5e-16, 3.67247 ± 7.4e-9) m`. By hand 9.8 × 0.5 - 4.9101115 × 0.25 = 3.67247 m, so the run's height is the true one within its range. Seen from the cart, the ball's velocity reads `(0 ± 0, 4.889888324 ± 3e-08) m/s`, and its distance `3.673699609 ± 0.0012 m`, straight above it.

At t = 1 s the ball reads `(2 ± 2.3e-13, 4.89234 ± 0.0025) m` and `v = (2, -0.0202234 ± 6e-8) m/s`, a velocity just below zero. The top is the watch `Ball reaches v_y = 0 m/s`, validated with the window `0.99775 ± 0.00026 s`. By hand the top comes at 9.8/9.820223 = 0.997739 s after the throw, at a height of 9.8²/(2 × 9.820223) = 4.88989 m.

At the landing the stop reads `t = 1.9965 ± 6.7e-16 s`. The watch `Ball reaches y = 0 m` is validated with the window `1.99625 ± 0.00076 s`. The cart and the ball both read `x = 3.993 ± 1.2e-12 m` at the stop, by hand 2 × 1.9965 = 3.993 m. The two move along x as one body, so a watch along x for them would never answer.

### [Ships passing](preset:PASSING_SHIPS)

Load it. Ship A at (0, 0) m steams at (6, 0) m/s and Ship B at (120, 30) m at (-6, 0) m/s, on opposite courses. One watch asks when they are level along x, and the scene stops at 20 s. Choose Ship B seen from Ship A in the Relative motion tab. From Ship A, Ship B's velocity reads `(-12 ± 0, 0 ± 0) m/s`, a speed of `12 ± 0 m/s`.

At t = 1 s Ship A reads `(6 ± 3.1e-14, 0) m` and Ship B `(114 ± 1.5e-12, 30) m`. At t = 6.26 s Ship A reads `(37.56 ± 1.1e-12, 0) m` and Ship B `(82.44 ± 8.9e-12, 30) m`. At t = 5 s the place from Ship A reads `(60 ± 7.4e-12, 30 ± 0) m`, at a distance of `67.08203932 ± 6.6e-12 m`.

At t = 10 s the watch `Ship A meets Ship B along x` is validated with the window `10 ± 0.011 s`. Both read `60 ± 3.6e-12 m` and `60 ± 1.4e-11 m` along x. At t = 10 s the place reads `(-3.034017482e-12 ± 1.7e-11, 30 ± 0) m`, at a distance of `30 ± 7.1e-15 m`: the two are still 30 m apart across, and a watch along an axis asks about one component.

At the stop, `Stopped at t = 20 s`, Ship A reads `(120 ± 1.8e-11, 0) m` and Ship B `(|x| ≤ 2.1e-11, 30) m`, so Ship B is at x = 0 m, by hand 120 - 6 × 20 = 0 m.

## 9. A third axis, and the solid view: [A kick turned to the side](preset:KICK_TO_THE_SIDE), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND)

### [A kick turned to the side](preset:KICK_TO_THE_SIDE)

Load it. The scene has three axes, and the solid view replaces the plane: x along, y up, z across, drawn orthographically over a grid on the ground, titled `x (m) along, y (m) up, z (m) across: drawn orthographically`. Each body drops a line to the ground and leaves a shadow of its path. Drag empty space to turn the view; Shift-drag pans; the buttons face it Front x–y, Top x–z or Side z–y, or back to Turned, and Side views shows three small views at once (View > Solid view has the same). With the turned kick selected the caption reads `Kick turned 30 degrees: x = 0 m, y = 0 m, z = 0 m;  speed 20 m/s`.

In three axes the Inspector types a velocity as a speed, an elevation above the level and an azimuth turned from x toward z, through the engine's `spherical`. The turned kick's readout: `v_x` `12.2474487139 ± 8.6e-15 m/s`, `v_y` `14.1421356237 ± 5.3e-15 m/s`, `v_z` `7.07106781187 ± 5.7e-15 m/s`, `speed |v|` `20 ± 2.7e-14 m/s`. By hand (20 cos 45° cos 30°, 20 sin 45°, 20 cos 45° sin 30°) = (12.2474, 14.1421, 7.0711) m/s.

At t = 1 s, both kicks are `9.24703562 ± 0.0049` m up; the straight one is at `(14.1421356 ± 3e-13, 9.24703562 ± 0.0049, 0) m` and the turned one at `(12.2474487 ± 2.2e-13, 9.24703562 ± 0.0049, 7.07106781 ± 1.5e-13) m`, both `length |x|` `16.8969721 ± 0.0054 m`.

At t = 2.888 s, both landings in one step, each at `2.888 ± 4.7e-16 s`, window `2.886 to 2.889 s`, calculator `2.88615013 ± 2.3e-15 s`, `validated`. Over the window the turned kick is at x `35.346137 to 35.382879 m` and z `20.407102 to 20.428315 m`, holding (40.816 cos 30°, 40.816 sin 30°) = (35.348, 20.408) m. At the stop both read `length |x|` `40.8424895 ± 1.3e-5 m`: turning the kick turns where it lands and leaves how far.

### [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND)

Load it. A plane flies at (0, 3, 40) m/s through air that drifts at (9, 0, 0) m/s; a balloon drifts with the air. Over the ground the plane moves at (9, 3, 40) m/s, by hand √1690 = 41.110 m/s, which the Readings give as `41.1096096 ± 3.6e-15 m/s`. The step is 0.1 s, and with no acceleration it costs nothing.

At t = 50 s, `Plane reaches z = 2000 m`, `50 ± 6.2e-15 s`, window `49.9 to 50.1 s`, calculator `50 s`, `validated`. The plane is at `(450 ± 6.2e-12, 150 ± 1.8e-12, 2000 ± 2.5e-13) m`. From the balloon: `relative v_x` `0 m/s`, `relative v_y` `3 m/s`, `relative v_z` `40 m/s`, `speed` `40.1123422403 ± 3.6e-15 m/s`, `distance` `2005.61711201 ± 8.9e-13 m`.

At t = 100 s, `Stopped when Plane reaches y = 300 m; the clock reads 100 ± 1.2e-14 s.` The plane is at `(900 ± 1.8e-11, 300 ± 7.5e-12, 4000 ± 5e-13) m`, 900 m downwind; from the balloon it is `0 ± 3.5e-11 m` along x and `4011.23422403 ± 2.4e-12 m` away. The wind carries both, and from the balloon the drift vanishes.

## 10. A launch built by hand, and the pointer

### The launch

File > New scene > A plane, 2 axes (or the scene toolbar's New scene): the status bar says `A new scene of 2 axes: add a body to it.` and the title `Physics engine sandbox: Tier 1, vector kinematics`. Type `0.001` into the time bar's step field. In the Objects panel press Add body (its tooltip: `A body whose acceleration is given, as at Tiers 0 and 1`): `Body 1` appears at `(0, 0) m`, at rest. In the Inspector type `Ball` in Name. In Speed, direction type `20` and `45` and press Set: the velocity becomes `(14.1421356 ± 5.1e-15, 14.1421356 ± 5.3e-15) m/s` and its length `20 ± 1.7e-14 m/s`, the preset's numbers. Type `-9.8` into the second field of Acceleration, a_y, and press Return; a_x stays exactly as it was. In the Watches panel choose Body `Ball`, Question `reaches a position`, Axis `y`, Value `0`, press Add watch, then select it and press Stop at this: `Ball reaches y = 0 m   (the scene stops here)`. Run to stop: `Stopped when Ball reaches y = 0 m; the clock reads 2.888 ± 4.7e-16 s.`, the event `2.888 ± 4.7e-16 s` in `2.886 to 2.889 s`, `validated`, x over the window `40.814203 to 40.85663 m`. The preset is these calls, made in a row.

Text the scene cannot take is refused and nothing changes: `twenty` typed into v_x gives `The velocity refused: could not convert string to float: 'twenty'`, and `45 degrees` typed as the direction gives `The velocity refused: could not convert string to float: '45 degrees'`.

### The pointer

The foot of the plane names what the pointer does: `Drag a body to move it, a ring to set its arrow; Alt-drag draws a velocity; right-click adds or removes a body`.

- Press on a body to select it, and drag it to move it. The drag types the position to the decimal place one pixel spans and makes the Inspector's call; drag the ball to (2, 1) m and the Readings show `(2, 1) m` beside a calculator that starts its stretch there too. A drag during play pauses it: `Paused while a body is dragged; Play goes on from the edit.`
- The selected body carries a ring at the tip of its velocity arrow, and with View > Acceleration arrows on, one at the tip of its acceleration arrow. Drag a ring and the arrow's tip follows the pointer, setting that vector. Drag the velocity ring until v_x reads 10: the velocity becomes `(10, 14.1421356 ± 5.3e-15) m/s` and the speed `17.3205081 ± 1.3e-14 m/s`, √(100 + 200). A short arrow's ring sits beside the body, where it can be taken.
- Alt-drag (Option-drag on a Mac) from a body draws its velocity from the body to the pointer.
- Right-click a body: the menu offers `Set Ball at rest`, `Remove Ball`, `Add a body at (0, 0) m` and `Add a body with a mass of 1 kg at (0, 0) m`. Set Ball at rest makes the velocity `(0, 0) m/s`, keeping the acceleration `(0, -9.8 ± 8.9e-16) m/s^2`. Right-click empty plane and the menu offers a body at that place, the place written as the view reads it: `Add a body at (9.38, 6.25) m`. The second entry, a body with a mass, belongs to Tier 2.

The wheel zooms the plane, dragging empty ground pans it, and a double-click (or F) fits it again. View > Velocity arrows and Acceleration arrows show or hide each kind; the legend gives each arrow's scale.

### The graphs

In a plane the graphs plot one component against time. The list above them, Graphs of the component, offers x and y and starts on y; choose x and the graphs read x (m), v_x (m/s) and a_x (m/s²).

## 11. Galileo's ship, put on rails: [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN), [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN), [One ball, two trains](preset:ONE_BALL_TWO_TRAINS)

The Relative motion tab of section 8 reads one body from another. Three presets use it to put Galileo's principle of relativity to the test, and then to find its edge: a train that speeds up.

### [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN)

Load it (`python3 -m viz --preset CATCH_ON_A_TRAIN`). Six bodies stepped every 0.001 s. On the platform, a thrower and a catcher 4 m apart at rest, and a ball lobbed at (4, 4.91) m/s. On the train, the same three, the people at (30, 0) m/s and the ball at (34, 4.91) m/s, the train's velocity plus the same lob. Each ball falls under a = (0, -9.82) m/s^2. Choose the train's ball seen from the train's thrower in the Relative motion tab.

At t = 1 s the platform's ball reads `(4 ± 3e-13, |x| ≤ 0.0099) m` and `v = (4, -4.91 ± 2.4e-13) m/s`, and the train's ball reads `(34 ± 2.3e-12, |x| ≤ 0.0099) m`. The two catchers read `(4, 0) m` and `(34 ± 2.5e-12, 0) m`, so each ball is at its catcher's hand. By hand the lob's height is 4.91 × 1 - 4.91 × 1 = 0 m at 1 s, and the watch `Ball on the platform meets Catcher on the platform along x` is validated at `1 ± 0.0011 s`. The train's watch is validated at the same window. Seen from its thrower at 1 s, the train's ball reads `(4 ± 4e-12, 0.00491 ± 0.0049) m` at `(4 ± 0, -4.91 ± 2.3e-13) m/s`, and the platform's ball reads `(4 ± 2.9e-13, 0.00491 ± 0.0049) m` at the same velocity: the same catch in both trains.

At the stop, t = 1.2 s, the platform's ball reads `(4.8 ± 3e-13, -1.17251 ± 0.0059) m` and the train's `(40.8 ± 3.7e-12, -1.17251 ± 0.0059) m`. Both balls have the same height, the same velocity relative to their throwers, and the same catch. By hand the lob's height at 1.2 s is 4.91 × 1.2 - 4.91 × 1.44 = -1.1784 m, which the calculator reads as `-1.1784 ± 9.8e-15 m`.

### [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN)

Load it (`python3 -m viz --preset FIRED_BACKWARDS_FROM_A_TRAIN`). A cannon on a train at (25, 0) m/s and two balls at its muzzle: one fired backwards, at (0, 9.82) m/s over the ground, which is the train's velocity plus a shot of (-25, 9.82) m/s, and one fired forwards, at (50, 9.82) m/s.

At t = 1 s the cannon reads `(25 ± 1.4e-12, 0) m`, the backward ball `(0, 4.91491 ± 0.005) m` and the forward ball `(50 ± 2.7e-12, 4.91491 ± 0.005) m`, against the calculator's `(0, 4.91 ± 1.2e-14) m` and `(50 ± 2.9e-14, 4.91 ± 1.2e-14) m`. Both balls rise over the ground with the same height, and the backward one is above the point where it was fired. Seen from the cannon at 1 s, the backward ball reads `(-25 ± 1.3e-12, 4.91491 ± 0.0049) m` at `(-25 ± 0, -4.6729981e-14 ± 4.5e-13) m/s`.

At t = 2 s the cannon reads `(50 ± 7.5e-12, 0) m`, and both balls are back at y = 0 m by hand, since 2 × 9.82/9.82 = 2 s. The backward ball reads `(0, |x| ≤ 0.02) m` and the forward one `(100 ± 1.5e-11, |x| ≤ 0.02) m`. Both events, `Ball fired backwards reaches y = 0 m` and `Ball fired forwards reaches y = 0 m`, are validated with the window `2.001 ± 0.0021 s`.

At the stop, t = 2.2 s, the backward ball reads `(0, -2.1496 ± 0.011) m` and the forward one `(110 ± 1.8e-11, -2.1496 ± 0.011) m`, with velocities `(0, -11.784) m/s` and `(50, -11.784) m/s`. By hand the height at 2.2 s is 9.82 × 2.2 - 4.91 × 2.2² = -2.1604 m, so the run's value is inside its range. The balls fall below the ground because nothing in the preset stops them.

### [One ball, two trains](preset:ONE_BALL_TWO_TRAINS)

Load it (`python3 -m viz --preset ONE_BALL_TWO_TRAINS`). Two throwers side by side, both at (10, 0) m/s at the toss: the steady one has no acceleration, and the speeding one has a = (2, 0) m/s^2. One ball is tossed at (10, 4.91) m/s from a point beneath the steady thrower, and both trains move at 10 m/s when it leaves.

At t = 1 s the steady thrower reads `(10 ± 8e-13, 0) m` and the speeding one `(10.999 ± 0.0011, 0) m` with velocity `(12 ± 1.8e-12, 0) m/s`, against the calculator's `(11, 0) m`. The ball reads `(10 ± 8e-13, |x| ≤ 0.0099) m` with velocity `(10, -4.91 ± 2.4e-13) m/s`, so it lands beneath the steady thrower. By hand the speeding thrower is 2 × 1²/2 = 1 m ahead of the steady one's place, with the same velocity at the toss.

The Events row `Ball reaches y = 0 m` is validated with the window `1.001 ± 0.0021 s`, and the scene stops at t = 1.001 s. The steady thrower reads `(10.01 ± 8.1e-13, 0) m`, the speeding one `(11.011 ± 0.0011, 0) m` with velocity `(12.002 ± 1.8e-12, 0) m/s`, and the ball `(10.01 ± 8.1e-13, |x| ≤ 0.005) m` with velocity `(10, -4.91982 ± 2.4e-13) m/s`. Seen from the speeding thrower at 1.001 s, the ball reads `(-1.001 ± 0.001, -1.864480792e-14 ± 0.0049) m` at `(-2.002 ± 1.8e-12, -4.91982 ± 2.3e-13) m/s`. In the speeding train the ball moves as if pushed backwards by 2 m/s^2: the edge of Galileo's principle, and Tier 2's first law.

## 12. Motion along a curve: T, N and the osculating circle: [Uniform circular motion](preset:UNIFORM_CIRCLE), [A wheel spun up](preset:WHEEL_SPUN_UP), [A car speeding up through a bend](preset:CAR_THROUGH_A_BEND), [The projectile decomposed](preset:PROJECTILE_DECOMPOSED), [A point on a rolling wheel](preset:CYCLOID_CUSP), [The Moon's centripetal acceleration](preset:MOON_CENTRIPETAL), [The Moon's centripetal acceleration, from Newton's law](preset:MOON_CENTRIPETAL_AS_NEWTON), [Newton's polygon](preset:NEWTONS_POLYGON), [Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA), [An S-bend](preset:S_BEND)

On a curve the velocity turns, so the acceleration has two parts. T is the unit vector along the path, and N the unit vector toward the centre of the osculating circle, the circle that fits the path at the body. The tangential part changes the speed, and the normal part, v²/ρ, turns the velocity. For each body the sandbox reads T, N, the radius ρ of the osculating circle, its centre and the curvature 1/ρ, each with its range. The pole readout gives the same motion about a pole in polar form: r, its rates r' and θ', and the radial and angular parts a_r = r'' - rθ'² and a_θ = rθ'' + 2r'θ'.

### [Uniform circular motion](preset:UNIFORM_CIRCLE)

Load it (`python3 -m viz --preset UNIFORM_CIRCLE`). A stone goes round a circle of radius 2 m with θ' = 3 ± 2.7e-14 1/s, so the speed is 6 m/s. The run stops at 2.1 s.

At 2.1 s the stone reads `r = (1.99972 ± 6.3e-15, 0.0336278 ± 5.4e-15) m`, `v = (-0.100883 ± 2.4e-14, 5.99915 ± 8e-15) m/s` and `a = (-17.9975 ± 5.7e-14, -0.30265 ± 4.9e-14) m/s^2`. The speed reads `6 ± 9.8e-15 m/s`, and T reads `(-0.0168139 ± 4.1e-15, 0.999859 ± 2.8e-15)`. The tangential dv/dt reads `|x| ≤ 1.3e-13 m/s^2` and the normal v²/ρ reads `18 ± 1.2e-13 m/s^2`. The osculating circle has `ρ = 2 ± 1.9e-14 m` and its centre at the pole, `|x| ≤ 4.5e-14 m`. About the pole, `a_r = -18 ± 1.9e-13 m/s^2` and `a_θ` reads `|x| ≤ 8.3e-14 m/s^2`. The whole acceleration points at the centre, and its tangential part is zero.

### [A wheel spun up](preset:WHEEL_SPUN_UP)

Load it (`python3 -m viz --preset WHEEL_SPUN_UP`). A valve sits on the rim of a wheel of radius 0.336 m, and the wheel's angle speeds up from rest. The run stops at 5 s.

At 1 s the pole reads `θ' = 4 ± 6.4e-14 1/s`, `a_r = -5.376 ± 5.8e-14 m/s^2` and `a_θ = 1.344 ± 4.2e-14 m/s^2`. The angular acceleration is 4 rad/s², and a_θ = rθ'' is 0.336 × 4 = 1.344 m/s².

At the stop, 5 s, the valve reads `r = (0.324229 ± 1.7e-14, -0.088158 ± 1.7e-14) m`, `v = (1.76316 ± 3.4e-13, 6.48457 ± 9.9e-14) m/s` and `a = (-129.339 ± 7e-12, 36.5601 ± 6.6e-12) m/s^2`. The speed reads `6.72 ± 1.9e-13 m/s`, and the pole reads `θ' = 20 ± 4.2e-12 1/s`. The tangential dv/dt is `1.344 ± 1.7e-11 m/s^2`, and the normal v²/ρ is `134.4 ± 1.6e-11 m/s^2`. The curvature is `2.97619 ± 5.1e-13 1/m`, so ρ = 0.336 m, the rim's radius.

### [A car speeding up through a bend](preset:CAR_THROUGH_A_BEND)

Load it (`python3 -m viz --preset CAR_THROUGH_A_BEND`). A car goes round a bend of radius 120 m and speeds up along the path. The run stops at 9 s.

At 1 s the pole reads `θ' = 0.1125 ± 6.6e-16 1/s`, `a_r = -1.51875 ± 9.8e-15 m/s^2` and `a_θ = 1.5 ± 9.8e-15 m/s^2`. The radial part is -rθ'², the centripetal acceleration, and the tangential part is the 1.5 m/s² the car gains each second.

At the stop, 9 s, the car reads `r = (118.379 ± 1.8e-13, 100.343 ± 1.3e-13) m`, `v = (4.17702 ± 3.6e-14, 25.1556 ± 4e-14) m/s` and `a = (-5.09985 ± 1.6e-14, 2.36736 ± 8.5e-15) m/s^2`. The speed reads `25.5 ± 5.4e-14 m/s`, T reads `(0.163805 ± 1.7e-15, 0.986493 ± 3.7e-15)`, and the tangential dv/dt is `1.5 ± 2.9e-14 m/s^2`. The normal v²/ρ is `5.41875 ± 4e-14 m/s^2`, and ρ = 120 ± 1.4e-12 m, the curvature `0.00833333 ± 9.4e-17 1/m`. The pole reads `θ' = 0.2125 ± 1.6e-15 1/s`.

### [The projectile decomposed](preset:PROJECTILE_DECOMPOSED)

Load it (`python3 -m viz --preset PROJECTILE_DECOMPOSED`). A ball thrown at 20 m/s and 45° up from level ground, as in Tier 1's first launch. The run stops at 2.886 s.

At the stop the ball reads `r = (40.8142 ± 8.6e-14, -0.0820971 ± 2.5e-7) m`, `v = (14.1421 ± 2.4e-14, -14.199 ± 1.8e-7) m/s` and `a = (0, -9.82022 ± 6e-8) m/s^2`. The speed reads `20.0403 ± 1.3e-7 m/s`. T reads `(0.705686 ± 4.3e-9, -0.708525 ± 1.3e-8)` and N reads `(-0.708525 ± 3e-8, -0.705686 ± 4.8e-8)`. The tangential dv/dt is `6.95787 ± 1.7e-7 m/s^2` and the normal v²/ρ is `6.92999 ± 8.4e-8 m/s^2`. The osculating circle has `ρ = 57.9528 ± 1.4e-6 m`, its curvature `0.0172554 ± 4.2e-10 1/m`, and its centre at `(-0.246787 ± 2.8e-6, -40.9786 ± 4e-6) m`. About the pole, `a_r = 0.0197532 ± 6e-8 m/s^2` and `a_θ = -9.8202 ± 6e-8 m/s^2`.

### [A point on a rolling wheel](preset:CYCLOID_CUSP)

Load it (`python3 -m viz --preset CYCLOID_CUSP`). A point on the rim of a rolling wheel traces a cycloid. At t = 0 it stands at the cusp, where the speed is zero. The run reads `v = (|x| ≤ 4.1e-14, |x| ≤ 3e-14) m/s` and `a = (|x| ≤ 1.4e-13, 134.4 ± 1.8e-13) m/s^2`, and the sandbox refuses the split: "the speed |x| ≤ 5e-14 m/s may be zero: T is undefined there (A1.21)".

At the stop, 0.628 s, the point reads `r = (4.2223 ± 7.2e-15, 6.81821e-6 ± 5.6e-16) m`, `v = (0.000136364 ± 1.1e-13, -0.0428102 ± 9.6e-14) m/s` and `a = (-0.856205 ± 1.5e-12, 134.397 ± 2.3e-13) m/s^2`. The speed reads `0.0428105 ± 9.6e-14 m/s`, and T reads `(0.0031853 ± 2.5e-12, -0.999995 ± 4.4e-12)`. The tangential dv/dt is `-134.399 ± 5.9e-10 m/s^2`, the normal v²/ρ is `0.428105 ± 3.4e-10 m/s^2`, and the curvature `233.588 ± 1.9e-7 1/m` gives ρ = `0.00428105 ± 3.4e-12 m`. Near the cusp the osculating circle is almost a point.

### [The Moon's centripetal acceleration](preset:MOON_CENTRIPETAL)

Load it (`python3 -m viz --preset MOON_CENTRIPETAL`). The Moon goes round the Earth on a circle of radius 3.844e8 m. The run stops at 2361600 s, 27.33 days, one orbit.

At the stop the Moon reads `r = (3.84399e8 ± 5.5e4, 1.02839e6 ± 4.6e3) m`, `v = (-2.73727 ± 0.013, 1023.15 ± 0.14) m/s` and `a = (-0.00272332 ± 4e-7, -7.28578e-6 ± 3.3e-8) m/s^2`. The speed reads `1023.16 ± 0.14 m/s`, and T reads `(-0.00267532 ± 1.3e-5, 0.999996 ± 0.00027)`. The normal v²/ρ is `0.00272333 ± 1.2e-6 m/s^2`, the osculating circle has `ρ = 3.844e8 ± 2.6e5 m` and the curvature `2.60146e-9 ± 1.8e-12 1/m`. About the pole, `a_r = -0.00272333 ± 1.2e-6 m/s^2` and `θ' = 2.6617e-6 ± 1.5e-9 1/s`.

### [The Moon's centripetal acceleration, from Newton's law](preset:MOON_CENTRIPETAL_AS_NEWTON)

Load it (`python3 -m viz --preset MOON_CENTRIPETAL_AS_NEWTON`). The same clock, the same 2361600 s stop.

At the stop the Moon reads `r = (3.82317e8 ± 1.8e-6, 1.03797e6 ± 1.4e-6) m`, `v = (-2.76279 ± 4.9e-12, 1017.62 ± 2.3e-12) m/s` and `a = (-0.00270861 ± 1.5e-17, -7.35375e-6 ± 9.7e-18) m/s^2`. The speed reads `1017.62 ± 2.4e-12 m/s`, and the osculating circle has `ρ = 3.82319e8 ± 5.7e-6 m`. About the pole, `r = 3.82319e8 ± 2e-6 m` and `a_r = -0.00270862 ± 4.2e-17 m/s^2`. The first Moon preset reads `r = 3.844e8 ± 5.5e4 m` and `a_r = -0.00272333 ± 1.2e-6 m/s^2`, so the two orbits differ in radius and in speed. The explainer gives the cause of the difference.

### [Newton's polygon](preset:NEWTONS_POLYGON)

Load it (`python3 -m viz --preset NEWTONS_POLYGON`). A body on a path of straight segments, kicked once per segment: 6, 12, 24 and 48 kicks a turn, each path drawn beside the others. The run stops at 2361600 s.

At the stop the 48-kick path reads `r = (3.84333e8 ± 5.3e4, 1.02546e6 ± 4.6e3) m`, `v = (-66.8698 ± 2.1, 1020.24 ± 0.14) m/s` and `a = (0, 0) m/s^2` between the kicks, with speed `1022.43 ± 0.27 m/s` and T = `(-0.0654031 ± 0.002, 0.997859 ± 0.0004)`. The 6-kick path reads speed `977.042 ± 0.2 m/s` and T = `(-0.5 ± 0.0003, 0.866025 ± 0.00029)`. Between the kicks the acceleration is zero, so the tangential and normal parts are zero. At each kick the sandbox gives no unique normal, because the curvature is zero there: "N: none, rho unbounded (infinite at an inflection); the curvature's range holds zero (A1.22)".

### [Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA)

Load it (`python3 -m viz --preset HUYGENS_CENTRIFUGA`). A ball goes round a circle of radius 1 m, and a stone is let fall beside it. The run stops at 2.01 s.

At the stop the ball reads `r = (0.999927 ± 0.0048, 0.0121187 ± 0.0048) m`, `v = (-0.0379556 ± 0.015, 3.13176 ± 0.0026) m/s` and `a = (-9.80865 ± 0.061, -0.118877 ± 0.047) m/s^2`. The speed reads `3.13199 ± 0.0027 m/s`. The normal v²/ρ is `9.80938 ± 0.079 m/s^2`, with ρ = `1 ± 0.0098 m`, so the centripetal acceleration is the same whether it is read from v²/ρ or from the circle's curvature. The stone reads `x = (2, -19.3056 ± 0.04) m` and `v = (0, -19.7168 ± 0.03) m/s`.

### [An S-bend](preset:S_BEND)

Load it (`python3 -m viz --preset S_BEND`). A car drives along a sine-shaped road at 15 m/s along x. The run stops at 13.34 s.

At the stop the car reads `r = (200.1 ± 5.7e-14, 0.0628317 ± 1.3e-13) m`, `v = (15, 9.42473 ± 7e-14) m/s` and `a = (0, -0.0139528 ± 2.8e-14) m/s^2`. The speed reads `17.7151 ± 4.3e-14 m/s`, and T reads `(0.846734 ± 2.3e-15, 0.532016 ± 5e-15)`. The tangential dv/dt is `-0.00742312 ± 1.5e-14 m/s^2` and the normal v²/ρ is `0.0118143 ± 2.4e-14 m/s^2`. The curvature is `-3.76461e-5 ± 7.5e-17 1/m`, so the osculating circle has `ρ = 26563.2 ± 5.3e-8 m`, with its centre at `(14332.1 ± 7.7e-8, -22491.9 ± 1.6e-7) m`.

## 13. A stone let go from a mast: [Stone from the mast](preset:STONE_FROM_THE_MAST)

Galileo's ship, with a stone let fall from its masthead. The stone keeps the ship's velocity at release, so it lands at the foot of the mast only if nothing acts on it along x.

### [Stone from the mast](preset:STONE_FROM_THE_MAST)

Load it (`python3 -m viz --preset STONE_FROM_THE_MAST`). A ship sails at 5 m/s, and a stone is let go from the masthead at (0, 20) m with the ship's velocity. The Earth's pull acts under the scene (`scene.set_planet("earth")`). A watch asks when the stone reaches y = 0 m, and the scene stops at 2.5 s.

At the start the stone reads `x = (0, 20) m` and `v = (5, 0) m/s`, and the mast's foot, a path, runs from (0, 0) m at 5 m/s. The system's mechanical energy reads `208.904 ± 1.3e-6 J`, and its angular momentum `-100 kg m^2/s`.

The watch `Stone from the masthead reaches y = 0 m` is validated with the window `2.019 ± 0.0011 s`, and the explainer's calculator gives the landing at 2.01822 s, inside that window. The stone lands 10.09 m along, by hand 5 × 2.01822 = 10.0912 m, and the foot has moved the same distance.

At the stop, 2.5 s, the stone reads `x = (12.5 ± 3.7e-8, -10.6758 ± 0.013) m` and `v = (4.99998 ± 2e-8, -24.5505 ± 9.2e-7) m/s`. The foot reads `x = (12.5 ± 5.4e-15, 0) m`. The two places agree along x to 4e-8 m, so the stone lands under the foot. The system's mechanical energy reads `209.024 ± 0.13 J`, against its start.

The system's momentum and angular momentum are not kept. The run reads `law momentum: changes, as the environment allows, from t = 0.001 ± 2.2e-19 s`, and the same for angular momentum, because the planet's pull acts from outside the stone. The energy law is kept, since the pull's force is the negative gradient of its energy.

The Relative motion tab needs two bodies, and the foot is a path, so the run gives no relative reading for this scene.

## 14. Galileo's folio 116v: [Galileo's folio 116v flights](preset:GALILEOS_FOLIO_116V_FLIGHTS)

Galileo's folio 116v gives the distances of bodies that slide and bodies that roll down a plane from several heights. Ten bodies are set on the plane here, five sliding and five rolling, and the run reads each one's place and velocity against the folio's distances.

### [Galileo's folio 116v flights](preset:GALILEOS_FOLIO_116V_FLIGHTS)

Load it (`python3 -m viz --preset GALILEOS_FOLIO_116V_FLIGHTS`). Five bodies slide and five roll, starting from heights of 1000, 828, 800, 600 and 300 punti. The run stops at 0.45 s.

At 0.2 s the body that slides from 1000 reads `x = (0.859349 ± 2.7e-9, 0.582407 ± 0.0005) m` and `v = (4.29675 ± 1.4e-8, -1.96404 ± 3.7e-8) m/s`.

Every body reaches y = 0 m at the same moment. The watch for each reads `window 0.3985 ± 0.00051 s`, validated, for all ten. At the stop, 0.45 s, the body that slides from 1000 reads `x = (1.93354 ± 6.4e-9, -0.214873 ± 0.0012) m` and `v = (4.29674 ± 1.5e-8, -4.4191 ± 8.8e-8) m/s`. At 0.45 s the ten bodies share one height and one vertical velocity, `y = -0.214873 ± 0.0012 m` and `v_y = -4.4191 ± 8.8e-8 m/s`.

The evidence lines set each body's distance against the folio's. For the body that slides from 1000 the model gives `d = sqrt(4 h H) = 1819.89`, against Folio 116v's `1500 ± 21.1`, a distance of 15.14 sigma in the measurement's own sigma. The law omits the rotation, and the difference of the sliding and rolling landings, `281.80`, is carried as its model error: combined with the measured sigma, `sqrt(21.1² + 281.8²) = 282.59`, the separation is 1.13 sigma, and the sandbox's verdict reads "agrees" beside it (the rule: 3 sigma agree, 5 sigma disagree, read in the combined sigma, which the sandbox names). The stage quotes both as the run gives them. For the body that rolls from 1000, the model gives `d = sqrt(4 h H / (1 + k)) = 1538.09`, against `1500 ± 21.1`, a distance of 1.80 sigma.

## 15. Handedness: [Right-hand wheel](preset:RIGHT_HAND_WHEEL), [Mirror helix](preset:MIRROR_HELIX), [A left-handed world](preset:LEFT_HANDED_WORLD), [Galileo's flat cross product](preset:FLAT_CROSS_PRODUCT), [Handedness sweep](preset:HANDEDNESS_SWEEP)

A plane has two senses of turning, and a helix in space has two as well. The flat cross product r × v, in a plane, is the single number r_x v_y - r_y v_x: its sign gives the sense of turning, and its size twice the area swept per unit time. In space the cross product is a vector, and the mirror image of a helix turns the other way.

### [Right-hand wheel](preset:RIGHT_HAND_WHEEL)

Load it (`python3 -m viz --preset RIGHT_HAND_WHEEL`). A valve on a circle of radius 0.5 m starts at (0.5, 0) m moving at (0, 1) m/s, with a = (-2, 0) m/s² pulling it to the centre. Its curvature is 2 1/m. By hand the flat cross product at the start is r_x v_y - r_y v_x = 0.5 × 1 - 0 = 0.5 m²/s, positive, so the valve turns counterclockwise. The run stops at 3 s.

At 3 s the valve reads `r = (0.480085 ± 1.7e-15, -0.139708 ± 1.4e-15, 0) m`, `v = (0.279415 ± 2.8e-15, 0.96017 ± 3.3e-15, 0) m/s` and `a = (-1.92034 ± 6.5e-15, 0.558831 ± 5.6e-15, 0) m/s^2`. The speed reads `1 ± 4.3e-15 m/s`, T reads `(0.279415 ± 4e-15, 0.96017 ± 7.4e-15, 0)`, and the curvature `2 ± 4.2e-14 1/m`.

### [Mirror helix](preset:MIRROR_HELIX)

Load it (`python3 -m viz --preset MIRROR_HELIX`). Two valves start at (0.5, 0, 0) m with v = (0, 1, 0.6) m/s and v = (0, 1, -0.6) m/s. Each has the same speed, 1.16619 ± 4.5e-16 m/s, and the same curvature, 1.47059 ± 2.3e-15 1/m. The first climbs a right-handed helix, and the second the mirror image of it. The run stops at 3 s.

At 3 s the right-handed valve reads `r = (0.480085 ± 1.7e-15, -0.139708 ± 1.4e-15, 1.8 ± 1.2e-15) m` and `v = (0.279415 ± 2.8e-15, 0.96017 ± 3.3e-15, 0.6 ± 1.2e-16) m/s`, with T = `(0.239597 ± 3.3e-15, 0.823339 ± 5.7e-15, 0.514496 ± 2e-15)`. The mirror valve reads `r = (0.480085 ± 1.7e-15, -0.139708 ± 1.4e-15, -1.8 ± 1.2e-15) m` and `v = (0.279415 ± 2.8e-15, 0.96017 ± 3.3e-15, -0.6 ± 1.2e-16) m/s`, with T = `(0.239597 ± 3.3e-15, 0.823339 ± 5.7e-15, -0.514496 ± 2e-15)`. The two places are mirror images across the plane z = 0, and the two T vectors differ only in their z components.

### [A left-handed world](preset:LEFT_HANDED_WORLD)

Load it (`python3 -m viz --preset LEFT_HANDED_WORLD`). The valve of the right-hand wheel, set in a world whose frame is left-handed. At 3 s the valve reads the same numbers as the right-hand wheel to every digit printed: `r = (0.480085 ± 1.7e-15, -0.139708 ± 1.4e-15, 0) m`, `v = (0.279415 ± 2.8e-15, 0.96017 ± 3.3e-15, 0) m/s`, with speed `1 ± 4.3e-15 m/s` and curvature `2 ± 4.2e-14 1/m`. The frame's handedness changes no reading of the motion here.

### [Galileo's flat cross product](preset:FLAT_CROSS_PRODUCT)

Load it (`python3 -m viz --preset FLAT_CROSS_PRODUCT`). A ball thrown from (4, 3) m at (-2, 6) m/s, under the Earth's pull, stopped when it reaches y = 0 m. At the start its flat cross product is 4 × 6 - 3 × (-2) = 30 m²/s by hand, positive.

At the stop, 1.604 ± 4.5e-16 s, the ball reads `x = (0.792 ± 4.5e-13, |x| ≤ 0.0089) m` and `v = (-2, -9.75164 ± 9.5e-8) m/s`. The watch `Ball reaches y = 0 m` is validated with the window `1.604 ± 0.0011 s`. By hand, with the ball's place at the stop, its flat cross product is 0.792 × (-9.75164) - 0 × (-2) = -7.7233 m²/s, negative. The sign has changed, since the ball's velocity has turned past the direction of its place.

### [Handedness sweep](preset:HANDEDNESS_SWEEP)

Load it (`python3 -m viz --preset HANDEDNESS_SWEEP`). Four valves start at (0.5, 0) m on circles of radius 0.5 m, turning at 2, -2, 4 and -4 rad/s. Their starting speeds are 1, 1, 2 and 2 m/s, and their curvatures 2 1/m. The run stops at 0.786 s.

At the stop the valve turning at 2 rad/s reads `r = (-0.000601836 ± 4e-16, 0.5 ± 6.2e-16) m`, `v = (-0.999999 ± 1.3e-15, -0.00120367 ± 8e-16) m/s` and `a = (0.00240735 ± 1.6e-15, -2 ± 2.5e-15) m/s^2`. The valve turning at 4 rad/s reads `r = (-0.499999 ± 3.2e-15, -0.00120367 ± 3.4e-15) m`, `v = (0.00481469 ± 1.4e-14, -1.99999 ± 1.3e-14) m/s` and `a = (7.99998 ± 5e-14, 0.0192588 ± 5.3e-14) m/s^2`, with speed `2 ± 1.3e-14 m/s`. Each valve's speed is set by its rate: r θ' = 0.5 × 2 = 1 m/s at 2 rad/s, and 0.5 × 4 = 2 m/s at 4 rad/s.

## 16. Worlds with other laws: [Speeds that do not add](preset:SPEEDS_THAT_DO_NOT_ADD), [A world where the axes talk](preset:A_WORLD_WHERE_THE_AXES_TALK)

Each preset here bends one law of Tier 1 and runs the same motion under the bent law.

### [Speeds that do not add](preset:SPEEDS_THAT_DO_NOT_ADD)

Load it (`python3 -m viz --preset SPEEDS_THAT_DO_NOT_ADD`). Four ships on one line: A at 60 m/s east, B at 60 m/s west, C at 6 m/s east and D at 6 m/s west. Galileo's subtraction gives B's speed seen from A as 120 m/s, and the speed limit of this world is 100 m/s, so the subtraction is bent by the Lorentz rule (A1.13), as the explainer's formula gives: (u - v)/(1 - uv/c'²) with c'² = 10 000 m²/s².

At 1 s, A reads `x = (60 ± 4.4e-13, 0) m` and B `x = (440 ± 5.7e-12, 30) m`, with C at `(6 ± 3.1e-14, 100) m` and D at `(494 ± 5.7e-12, 130) m`. At 4 s, A reads `x = (240 ± 6.9e-12, 0) m`, B `x = (260 ± 2.3e-11, 30) m`, C `x = (24 ± 5.4e-13, 100) m`, and D `x = (476 ± 2.3e-11, 130) m`. The run stops at 4 s.

Seen from A, B's velocity reads `(-88.23529412 ± 2.7e-13, 0 ± 0) m/s`, with speed `88.23529412 ± 2.8e-13 m/s`, where Galileo's subtraction gives 120 m/s. Seen from C, D's velocity reads `(-11.95695496 ± 1.6e-14, 0 ± 0) m/s`, with speed `11.95695496 ± 1.8e-14 m/s`, where Galileo's gives 12 m/s. The slower pair differs from Galileo's answer by less than 0.05 m/s, and the faster pair by 31.8 m/s.

### [A world where the axes talk](preset:A_WORLD_WHERE_THE_AXES_TALK)

Load it (`python3 -m viz --preset A_WORLD_WHERE_THE_AXES_TALK`). A ball thrown at 20 m/s and 45 degrees, in a plane whose axes are coupled by a rate k = 0.1 per second: each step adds -k v_y to the horizontal velocity. The Earth's pull acts on y as before, and a watch on y stops the run where the ball lands. The explainer's cubic for x uses this coupling, and Huygens's hypothesis, that the two axes do not impede each other, is the one this world breaks (A1.5).

At 1 s the ball reads `x = (13.6009 ± 0.0071, 9.28113 ± 0.05) m` and `v = (13.214 ± 0.005, 4.32191 ± 6e-8) m/s`. The calculator's uncoupled path gives `x = (13.5987 ± 9.9e-10, 9.23202 ± 3e-8) m`. The horizontal velocity has fallen from 14.1421 m/s to 13.214 m/s, while the uncoupled one stays at 14.1421 m/s.

At the stop, 2.9 s, the ball reads `x = (39.0365 ± 0.031, |x| ≤ 0.29) m` and `v = (14.1561 ± 0.015, -14.3365 ± 1.8e-7) m/s`. The calculator reads `x = (39.0572 ± 2.5e-8, -0.281846 ± 2.5e-7) m`, which the run's range holds. The watch `Ball reaches y = 0 m` is validated with the window `2.895 ± 0.016 s`, and that window holds the landing.

## 17. Projectiles with air, a cannon, and the norms of a circle: [Vertical throw's apex](preset:VERTICAL_THROW_APEX), [A shot with the air's drag](preset:AIR_PREVIEW), [Galileo's cannon on the tower](preset:GALILEOS_CANNON_ON_THE_TOWER), [A long shot](preset:LONG_SHOT), [A Babylonian diagonal](preset:YBC_7289_DIAGONAL), [Norms around the circle](preset:NORMS_AROUND_THE_CIRCLE)

These six presets extend the launch of section 1: a vertical throw read at its apex, a shot with drag, a cannon on a tower, a shot to 100 km, a diagonal from a clay tablet, and the same speed read in four norms.

### [Vertical throw's apex](preset:VERTICAL_THROW_APEX)

Load it (`python3 -m viz --preset VERTICAL_THROW_APEX`). A ball thrown straight up at 20 m/s from the origin. By hand the apex comes at 20/9.820223 = 2.036613 s, at a height of 20²/(2 × 9.820223) = 20.366 m.

At the stop, 2.037 s, the ball reads `x = (0, 20.3761 ± 0.011) m` and `v = (0, -0.00379497 ± 1.3e-7) m/s`. The velocity is just below zero, so the stop falls one step past the apex.
### [A shot with the air's drag](preset:AIR_PREVIEW)

Load it (`python3 -m viz --preset AIR_PREVIEW`). The launch of section 1 at 20 m/s and 45 degrees, with a quadratic drag of k = 0.005 per metre added. The run stops when the ball reaches y = 0 m.

The watch `Ball reaches v_y = 0 m/s` is validated at `1.3345 ± 0.00051 s`, and `Ball reaches y = 0 m` at `2.7185 ± 0.0016 s`. At the landing the ball reads `x = (34.1073 ± 0.0016, |x| ≤ 0.022) m` and `v = (11.042 ± 2.7e-12, -13.0905 ± 1.7e-7) m/s`. Without drag the same launch lands at 40.8 m (Tier 0's launch of the ball), so the drag takes 6.7 m off the range.

The run carries the drag's model error as `1.19 (first omitted term)`. That error is as large as the effect it measures, so the stage reads the landing as a preview.
### [Galileo's cannon on the tower](preset:GALILEOS_CANNON_ON_THE_TOWER)

Load it (`python3 -m viz --preset GALILEOS_CANNON_ON_THE_TOWER`). Four shots leave a tower 50 m high, each with a horizontal speed set by its label in braccia: `177.713 ± 5.2 m/s` for 1000 braccia, `710.854 ± 21 m/s` for 4000, `1066.28 ± 32 m/s` for 6000, and `1777.13 ± 52 m/s` for 10000. The horizontal speed is 0.177713 m/s per braccia in each case, by hand 177.713/1000. The run stops when the 10000 shot reaches y = 0 m, at 3.192 s.

At the stop each shot reads the same vertical velocity, `v_y = -31.3462 ± 1.9e-7 m/s`, since they fall the same 50 m. The landing is at the same moment for each shot, and the watch for the 1000 and 4000 shots is validated at the window `3.192 ± 0.0011 s`.

The four shots land at `x = (567.261 ± 17, |x| ≤ 0.029) m` for 1000 braccia, `2269.05 ± 67 m` for 4000, `3403.57 ± 1e2 m` for 6000, and `5672.61 ± 1.7e2 m` for 10000. The ranges are proportional to the horizontal speeds, since the time of fall is the same for all four.

### [A long shot](preset:LONG_SHOT)

Load it (`python3 -m viz --preset LONG_SHOT`). Three shots at 45 degrees, to 1 km, 10 km and 100 km. Their launch speeds, read from the run, are `70.0722 ± 2.2e-7 m/s` along each axis for the 1 km shot, `221.588 ± 6.7e-7 m/s` for the 10 km shot and `700.722 ± 2.2e-6 m/s` for the 100 km shot. The run stops at 150 s, after each shot has landed.

The watches for the three shots are validated at `14.2715 ± 0.0016 s`, `45.1295 ± 0.0016 s` and `142.71 ± 0.0016 s`. By hand, 70.0722 × 14.2715 = 1000.0 m, and 700.722 × 142.71 = 100 000 m, so each shot lands at its range.

At the stop the 1 km shot reads `x = (10510.8 ± 3.2e-5, -99965.9 ± 0.74) m` with `v = (70.0722 ± 2.2e-7, -1402.96 ± 9.1e-6) m/s`, and the 100 km shot `x = (105108 ± 0.00032, -5368.49 ± 0.74) m`. The run has no ground, so each shot continues below y = 0 m. The model error for the 1 km shot's top is `0.000771`, the first omitted term of the planet's pull expanded about its surface.

### [A Babylonian diagonal](preset:YBC_7289_DIAGONAL)

Load it (`python3 -m viz --preset YBC_7289_DIAGONAL`). A corner of a square of side 30 m, at (30, 30) m, at rest. The run stops after one step, at t = 0.001 s, and the corner reads `x = (30, 30) m` with `v = (0, 0) m/s` at the stop. The run gives no diagonal, so the diagonal is worked by hand: √(30² + 30²) = 30√2 = 42.42640687 m.

The clay tablet's number, 42;25,35, is 42 + 25/60 + 35/3600 = 42.42638889 in decimal, by hand. Its difference from the diagonal is 0.00001798 m, inside the tablet's half unit in its last place, 1/7200. The tablet's ratio 1;24,51,10 is 1.41421296 by hand, and the diagonal's ratio, √2, is 1.41421356.

### [Norms around the circle](preset:NORMS_AROUND_THE_CIRCLE)

Load it (`python3 -m viz --preset NORMS_AROUND_THE_CIRCLE`). Seven bodies start at the origin, each at 10 m/s, headed at 0, 15, 30, 45, 60, 75 and 90 degrees. The run stops at 1 s.

At 1 s the bodies read `x = (10 ± 7.3e-14, 0) m` at heading 0, `(9.65926 ± 4.1e-14, 2.58819 ± 2.3e-14) m` at 15, `(8.66025 ± 5.7e-14, 5 ± 4.3e-14) m` at 30, `(7.07107 ± 5.7e-14, 7.07107 ± 5.6e-14) m` at 45, `(5 ± 4.3e-14, 8.66025 ± 5.7e-14) m` at 60, `(2.58819 ± 2.7e-14, 9.65926 ± 4.5e-14) m` at 75, and `(|x| ≤ 1.1e-14, 10 ± 7.3e-14) m` at 90. Each place lies on the circle of radius 10 m, so each has the same Euclidean norm.

The velocities match the positions, since the bodies move straight out at constant speed. The stage reads the norms of the places, and their Euclidean lengths of 10 m are all equal. The taxicab norm, in section 18, reads each place by the sum of its two coordinates.

## 18. Two norms, a taxicab circle, and circles of Huygens: [Two norms at once](preset:TWO_NORMS_AT_ONCE), [Taxicab circle](preset:TAXICAB_CIRCLE), [Huygens's theorems on circles](preset:HUYGENS_THEOREMS_ON_CIRCLES), [Acceleration off the centre](preset:ACCELERATION_OFF_CENTRE), [A cycloid's evolute](preset:CYCLOID_EVOLUTE)

Five presets of the families of Tier 1: a path measured by a second norm, a circle in the taxicab metric, Huygens's theorem on circles, a rim point whose acceleration is off the centre, and the evolute of a cycloid.

### [Two norms at once](preset:TWO_NORMS_AT_ONCE)

Load it (`python3 -m viz --preset TWO_NORMS_AT_ONCE`). Body A starts at the origin at (6, 0) m/s, and body B at (30, 40) m at (0, -8) m/s. The run stops at 5 s.

At the stop A reads `x = (30 ± 1.2e-11, 0) m` and B `x = (30, |x| ≤ 9e-12) m`. The two meet at (30, 0) m. The watch `A reaches x = 30 m` is validated with the window `5 ± 0.0011 s`, and the watch `B reaches y = 0 m` with the same window. By hand 6 × 5 = 30 m and 40 - 8 × 5 = 0 m, so each body's own watch is met at the same moment.

### [Taxicab circle](preset:TAXICAB_CIRCLE)

Load it (`python3 -m viz --preset TAXICAB_CIRCLE`). A stone on a path set in the taxicab metric, where distances are |x| + |y| (A1.3 bent to the taxicab norm). It starts at (10, 0) m with v = (-5, 5) m/s and the speed 10 m/s measured in this norm. The run stops at 8 s.

At the start T reads `(-0.5 ± 8.9e-16, 0.5 ± 8.9e-16)`, and the tangential and normal parts of the acceleration are zero: the path is straight along each side. At 8 s the stone reads `r = (10 ± 2e-14, |x| ≤ 1.8e-14) m` with v = (-5 ± 3.6e-15, 5 ± 6.3e-15) m/s, so it is back at its start after one circuit of the taxicab circle. The pole reads `θ' = 0.5 ± 3.8e-15 1/s`.

### [Huygens's theorems on circles](preset:HUYGENS_THEOREMS_ON_CIRCLES)

Load it (`python3 -m viz --preset HUYGENS_THEOREMS_ON_CIRCLES`). Three bodies move at 3 m/s on circles of radius 1, 2 and 4 m, and a faller is dropped from (5, 0) m. The circles' accelerations read `a = (-9, 0) m/s^2` at radius 1 m, `(-4.5, 0) m/s^2` at radius 2 m and `(-2.25, 0) m/s^2` at radius 4 m, each with normal v²/ρ equal to its own v²/r, so the same speed on a smaller circle gives a larger acceleration.

The faller's Events row reads `Faller reaches v_y = -6 m/s` validated at `0.3335 ± 0.00051 s`, and the stop at `Faller reaches y = -1 m` at `t = 0.334 ± 1.2e-16 s`. At the stop the faller reads `x = (5, -1.001 ± 0.0031) m` and `v = (0, -6.012 ± 1.5e-13) m/s`, against the calculator's `x = (5, -1.004 ± 8.9e-16) m`. The window `0.334 ± 0.0011 s` holds that landing.

### [Acceleration off the centre](preset:ACCELERATION_OFF_CENTRE)

Load it (`python3 -m viz --preset ACCELERATION_OFF_CENTRE`). A rim point on a circle of radius 2 m, at rest at (2, 0) m with a = (0, 2) m/s² at the start. Its speed is zero there, so the sandbox refuses the split: T is undefined where the speed may be zero (A1.21). The run stops at 3 s.

At 3 s the point reads `r = (-0.421592 ± 1e-14, -1.95506 ± 4.3e-15) m`, `v = (5.86518 ± 3.9e-14, -1.26477 ± 3.2e-14) m/s` and `a = (5.74938 ± 1.1e-13, 17.174 ± 7.2e-14) m/s^2`. The speed reads `6 ± 4.6e-14 m/s`, and T reads `(0.97753 ± 1.4e-14, -0.210796 ± 7e-15)`. The tangential dv/dt is `2 ± 3.1e-13 m/s^2`, and the normal v²/ρ is `18 ± 3.7e-13 m/s^2`. About the pole, `r = 2 ± 6.7e-15 m` and `θ' = 3 ± 4.9e-14 1/s`.

### [A cycloid's evolute](preset:CYCLOID_EVOLUTE)

Load it (`python3 -m viz --preset CYCLOID_EVOLUTE`). A point on the rim of a cycloid, starting at rest. Its acceleration at the start is `a = (|x| ≤ 1.1e-15, 1 ± 1e-15) m/s^2`, and its speed is zero, so T is undefined there (A1.21). The run stops at 3.1416 s.

At the stop the point reads `r = (3.14241 ± 4e-15, 2 ± 1.4e-15) m`, `v = (2 ± 3.8e-15, -0.000407346 ± 3.6e-15) m/s` and `a = (-0.000407346 ± 2.6e-15, -1 ± 1.3e-15) m/s^2`. The speed reads `2 ± 4.3e-15 m/s`, and T reads `(1 ± 4.3e-15, -0.000203673 ± 1.8e-15)`. The tangential dv/dt is `-0.000203673 ± 4.2e-15 m/s^2`, and the normal v²/ρ is `1 ± 5.5e-15 m/s^2`. About the pole, `r = 3.72488 ± 4.9e-15 m`, `r' = 1.68703 ± 1e-14 m/s` and `θ' = -0.288386 ± 2.5e-15 1/s`.

## 19. The limit: one push, a cart and a car

Push a 20 kg shopping cart and a 1000 kg car with the same 200 N for 2 s. The cart reaches 20 m/s and the car 0.4 m/s. Tier 1 can run that motion if it is told the two accelerations. Build it: New scene > A plane, 2 axes, step `0.001`; Add body, name it `Cart`, type the acceleration (10, 0) and add the change (−10, 0) from `2` s, which brings the sum to (0, 0); add `Car` at (0, 4) m with acceleration (0.2, 0), and add (−0.2, 0) to it also from 2 s; set the stop to `3` s and run. The status bar: `Stopped at t = 3 s; the clock reads 3 ± 3.9e-16 s.` The cart reads `(39.99 ± 0.01, 0) m` at `(20 ± 9.3e-13, 0) m/s` and the car `(0.7998 ± 0.0002, 4) m` at `(0.4 ± 2.2e-14, 0) m/s`. By hand 10 × 2 = 20 m/s and ½ × 10 × 4 + 20 = 40 m; 0.2 × 2 = 0.4 m/s and 0.4 + 0.4 = 0.8 m. Every number is right, and the scene had to be told the 10 and the 0.2. Nothing in it says why one push moves the cart fifty times faster: the Inspector of a body without a mass has no field for a mass or a push, and Tier 1's units are lengths and times alone.

`tests/test_tier1_pushed_cart.py` asks Tier 1 for the push and fails in Tier 1's vocabulary: its particle has no `apply_force` and no mass to divide by. It is marked as an expected failure, strictly. Run it:

```
python3 -m pytest tests/test_tier1_pushed_cart.py -rx
XFAIL tests/test_tier1_pushed_cart.py::test_the_same_200N_push_for_2s_speeds_a_20kg_cart_to_20m_per_s_and_a_1000kg_car_to_0_4 - Tier 1's particle takes no push: it has no apply_force and no mass to divide by
```

### Next

[Tier 2](tier2.md) gives a body a mass and lets forces move it, a = F/m, and runs this cart and car as its first preset.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 3 (vectors) and Lecture 4 (the motion of projectiles, and the monkey and the hunter) and Lecture 5 (circular motion); Huygens, *De vi centrifuga* (1659, published 1703) and *Horologium oscillatorium* (1673), Part III; Galileo, *Two New Sciences* (1638), Third Day, Theorem VI, Proposition VI (the chords), and Fourth Day, Theorem I, Proposition I (the semi-parabola) and Proposition VIII (complementary elevations); Galileo, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day (the stone falling from a moving ship's mast); as cited in `docs/notes/tier_notes/tier1.md`.
