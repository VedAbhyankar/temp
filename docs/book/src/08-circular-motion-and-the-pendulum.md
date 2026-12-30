# Circular motion and the pendulum

In 1664 four English ships sailed home from the Gulf of Guinea carrying two pendulum clocks of Huygens's design, which a Scottish friend of his had taken to sea. Huygens told what happened in the first part of his *Horologium oscillatorium* of 1673.[@huygens1673horologium, Part I] At the island of São Tomé, on the equator, the clocks were set by the Sun. The ships then sailed west for about seven hundred miles to find a wind, and turned north-east toward Africa. Two or three hundred miles on, water began to run short. The masters of the other three ships, reckoning by the log and the compass, put the fleet so far west that they urged sailing on to Barbados for water, and their reckonings differed from the clocks' by eighty, by a hundred and by more miles. The commander, who trusted the clocks, said that they were about thirty miles from the island of Fuego in the Cape Verde group, held his course, and sighted Fuego the next day about noon.

The clocks worked by a rule older than the clocks. The Earth turns through 360 degrees of longitude in 24 hours, 15 degrees in an hour, 1 degree in 4 minutes. A clock that keeps the time of the port of departure, compared with the local noon read from the Sun, gives the difference of longitude: noon at sea coming 1 hour 22 minutes before noon at home puts the ship 20 degrees 30 minutes east. Huygens's clocks made that measurement on the voyage of the Duke of Beaufort's fleet from Toulon to Candia in Crete in 1669, and found the 1 hour 22 minutes.[@huygens1673horologium, Part I] The modern difference of longitude between the two harbours is about 19 degrees 13 minutes. The clocks were 1 degree 17 minutes too far east, 5.1 minutes of time after some weeks at sea, about 117 kilometres at the latitude of Crete.

A clock at sea is no better than its period, and its period must stay the same while the ship rolls. The roll pushes the pendulum through wider or narrower swings; if the time of a swing depends on how wide it is, every change in the roll changes the clock's rate, and a rate wrong by a minute a day puts the ship a quarter of a degree out each day. Galileo had said that a pendulum's swings take the same time whether wide or narrow. Huygens found that for a bob on a circle they do not, found the curve on which they do, and found a way to make a bob move on it. On the way he measured the pull of the Earth by the length of a pendulum, and his rule for the tendency of a body moving in a circle went into the explanation of why a pendulum beats more slowly near the equator.

## Centrifugal force {#sec:centrifugal}

A stone whirled in a sling pulls on the sling, and pulls harder the faster it goes. Descartes had made the pull a tendency of the stone to recede from the centre along the line of the sling.[@descartes1644, II.39] In 1659 Huygens measured the tendency against a weight. His tract *De vi centrifuga* stayed in his papers and was printed in 1703, after his death; he published its theorems without proofs at the end of the *Horologium*.[@huygens1703centrifuga, opening]

His argument starts from a man on a great wheel, turning with it, who holds a lead ball on a thread. The man feels the thread pulled outward. To see why, Huygens asks what the ball does if the thread is cut at the moment it passes a point B. It goes on along the tangent at B with its speed, the motion that Descartes's first two laws give it. The man goes on round the circle. Mark off on the circle equal small arcs BE, EF, FG, ... which the man covers in equal times, and on the tangent the equal lengths BC, CD, ... which the ball covers in the same times. After the first interval the ball is at C and the man at E; after the second, the ball at D and the man at F. The man, looking along the radius, sees the ball recede from him by the lengths EC, FD, ... And these, Huygens found, grow as the numbers 1, 4, 9, 16, ..., the squares of the times, very nearly, while the arcs are small.

::: figure wheel
{{svg:ch08.wheel}}
Huygens's wheel, with centre A. The ball leaves B along the tangent and covers the equal lengths BC, CD, DK, KL in equal times; the radii through C, D, K, L meet the wheel at E, F, G, H, and the recessions EC, FD, GK, HL are drawn in pink. On the right, the recessions divided by the first: for the arcs of 12 degrees drawn on the left they run 1, 3.9, 8.3, 14.0, and for arcs of 2 degrees 1, 4.0, 9.0, 15.9, within one per cent of 1, 4, 9, 16.
:::

The squares of the times are the mark of a fall. Galileo had shown that a body falling from rest covers spaces that grow as the squares of the times, so that in successive equal times it covers spaces in the ratio of the odd numbers 1, 3, 5, 7. The recessions on the wheel go the same way: the ball moves away from the man as a stone moves away from a hand that lets it go. Huygens concluded that the thread is drawn as it is by a weight, and that a body held on a circle endeavours to recede from the centre with a tendency of the same kind as weight, which can be compared with weight by comparing the spaces described in the first small time.[@huygens1703centrifuga, opening]

