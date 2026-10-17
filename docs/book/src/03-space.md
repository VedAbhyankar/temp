# Space

{{ref:ch:2}} ended on a line. A falling body has one coordinate, its height, and the law of fall and the step that follows it are statements about one number. A ball thrown across a field moves along the ground and up at once, and Galileo's{{index:Galilei, Galileo}} critics had made of that double motion an argument against the motion of the Earth. In the Second Day of his *Dialogue Concerning the Two Chief World Systems* (1632){{chronology:galileo1632-dialogue}}, the Aristotelian Simplicio puts it forward. A stone dropped from the top of a ship's mast falls at the foot of the mast when the ship stands still and some way behind it when the ship sails. If the Earth turned, a stone dropped from a tower would likewise fall behind the tower's foot; it falls at the foot; so the Earth stands still. Galileo's spokesman Salviati asks whether Simplicio has made the experiment of the ship. He has not, and Salviati answers that "anyone who does will find that the experiment shows exactly the opposite of what is written; that is, it will show that the stone always falls in the same place on the ship, whether the ship is standing still or moving with any speed you please." Pressed on whether he has made it himself, he replies: "Without experiment, I am sure that the effect will happen as I tell you, because it must happen that way".[@galileo2001dialogue, 167–169]

Two questions sit inside the exchange. The first is how a body can have two motions at once, the ship's along the sea and its own fall, and keep each of them: what a position must be, and why the motions along different directions do not disturb each other. The second is what a passenger on a steadily moving ship can learn about its motion, the first statement of the principle of relativity. Both take the reader from the line into space, and the order here is logical: the position first, then the paths it traces, then the ship, then the one property of space this text assumes and can vary, the way it measures length.

::: sim
The numbers of this stretch are read as the book is built from `tools/book_figures/ch03.py`, on the vectors, sines and calculator of Tier 1 (`engine/tier1_vectors/`).

{{session}}
>>> from book_figures import ch01, ch03
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## Why a position is a vector {#sec:vectors}

A displacement has a size and a direction, and two displacements combine by placing one after the other: 3 m east and then 4 m north leaves a walker 5 m from the start, in a direction between the two. Written with one number per axis, x east and y north,

