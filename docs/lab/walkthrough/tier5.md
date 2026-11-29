# Tier 5 in the sandbox: gravitation and integrators

Tier 3 ended with a ball that gained energy as it fell: stepped every 0.1 s by forward Euler, a 1 kg ball dropped from 490 m had 48.02 J too much after 10 s. Tier 4 ended with bodies that act on each other only when they touch. Tier 5 lets every body with a mass pull every other from a distance, by Newton's law of gravitation, and lets a scene choose the integrator its bodies are stepped by. This walkthrough takes the fourteen Tier 5 presets in order: first the integrators on a falling ball and on a satellite, then the orbits Kepler described, then three bodies, a fall from the Moon's distance, two lead balls, an engine burn, and the uniform field set beside the Newton's law it comes from. It ends by building an orbit by hand. The physics is argued in `docs/notes/tier_notes/tier5.md`; each preset's explainer gives its own moments in more detail.

## Terms

The walkthroughs' fixed terms are defined in `docs/lab/walkthrough/tier0.md` and used here as there: *the simulation*, *the calculator*, *a range*, *agrees*, a step and *dt*, *the declared error*, *a watch*, an event and *its window*, *validated*; Tier 4 added *momentum*, impulse and the system. Tier 5 adds three. *An integrator* is the rule that steps the bodies forward: *forward Euler* (Tier 0's), *symplectic Euler* or *velocity Verlet*. *A pull* is the gravitational force of one body on another. *Undetermined* is the verdict on an event with no calculator to check it against.

## Reading the numbers

Text in `code` is copied from the sandbox, read from a run of the preset at the moment named; numbers outside code are worked by hand. Very large and very small numbers are written in the sandbox's form, `-2.79257943e+10 J` for −27.93 GJ.

## The path

1. Tier 3's failure answered: [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT), [Symplectic Euler drops a ball](preset:SYMPLECTIC_FALL)
2. One satellite, three integrators: [velocity Verlet](preset:SATELLITE_VERLET), [symplectic Euler](preset:SATELLITE_SYMPLECTIC), [forward Euler](preset:SATELLITE_EULER)
3. Kepler's ellipse: [Mercury's ellipse](preset:MERCURY_ELLIPSE)
4. Escape: [Escape speed](preset:ESCAPE_SPEED)
5. Two bodies of comparable mass: [Binary stars](preset:BINARY_STARS), [The Earth and the Moon](preset:EARTH_AND_MOON)
6. Three bodies: [Three bodies on a figure eight](preset:FIGURE_EIGHT)
7. A fall from far away: [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE)
8. Gravitation beside a field: [Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL)
9. A force under gravitation: [An orbit-raising burn](preset:ORBIT_RAISING_BURN)
10. The potential, the field and the force: [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON), and a force law with a curl
11. An orbit built by hand
12. The limit: a tumbling asteroid

## 1. Tier 3's failure answered: [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT), [Symplectic Euler drops a ball](preset:SYMPLECTIC_FALL)

### Load it

