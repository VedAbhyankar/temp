# Tier 1: vector kinematics (2D and 3D)

A ship sails at a steady 5 m/s, and a sailor at the top of its mast lets a stone fall. Where does it land: at the foot of the mast, or some way behind it, since the ship moves on while the stone falls? For two thousand years the answer taught was "behind", and the argument against the Earth's motion rested on it: if the Earth turned, a stone dropped from a tower would land far to the west of its foot. Galileo answered that the stone lands at the foot of the mast, and that the reason is the same reason a thrown ball runs a parabola.

Tier 0 could not even pose the question. A falling stone on a moving ship has two motions at once, along the deck and down, and a line holds one number. Tier 1 gives each body a position, a velocity and an acceleration that are *vectors*, in a plane of two axes (x along, y up) or a space of three (z across), and asks three questions of them. Why do velocities add? Why do the horizontal and the vertical motions not disturb each other? And what, if anything, can a passenger on the ship learn about its motion? As at Tier 0, every body is a *body without a mass*, its acceleration given; the *calculator* follows each body in closed form, now axis by axis, and every *step* is checked against it on every axis.

**Terms.** The terms of Tier 0 hold unchanged: *the simulation*, *a step* of length *dt*, *the calculator*, *a range* and two ranges that *agree*, *the declared error*, *a watch* and its *event*, noticed at a step, with *its window*, and *validated* when the window holds the calculator's moment. *A vector* is one number per axis, every one of one dimension: a position's are all lengths. A watch in a plane asks about one axis. The *Relative motion* tab of the sandbox reads one body's position and velocity as seen from another.

## 1. Two numbers at once: why a position is a vector

A displacement has a size and a direction, and two displacements combine by placing one after the other, tip to tail: 3 m east and then 4 m north is 5 m to the north-east of the start. Written as components, (3, 0) + (0, 4) = (3, 4) m, and the length is √(3² + 4²) = 5 m. A vector is exactly the object that combines this way: it adds component by component and scales by a number (A1.1). Velocity is the rate of change of the position vector, v = dx/dt, and acceleration the rate of change of velocity, a = dv/dt, each a vector because each is a difference of vectors divided by a time.

**Why it must be so.** Positions must compose the way displacements do, and the order of two displacements must not matter: walking 3 m east and then 4 m north ends where walking 4 m north and then 3 m east does. That is the commutative addition of vectors. The number of axes is a property of the space, and the engine takes it as a choice of each scene, two or three (A1.2): the same vector type serves both.

**Where it holds.** The length of a vector is Pythagoras's, the Euclidean metric of flat space (A1.3, the spec's A3). Tier 5 lets a scene choose another metric and shows what breaks; Tier 13b replaces the metric of space and time by Minkowski's.

## 2. Why the horizontal and the vertical motions do not disturb each other

A ball rolled off a table at 3 m/s and a ball dropped from its edge at the same moment land together, and the rolled one lands 1.5 m out. The horizontal motion is uniform; the vertical is Tier 0's fall; each goes on as if the other were absent. Under a constant acceleration a, the motion is

x(t) = x₀ + v₀t + ½at²,

a vector equation that holds because it holds on every axis separately (A1.5). With a = (0, −g) and a launch at speed v and angle θ, the time of flight is T = 2v sin θ / g, the range R = v² sin 2θ / g, and eliminating t gives the path y = x tan θ − g x² / (2v² cos²θ), a parabola.

**Why it must be so.** Galileo's argument runs through relativity. Watch the rolled ball from a cart moving along the floor at 3 m/s, its horizontal velocity. In the cart's frame the ball has no horizontal velocity at all: it is a ball let go from rest, and it falls straight down as any dropped ball does. By the principle of relativity of Section 3, the fall seen from the steadily moving cart is the ordinary fall. Seen from the floor, that straight fall is carried along at 3 m/s: the ball drops exactly as far in each moment as the ball let go beside it, while it moves uniformly along. The independence of the axes is relativity applied to a fall.

**The numbers.** [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) lands both balls in one step, their windows holding 0.5 s; the rolled ball over its window lies between 1.4997 and 1.5006 m out. [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) launches two balls up at 14.7 m/s, one at 5 m/s along and one at 25 m/s: their heights are bit for bit equal at every step, and both land at the calculator's 3 s, 15 m and 75 m away. [Ball launched at 45 degrees](preset:LAUNCH_45), the spec's first scenario, tops out at 1.443075 s at (20.408, 10.204) m and lands 40.816 m away at 2.886150 s; a parabola fitted through three points of its run holds every other point to 10⁻⁹ m.

**What breaks without it.** Suppose a ball's speed along the ground slowed its fall, as many before Galileo held. Then the faster of the two balls in `SAME_UPWARD_SPEED` would land later, and a gun fired level would keep its bullet in the air longer than a bullet dropped beside it. In the sandbox the axes can be coupled by hand: give the fast ball a vertical acceleration of −8 m/s² in place of −9.8 m/s², and it lands at 3.675 s, after its partner, 91.9 m out. Nothing in nature has been found to do this for falling bodies near the ground, to the precision of every test of the parabola since Galileo's.

**Where it holds.** The independence is exact for a constant acceleration. It fails where the acceleration depends on the velocity: air drag grows with speed, and couples the axes (a later tier's damping). It also fails over distances comparable with a planet's size, where the pull turns to point at the planet's centre: Tier 5's Newton's cannon, fired fast enough, falls round the Earth.

## 3. Galileo's ship: why no experiment inside it tells that it moves

Galileo's *Dialogue* (1632) shuts the reader below decks in a large ship, with flies, butterflies, a bowl of fish and a bottle dripping into a vessel beneath it. Whether the ship stands still or moves at any steady speed, without rocking, every one of them behaves the same: the fish swim to every side alike, the drops fall into the vessel, and a thing thrown to a friend needs no more force one way than the other. No experiment in the cabin tells that the ship moves. This is the *principle of relativity*.

**Why it must be so: velocities add.** Describe one motion from the ground and from the ship. If the ship moves at the constant vector u, a place x on the ground is x′ = x − u t on board, with one clock for both, t′ = t. Differentiate:

v′ = v − u,  a′ = a.

Velocities add as vectors (A1.13): a ball thrown forward at (4, 4.91) m/s on a train doing (30, 0) m/s moves at (34, 4.91) m/s over the ground. Accelerations are the same in both frames, and so is every relative position, x₁ − x₂. Any motion described by its acceleration and the relative places of bodies is therefore described the same way on board and ashore, and the stone let go from the mast, which shares the ship's velocity when released, falls to the foot of the mast.

**The numbers.** [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN) plays one lob on a train at 30 m/s and on the platform. Over the ground the train's ball flies 34 m at 34.35 m/s; the platform's flies 4 m at 6.33 m/s. Seen from its thrower, each is at (2, 1.229955 ± 0.0025) m at 0.5 s and (4, 0.00491 ± 0.0049) m at 1 s, and both catches are validated in one window, 0.999 to 1.001 s, holding 1 s. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) adds a shot of (−25, 9.82) m/s to a train's (25, 0) m/s: for the ground the ball has no horizontal velocity at all and rises and falls on the spot, its x exactly 0 m at every step, while the cannon moves 50 m away. [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) is the stone from the mast: thrown straight up at 9.8 m/s from a cart doing 2 m/s, it lands back in the cart at 2 s, 4 m along.

