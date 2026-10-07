# Space

In the Second Day of Galileo's{{index:Galilei, Galileo}} *Dialogue Concerning the Two Chief World Systems* (1632){{chronology:galileo1632-dialogue}}, the Aristotelian Simplicio puts forward an argument against the motion of the Earth that had been repeated for centuries. A stone dropped from the top of a ship's mast falls at the foot of the mast when the ship stands still and some way behind it when the ship sails. If the Earth turned, a stone dropped from a tower would likewise fall behind the tower's foot; it falls at the foot; so the Earth stands still. Galileo's spokesman Salviati asks whether Simplicio has made the experiment of the ship. He has not, and Salviati answers that "anyone who does will find that the experiment shows exactly the opposite of what is written; that is, it will show that the stone always falls in the same place on the ship, whether the ship is standing still or moving with any speed you please." Pressed on whether he has made it himself, he replies: "Without experiment, I am sure that the effect will happen as I tell you, because it must happen that way".[@galileo2001dialogue, 167–169]

Two questions sit inside the exchange, and this chapter answers both. The first is how a body can have two motions at once, the ship's along the sea and its own fall, and keep each of them: what a position must be, and why the motions along different directions do not disturb each other. The second is what a passenger on a steadily moving ship can learn about its motion, which is the first statement of the principle of relativity. Tier 0's line cannot hold either question, since a stone falling on a moving ship has a position along the deck and a height at once; Tier 1 of the engine gives each body a position that is a vector. The chapter proceeds in logical order, from the vector to the projectile, to Galileo's{{index:Galilei, Galileo}} own test of the projectile on folio 116v, to the ship, and closes on the one property of space the chapter assumes and can vary, the way it measures length.

## Why a position is a vector {#sec:vectors}

A displacement has a size and a direction, and two displacements combine by placing one after the other: 3 m east and then 4 m north leaves a walker 5 m from the start, in a direction between the two. Written with one number per axis, x east and y north,