Load Tier 5: Verlet keeps the ball's energy, or run `python3 -m viz --preset VERLET_ENERGY_KEPT`. The title reads `Physics engine sandbox: Tier 5, gravitation and integrators: Verlet keeps the ball's energy`, and the scene toolbar shows the integrator, *Velocity Verlet*. The Readings' clock line ends `velocity verlet    bodies pass through`. The scene is Tier 3's *Euler's energy drift*: a 1 kg ball at rest 490 m up in Earth's field, stepped every 0.1 s, stopping at 10 s. The system's line reads `Mechanical energy 4802 ± 7.8e-13 J`: m g h = 1 × 9.8 × 490.

### One step

Velocity Verlet moves the ball by v dt + ½ a dt² and then updates its velocity with the mean of the old and new accelerations. Under a constant acceleration that is the exact motion: ½ × 9.8 × 0.1² = 0.071 m. Press Step.

At t = 0.1 s, the Readings give the ball at `(0, 489.951 ± 2.2e-14) m`, moving at `(0, -0.98 ± 1.9e-16) m/s`, and the calculator's columns hold the same values: `agrees` reads `yes`. The range is rounding alone, since Verlet leaves nothing out under a constant force and declares nothing. Forward Euler, in Tier 3, had the ball still at 490 m after its first step, with a declared radius of 0.071 m.

At t = 5 s, `(0, 367.5 ± 1.9e-12) m` at `(0, -49 ± 7.5e-14) m/s`, as 490 − 4.9 × 25 = 367.5 and 9.8 × 5 = 49.

At t = 10 s, the ball is at `(0, 1.51115231e-12 ± 3.8e-12) m`: zero, within the rounding of a hundred steps. The system's line reads `Mechanical energy 4802 ± 6.4e-11 J, at the start 4802 ± 7.8e-13 J: kept.` Tier 3's run read 4850.02 ± 48.02 J at this moment. The momentum reads `(0, -98 ± 2.7e-13) kg m/s` against `(0, 0)` at the start, *changed*, as it must be: the field pulls from outside the system.

Open the graphs' Energy tab: the mechanical energy is a flat line at 4802 J, where Tier 3's climbed. Choose *Forward Euler* in the toolbar after Reset and run again to see the climb come back.

Symplectic Euler updates the velocity first and moves the ball with the new velocity, so it runs ahead of the true ball by ½ g t dt, the mirror of forward Euler. Load [Symplectic Euler drops a ball](preset:SYMPLECTIC_FALL). After one step the ball is at 489.902 m, its range ± 0.071 m holding the true 489.951 m. At 10 s the ball crosses y = 0 in the last step, the watch's window holding the calculator's 10 s (`validated`), and the system's energy reads 4753.98 ± 48 J against 4802 J at the start: low by ½ m g² t dt = 48.02 J, inside its range. Under a constant force symplectic Euler is no better than forward Euler. Its virtue shows in an orbit.

## 2. One satellite, three integrators

### Load [A satellite under velocity Verlet](preset:SATELLITE_VERLET)

The toolbar shows *Velocity Verlet* and a ticked *gravitation between bodies*; the clock line ends `velocity verlet    bodies pass through    gravitation between bodies`. The Earth, 5.972 × 10²⁴ kg, sits at the origin, drawn at its radius of 6371 km; the Satellite, 1000 kg, is 7136.57 km from the Earth's centre, 765 km up, moving at 7473.4 m/s.

### What is on screen

By hand, a circular orbit at r about a mass M has speed √(GM/r) = √(3.986 × 10¹⁴ / 7.13657 × 10⁶) = 7473.4 m/s and period 2π r / v = 6000 s. Each body's pull is drawn as a dashed arrow, labelled `pull of Earth` and `pull of Satellite`; the arrow legend names it `a pull of gravitation`. In the Readings, both bodies' calculator columns read `none: no closed form` and `agrees` reads `-`. Bodies pulling one another have no motion the scene can work out in closed form, so nothing checks each body step by step (A5.9). What is checked is the system. Its line reads `momentum (0, 7473400 ± 8.2e-10) kg m/s ... Mechanical energy -2.79257943e+10 ± 1.3e6 J`. By hand, −GMm/2r = −3.986 × 10¹⁴ × 1000 / (2 × 7.13657 × 10⁶) = −2.7926 × 10¹⁰ J. The satellite's net force is the pull, `(-7826.11928 ± 0.18, 0) N`: GMm/r² = 7826 N. The Earth feels the same pull the other way, `(7826.11928 ± 0.18, 0) N`, which gives its 6 × 10²⁴ kg an acceleration of `1.31046873e-21` m/s².

At t = 1500 s, a quarter turn. The satellite is at `(670.46946 ± 6.6e2, 7143617.44 ± 7e3) m`. Its ranges are no longer rounding alone: under a force that depends on where the bodies are, the engine estimates its error from two more runs, at half and at a quarter of the step, and declares the estimate (A5.6). The system's energy reads `-2.79257399e+10 ± 1.7e8 J` against `-2.79257943e+10 ± 1.3e6 J` at the start: kept.

At t = 6000 s, one period. The satellite is at `(7136326.08 ± 3.1e2, -59006.1526 ± 5.9e4) m`, its distance from the Earth `7136570.02 ± 2.1e3 m`: on its circle to 2 cm, and 59 km behind its start, a lag of 0.47°. Verlet's orbit keeps its size and runs slightly slow.

At t = 18 000 s, three periods. The satellite is 177 km behind its start, `(7134374.78 ± 2.7e3, -177002.325 ± 1.8e5) m`, still `7136570.14 ± 1.9e4 m` from the Earth. The system's energy `-2.79257943e+10 ± 2.2e8 J`, its start to every digit shown: kept. Open the Energy tab: the energy wavers by a few parts in a million within each turn and comes back.

Load [A satellite under symplectic Euler](preset:SATELLITE_SYMPLECTIC) and run it. The path is an oval: its distance from the Earth swings between 6926 km and 7375 km, 3% each way. The Energy tab shows the energy rising by 0.4% within each turn and returning to −27.926 GJ at the end of each: an oscillation with no drift. At 18 000 s the system's energy agrees with its start.

Load [A satellite under forward Euler](preset:SATELLITE_EULER) and run it to 6000 s. The satellite has left its circle: it is at `(-4071995.4 ± 1.4e7, -11554194.3 ± 4.5e6) m`, 12 123 km from the Earth, and its estimated ranges are 14 000 km wide. The system's line now reads `Mechanical energy: the ranges are too wide to decide it; the run's own, -1.81950972e+10 ± 7.3e5 J, began at -2.79257943e+10 ± 1.3e6 J.` The engine will not state an energy it cannot decide; it gives the energy of the run the integrator made, from its nominal values, and that has risen by 9.7 GJ in one turn. Run to the stop: `-1.33087229e+10 ± 5.7e5 J` at 18 000 s, and the satellite 31 400 km out. Each step adds energy, and the next step starts from a wider orbit: forward Euler's error in an orbit compounds.

Watch the Assumptions panel on the way. At 8820 s, step 147, it flags A5.6, and `tools/run_preset.py SATELLITE_EULER` prints `FLAGGED: the ranges are no longer trustworthy from t = 8820 s`. The World carries a fourth run at an eighth of the step, takes its table of runs to a third column, and reads the remainder that column estimates as a share of the margin the range carries to cover it. On the satellite's velocity that share passes ½ at step 147 (0.501; 1.26 by the stop), while the step's turn stays at 0.079 or less against its limit of 0.379 (A5.32): the run has left the region where the error's expansion in powers of the step holds. The flag is false in one sense: the true circle lies inside the satellite's place and velocity ranges at all 300 steps, since by then they are 4 × 10⁷ m and 3 × 10⁴ m/s wide on each axis. The ranges hold by their width; the estimate behind them has lost its premise (tier notes, When the estimate fails).

The three runs differ in the order of two lines of code and the use of the new acceleration. Choose the integrator in the toolbar after Reset to run any of them on the others' scenes.

## 3. Kepler's ellipse: [Mercury's ellipse](preset:MERCURY_ELLIPSE)

Mercury starts at its nearest to the Sun, 46.0 million km, moving at 58.98 km/s, stepped every 2 hours by Verlet. The Sun is drawn at its radius, 695 700 km; at this scale it is a dot. The view zooms out to the whole orbit, 140 million km across.