**What breaks without it.** Suppose a body thrown on the train kept only the velocity of the throw, (4, 4.91) m/s, and lost the train's. Then the stone from the mast would fall behind it by the ship's speed times the fall's time: from a 20 m mast at 5 m/s, 5 × √(2 × 20/9.82) = 10.1 m behind. A sailor could measure the ship's speed with a stone and a tape, and the ship's motion would no longer be relative: there would be one frame, the one whose stones fall at the foot of the mast, singled out from all others.

**Where it holds.** Velocities add without limit only far below the speed of light; Tier 13b replaces u + v by (u + v)/(1 + uv/c²), whose correction for a 4 m/s throw on a train at 30 m/s is uv/c² = 1.3 × 10⁻¹⁵. The one clock shared by every frame is the spec's assumption A4, absolute simultaneity, which Tier 13b relaxes.

## 4. The edge of relativity: an accelerating train, and a falling monkey

The principle of relativity covers steady motion. [One ball, two trains](preset:ONE_BALL_TWO_TRAINS) tosses a ball straight up beside two trains moving at 10 m/s, one steady and one speeding up at 2 m/s². The ball comes back to hand height at 1 s, 10 m along: in the steady passenger's hand, and 1 m behind the speeding one, whose Relative motion tab reads the ball at (−1.001 ± 0.001, 0 ± 0.0049) m. Seen from the speeding train the ball moved with an acceleration of (−2, −9.82) m/s², as if pushed backwards by something that is not there. A frame that accelerates is told from a steady one by experiment: Galileo's principle has an edge.

A frame can also accelerate with the bodies. [The monkey and the hunter](preset:MONKEY_AND_HUNTER) fires a dart straight at a monkey 20 m away and 10 m up, at the instant the monkey lets go of its branch. Both share the acceleration (0, −9.8) m/s², so seen from the falling monkey the dart has none: it flies straight at the monkey at its launch velocity, (20, 10) m/s, and meets it at 1 s, 5.1 m up, its event validated. A frame that falls with every body in it cancels the fall for all of them at once.

Kinematics cannot say which of these frames is the one in which a body left alone moves in a straight line at a steady speed; every acceleration here is given, and nothing causes it. Tier 2 answers: Newton's first law defines such frames, inertial frames, and the cause of every departure from steady motion is a force.

## 5. Where the plane ends

- **Given accelerations.** The same push of 200 N speeds a shopping cart fifty times as much as a car, and Tier 1 has no word for a push or for heaviness: the trigger to leave, answered by Tier 2's mass and force.
- **No products of vectors.** The work a force does is a dot product (Tier 3), a torque a cross product (Tier 6); Tier 1 has neither (A1.6), and no closest approach of two bodies in general, which needs the first.
- **No turning acceleration.** Uniform circular motion needs an acceleration that turns with the body; a given acceleration, constant through each step, cannot follow it.
- **Nothing stops a body.** The ground at y = 0 is a level that stops nothing (A0.31): collisions are Tier 4's and Tier 7's.
- **Flat space, absolute time, velocities without limit:** the edges of Section 1 and Section 3, for Tiers 5 and 13b.

The rest of these notes is reference: the scope, the mathematics, the physics worked in full, the simulation, the assumptions, the measured results, what was left out, the departures from the spec, the trigger to leave, the concepts and their code, and the literature.

## Reference

### Scope

**In.** Positions, velocities and accelerations as vectors, in two axes (x along, y up) or three (z across), the number of axes chosen per scene. Projectile motion, and the independence of the horizontal and vertical motions. Relative velocity by subtraction. Launch directions given by angles. Telemetry: every quantity a body reports, from a registry each tier adds to.

**Forbidden at this tier** (spec, Tier 1). Force and mass, or anything saying why an acceleration has its value (Tier 2). Dot and cross products (Tiers 3 and 6), normalize, the angle between two vectors. Rotation and orientation (Tier 6).

**Trigger to leave.** The same push speeds a shopping cart fifty times more than a car. Kinematics has no vocabulary for a push or for heaviness (see *The trigger to leave*).

### The mathematics

#### Vectors

A `Vector` is one `Quantity` per axis, every one of one dimension (A1.4): a position's components are all lengths. It states its number of axes, its dimension N, and vectors with different numbers never combine (A1.2, `AxisCountError`). `Vector2` and `Vector3` are thin constructors over the one dimension-parametric type, so whether a scene is flat or solid is a choice made per scene. No later refactor is needed (spec, Assumption A1.2).

Vectors add and subtract component by component, and scale by a number or a quantity (a velocity times a time is a displacement). Every result is again a vector (A1.1). Each component's range is the Tier 0 arithmetic's, every rounding counted.