(3, 0) m + (0, 4) m = (3, 4) m,  {#eq:sum}

and the order does not matter, since 4 m north and then 3 m east ends at the same place. A *vector* is an object of this kind: it adds component by component, and a number scales every component alike. The numbers are its components *in a frame*, a choice of origin and of axes; the vector is the arrow they describe.

A displacement needs no origin. It is the step from one place to another, and two observers who measure from different points agree on it. A *position* is the displacement from a chosen origin to the body, and it changes with the origin. {{ref:fig:origin}} draws two places A and B seen from two origins O and O′. From O they lie at (2, 3) m and (5, 4) m, from O′ at (−5, 2.5) m and (−2, 3.5) m; the step from A to B is (3, 1) m from either. A velocity is the rate of change of a position, and a difference of positions is a displacement, so the origin drops out: a velocity is a vector that two observers at rest with respect to one another agree on. So is an acceleration.

::: figure origin
{{svg:ch03.origin_and_displacement}}
A position depends on the origin it is measured from, and a displacement does not. The solid arrows are the positions of A and B measured from O; the dashed arrows are the positions of the same two places measured from O′, 7 m along and 0.5 m up from O. The heavy arrow from A to B is the displacement, (3, 1) m, the same from either origin.
:::

On a line, as in {{ref:ch:2}}, a position has one component, and a vector of one component is a signed number. In a plane it has two, and in space three. The arithmetic of vectors is the same for every number of axes, and nothing here depends on which until the handedness of {{ref:sec:handedness}}; two vectors of different numbers of axes do not combine. The scalar of {{ref:sec:1/ranges}} enters as the factor of a vector, and a vector's components are scalars with their ranges: a scalar times a vector multiplies each component by the corner rule of {{ref:ch:1}}.

::: sim
`Vector` in `engine/tier1_vectors/vector.py` holds one `Quantity` per axis and states its number of axes; a scene of two axes or three is a choice per scene, and vectors of different numbers of axes never combine (A1.1, A1.2, A1.4). Every operation on a vector is Tier 0's arithmetic on each component, rounding counted.
:::

A vector's length is Pythagoras's. For a displacement d = (d₁, d₂, …, d_N),

|d| = √(d₁² + d₂² + … + d_N²),  {#eq:euclid}

5 m for the walk of equation {{num:eq:sum}}. The length is a choice about space as well, the *Euclidean metric* of flat space, and {{ref:sec:metric}} varies it and shows what singles it out. One detail of the length's range follows from {{ref:ch:1}}. A component whose range reaches across zero has a square whose range does too, and the sum of the squares could then reach below zero, where no length lies. The range is cut at zero, so a length's range runs from exactly 0 to a proven upper bound.

## A path and its clock {#sec:path}

A body that moves in a plane has two coordinates at every moment, and the record of its motion can be drawn in two ways that show different things. The *path* is the curve of its places, y against x. The *graphs* are each coordinate against the time, x against t and y against t. {{ref:fig:path-clock}} draws one throw both ways. The path shows where the body went and hides when: a dot on it carries no time unless a label is written beside it, and a body that went the same way twice as fast would leave the same curve. The graphs put the time on an axis, and their slopes are the components of the velocity. Passing from the graphs to the path eliminates the time; passing back needs the clock the path has dropped.

::: figure path-clock
{{svg:ch03.path_and_clock}}
One throw, at 20 m/s and 45°, drawn as a path and as two graphs. Left: the path, y against x, with the dots labelled by the moments the body passes them; without the labels the curve would not say when. Right: x against t, a straight line whose slope is the steady horizontal velocity, and y against t, the parabola of {{ref:ch:2}}'s fall with an upward start.
:::

The velocity of a path is defined as on a line, as a limit: v(t) is the limit of [r(t + h) − r(t)]/h as h shrinks toward zero, where r(t) is the position and the quotient is a vector, a displacement scaled by 1/h. In a fixed frame the limit can be taken one component at a time. The size of a vector is at most the sum of the sizes of its components and at least the size of each one, so the quotient comes within ε of a vector v exactly when each of its components comes within ε of v's, up to a factor of the number of axes; the vector limit exists when the component limits do, and it is the vector of them. The same holds of a sum of steps, the integral of {{ref:sec:2/area}}: a vector integral in a fixed frame is the vector of the integrals of its components. The condition that the frame be fixed matters, and {{ref:sec:curve}} meets a frame that turns.

## The two motions do not disturb each other {#sec:independence}

A ball rolled off a table at 3 m/s and a ball let go beside it at the same moment land together, and the rolled ball lands 1.5 m out. Each moment of the fall finds the two balls at one height ({{ref:fig:rolled}}). The horizontal motion is uniform, the vertical one is the fall of {{ref:ch:2}}, and each goes on as if the other were absent. Under a constant acceleration a, the vector equation

x(t) = x₀ + v₀ t + ½ a t²  {#eq:vector-position}

holds because it holds on every axis separately, each axis being a motion of {{ref:ch:2}}, and the limits of {{ref:sec:path}} make the vector the sum of its components' motions.

::: figure rolled
{{svg:ch03.rolled_and_dropped}}
A ball rolled off a table at 3 m/s falls exactly as fast as a ball let go beside it, so the two are level at every moment. The dots are the calculator's places every 0.05 s for the two balls, starting 1.225 m up; each dotted line joins the two places at one moment. Both reach the floor at 0.5 s, the rolled ball 1.5 m out.
:::

::: sim
[Rolled off a table, and dropped](preset:ROLLED_OFF_A_TABLE) runs the pair from a table 1.225 m high under a uniform 9.8 m/s², the round value the Tier 1 presets use; both landings are noticed in one step, their windows holding the calculator's 0.5 s, and over its window the rolled ball lies between 1.4997 and 1.5006 m out (A1.5).
:::

The numbers of this stretch take the pull as a constant 9.8 m/s². The real pull at the ground, {{ref:sec:2/pull}} found, is {{eval:number(ch03.surface_pull().value, 5)}} m/s² for a sphere and somewhat less at any real place, and it varies by six parts in a million over 20 m of height. Every conclusion drawn here, the independence of the axes, the parabola, the equal ranges at complementary angles, holds for any constant pull, and the numbers would change in their third figure with another.

Galileo{{index:Galilei, Galileo}} derived the independence from relativity, and the derivation shows why it must hold. Watch the rolled ball from a cart moving along the floor at 3 m/s, the ball's own horizontal speed. From the cart the ball has no horizontal velocity at all: it is a ball let go from rest, and it falls straight down as any such ball falls, since a steadily moving cart is as good a place to drop a ball as the floor ({{ref:sec:ship}}). Seen from the floor, that straight fall is carried along at 3 m/s. The independence of the axes is relativity applied to a fall.

Launched from the origin over level ground at a speed v and an angle θ above the horizontal, under a = (0, −g), a body has v₀ = (v cos θ, v sin θ). Its height y = v sin θ t − ½ g t² returns to zero at the *time of flight*, and in that time it travels the *range*:

T = 2 v sin θ / g,  R = v cos θ T = v² sin 2θ / g.  {#eq:range}

The range is largest at θ = 45°, and since sin 2θ = sin(180° − 2θ), the angles θ and 90° − θ give one range. Galileo{{index:Galilei, Galileo}} proved both in the Fourth Day of the *Two New Sciences*; his Sagredo remarks that the second was proved "by argumentation alone", a fact "which has perhaps never been observed in experience".[@galileo1914twonew, 275–276] Eliminating t = x/(v cos θ) gives the path,

y = x tan θ − g x² / (2 v² cos² θ),  {#eq:parabola}

a parabola, which for a launch along the level, θ = 0, is Galileo's{{index:Galilei, Galileo}} *semi-parabola*: "A projectile which is carried by a uniform horizontal motion compounded with a naturally accelerated vertical motion describes a path which is a semi-parabola."[@galileo1914twonew, 245] Equation {{num:eq:parabola}} is the change of representation of {{ref:fig:path-clock}} worked in symbols: the time eliminated, the path left.

At 20 m/s and 45° the calculator puts the top of the path at 1.4430751 s, 20.408 m along and 10.204 m up, and the landing at 2.8861501 s, 40.816 m out. Five balls at 20 m/s and 15° to 75° show the equal ranges ({{ref:fig:angles}}). The calculator gives the range at 15° as {{eval:ch01.written(ch03.landing("20", "15")[1])}} and at 75° as {{eval:ch01.written(ch03.landing("20", "75")[1])}}. The two midpoints differ in their last digits, and a test of the floats for equality would call the ranges unequal; the ranges overlap, so the two agree, which is all the arithmetic can prove and all Galileo's{{index:Galilei, Galileo}} proposition asserts.

::: figure angles
{{svg:ch03.launch_angles}}
At one speed, launches whose angles exceed and fall short of 45° by equal amounts land at one place. The curves are the calculator's paths at 20 m/s and 15°, 30°, 45°, 60° and 75° under 9.8 m/s², each labelled at its top with its angle; the solid curves are 15°, 45° and 75°, the dashed ones 30° and 60°. The pairs 15° and 75°, 30° and 60° share a range, 20.408 m and 35.348 m, and 45° reaches farthest, 40.816 m.
:::

::: sim
[Ball launched at 45 degrees](preset:LAUNCH_45) is the throw at 20 m/s, stepped every millisecond: the top is noticed at 1.444 s in a window from 1.443 to 1.444 s and the landing at 2.888 s in a window from 2.886 to 2.889 s, both validated. [Angles that land together](preset:COMPLEMENTARY_ANGLES) launches the five balls; `agrees` reports that the two ranges agree, and `==` on two quantities is refused (A0.9).
:::

The angles enter through sines and cosines, and these too must carry ranges. A sine is computed from its series, sin x = x − x³/3! + x⁵/5! − …, summed term by term until a term falls below a set size. The range must hold what the terms left out add up to, and a theorem of the calculus bounds it. *Taylor's theorem*{{index:Taylor's theorem}} with Lagrange's form of the remainder says that a function f with n + 1 derivatives on an interval about 0 has, for each x in it,

f(x) = f(0) + f′(0) x + f″(0) x²/2! + … + f⁽ⁿ⁾(0) xⁿ/n! + f⁽ⁿ⁺¹⁾(ξ) xⁿ⁺¹/(n + 1)!  {#eq:taylor}

for some ξ between 0 and x. The proof is Rolle's theorem of {{ref:sec:2/area}} applied n + 1 times. Let P(t) be the sum of the first n + 1 terms with t in place of x, and choose the number K so that g(t) = f(t) − P(t) − K tⁿ⁺¹ vanishes at t = x. Then g and its first n derivatives vanish at 0, since P matches f and its derivatives there, and g vanishes at x as well. Rolle's theorem gives a zero of g′ between 0 and x; with g′(0) = 0 it gives a zero of g″ between 0 and that point; and so on, until a zero ξ of g⁽ⁿ⁺¹⁾ = f⁽ⁿ⁺¹⁾ − (n + 1)! K, so that K = f⁽ⁿ⁺¹⁾(ξ)/(n + 1)!, which is equation {{num:eq:taylor}} at t = x. Every derivative of the sine is a sine or a cosine, at most 1 in size, so the sum stopped at the term in xⁿ errs by at most |x|ⁿ⁺¹/(n + 1)!, the size of the next term. That bound widens the range. sin 30° comes out as {{eval:ch01.written(ch03.sine_of_degrees("30"))}}, a range that holds ½ exactly. At 8 rad the terms climb to several hundred before they cancel to a sine below 1, the cancellation of {{ref:sec:1/dependency}}, and the radius grows a thousandfold; angles beyond 8 rad are first reduced by whole turns.

::: sim
`sin` and `cos` in `engine/tier1_vectors/angles.py` sum the series in quantities, stop at the first term below 10⁻²⁰, and widen the range by that term, the bound of equation {{num:eq:taylor}} (A1.8); an angle beyond 8 rad is refused until `reduced` brings it within (A1.9).
:::

One upward speed with two speeds along puts the independence to the sharpest test a computation can make. Two balls go up at 14.7 m/s, one at 5 m/s along and one at 25 m/s along. Their heights are equal bit for bit at every step, and both land at 3 s, 15 m and 75 m from the start. Before Galileo{{index:Galilei, Galileo}} many held that a body's speed along the ground slows its fall; under that rule the faster ball would land later. Coupling the axes by hand, giving the fast ball −8 m/s² in place of −9.8 m/s², lands it at 3.675 s, 91.9 m out. No falling body near the ground has been found to do this, to the precision of every test of the parabola since Galileo's.

::: sim
[One upward speed, two speeds along](preset:SAME_UPWARD_SPEED) is the pair of balls, and the sandbox couples the axes by setting the fast ball's acceleration. Forward Euler steps each axis on its own (A1.7): with no horizontal acceleration Euler's x is $v_x$ t exactly and its y lags as in {{ref:ch:2}}, so Euler's path is the parabola with the true curvature and a slope raised by g dt/(2 $v_x$).
:::

{{ref:fig:projectile-applet}} runs the launch in the browser at any speed and angle.

::: figure projectile-applet
{{applet:tier1.projectile}}
A launch at any speed and angle, on the arithmetic of vectors and sines with ranges: the calculator's parabola beside forward Euler's steps, with the time of flight, the range and the top, each with its range. Try two angles that sum to 90° and compare their ranges.
:::

## Motion along a curve {#sec:curve}

A projectile's acceleration points one way through its whole flight, and its path still bends. A stone whirled on a string bends more sharply, and at a steady speed. Its acceleration cannot then lie along its velocity, which would change the speed; it must turn the velocity. A stone going round a 2 m circle at 3 rad/s moves at 6 m/s at every moment. Its velocity at the start is (0, 6) m/s and a quarter of a turn later (−6, 0) m/s: the velocity has changed by (−6, −6) m/s, 8.49 m/s in size, in the π/6 = 0.524 s of the quarter turn, though the speed has not changed at all. Two questions follow: how an acceleration splits into the part that changes the speed and the part that turns the velocity, and how large the second is.

The answer needs a frame that moves with the body. Along a path on which the body moves, the direction of motion is the *unit tangent* T, the velocity scaled by the reciprocal of its length,

T = (1/v) v,  v = |v|,  {#eq:tangent}

so that v = v T. Differentiating the product, a = (dv/dt) T + v (dT/dt). T has length one at every moment, so T · T = 1, and differentiating, 2 T · (dT/dt) = 0: dT/dt is at right angles to T. Its size measures how fast the direction turns. Let s be the distance along the path, with ds/dt = v, and φ the angle of T; |dT/dφ| = 1, and the turn per metre, κ = dφ/ds, is the *curvature*. Its reciprocal ρ = 1/κ is the *radius of curvature*, the radius of the circle that fits the path best at that point, the *osculating circle*. With N the unit vector along dT/dt, toward the centre of that circle,

dT/dt = (dT/ds)(ds/dt) = (v/ρ) N,  {#eq:frenet}

and the acceleration splits as

a = (dv/dt) T + (v²/ρ) N.  {#eq:intrinsic}

The first part, the tangential acceleration, changes the speed; the second, the normal acceleration, turns the velocity and changes no speed. This is a change of representation of a kind {{ref:sec:path}} warned of: from the components of a along fixed axes to its components along T and N, a pair of axes that turns as the body goes. In the fixed frame the derivative of a vector was the vector of its components' derivatives; along T and N it is not, since the axes themselves change, and the term v dT/dt is the derivative of the turning axis.

On a circle of radius R at a steady angular rate ω, the speed v = Rω is constant, dv/dt = 0, and ρ = R, so

a = (v²/R) N = ω² R N,  {#eq:centripetal}

18 m/s² toward the centre for the whirled stone. The projectile splits the same way. Under a = (0, −g), with θ the velocity's angle above the level, a · T = −g sin θ and the remaining part is g cos θ, so the speed falls at g sin θ while the path bends with ρ = v²/(g cos θ). At the launch at 20 m/s and 45°, the tangential part is {{eval:ch01.written(ch03.projectile_split("0").tangential, "g")}} and the normal part {{eval:ch01.written(ch03.projectile_split("0").normal, "g")}}, g sin 45° and g cos 45°; at the apex the tangential part vanishes, the normal part is the whole of g, and the radius of curvature is $v_x$²/g = {{eval:ch01.written(ch03.projectile_split(ch03.apex_time()).radius, "g")}} ({{ref:fig:tangent-normal}}).

::: figure tangent-normal
{{svg:ch03.tangent_normal}}
Along a projectile's path the unit tangent points along the motion and the unit normal toward the centre of the path's bending, and the acceleration splits along the two. The thin curve is the path of the 20 m/s throw at 45°; at three moments, 0.3 s, the apex at 1.443 s and 2.5 s, the arrows of the first kind in the key are T and those of the second kind N, each drawn 3 m long. At the apex T is level and N points straight down; the dashed circle is the osculating circle there, of radius {{eval:number(ch03.projectile_split(ch03.apex_time()).radius.value, 4)}} m, which follows the path closely near the apex and leaves it away from it.
:::

::: sim
`intrinsic` in `engine/tier1_vectors/curvilinear.py` takes T, dv/dt = a · T, v²/ρ = |v × a|/v, N and ρ from v and a alone, each with its range; where the speed's range holds zero it refuses T (A1.21), and where the normal part's range holds zero it reports the curvature and refuses N and ρ (A1.22). [Uniform circular motion](preset:UNIFORM_CIRCLE) is the whirled stone; [The projectile decomposed](preset:PROJECTILE_DECOMPOSED) is the throw; [A wheel spun up](preset:WHEEL_SPUN_UP), [A car speeding up through a bend](preset:CAR_THROUGH_A_BEND), [A point on a rolling wheel](preset:CYCLOID_CUSP) and [An S-bend](preset:S_BEND) show a growing normal part, a cusp where T has no value, and a curvature that changes sign.
:::

The rule for the circle was found before the vector that states it, and from the other side. Christiaan Huygens{{index:Huygens, Christiaan}} studied a body on a turning wheel in 1659, in a treatise he never published, *De vi centrifuga*, printed after his death in 1703. He looked at the body from the turning wheel, where it tends to draw away from the centre, and measured that tendency by the distance it would recede in a short time, which grows as the square of the time, like a fall. His Proposition II: on equal circles, "the centrifugal force of the faster is to that of the slower in the doubled ratio of the speeds"; Proposition III: at equal speeds, "their centrifugal forces are in the inverse ratio of the diameters"; and Proposition V: a body going round "with the speed it acquires in falling from a height equal to the fourth part of the diameter" has "a tendency to recede from the centre equal to its gravity" (our translation of the French and Latin of the *Œuvres*).[@huygens1703centrifuga, 268–274]

| In Huygens's propositions | In modern form | What changes |
|---|---|---|
| the centrifugal force, the tendency to recede from the centre | the size v²/R of the normal acceleration | reinterpreted: seen from the ground it is an acceleration toward the centre |
| as the squares of the speeds, on equal circles | v²/R ∝ v² at fixed R | carried over unchanged |
| inversely as the diameters, at equal speeds | v²/R ∝ 1/R at fixed v | carried over unchanged |
| the speed of a fall through a quarter of the diameter | v² = 2g (R/2) = gR, by equation {{num:eq:2/speed-place}} | carried over; a fall gives the speed |
| equal to its gravity | v²/R = g | carried over unchanged |
| measured from the turning wheel | measured from the ground, along N | added: the direction, and the frame in which no force is needed to explain it |

Huygens's frame, the turning wheel, is one in which a tendency to fly outward appears; from the ground the body is accelerated inward and nothing pushes it out. Which description is the right one is a question about frames, and the next section and {{ref:ch:4}} take it up. For his pendulum clock Huygens{{index:Huygens, Christiaan}} went further, in the *Horologium oscillatorium* of 1673, and found the curve traced by the centres of curvature of a curve, its *evolute*: the evolute of a cycloid is an equal cycloid.[@huygens1673horologium] The radius of curvature of a curve y(x), in modern form ρ = (1 + y′²)^{3/2}/|y″|, is equation {{num:eq:frenet}}'s ρ written for a path whose time has been eliminated: with y′ = $v_y$/$v_x$ and y″ = ($v_x a_y − v_y a_x$)/$v_x$³ it becomes v³/|$v_x a_y − v_y a_x$|. At the projectile's apex y′ = 0 and y″ = −g/$v_x$², so ρ = $v_x$²/g once more.

::: sim
[Huygens's De vi centrifuga](preset:HUYGENS_CENTRIFUGA) puts a ball on a 1 m circle at the speed of a fall through 0.5 m, beside a stone let fall 0.5 m, and reads the ball's normal part, equal to the stone's pull throughout. Huygens's own figure for the fall in one second, 15 Rhineland feet and 7½ inches, is the record in `simulation/datasets/huygens_centrifuga.py`.
:::

## Folio 116v: Galileo's test of the semi-parabola {#sec:folio116}

The parabola was a prediction, and Galileo{{index:Galilei, Galileo!folio 116v}} tested it. Folio 116v of the same manuscript as {{ref:ch:2}}'s folio 107v records the experiment. A ball rolled down an inclined plane from a chosen height above a table, was turned to the horizontal by a short level shelf at the foot of the plane, left the table's edge moving horizontally, and fell to the floor. Galileo recorded the height of release above the table and the distance from the table's foot at which the ball landed.[@dickey1995galileo, §2.1; @drake1975parabolic; @hill1988dissecting] The distances, as Drake{{index:Drake, Stillman}} read them and as Dickey{{index:Dickey, David A.}} and Arnold{{index:Arnold, J. Tim}} reprint them, are 800, 1172, 1328, 1340 and 1500 punti for heights of 300, 600, 800, 828 and 1000 punti.[@dickey1995galileo, Table 1b]

The theory of the experiment combines {{ref:ch:2}} with the independence of the axes. Equation {{num:eq:2/speed-place}} gives the speed at the foot of the plane: v² is in proportion to the height fallen, so v ∝ √h, and a ball that rolls keeps the proportion, since rolling takes a fixed fraction of the speed. The fall from the table's edge to the floor takes the same time for every throw, since it starts with no vertical velocity from the same height. The distance along the floor is the horizontal speed times that time:

d = k √h.  {#eq:root-law}

Galileo's{{index:Galilei, Galileo!folio 116v}} own arithmetic in the margin of the folio works this prediction from the first throw. He computes 800 √(600/300) as √(1600 × 800) = 1131, and in the same way 1306 for 800 punti, 1329 for 828 and 1460 for 1000.[@galileo-ms72, fol. 116v, C01, C06–C08] The measured distances exceed his predictions by 41, 22, 11 and 40 punti, between 0.8 % and 3.6 %.

The test of the table follows {{ref:ch:2}}'s. No uncertainty is stated, so σ is read from the scatter about equation {{num:eq:root-law}}: fitted in logarithms, k = {{eval:number(ch03.fit_116v(), 4)}} punti per square-root punto, and the readings scatter about it by {{eval:number(ch03.scatter_116v(), 2)}} %. By that measure the rival guess that the distance grows in proportion to the height, as it would if the speed at the foot grew in proportion to the height fallen, disagrees at four of the five readings, by {{eval:number(ch03.proportion_separations()[0], 2)}}σ to {{eval:number(ch03.proportion_separations()[1], 2)}}σ, and is in tension at the fifth. Fitting the power, d = c h^b, gives b = {{eval:number(ch03.exponent_116v()[0], 3)}} ± {{eval:number(ch03.exponent_116v()[1], 2)}}, {{eval:number((ch03.exponent_116v()[0] - 0.5) / ch03.exponent_116v()[1], 2)}}σ from ½ ({{ref:fig:folio116}}).

::: figure folio116
{{svg:ch03.folio_116v}}
The distances of Galileo's horizontal projections on folio 116v grow as the square root of the height from which the ball was released. The dots are the measured distances; the rings are Galileo's own predictions from the first throw, 800 √(h/300) punti, with the excess of each measurement marked; the solid curve is {{eval:number(ch03.fit_116v(), 4)}} √h punti fitted to all five, about which the readings scatter by {{eval:number(ch03.scatter_116v(), 2)}} %; the dashed line is a distance in proportion to the height, fitted the same way.
:::

The measured distances lie above Galileo's{{index:Galilei, Galileo!folio 116v}} predictions at every height, so the first throw, the anchor of his arithmetic, fell short of the line through the others; the fitted curve passes 14 punti above it. The folio does not say why, and Drake{{index:Drake, Stillman}} and Hill{{index:Hill, David K.}} reconstruct its apparatus differently: the height of the table, and what the shelf did to the ball, are read in two ways from the same wording and numbers.[@drake1975parabolic; @hill1988dissecting] What the numbers establish under either reconstruction is the law of equation {{num:eq:root-law}}, at the precision of their own scatter.

## Galileo's ship {#sec:ship}

The independence of the axes rested on a claim this section makes good: that a steadily moving cart, or ship, is as good a place for an experiment as the ground. Galileo{{index:Galilei, Galileo}} stated it in the Second Day of the *Dialogue*{{index:Galilei, Galileo!ship}}: "Shut yourself up with some friend in the main cabin below decks on some large ship, and have with you there some flies, butterflies, and other small flying animals." With a bowl of fish and a bottle dripping into a narrow-mouthed vessel beneath it, the passenger is to watch everything while the ship stands still, and then "have the ship proceed with any speed you like, so long as the motion is uniform and not fluctuating this way and that. You will discover not the least change in all the effects named, nor could you tell from any of them whether the ship was moving or standing still." The reason, Salviati says, is "that the ship's motion is common to all the things contained in it, and to the air also."[@galileo2001dialogue, 216–218] This is the *principle of relativity*, in its first statement.

The principle follows from a description of one motion from two frames, the change of representation {{ref:fig:origin}} drew for a fixed pair of origins, now with one origin moving. Let a ship move at a constant velocity u. A place x measured from a mark on the shore is

x′ = x − u t,  t′ = t,  {#eq:galilean}

measured from a mark on the deck, the two frames keeping one clock. Differentiating once and twice,

v′ = v − u,  a′ = a.  {#eq:velocity-addition}

Velocities add as vectors, and accelerations are the same in both frames, as are the separations of bodies, x₁ − x₂ = x₁′ − x₂′, which are displacements and need no origin. A law of motion that speaks of accelerations and of the relative places of bodies reads the same on deck and ashore, and no experiment can tell the two apart. Equation {{num:eq:galilean}} is the *Galilean transformation*; the single clock in it is the assumption of absolute time, every event having one moment for every observer, which {{ref:part:IX}} replaces.

The stone from the mast shares the ship's velocity at the moment it is let go. Over the shore it moves at u along and falls as any body falls, so it lands at the foot of the mast, which has moved on by the same distance ({{ref:fig:mast}}). Simplicio's stone, which loses the ship's velocity on release, would land behind the mast by u times the time of the fall: from a 20 m mast at 5 m/s, 5 × 2.0203 = 10.1 m. A sailor could then measure the ship's speed with a stone and a tape, and one frame, the one in which stones fall at the foot of the mast, would be singled out from all others.

::: figure mast
{{svg:ch03.mast}}
A stone let go from the top of a 20 m mast on a ship sailing at 5 m/s falls at the foot of the mast. Left: from the shore the stone follows a semi-parabola and lands at the foot of the mast, which has moved 10.1 m in the 2.0203 s of the fall; the ring marks where it would land had it lost the ship's velocity. Right: from the deck the same stone falls straight down beside the mast, and the ring lies 10.1 m astern.
:::

::: sim
The time of the fall here is under the presets' round 9.8 m/s². Galileo's cabin is run by [Catch on a train and on the platform](preset:CATCH_ON_A_TRAIN), one lob at (4, 4.91) m/s on a train doing 30 m/s and on a platform: over the ground the train's ball moves at (34, 4.91) m/s and flies 34 m, the platform's 4 m; seen from its thrower each is at (2, 1.229955 ± 0.0025) m at 0.5 s and at (4, 0.00491 ± 0.0049) m at 1 s, and both catches are validated in one window, 0.999 to 1.001 s. [Fired backwards from a train](preset:FIRED_BACKWARDS_FROM_A_TRAIN) adds a shot of (−25, 9.82) m/s to a train's (25, 0) m/s, and the ball's x is exactly 0 m at every step while the cannon moves on. [Thrown up from a moving cart](preset:BALL_FROM_A_MOVING_CART) throws a ball straight up at 9.8 m/s from a cart doing 2 m/s; it lands back in the cart at 2 s, 4 m along.
:::

{{ref:fig:mast-applet}} lets the reader set the ship's speed.

::: figure mast-applet
{{applet:tier1.mast}}
The stone let fall from a moving ship's mast, seen from the shore and from the deck; change the ship's speed and the stone still lands at the foot of the mast.
:::

Velocities add without limit only far below the speed of light. {{ref:part:IX}} replaces the sum u + v by (u + v)/(1 + uv/c²); for a 4 m/s throw on a train at 30 m/s the correction uv/c² is 1.3 × 10⁻¹⁵, below the last digit binary64 keeps for these speeds.

## The edge of relativity: an accelerating train {#sec:accelerating}

Galileo's{{index:Galilei, Galileo}} condition, "so long as the motion is uniform", marks the principle's edge. Toss a ball straight up beside two trains moving at 10 m/s, one steady and one speeding up at 2 m/s². The ball comes back to hand height at 1 s, 10 m along: in the steady passenger's hand, and 1 m behind the speeding one. Seen from the speeding train the ball moved with an acceleration of (−2, −9.8) m/s², as if pushed backwards by something that is not there. By equation {{num:eq:velocity-addition}} differentiated once more, a frame with an acceleration A sees every body with a′ = a − A; the steady frames are the ones in which accelerations agree, and an experiment inside a frame can tell whether the frame accelerates. Huygens's centrifugal tendency of {{ref:sec:curve}} is the same appearance in a frame that turns.

::: sim
[One ball, two trains](preset:ONE_BALL_TWO_TRAINS) is the toss; the speeding train's sandbox reads the ball at (−1.001 ± 0.001, 0 ± 0.0049) m at 1 s.
:::

Kinematics cannot say which frames are the steady ones: every acceleration here is given, and nothing causes it. {{ref:ch:4}} answers with Newton's first law, which defines the *inertial frames* as those in which a body left alone moves in a straight line at a steady speed.

## Which way round: the handedness of axes {#sec:handedness}

Three axes in space can be set out in two ways that no turning carries into each other. Curl the fingers of the right hand from the x axis toward the y axis: if the thumb then points along z, the axes are *right-handed*; if along −z, *left-handed*. {{ref:fig:handed}} draws a right-handed set and its image in a mirror. The mirror reverses the axis across it and keeps the other two, and the image is left-handed; a rotation, which moves all three axes together, keeps whichever handedness they had. The choice is a convention, and physics adopts the right-handed one, since several laws to come name a direction by it: the axis of a turning wheel, the direction of an angular momentum and of a torque, and the magnetic field. A wheel turning counterclockwise as seen from above has, by the right hand, its axis pointing up.

::: figure handed
{{svg:ch03.handed_axes}}
Right-handed axes and their image in a mirror. Left: x, y and z set out so that the fingers of the right hand curled from x to y leave the thumb along z. Right: the image in a mirror standing upright between the two sets; it reverses x and keeps y and z, and no rotation brings it back onto the left-hand set. The arrows of each axis carry the axis's name.
:::

::: sim
A scene's axes are right-handed (A1.27), and `scene.bend` can set a left-handed world. [The right-hand rule on a wheel](preset:RIGHT_HAND_WHEEL), [A helix and its mirror image](preset:MIRROR_HELIX), [The same wheel in a left-handed world](preset:LEFT_HANDED_WORLD) and [The cross product in a plane](preset:FLAT_CROSS_PRODUCT) show the convention at work; {{ref:ch:10}} gives the cross product that carries it.
:::

## The metric of space, and taxicab space {#sec:metric}

Every length so far was measured by equation {{num:eq:euclid}}. The choice is a property of space, and space could be measured otherwise. The *taxicab* or Manhattan metric measures a displacement by the walk along a grid, |d₁| + |d₂|; a third measures it by its largest component, max(|d₁|, |d₂|). The walk of equation {{num:eq:sum}} is 5 m by Pythagoras, 7 m by taxicab and 4 m by its largest component.

What changes is visible in the set of places 1 m from the origin ({{ref:fig:metrics}}): a circle under Pythagoras, a square standing on a corner under the taxicab metric, a square under the third. Turn a displacement of 5 m and its Euclidean length stays 5 m in every direction; its taxicab length runs from 5 m along an axis to 7.07 m at 45°, and its largest component from 5 m to 3.54 m.

::: figure metrics
{{svg:ch03.metrics}}
Only the Euclidean length of a displacement stays the same when the displacement is turned. Left: the places 1 m from the origin under the Euclidean metric (the circle), the taxicab metric (the diamond) and the largest-component metric (the square). Right: the length of a displacement of 5 m, by Pythagoras, turned through 0° to 90°, under each metric: 5 m throughout, 5 to 7.07 m, and 5 to 3.54 m, computed for the turned vector at every 2°.
:::

The Euclidean length keeps its value under a turn for a reason a line of algebra shows. Turning a displacement (d₁, d₂) through an angle α gives (d₁ cos α − d₂ sin α, d₁ sin α + d₂ cos α), and the sum of the squares of the new components is

(d₁ cos α − d₂ sin α)² + (d₁ sin α + d₂ cos α)² = (d₁² + d₂²)(cos² α + sin² α) = d₁² + d₂²,  {#eq:rotation-invariant}

the cross terms −2d₁d₂ cos α sin α and +2d₁d₂ sin α cos α cancelling. The taxicab length of (5, 0) m turned through 45° is |5 cos 45°| + |5 sin 45°| = 7.07 m, and no such cancellation saves it. Of the three, only Pythagoras's length is the same in every direction. A space measured by the taxicab metric has preferred directions, its axes, and any law stated with lengths, a force that weakens with distance or a speed limit, reads differently in different directions.[@krause1986taxicab]

The kinematics of this stretch survives any of the three. Equation {{num:eq:vector-position}} is a statement about each axis separately, and the projectile's time of flight and range along the x axis use no length at all. What the metric changes is every statement about a size: the speed |v| of a launch at (14.14, 14.14) m/s is 20 m/s by Pythagoras and 28.28 m/s by taxicab, and the claim that the range is greatest at 45° for a given speed holds only when speed is measured as Pythagoras measures it. The difference matters once forces depend on distance. A moon run round a planet in taxicab space, with its force taken from a potential, keeps its energy and lets its angular momentum swing; with its force taken as a law along the line, it keeps its angular momentum and loses its energy. Space the same in every direction is what lets both be kept at once, and {{ref:ch:7}} and {{ref:part:VI}} take up that link between a symmetry of space and a conserved quantity.

::: sim
`Scene.set_metric` takes "euclidean", "manhattan" or "chebyshev" (A1.3); `Metric.length` in `engine/tier1_vectors/metric.py` draws the right panel of {{ref:fig:metrics}}. [A taxicab orbit, its force a potential's gradient](preset:TAXICAB_ORBIT_BY_POTENTIAL) keeps the energy, and over its saved 73 s run the moon's angular momentum swings between 21.5 and 36.7 kg m²/s; [A taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE) keeps the angular momentum and loses the energy.
:::

Every acceleration so far has been given. A ball falls at g by assumption, a stone goes round its circle because a string is assumed, and the train speeds up because it is told to. The same push moves a shopping cart far more than a car, and kinematics has no word for a push or for heaviness; it cannot even say which frames are the steady ones in which a body left alone keeps its velocity. {{ref:part:II}} asks why bodies accelerate as they do, and opens with those frames.

## Further reading

- Galileo Galilei, *Dialogue Concerning the Two Chief World Systems*, translated by Stillman Drake (Modern Library, 2001), Second Day, pp. 167–169 and 216–218: the stone from the mast and the cabin below decks.
- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914), Fourth Day, pp. 244–276: the semi-parabola and the ranges at complementary angles.
- Stillman Drake and James MacLachlan, "Galileo's Discovery of the Parabolic Trajectory", *Scientific American* 232, no. 3 (1975), and David K. Hill, "Dissecting Trajectories", *Isis* 79 (1988): two readings of folio 116v.
- David A. Dickey and J. Tim Arnold, "Teaching Statistics with Data of Historic Significance", *Journal of Statistics Education* 3, no. 1 (1995): folio 116v's data and its companion table, with a discussion of fitting them.
- Christiaan Huygens, *De vi centrifuga*, in the *Œuvres complètes*, vol. 16 (1929), pp. 268–274 for Propositions II to V: the centrifugal force, in Latin with a French translation.
- Eugene F. Krause, *Taxicab Geometry* (Dover, 1986): the geometry of the taxicab metric.