At t = 3 794 400 s (43.9 days), Mercury is farthest out: `(-6.97815324e+10 ± 2e6, 137021108 ± 4.3e6) m`, `6.9781667e+10 ± 3.9e6 m` from the origin, moving at `38879.5307 ± 2.2 m/s`. By hand, Kepler's second law keeps r v the same at both ends: 4.6 × 10¹⁰ × 58 980 = 2.713 × 10¹⁵ and 6.978 × 10¹⁰ × 38 880 = 2.713 × 10¹⁵ m²/s. The Sun has moved too, `41797.4849 ± 1.6 m` from where it began, pulled round a small circle of its own by Mercury.

At t = 3 801 600 s, the watch on Mercury crossing y = 0 answers. Its Events row reads `Mercury reaches y = 0 m`, noticed `3801600 s`, window `3794400 to 3801600 s`, calculator `-`, `undetermined: no closed form: bodies pulling one another have none`. The window is proven from the run; with no calculator there is nothing to validate it against.

At t = 7 603 200 s (88 days), back at perihelion: `4.60003601e+10 ± 3.4e5 m` from the origin at `58979.6177 ± 0.36 m/s`. The system's energy reads `-3.78489056e+32 ± 3.2e+28 J`, as at the start.

## 4. Escape: [Escape speed](preset:ESCAPE_SPEED)

Two probes leave the Earth's surface: the Fast probe straight up at 11 185.978 m/s, the escape speed √(2GM/R), and the Slow probe straight down, away from the Earth on its side, at 10 000 m/s. Each starts with a pull of `9819.97343 ± 0.22 N`, 9.82 m/s² on 1000 kg. A watch on the slow probe's velocity stops the scene when it comes to rest.

At t = 9540 s, `Stopped when Slow probe reaches v_y = 0 m/s; the clock reads 9540 s.` The slow probe is `31719595.9 ± 1.5e4 m` from the Earth's centre, its velocity `2.61963065 ± 1.4` m/s, a range that holds zero. By hand, ½v² − GM/R = −GM/r_max gives r_max = 31 726 km. The fast probe is `56087685.2 ± 1.1e4 m` out, moving at `3769.06432 ± 1.5 m/s`; the escape speed at that distance, √(2GM/r), is 3770 m/s. It has exactly enough to keep going, at every distance. The system's energy reads `-1.25696342e+10 ± 1.1e7 J` against `-1.25630495e+10 ± 2.8e6 J` at the start: *kept*, to 5 parts in 10⁴, the error coming from the first steps near the surface where the pull changes fastest.

## 5. Two bodies of comparable mass: [Binary stars](preset:BINARY_STARS), [The Earth and the Moon](preset:EARTH_AND_MOON)

### Binary stars

Two suns, 1 AU apart, each moving at 21 064 m/s. Each circles their common centre at 0.5 AU, and the pair goes round once in 258 days, one year divided by √2. Run it: after 259 days each star is back near its start, and the system's energy agrees with its start to a part in 10¹¹.

### The Earth and the Moon

The Earth starts at rest, the Moon 384 400 km away moving at 1024.53 m/s. The Moon's pull on the Earth, `(1.98049224e+20 ± 4.5e+15, 0) N`, equals the Earth's on the Moon. Run to the stop at 27.29 days and turn on View > Trace path:

At t = 2 358 000 s, the Earth is at `(4.03222792 ± 1.3, 29333612.3 ± 9e2) m`: 29 334 km from where it began. The pair's momentum, the Moon's 7.52 × 10²⁵ kg m/s at the start, belongs to both, and their centre of mass moves at 7.52 × 10²⁵ / 6.045 × 10²⁴ = 12.44 m/s; in 27.29 days that is 29 330 km. The Earth's path is a wave about that drift, swinging round a point 4670 km from its centre; the Moon's is a stretched loop. The Moon is at `(384399672 ± 1e2, 29838845.2 ± 7.3e4) m`: relative to the Earth, (384 400 km, 505 km), back where it started to 0.08°. The month, 2π √(d³ / G(M + m)), is 27.28 days.

## 6. Three bodies: [Three bodies on a figure eight](preset:FIGURE_EIGHT)

No formula gives the motion of three bodies. Chenciner and Montgomery found, in 2000, one motion that repeats: three equal bodies chasing one another round a single figure eight. The preset sets the masses so that G m = 1 m³/s² and steps every 0.01 s.

At t = 0 s, Body A at `(0.97000436 ± 5.6e-17, -0.24308753 ± 1.4e-17) m`, Body B opposite, Body C at the origin moving at twice their speed the other way. The momentum is zero.

At t = 2.11 s, a third of the period. Body A is at `(-0.00127486776 ± 4.9e-6, -0.00135054064 ± 0.00017) m`, where Body C began; Body B at `(0.970793076 ± 0.00015, -0.242114975 ± 0.00038) m`, where A began; Body C at `(-0.969518208 ± 0.00015, 0.243465515 ± 0.00021) m`, where B began. Turn on Trace path: the three follow one curve, a third of a period apart.

At t = 6.33 s, one period. Body A is back at `(0.97188788 ± 1.1e-5, -0.241444515 ± 0.00013) m`. The system's energy reads `-1.92850488e+10 ± 2.6e7 J` against `-1.92850485e+10 ± 8.4e5 J`: *kept*, to 1.4 parts in 10⁸.

### The field they move in

