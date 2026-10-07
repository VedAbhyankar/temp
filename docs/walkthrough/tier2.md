# Tier 2 in the sandbox: forces and masses

Tier 1 ended with a 20 kg shopping cart and a 1000 kg car pushed by the same 200 N for 2 s. The sandbox ran their motions once it was told the two accelerations, 10 and 0.2 m/s², and had no word for the push that caused them or for the heaviness that made them differ. Tier 2 gives a body a mass and lets named forces act on it: its acceleration is the net force over its mass, a = F/m, read out of its forces. This walkthrough takes the nineteen Tier 2 presets in an order where each builds on the last: one push on two masses, the second law at one mass, forces that add, the first law, the field and the weight it gives, pushes beside the weight, a force for one step, forces that change on schedule, the third law's pairs and what a push does with the law switched off, and a frame that accelerates. It then builds a scene by hand and ends with what Tier 2 cannot do. At every moment that matters it sets the number worked by hand beside the number the sandbox prints. The physics is argued in `docs/tier_notes/tier2.md`; each preset's explainer gives its own moments in more detail.

**Terms.** The walkthroughs' fixed terms are defined in `docs/walkthrough/tier0.md` and used here as there; Tier 1 added *a vector*, *a component* and *relative motion* (`docs/walkthrough/tier1.md`). Tier 2 adds these. *A body with a mass* is moved by forces: its acceleration is the net force over its mass. Tiers 0 and 1's bodies, whose acceleration is given directly, are *bodies without a mass*. *A named force* is a force under a name of its own, push, wind or thrust, a vector of newtons (1 N = 1 kg m/s²). *The net force* is the vector sum of a body's named forces and its weight. *The field* g is the pull the scene stands in: the planet's real pull, G M / r² toward its centre (A5.27), or a uniform field typed as an idealisation; each body with a mass weighs m g in it, g where the body is. *A pair* is a force on one body and its equal and opposite on another, set, scheduled and ended together.

**Reading the numbers.** Text in `code` is copied from the sandbox, exactly as it prints it, read from a run of the preset at the moment named; numbers outside code are worked by hand. The Readings give each component to 9 significant digits and its radius to 2; the Inspector's readout gives 12 digits, and its Forces table gives each force's components to 8 digits beside its length; the Events table gives the moment noticed and the window to 7 digits and the calculator's moment to 9. A force is written in N, a decimal with no exact binary64 value carrying its rounding as its range from the start: a 2 kg body's weight in a uniform field of 9.8 m/s² is `(0, -19.6 ± 1.8e-15) N`. On the Earth the weight carries the range of the Earth's G M, six parts in a billion: at the ground `(0, -19.640447 ± 1.2e-7) N`.

**The path.**