::: forms De vi centrifuga, the recession on the tangent
The tangent BC from B, and the circle through B and E with centre A. Then, by the thirty-sixth proposition of Euclid's third book, the square on the tangent BC equals the rectangle of the whole secant through C and the centre with its part EC outside the circle. As the arc BE is taken smaller, the part outside becomes negligible beside the diameter, and the recession EC is to the tangent BC as BC is to the diameter.[@huygens1703centrifuga, Prop. I]
::: modern
With the radius r and the tangent BC = s,

s² = EC × (EC + 2r),

so EC = s²/(2r + EC), which comes as close as one likes to

EC = s²/(2r)  {#eq:recession}

for small arcs. The ball covers s = v t on the tangent in the time t, so the recession grows as v² t²/(2r).
:::

A fall from rest with the steady quickening g covers g t²/2 in the time t. Equation {{num:eq:recession}} is a fall of that form with g replaced by v²/r: the tendency to recede is as if the body were drawn outward by a weight whose quickening is

a = v²/r.  {#eq:centrifugal}

Huygens wrote no such formula. He stated the rule in three proportions, for bodies of the same weight:[@huygens1703centrifuga, Props. I–III]

1. On unequal circles, gone round in equal times, the tendencies are as the diameters.
2. On the same circle, they are as the squares of the speeds.
3. At the same speed on unequal circles, they are inversely as the diameters.

Each is equation {{num:eq:centrifugal}} with one quantity held fixed. In the first, a circle of twice the radius gone round in the same time is covered at twice the speed, and v²/r doubles. The second and the third need no working.

The theorem that fixes the size of the tendency against weight is Huygens's fifth:

::: forms De vi centrifuga, Proposition V
If a body moves round a circle with the speed it would acquire by falling from a height equal to a quarter of the circle's diameter, its tendency to recede from the centre equals its weight: it draws the thread as hard as it would if it hung from it.[@huygens1703centrifuga, Prop. V]
::: modern
A fall from the height h gives the speed v with v² = 2 g h, the duplicate ratio of Galileo with the constant fixed by one fall. A quarter of the diameter is half the radius, so v² = 2 g (r/2) = g r, and by equation {{num:eq:centrifugal}} the quickening of the recession is v²/r = g.
:::

Huygens's proof compares two spaces described in the same small time: the recession of the whirling body from its circle and the fall of a body let go from rest. With the speed of the fifth proposition, the square on the tangent described in a small time equals the rectangle of the radius and twice the space fallen from rest in that time; the recession on that tangent, by equation {{num:eq:recession}}, is then the space fallen. Equal spaces in equal small times from rest, by Galileo's law, mean equal quickening, and the thread is drawn by the whirling body as by the hanging one.

::: sim
`worlds/book/HUYGENS_THEOREM_V.scene` hangs a ball of 1 kg from a hook on a spring of stiffness 10⁴ N/m and rest length 0.5 m, and ties a second ball of 1 kg by an equal spring to a pin on a smooth horizontal table 1.5 m above the ground. The whirling ball's height is held by the table; its two coordinates on the table are free. The world's laws are the Earth's pull from its centre, GM/r² with the engine's GM and radius, and the potential energies of the two springs. The hanging ball is started at the stretch where the spring holds its weight, g/k = 0.98202187 mm with the pull 9.8202187 m/s² at 1.5 m. The whirling ball is started at the same stretch from the pin with the speed of Huygens's fifth proposition, the speed of a fall through half the radius, √(g r) = 2.2180516 m/s. The compiler forms the Lagrangian and steps it by the fourth-order Runge–Kutta rule at 0.2 ms for 1.5 s, a little over one turn. Through the run the hanging spring's stretch stays at 0.98202187 mm and the whirling spring's between 0.9820211 and 0.9820237 mm: the whirl stretches its spring as the weight stretches the other, to one part in a million, and the energy, 31.9 J, is kept to 4 × 10⁻¹⁴ J. The stretches are read from the run by `tools/book_figures/part1_motion_runs.py`.
:::

The fifth proposition gives a way to measure the tendency in units that any balance can check. A ball on a thread 1 m long, whirled in a horizontal circle at 2.2 m/s, pulls on the thread as hard as its own weight. At 3.1 m/s, √2 times faster, it pulls twice as hard.

## The cycloid is isochronous {#sec:cycloid}

Galileo held that the swings of a pendulum are equal in time whatever their width, and gave his reasons in the first day of the *Two New Sciences*: a ball of lead and a ball of cork, hung on equal threads and let go from unequal arcs, kept step through many swings.[@galileo1914twonew, first day] For narrow swings the claim is close to true. Huygens found that the swings of 5 or 6 degrees are equal in time as far as the senses can tell; wider ones take longer.[@huygens1673horologium, Part IV] For a ship's clock the difference matters. On a circle, a swing of 10 degrees takes 0.14 per cent longer than a swing of 5 degrees, and a clock whose swing grows from 5 to 10 degrees in a rough sea loses about two minutes a day.

::: figure circle-cycloid
{{svg:ch08.circle_cycloid}}
The time from release to the lowest point, for bobs let go from rest at four widths of swing: on a circle of radius 0.99369 m (pink) and on a cycloid whose arc from its lowest point to its cusp is 0.99369 m (blue). The dots are the runs; the curves are the closed forms, the complete elliptic integral for the circle and (π/2)√(l/g) for the cycloid. On the circle the time grows with the swing, by 16 per cent at 85 degrees; on the cycloid it does not change.
:::

The curve whose swings are all equal is the cycloid, the path of a nail on the rim of a wheel rolling along a straight road. Huygens found it in December 1659, by a way he later turned into the propositions of the second part of the *Horologium*. Turn the cycloid over, its vertex at the bottom, and let a body slide on it from rest with no friction. The second part's twenty-fifth proposition says:

::: forms Horologium oscillatorium, Part II, Proposition XXV
On a cycloid whose axis is set upright with its vertex at the bottom, the times of descent of a body let go from rest at any point of the curve to the lowest point are equal to one another; and each is to the time of a fall along the whole axis of the cycloid as the half circumference of a circle is to its diameter.[@huygens1673horologium, Part II, Prop. XXV]
::: modern
For a cycloid generated by a circle of radius a, the time of descent from any point to the vertex is $(π/2)√(4a/g)$, and the time of a fall from rest through the axis, of height $2a$, is $√(4a/g)$.
:::

Three properties of the cycloid enter the proof. Let the circle that generates the cycloid have radius $a$, and draw it on the axis AD of the overturned cycloid, A the vertex at the bottom and D the top of the axis, so that $AD = 2a$. Through a point B of the cycloid draw the horizontal line, meeting the circle at E and the axis at F.

1. The tangent to the cycloid at B is parallel to the chord AE of the circle. Huygens proves it in the second part as the construction of the tangent.[@huygens1673horologium, Part II] The wheel turns, for a moment, about the point where it touches the road, so the nail moves at right angles to the line joining it to that point, and therefore along the line joining it to the other end of that diameter of the wheel. Slid along the horizontal onto the circle drawn on the axis, the wheel carries the nail to E and that end of the diameter to A.
2. The arc of the cycloid from the vertex A to B is twice the chord AE. Christopher Wren found the length of the cycloid in 1658; Huygens draws it from the unwinding of a thread in his third part.[@huygens1673horologium, Part III, Prop. VII]
3. The chord AE satisfies AE² = AD × AF, the property of a right angle in a semicircle: the angle AED stands on the diameter, and the triangles AFE and AED are similar.

::: figure cycloid-tangent
{{svg:ch08.cycloid_tangent}}
The overturned cycloid with its generating circle drawn on the axis AD. The horizontal through B meets the circle at E and the axis at F. The tangent at B is parallel to the chord AE; the arc AB of the cycloid is twice the chord AE; and AE² = AD × AF.
:::

Let the body start from rest at the point B₀, at the height y₀ above the vertex and the distance s₀ along the arc, and consider it when it has come to the height y and the arc distance s.

::: proof Proposition XXV in modern form
1. By property 2, s = 2 AE; by property 3, AE² = AD × AF = 2a y. Hence s² = 4 × 2a y, or

   s² = 8 a y.  {#eq:cycloid-arc}

2. A body that has descended through the height y₀ − y, whatever the path, moves with the speed it would have from a fall through that height: Galileo's assumption, which Huygens proves in the second part for falls along inclined planes and carries to curves. So v² = 2 g (y₀ − y).
3. Put y₀ = s₀²/8a and y = s²/8a from step 1:

   v² = (g/4a) (s₀² − s²).  {#eq:cycloid-speed}

4. Let a point P go round a circle of radius s₀ with steady speed s₀ ω, and let its shadow fall on a diameter. When the shadow is at distance s from the centre, the point's velocity makes with the diameter the angle whose sine is s/s₀, and the shadow moves with speed s₀ ω × √(s₀² − s²)/s₀ = ω √(s₀² − s²).
5. With ω² = g/4a, step 4 gives the speed of step 3 at every s. The body on the cycloid and the shadow start together at rest at s₀ and have the same speed at every distance, so they reach every distance at the same moment.
6. The shadow comes from s₀ to the centre while P turns through a quarter of the circle, in the time $(π/2)/ω = (π/2)√(4a/g)$. The time does not contain $s₀$.
7. A fall from rest through the axis $2a$ takes the time $t$ with $2a = g t²/2$, so $t = √(4a/g)$. The ratio of step 6 to it is π/2: half the circumference of a circle to its diameter.
:::

Step 4 is the heart of Huygens's own proof, which compares the descent on the cycloid, piece by piece, with a uniform motion along a circle drawn on the axis.[@huygens1673horologium, Part II] A body on a cycloid moves as the shadow of a body going steadily round a circle; and the time of a quarter turn does not depend on the size of the circle.

A bob that swings from one side to the other goes down from s₀ to the vertex and up again to −s₀, in twice the time of descent. With the length l = 4a, which the next section shows is the length of thread that makes the bob move on the cycloid, the time of a swing is

T = π √(l/g),  {#eq:swing}

and the swing is to the fall through half the length of the pendulum, $2a$, as the circumference of a circle is to its diameter. The same time holds on the circle for swings narrow enough that the circle and the cycloid near the bottom cannot be told apart.

::: proof Isochronism of the cycloid and elliptic period of the circular pendulum
1. *Exact harmonicity on the cycloid.* Parameterize the inverted cycloid of generating radius a with vertex at the bottom by rolling angle ψ ∈ [−π, π] measured from the lowest point:

   x(ψ) = a(ψ + sin ψ),   y(ψ) = a(1 − cos ψ).

   Differentiating gives dx = a(1 + cos ψ) dψ = 2 a cos²(ψ/2) dψ and dy = a sin ψ dψ = 2 a sin(ψ/2) cos(ψ/2) dψ. Hence the arc-length element is ds = √(dx² + dy²) = 2 a cos(ψ/2) dψ, integrating to s(ψ) = 4 a sin(ψ/2), while the slope angle α of the tangent obeys sin α = dy/ds = sin(ψ/2) = s/(4 a). Projecting uniform downward gravity g onto the curve gives the exact tangential equation of motion

   d²s/dt² = −g sin α = −(g/(4 a)) s.

   Because the restoring force is *strictly linear* in arc length s for every amplitude |ψ| < π, the motion is exact simple harmonic motion with angular frequency ω = √(g/(4 a)) = √(g/l) and exact amplitude-independent full period T = 2π √(l/g) (half-swing π √(l/g)).
2. *Large-amplitude circular pendulum via the complete elliptic integral.* On a circle of radius l, energy conservation gives ½ l² (dθ/dt)² = g l (cos θ − cos θ₀) = 2 g l (sin²(θ₀/2) − sin²(θ/2)). Introducing modulus k = sin(θ₀/2) and substituting sin(θ/2) = k sin φ (so cos(θ/2) dθ/2 = k cos φ dφ) transforms the quarter-period integral from θ = 0 to θ₀ into

   T(θ₀) = 4 √(l/g) ∫_0^{π/2} dφ / √(1 − k² sin² φ) = 4 √(l/g) K(k).

   Expanding (1 − k² sin² φ)^{−1/2} by the binomial series and integrating term by term via Wallis's integral ∫_0^{π/2} sin^{2n} φ dφ = (π/2) ((2n − 1)!!/(2n)!!) yields the exact convergent series

   T(θ₀) = 2π √(l/g) [1 + (½)² k² + (⅜)² k⁴ + ⋯] = T₀ [1 + (1/16) θ₀² + (11/3072) θ₀⁴ + O(θ₀⁶)].

   At θ₀ = 60° (k = 1/2), T(60°)/T₀ = 1 + 1/16 + 9/1024 + ⋯ = 1.0732—explaining the 7.3 % circular slowing against the strictly isochronous cycloid.
:::

::: example pendulum-clock-error-budget
*Amplitude drift and geodetic gravity shift on Huygens's seconds pendulum.*
1. *Anisochronism at sea:* A circular seconds pendulum regulated at amplitude θ₁ = 5° = 0.087 27 rad has period excess θ₁²/16 = 4.76 × 10⁻⁴. If rolling seas increase the swing to θ₂ = 10° = 0.174 53 rad, the fractional period excess quadruples to θ₂²/16 = 1.904 × 10⁻³, lengthening each beat by ΔT/T = 1.428 × 10⁻³. Over one day (86 400 s), the clock falls behind by 123.4 s, causing a longitude error of 123.4/240 = 0.51° (over 55 km at the equator)—precisely why Huygens invented cycloidal cheeks to remove the θ₀²/16 term.
2. *Richer's Cayenne anomaly decomposed:* Between Paris (φ_P = 48.84°, g_P = 9.8097 m/s²) and Cayenne (φ_C = 4.94°, g_C = 9.7807 m/s²), normal gravity decreases by Δg = 0.0290 m/s². On a rigid sphere of radius R = 6371 km spinning at ω = 7.292 × 10⁻⁵ rad/s, the vertical centrifugal reduction ω² R cos² φ accounts for Δg_spin = ω² R (cos² 4.94° − cos² 48.84°) = 0.0190 m/s² (65 % of the shift, or 0.85 Paris lines). The remaining 0.0100 m/s² (35 %, or 0.45 lines) arises from the Earth's 21.4 km equatorial bulge and quadrupole J₂ potential—a 5.5σ observational triumph that separated a flattened spinning Earth from a sphere.
:::

::: sim
`worlds/book/CYCLOID_AND_CIRCLE.scene` holds eight bobs. Four slide without friction on a cycloid generated by a circle of radius a = l/4, l = 0.99369 m, its vertex 1 m above the ground; each bob's place is written from its rolling angle φ as (a (φ + sin φ), 1 m + a (1 − cos φ)). Four hang on circles of radius l, their lowest points 1.006 m above the ground. The bobs are let go from rest at swings of 5, 30, 60 and 85 degrees, the cycloid's swings measured by the direction of its tangent. The one law is the Earth's pull, GM/r² from its centre; the compiler forms the Lagrangian in the eight angles and steps it by the fourth-order Runge–Kutta rule at 2 ms for 2.2 s. The times of the first passage through the lowest point are read from the run by `tools/book_figures/part1_motion_runs.py`, and drawn in {{ref:fig:circle-cycloid}}. The four bobs on the cycloid reach the bottom at 0.4996716 s, all four within 4 × 10⁻⁸ s of the closed form (π/2)√(l/g) = 0.49967166 s with g = 9.8202203 m/s² at 1 m. The four on the circle reach it at 0.4999096, 0.5083703, 0.5362386 and 0.5785672 s, each within 5 × 10⁻⁸ s of the closed form, the complete elliptic integral of the first kind times √(l/g), which grows from the narrow-swing time by 0.05, 1.7, 7.3 and 15.8 per cent. The energy of the eight bobs, 103.7 J, is kept to 2 × 10⁻⁸ J.
:::

## Evolutes and curvature {#sec:evolutes}

A bob on a thread moves on a circle. To make it move on a cycloid, Huygens hung the thread between two curved cheeks, so that as the bob swings out the thread wraps against one cheek and its free part shortens. The question is the shape of the cheeks. Huygens answered it with a new idea, set out in the third part of the *Horologium*.

::: forms Horologium oscillatorium, Part III, Definitions III–IV
Let a thread be wrapped on a curve bent one way, and let its end be drawn away while the thread is kept taut, so that it unwinds from the curve. The curve traced by the end is said to be described by the unwinding of the first, and the first curve, from which the thread unwinds, is called its evolute.[@huygens1673horologium, Part III, Defs. III–IV]
::: modern
The traced curve is now called the involute of the first, and the first the evolute of the traced curve. The free part of the thread is always tangent to the evolute where it leaves it, and its length grows by the length of arc unwound.
:::

The first proposition of the third part says that the thread, at every moment of the unwinding, meets the curve traced by its end at right angles.[@huygens1673horologium, Part III, Prop. I] The end of the thread turns, for a moment, about the point where the thread leaves the evolute, so it moves at right angles to the thread. The free thread is therefore the normal of the traced curve, and the evolute is the curve that all the normals of the traced curve touch.

The cheeks for the cycloid are given by the sixth proposition: the evolute of a half cycloid is a half cycloid equal to it, placed so that its vertex is at the cusp of the first.[@huygens1673horologium, Part III, Prop. VI] The proof needs the tangent of property 1 and the length of property 2, and a second circle.

::: proof Proposition VI in modern form
Take the cycloid upright, traced by a circle K of radius a rolling along a line, and let P be a point of it, N the point where K touches the line at that moment.

1. The normal to the cycloid at P passes through N, since the nail turns for a moment about N.
2. Draw the circle K′, equal to K, touching the line at N from the other side, and resting on a second line parallel to the first at the distance $2a$. Produce PN to Q with NQ = NP. Then Q lies on K′, the reflection of P in the point N.
3. Let N′ be the point where K′ rests on the second line. The arc of K from N to P equals the road rolled since the cusp, and the arc of K′ from N′ to Q is that arc less half the circle. So as K rolls along the first line and K′ along the second, Q traces a cycloid equal to the first, standing on the second line and shifted along it by half a base.
4. The tangent to Q's cycloid at Q passes through the point of K′ opposite N′, by the construction of the tangent in property 1. That point is N. So the line PQ, the normal to the first cycloid at P, touches the second cycloid at Q.
5. By property 2 applied to the second cycloid, the arc from Q to its vertex is twice the chord NQ, which is PQ. Let the thread be fixed at the cusp of the second cycloid, laid along it and leaving it at Q. Its length is the arc from the cusp to Q, which is the half arc $4a$ less the arc from Q to the vertex, plus PQ; that is $4a − PQ + PQ = 4a$, whatever the point P.
6. So a thread of length $4a$ hung from the cusp of the second cycloid, wrapping on it, carries its end along the first cycloid, by step 4 at right angles to the thread at every point.
:::

Turned over, with the thread hung between two half cycloids meeting at the point of suspension, the bob swings on a cycloid, and the length of the pendulum, from the point of suspension to the lowest point of the bob's path, is $4a$. That is the $l$ of equation {{num:eq:swing}}.

::: figure cheeks
{{svg:ch08.cheeks}}
The cheeks. The thread of length $4a$ hangs from the point S between two half cycloids (blue), each generated by a circle of radius $a$. As the bob swings out, the thread wraps on one cheek and leaves it at its tangent point; five positions of the thread are drawn, and the bob's path (pink) is the cycloid of the same size, its vertex $4a$ below S.
:::

The idea reaches past the cycloid. Every curve bent one way has an evolute, and Huygens gave a way to find it: the point where the normal at P meets the normal at a neighbouring point, in the limit as the neighbouring point comes to P, lies on the evolute.[@huygens1673horologium, Part III, Prop. XI] A circle drawn with that point as centre through P fits the curve at P more closely than any other circle; its radius is the radius of curvature at P. The evolute is the path of the centres of curvature. For the cycloid, steps 2 and 5 give the radius of curvature at P as PQ = 2 PN, twice the part of the normal between the curve and the line it rolls on. At the vertex PN = 2a and the radius of curvature is $4a$, the length of the pendulum: near its lowest point the cycloid and the circle of the simple pendulum have the same curvature, and that is why the narrow swings of the circle take the time of the cycloid.

The radius of curvature carries the rule of equation {{num:eq:centrifugal}} from the circle to any path. A body moving along a curve with speed v tends to recede from its centre of curvature as from the centre of a circle, with the quickening v²/ρ, ρ the radius of curvature, since over a small arc the curve and its circle of curvature cannot be told apart. At the bottom of a cycloidal swing the thread pulls with the weight and with this tendency added.

## The pendulum and g {#sec:g}

A pendulum that beats seconds, each swing one second, has by equation {{num:eq:swing}} the length l = g/π² with T = 1 s. The length measures g. Huygens gave the seconds pendulum in the fourth part of the *Horologium*: three Paris feet and eight and a half lines.[@huygens1673horologium, Part IV] He proposed to make a third of it a universal unit, the horary foot, so that the seconds pendulum is three horary feet; the Paris foot is to the horary foot as 864 to 881.

::: forms Horologium oscillatorium, Part IV, Proposition XXV
The fall from rest through 18 inches, half the seconds pendulum, takes 19 and 1/10 thirds of a second, with the circumference to the diameter as 355 to 113; a body falls in one second 14 feet 9½ inches, horary measure, which is 15 Paris feet 1 inch.[@huygens1673horologium, Part IV, Prop. XXV]
::: modern
A third is a sixtieth of a second. One swing of the seconds pendulum takes 1 s = 60 thirds, and by equation {{num:eq:swing}} it is to the fall through half its length as 355 to 113, so the fall takes 60 × 113/355 = 19.099 thirds. The space fallen in one second is g/2 = π² l/2 = π² × 3/2 = 14.804 horary feet, 14 feet 9.65 inches.
:::

Huygens's figure gives the fall from the pendulum, by a measure of length and a count of swings; Galileo's falls along a ramp, in Chapter 2, gave it by a measure of time. To reduce it, the Paris foot is 0.32484 m and its line, a twelfth of an inch, 2.2558 mm. Three feet eight and a half lines is 440.5 lines:

l = 440.5 × 2.2558 mm = 0.99369 m,  g = π² l/(1 s)² = 9.8073 m/s².

Huygens gave the length to half a line. Read as a least count of half a line, the standard uncertainty is 0.5/√12 = 0.14 line, 0.33 mm, and g carries 3.3 × 10⁻⁴ of its value, 0.0032 m/s². The modern normal gravity at Paris, on the ellipsoid of the Geodetic Reference System of 1980, is 9.8097 m/s², and the seconds pendulum there is 0.99393 m.[@moritz2000grs80] Huygens's length is 0.24 mm short of it, 0.7 of its uncertainty.

Huygens believed his length was universal. Jean Richer went to Cayenne in French Guiana, at 5 degrees north, for the Academy in 1672 to observe Mars and the Sun, and took a pendulum with him. His report, printed in 1679, held what nobody had looked for:

::: forms Richer, Observations ... de Caïenne, chapter X, article 1
The length of the seconds pendulum at Cayenne, against an excellent clock, was found shorter than at Paris by "une ligne & un quart", a line and a quarter, the Paris length being 3 feet 8½ lines. The observation was repeated every week for ten months, several times a week, with the swings very small and visible for 52 minutes.[@richer1679, chap. X, art. 1]
::: modern
A length l = g/π² shorter by Δl means g smaller by Δg = π² Δl. With 1¼ lines = 2.820 mm, Δg = 0.0278 m/s², 0.28 per cent of g: a clock that beats seconds at Paris loses 2 minutes 3 seconds a day at Cayenne.
:::

Richer gave the difference to a quarter of a line. As a least count of a quarter line, the standard uncertainty is 0.25/√12 = 0.072 line. His iron rule, marked at Paris and used in a climate some ten degrees warmer, read lengths short by about 0.05 line; this is a labelled estimate, with iron's expansion of 1.2 × 10⁻⁵ per degree, and it lies inside the uncertainty.

The Earth turns once in a day, and Cayenne, near the equator, goes round a circle of radius 6350 km at 463 m/s; Paris, at 48.8 degrees, goes round one of 4190 km at 306 m/s. By equation {{num:eq:centrifugal}} a body at Cayenne tends to recede from the axis with the quickening v²/r = 0.0338 m/s², at Paris with 0.0223 m/s². The part of it along the vertical, which lightens the bob, is 0.0336 m/s² at Cayenne and 0.0147 m/s² at Paris, which leaves the pull at Cayenne smaller by 0.0189 m/s² on a round Earth, and the seconds pendulum shorter by 0.0189/π² m = 1.92 mm, 0.85 line.

Huygens gave this explanation in 1690. It falls short of Richer's line and a quarter by 0.40 line, 5.5 times the uncertainty: on a round Earth the spin is not enough. Newton put the rest down to the shape of the Earth, flattened at the poles by the same spin, as the chapter on universal gravitation tells.

::: figure richer
{{svg:ch08.richer}}
The seconds pendulum at Paris less the seconds pendulum at Cayenne, in Paris lines. Richer's measurement with its standard uncertainty from the least count of a quarter line; the run on a round, turning Earth; the run on the flattened, turning Earth; and the modern normal gravity of 1980. The round Earth is 5.5 uncertainties short; the flattened Earth agrees within one.
:::

::: sim
Four worlds, `worlds/book/SECONDS_PENDULUM_{PARIS,CAYENNE}_{SPHERE,OBLATE}.scene`, each hold one bob on a thread of Huygens's length 0.99369 m, at rest on the turning Earth at Paris (48.84 degrees) or at Cayenne (4.94 degrees). The worlds are written in the frame of the stars: the point of suspension is carried round the Earth's axis once a sidereal day, 7.292115 × 10⁻⁵ rad/s, and nothing in them names a centrifugal force. The bob's two coordinates are its displacements on the turning ground; its place among the stars follows from them and the time. The round Earth's potential energy is −GM m/r with the engine's GM; the flattened Earth's adds the second zonal term, with J₂ = 1.0826359 × 10⁻³ and the equatorial radius 6378.1366 km, and puts the bob at its distance from the centre on the ellipsoid. Each bob is let go 2 cm from the vertical and stepped by the fourth-order Runge–Kutta rule at 1 ms for 4.2 s. `tools/book_figures/part1_motion_runs.py` reads the half periods, removes the 2.5 × 10⁻⁵ by which a swing of 1.15 degrees outlasts a narrow one, and gives the length that would beat seconds. On the round Earth the lengths are 0.993511 m at Paris and 0.991590 m at Cayenne, a difference of 1.921 mm, 0.852 line, within 0.001 line of the closed form of the spin alone above. On the flattened Earth they are 0.993930 and 0.990989 m, a difference of 2.940 mm, 1.303 line, against 1.300 line from the normal gravity of 1980. Richer's 1.25 ± 0.07 line agrees with the flattened run to 0.7 of its uncertainty. Each run's Hamiltonian, the energy reckoned on the turning ground, which the steady turning leaves constant, is kept to 6 × 10⁻⁸ J in 6.3 × 10⁷ J.
:::

Jean Richer's shortened pendulum in Cayenne turned Huygens's geometric formula v²/r from a curiosity into a probe of the planet's shape. Fall, projectiles, collisions, and circular swings now stood in separate chapters, each with its own exact law. It remained for Newton to gather all four under three short axioms and a single definition of force—the synthesis of Chapter 9.

## Problems

::: problem wheel-recession computational
A wheel of radius 2 m turns once in 4 s. A ball on its rim is let go. Find the recession from the rim after 0.05 s and after 0.10 s by equation {{num:eq:recession}}, and the quickening of the recession. How does it compare with g?
::: shows
v = 2π × 2/4 = 3.14 m/s; s = 0.157 and 0.314 m; EC = s²/2r = 6.2 and 24.7 mm, in the ratio 1 : 4. The quickening v²/r = 4.93 m/s², half of g.
:::

::: problem fifth-proposition derivation
Show from Huygens's Propositions II and V that a body moving round a circle of radius r with the speed it would acquire by falling through the whole radius pulls on its thread with twice its weight.
::: shows
The speed from a fall through r has v² = 2 g r, twice the v² = g r of Proposition V; by Proposition II the tendency on the same circle goes as v², so it is twice the weight.
:::

::: problem clock-at-sea estimate
A circular pendulum clock is regulated at Paris to keep time with its bob swinging out 5 degrees from the vertical. At sea the swing grows to 10 degrees. Using the narrow-swing factor $1 + θ²/16$, with θ the swing from the vertical in radians, estimate how many seconds a day the clock loses, and the error of longitude it makes in a day.
::: shows
The factors are 1.000476 and 1.001904; the swing lengthens by 0.00143, 123 s a day; at 4 minutes of time to a degree, 0.51 degree of longitude a day.
:::

::: problem descent-ratio computational
Check Huygens's 19 1/10 thirds: with π replaced by 355/113, find the time of fall from rest through half a seconds pendulum, and find the length of the seconds pendulum in horary feet that follows from 14 feet 9½ inches fallen in one second.
::: shows
60 × 113/355 = 19.099 thirds. From g/2 = π² l/2, l = 2 × 14.792/π² = 2.998 horary feet, three feet to 0.1 per cent.
:::

::: problem cheeks-length derivation
Use the cheeks of {{ref:fig:cheeks}} to show that the whole arc of a cycloid is four times the diameter of its generating circle: consider the thread when the bob has swung out until the whole thread lies on one cheek.
::: shows
The thread of length $4a$ lies along the whole half cycloid of the cheek, from its cusp to its vertex, so the half arc is $4a = 2 × 2a$ and the whole arc $8a$, four diameters.
:::

::: problem richer-spin estimate
At what latitude would a pendulum on a round, turning Earth be shorter than at Paris by a line and a quarter? Use the vertical part ω² R cos² φ of the tendency to recede, with ω = 7.292 × 10⁻⁵ rad/s and R = 6371 km.
::: shows
The length must shrink by 2.820 mm, so ω²R (cos² φ − cos² 48.84°) = π² × 2.820 × 10⁻³ = 0.0278 m/s², and cos² φ = (0.0278 + 0.0147)/0.0339 = 1.25: no latitude. On a round Earth even the equator falls short by 0.0192 m/s² of spin, 0.86 line.
:::

## Further reading

- Christiaan Huygens, *The Pendulum Clock or Geometrical Demonstrations Concerning the Motion of Pendula as Applied to Clocks*, translated by Richard J. Blackwell (1986), the *Horologium* in English with notes.
- Christiaan Huygens, "De vi centrifuga", in *Œuvres complètes*, volume 16 (1929), the Latin with the editors' French.
- Joella G. Yoder, *Unrolling Time: Christiaan Huygens and the Mathematization of Nature* (1988), for the discovery of the isochronism and the evolutes in 1659.
- Michael R. Matthews, *Time for Science Education* (2000), for the pendulum, the longitude and Richer's clock.
- Dava Sobel and William J. H. Andrewes, *The Illustrated Longitude* (1998), for the longitude at sea from Huygens to Harrison.