Reset, and press Show the potential field and Show the vector field in the View toolbar (or the View menu). The potential φ at a place is the potential energy per kilogram a test body there would have, φ = −Σ G mᵢ / rᵢ; the field is g = −∇φ, the acceleration it would have. Point at the arrow nearest (0.5, 0.5) m: the card reads φ = −3.2217 J/kg and g = (−1.165, −2.585) m/s², |g| = 2.835 m/s². By hand, with G m = 1 m³/s² for each body: the distances are 0.879 m to A, 1.492 m to B and 0.707 m to C, so φ = −(1/0.879 + 1/1.492 + 1/0.707) = −3.222 J/kg, and g = Σ G mᵢ (xᵢ − x) / rᵢ³ = (0.692 − 0.442 − 1.414, −1.093 − 0.077 − 1.414) = (−1.165, −2.585) m/s². The three wells are the dark patches of the wash; the equipotentials, a step of 1 J/kg apart, crowd round each body, where g is strongest. Every arrow is one length, so each shows the field's direction; its colour shows its size, from about 0.6 m/s² at the corners of the view to over 20 m/s² beside a body, on a log scale, as the colour bar says. Near a body |g| grows as 1/r², and arrows drawn to scale would be a pixel at the corners and the width of the view beside a body.

Choose *Manhattan* in Environment > Space and the potential formulation for gravitation: the wells become diamonds, and grey crosses mark the nodes on the lines x = 0 and y = 0 through Body C, where the taxicab distance |x| + |y| has a kink and the potential has no slope (A5.17). At (0, 0.5) m the card gives φ = −3.399 J/kg and no g. Then switch the toolbar's Axes to 3D: the bodies stay in the plane z = 0, the solid view turns to face it, and the field is drawn on that plane; from above (Top x–z) it is drawn on y = 0, where a new body would be made.

## 7. A fall from far away: [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE)

A probe at rest at the Moon's distance falls straight toward the Earth, stepped every 2 minutes. A radial fall has a closed form, t = √(r₀³/2GM) [√(x(1 − x)) + arccos √x] with x = r/r₀, but the scene follows no calculator under gravitation, so its watches answer undetermined and the explainer sets the closed form beside them. The probe passes halfway at 343 200 s, a step after the closed form's 343 111 s (3.97 days), moving at 1440 m/s, and the geostationary radius at 412 680 s against 412 602 s (4.78 days), moving at 4120 m/s. The first half of the distance takes 82% of the time.

The scene stops at the geostationary radius. Below it the fixed 2-minute step is too coarse for a probe moving kilometres a second toward a 6371 km Earth: run it to the surface (type a stop when the probe reaches x = 6 371 000 m) and the system's energy is off by half. A step that adapts to the motion is a later tier's.

## 8. Gravitation beside a field: [Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL)

Two 1000 kg balls 1 m apart fall 20 m on the Earth, with gravitation between them. Each pulls the other with G m² / d² = 6.6743 × 10⁻⁵ N. Select the left ball: its Forces table gives `pull of Right ball` `(6.6743e-5 ± 4.5e-9, 0) N` beside `weight m g` `(0.00077068885 ± 4.6e-12, -9820.1617 ± 5.9e-5) N`, and the `net force` `(0.00083743185 ± 4.5e-9, -9820.1617 ± 5.9e-5) N`. The weight leans toward the Earth's centre, 0.5 m along: by hand 0.5/6 371 008.8 × 9820.16 N = 7.71 × 10⁻⁴ N, eleven times the pull of the other ball. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0368 m/s² to a body's acceleration, 0.37% of its pull, at 19.8 m/s, the fastest a body moves; the ranges are the model's and leave it out.

At t = 2.02 s, the right ball reaches the ground: `Stopped when Right ball reaches y = 0 m; the clock reads 2.02 ± 2e-16 s.` Each ball moves sideways at `1.69161576e-6 ± 9.1e-12 m/s` and has moved to `0.499998291 ± 9.2e-12 m` from the middle: 1.71 µm toward the other. By hand ½ a t² = ½ × 6.674 × 10⁻⁸ × 2.02² = 0.14 µm of it is the balls' own pull and ½ × 7.71 × 10⁻⁷ × 2.02² = 1.57 µm the Earth's lean. The ranges, 10⁻¹¹ m, resolve both. Cavendish measured G in 1798 by twisting a fibre with the balls' own pull.

## 9. A force under gravitation: [An orbit-raising burn](preset:ORBIT_RAISING_BURN)

The satellite of section 2, with an engine of 23 kN pointing along its velocity for 100 s, stepped every 10 s. Show the force arrows: the "engine" arrow stands beside the pull.

At t = 100 s, the engine stops. The system's momentum reads `(0 ± 49, 9773400 ± 41) kg m/s` against `(0, 7473400 ± 8.2e-10)` at the start: the engine's impulse, 23 000 × 100 = 2.3 × 10⁶ N s, from outside the system. The satellite moves at `9759.5671 ± 0.044 m/s`, a little under 7473.4 + 2300, since the pull was turning and slowing it during the burn. The energy has risen to `-8.12594864e9 ± 1.5e6 J`, the engine's work.

At t = 18 580 s, the satellite crosses y = 0 on the far side and the watch stops the scene: `41894431.5 ± 4.9e3 m` from the Earth, moving at `1666.6089 ± 0.25 m/s`. By hand, an instant burn of 2300 m/s would give an apogee of 42 121 km at 19 233 s; the burn's 100 s and its fixed direction cost 0.5%. The orbit's size followed its energy: a forward burn at the low point raised the high point on the far side.

## 10. The potential, the field and the force: [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON), and a force law with a curl

### Three fields of numbers

Every field of the environment can be read at any place, as a test body of 1 kg would feel it there (`scene.potential_at(x)`, `scene.field_at(x)`). The potential φ is a scalar field, one number at each place, in J/kg: for 10¹² kg at the origin, φ at (3, 4) m is −G M / r = −66.743 / 5 = −13.3486 J/kg. The field g is a vector field, in m/s²: g = −∇φ, the negative gradient, pointing down the slope of φ toward the mass, of size G M / r² = 2.6697 m/s², (−1.60183, −2.13578) m/s² at (3, 4) m. A body of mass m there has the potential energy U = m φ and the force F = m g = −∇U. The sign keeps the energy: as the body moves, U changes at the rate ∇U · v and its kinetic energy at F · v, and with F = −∇U the two cancel.