1. One push, a cart and a car: [One push, a cart and a car](preset:CART_AND_CAR)
2. The second law at one mass: [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED)
3. Forces add as vectors: [Forces add as vectors](preset:FORCES_ADD), [Tug of war on ice](preset:TUG_OF_WAR)
4. The first law: [No net force, no change](preset:FIRST_LAW)
5. The field, and weight: [Heavy and light fall together](preset:MASSES_FALL_TOGETHER), [Launched masses share one path](preset:MASSES_ON_ONE_PATH), [A crate on the Moon](preset:CRATE_ON_THE_MOON)
6. A push beside the weight: [One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY), [A kick in a crosswind](preset:CROSSWIND_KICK)
7. A force for one step: [A cannon's push](preset:CANNON_PUSH)
8. Forces that change on schedule: [A model rocket's thrust](preset:MODEL_ROCKET), [A drone hovers, climbs, and climbs on](preset:HOVER), [A spacecraft docks](preset:DOCKING)
9. The third law: [Skaters push apart](preset:SKATERS_PUSH_APART), [Skaters pull on a rope](preset:PULLED_TOGETHER)
10. The third law switched off: [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW), [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF)
11. A frame that accelerates: [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR)
12. Thought experiments: the third law switched off, mass by pushing, the hammer and the feather, the falling elevator
13. A scene built by hand, and forces under the pointer
14. The limit: two billiard balls

## 1. One push, a cart and a car: [One push, a cart and a car](preset:CART_AND_CAR)

**Load it.** Presets > **Tier 2: One push, a cart and a car**, or `python3 -m viz --preset CART_AND_CAR`. The title reads `Physics engine sandbox: Tier 2, Newtonian dynamics: One push, a cart and a car`. This is Tier 1's limit, answered.

**What is on screen.** The plane, titled `seen from above, x (m) and y (m): one scale on both axes`: no field is set, and on level ground the ground holds each weight up, so the view draws no ground line. The Objects panel lists each body with its mass, `Cart · 20 kg` and `Car · 1000 kg`. The scene toolbar, in a plane, holds the field, here `No field g`, beside two choices later tiers use, `Bodies pass through` (Tier 4) and `Forward Euler` (Tier 5). The Readings' clock line ends with them: `t = 0 s    step = 0.0005 ± 5.4e-20 s    stop: at t = 3 s    field g: none    explicit euler    bodies pass through`. The scene is stepped every 0.5 ms: the push lasts 2 s, and Euler's lag at 0.5 s is then a tenth of a percent of the way the cart has come.

The Readings table gains four columns for a body with a mass: `mass`, `net force (F_x, F_y)`, `length |F|` and `momentum (p_x, p_y)`, a quantity Tier 4 names. At t = 0:

| Body | acceleration (a_x, a_y) | mass | net force (F_x, F_y) | length \|F\| |
|---|---|---|---|---|
| Cart | `(10 ± 1.2e-15, 0) m/s^2` | `20 kg` | `(200, 0) N` | `200 N` |
| Car | `(0.2 ± 2.9e-17, 0) m/s^2` | `1000 kg` | `(200, 0) N` | `200 N` |

By hand, a = F/m: 200/20 = 10 m/s² and 200/1000 = 0.2 m/s². The 1.2 × 10⁻¹⁵ is the rounding of the division (A2.3). No acceleration was typed: it is read from the forces and the mass (A2.8).

**The Inspector of a body with a mass.** Select the cart. In place of acceleration fields the Inspector has a **Mass** field, `20`, chosen before a run, and reads the acceleration out: **Acceleration** `(10 ± 1.2e-15, 0) m/s^2  (F/m)`. The readout below lists `mass m` `20 kg`, `weight m g` `none: no field`, `net force F` `(200, 0) N` and `length |F|` `200 N`. The **Forces** section lists the forces on it now:

| force | components | length |
|---|---|---|
| `push` | `(200, 0) N` | `200 N` |
| `weight m g` | `none (no field)` | `-` |
| `net force` | `(200, 0) N` | `200 N` |

and its **Scheduled changes of force** read `2 s` `push ends`. With the cart selected the plane's caption adds a line, `mass 20 kg;  net force (200, 0) N, |F| = 200 N;  a = F/m = (10, 0) m/s²`. The view draws each named force as a solid arrow labelled with its name, the weight as a dash-dot arrow and the net force as a wide pale band beneath them, every force on one newton scale (View > **Force arrows**).

*t = 0.5.* By hand the cart is at ½ × 10 × 0.25 = 1.25 m, moving at 5 m/s; Euler lags by ½·a·t·dt = ½ × 10 × 0.5 × 0.0005 = 0.00125 m. The sandbox: `(1.24875 ± 0.0013, 0) m` against `(1.25 ± 4.8e-16, 0) m`. The car: `(0.024975 ± 2.5e-5, 4) m` against 0.025 m, at 0.1 m/s.

*t = 1.* The cart's 10 m/s is noticed: `Cart reaches v_x = 10 m/s`, `1 ± 1.3e-16 s`, window `0.9995 to 1.0005 s`, calculator `1 ± 1.2e-16 s`, `validated`, x over the window `4.9900034 to 5.0050016 m`, holding ½ × 10 × 1 = 5 m. The car's 0.2 m/s comes a step later, at `1.0005 ± 1.8e-16 s` in the same window: at 1 s rounding left its velocity a hair below 0.2 m/s.

*t = 2.* The push ends for both, by the schedule. The cart reads `(19.995 ± 0.005, 0) m` at `(20 ± 2.2e-12, 0) m/s`, its net force `(0, 0) N`; the Forces table keeps only `weight m g` and `net force`, and the caption reads `mass 20 kg;  net force (0, 0) N, |F| = 0 N;  a = F/m = (0, 0) m/s²`. The car reads `(0.3999 ± 0.0001, 4) m` at 0.4 m/s. By hand 10 × 2 = 20 m/s and 0.2 × 2 = 0.4 m/s: fifty times the mass, a fiftieth of the speed. The momentum column reads `(400 ± 4.4e-11, 0) kg m/s` for both: 20 × 20 = 1000 × 0.4. The same push for the same time gives each the same momentum.

*t = 3.* `Stopped at t = 3 s; the clock reads 3 ± 3.9e-16 s.` The cart is at `(39.995 ± 0.005, 0) m` against 40 m, the car at `(0.7999 ± 0.0001, 4) m` against 0.8 m. With no force after 2 s, each kept its velocity, and Euler's error stopped growing.

## 2. The second law at one mass: [Blocks pushed by 5 N and 10 N](preset:BLOCK_PUSHED)

Load it. Two 1 kg blocks, one pushed by `(5, 0) N` and one by `(10, 0) N`, stepped every 1 ms: the spec's first Tier 2 scenario. By hand a = 5 and 10 m/s².

**One step.** Press **Step**. By hand the velocities are a·dt, 0.005 and 0.01 m/s, and Euler moved each block through the step at the velocity it began with, none. The sandbox: `(0 ± 2.5e-6, 0) m` at `(0.005 ± 5.4e-19, 0) m/s`, the calculator `(2.5e-6 ± 6.4e-22, 0) m`; and `(0 ± 5e-6, 2) m` at `(0.01 ± 1.1e-18, 0) m/s`. The declared error, ½·a·dt², is the gap to the calculator.

*t = 1.* The block is at `(2.4975 ± 0.0025, 0) m`, ½ × 5 × 1 = 2.5 m less Euler's 0.0025 m; the harder-pushed block at `(4.995 ± 0.005, 2) m`, moving at `(10 ± 1.7e-13, 0) m/s`. Its watch answers in the next step: `Block pushed twice as hard reaches v_x = 10 m/s`, `1.001 ± 2e-16 s`, window `0.999 to 1.001 s`, calculator `1 s`, `validated`, x over the window `4.9800137 to 5.0100063 m`.

*t = 2.* `Block reaches v_x = 10 m/s`, `2 ± 2.6e-16 s`, window `1.999 to 2.001 s`, calculator `2 s`, `validated`, x over the window `9.9800069 to 10.010003 m`. The status bar: `Stopped at t = 2 s; the clock reads 2 ± 2.6e-16 s.` The block is at `(9.995 ± 0.005, 0) m` and the other at `(19.99 ± 0.01, 2) m` at `(20 ± 9.3e-13, 0) m/s`. Twice the force on one mass, twice the acceleration.

## 3. Forces add as vectors: [Forces add as vectors](preset:FORCES_ADD), [Tug of war on ice](preset:TUG_OF_WAR)

**[Forces add as vectors](preset:FORCES_ADD).** Load it. A 1 kg box pulled by two ropes, and a 1 kg ring pulled by the same two and a third. Select the box: its Forces table lists `east` `(3, 0) N` `3 N`, `north` `(0, 4) N` `4 N` and `net force` `(3, 4) N` `5 N`, and the caption reads `mass 1 kg;  net force (3, 4) N, |F| = 5 N;  a = F/m = (3, 4) m/s²`. By hand (3, 0) + (0, 4) = (3, 4) N, √25 = 5 N, toward 53.13° north of east. Select the ring: `back` `(-3, -4) N` `5 N` closes the triangle, and the `net force` reads `(0, 0) N` `0 N`.

*t = 1.* The box is at `(1.4985 ± 0.0015, 1.998 ± 0.002) m` against `(1.5, 2) m`: each axis declares its own ½·aᵢ·t·dt, 0.0015 m and 0.002 m. The ring is at `(6, 0) m`, where it began.

*t = 2.001.* `Stopped when Box reaches y = 8 m; the clock reads 2.001 ± 3.7e-16 s.` Both watches answer in that step, `Box reaches x = 6 m` and `Box reaches y = 8 m`, each `2.001 ± 3.7e-16 s`, window `1.999 to 2.002 s`, calculator `2 s`, `validated`; over the window the box is at x `5.9880041 to 6.0120064 m` and y `7.9840055 to 8.0160085 m`. By hand ½ × (3, 4) × 4 = (6, 8) m at 2 s, 8 m due north of the ring.

**[Tug of war on ice](preset:TUG_OF_WAR).** Load it. A 100 kg crate pulled by `east team` `(520, 0) N` and `west team` `(-500, 0) N`; beside it an identical crate pulled by one `rope` of `(20, 0) N`. Both read `net force (F_x, F_y)` `(20, 0) N` and `acceleration (a_x, a_y)` `(0.2 ± 2.4e-17, 0) m/s^2`. By hand 20/100 = 0.2 m/s²: 1 m/s at 5 s, 10 m at 10 s.

*t = 5.001.* `Crate pulled both ways reaches v_x = 1 m/s`, window `4.999 to 5.001 s`, calculator `5 ± 1.1e-15 s`, `validated`, x over the window `2.4980003 to 2.5010001 m`.

*t = 10.001.* `Stopped when Crate pulled both ways reaches x = 10 m; the clock reads 10.001 ± 1.8e-15 s.` The window, `9.999 to 10.002 s`, holds the calculator's `10 ± 1.8e-15 s`; over it the crate is at x `9.9960003 to 10.004 m`, moving at `1.9998 to 2.0004 m/s`. Both crates read `(10.001 ± 0.001, …) m`: the engine adds the forces first and divides by the mass once, so 520 N against 500 N and 20 N alone are the same arithmetic, bit for bit (A2.4).

## 4. The first law: [No net force, no change](preset:FIRST_LAW)

Load it. A 0.17 kg puck slides at (3, 0) m/s with no force on it. A 20 kg sled moves at (2, 0) m/s between two ropes: select it, and its Forces table lists `rope ahead` `(40, 0) N`, `rope behind` `(-40, 0) N` and `net force` `(0, 0) N`, with the schedule `5 s` `rope behind ends`.

*t = 2.5.* The puck is at `(7.5 ± 2.5e-13, 0) m` and the sled at `(5 ± 3.3e-13, 2) m`. Their velocities read `(3, 0) m/s` and `(2, 0) m/s` with no range at all: with no acceleration Euler adds nothing to a velocity, and the positions carry rounding alone.

*t = 5.* The rope behind lets go. The sled is at `(10 ± 1.3e-12, 2) m`; its Forces table now lists `rope ahead` and the `net force` `(40, 0) N`, and its acceleration reads `(2 ± 2.5e-16, 0) m/s^2`, 40/20.

*t = 6.001.* `Sled reaches v_x = 4 m/s`, window `5.999 to 6.001 s`, calculator `6 ± 7.7e-16 s`, `validated`, x over the window `12.994003 to 13.004001 m`. By hand 10 + 2 × 1 + ½ × 2 × 1 = 13 m.

*t = 8.* `Stopped at t = 8 s; the clock reads 8 ± 1e-15 s.` The puck is at `(24 ± 8.8e-13, 0) m`, still at 3 m/s; the sled at `(24.997 ± 0.003, 2) m` at `(8 ± 6.6e-13, 0) m/s`. By hand 10 + 2 × 3 + ½ × 2 × 9 = 25 m, Euler 0.003 m short. Two forces that cancel are, to the sled, no force at all (A2.6).

## 5. The field, and weight: [Heavy and light fall together](preset:MASSES_FALL_TOGETHER), [Launched masses share one path](preset:MASSES_ON_ONE_PATH), [A crate on the Moon](preset:CRATE_ON_THE_MOON)

**[Heavy and light fall together](preset:MASSES_FALL_TOGETHER).** Load it. The scene stands on the Earth: the toolbar's field reads `The Earth's pull: G M / r², 9.820 m/s² at the ground`, and the clock line `field g: the Earth's pull, G M / r^2, (0, -9.82022 ± 5.9e-8) m/s^2 at the ground`. The toolbar offers `No pull`, `The Earth's pull: G M / r², 9.820 m/s² at the ground`, `The Moon's pull: G M / r², 1.624 m/s² at the ground` and `A uniform field g, an idealisation...`, which asks for the components. A 10 g marble, a 2 kg ball and a 10 kg ball hang at 20 m, 0, 1 and 2 m along. Select the marble: its Forces table reads `weight m g` `(0, -0.098201617 ± 5.9e-10) N`; the 10 kg ball's reads `weight m g` `(-3.0827554e-5 ± 1.9e-13, -98.201617 ± 5.9e-7) N`. By hand the pull 20 m up is G M/(R + h)² = 9.82022 × (1 − 2 × 20/6 371 008.8) = 9.82016 m/s², and m g = 0.0982016, 19.6403 and 98.2016 N: a thousand times the pull on the heavy ball. The 10 kg ball, 2 m along, is pulled back toward the Earth's centre by 2/R of its weight, 3.08·10⁻⁵ N. Each acceleration is W/m = g, `(0, -9.8201617 ± 5.9e-8) m/s^2` for the marble. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

*t = 1.* All three are at `15.094828 ± 0.0049` m up, against the calculator's `15.0899191 ± 1.4e-6` m. Their accelerations read `(0, -9.82017682 ± 1.4e-7) m/s^2`, `(-1.54138007e-6 ± 2.2e-14, -9.82017682 ± 1.4e-7) m/s^2` and `(-3.08276014e-6 ± 4.5e-14, -9.82017682 ± 1.4e-7) m/s^2`: one acceleration down, the pull 4.9 m lower and so 2 × 4.9/R = 1.5·10⁻⁶ of itself stronger, leaning back toward the centre by x/R along.

*t = 2.019.* `Stopped when 10 kg ball reaches y = 0 m; the clock reads 2.019 ± 3e-16 s.` All three landings are noticed in that step, window `2.018 to 2.02 s`, each `validated` against a calculator of `2.01823009 ± 2.2e-6 s`. Over the window each is at y `-0.03511681 to 0.024358098 m`, falling at `-19.836769 to -19.817127 m/s`. By hand √(2 × 20/9.82016) = 2.01823 s at √(2 × 9.82016 × 20) = 19.8193 m/s, the calculator's `-19.8193458 ± 4.2e-5 m/s`. Its ± 2.2e-6 s is what the calculator leaves out by keeping the pull where the fall began, bounded each step (A5.28).

**Compare.** The field holds `0.01, 0.001`. **Run comparison**: at 10 ms every landing is noticed at `2.03 ± 3.8e-16 s` in `2.01 to 2.03 s`, at 1 ms at `2.019 ± 3e-16 s` in `2.018 to 2.02 s`, all `validated`. The error table gives `0.0996538 m` (`10.07×`) and `0.00989256 m` (`1×`) for each ball. By hand Euler's lag is ½ × 9.8202 × 2.03 × 0.01 = 0.09968 m and ½ × 9.8202 × 2.019 × 0.001 = 0.00991 m, less the 2·10⁻⁵ m the pull's growth on the way down adds to the fall, (g²/R) t⁴/12, which the calculator leaves out. A third table, Tier 3's, gives each ball's mechanical energy at the start and end of each run: the 2 kg ball's `392.8077 ± 2.4e-6 J` gains `+1.95764 J` at 10 ms and `+0.194703 J` at 1 ms, ½ m g² t dt.

**[Launched masses share one path](preset:MASSES_ON_ONE_PATH).** Load it. A 0.1 kg and a 10 kg ball launched together at 20 m/s and 45°. *t = 1:* both read `(14.142132 ± 1.6e-8, 9.23694005 ± 0.0049) m`. Tier 1's launched ball, given 9.8 m/s², is 9.24704 m up at 1 s: the Earth's 9.8202 m/s² holds these balls 1 cm lower. *t = 2.882:* both land in one step, window `2.88 to 2.883 s`, calculators `2.88020651 ± 1.2e-5 s`, x over the window `40.729264 to 40.77169 m`: by hand 20²/9.82022 = 40.732 m, Tier 1's path with its fall now caused by a weight.

**[A crate on the Moon](preset:CRATE_ON_THE_MOON).** Load it. The field reads `The Moon's pull: G M / r², 1.624 m/s² at the ground`, and the clock line `field g: the Moon's pull, G M / r^2, (0, -1.62422 ± 9.9e-8) m/s^2 at the ground`. Two 10 kg crates at 5 m; one is pushed level. Select it: `push` `(50, 0) N` `50 N`, `weight m g` `(0, -16.242095 ± 9.9e-7) N` `16.242095 ± 2e-6 N`, `net force` `(50, -16.242095 ± 9.9e-7) N` `52.571909 ± 6.1e-7 N`; the caption: `mass 10 kg;  net force (50, -16.242) N, |F| = 52.572 N;  a = F/m = (5, -1.6242) m/s²`. By hand the Moon's pull 5 m up is 1.62421 m/s², and the weight 10 × 1.62421 = 16.2421 N, a sixth of the Earth's 98.2 N; the push still gives 50/10 = 5 m/s², as on the Earth.

*t = 1.001.* `Pushed crate reaches v_x = 5 m/s`, window `1 to 1.001 s`, calculator `1 ± 3.1e-7 s`, `validated`, over the window x `2.4949992 to 2.5050029 m` and y `4.1862697 to 4.1895197 m`: by hand (2.5, 5 − ½ × 1.62421 × 1²) = (2.5, 4.18790) m.

*t = 2.* The pushed crate reads `(9.99499689 ± 0.005, 1.75320315 ± 0.0016) m` and the dropped one `(0, 1.75320315 ± 0.0016) m`: the push changes the fall by 4·10⁻¹¹ m at most, as the Moon's pull, 10 m along, leans toward its centre.

*t = 2.482.* `Stopped when Dropped crate reaches y = 0 m; the clock reads 2.482 ± 4.2e-16 s.` Both landings: window `2.481 to 2.483 s`, calculator `2.48129828 ± 3e-6 s`, `validated`; the pushed crate is at x `15.375989 to 15.413216 m`. By hand t = √(10/1.62421) = 2.48130 s and ½ × 5 × t² = 15.392 m. Mass is how hard a body is to speed up; weight is the Moon's pull on it.

## 6. A push beside the weight: [One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY), [A kick in a crosswind](preset:CROSSWIND_KICK)

**[One wind, a light and a heavy ball](preset:WIND_ON_LIGHT_AND_HEAVY).** Load it. A 0.5 kg and a 5 kg ball dropped from 20 m, each with a `wind` of `(1, 0) N`. Their accelerations read `(2, -9.8201617 ± 5.9e-8) m/s^2` and `(0.2 ± 1.4e-17, -9.8201617 ± 5.9e-8) m/s^2`. *t = 1:* `(0.998999872 ± 0.001, 15.094828 ± 0.0049) m` and `(0.0998999872 ± 0.0001, 15.094828 ± 0.0049) m`. *t = 2.019:* both land in one step, window `2.018 to 2.02 s`; the light ball is at x `4.0682856 to 4.0803981 m` and the heavy one at `0.40682856 to 0.40803981 m`. By hand ½ × 2 × 2.01823² = 4.0733 m and a tenth of it. The Earth pulls in proportion to the mass, so both fall alike; the wind pushes both alike, so the light ball drifts ten times as far.

**[A kick in a crosswind](preset:CROSSWIND_KICK).** Load it: a solid scene on the Earth, its clock line `field g: the Earth's pull, G M / r^2, (0, -9.82022 ± 5.9e-8, 0) m/s^2 at the ground`. Two 0.45 kg balls kicked at 20 m/s, 45° up; the second carries a `wind` of `(0, 0, 1) N`. Select it: `weight m g` `(0, -4.4191005 ± 2.7e-8, 0) N`, `net force` `(0, -4.4191005 ± 2.7e-8, 1) N` `4.5308332 ± 5.2e-8 N`, and the caption `mass 0.45 kg;  net force (0, -4.4191, 1) N, |F| = 4.5308 N;  a = F/m = (0, -9.8202, 2.2222) m/s²`. *t = 1:* `(14.142132 ± 1.6e-8, 9.23694005 ± 0.0049, 1.10999986 ± 0.0011) m`, moving across at `2.22222165 ± 4.3e-9` m/s; by hand ½ × 2.2222 × 1 = 1.1111 m. *t = 2.882:* both land, window `2.88 to 2.883 s`; the windblown ball is at z `9.2095899 to 9.2352005 m`, by hand ½ × 2.2222 × 2.88021² = 9.2173 m to the side, and along x at the still-air kick's `40.729264 to 40.77169 m`.

## 7. A force for one step: [A cannon's push](preset:CANNON_PUSH)

Load it. Tier 1 launched a ball by giving it 20 m/s; a cannon gives it by pushing. The **Launched ball** is a body without a mass, Tier 1's: its row reads `-` under `mass`, `net force` and `momentum`, and its acceleration, given as the Earth's pull at the origin, reads `(0, -9.82022336 ± 5.9e-8) m/s^2`. The 5 kg **Cannonball** has a force `cannon` `(70710.678 ± 2.6e-11, 70710.678 ± 2.8e-11) N` `100000 ± 8.6e-11 N` beside its `weight m g` `(0, -49.101117 ± 3e-7) N`, scheduled `0.001 ± 1.1e-19 s` `cannon ends`; its acceleration reads `(14142.1356 ± 6.6e-12, 14132.3154 ± 5.9e-8) m/s^2`. By hand F = m·Δv/Δt = 5 × 20/0.001 = 100 000 N along the barrel. This is the spec's third Tier 2 scenario, a push over one short step, so the scene is stepped every 1 ms and the push lasts exactly one step.

**One step.** The push is over: the Forces table keeps `weight m g` and `net force` `(0 ± 5.4e-8, -49.101117 ± 8.9e-7) N`. The cannonball moves at `(14.1421356 ± 3.3e-11, 14.1323154 ± 4.1e-10) m/s`, the launched ball's `(14.1421356 ± 5.1e-15, 14.1323154 ± 5.9e-11) m/s` to every digit, and its momentum reads `(70.7106781 ± 1.6e-10, 70.661577 ± 2e-9) kg m/s`. Euler moved it through the step at its start velocity, none: it reads `(0 ± 0.0071, 0 ± 0.0071) m`, against the calculator's `(0.00707106781 ± 1.6e-14, 0.0070661577 ± 2e-13) m`, 1 cm up the barrel. By hand the ball averaged 10 m/s over the push and went ½ × 20 × 0.001 = 1 cm, while the launched ball went 2 cm. Euler's declared error through the push, ½ × 14142 × 0.001² = 0.0071 m on each axis, is that whole centimetre.

*t = 1.441.* `Cannonball reaches v_y = 0 m/s`, window `1.44 to 1.441 s`, calculator `1.44010326 ± 6.3e-6 s`, `validated`, over the window x `20.343451 to 20.371736 m` and y `10.161875 to 10.190152 m`: the calculator's top, `x = 20.3590645 ± 1.1e-5 m, y = 10.1759967 ± 1.8e-5 m`, 1 cm back along the launched ball's path. By hand 14.1421/9.82022 = 1.44010 s.

*t = 2.882.* `Stopped when Launched ball reaches y = 0 m; the clock reads 2.882 ± 3.7e-16 s.` The cannonball landed a step earlier, `2.881 ± 4.8e-16 s` in `2.878 to 2.882 s`, calculator `2.87970642 ± 1.3e-5 s`, x over the window `40.679766 to 40.750477 m`; the launched ball at `2.882 ± 3.7e-16 s` in `2.88 to 2.883 s`, calculator `2.88020651 ± 1.7e-8 s`, x `40.729351 to 40.771777 m`. The calculators say 40.718 m and 40.732 m: 1.4 cm apart. The cannonball's calculator carries ± 1.3e-5 s, the real pull's variation over its flight (A5.28); the launched ball's given acceleration does not vary, and its calculator carries only the range of the Earth's G M.

## 8. Forces that change on schedule: [A model rocket's thrust](preset:MODEL_ROCKET), [A drone hovers, climbs, and climbs on](preset:HOVER), [A spacecraft docks](preset:DOCKING)

**[A model rocket's thrust](preset:MODEL_ROCKET).** Load it. A 2 kg rocket on the Earth with `thrust` `(0, 50) N`, its `weight m g` `(0, -19.640447 ± 1.2e-7) N` and `net force` `(0, 30.359553 ± 1.2e-7) N`, scheduled `2 s` `thrust ends`. By hand the weight at the ground is 2 × 9.82022 = 19.6404 N, a = 30.3596/2 = 15.1798 m/s²: at burnout, 2 s, 30.3596 m up at 30.3596 m/s. The 30.36 m watch is its height at burnout to the centimetre.

*t = 1.* `(0, 7.58230037 ± 0.0076) m` against the calculator's 7.58989 m.

*t = 2.* Burnout: `(0, 30.3444046 ± 0.015) m` at `(0, 30.3596156 ± 1.2e-6) m/s`; the net force reads `(0, -19.64026 ± 6.3e-7) N` and the acceleration `(0, -9.82012981 ± 3.2e-7) m/s^2`, the pull 30 m up, 2 × 30.34/R = 9.5·10⁻⁶ of itself weaker than at the ground. One step later the way up past 30.36 m is noticed, `2.001 ± 3.7e-16 s` in `2 to 2.002 s`, calculator `2.00001471 ± 1e-6 s`, y over the window `30.329223 to 30.420306 m`.

The rest of the flight is a thrown ball. By hand, with the pull at 30.36 m, it coasts up 30.3596/9.82013 = 3.0916 s more, to 30.3596 + 30.3596²/(2 × 9.82013) = 77.289 m at 5.0916 s, passes 30.36 m again at 8.1831 s and lands at 9.0590 s. The Events table lists the 30.36 m watch twice, `#` `1` and `2`:

| Event | # | noticed at | proven window | calculator |
|---|---|---|---|---|
| `Rocket reaches y = 30.36 m` | `1` | `2.001 ± 3.7e-16 s` | `2 to 2.002 s` | `2.00001471 ± 1e-6 s` |
| `Rocket reaches y = 30.36 m` | `2` | `8.184 ± 1.8e-15 s` | `8.182 to 8.186 s` | `8.18311196 ± 0.00014 s` |
| `Rocket reaches v_y = 0 m/s` | `1` | `5.092 ± 9.7e-16 s` | `5.091 to 5.092 s` | `5.09156334 ± 6.8e-5 s` |
| `Rocket reaches y = 0 m` | `1` | `9.06 ± 1.3e-15 s` | `9.058 to 9.061 s` | `9.05904245 ± 0.00014 s` |

all `validated`. Over the top's window the rocket is at y `77.258991 to 77.319737 m`; on the way down past 30.36 m it falls at `-30.387121 to -30.34782 m/s`, as fast as it rose; at the landing at `-38.979776 to -38.950291 m/s`, the calculator's `-38.9611599 ± 0.00089 m/s`. The calculator's moments carry up to ± 0.14 ms: through the coast it keeps the pull at 30.36 m, and the pull's variation between the top and the ground, 2 parts in 10⁵, is bounded each step and carried (A5.28).

**[A drone hovers, climbs, and climbs on](preset:HOVER).** Load it. A 2 kg drone at 10 m on the Earth. Its rotors are set to its weight there turned round, `hold = -scene.weight(drone.id)`: `rotors` `(0, 19.640385 ± 1.2e-7) N` against its `weight m g` `(0, -19.640385 ± 1.2e-7) N`; the `net force` reads `(0, 0 ± 2.4e-7) N` `1.1825646e-7 ± 1.2e-7 N`, zero with a range on both sides of it, the range of the Earth's G M carried by the weight. Its schedule: `2 s` `rotors = (0, 24.6404 ± 1.2e-7) N` and `4 s` `rotors = (0, 19.6404 ± 1.2e-7) N`.

*t = 1.* `(0, 10 ± 1.2e-7) m` at `(0, 0 ± 2.4e-7) m/s`: hovering. While the acceleration may be zero, the calculator declines to say when the drone reaches 2.5 m/s (A0.11), and logs that it cannot answer.

*t = 3.* From 2 s the net force is 5 N up, a = 2.5 m/s²: the caption reads `mass 2 kg;  net force (0, 5) N, |F| = 5 N;  a = F/m = (0, 2.5) m/s²`. `Drone reaches v_y = 2.5 m/s`, window `2.999 to 3 s`, calculator `3 ± 1.4e-6 s`, `validated`, y over the window `11.245003 to 11.250002 m`: by hand 10 + ½ × 2.5 × 1 = 11.25 m.

*t = 4.* `(0, 14.9975051 ± 0.0025) m` at `(0, 5.00001026 ± 1.1e-6) m/s`. The rotors push its weight at 10 m again, and 5 m higher the drone weighs 2 × 5/R = 1.6·10⁻⁶ of itself less: the net force reads `(0, 3.0812281e-5 ± 3.2e-7) N`. *t = 6:* `Stopped at t = 6 s; the clock reads 6 ± 7.8e-16 s.`, the drone at `(0, 24.997577 ± 0.0025) m`, climbing at `(0, 5.00007189 ± 1.8e-6) m/s` under a net force of `(0, 9.2467831e-5 ± 3.2e-7) N`. Hovering and climbing steadily are one state to the first law; the real pull, weaker with height, adds 6·10⁻⁵ m/s to the climb over the last 2 s.

**[A spacecraft docks](preset:DOCKING).** Load it. A 1000 kg craft with a `thruster` of `(500, 0) N` and three scheduled changes: `10 s` `thruster ends`, `30 s` `thruster = (-500, 0) N`, `40 s` `thruster ends`. Its 40 s run is stepped every 2 ms. By hand a = 0.5 m/s²: 5 m/s and 25 m at 10 s, a 20 s coast to 125 m, and the same 25 m to rest at 150 m.

*t = 5.002.* `Spacecraft reaches v_x = 2.5 m/s`, `#` `1`, window `4.998 to 5.002 s`, calculator `5 ± 6.5e-16 s`, x over the window `6.2400027 to 6.2550013 m`. *t = 10:* `(24.995 ± 0.005, 0) m` at 5 m/s. *t = 25.002:* `Spacecraft reaches x = 100 m`, window `24.998 to 25.004 s`, calculator `25 ± 7.1e-15 s`. *t = 30:* `(124.995 ± 0.005, 0) m`; the Forces table reads `thruster` `(-500, 0) N` and the acceleration `(-0.5 ± 6.5e-17, 0) m/s^2`. *t = 35:* the 2.5 m/s watch's `#` `2`, `35 ± 4.5e-15 s`, window `34.998 to 35.002 s`, x over the window `143.735 to 143.76 m`. *t = 40:* `Stopped at t = 40 s; the clock reads 40 ± 5.2e-15 s.`, the craft at `(150 ± 0.01, 0) m`, its velocity `(4.51028104e-16 ± 1.3e-12, 0) m/s`: at rest. Euler lagged 0.005 m in the first burn and led by as much in the second; the range keeps both.

## 9. The third law: [Skaters push apart](preset:SKATERS_PUSH_APART), [Skaters pull on a rope](preset:PULLED_TOGETHER)

**[Skaters push apart](preset:SKATERS_PUSH_APART).** Load it. A 50 kg and a 100 kg skater, together, push apart with 200 N for half a second, stepped every 0.25 ms. Select each: the light skater's Forces read `push` `(-200, 0) N`, the heavy one's `push` `(200, 0) N`, one name for the two ends of one push, each scheduled `0.5 s` `push ends`. By hand −200/50 = −4 m/s² and 200/100 = 2 m/s².

*t = 0.25.* Both watches answer: `Light skater reaches v_x = -1 m/s` and `Heavy skater reaches v_x = 0.5 m/s`, each `0.25 ± 3.2e-17 s`, window `0.24975 to 0.25025 s`, calculator `0.25 ± 2.7e-17 s`, `validated`. Over the window the light skater is at x `-0.12525016 to -0.12450034 m`, by hand −½ × 4 × 0.0625 = −0.125 m, and the heavy one at `1.0622502 to 1.0626251 m`, 1 + 0.0625 m. The momentum column reads `(-50 ± 6.6e-14, 0) kg m/s` and `(50 ± 6.6e-14, 0) kg m/s`.

*t = 0.5.* The push ends for both. The light skater reads `(-0.49975 ± 0.00025, 0) m` at `(-2 ± 1.1e-13, 0) m/s`, the heavy one `(1.249875 ± 0.00013, 0) m` at `(1 ± 5.6e-14, 0) m/s`; the momenta `(-100 ± 5.6e-12, 0)` and `(100 ± 5.6e-12, 0) kg m/s`. *t = 2:* `(-3.49975 ± 0.00025, 0) m` and `(2.749875 ± 0.00013, 0) m`, against −3.5 m and 2.75 m. One push, equal and opposite: the lighter body moves off twice as fast (A2.15).

**[Skaters pull on a rope](preset:PULLED_TOGETHER).** Load it. The same skaters, 10 m apart, pull on a rope with 30 N: `rope` `(30, 0) N` on the light one, `(-30, 0) N` on the heavy one. By hand 0.6 and −0.3 m/s²; the gap closes at 0.9 m/s², so ½ × 0.9 × t² = 10 at t = 4.714045 s, ½ × 0.6 × t² = 6.667 m from the light one's start.

*t = 2.* `(1.1994 ± 0.0006, 0) m` at 1.2 m/s and `(9.4003 ± 0.0003, 0) m` at −0.6 m/s: twice the distance for half the mass.

*t = 4.715.* `Stopped when Light skater meets Heavy skater along x; the clock reads 4.715 ± 7.5e-16 s.` The window, `4.714 to 4.716 s`, holds the calculator's `4.71404521 ± 2.4e-15 s`; over it the light skater is at `6.6637103 to 6.6721969 m` and the heavy one at `6.6639016 to 6.6681448 m`, moving at `2.8284 to 2.8296 m/s` and `-1.4148 to -1.4142 m/s`. Their momenta read `(141.45 ± 1.2e-11, 0)` and `(-141.45 ± 1.2e-11, 0) kg m/s`: equal and opposite all the way. The meeting point divides the 10 m in the inverse ratio of the masses.

## 10. The third law switched off: [Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW), [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF)

Section 9's pushes came as pairs, and every step checked each pair's sum against zero (A2.18). The two presets here ask what a push does without its reaction. The third law is a promise the author makes in a scene, and a scene may break it before a run (A2.19). Neither scene sets a planet or a field, so no ground and no turning of one enters; the carts and skaters move as on level ice that holds their weight.

Where the switch is. Open the Environment panel and its Third law section. Its box, `A push between two bodies acts on both`, is unticked in both presets; the Universe panel lists the same switch as the bend of A2.19, off. The box is chosen before a run; ticked, a push set between two bodies is made as a pair, as in section 9.

[Skaters push apart with the third law off](preset:SKATERS_WITHOUT_THE_THIRD_LAW). Load it. The skaters of section 9, 50 kg at the origin and 100 kg at (1, 0) m, and the same 200 N push for 0.5 s, stepped every 1 ms. Select the heavy skater: its Forces table lists `push` `(200, 0) N`, scheduled `0.5 s` `push ends`. Select the light skater: it lists no `push`. With the law off the push acts on its first body alone, the heavy one, and the reaction is never made. Open the Environment's Laws: the momentum row reads `changes, as the environment allows` with the reason `the third law is off: a push between two bodies acts on the first alone, so the two bodies' total momentum changes by its impulse (A2.19 bent)`, and the energy row reads `changes, as the environment allows`, with the reason `a push between two bodies does work on both`. Angular momentum stays `kept`: the push lies along x and the bodies lie on the x axis, so there is no torque about the origin.

By hand a = 200/100 = 2 m/s² for the heavy skater and 0 for the light one.

t = 0.25. `Heavy skater reaches v_x = 0.5 m/s` is noticed, `0.25 ± 0.00025 s`, `validated`. The heavy skater is at `(1.06244 ± 6.3e-5, 0) m` against the calculator's `(1.0625 ± 2.3e-17, 0) m`, by hand 1 + ½ × 2 × 0.0625 = 1.0625 m, moving at `(0.5 ± 6.4e-16, 0) m/s`. The light skater is at `(0, 0) m`, at rest. The system's momentum reads `(50 ± 6.6e-14, 0) kg m/s`, kept `False`, against its start of `(0, 0) kg m/s`, and the mechanical energy `12.5 ± 3.3e-14 J`, which is ½ × 100 × 0.5².

t = 0.5. The push ends. The heavy skater is at `(1.24987 ± 0.00013, 0) m` at `(1 ± 5.6e-14, 0) m/s`, the light skater still at the origin. The momentum reads `(100 ± 5.6e-12, 0) kg m/s`, the push's impulse, 200 N × 0.5 s, and the energy `50 ± 5.6e-12 J`, ½ × 100 × 1². Section 9's skaters leave with equal and opposite momenta of magnitude 100 kg m/s. Here one skater carries all of it, and the pair has gained 100 kg m/s from nothing outside it.

t = 2. `Stopped at t = 2 s.` The heavy skater is at `(2.74987 ± 0.00013, 0) m` against 2.75 m, still at 1 m/s, the light skater at the origin, the momentum still `(100 ± 5.6e-12, 0) kg m/s`: with no force the gain stays, and nothing returns it.

The Evidence table sets the run beside Newton's pendulums (the Scholium after the Laws), which bound the imbalance |Δp₁ + Δp₂| / |Δp₁| below 1/32 = 0.03125. This run gives 1, and the table reads `Pushes without the third law: 1 against Newton's pendulums, the changes of motion unequal by 0.03125 (upper limit): 32.00 sigma, excluded`. Section 9's push gives 0 and is allowed.

[A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF). Load it. A `Rear cart` of 50 kg at the origin and a `Front cart` of 50 kg at (1, 0) m, stepped every 1 ms. The rear cart pushes the front one forward with 100 N, `rear pushes front`, and the front cart pushes the rear one forward with 100 N, `front pushes rear`. With the third law on, the second push would be the first's reaction and would point backward. With it off, each of two pushes acts on its first body alone, and both point forward. Select either cart: its Forces table lists one push, `(100, 0) N`. By hand a = 100/50 = 2 m/s² for each.

t = 0.5. Both carts move at `(1 ± 1.3e-15, 0) m/s`, the rear at `(0.2495 ± 0.0005, 0) m` and the front at `(1.2495 ± 0.0005, 0) m`, the gap between them still 1 m. By hand the rear is at ½ × 2 × 0.25 = 0.25 m and the front at 1.25 m. The system's momentum reads `(100 ± 1.3e-13, 0) kg m/s` and its mechanical energy `50 ± 1.3e-13 J`, against a start of zero, `kept False`.

t = 1. `Rear cart reaches v_x = 2 m/s` is noticed, window `1 ± 0.001 s`, `validated`. The carts are at `(0.999 ± 0.001, 0) m` and `(1.999 ± 0.001, 0) m`. The momentum reads `(200 ± 2.7e-13, 0) kg m/s` and the energy `200 ± 5.2e-13 J`. `Front cart reaches x = 2 m` is noticed a step later, `1.0005 ± 0.0015 s`, window 0.999 to 1.002 s: by hand 1 + t² = 2 at t = 1 s.

t = 2. `Stopped at t = 2 s.` The carts are at `(3.998 ± 0.002, 0) m` and `(4.998 ± 0.002, 0) m`, against 4 m and 5 m, at `(4 ± 2.2e-13, 0) m/s`. The momentum reads `(400 ± 2.2e-11, 0) kg m/s` and the energy `800 ± 8.9e-11 J`. By hand the pair gains 2 × 50 × 2 = 200 kg m/s every second, the sum of the two impulses 100 N × 1 s, and 800 J at 2 s, 2 × ½ × 50 × 4². The pair pushes itself along from rest with nothing outside it, a pair of carts that no real pair of carts is. The Evidence table reads `Pushes without the third law: 2 against Newton's pendulums, the changes of motion unequal by 0.03125 (upper limit): 64.00 sigma, excluded`: the imbalance is 2 here because both pushes point the same way, |Δp₁ + Δp₂| = 2 |Δp₁|.

## 11. A frame that accelerates: [An apple in a falling elevator](preset:APPLE_IN_A_FALLING_ELEVATOR)

Newton's laws hold in a frame that is not itself accelerating, and the scene steps in such a frame, its own (A2.10). A passenger in a falling elevator reads the scene from a frame that accelerates. This section reads it from there, and counts the one force more that the frame needs (A2.20).

Load it. Presets > Tier 2: An apple in a falling elevator. A planet is set, the Earth (`scene.set_planet("earth")`): each body weighs the planet's real pull where it is, G M / r² toward the centre, and the field is not uniform. A 1000 kg `Elevator` starts at rest at (0, 100) m and a 0.2 kg `Apple` at rest at (0, 101.5) m, stepped every 1 ms. Nothing holds either one: the cable has snapped, and both fall. Open the Frame tab: its `Frame:` list reads `riding Elevator` and its heading `Read from a frame riding Elevator: the first two laws hold for every body.` The box `count the frame's forces` is ticked and `turning with it` is unticked: the elevator's axes stay parallel to the scene's.

The planet does not turn. The scene's planet is a fixed sphere (A5.27), and the Earth turns at 7.292115 × 10⁻⁵ rad/s. Seen from the turning ground a body gains a centrifugal pull of at most Ω² r and a Coriolis pull of at most 2 Ω |v|, and the sandbox leaves both out. The Readings carry the bound under each body: `the planet's turning, left out: at most 0.0338783 m/s^2` for the elevator at the start, `0.0338784 m/s^2` for the apple, and `0.0353105 m/s^2` for both at 1 s, when each falls at 9.82 m/s and the Coriolis part, 2 × 7.292115 × 10⁻⁵ × 9.82, has added 1.43 × 10⁻³ m/s². The apple's own acceleration in the elevator's frame is 4.6 × 10⁻⁶ m/s², some 7000 times smaller than the bound. The model has no turning, so the bound names the size of what a real elevator's reading would add and the sandbox does not.

What is on screen. At t = 0 the Frame tab reads, for the elevator, `x' = (0, 0) m`, `v' = (0, 0) m/s`, `a' = (0, 0 ± 1.2e-7) m/s^2`: the frame rides it, so it never moves there. Its forces: real `(0, -9819.92 ± 5.9e-5) N`, its weight, and the frame's `(0, 9819.92 ± 5.9e-5) N`. The apple reads `x' = (0, 1.5) m`, real `(0, -1.96398 ± 1.2e-8) N` and the frame's `(0, 1.96398 ± 1.2e-8) N`. By hand the frame force is −m A, with A the elevator's acceleration, the pull per kilogram at 100 m, 9.81992 m/s² down: for the apple 0.2 × 9.81992 = 1.96398 N up, for the elevator 1000 × 9.81992 = 9819.92 N up. Each body's weight and the frame force cancel. The tab's last row for each body reads `unexplained (0, 0 ± 2.4e-7) m/s^2: the laws hold True`: what a' leaves after the forces counted is zero within its range, and the first two laws hold in the frame (A2.20).

t = 0.5. Seen from the ground the elevator is at `(0, 98.775 ± 0.0025) m`, falling at `(0, -4.90996 ± 1.2e-7) m/s`, and the apple 1.5 m above it, at `(0, 100.275 ± 0.0025) m` at the same velocity. By hand the pull per kilogram, 9.81992 m/s², gives a velocity of 4.90996 m/s. Read from the elevator, the apple has `v' = (0, 2.31198e-6 ± 2.4e-7) m/s`: it hangs where it was released, and drifts up at 2.3 micrometres a second, by 0.6 micrometres so far, ½ × 4.624 × 10⁻⁶ × 0.5².

t = 1. `Stopped at t = 1 s.` The elevator is at `(0, 95.095 ± 0.0049) m` at `(0, -9.81992 ± 3.1e-7) m/s`, the apple at `(0, 96.595 ± 0.0049) m` at the same velocity. By hand 100 − ½ × 9.81992 = 95.09 m. Read from the elevator, the apple is at `x' = (0, 1.5 ± 0.0098) m`, with `v' = (0, 4.62396e-6 ± 6.1e-7) m/s` and `a' = (0, 4.62398e-6 ± 2.8e-7) m/s^2`. Its weight reads `(0, -1.96399 ± 2.8e-8) N` and the frame force `(0, 1.96399 ± 2.8e-8) N`: they cancel to six figures, and the seventh is the apple's drift.

The tide. The apple is 1.5 m farther from the Earth's centre than the elevator, where the pull is weaker by 2 g Δh / R, with g = 9.81993 m/s² and R = 6371009 m: 2 × 9.81993 × 1.5 / 6371009 = 4.624 × 10⁻⁶ m/s². The sandbox's a' is `4.62398e-6 ± 2.8e-7 m/s^2`, and the two agree. Its drift in 1 s is ½ × 4.624 × 10⁻⁶ × 1² = 2.3 × 10⁻⁶ m, 2.3 micrometres, inside the position's range of 0.0098 m, so the position reads 1.5 m and the velocity carries the drift. A freely falling box is a frame without weight only while it is small.

Uncount the frame force. In the Frame tab untick `count the frame's forces`, which is `scene.set_fictitious_forces(False)`, and run to 1 s. The forces counted are then the real ones alone. The elevator's row reads `unexplained (0, 9.81993 ± 4.3e-7) m/s^2: the laws hold False`, and so does the apple's. The elevator's a' is 0 while its weight is 9819.93 N, so the first two laws fail in its frame by the whole of A = 9.81993 m/s², and by the same acceleration for every body, since the frame force is proportional to mass. Each a' and each weight keep their values; only the verdict changes. The heading then reads `the first two laws fail for Elevator, Apple`, and each row's last column `no`. Tick the box and the verdict reads `True` again.

## 12. Thought experiments: [Newton's third law switched off](preset:THIRD_LAW_SWITCHED_OFF), [Weighing without weight](preset:WEIGHED_WITHOUT_WEIGHT), [The hammer and the feather on the Moon](preset:HAMMER_AND_FEATHER), [The falling elevator](preset:FALLING_ELEVATOR)

These presets earn the lesson's laws by bending them or by setting them against a measurement. Each explainer gives the full account; here is what to watch for.

**[Newton's third law switched off](preset:THIRD_LAW_SWITCHED_OFF).** Play it with the Environment panel open. After the first step, 0.01 s, the system's momentum reads (0.06, 0) kg m/s, all of it the one-sided pair's, and the Laws table reads momentum *changes, as the environment allows*. At 1 s the pushes end: both light pucks move at 6 m/s, the honest heavy puck at −3 m/s and the one-sided one not at all, and the system carries (6, 0) kg m/s. At 3 s the honest pair's centre of mass is at ⅓ m, where it began, and the one-sided pair's at 5.32 ± 0.01 m, moving at 2 m/s.

**[Weighing without weight](preset:WEIGHED_WITHOUT_WEIGHT).** Play it. At 0.5 s spring A ends with the standard kilogram at 5 m/s and the unknown body at −1.351351351 m/s: their ratio, 3.7 to within 1.1 × 10⁻¹⁴, is the unknown mass in kilograms, found with nothing to weigh against. Rows C and D, ending at 1 s, show the ratios multiplying along a chain: 2 between the 3.7 kg and 7.4 kg bodies, 7.4 between the kilogram and the 7.4 kg body.

**[The hammer and the feather on the Moon](preset:HAMMER_AND_FEATHER).** At 0 s the Inspector reads weights of 2.14396 N, 0.0487265 N and 9745.3 N on the hammer, the feather and the elephant. At 0.5 s all three are 1.39738 ± 0.00041 m up at −0.812108 m/s. At 1.405 s all three landings are noticed in one step, each window holding the calculator's 1.40363 s, *validated*. The Evidence panel sets the engine's prediction, no difference, beside Newton's pendulums and MICROSCOPE.

**[The falling elevator](preset:FALLING_ELEVATOR).** Open the Relative motion tab. At 1 s the apple, seen from the passenger, moves at −1.23305612 × 10⁻⁶ m/s toward the passenger and about 3.08 × 10⁻⁶ m/s upward: the two tides, times 1 s. By 4 s it has come 9.86 µm nearer sideways, its range a few nanometres. Section 11 reads such a fall from the elevator's own frame.

## 13. A scene built by hand, and forces under the pointer

**A body with a mass.** File > **New scene** > **A plane, 2 axes**; type `0.001` as the step. In two or three axes the Objects panel has a box below **Add body**, `A body with a mass, moved by forces`: type the name `Ball`, the mass `2`, the position `0` and `20`, keep the velocity at zero and the shape at a point, and press **Add body with mass**. The list reads `Ball · 2 kg`, the title `Physics engine sandbox: Tier 2, Newtonian dynamics`. A body with a mass on a line is refused: `Adding a body with a mass refused: a body with a mass needs a scene of two or three axes`.

**The field.** In the scene toolbar choose `A uniform field g, an idealisation...` and keep the components it offers, `0, -9.8`: a stand-in for the Earth's pull, with round numbers to work by hand. The clock line ends `field g = (0, -9.8 ± 8.9e-16) m/s^2`, the ball's `weight m g` reads `(0, -19.6 ± 1.8e-15) N`, and the caption `mass 2 kg;  net force (0, -19.6) N, |F| = 19.6 N;  a = F/m = (0, -9.8) m/s²`. Beneath the clock a line reads the bodies with a mass as one system, by quantities Tiers 3 and 4 name.

**Forces.** In the Inspector's Forces section type the name `wind`, the components `1` and `0`, leave **At t** empty and press **Set force**: `wind` `(1, 0) N` `1 N`, and the caption's net force becomes `(1, -19.6) N`, a = (0.5, −9.8) m/s². Type the name `lift`, then in **Length, direction** a length of `19.6` and a direction of `90` degrees, and press **Set**: `lift` `(8.3590468e-16 ± 6.7e-15, 19.6 ± 1.5e-14) N`, cos 90° computed with a range around zero. The net force is now `(1 ± 6.7e-15, 3.5527137e-15 ± 1.7e-14) N`: the lift holds the ball up. With the name `lift` and `1` in **At t**, press **End force**: the schedule reads `1 s` `lift ends`. A force with no name is refused, `Setting a force refused: a force needs a name: push, wind, thrust...`, and so is the end of one the body lacks, `Ending a force refused: Ball has no force named 'push' to end`.

Add the watch `Ball reaches y = 0 m` and stop at it. Step to 1 s: the ball is at `(0.24975 ± 0.00025, 20 ± 5.1e-15) m`, moving at `(0.5 ± 3.4e-15, 1.77635684e-15 ± 8.4e-15) m/s`, blown along and held level. Mid-run the mass and the field are refused: `The mass refused: a mass is chosen before a run and never changes during it (A2.1)` and `The field refused: the field is the scene's, chosen before a run`, the toolbar's field reading `The field is chosen before a run: Reset to change it` as its tooltip. **Run to stop**: `Stopped when Ball reaches y = 0 m; the clock reads 3.021 ± 4.8e-16 s.`, the event in `3.02 to 3.022 s`, calculator `3.02030509 ± 2.6e-15 s`, `validated`, x over the window `2.2785899 to 2.2831211 m`. By hand the lift ends at 1 s, the ball falls 20 m in 2.020305 s, and lands at 3.020305 s, ½ × 0.5 × 3.0203² = 2.2806 m along.

**A pair.** Add a second body with a mass, `Partner`, 4 kg at (3, 20) m. Select the ball: the Forces section's **Acting on** offers `this body alone` and `it and, opposite, Partner`. Choose the second, name the force `rope`, type `6` and `0` and press **Set force**. The ball's table lists `rope` `(6, 0) N`, the partner's `rope` `(-6, 0) N`: one call, two forces (A2.15).

**The pointer.** The selected body carries a ring at the tip of each named force's arrow; drag it and the force follows the pointer, typed to the decimal place one pixel spans, as **Set force** would set it. Drag the wind's ring until it reads 2 N: `wind` `(2, 0) N` `2 N`. A force of a pair is set as the pair. A body with a mass has no acceleration ring: its acceleration is read from its forces. Right-click empty plane: `Add a body at (13.9, 20) m` adds a body without a mass, and `Add a body with a mass of 1 kg at (13.9, 20) m` one with.

## 14. The limit: two billiard balls

A 0.17 kg ball rolls at 2 m/s across a frictionless table at an identical ball 1 m away. On a real table the first stops dead at the contact and the second leaves at 2 m/s. Build it: **New scene** > **A plane, 2 axes**, step `0.001`; add `Cue ball`, 0.17 kg at (0, 0) moving at (2, 0) m/s, and `Object ball`, 0.17 kg at (1, 0); add the watch **meets** `Object ball` along `x`; set the stop to `1` s and run. The status bar: `Stopped at t = 1 s; the clock reads 1 ± 1.3e-16 s.` The watch answered, `Cue ball meets Object ball along x`, `0.5 ± 6.5e-17 s`, window `0.499 to 0.501 s`, calculator `0.5 s`, `validated`: the centres coincided at 0.5 s. Nothing happened there. At 1 s the cue ball is at `(2 ± 2.4e-15, 0) m`, still moving at `(2, 0) m/s`, and the object ball at `(1, 0) m`, at rest. The balls passed through each other: a particle has no size, every force comes from outside (A2.9), and nothing in Tier 2 says what happens where two bodies touch.

`tests/test_tier2_billiards.py` asks Tier 2 for the second ball's 2 m/s and fails on that assertion. It is marked as an expected failure, strictly. Run it:

```
python3 -m pytest tests/test_tier2_billiards.py -rx
XFAIL tests/test_tier2_billiards.py::test_a_ball_rolling_at_2m_per_s_into_an_identical_ball_at_rest_stops_and_sends_it_off_at_2 - Tier 2 has no contact: the balls pass through each other, and the second never moves
```

**Next.** [Tier 3](tier3.md) measures what these forces do: the work each does, the kinetic energy a body carries, the potential energy the field gives it, and the rate of the work, its power. Collisions, and the momentum that the Readings already list, come at [Tier 4](tier4.md).

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 6 (Newton's three laws), Lecture 7 (weight, and weightlessness in free fall) and Lecture 8 (friction, left to Tier 8 here); Newton, *Principia* (1687), the Laws of Motion and Corollary I; NASA's Moon fact sheet for the Moon's 1.62 m/s²; as cited in `docs/tier_notes/tier2.md`.