The length of a vector is the Euclidean norm, |v| = √(v₁² + … + v_N²): Pythagoras, flat space (A1.3). A sum of squares is nonnegative. A component whose range straddles zero, however, has a square whose range does too, and the sum's range can then reach below zero. The engine cuts it there: the length's range is [0, U], with U an upper bound on √(the sum's upper end). It is written as midpoint U/2 with radius U/2, so both ends are exact and the lower end is exactly zero.

Nothing more is built (A1.6). There is no dot product (work, at Tier 3) and no cross product (torque, at Tier 6). There is no normalize and no angle between two vectors. A test fails if any of them appears unasked.

#### Angles, sines and cosines with proven ranges

A launch is given as a speed and an angle, so Tier 1 needs sin and cos. Angles are plain numbers, in radians; `degrees()` converts by π/180 (A1.9). π is held as `math.pi`, the binary64 number nearest it, with half an ulp of range, which holds π.

sin and cos are summed from their Taylor series, sin x = Σ (−1)ᵏ x²ᵏ⁺¹/(2k+1)! and cos x = Σ (−1)ᵏ x²ᵏ/(2k)!, in Quantity arithmetic. Summing stops when the next term is below 10⁻²⁰. Lagrange's form of the remainder bounds what is left out by |x|ⁿ⁺¹/(n+1)! times the largest (n+1)-th derivative, which for sin and cos is at most 1. That bound is the size of the first term left out, so the range is widened by it. An uncertain angle widens the result by its own radius, since |sin a − sin b| ≤ |a − b| and likewise for cos (the mean value theorem: their derivatives are at most 1 in size) (A1.8).

The series are summed without first reducing the angle, so rounding grows with the largest term, about e^|x|/√(2π|x|). At 45° that is a few ulps; at 6 rad, about 10⁻¹⁴. The test bounds every radius by 16 ulps of e^|x|, and angles beyond 8 rad are refused. Checked against 50-digit decimal series at 200 angles, every range holds the exact value, sin 30° holds ½, and sin² + cos² holds 1.

`polar(length, angle)` is (L cos θ, L sin θ). `spherical(length, elevation, azimuth)` is (L cos e cos φ, L sin e, L cos e sin φ): y up, the azimuth turning from x toward z (A1.10).

#### Motion in vectors, axis by axis

Under a constant vector acceleration, x(t) = x₀ + v₀t + ½at² and v(t) = v₀ + at hold for vectors because they hold for every component separately. The vector calculator does the same arithmetic as Tier 0's, in the same order, so each component is bit for bit what Tier 0 gives. When a component reaches a value is Tier 0's question, answered by Tier 0's closed form on that axis (`times_at`).

`Particle.step(dt)` is forward Euler, componentwise: each axis moves as Tier 0's `Particle1D` would (A1.5), declaring ½·|aᵢ|·dt² in its own range (A1.7). A test runs twenty random particles of two and three axes beside Tier 0 particles, one per axis, and finds every component bit for bit equal.

### The physics

#### The projectile

From the origin at speed v and angle θ on level ground under g, v₀ = (v cos θ, v sin θ):

- y(t) = v sin θ·t − ½gt², which is zero again at the time of flight T = 2v sin θ / g.
- The range is R = v cos θ·T = 2v² sin θ cos θ / g = **v² sin 2θ / g**, largest at θ = 45°. Since sin 2θ = sin(180° − 2θ), angles θ and 90° − θ land at one place: Galileo's Fourth Day, Proposition VIII.
- The top comes at T/2, at height H = v² sin²θ / (2g).
- Eliminating t = x / (v cos θ) gives the path, y = x tan θ − g x² / (2v² cos²θ): a parabola. Launched level (θ = 0), it is Galileo's semi-parabola, from his Fourth Day, Theorem I, Proposition I.

At 20 m/s and 45° under 9.8 m/s²: T = 2.886 s, R = 40.816 m, H = 10.204 m at 1.443 s.

Forward Euler's path is exactly a parabola too. With no horizontal acceleration, xₙ = v_x·tₙ exactly, and yₙ = v_y·tₙ − ½g·tₙ(tₙ − dt). As a function of x, y = −g/(2v_x²)·x² + (v_y/v_x + g·dt/(2v_x))·x. That is the same curvature as the true path, with a slope raised by g·dt/(2v_x). A test fits a parabola through three points of a run and finds every other point on it to within 10⁻⁹ m, and the curvature −g/(2v_x²) to within 10⁻¹².

#### Accelerations along no axis

From rest under a constant acceleration, x − x₀ = ½at²: one fixed direction times a growing number. The path is a straight line along a, whatever a's direction. Galileo's chords (Two New Sciences, Third Day, Theorem VI, Proposition VI) are the classic case. Down a chord from the top of a vertical circle of diameter D, at θ from the vertical, the acceleration is g cos θ. The chord is D cos θ long, since the angle in a semicircle is right. So D cos θ = ½ g cos θ t², and t = √(2D/g) whatever θ is: 2 s for D = 19.6 m. Here the acceleration along a chord is given. It follows from Galileo's single assumption for inclined planes, that a body reaches the same speed down planes of the same height: the speed gained over a plane of length L and height h is √(2aL) = √(2gh), so a = g·h/L, which is g cos θ for a chord. Why a plane gives that value (the plane pushes back) is Tier 2's question.

With a velocity not along a, each axis is still Tier 0's motion, and the path is still a parabola, but its axis lies along a. A ball at (10, 14.7) m/s with a = (−5, −9.8) m/s² tops out at 1.5 s, is farthest along, 10 m, at 2 s, and comes back down 7.5 m out at 3 s. The independence of the axes holds along any pair of perpendicular directions. Reading the motion along a and across it takes a projection, which is a dot product, and the dot product belongs to Tier 3 (A1.6).

#### Relative motion

The velocity of b seen from a is v_b − v_a, the Galilean addition of velocities, with no limit on its size (A1.13; Tier 13b replaces it). A boat heading straight across a river at 4 m/s, in a 3 m/s current, moves over the ground at (3, 4) m/s, or 5 m/s. It crosses 100 m in 25 s, landing 75 m downstream; seen from a float drifting with the current it moves straight across at 4 m/s. Rain falling at 8 m/s, seen from a car doing 6 m/s, comes at (−6, −8) m/s, or 10 m/s.

Read the other way, a velocity given through a moving medium adds to the medium's. A boat heading upstream at (−3, 4) m/s through the same current moves at (0, 4) m/s over the ground and lands straight across. A ball thrown straight up at 9.8 m/s from a cart doing 2 m/s moves at (2, 9.8) m/s over the ground and lands back in the cart: Galileo's stone falling from a moving ship's mast. A plane climbing at (0, 3, 40) m/s through air drifting at 9 m/s moves at (9, 3, 40) m/s, 41.110 m/s. Seen from the medium, each moves at its velocity through it.

The monkey and the hunter (MIT 8.01, Lecture 4, shown in the lecture hall) is relative motion under a shared acceleration. The dart is aimed straight at the monkey, which lets go of the branch at the shot. Both fall alike, so the monkey sees the dart move in a straight line at its launch velocity, along the line of aim, toward where the monkey was. The dart reaches the monkey's x at t = D / v_x. In that time the line of aim has risen to the monkey's starting height, so in the monkey's frame the dart arrives at the monkey. It hits, at any speed fast enough to arrive before the monkey reaches the ground. From 20 m along and 10 m up, a dart at (20, 10) m/s arrives after 1 s, when both have fallen 4.9 m, at 5.1 m up.

#### What kinematics leaves unexplained

Every acceleration at Tier 1 is given. The ball falls at 9.8 m/s² because the scene says so; a probe's sideways 2 m/s² is scheduled in the scene, and no force causes it. Nothing in a body could make two bodies given one acceleration move differently, and nothing says why a push moves a light thing more than a heavy one: that is the trigger to leave. There is no ground either. y = 0 is a level that stops no body: a ball that lands is noticed and goes on falling, because collisions belong to Tier 7 (A0.31).

### The simulation

**Scenes of one, two or three axes** (`simulation/scene.py`). A scene states its number of axes, chosen while it holds no body (A1.14). On a line it is Tier 0's scene unchanged: its values are quantities, its bodies `Particle1D`s, and every Tier 0 test runs against it as before. In two or three axes its values are vectors of exactly that many axes and its bodies Tier 1's `Particle`s; a vector of the wrong number of axes, a quantity where a vector belongs, or a vector of the wrong dimension is refused before anything changes.

**Watches name an axis** (A1.15). "When does the ball reach y = 0", "when is v_y zero", "when are the dart and the monkey level along x": each asks about one axis, and both the simulation's crossing and the calculator's moments are worked out on that axis, the calculator's by Tier 0's closed form on its components. No new numerical method enters. The event is noticed at a step's end, its window proven by a copy that runs ahead, and its verdict given, all as at Tier 0.

**Every step checks every axis** (A1.16): a body's position and velocity must agree with the calculator's on every axis, or the step raises `ValidationError`. A test that removes Euler's declared error from Tier 1's `Particle.step` is caught on the first step. **An event's window holds every axis** (A1.17). Each axis's state window is the hull of its recorded ranges over the event's time window, the position's widened by that axis's own bulge between boundaries, |aᵢ|·dt²/8.

**The readings** (`simulation/readings.py`) give a vector component by component, each with its own range, and its length (A1.18): `{"unit", "axes", "components", "magnitude"}`. A snapshot carries the scene's number of axes and each body's telemetry, every quantity the tiers so far compute about it (A1.12): position, velocity, acceleration and speed. `relative()` reads one body's motion seen from another. The engine's Galilean subtraction (A1.13) works it out, and the simulation only reads it out (A1.19). A run writes out as CSV with a column per axis: `x_m`, `y_m`, `v_x_m_per_s`, `calculator_y_m`, each beside its radius. Every assumption held is listed with its layer and the tier that first makes it.

**The presets** (`simulation/presets/tier1.py`), each built by the Scene's public calls alone, each with an explainer whose code builds the very same scene:

1. [Ball launched at 45 degrees](preset:LAUNCH_45): the spec's first scenario
2. [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED): the spec's second
3. [Angles that land together](preset:COMPLEMENTARY_ANGLES)
4. [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE)
5. [Galileo's semi-parabola](preset:SEMI_PARABOLA)
6. [The monkey and the hunter](preset:MONKEY_AND_HUNTER)
7. [Thrown from a cliff](preset:CLIFF_LAUNCH)
8. [A kick turned to the side](preset:KICK_TO_THE_SIDE): a solid scene, three axes
9. [Crossing a river](preset:RIVER_CROSSING)
10. [Rain seen from a moving car](preset:RAIN_AND_CAR)
11. [A sideways burn](preset:SIDEWAYS_BURN)
12. [Galileo's chords](preset:GALILEOS_CHORDS)
13. [Acceleration at a slant](preset:SLANTED_ACCELERATION)
14. [Thrown at a wall](preset:THROWN_AT_A_WALL)
15. [Ships passing](preset:PASSING_SHIPS)
16. [Crossing straight over](preset:CROSSING_STRAIGHT_OVER)
17. [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART)
18. [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND): a solid scene, three axes
19. [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN): Galileo's ship, a steady train
20. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN): velocities add, to zero
21. [One ball, two trains](preset:ONE_BALL_TWO_TRAINS): a speeding train, the edge of the principle of relativity

Between them they use every kind of watch: positions on all three axes, velocities on two, and a meeting along an axis. They have several bodies, scheduled changes of a vector acceleration, a stop at a time, step sizes compared, and both two and three axes. Some bodies move with constant velocity in two axes and in three. One starts from rest with an acceleration along no axis; another has an acceleration along no axis that lies across its velocity. Pairs of bodies have velocities to subtract in two axes and in three. The test computes this coverage from the loaded scenes themselves; their names play no part (`tests/test_tier1_presets.py`).

#### Every scenario, and the preset that shows it

The spec's Tier 1 scope is three things: position, velocity and acceleration as directed quantities; projectile motion and the independence of the axes; and relative velocity by addition. Every scenario of that scope that a given, constant (or scheduled) acceleration can model has a preset:

| Scope | Scenario | Presets |
|---|---|---|
| Projectile motion | Launch on level ground: range, top, time of flight | [Ball launched at 45 degrees](preset:LAUNCH_45) |
| Projectile motion | Range against angle; complementary angles land together | [Angles that land together](preset:COMPLEMENTARY_ANGLES) |
| Projectile motion | Launch from a height | [Thrown from a cliff](preset:CLIFF_LAUNCH) |
| Projectile motion | Launch level: the semi-parabola | [Galileo's semi-parabola](preset:SEMI_PARABOLA), [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) |
| Projectile motion | Hitting a wall or a target at a given x: when along, then where up | [Thrown at a wall](preset:THROWN_AT_A_WALL), [The monkey and the hunter](preset:MONKEY_AND_HUNTER) |
| Independence of the axes | One upward speed, different speeds along: one landing time | [One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) |
| Independence of the axes | Rolled off and dropped: level at every step | [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) |
| Independence of the axes | Along any direction: an acceleration along no axis | [Acceleration at a slant](preset:SLANTED_ACCELERATION) |
| Directed acceleration | From rest along a slant: a straight line; equal times down chords | [Galileo's chords](preset:GALILEOS_CHORDS) |
| Directed acceleration | An acceleration along no axis, across the velocity: a tilted parabola that comes back | [Acceleration at a slant](preset:SLANTED_ACCELERATION) |
| Directed acceleration | A change of acceleration mid-flight | [A sideways burn](preset:SIDEWAYS_BURN) |
| Directed velocity | Constant velocity in two axes and in three | [Crossing a river](preset:RIVER_CROSSING), [Rain seen from a moving car](preset:RAIN_AND_CAR), [Ships passing](preset:PASSING_SHIPS), [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Directed position | Three axes: a turned launch, a climb | [A kick turned to the side](preset:KICK_TO_THE_SIDE), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Relative velocity | By subtraction, in two axes | [Crossing a river](preset:RIVER_CROSSING), [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Rain seen from a moving car](preset:RAIN_AND_CAR), [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART), [Ships passing](preset:PASSING_SHIPS) |
| Relative velocity | By subtraction, in three axes | [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Relative velocity | By addition: a velocity given through a moving medium | [Crossing straight over](preset:CROSSING_STRAIGHT_OVER), [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART), [Climbing in a crosswind](preset:CLIMB_IN_A_CROSSWIND) |
| Relative velocity | A shared acceleration, seen from a falling body | [The monkey and the hunter](preset:MONKEY_AND_HUNTER) |
| Relative velocity | Motion shared with a moving body: straight up and down from it | [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) |
| Relative velocity | The principle of relativity: one throw on a steady train and on the ground | [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN) |
| Relative velocity | Velocities that add to zero: a shot straight up for the ground | [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) |
| Relative velocity | An accelerating frame: a toss that lands behind | [One ball, two trains](preset:ONE_BALL_TWO_TRAINS) |
| Relative position | Level along an axis is not meeting; the closest approach when the relative velocity lies along an axis | [Ships passing](preset:PASSING_SHIPS) |
| The method | A smaller step: Euler's error and the window shrink | [Ball launched at 45 degrees](preset:LAUNCH_45) (its Compare) |

What no preset can show yet, and why, is under *Deliberately left out*.

#### The sandbox and the lessons

**The sandbox** (`python3 -m viz`) draws each scene by the view its axes call for, swapped in whenever a scene is shown. File > New scene starts a line, a plane or a solid scene, and an empty scene can change its number of axes.

- **The plane** draws x along and y up at one scale on both, so a circle stays a circle. Each body has its recorded path, its velocity arrow and, zoomed in far enough, a box for its x and y ranges. The calculator's path is dashed and its position a dotted ring. A watch on x is an upright dashed line, a watch on y a level one. The ground, y = 0, is a solid line, and a body falling past it is drawn below it.
- **The solid view** projects three axes orthographically over a grid on the ground, with each path's shadow and a line dropped from each body to the ground. Dragging turns it. Buttons face the scene from the front, from above or from the side, and three small side views show all three at once.
- **The panels.** The Inspector types each component on its own, or a velocity as a speed and its direction in degrees: one angle in a plane, an elevation and an azimuth in space, through the engine's `polar` and `spherical` (`simulation.inputs`). Watches ask along an axis. The graphs plot the component chosen. Readings show every vector component by component with its range and its length, and a Relative motion tab shows one body seen from another.

As at Tier 0, the sandbox never imports the engine: every number it draws comes from `simulation.readings`, and every edit is one of the Scene's public calls (`tests/test_architecture.py`, `tests/test_viz_plane.py`).

**The lessons** (`python3 -m viz.lessons --lesson 1`) set these notes beside a live scene, each preset named above a link that loads it in its own view.

### Assumptions

Every assumption is stated in code, beside the code that enforces it and the test that checks it, and the enforcing code cites the assumption back by its id. Tests fail if an entry names missing code or a missing test, if the code does not cite its entry, or if an entry is missing here. The registries in `engine/tier1_vectors/assumptions.py` and `simulation/assumptions.py` (`TIER1_ASSUMPTIONS`) are authoritative. Tier 0's assumptions all still hold (`tier0.md`). A1.1–A1.3 are the spec's Foundational Assumptions Registry entries that first hold at Tier 1. A1.3's dot(v, v) ≥ 0 is stated through the length, since there is no dot product yet (A1.6).

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A1.1** | Space is a vector space | Positions, velocities and accelerations are vectors: two of a kind add, any one scales by a number or a quantity, and the result is again a vector of a kind. | `tier1_vectors.vector.Vector.__add__`, `tier1_vectors.vector.Vector.__mul__` |
| **A1.2** | The number of axes is stated | Every vector states its number of axes, two or three, the choice of the scenario; vectors with different numbers never combine, and a particle's position, velocity and acceleration share one number. | `tier1_vectors.vector.Vector._match`, `tier1_vectors.vector.Vector.axes`, `tier1_vectors.particle.Particle.__init__` |
| **A1.3** | Lengths are Euclidean | A vector's length is the square root of the sum of its squared components (Pythagoras): flat space, and nonnegative, so where rounding lets a sum of squares reach below zero its range starts at exactly zero. | `tier1_vectors.vector.Vector.magnitude` |
| **A1.4** | One dimension per vector | A vector's components are quantities of one dimension: a position's are all lengths. | `tier1_vectors.vector.Vector.__init__` |
| **A1.5** | The axes are independent | Each component of a particle's position moves under its own components of velocity and acceleration and nothing else, exactly as a Tier 0 particle on that axis would (Galileo: the horizontal and vertical motions of a projectile do not interfere). | `tier1_vectors.particle.Particle.step`, `tier1_vectors.closed_form` |
| **A1.6** | Products of vectors only when needed | A vector has no normalize and no angle between two vectors: each waits for the tier that needs it. Two vectors multiply by the dot product, which entered at Tier 3, whose work needs it, and two flat vectors by the cross product, which entered at Tier 6, whose torque needs it, and two vectors in space by the cross product in space, a vector, which entered at Tier 11a, whose Lorentz force needs it (each a logged re-opening of Tier 1). | `tier1_vectors.vector.Vector`, `tier1_vectors.vector.Vector.__mul__` |
| **A1.7** | Euler's error, axis by axis | Forward Euler declares its truncation on each axis separately, 0.5*|a_i|*dt**2 a step in that component's range; the velocity's components carry rounding alone. | `tier1_vectors.particle.Particle.step` |
| **A1.8** | Sines and cosines with proven ranges | sin and cos are summed from their series in Quantity arithmetic; the first term left out bounds the rest, and an uncertain angle widens the result by its own range. pi is math.pi within half an ulp. | `tier1_vectors.angles`, `tier1_vectors.angles.sin`, `tier1_vectors.angles.cos` |
| **A1.9** | Angles are plain numbers, in radians | An angle is dimensionless and in radians; degrees convert by pi/180; angles beyond 8 rad are refused. | `tier1_vectors.angles.degrees`, `tier1_vectors.angles` |
| **A1.10** | y is up | x runs along the level ground and y up; in three axes z runs across, and an azimuth turns from x toward z. | `tier1_vectors.angles.spherical` |
| **A1.11** | Vectors never change and are never compared with == | A vector, once made, never changes; two agree when every axis's ranges overlap. | `tier1_vectors.vector.Vector.__setattr__`, `tier1_vectors.vector.Vector.__eq__`, `tier1_vectors.vector.agrees` |
| **A1.12** | Telemetry only grows | Each quantity a body reports is registered once, by the tier that computes it, and never replaced or removed; a body reports every quantity registered for its kind. | `tier1_vectors.telemetry.TelemetryRegistry.register`, `tier1_vectors.particle.Particle.telemetry` |
| **A1.13** | Velocities add | The velocity of one body seen from another is the difference of their velocities, with no limit on its size: Galilean relative motion. | `tier1_vectors.closed_form.relative_velocity` |
| **A1.14** | A scene states its number of axes | A scene has one axis, two or three, chosen while it holds no body. On a line its values are quantities and its bodies Tier 0's Particle1D; in two or three axes its values are vectors of exactly that many axes and its bodies Tier 1's Particle. | `simulation.scene.Scene._checked_axes`, `simulation.scene.Scene.set_axes`, `simulation.scene.Scene._checked`, `simulation.scene.Scene.add_object` |
| **A1.15** | A watch names its axis | In two or three axes a watch asks about one named axis: when a component of position or velocity reaches a value, or when two bodies line up along it. The simulation's crossing and the calculator's moments are both found on that axis, the calculator's by Tier 0's closed form on its components; on a line no axis is named. | `simulation.scene.Scene._watched_axis`, `simulation.scene.Scene._difference`, `simulation.scene.Scene._roots_from_phases` |
| **A1.16** | Every step checks every axis | After every step each body's position and velocity agree with the calculator's on every axis, or the step fails: an axis that drifts out of its range is never hidden by the others. | `simulation.scene.Scene._validate` |
| **A1.17** | An event's window holds every axis | The state window of an event holds each axis of position and velocity over the event's proven time window: each axis's hull of its recorded ranges, the position's widened by that axis's own bulge between boundaries, |a_i|*dt**2/8. | `simulation.scene.Scene._state_windows` |
| **A1.18** | A vector reads axis by axis | Whatever leaves the simulation gives a vector component by component, each with its own range, and its length besides; a run records and writes out a column per axis. | `simulation.readings.figure`, `simulation.readings.history_csv`, `simulation.scene.Trace` |
| **A1.19** | Relative motion is read from the engine | One body's motion seen from another is the engine's Galilean subtraction of their velocities and positions (A1.13), read by the simulation, and worked out by the engine alone; a line scene, Tier 0's, has none. | `simulation.readings.relative` |

### Measured and logged

Runs of the presets and their variations (each figure is also checked by a test or an explainer):

| Run | Noticed at | Proven window | Calculator |
|---|---|---|---|
| 20 m/s at 45°, dt = 1 ms: top / landing | 1.444 s / 2.888 s | 1.443 to 1.444 s (x 20.4071 to 20.4212 m, y 10.2041 to 10.2182 m) / 2.886 to 2.889 s (x 40.8142 to 40.8566 m) | 1.443075 s at (20.408, 10.204) m / 2.886150 s at 40.816 m |
| Same, dt = 10 ms: landing | 2.9 s | 2.880 to 2.910 s | 2.886150 s |
| 20 m/s at 15°, 30°, 60°, 75°, dt = 0.5 ms: landings | 1.057, 2.0415, 3.5355, 3.9435 s | x 20.4004 to 20.4293, 35.3425 to 35.3685, 35.345 to 35.36, 20.4079 to 20.4156 m | 20.408, 35.348, 35.348, 20.408 m |
| Up at 14.7 m/s, along at 5 and 25 m/s | 3.001 s, both | 2.999 to 3.003 s; heights bit for bit equal at every step | 3 s at 15 m and 75 m |
| Monkey and hunter, dt = 0.1 ms | 1.0001 s | 0.9999 to 1.0001 s (dart y 5.09998 to 5.10100 m, monkey 5.09902 to 5.10196 m) | 1 s at (20, 5.1) m |
| Cliff, 15 m/s at 30° from 30 m: top / landing | 0.766 s / 3.356 s | 0.765 to 0.766 s / 3.355 to 3.357 s (x 43.5827 to 43.6087 m) | 0.765306 s at 32.870 m / 3.355314 s at 43.587 m |
| Kick turned 30° (three axes) | 2.888 s | 2.886 to 2.889 s (x 35.3461 to 35.3829 m, z 20.4071 to 20.4283 m) | 2.886150 s at (35.348, 0, 20.408) m |
| River crossing, dt = 10 ms | 25 s | 24.99 to 25.01 s (x 74.97 to 75.03 m) | 25 s at (75, 100) m; from the float (0, 4) m/s |
| Sideways burn, dt = 1 ms | 4.501 s | 4.499 to 4.501 s (x 44.99 to 45.01 m, y 6.2400 to 6.2550 m) | 4.5 s at (45, 6.25) m; (120, 75) m at 12 s |
| Galileo's chords, dt = 1 ms: the ends of the diameter and the 30° and 60° chords | 2.001 s, all three | 1.999 to 2.002 s, each (30°: x 8.4701 to 8.5040 m, y 4.8706 to 4.9294 m; 60°: y 14.6902 to 14.7098 m) | 2 s at (0, 0), (8.487, 4.9) and (8.487, 14.7) m |
| Acceleration at a slant, (−5, −9.8) m/s²: top / farthest along / landing | 1.5 s / 2 s / 3.001 s | 1.499 to 1.501 s / 1.999 to 2.001 s (x 9.999997 to 10.010003 m) / 2.999 to 3.003 s (x 7.4850 to 7.5200 m) | 1.5 s at (9.375, 11.025) m / 2 s at (10, 9.8) m / 3 s at 7.5 m |
| Thrown at a wall 10 m away: top / wall | 1.5 s / 2 s | 1.499 to 1.501 s / 1.999 to 2.001 s (y 9.7951 to 9.8245 m, v_y −4.9098 to −4.8902 m/s) | 1.5 s at (7.5, 11.025) m / 2 s at (10, 9.8) m, moving at (5, −4.9) m/s |
| Ships passing, dt = 10 ms: level along x | 10 s | 9.99 to 10.01 s (x 59.94 to 60.06 m, both) | 10 s at x = 60 m, 30 m apart |
| Crossing straight over, dt = 10 ms | 25 s | 24.99 to 25.01 s (y 99.96 to 100.04 m; x exactly 0) | 25 s at (0, 100) m; from the float (−3, 4) m/s |
| Thrown up from a moving cart, dt = 0.5 ms: top / landing | 1.0005 s / 2.001 s | 0.9995 to 1.0005 s / 1.9995 to 2.0015 s (x 3.999 to 4.003 m) | 1 s at (2, 4.9) m / 2 s at (4, 0) m, the cart at 4 m |
| Climbing in a crosswind (three axes), dt = 0.1 s: z = 2000 m / y = 300 m | 50 s / 100 s | 49.9 to 50.1 s / 99.9 to 100.1 s (x 899.1 to 900.9 m, z 3996 to 4004 m) | 50 s / 100 s at (900, 300, 4000) m; from the balloon (0, 3, 40) m/s |

Euler's declared error is the true error under a constant acceleration, on every axis: the ball at 45° is 5.8485 ± 0.0025 m up at 0.5 s, the calculator 5.8461 m, 0.00245 m apart. Axes with no acceleration carry rounding alone, about 10⁻¹³ m.

Cost on this machine: a step of a two-axis particle about 26 µs and of a three-axis one about 36 µs (a `Particle1D` step, 10 µs); a calculator evaluation about 27 µs and 38 µs. The heaviest preset, five balls at five angles (7887 steps of 0.5 ms), runs to its stop in about 2.9 s of CPU.

### Deliberately left out

Every scenario in Tier 1's scope has a preset (the table under *The simulation*). Four that are near it still cannot be presets, each for a stated reason: a ball stopped by a wall or the ground, uniform circular motion, the closest approach of two bodies in general, and aiming a launch of given speed at a given point. Each appears below.

- Dot and cross products, normalize, the angle between two vectors (A1.6): Tier 3 (work) and Tier 6 (torque) bring the first two, each as a logged re-opening of Tier 1.
- Mass, force, and anything that says why an acceleration has its value: Tier 2. The trigger to leave is exactly this. Galileo's chords take the acceleration along each chord as given for this reason.
- A ground, a floor, a wall: collisions are Tier 7's. Bodies pass through y = 0. So no preset can stop a body at a wall or the ground: *Thrown at a wall* notices the wall, and the ball would fly on through it.
- Uniform circular motion (MIT 8.01, Lecture 5). Its acceleration turns with the body at every moment, which a given acceleration, constant through each step, cannot follow. The spec's Tier 1 scope does not include it, so it has no preset.
- The closest approach of two bodies, in general. It comes when their relative velocity is square to the line between them, a dot product (Tier 3). *Ships passing* shows the one case Tier 1 can answer, a relative velocity along an axis, and its explainer shows a case it cannot.
- Rotation and orientation of a body: Tier 6.
- Inverse trigonometry: no reading says "the rain slants at 36.87°", because nothing needs an angle out of a vector yet. For the same reason no preset aims: the angle that sends a ball of a given speed to a given point is an inverse tangent.
- Watches on a vector's length or direction, or on the distance between two bodies: no event yet needs one. A watch asks about one axis.
- Relative motion on a line: Tier 0's scenes stay as they were closed.
- Relativistic addition of velocities: Tier 13b (A1.13).

### Departures from the spec

1. **Sines and cosines.** The spec lists only add, subtract, scale and magnitude for Tier 1. A launch given by a speed and an angle needs sin and cos. `math.sin`'s error is not bounded by any standard, so the engine sums the series in Quantity arithmetic, with a proven range (A1.8).
2. **Tier 1's own `Particle`.** The spec says `Particle` "now holds a Vector position". Tier 0 is closed, so `Particle1D` does not change. Tier 1's `Particle` is a new class whose step is Tier 0's arithmetic on each axis, bit for bit (A1.5).
3. **Scenes keep their tier's engine.** A line scene still runs on `Particle1D` and quantities, with no vectors of one axis, so every Tier 0 scene and test runs unchanged.
4. **Presets, readings and the sandbox at Tier 1**, as at Tier 0: by the user's instruction, every scenario the tier covers is simulatable.

### The trigger to leave

`tests/test_tier1_pushed_cart.py`: the same 200 N push for 2 s speeds a 20 kg shopping cart to 20 m/s and a 1000 kg car to 0.4 m/s. Tier 1 can move both, if it is told the accelerations, 10 and 0.2 m/s². But nothing in it says why one push moves the cart fifty times faster: kinematics has no vocabulary for a push or for heaviness. A newton is a kg·m/s², and Tier 1's dimensions are length and time alone. The test asks Tier 1 for the push, fails with its vocabulary (no dimension with a mass in it can be made), and is marked as an expected failure, strictly: the lasting record of Tier 1's limit. Tier 2 answers it in its own vocabulary, F = ma.

### Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| A vector | one quantity per axis, of one dimension; adds and scales (A1.1) | `tier1_vectors.vector.Vector`, `Vector2`, `Vector3` (engine) |
| The number of axes | two or three, a choice of the scene (A1.2) | `Vector.axes` (engine); `Scene.set_axes` (simulation); File > New scene (sandbox) |
| Length | the Euclidean norm, √(Σ vᵢ²) (A1.3) | `Vector.magnitude` (engine) |
| Sines and cosines | Taylor series with Lagrange's remainder declared (A1.8) | `tier1_vectors.angles.sin`, `cos`, `polar`, `spherical` (engine) |
| Motion in vectors | x = x₀ + v₀t + ½at² on every axis (A1.5) | `tier1_vectors.particle.Particle`, `tier1_vectors.closed_form` (engine) |
| Independence of the axes | each axis moves as a Tier 0 body would | `Particle.step` (engine); `SAME_UPWARD_SPEED`, `ROLLED_OFF_A_TABLE` (presets) |
| Galilean addition of velocities | v′ = v − u, a′ = a (A1.13) | `tier1_vectors.closed_form.relative_velocity` (engine); `readings.relative` (simulation); the Relative motion tab (sandbox) |
| The principle of relativity | a steady frame's experiments are the ground's | `CATCH_ON_A_TRAIN`, `FIRED_BACKWARDS_FROM_A_TRAIN`, `BALL_FROM_A_MOVING_CART` (presets) |
| An accelerating frame | a body left alone seems pushed | `ONE_BALL_TWO_TRAINS`, `MONKEY_AND_HUNTER` (presets) |
| A watch along an axis | a component reaching a value, or two bodies level along an axis (A1.15) | `Scene.watch_position`, `watch_velocity`, `watch_meeting` with `axis` (simulation) |
| Telemetry | every quantity a body reports, from a registry that only grows (A1.12) | `tier1_vectors.telemetry.TelemetryRegistry` (engine) |

### Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 3, "Vectors" (its recording is titled "Vectors - Dot Products - Cross Products - 3D Kinematics"): vectors by components, and the dot and cross products, shown there and deliberately not built here (A1.6). Lecture 4, "The Motion of Projectiles" (its recording, "3D Kinematics - Free Falling Reference Frames"): the independence of the horizontal and vertical motions, the range, and the monkey and the hunter, shown in the lecture hall. The course's OpenCourseWare pages are archived as listed in `tier0.md`; the recordings are at archive.org/details/MIT8.01F99.
- Galileo Galilei, *Discourses and Mathematical Demonstrations Relating to Two New Sciences* (1638), translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914). Third Day, "Naturally Accelerated Motion": the single assumption for inclined planes, that a body reaches equal speeds down planes of equal height (p. 169), and Theorem VI, Proposition VI, that the times of descent along all chords from the top of a vertical circle are equal (pp. 188–189). Fourth Day, "The Motion of Projectiles": Theorem I, Proposition I, the semi-parabola (p. 245). The Corollary to Proposition VII, that the range is largest at an elevation of 45°, and Proposition VIII, that elevations exceeding and falling short of 45° by equal amounts reach equal ranges (pp. 275–276). The pages were checked against the 1914 edition's scan (archive.org, dialoguesconcern00galiuoft) and the transcription at galileoandeinstein.phys.virginia.edu.
- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems* (1632), Second Day: Salviati's ship's cabin, where motion shared with the ship is not seen aboard it, and the stone let fall from a moving ship's mast, which lands at its foot. This is Galilean relative motion.
- Daniel Shiffman, *The Nature of Code* (2024 edition), Chapter 1, "Vectors": the same incremental build of a vector type, in JavaScript (natureofcode.com).
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=f(x,y)": forward Euler, now applied to each axis.
- Brook Taylor, *Methodus Incrementorum* (1715), and Joseph-Louis Lagrange, *Théorie des fonctions analytiques* (1797): the series and the remainder bound behind A1.8's sines and cosines. The Lagrange form is in MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison, Lecture 38, "Taylor's Series" (ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/resources/lecture-38-taylors-series/; recorded in 2007, its notes numbered lecture 37).

### Re-openings

Tier 1 is closed. Each change made to it since is logged here, in a commit of its own.

1. **The dot product (2026-10-06, when Tier 3 opened).** Work is a force dotted with a displacement, W = F · d, and Tier 3's scenarios need it. `Vector.dot` sums the products of the components, Σ aᵢbᵢ, with each product's and each sum's rounding counted (A0.8) and the dimensions multiplied: newtons dotted with metres give kg m²/s². A test of three hundred random pairs holds the exact answer in every range. A1.6 now says that two vectors multiply only by the dot product; the cross product, normalize and the angle between two vectors still wait for their tiers. `tests/test_architecture.py` records `dot` as a later tier's name in Tier 1's file (`REOPENED`).
2. **The cross product of two flat vectors (2026-10-06, when Tier 6 opened).** A torque is a position crossed with a force, τ = r × F, and Tier 6's scenarios turn bodies in a plane. `Vector.cross` gives a_x b_y − a_y b_x: one number, the signed area of the parallelogram the two vectors span, positive when the second lies counterclockwise of the first, with each product's and the difference's rounding counted (A0.8) and the dimensions multiplied: metres crossed with newtons give kg m²/s², a torque. A test of three hundred random pairs holds the exact answer in every range. The cross product of two vectors in space is a vector, and is refused until a tier turns bodies in three axes. A1.6 now names both products; normalize and the angle between two vectors still wait. `tests/test_architecture.py` records `cross` as a later tier's name in Tier 1's file (`REOPENED`).
3. **The metric of space, chosen (2026-10-06, the user's environment).** Distance is a property of space itself, and the user asked that it be a choice, with everything else the same. `engine/tier1_vectors/metric.py` gives three metrics: Euclidean (Pythagoras, the default), manhattan (the sum of the components' sizes) and chebyshev (the largest), each a length and a distance with every rounding counted, and a direction scaled to length one by its own metric. The dot product stays Euclidean, so a scene with another metric runs physics whose parts no longer fit together; Tier 5's laws flag what breaks. A1.3 (spec A3) now says that lengths are measured by the scene's metric, Euclidean by default.
4. **The zero vector, and a vector's nominal values, radii and component sizes, each read as a vector (2026-10-06, by the user's rule on vector notation).** The user's rule, 6 October 2026: once vectors are introduced, the code is written in vector notation, a scalar times a vector, wherever it applies. The later tiers built four kinds of vector component by component: the zero vector a sum of forces starts from, `Vector(*(0.0 * NEWTON for _ in range(axes)))`; Euler's truncation, `Vector(*(0.5 * abs(a) * dt * dt for a in self._a))`; the nominal run that Tier 5's and Tier 6's error estimates carry, `Vector(*(part.value * part.dimension for part in vector))`; and the starting ranges those estimates add back. Each is now one method of `Vector`. `Vector.zero(axes, dimension)` is the zero vector. `nominal()` is the vector of the components' nominal values, each without its range, and `radii()` the vector of their radii, as exact quantities. `axis_sizes()` is the vector of the components' sizes, |aᵢ|, each keeping its range: Euler's truncation, ½|aᵢ|dt² on each axis (A1.7), is written `0.5 * a.axis_sizes() * dt * dt`, the same arithmetic in the same order as before, so Tier 1's step is still Tier 0's on each axis, bit for bit (A1.5). `polar` and `spherical` now read as a length times a unit vector, L (cos θ, sin θ); their ranges hold the exact vector as before, and may differ from the old ones in the last bit. None of the four is a product of two vectors, so A1.6 stands.
5. **A vector's operations keep its kind (2026-10-06, when Tier 13b opened).** Tier 13b measures spacetime with its own vector, `FourVector(Vector)`, an event (ct, x) or a momentum (E/c, p), whose Euclidean length and dot product are refused, since neither is the same in two frames. Every operation of `Vector` built its result as `Vector(...)`, so the sum of two `FourVector`s was a plain `Vector`, with the Euclidean `magnitude` the spacetime vector refuses. Each operation that returns a vector (the sum, the difference, the negative, a scaling, `widened_by`, `nominal`, `radii`, `axis_sizes`) now builds `type(self)(...)`, and `_match` refuses two kinds at once: a vector of space and a vector of spacetime never add (A1.1). No vector of space changes: the arithmetic is the same, in the same order.
6. **The metric measures space; spacetime's interval is Tier 13b's (2026-10-06, when Tier 13b opened).** The overview's plan put Minkowski's product in `metric.py` as a fourth metric. Two facts of the code move it to Tier 13b's `spacetime.py` (CLAUDE.md, rule 8). A `Metric` holds a norm: its `length` is at least zero, and its `direction` divides by that length, as Tier 5's force formulation does. The interval of two events joined by light is zero, and of two joined by a clock below zero, so no `Metric` can hold it, and a scene that chose it as its metric of space would divide by zero in its first force. The code of `metric.py` is unchanged. A1.3 now says that a metric measures space within one frame, at one moment of it, and that the interval every frame agrees on is Tier 13b's (A13.2).
7. **Angles reduced by whole turns (2026-10-06, when Tier 9 opened).** An oscillator's phase ωt passes Tier 1's 8 rad within a second at ω = 10 rad/s, and the series refuse it (A1.9). Tier 6 had written `reduced(angle)` for a body's orientation, θ − 2πk with k the nearest whole number of turns, 2π's range counted k times; reduction by whole turns is Tier 1's mathematics, so it moves to `engine/tier1_vectors/angles.py`, and Tier 6 imports it from there (Tier 7 still imports it through Tier 6). The series still refuse an angle beyond 8 rad: a caller reduces first. A test takes cos 10 through two turns, 10 − 4π = −2.56637 rad, and sin 1000 through 159, each range holding the exact value.
8. **The cross product in space (2026-10-06, when Tier 11a opened).** The Lorentz force on a moving charge is q v × B, and a charge gyrating in a coil's field, a helix along a bottle's axis, a compass needle under a wire all leave the plane. `Vector.cross` of two vectors in space gives the vector (a_y b_z − a_z b_y, a_z b_x − a_x b_z, a_x b_y − a_y b_x): at right angles to both, its size the area of the parallelogram they span, its sense by the right-hand rule, x̂ × ŷ = ẑ. Each product's and each difference's rounding is counted (A0.8). The flat product, a_x b_y − a_y b_x, is the third component of the product in space of the same two vectors set in the plane z = 0, so Tier 6's torque is unchanged. A test of two hundred random pairs holds the exact answer in every range, and the product dotted with either factor agrees with zero. A1.6 now names the product in space.