### The uniform field, from Newton's

Tiers 2 and 3 used a uniform acceleration field: φ = −g · x, U = −m g · x. With g = (0, −g) pointing down that is U = +m g y, m g h at a height h; the minus sign belongs to the vector form. Near a planet's surface Newton's potential is that field to first order: φ(R + h) = −G M / (R + h) = −G M / R + g h − g h² / R + …, with g = G M / R², 9.819973 m/s² for the Earth's 5.972 × 10²⁴ kg and 6371 km. The presets' 9.8 is the standard 9.80665 m/s² rounded, a convention that folds in the Earth's spin and flattening.

### Load it

Load Tier 5: Where the uniform field comes from. The scene is stepped every 0.01 s by *Velocity Verlet*, with gravitation between bodies ticked. The view fits the whole scene, the Earth drawn at its radius of 6371 km with its top at the ground; wheel in on the two balls at the top, 10 m apart, 490 m up. The Environment panel shows two fields. The uniform field's g reads (0, −9.819218 ± 0.00142) m/s², and only the Ball in the uniform field is ticked in it. Gravitation holds the Earth and the Ball pulled by the Earth. The uniform field's g is G M / R² with its range widened down to G M / (R + 490 m)² = 9.818463 m/s², so that it holds the pull at every height the ball will pass (`gravity.surface_field`, A5.21).

At t = 0 s, in the Readings the uniform ball's acceleration is (0, −9.81922 ± 0.00098) m/s², and its calculator columns hold its start. The ball pulled by the Earth has no calculator, `none: no closed form`; its net force, the Earth's pull, is (0, −9.81846 ± 0.00022) N, the bottom of the uniform field's range.

At t = 5 s, the uniform ball is at y = 367.26 m: by hand, 490 − ½ × 9.819218 × 25 = 367.2598 m, and the calculator's range is ½ × 0.00142 × 25 = 0.018 m each way. Newton's ball is at 367.268 m, 8 mm higher, inside that range: its pull, 9.81884 N now, has been below the uniform field's middle value, 9.819218 m/s² on its 1 kg, all the way down to here.

At t = 10 s, both balls cross the ground in the step from 9.99 s to 10 s. In the Events panel the uniform ball's landing is *validated*, its window 9.99 to 10.00 s holding the calculator's 9.99021 ± 0.0029 s; Newton's ball's is *undetermined*. The radial fall's closed form, √(r₀³ / 2 G M) [√(x (1 − x)) + arcsin √(1 − x)] with r₀ = R + 490 m and x = R / r₀, gives 9.990465 s: in both windows and in the uniform ball's calculated range. Newton's ball is at y = −0.935763 m and the uniform ball at −0.960913 m, its calculator's range ± 0.071 m: 2.5 cm apart, inside.

### What m g h leaves out

For the 1 kg ball at 490 m, Newton's rise in potential energy is m G M h / (R (R + h)) = 4811.4169 J and m g h = 4811.7870 J, at g = G M / R². The series' next term bounds the gap: g h² / R = 9.819973 × 490² / 6 371 000 = 0.37008 J, and the gap is 0.3701 J. Each figure carries G's 22 parts per million, 0.108 J, too little to cover the gap; with the bound declared the two agree (`gravity.surface_truncation`). To see the gap in the scene, build the field from the pull at the ground alone: replace `gravity.surface_field(...)` in the explainer's code with `gravity.surface_gravity(earth_mass, earth_radius)`. The uniform ball then lands a step earlier, and at 10 s it is at −0.998671 m with a range of ± 0.011 m; Newton's ball, 6.3 cm higher, lies outside it.

### A force law with a curl

A force given as a law is −∇ of some potential energy only where its curl, ∂F_y/∂x − ∂F_x/∂y, is zero: the curl of a gradient is zero wherever the potential is twice continuously differentiable, and round a small loop a force does work equal to its curl times the loop's area. File > New scene > A plane, 2 axes. In the Environment panel choose Space *Manhattan*. Add a body of 10¹² kg at the origin and one of 1 kg at (6, 8) m, tick *gravitation between bodies*, and set gravitation's formulation to a force. The Laws table's *why* column for energy reads `gravitation in the force formulation in manhattan space has a curl where a member is, 0.0104243 ± 1.6e-06 1/s^2, its range clear of zero, so it is the negative gradient of no energy`. By hand, with d = (−6, −8) m from the light body to the heavy one and |d|₁ = 14 m, curl g = 3 G M (d_y sgn d_x − d_x sgn d_y) / |d|₁⁴ = 3 × 66.743 × 2 / 38 416 = 0.0104243 1/s². Set the formulation to *a potential*: energy is promised again, `every acting field's force is the negative gradient of its energy`, and angular momentum is not, `gravitation's force, -grad U, in manhattan space does not point along the line between the bodies`. In *Euclidean* space the force law's curl agrees with zero, and both formulations promise all three laws. In the potential formulation, place the light body on an axis through the heavy one, at (10, 0) m: the taxicab potential has a kink there, and the scene flags the pull as undefined (A5.17).

## 11. An orbit built by hand