(3, 0) m + (0, 4) m = (3, 4) m,  {#eq:sum}

and the order does not matter, since 4 m north and then 3 m east ends at the same place. A *vector* is an object of this kind: it adds component by component, and a number scales every component alike. A position is the displacement from a chosen origin, so it is a vector; a velocity, v = dx/dt, is a difference of positions divided by a time, so it is a vector; and an acceleration, a = dv/dt, likewise. Each is a vector whose components share one dimension: a position's are all lengths, a velocity's all lengths per time (A1.1, A1.4).

The engine's `Vector` holds one `Quantity` per axis, each with its range, and it states its number of axes. Whether a scene is a plane of two axes, x along and y up, or a space of three, with z across, is a choice made per scene; the same type serves both, and vectors of different numbers of axes never combine (A1.2). Every operation on a vector is the arithmetic of {{ref:ch:1}} on each component, rounding counted.

A vector's length is Pythagoras's. For a displacement d = (d₁, d₂, …, d_N),

|d| = √(d₁² + d₂² + … + d_N²),  {#eq:euclid}

5 m for the walk of equation {{ref:eq:sum}}. The length is a choice about space as well, the *Euclidean metric* of flat space, and {{ref:sec:metric}} varies it (A1.3). One detail of the length's range follows from {{ref:ch:1}}. A component whose range reaches across zero has a square whose range does too, and the sum of the squares could then reach below zero, where no length lies. The engine cuts the range at zero, so a length's range runs from exactly 0 to a proven upper bound.

## The two motions do not disturb each other {#sec:independence}

A ball rolled off a table at 3 m/s and a ball let go beside it at the same moment land together, and the rolled ball lands 1.5 m out. Each moment of the fall finds the two balls at one height ({{ref:fig:rolled}}). The horizontal motion is uniform, the vertical one is the fall of {{ref:ch:2}}, and each goes on as if the other were absent. Under a constant acceleration a, the vector equation

x(t) = x₀ + v₀ t + ½ a t²  {#eq:vector-position}

holds because it holds on every axis separately (A1.5), each axis being a motion of {{ref:ch:2}}. [Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) runs the pair from a table 1.225 m high; both landings are noticed in one step, their windows holding the calculator's 0.5 s, and over its window the rolled ball lies between 1.4997 and 1.5006 m out.

::: figure rolled
{{svg:ch03.rolled_and_dropped}}
A ball rolled off a table at 3 m/s falls exactly as fast as a ball let go beside it, so the two are level at every moment. The dots are the calculator's places every 0.05 s for the two balls of the preset, starting 1.225 m up; each dotted line joins the two places at one moment. Both reach the floor at 0.5 s, the rolled ball 1.5 m out.
:::

Galileo{{index:Galilei, Galileo}} derived the independence from relativity, and the derivation shows why it must hold. Watch the rolled ball from a cart moving along the floor at 3 m/s, the ball's own horizontal speed. From the cart the ball has no horizontal velocity at all: it is a ball let go from rest, and it falls straight down as any such ball falls, since a steadily moving cart is as good a place to drop a ball as the floor ({{ref:sec:ship}}). Seen from the floor, that straight fall is carried along at 3 m/s. The independence of the axes is relativity applied to a fall.

Launched from the origin over level ground at a speed v and an angle θ above the horizontal, under a = (0, −g), a body has v₀ = (v cos θ, v sin θ). Its height y = v sin θ t − ½ g t² returns to zero at the *time of flight*, and in that time it travels the *range*:

T = 2 v sin θ / g,  R = v cos θ T = v² sin 2θ / g.  {#eq:range}

The range is largest at θ = 45°, and since sin 2θ = sin(180° − 2θ), the angles θ and 90° − θ give one range. Galileo{{index:Galilei, Galileo}} proved both in the Fourth Day of the *Two New Sciences*; his Sagredo remarks that the second was proved "by argumentation alone", a fact "which has perhaps never been observed in experience".[@galileo1914twonew, 275–276] Eliminating t = x/(v cos θ) gives the path,

y = x tan θ − g x² / (2 v² cos² θ),  {#eq:parabola}

a parabola, which for a launch along the level, θ = 0, is Galileo's{{index:Galilei, Galileo}} *semi-parabola*: "A projectile which is carried by a uniform horizontal motion compounded with a naturally accelerated vertical motion describes a path which is a semi-parabola."[@galileo1914twonew, 245]

[Ball launched at 45 degrees](preset:LAUNCH_45) throws a ball at 20 m/s and 45° under 9.8 m/s². The calculator puts its top at 1.4430751 s, 20.408 m along and 10.204 m up, and its landing at 2.8861501 s, 40.816 m out. Stepped every millisecond, the top is noticed at 1.444 s in a window from 1.443 to 1.444 s and the landing at 2.888 s in a window from 2.886 to 2.889 s, both validated. [Angles that land together](preset:COMPLEMENTARY_ANGLES) launches five balls at 20 m/s and 15° to 75° ({{ref:fig:angles}}). The calculator gives the range at 15° as 20.408163265306122 m and at 75° as 20.40816326530611 m. In binary64 the two numbers differ in their last two digits, and a test with `==` would call the ranges unequal; their ranges, each of radius about 5 × 10⁻¹⁴ m, overlap, and the engine reports that they agree, which is all the arithmetic can prove and all Galileo's{{index:Galilei, Galileo}} proposition asserts.

::: figure angles
{{svg:ch03.launch_angles}}
At one speed, launches whose angles exceed and fall short of 45° by equal amounts land at one place. The curves are the calculator's paths at 20 m/s and 15°, 30°, 45°, 60° and 75° under 9.8 m/s²; the pairs 15° and 75°, 30° and 60° share a range, 20.408 m and 35.348 m, and 45° reaches farthest, 40.816 m.
:::

The angles enter through sines and cosines, and the engine computes them with ranges like every other number. It sums the Taylor series, sin x = x − x³/3! + x⁵/5! − …, term by term in its own arithmetic, stops when the next term falls below 10⁻²⁰, and widens the range by the first term left out, which bounds the remainder because no derivative of the sine exceeds 1 in size (A1.8). sin 30° comes out as 0.49999999999999994 ± 2.1 × 10⁻¹⁶, a range that holds ½ exactly; sin 45° has a radius of 2.7 × 10⁻¹⁶. At 8 rad the terms climb to several hundred before they cancel, and the radius grows to 4.5 × 10⁻¹³, the effect {{ref:sec:1/dependency}} described; the engine refuses angles beyond 8 rad.

[One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) puts the independence to the test the engine can make most sharply. It launches two balls upward at 14.7 m/s, one at 5 m/s along and one at 25 m/s along. Their heights are equal bit for bit at every step, and both land at the calculator's 3 s, 15 m and 75 m from the start. Before Galileo{{index:Galilei, Galileo}} many held that a body's speed along the ground slows its fall; under that rule the faster ball would land later. In the sandbox the axes can be coupled by hand, by giving the fast ball −8 m/s² in place of −9.8 m/s², and it then lands at 3.675 s, 91.9 m out. No falling body near the ground has been found to do this, to the precision of every test of the parabola since Galileo's.

Forward Euler, stepping each axis on its own (A1.7), keeps the shape. With no horizontal acceleration, Euler's x is v_x t exactly and its y lags as in {{ref:ch:2}}, so Euler's path is y = −g x²/(2 v_x²) + (v_y/v_x + g dt/(2 v_x)) x: a parabola with the true curvature and a slope raised by g dt/(2 v_x). {{ref:fig:projectile-applet}} runs the launch in the browser at any speed and angle.

::: figure projectile-applet
{{applet:tier1.projectile}}
A launch at any speed and angle, worked by the port of the engine's vectors and sines: the calculator's parabola beside forward Euler's steps, with the time of flight, the range and the top, each with its range. Complementary angles give ranges that agree.
:::

## Folio 116v: Galileo's test of the semi-parabola {#sec:folio116}

Folio 116v of the same manuscript as {{ref:ch:2}}'s folio 107v records the experiment by which Galileo{{index:Galilei, Galileo!folio 116v}} tested the semi-parabola. A ball rolled down an inclined plane from a chosen height above a table, was turned to the horizontal by a short level shelf at the foot of the plane, left the table's edge moving horizontally, and fell to the floor. Galileo recorded the height of release above the table and the distance from the table's foot at which the ball landed.[@dickey1995galileo, §2.1; @drake1975parabolic; @hill1988dissecting] The distances, as Drake{{index:Drake, Stillman}} read them and as Dickey{{index:Dickey, David A.}} and Arnold{{index:Arnold, J. Tim}} reprint them, are 800, 1172, 1328, 1340 and 1500 punti for heights of 300, 600, 800, 828 and 1000 punti.[@dickey1995galileo, Table 1b]

The theory of the experiment combines {{ref:ch:2}} with the independence of the axes. Equation {{ref:eq:2/speed-place}} gives the speed at the foot of the plane: v² is in proportion to the height fallen, so v ∝ √h, and a ball that rolls keeps the proportion, since rolling takes a fixed fraction of the speed. The fall from the table's edge to the floor takes the same time for every throw, since it starts with no vertical velocity from the same height. The distance along the floor is the horizontal speed times that time:

d = k √h.  {#eq:root-law}

Galileo's{{index:Galilei, Galileo!folio 116v}} own arithmetic in the margin of the folio works this prediction from the first throw. He computes 800 √(600/300) as √(1600 × 800) = 1131, and in the same way 1306 for 800 punti, 1329 for 828 and 1460 for 1000.[@galileo-ms72, fol. 116v, C01, C06–C08] The measured distances exceed his predictions by 41, 22, 11 and 40 punti, between 0.8 % and 3.6 %.

The engine's test of the table follows {{ref:ch:2}}'s. No uncertainty is stated, so σ is read from the scatter about equation {{ref:eq:root-law}}: fitted in logarithms, k = 46.99 punti per square-root punto, and the readings scatter about it by 1.4 %. By that measure the rival guess that the distance grows in proportion to the height, as it would if the speed at the foot grew in proportion to the height fallen, disagrees at four of the five readings, by 7.6σ to 22σ, and is in tension at the fifth. Fitting the power, d = c h^b, gives b = 0.515 ± 0.015, 1.0σ from ½ ({{ref:fig:folio116}}).

::: figure folio116
{{svg:ch03.folio_116v}}
The distances of Galileo's horizontal projections on folio 116v grow as the square root of the height from which the ball was released. The blue dots are the measured distances, the amber rings Galileo's own predictions from the first throw, 800 √(h/300) punti, with the excess of each measurement marked; the pink curve is 46.99 √h punti fitted to all five, about which the readings scatter by 1.4 %; the dashed line is a distance in proportion to the height, fitted the same way.
:::

The measured distances lie above Galileo's{{index:Galilei, Galileo!folio 116v}} predictions at every height, which says that the first throw, the anchor of his arithmetic, fell short of the line through the others; the fitted curve passes 14 punti above it. The folio does not say why. Drake{{index:Drake, Stillman}} and Hill{{index:Hill, David K.}} read the wording and the numbers of the folio differently, and the reader who wants the reconstruction of the apparatus, the height of the table and the role of the shelf should go to their papers.[@drake1975parabolic; @hill1988dissecting] What the numbers establish without the reconstruction is the law of equation {{ref:eq:root-law}}, at the precision of their own scatter.

## Galileo's ship {#sec:ship}

The independence of the axes rested on a claim this section makes good: that a steadily moving cart, or ship, is as good a place for an experiment as the ground. Galileo{{index:Galilei, Galileo}} stated it in the Second Day of the *Dialogue*{{index:Galilei, Galileo!ship}}: "Shut yourself up with some friend in the main cabin below decks on some large ship, and have with you there some flies, butterflies, and other small flying animals." With a bowl of fish and a bottle dripping into a narrow-mouthed vessel beneath it, the passenger is to watch everything while the ship stands still, and then "have the ship proceed with any speed you like, so long as the motion is uniform and not fluctuating this way and that. You will discover not the least change in all the effects named, nor could you tell from any of them whether the ship was moving or standing still." The reason, Salviati says, is "that the ship's motion is common to all the things contained in it, and to the air also."[@galileo2001dialogue, 216–218] This is the *principle of relativity*, in its first statement.

The principle follows from a description of one motion from two places. Let a ship move at a constant velocity u. A place x measured from a mark on the shore is

x′ = x − u t,  t′ = t,  {#eq:galilean}

measured from a mark on the deck, the two frames keeping one clock. Differentiating once and twice,

v′ = v − u,  a′ = a.  {#eq:velocity-addition}

Velocities add as vectors, and accelerations are the same in both frames, as are the separations of bodies, x₁ − x₂ = x₁′ − x₂′. A law of motion that speaks of accelerations and of the relative places of bodies reads the same on deck and ashore, and no experiment can tell the two apart. Equation {{ref:eq:galilean}} is the *Galilean transformation*; the single clock in it is the assumption of absolute time, every event having one moment for every observer (A0.22), which {{ref:part:IX}} replaces.

The stone from the mast shares the ship's velocity at the moment it is let go. Over the shore it moves at u along and falls as any body falls, so it lands at the foot of the mast, which has moved on by the same distance ({{ref:fig:mast}}). Simplicio's stone, which loses the ship's velocity on release, would land behind the mast by u times the time of the fall: from a 20 m mast at 5 m/s, 5 × 2.0203 = 10.1 m. A sailor could then measure the ship's speed with a stone and a tape, and one frame, the one in which stones fall at the foot of the mast, would be singled out from all others.

::: figure mast
{{svg:ch03.mast}}
A stone let go from the top of a 20 m mast on a ship sailing at 5 m/s falls at the foot of the mast. Left: from the shore the stone follows a semi-parabola and lands at the foot of the mast, which has moved 10.1 m in the 2.0203 s of the fall; the ring marks where it would land had it lost the ship's velocity. Right: from the deck the same stone falls straight down beside the mast, and the ring lies 10.1 m astern.
:::

The presets of Tier 1 run Galileo's{{index:Galilei, Galileo}} cabin. [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN) plays one lob, at (4, 4.91) m/s, on a train doing 30 m/s and on a platform. Over the ground the train's ball moves at (34, 4.91) m/s and flies 34 m, the platform's 4 m; seen from its thrower each is at (2, 1.229955 ± 0.0025) m at 0.5 s and at (4, 0.00491 ± 0.0049) m at 1 s, and both catches are validated in one window, 0.999 to 1.001 s. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) adds a shot of (−25, 9.82) m/s to a train's (25, 0) m/s: for the ground the ball has no horizontal velocity, and its x is exactly 0 m at every step while the cannon moves on. [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) throws a ball straight up at 9.8 m/s from a cart doing 2 m/s; it tops out at 1 s and lands back in the cart at 2 s, 4 m along. {{ref:fig:mast-applet}} lets the reader set the ship's speed.

::: figure mast-applet
{{applet:tier1.mast}}
The stone let fall from a moving ship's mast, seen from the shore and from the deck, on the port of the engine's vectors; change the ship's speed and the stone still lands at the foot of the mast.
:::

Velocities add without limit only far below the speed of light. {{ref:part:IX}} replaces the sum u + v by (u + v)/(1 + uv/c²); for a 4 m/s throw on a train at 30 m/s the correction uv/c² is 1.3 × 10⁻¹⁵, below the last digit binary64 keeps for these speeds.

## The edge of relativity: an accelerating train {#sec:accelerating}

Galileo's{{index:Galilei, Galileo}} condition, "so long as the motion is uniform", marks the principle's edge. [One ball, two trains](preset:ONE_BALL_TWO_TRAINS) tosses a ball straight up beside two trains moving at 10 m/s, one steady and one speeding up at 2 m/s². The ball comes back to hand height at 1 s, 10 m along: in the steady passenger's hand, and 1 m behind the speeding one, whose sandbox reads the ball at (−1.001 ± 0.001, 0 ± 0.0049) m. Seen from the speeding train the ball moved with an acceleration of (−2, −9.8) m/s², as if pushed backwards by something that is not there. By equation {{ref:eq:velocity-addition}} differentiated once more, a frame with an acceleration A sees every body with a′ = a − A; the steady frames are the ones in which accelerations agree, and an experiment inside a frame can tell whether the frame accelerates.

Kinematics cannot say which frames are the steady ones: every acceleration in this chapter is given, and nothing causes it. {{ref:ch:4}} answers with Newton's first law, which defines the *inertial frames* as those in which a body left alone moves in a straight line at a steady speed.

## The metric of space, and taxicab space {#sec:metric}

Everything in this chapter so far measured a length by equation {{ref:eq:euclid}}. The choice is a property of space, and the engine makes it a choice of each scene (A1.3): `Scene.set_metric` takes "euclidean", "manhattan" or "chebyshev". The *taxicab* or Manhattan metric measures a displacement by the walk along a grid, |d₁| + |d₂|; the third measures it by its largest component, max(|d₁|, |d₂|). The walk of equation {{ref:eq:sum}} is 5 m by Pythagoras, 7 m by taxicab and 4 m by its largest component.

What changes is visible in the set of places 1 m from the origin ({{ref:fig:metrics}}): a circle under Pythagoras, a square standing on a corner under the taxicab metric, a square under the third. Turn a displacement of 5 m and its Euclidean length stays 5 m in every direction; its taxicab length runs from 5 m along an axis to 7.07 m at 45°, and its largest component from 5 m to 3.54 m. Of the three, only Pythagoras's length is the same in every direction. A space measured by the taxicab metric has preferred directions, its axes, and any law stated with lengths, a force that weakens with distance or a speed limit, reads differently in different directions.[@krause1986taxicab]

::: figure metrics
{{svg:ch03.metrics}}
Only the Euclidean length of a displacement stays the same when the displacement is turned. Left: the places 1 m from the origin under the Euclidean metric (blue circle), the taxicab metric (pink diamond) and the largest-component metric (amber square). Right: the length of a displacement of 5 m, by Pythagoras, turned through 0° to 90°, under each metric: 5 m throughout, 5 to 7.07 m, and 5 to 3.54 m, the engine's `Metric.length` of the turned vector at every 2°.
:::

The kinematics of this chapter survives any of the three. Equation {{ref:eq:vector-position}} is a statement about each axis separately, and the projectile's time of flight and range along the x axis use no length at all. What the metric changes is every statement about a size: the speed |v| of a launch at (14.14, 14.14) m/s is 20 m/s by Pythagoras and 28.28 m/s by taxicab, and the claim that the range is greatest at 45° for a given speed holds only when speed is measured as Pythagoras measures it. The difference matters once forces depend on distance. {{ref:ch:7}} runs a moon round a planet in taxicab space. With the force taken from a potential, [A taxicab orbit, its force a potential's gradient](preset:TAXICAB_ORBIT_BY_POTENTIAL) keeps the energy, and over its saved 73 s run the moon's angular momentum swings between 21.5 and 36.7 kg m²/s; with the force taken as a law along the line, [A taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE) keeps the angular momentum and loses the energy. Preferred directions cost one conservation law or the other, and the connection between the sameness of space in every direction and that conservation law is one of the threads of the book, stated whole in {{ref:part:VI}}.

## What space establishes {#sec:space-conclusion}

A position is a vector, one number per axis, combining tip to tail, and its length is Pythagoras's by a choice of space that the engine names and can vary. Under a constant acceleration the motion along each axis is the motion of {{ref:ch:2}}, and the axes do not disturb each other; the path is a parabola, its range v² sin 2θ / g, and Galileo's{{index:Galilei, Galileo}} horizontal projections on folio 116v follow the square root of the height of release, as the combination of the law of fall and the independence of the axes requires, at the precision of their own scatter. The independence is a consequence of relativity: a steadily moving ship is as good a place for any experiment as the shore, velocities add, accelerations are shared, and the stone falls at the foot of the mast. The principle reaches as far as uniform motion and no farther; an accelerating frame shows itself.

Every acceleration in Part I was given. The same push moves a shopping cart far more than a car, and kinematics has no word for a push or for heaviness. {{ref:part:II}} asks why bodies accelerate as they do, and opens with the frames in which a body left alone keeps its velocity.

## Problems

::: problem vector-why conceptual
A walker goes 3 m east and then 4 m north; another goes 4 m north and then 3 m east. Explain why the two end at one place, and which property of vector addition this is.
::: shows
That each displacement adds component by component, (3, 0) + (0, 4) = (0, 4) + (3, 0) = (3, 4) m, the commutative property, which holds because the sum of numbers on each axis is commutative.
:::

::: problem mast-conceptual conceptual
Galileo's Salviati says the cabin experiments must be made below decks. Explain why the smoke and the flies would show the ship's motion on the open deck, and why this does not refute the principle of relativity.
::: shows
That on the open deck the air does not share the ship's velocity, so bodies carried by the air fall behind; and that the principle concerns everything in a frame moving together, the air included, as Salviati's reason, "the ship's motion is common to all the things contained in it, and to the air also", states.
:::

::: problem range-derive derivation
Derive equation {{ref:eq:range}} and equation {{ref:eq:parabola}} from equation {{ref:eq:vector-position}}, and show that the top of the path comes at T/2, at a height v² sin² θ / (2g).
::: shows
The height's quadratic and its second root T; R = v cos θ T with 2 sin θ cos θ = sin 2θ; t eliminated; and the vertical velocity zero at v sin θ / g, with the height there.
:::

::: problem euler-path derivation
Show that forward Euler's path for a launch with no horizontal acceleration is a parabola with the true curvature and a slope raised by g dt/(2 v_x).
::: shows
x_n = v_x t_n exactly, y_n = v_y t_n − ½ g t_n (t_n − dt) from {{ref:ch:2}}, and t_n = x_n/v_x substituted.
:::

::: problem root-law derivation
Derive equation {{ref:eq:root-law}} for folio 116v from equation {{ref:eq:2/speed-place}} and the independence of the axes, and show that a ball that rolls obeys it with a different k.
::: shows
v² = 2 a L at the foot of the plane with L in proportion to h, so v ∝ √h; a fall time fixed by the table's height; d = v t; and rolling as a fixed fraction of the speed, absorbed into k.
:::

::: problem taxicab-length derivation
Show that a displacement of Euclidean length L turned through φ has taxicab length L(|cos φ| + |sin φ|), greatest at 45°, where it is √2 L.
::: shows
The components L cos φ and L sin φ, their sizes summed, and the maximum of cos φ + sin φ = √2 sin(φ + 45°) on [0°, 90°].
:::

::: problem tower-estimate estimate
Simplicio's stone falls from a tower 50 m high on an Earth that turns. Estimate how far behind the tower's foot it would land if it lost the Earth's eastward velocity on release, at the latitude of Florence, where the ground moves east at about 340 m/s.
::: shows
A fall time of about √(2 × 50/9.8) = 3.2 s and a lag of about 340 × 3.2 ≈ 1.1 km: a test any observer could make, which shows that the stone keeps the Earth's velocity.
:::

::: problem rain-estimate estimate
Rain falls straight down at 8 m/s. At what angle from the vertical does it appear to fall to a passenger in a car at 6 m/s, and at what speed?
::: shows
The relative velocity (−6, −8) m/s by equation {{ref:eq:velocity-addition}}, 10 m/s at 37° from the vertical, as [Rain seen from a moving car](preset:RAIN_AND_CAR) shows.
:::

::: problem complementary-run computational
Load [Angles that land together](preset:COMPLEMENTARY_ANGLES) and read each landing. Check that 15° and 75° land at ranges that agree, and explain why their landings are noticed at different moments.
::: shows
Ranges of 20.408 m each, agreeing within their radii; times of flight 1.056 s and 3.943 s from equation {{ref:eq:range}}, since the steeper launch rises higher.
:::

::: problem folio116-fit computational
Fit d = k √h and d = c h to the five readings of folio 116v in logarithms, estimate σ from the scatter about the first, and give each model's verdict at each reading. Then fit d = c h^b and state the verdict on b = ½.
::: shows
k = 46.99, a scatter of 1.4 %, agreement at every reading for the square root; for the proportion, disagreement at 300, 800, 828 and 1000 punti and tension at 600; b = 0.515 ± 0.015, 1.0σ from ½.
:::

::: problem accelerating-run computational
Run [One ball, two trains](preset:ONE_BALL_TWO_TRAINS) and read the ball from each train at 1 s in the sandbox's Relative motion tab. Predict the speeding train's reading from a′ = a − A before running it.
::: shows
The ball in the steady passenger's hand, and (−1, 0) m from the speeding passenger, ½ × 2 × 1² = 1 m behind, read as (−1.001 ± 0.001, 0 ± 0.0049) m.
:::

## Further reading

- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems*, translated by Stillman Drake (Modern Library, 2001), Second Day, pp. 167–169 and 216–218: the stone from the mast and the cabin below decks.
- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914), Fourth Day, pp. 244–276: the semi-parabola and the ranges at complementary angles.
- Stillman Drake and James MacLachlan, "Galileo's Discovery of the Parabolic Trajectory", *Scientific American* 232, no. 3 (1975), and David K. Hill, "Dissecting Trajectories", *Isis* 79 (1988): two readings of folio 116v.
- David A. Dickey and J. Tim Arnold, "Teaching Statistics with Data of Historic Significance", *Journal of Statistics Education* 3, no. 1 (1995): folio 116v's data and its companion table, with a discussion of fitting them.
- Eugene F. Krause, *Taxicab Geometry* (Dover, 1986): the geometry of the taxicab metric.
- The engine's own account: Tier 1's notes, `docs/tier_notes/tier1.md`, and the metric, `engine/tier1_vectors/metric.py`.