1. File > New scene > A plane, 2 axes.
2. In the Objects panel type a mass of 1e12 kg and press Add body with mass: a heavy body at the origin. Type a mass of 1 kg and a position of (10, 0) m and add a light one.
3. Tick gravitation between bodies in the toolbar and choose *Velocity Verlet*. The integrator is chosen before a run, and mid-run the scene refuses it and states the refusal in the status bar; gravitation, a field of the environment, may be turned on or off at any moment.
4. Give the light body its circular speed, √(GM/r) = √(6.6743 × 10⁻¹¹ × 10¹² / 10) = 2.583 m/s, upward: type 2.583 into v_y, or Alt-drag from the body and watch the speed in the view's title line as you drag.
5. Set the step to 0.05 s and Play. The body circles once every 2π r / v = 24.3 s. The Readings' system line stays kept.

Reset and try a speed of 3 m/s: an ellipse, its far point beyond 10 m. Try 3.66 m/s, the escape speed √(2GM/r): the body leaves for good. Choose *Forward Euler* and run the circle again: it spirals out, and the system line soon says the ranges are too wide to decide the energy.

Every step has its call in code: `set_gravitation(True)`, `set_integrator("velocity verlet")`, `add_body(...)`, `set_velocity(...)`, as the presets' "Build it yourself" sections show.

## 12. One moon, two spaces, two formulations: [A circular orbit in Euclidean space](preset:EUCLIDEAN_ORBIT), [A taxicab orbit, its force a potential's gradient](preset:TAXICAB_ORBIT_BY_POTENTIAL), [A taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE)

The three presets build the same scene and differ in one line each. A 1 kg moon at (6, 8) m, 10 m from a 10¹² kg planet, moving at (−2.06677, 1.55008) m/s, the Euclidean circular speed; Verlet, 5 ms steps. Each runs live for 16 s (the Euclidean one for 12.16 s, half a turn), within the two minutes a preset may take; the full 73 s, three turns, takes eight to thirteen minutes, and was run once and saved with its seed and the content hash of the code (decision 6 of docs/project/plans/decisions.md). The readings below are the saved runs': the Readings' Saved run page plays each, with the moon's saved path drawn over the plane, and `python tools/run_preset.py KEY --saved` prints them. Open the Environment dock (right, beside the Explainer): *Space* shows the metric, the *Gravitation* group its formulation, and the *Laws* table what the environment promises and what the run does.

### Euclidean

*Throughout*, the moon stays within half a millimetre of 10 m from the planet, round once every 24.32 s. The Laws table reads kept three times. Switch the formulation to *a force* and run again: after 20 s the moon reads `(9.82202 ± 0.0012, -1.87819 ± 0.0081) m` either way. In Euclidean space the force law and −∇ of the potential are one force.

### Taxicab, the potential

Under *Space* the metric is *Manhattan*: distance is |Δx| + |Δy|, the potential energy −G M m / (|Δx| + |Δy|), and the force its negative gradient.

At t = 0.005 s, after one step the Laws row for angular momentum reads `changes, as the environment allows` and its kept column `no, from t = 0.005 ± 4.3e-19 s`. The angular momentum is `25.8381 ± 2e-6 kg m^2/s` against 25.83464 at the start: the force points along (−1, −1), 8° off the line to the planet, and has a torque about it.

At t = 33 s, the moon is near its farthest, `(-18.6311 ± 0.2, -19.5072 ± 0.18) m`, 27.0 m out; the angular momentum has fallen to `21.4735 ± 0.71 kg m^2/s`. The energy reads `-1.43317 ± 0.032 J`: kept.

At t = 50 s, coming back in, the angular momentum is `35.0413 ± 3 kg m^2/s`, and its largest, about 36.7, comes at t = 50.6 s. The moon's trail shows a loop with flat sides, the shape of the diamonds on which the potential is the same.

At t = 73 s, energy `-1.42976 ± 0.99 J`, kept. The moon's ranges have grown to 0.95 m along and 1.7 m up: the force jumps each time the moon crosses an axis, where |Δx| or |Δy| has a corner, and the World's estimate grows at each jump. Had a step landed exactly on an axis, the force would have no value there; the step would be refused, with the reason in the status bar (A5.17).

### Taxicab, the force law

Switch the formulation to *a force*, or open the third preset.

At t = 2 s, the angular momentum reads `25.8346 ± 0.00032 kg m^2/s`, as at the start, and the energy `-2.3521 ± 0.00046 J`, against `-1.43021` at the start. The energy row reads `changes, as the environment allows`, from t = 0.005 s.

At t = 73 s, the moon is at `(-69.611 ± 0.017, -24.917 ± 0.0085) m`, 73.9 m out and still climbing. Angular momentum `25.8346 ± 0.025 kg m^2/s`, *kept*; energy `-0.48126 ± 0.00041 J`.

The laws trade places. A potential guarantees energy: the force is a gradient, and the work round any loop is zero. A pull along the line to the planet guarantees angular momentum: it has no torque. In Euclidean space one law does both, because Euclidean space looks the same turned any way (Noether: each symmetry keeps a quantity). Taxicab space does not, and each formulation keeps one law and loses the other. In code: `scene.set_metric("manhattan")`, `scene.set_formulation("gravitation", "potential")`, and `readings.laws(scene)`.

## 13. A field's members and its switch: [A field acts on its members alone](preset:FIELD_WITH_MEMBERS), [The field turned off mid-flight](preset:FIELD_TURNED_OFF)

### Members

Two balls thrown level at 3 m/s, one from 20 m and one from 15 m, on the Earth. In the Environment dock the *Planet's pull* group's acts on row has *Ball in the field* ticked and *Ball out of it* not.

At t = 2 s, the ball in the field reads `(5.99999384 ± 1.4e-8, 0.369476634 ± 0.0098) m`, the calculator's (6, 0.3597) m inside the range: by hand 20 − ½ × 9.82016 × 2² = 0.3597 m, with the pull 20 m up. The ball out of it reads `(6 ± 1.9e-13, 15) m`, level all the way. The Laws table: energy *kept*; momentum and angular momentum `changes, as the environment allows`, from t = 0.001 s, the planet's pull pulling from outside. Tick *Ball out of it* mid-run: from that moment it falls too.

### The switch

A ball thrown at (5, 9.8) m/s on the Earth; the *Planet's pull* group shows `Scheduled: off at 0.5 s`. Type a moment into *at t =*, choose *turn off* or *turn on*, and press Schedule to add another.

At t = 0.5 s, the pull turns off and the schedule line reads `off at 0.5 s (done)`. The ball is at `(2.49999984 ± 1.4e-9, 3.67492768 ± 0.0025) m` moving at `(4.99999904 ± 3.9e-9, 4.88989146 ± 1.4e-7) m/s`, and goes straight on. By hand 9.8 × 0.5 − ½ × 9.82022 × 0.5² = 3.67247 m, and 9.8 − 9.82022 × 0.5 = 4.88989 m/s. The line above the Laws table reads `Checked from t = 0.5 ± 6.5e-17 s, when the environment changed`: each law is judged over a stretch in which the environment is the same.

At t = 2 s, the ball reads `(9.9999984 ± 7.2e-9, 11.0097649 ± 0.0025) m`, the calculator's (10, 11.0073) m in range. All three laws kept since 0.5 s: energy `24.4555145 ± 6.9e-7 J`, the kinetic energy at 5 and 4.88989 m/s. Reset turns the pull back on.

In code: `scene.unregister("uniform field", ball.id)`, `scene.schedule_field("uniform field", decimal("0.5", SECOND), False)`, `scene.set_field_on("uniform field", True)`.

## 14. Thought experiments: [Newton's cannon](preset:NEWTONS_CANNON), [A Trojan asteroid](preset:TROJAN_ASTEROID), [A gravitational slingshot](preset:GRAVITATIONAL_SLINGSHOT), [The Moon's path round the Sun](preset:MOON_AROUND_THE_SUN)

Four scenes of many bodies, each slow to run, since every step works every pull and carries every range: the cannon takes about 0.19 s a step, the Trojan 36 s of processor time for its Jupiter year of 434 steps, 0.07 s a step at first and 0.14 s at the end, measured on 2026-10-07. Each explainer gives the full account; here is what to watch for.

[Newton's cannon](preset:NEWTONS_CANNON). Play it in the plane view, zoomed out to the Earth. Four shots leave the mountain top level. The 3000 m/s shot lands in the window 156.25 ± 0.25 s, holding Kepler's 156.49 s, 467 km round the Earth; the 6000 m/s shot lands at 224.75 ± 0.25 s, 1341 km round, and the scene stops. Select the 7900 m/s shot: 6474.2 km from the Earth's centre, it has fallen 139 km below the mountain's level and still not come down, since the ground curved away beneath it. The 11 200 m/s shot, past the 11 099 m/s of escape, climbs away.

[A Trojan asteroid](preset:TROJAN_ASTEROID). Play it with trails on. Jupiter goes round once. The Trojan at L4 stays 60° ahead of it, at 60.05 ± 0.06° at the end, as far from the Sun as from Jupiter, 778.570 × 10⁹ m each: the equilateral triangle turns as one. The asteroid set 90° ahead slips back to 88.04° and outward by 6 × 10⁹ m.

[A gravitational slingshot](preset:GRAVITATIONAL_SLINGSHOT). Play it. The probe swings round the planet and climbs away; at 70 000 s it moves at 33.9 km/s, at the stop, 140 000 s, at 27.25 km/s. By hand in the planet's frame its speed far away is 19 032 m/s both coming and going; in the scene's frame it came in at 6.04 km/s and leaves at 24.78 km/s. The Laws table reads energy kept throughout: the system's energy, the planet's included, while the probe's own grows.

[The Moon's path round the Sun](preset:MOON_AROUND_THE_SUN). Play it with trails on and zoom to the Earth. At half a month, 1 278 000 s, the Moon sits 370.9 × 10⁶ m from the Earth on the Sun's side; at the stop, a synodic month, it is on the far side again. Zoom out: the Moon's trail and the Earth's lie together on one gently waving curve, every part of it bending toward the Sun.

## 15. The tides: [The two bulges](preset:TIDAL_FIELD_ROUND_THE_EARTH), [Spring and neap tides](preset:SPRING_AND_NEAP_TIDES), [Newton's Sun and Moon](preset:NEWTONS_SUN_TO_MOON), [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE), [The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE)

The tide is the Moon's pull at a point of the Earth less its pull at the centre (A5.41). Load *The two bulges*. The view shows the Moon far to the right, 384 400 km along x, and at the origin a marker for the Earth's centre with four 1 kg drops on a ring of 6371.0088 km. Open the Environment panel: the uniform field reads `(-3.3180e-5, 0) m/s²`, the Moon's pull at the centre reversed, and it holds every body but the Moon. The scene is the frame of the Earth's centre, falling toward the Moon. The Earth's own pull is left out of it, so the tide alone moves the drops.

At t = 3600 s, select Drop 0 deg: it moves outward at `0.00406011 ± 1.5e-8 m/s`, so its acceleration has been 0.00406011 / 3600 = 1.1278 × 10⁻⁶ m/s². By hand, 2 G M R / d³ = 2 × 4.9028 × 10¹² × 6 371 008.8 / (3.844 × 10⁸)³ = 1.0999 × 10⁻⁶ m/s², and the next term, 3 G M R² / d⁴ = 2.7 × 10⁻⁸ m/s², makes up the rest (A5.41). Drop 180 deg moves the other way at `0.00386315 m/s`, and Drop 90 deg inward at `0.00197891 ± 1.3e-10 m/s`, G M R / d³ = 5.499 × 10⁻⁷ m/s² for an hour. The marker at the centre stays put, `0 ± 1.5e-8 m/s`; the Moon is given by its G M, so G's range is not in the pull (A5.43). The Laws table reads momentum *changes, as the environment allows*: the uniform field pulls from outside.

At t = 21600 s, the scene stops. The drop under the Moon has moved 263.097 m outward and the far drop 250.333 m, so the ring's diameter along the line has grown by 513.430 m; by hand ½ (1.12781 + 1.0731) × 10⁻⁶ × 21 600² = 513.4 m. Across it has shrunk by 256.466 m. Read the places at full precision: the readings' six digits show 6.37127 × 10⁶ m, which hides the metres. Two bulges and a waist: the tidal field.

Load *Newton's Sun and Moon*. The Sun is at the origin, the Earth 1 au along x, the Moon new between them. The sandbox draws the bodies; the tide readings are printed by `python tools/run_preset.py NEWTONS_SUN_TO_MOON`, which lists the tide from each source and from both (a sandbox panel for them is later work): `tide from the Moon` 0.535156 ± 4.1e-08 m, `tide from the Sun` 0.245743 ± 1.5e-09 m, `tide from both` 0.780899 ± 9.2e-08 m at cos ψ = 1.0000. Each body is given by its G M, so G's range is in none of them (A5.43). By hand, (3/2)(M / M_E) R⁴ / d³ with M_E / M = 81.3006, R = 6 371 008.8 m and d = 384 400 km gives 0.53516 m. Run the one hour. The Evidence drawer sets the engine beside Newton's *Principia*: the Moon's force over the Sun's, 2.1777 against his 4.4815; gravity over the Sun's force, 1.29615 × 10⁷ against his 12 868 200, 0.72 % apart; gravity over the Moon's, 5.95248 × 10⁶ against his 2 871 400, a factor 2.07. Each verdict reads *undecided*: Newton printed exact deductions. His Moon came from the Bristol Channel's tides, which answer the Moon's period more strongly than the Sun's.

Load *Spring and neap tides*: the same three bodies, stepped every half hour for a synodic month, 29.53 days. Its run takes past two minutes, so the month ships precomputed with its seed (`simulation/presets/runs/SPRING_AND_NEAP_TIDES.json`, decision 6); run it in the sandbox to watch it, or read the record's daily rows. Both tides together read 0.780899 m at the start, 0.296337 m at 7 days (cos ψ = 0.0916, near the first quarter), 0.822846 m at 15 days (the Moon 374 219 km away, nearer than at the start), 0.285197 m at 22 days and 0.782106 m at the end. By hand, spring and neap are 0.535156 ± 0.245743 = 0.780899 m and 0.289413 m, their ratio 2.698. The same month stepped every hour reads the same within 8.7 × 10⁻⁵ m at every row, so Richardson's extrapolation estimates the half-hour run's step error at 2.9 × 10⁻⁵ m, an estimate and no bound (A5.6); the ranges, ± 0.00053 m at the end, are the World's declared error, most of it its truncation estimate. The Evidence drawer sets each gauge's S2 over M2 beside the equilibrium constituents' 0.4643 ± 0.0046, its 1 % an estimate of the Sun's perturbation of the Moon's orbit (Honolulu 0.71 of it, Midway 0.38, Eastport 0.34), and each NOAA gauge's mean range beside the Moon's range at its latitude, H cos² φ: Honolulu's mean range is 0.83 of it, Midway's 0.63, Eastport's 20.7 times, at the mouth of the Bay of Fundy, where the sea's own motion and the basin's resonance, left out of the equilibrium tide (A5.42), take over.

Load *Tides under an inverse cube*. The Universe panel shows A5.3 bent to the power 3. The run report gives the Moon's tide 0.0118262 ± 9.5e-10 m and the Sun's 1.39537e-05 m: by hand 2 (M / M_E) R⁵ / d⁴ = 0.01183 m for the Moon. The Sun's tide is 0.00118 of the Moon's, so the month would have no spring and no neap. Every pull is Newton's times 1 m / d, so in the hour the bodies move on straight lines.

Load *The Moon at half the distance*. At the start the Moon's tide is 4.28125 ± 3.3e-07 m, eight times 0.535156, and both together 4.527 m. Run to the end, 4.96 days: at 214 200 s, cos ψ = 0.0002 and both read 4.03526 ± 0.0028 m; at 428 400 s, the full Moon, 4.56423 ± 0.0074 m. Spring over neap is 1.12, where with our Moon it is 2.70.

## 16. The limit: a tumbling asteroid

An elongated asteroid, two lumps joined 100 m apart, drifts past a planet turning end over end. The planet pulls the nearer lump harder than the farther one, so the asteroid's spin changes. Tier 5's bodies are points: none has an orientation, a spin or a moment of inertia, so the sandbox can place two lumps but cannot join them or turn them. `tests/test_tier5_tumbling_asteroid.py` records the limit: it asks for the asteroid's angular velocity and fails, as expected. Rotation and rigid bodies are Tier 6's.

### Sources

MIT 18.02 Fall 2007 (Auroux), Lectures 12, 21 and 31 (the gradient, gradient fields and potential functions, Stokes' theorem); MIT 18.01 Fall 2006 (Jerison), Lecture 38 (Taylor's series); MIT 8.01 Fall 1999 (Lewin), Lecture 11 (universal gravitation), Lecture 14 (escape velocities, circular orbits), Lecture 22 (Kepler's laws, elliptical orbits, change of orbits), Lecture 23 (binary stars), as archive.org/details/MIT8.01F99 lists them; MIT 18.03 Spring 2010 (Mattuck), Lecture 2 (Euler's method); Hairer, Lubich and Wanner, *Geometric Numerical Integration*, §I.1; Chenciner and Montgomery, *Annals of Mathematics* 152 (2000).
