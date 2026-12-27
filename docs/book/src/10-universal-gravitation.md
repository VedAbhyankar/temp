# Universal gravitation

An apple let go from rest at the surface of the Earth falls 4.9 metres in its first second. The Moon, at its mean distance, falls in the same second about 1.4 millimetres toward the Earth: it leaves the straight line along which it was moving by that much, and it is that small fall, repeated every second, that bends its path round the Earth once a month. The ratio of the two falls is very nearly 3600. The Moon is very nearly 60 times as far from the Earth's centre as the apple, and 60 × 60 = 3600. Newton set the two numbers side by side in the third book of the *Principia* in 1687, as the Moon's fall in a minute against a stone's fall in a second, and concluded that the force that holds the Moon in its orbit is the weight of bodies at the Earth, weakened as the square of the distance from the Earth's centre.[@newton1726principia, bk. 3, prop. 4]

Twenty years earlier the comparison could not have been made. The fall from a straight line as a measure of a force came from Huygens's rule for circular motion and Galileo's law of fall ({{ref:ch:8}}). A force that weakens as the square of the distance had been guessed at, but nobody had shown what orbit it gives, and so nobody could test it against Kepler's ellipses. And a distance "from the Earth" means nothing until it is shown that a great ball of matter, pulling from every part of itself, pulls a body outside it as if all its matter were at its centre. Newton found the orbit, and then proved the theorem about the ball, starting from a question put to him about the shape of a path.

## De motu and Hooke's letter {#sec:demotu}

In November 1679 Robert Hooke, secretary of the Royal Society, wrote to Newton in Cambridge to restart a correspondence, and asked his opinion of a hypothesis Hooke had published five years before: that the motions of the planets could be explained by "compounding the celestiall motions of the planetts of a direct motion by the tangent and an attractive motion towards the centrall body".[@koyre1952hooke; @turnbull1960correspondence2] A planet left alone would go on in a straight line along the tangent to its path. A pull toward the Sun bends it off that line, continually, and the orbit is what the two motions make together.

This was a new way to pose the problem. Kepler had a force from the Sun that pushed the planet along its orbit ({{ref:ch:4}}); Descartes had a vortex that carried it. Hooke separated the motion into the part that needs no cause, the uniform motion along a straight line of Descartes's and Huygens's first law, and the part that does, a deflection toward a centre. What Hooke did not have was the law of the pull, or a way to find the orbit it produces. In his letter of 6 January 1680 he gave the law he supposed: "that the Attraction always is in a duplicate proportion to the Distance from the Center Reciprocall",[@nauenberg2005hooke; @turnbull1960correspondence2, 309] the inverse square of the distance. What curve does a body describe under such a pull? Hooke could not prove one.

Newton's reply to the first letter had taken up a different question, the path of a body dropped from a height on the turning Earth, which he drew as a spiral ending at the centre, "describing in its fall a spiral line".[@koyre1952hooke] Hooke answered in December that without the resistance of a medium the path would be a curve like an "elleipse", closing on itself, and that only a resisting medium would bring the body down to the centre.[@koyre1952hooke] The question of the curve under the inverse square was left there. Five years later, in 1684, Edmond Halley visited Newton and asked him what curve a planet would describe if the pull toward the Sun were reciprocal to the square of its distance. Newton's answer, sent to Halley late in that year, was a tract of some four thousand words in Latin, *De motu corporum in gyrum*, "on the motion of bodies in orbit".[@newton1684demotu]

The tract states three definitions, four hypotheses, three theorems and seven problems. Its first theorem and its third problem hold the answer to Hooke's question:

::: forms De motu corporum in gyrum, Theorem 1 and Problem 3
Theorema 1. "Gyrantia omnia radijs ad centrum ductis areas temporibus proportionales describere."

Problema 3. "Gyrat corpus in ellipsi: requiritur lex vis centripetæ tendentis ad umbilicum Ellipseos." The answer: the force is reciprocally "in ratione duplicata distantiæ SP".

And the scholium after it: the greater planets therefore revolve in ellipses having a focus in the centre of the Sun, and with radii drawn to the Sun describe areas proportional to the times, "omninò ut supposuit Keplerus".[@newton1684demotu, Theorem 1, Problem 3 and scholium]
::: modern
Theorem 1: every body that revolves about a centre, by a radius drawn to that centre, describes areas proportional to the times. Problem 3: a body revolves on an ellipse; the law of the centripetal force tending to a focus of the ellipse is required. Answer: the force is inversely as the square of the distance SP from the focus.

Newton's *vis centripeta*, the force "seeking the centre", is a word he made on the model of Huygens's *vis centrifuga* ({{ref:ch:8}}); it names a force by the point it is directed to, and says nothing of what the force is.
:::

Between the tract of 1684 and the *Principia* of 1687 the theorems were extended and the proofs given at length. The first book of the *Principia* opens, after its lemmas on first and last ratios, with the area law, then the measure of a central force, then the ellipse, in the order of the tract.[@newton1726principia, bk. 1, sec. 2–3]

## Central forces sweep equal areas {#sec:areas}

The first proposition of the *Principia* is Kepler's area law, from which Kepler's physics has been taken away. All it needs is the first law of motion, the parallelogram of motions, and the assumption that the force always points to one fixed centre.

::: forms Principia, Book I, Proposition 1
The areas that bodies revolving in orbits describe by radii drawn to an unmoving centre of forces lie in unmoving planes and are proportional to the times in which they are described.[@newton1726principia, bk. 1, prop. 1]
::: modern
For a body pulled toward a fixed point S by any force whose direction always passes through S, the line from S to the body sweeps equal areas in equal times, and the motion lies in one plane through S. The rate of sweeping is half the product of the distance from S and the part of the velocity at right angles to it; the modern form calls that product, times the mass, the angular momentum about S.
:::

Newton's proof replaces the continuous pull by a series of sharp blows, one at the start of each of a number of equal times, and then lets the number grow without end.

::: proof Proposition 1 in modern form
Divide the time into equal intervals. Let the body move in the first interval from A to B with no force acting.

1. In the second interval, if no force acted, the body would move on to c, with Bc equal to AB and in line with it (the first law). The triangles SAB and SBc have equal bases AB and Bc on one line and the same apex S, so they have equal areas.
2. At B, let a single impulse toward S act. Alone it would carry the body along BS through some distance in the interval; combined with the motion Bc, it carries the body to C, the far corner of the parallelogram on Bc and the impulse's motion (Corollary I of the laws). So cC is parallel to BS.
3. The triangles SBc and SBC have the same base SB and their third corners c and C on a line parallel to SB, so they have equal heights and equal areas. Hence SBC equals SBc, which equals SAB.
4. C lies in the plane of S, B and c, which is the plane of S, A and B. The same steps at C, D, E, ... give equal triangles SCD, SDE, ... in equal intervals, all in that plane.
5. Let the number of intervals grow and their length shrink without end, the impulses growing more frequent and each smaller. The polygon ABCDE... has as its last form a curve, the impulses become a force acting continually, and the sum of the triangles swept in any time, being proportional to the number of intervals in that time, stays proportional to the time (Lemma III, Corollary 4).
:::

::: figure prop1-polygon
{{svg:ch10.prop1_polygon}}
Newton's polygon, drawn for impulses of the inverse-square kind at B, C, D and E. Without an impulse the body would go from B to c (dashed); the impulse toward S carries it to C instead, along the green line parallel to BS. The five shaded triangles, swept in equal times, have the same area to the digits shown, though the impulses differ.
:::

Nothing in the proof depends on how large the impulses are, or on how they vary with the distance from S. Every force directed to a fixed centre sweeps equal areas. And the converse is Newton's second proposition: a body that sweeps equal areas in equal times about a point is urged by a force directed to that point, because if the force at B had a part across BS, the corner C would leave the line through c parallel to BS and the triangle SBC would differ from SBc.[@newton1726principia, bk. 1, prop. 2] Kepler's area law, which Kepler had found in Tycho's observations of Mars and believed to hold for every planet, is then the statement that the force on each planet points at the Sun. The third proposition carries the result to a centre that is itself moving and accelerated, as the Earth is when it carries the Moon: the areas the Moon sweeps about the Earth are proportional to the times if the force on the Moon, less the force that accelerates the Earth, points at the Earth.[@newton1726principia, bk. 1, prop. 3]

The area law gives a first corollary at once. Over a short time t the body moves a distance v t along its path, and the triangle it sweeps about S has the height p, the perpendicular from S onto the line of motion, so its area is ½ p v t. Equal areas in equal times mean that p v is the same at every point of the orbit: the speed is inversely as the perpendicular from the centre onto the tangent.[@newton1726principia, bk. 1, prop. 1, cor. 1] At the nearest and farthest points the tangent is at right angles to the radius, p is the distance itself, and the speed is inversely as the distance, the rule Kepler had drawn from the equant at the two apsides ({{ref:ch:4}}).

::: sim
`worlds/book/CENTRAL_FORCES.scene` holds four bodies of 1 kg about one fixed centre, each pulled by its own law and by nothing else, so that four orbits run in one world. The laws are written as potential energies: −GM m/r for the inverse square; (GM m/2r₀³) r² for a pull in proportion to the distance; and $−GM m r₀^ε/((1 + ε) r^{1+ε})$ with ε = 4/243 for the pull as the power 2 4/243 of the distance inversely, which the next section needs. GM is the Earth's, 3.986004418 × 10¹⁴ m³/s², and r₀ = 4 × 10⁸ m, where the three laws pull alike and where every body starts, three of them with the speed 773.24 m/s at right angles to the radius and the fourth with 972.97 m/s. The general solver forms the Lagrangian and steps it by the fourth-order Runge–Kutta rule at 1000 s for 6.1 × 10⁶ s. `tools/book_figures/part1_gravity_runs.py` reads, at every step, the area of the triangle swept by each radius. For the body pulled in proportion to the distance the rate of sweeping stays at 1.546479 × 10¹¹ m²/s to 1 part in 10¹³; for the other three it stays within 1.3 parts in 10⁵ of its start, the step's truncation error where the bodies pass closest to the centre at 2300 m/s. The four laws differ; the areas are equal for all of them.
:::

## The ellipse needs the inverse square {#sec:ellipse}

The area law holds for every central force, and so it cannot tell one law from another. The law shows in the shape of the path. Newton's sixth proposition measures the force from the shape, through the fall from the tangent.

Let the body be at P on its orbit, with S the centre, and let it be at Q a short time t later. Draw the tangent at P, the line from Q parallel to SP that meets the tangent at R, and the perpendicular QT from Q onto SP ({{ref:fig:prop6-measure}}). If no force acted, the body would be on the tangent at the end of the time; QR is how far the force has drawn it off the tangent toward S, the same fall from the tangent that measured Huygens's tendency to recede and Newton's Moon. For a very short time the force can be taken as constant in size and direction, and the fall from rest under a constant force grows as the square of the time (Lemma X, Galileo's law at the very beginning of a motion). Then:

1. the force f is as the fall divided by the square of the time, f ∝ QR/t²;
2. by the area law, the time is as the area swept, the triangle SPQ, whose area is ½ SP × QT when the arc is short, so t ∝ SP × QT;
3. hence $f ∝ QR/(SP² × QT²)$, in the last ratio as Q comes to P.

::: forms Principia, Book I, Proposition 6, Corollary 1
A body P revolves about the centre S on a curve that the straight line PR touches at P. From any other point Q of the curve, QR is drawn parallel to the distance SP and QT at right angles to it. The centripetal force is inversely as the solid SP² × QT²/QR, taken at the size it has in the last ratio, when the points P and Q come together.[@newton1726principia, bk. 1, prop. 6, cor. 1]
::: modern
The force per unit mass toward S is

f = 2h² QR/(SP² QT²),  {#eq:measure}

the ratio taken at its last value as Q comes to P, where h, twice the area swept per unit time, is constant by the area law. The 2 comes from the fall ½ f t², and h t = SP × QT from the area of the triangle; Newton's proportion drops both constants.
:::

::: figure prop6-measure
{{svg:ch10.prop6_measure}}
The construction of Proposition 6 on an ellipse with S at one focus and H at the other. The body is at P and, a short time later, at Q. QR, parallel to SP, is the fall from the tangent at P; QT is the height of the triangle SPQ swept in that time. The arc is drawn long, 27 degrees of the eccentric angle, so that the lines can be told apart; the proposition takes the last ratio of QR to QT² as Q comes to P.
:::

For any orbit and any centre, equation {{num:eq:measure}} turns a question about force into a question about geometry: find the last ratio of QT² to QR. Newton's eleventh proposition finds it for an ellipse with the centre of force at a focus. The answer is a constant length, the same at every point of the ellipse, so that the force is as $1/SP²$.

::: forms Principia, Book I, Proposition 11
A body revolves on an ellipse; the law of the centripetal force tending to a focus of the ellipse is required. The proof ends: the centripetal force is inversely as $L × SP²$, L the principal latus rectum, that is, inversely in the doubled ratio of the distance SP.[@newton1726principia, bk. 1, prop. 11]
::: modern
L is the *latus rectum* of the ellipse, the chord through a focus at right angles to the long axis, of length L = 2b²/a for the semi-axes a and b. The proposition shows that QT²/QR has the last value L at every point P, so that by equation {{num:eq:measure}}

f = 2h²/(L SP²) = h² a/(b² SP²).  {#eq:focus-force}

The constant 2h²/L is the same all round the orbit.
:::

Newton's proof uses three properties of the ellipse from Apollonius's *Conics*, which a reader of 1687 knew as a reader of today knows the theorem of Pythagoras. Let C be the centre of the ellipse, A one end of its long axis, so that CA = a, and B one end of its short axis, CB = b. Through P draw the diameter PCG, and the diameter DK parallel to the tangent at P, which is called the diameter conjugate to PG. Let SP meet DK at E, and let PF be the perpendicular from P onto DK.

1. EP = CA. The line through the other focus H parallel to the tangent meets SP at I. The tangent makes equal angles with SP and HP, so the triangle PHI has equal sides PH and PI; and E, on the line through the centre parallel to HI, bisects SI. So EP = ½ (SP + PI) = ½ (SP + PH) = CA, the two focal distances of a point of an ellipse adding to the long axis.
2. If Q is a point of the ellipse and Qv is drawn parallel to the tangent at P to meet PG at v, then Pv × vG : Qv² = PC² : CD² (Apollonius, *Conics* I.21, for conjugate diameters).
3. The parallelogram on two conjugate semi-diameters has the area of the rectangle on the semi-axes: CD × PF = CA × CB (*Conics* VII.31; Newton's Lemma XII).

::: proof Proposition 11 in modern form
Keep the construction of {{ref:fig:prop6-measure}} and add the points of the three properties. Let Qx be drawn parallel to the tangent, meeting SP at x and PG at v; then PxQR is a parallelogram and QR = Px. Write $L = 2CB²/CA$.

1. The triangles Pxv and PEC are similar (Qx is parallel to DK), so Px is to Pv as PE to PC, which by property 1 is as CA to PC. Hence L × QR is to L × Pv as CA to PC.
2. L × Pv is to Gv × Pv as L to Gv.
3. Gv × Pv is to Qv² as PC² to CD², by property 2.
4. The ratio of Qv² to Qx² comes to 1 as Q comes to P. Qv exceeds Qx by xv, and xv is to Px as CE is to PE, by the same similar triangles; Px, equal to QR, shrinks as the square of the arc while Qx shrinks as the arc itself, so xv : Qx comes to nothing.
5. The triangles QxT and PEF are similar (right angles at T and F, and Qx parallel to EF), so Qx² is to QT² as PE² to PF², that is as CA² to PF², and by property 3 as CD² to CB².
6. Multiply the five ratios. The terms cancel in pairs and leave L × QR in the ratio to QT² of the product $CA × L × PC² × CD²$ to the product $PC × Gv × CD² × CB²$. With $L = 2CB²/CA$ that is the ratio of 2PC to Gv.
7. As Q comes to P, v comes to P and Gv to GP = 2PC. The last ratio of L × QR to QT² is 1: QT²/QR comes to L, at every point P.
8. By Proposition 6 the force is then as $1/(L × SP²)$, and L is fixed for the ellipse: the force is inversely as the square of SP.
:::

The result is the answer to Hooke. A body that moves on an ellipse with the centre of force at a focus is pulled as the inverse square of its distance. Newton showed in the propositions that follow that the same law holds on a hyperbola and a parabola with the centre at a focus, and that the converse holds: a body pulled as the inverse square, started from any place with any velocity, moves on a conic with its focus at the centre, of a kind fixed by its speed.[@newton1726principia, bk. 1, props. 12–13 and cor. 1] Together with the area law and the periods, the three laws Kepler found in the observations are the three facts of a single force, directed to the Sun, inversely as the square of the distance.

The same construction answers the other cases of the tract. For an ellipse with the centre of force at its centre, the force comes out in direct proportion to the distance (Proposition 10, the tract's Problem 2): a body on a spring, pulled back by Hooke's law in two directions at once, moves on an ellipse centred on the point of attachment.[@newton1726principia, bk. 1, prop. 10] An ellipse is thus no proof of the inverse square by itself; the position of the centre of force in it decides the law, and the planets' orbits have the Sun at a focus.

{{ref:fig:central-orbits}} shows the two cases found by stepping the equation of motion from a law of force and a start, with no curve put in. Both bodies start at the same place with the same velocity; the one pulled as the inverse square closes its orbit on an ellipse with the centre at a focus, the one pulled as the distance on an ellipse with the centre at its middle.

::: figure central-orbits
{{svg:ch10.central_orbits}}
Two bodies started together 4 × 10⁸ m from the centre, at 773.24 m/s at right angles to the radius, one pulled as the inverse square of the distance and one in proportion to it, the two pulls equal at the start. Each orbit is drawn for one turn, with the sectors swept in alternate twelfths of the period shaded. The first orbit is an ellipse with the centre at a focus, nearest the centre at 1.7143 × 10⁸ m after half its period of 17.59 days; the second an ellipse with the centre at its middle, nearest at 3.0984 × 10⁸ m after a quarter of its period of 29.14 days.
:::

What if the force is close to the inverse square but not exactly of it? Newton answered in the ninth section of the first book, for an orbit that differs little from a circle. If the force is as the power n − 3 of the distance, a body near the circular orbit swings in and out about it, and goes round through the angle $180°/√n$ from its farthest point to its nearest.[@newton1726principia, bk. 1, prop. 45] For the inverse square, n = 1 and the angle is 180 degrees: the nearest point is opposite the farthest, and the orbit closes on itself. For a pull in proportion to the distance, n = 4 and the angle is 90 degrees, as on the centred ellipse. For any other power the line of the apsides turns, forward if the force falls off faster than the inverse square and backward if more slowly.

Newton used the result in both directions. The apsides of the Moon's orbit advance by about 3 degrees in each revolution. Read through Proposition 45, that is the motion a force as the power 2 4/243 of the distance would give, and in the third book Newton set the advance down to the action of the Sun, which disturbs the Moon's motion about the Earth, so that the Earth's own force may be taken as the inverse square.[@newton1726principia, bk. 1, prop. 45, cor. 1; @newton1726principia, bk. 3, prop. 3] The aphelia of the planets, on the other hand, are very nearly at rest. A departure from the inverse square of the size the Moon shows would move them by degrees in a century, and they do not move so: the force toward the Sun is the inverse square to the precision of the observations.[@newton1726principia, bk. 3, prop. 2]

::: forms Proposition 45 for the power 2 4/243
The force as D^{2 4/243} inversely, D the distance; the apsidal angle from Proposition 45 with n − 3 = −(2 + 4/243).
::: modern
n = 1 − 4/243 = 239/243,

√n = 0.991 738,

180°/√n = 181.500°,

and twice that, from one nearest point to the next, is 363.000°: an advance of 3.000 degrees a revolution, the Moon's 3 degrees.
:::

::: figure apse-rosette
{{svg:ch10.apse_rosette}}
Four turns of the run under the inverse square (left) and under Newton's power 2 4/243 (right), from the same start. The pink lines join the centre to each nearest point. Under the inverse square they lie on one line to a millionth of a degree; under the other law the line of the apsides advances 3.134 degrees a turn on this orbit of eccentricity 0.4.
:::

::: sim
The same run of `worlds/book/CENTRAL_FORCES.scene`. `part1_gravity_runs.py` finds each nearest approach to the centre, refines it by a parabola through the three samples about it, and measures the angle between successive nearest points. Under the inverse square the body comes nearest at 1.714 286 × 10⁸ m every 1 519 879 s, and the line of the apsides turns by less than 2 × 10⁻⁶ degree a turn; the closed form gives the nearest distance a(1 − e) = 1.714 286 × 10⁸ m and the period 2π√(a³/GM) = 1 519 879 s. Under the pull in proportion to the distance the nearest points come at 90 and 270 degrees, every half period of 2 517 683 s. Under the power 2 4/243 the apsides advance 3.134 degrees a turn when the body starts on an orbit of eccentricity about 0.4, and 3.002 degrees a turn for the fourth body, started nearly on a circle, against the 3.000 degrees of Proposition 45, which holds in the limit of a circle. The energy of the four bodies, −1.089 × 10⁶ J, is kept to 1.1 × 10⁻⁴ J.
:::

## The Moon test and the third law {#sec:moon}

The first book of the *Principia* treats forces as mathematical things, directed to centres, varying with distance by assumed laws. The third book, *De mundi systemate*, applies them. It sets down first the phenomena: the moons of Jupiter and of Saturn about their planets, the planets about the Sun and the Moon about the Earth sweep areas in proportion to the times, and the periods of each family go as the 3/2 power of the distances. From them, by the second and forty-fifth propositions of the first book, it draws that the force on each body is directed to its central body and is inversely as the square of the distance.[@newton1726principia, bk. 3, phen. 1–6 and props. 1–3] The fourth proposition then identifies the force on the Moon.

::: forms Principia, Book III, Proposition 4, in summary
The Moon gravitates toward the Earth, and by the force of gravity is continually drawn off from a straight-line motion and kept in its orbit. Its mean distance from the Earth in the syzygies is 59 semidiameters of the Earth by Ptolemy and most astronomers, 60 by Vendelin and Huygens, 60⅓ by Copernicus, 60⅖ by Street, and 56½ by Tycho, which corrected for Tycho's refraction becomes about 60½. Take 60 semidiameters, the period with respect to the fixed stars 27 d 7 h 43 min, and the circumference of the Earth 123 249 600 Paris feet, "as the French have found by mensuration". The Moon, deprived of all its motion and let fall with the whole force that holds it in its orbit, would fall in one minute 15 1/12 Paris feet, the force being the one by which, by the corollary of Proposition 3, it is kept in its orbit. That force, increased in the inverse doubled ratio of the distance, is 60 × 60 times greater at the surface of the Earth; so a body there should fall in one second 15 1/12 feet, or more accurately 15 feet 1 inch 1 4/9 lines. Bodies do fall so: Huygens's pendulum that beats seconds at Paris is 3 Paris feet 8½ lines, and the space fallen in a second is to half that length as the square of the circumference of a circle to the square of its diameter, 15 feet 1 inch 1 7/9 lines. The force that holds the Moon is "that very same force which we commonly call gravity".[@newton1726principia, bk. 3, prop. 4]
::: modern
The fall s from the tangent in a time t, on a circle of radius r gone round in the period T, is the versed sine of the arc 2π t/T, r(1 − cos(2π t/T)), which for a short time is

s = 2π² r t²/T²,  {#eq:versed-sine}

the ½ a t² of Huygens's acceleration a = v²/r with v = 2π r/T. The force at the surface is 60² times the force at r = 60R, and a fall from rest in one second is 1/60² of the fall in one minute under the same force; so the Moon's fall in a minute and a stone's fall in a second should be equal.
:::

Newton's own numbers can be worked through, every one in the units he used.

::: proof The Moon's fall in a minute, from Newton's data
1. The Earth's radius: R = 123 249 600/(2π) = 19 615 783 Paris feet. Newton gives 19 615 800 in Proposition 19.
2. The Moon's distance: r = 60 R = 1 176 947 000 feet.
3. The period: T = 27 × 1440 + 7 × 60 + 43 = 39 343 minutes.
4. The arc gone in a minute: 2π/39 343 = 1.597 03 × 10⁻⁴ radian.
5. The versed sine of that arc at the distance r, by {{ref:eq:versed-sine}}: ½ × 1 176 947 000 × (1.597 03 × 10⁻⁴)² = 15.0090 feet.
6. Newton's figure is 15 1/12 feet, "or more accurately" 15 feet 1 inch 1 4/9 lines, which is 15 + 1/12 + (1 4/9)/144 = 15.0934 feet.
7. The ratio of step 6 to step 5 is 1.005 62. In the corollary to the third proposition Newton estimates that the Sun's action draws the Moon away from the Earth with a force that is to the Moon's centripetal force as 1 to 178 29/40, and increases the mean force in the ratio of 178 29/40 to 177 29/40 to remove it.[@newton1726principia, bk. 3, prop. 3, cor.] That ratio is 1.005 63, and 15.0090 × 1.005 63 = 15.0934 feet, Newton's figure to the last line he printed.
:::

On the other side stands Huygens's pendulum. A seconds pendulum of 440½ lines makes, by Huygens's rule of {{ref:ch:8}}, a fall in one second of π² × 440.5/2 = 2173.78 lines, which is 15 feet 1 inch 1 7/9 lines. The Moon's fall, carried to the ground by the inverse square, gives 2173.45 lines. The two agree to one part in 6500.

That agreement is far closer than the data allow. The inferred fall goes as the cube of the distance assumed, since the fall at the Moon goes as r and the scaling to the ground as r²; so a distance of 60½ radii, Tycho's corrected figure, in place of 60 moves it by 2.5 per cent, and the list of distances Newton printed spans more than 20 per cent. Newton noted at the end of the proposition that, if the Earth and the Moon both revolve about their common centre of gravity, the distance of their centres comes out about 60½ radii.[@newton1726principia, bk. 3, prop. 4] Richard Westfall argued in 1973 that the agreement of the second and third editions to the last line was made by Newton's choice of the distance and of the corrections, and that its precision was meant to persuade.[@westfall1973fudge, 754–755] The proposition needs less than the sixth digit. It needs the agreement to within the spread of the distances, and that holds by a wide margin.

The run tells the same story with the Moon as it is. {{ref:fig:moon-month}} follows it through a sidereal month from the place and velocity the modern ephemeris gives for 7 January 1610. The Moon's distance swings between 56.96 and 63.56 radii, and its fall in a minute, which goes as the inverse square of the distance, between 16.88 and 13.67 Paris feet. Averaged over the month the fall is 15.113 feet, against Newton's 15 1/12. The apple of the same world falls 15.115 feet in its first second: the Moon in a minute, on the mean of the month, falls what the apple falls in a second, to two parts in ten thousand.

::: figure moon-month
{{svg:ch10.moon_month}}
The Moon through a month, from the run that starts on 7 January 1610. Above, its distance from the Earth's centre in Earth radii, beside Newton's 60. Below, its fall toward the Earth in one minute, in Paris feet, with its mean over the sidereal month (blue, dotted), Newton's 15 1/12 feet (pink) and Huygens's fall in a second, 15.096 feet (green). The fall follows the distance as its inverse square.
:::

::: sim
`worlds/book/MOON_TEST.scene` holds the Sun, the Earth and the Moon at JPL's places and velocities of 7 January 1610 (DE441), with the masses of Park et al., and an apple of 0.1 kg let go from rest at the Earth's mean radius, 6371.0088 km from its centre, on the side away from the Sun. Every pair is joined by Newton's law; the places are taken from the Earth's centre and the velocities from the Earth's velocity at the start, a change of origin and a uniform motion added to every body, which changes no law of motion. The general solver steps the world by the fourth-order Runge–Kutta rule at 0.05 s for one minute. `part1_gravity_runs.py` measures each body's departure from the straight line along which it started, relative to the Earth's centre. In the first second the apple falls 4.910 11 m, 15.115 Paris feet; the Moon, at 362 998 km, 56.977 radii, falls 1.523 44 mm. The ratio of the falls is 3223.0. The square of the ratio of the distances is 3246.3. The difference is the two corrections of Newton's last paragraph and of his third proposition: the Earth is drawn toward the Moon too, which raises the Moon's fall relative to the Earth by the factor 1 + m/M = 1.012 30, and on this day the Sun, 145 degrees from the Moon, drew the Moon from the Earth by 0.51 per cent of the Earth's pull; together they give 3223.2. In the first minute the Moon falls 5.4842 m, 16.883 Paris feet. The apple, on a round Earth that does not turn, falls 0.13 per cent farther in a second than Huygens's 15.096 feet at Paris; the turning of the Earth at Paris takes 0.0147 m/s² off the pull ({{ref:ch:8}}), 0.15 per cent.

`worlds/book/MOON_MONTH.scene` runs the Sun, the Earth and the Moon from the same start for 27.8 days at a step of 600 s. The Moon's distance runs from 362 883 to 404 925 km, and its direction returns to where it started after 27.3141 days, 27 d 7 h 32 min, against Newton's 27 d 7 h 43 min and the modern mean sidereal month of 27.3217 days; one month differs from the mean by the Sun's disturbance. The mean of the distance over the month is 60.40 radii. The Moon's fall toward the Earth in each minute, from the run's places by the second difference over three steps, averages 4.9092 m, 15.113 Paris feet. The Earth's pull alone at the same places, G(M + m)/r², would give 15.155 feet: the ratio of the two, 1.002 82, is the Sun's mean pull of the Moon away from the Earth, 1/355 of the Earth's. Newton's ratio, 178 29/40 to 177 29/40, is 1.005 63, twice as large; with the run's ratio his 15.0090 feet would become 15.051. The energy is kept to 1.6 parts in 10¹⁴.
:::

The fourth proposition identifies the Moon's force with the weight of bodies at the Earth. The fifth, sixth and seventh carry the identification to every body and every pair. The force that holds the moons of Jupiter is the weight of the moons toward Jupiter, by the same argument from the same phenomena. Each planet then pulls on the Sun as the Sun pulls on it, by the third law of motion: the attraction is a mutual action between two bodies, and the pull of the Sun on Jupiter is matched by an equal and opposite pull of Jupiter on the Sun. And the weight of a body toward a planet is proportional to the body's quantity of matter, as Newton's pendulums of gold, silver, lead, glass, sand, salt, wood, water and wheat showed to one part in a thousand.[@newton1726principia, bk. 3, props. 5–6]

::: forms Principia, Book III, Proposition 7
Gravitation happens in bodies universally, and is proportional to the quantity of matter in the individual bodies.[@newton1726principia, bk. 3, prop. 7]
::: modern
For two bodies of masses m₁ and m₂ at the distance r between their centres, each pulls the other along the line between them with the force

F = G m₁ m₂/r².  {#eq:newton-law}

The proportion to m₁ is the sixth proposition, the equality of weight and quantity of matter; the proportion to m₂ follows from it by the third law of motion, since the pull of the first body on the second equals the pull of the second on the first; the 1/r² is the Moon test and the planets' orbits. The constant G is the modern form's. Newton wrote proportions, and no experiment of his period could separate G from the mass of a planet: the orbits give the product G M of each central body and nothing else. Cavendish's torsion balance of 1798, which weighed the pull between balls of lead, separated them; it belongs to Part II.
:::

The mutual pull changes the problem of two bodies. If the Sun pulls Jupiter, Jupiter pulls the Sun, and neither stays fixed: both go round their common centre of gravity, which the third law keeps at rest or in uniform motion. Newton showed that each then describes about the common centre a figure similar to the one it would describe about the other if that were held fixed, and that the period is shortened as if the central body's quantity of matter were increased by the moving body's.[@newton1726principia, bk. 1, props. 59–60] For the Earth and the Moon this is not small. The Moon's mass is 1/81.3 of the Earth's, and the Moon's acceleration relative to the Earth is G(M + m)/r², 1.2 per cent more than the Earth's pull alone, which is the correction behind Newton's remark of 60½ radii and behind the run's 3223 against 3246.

## Spheres attract as points {#sec:spheres}

The Moon test treats the Earth as if its whole quantity of matter were at its centre, and measures the apple's distance from that centre. But the apple stands on the Earth's surface, and the matter of the Earth is spread all round it, some of it within a metre, some of it nearly thirteen thousand kilometres away, pulling in every direction. That the sum of all those pulls is directed to the centre, and equals the pull of the whole mass placed there, is a theorem, and the twelfth section of the first book proves it.

The case of a body inside a hollow shell comes first, and it is the easier.

::: forms Principia, Book I, Proposition 70
If equal centripetal forces tend to each point of a spherical surface, decreasing in the doubled ratio of the distances from the points, a corpuscle placed within the surface is not attracted by those forces in any direction.[@newton1726principia, bk. 1, prop. 70]
::: modern
A thin uniform spherical shell exerts no net pull on a body anywhere inside it, under a pull between points that goes as the inverse square of their distance.
:::

::: figure prop70-cones
{{svg:ch10.prop70_cones}}
Newton's proof of Proposition 70. Two narrow cones with their apex at the point P inside the shell, opposite each other, cut the shell in the small areas HI and KL. The areas are as the squares of their distances from P, and each pulls on P as its area divided by the square of its distance, so the two pulls are equal and opposite. Every line through P makes such a pair, and the whole shell is used up by the pairs.
:::

::: proof Proposition 70 in modern form
Let P be a point inside a uniform thin shell, and draw through P any line, meeting the shell at two points. About that line draw a narrow double cone with its apex at P, cutting the shell in the small areas HI on one side and KL on the other.

1. The two cones are similar, so the small sections of them made at right angles to the line are as the squares of their distances from P.
2. The shell cuts the two cones obliquely, but at equal angles, because a chord of a sphere makes equal angles with the sphere at its two ends. So the areas HI and KL are in the same ratio as the right sections: as the squares of the distances PH and PK.
3. Each small area is a quantity of matter in proportion to its area, and pulls on P as that quantity divided by the square of its distance. The pulls of HI and KL are therefore as PH²/PH² and PK²/PK²: equal, and along one line in opposite directions.
4. Let the cones become narrower without end. In the last ratio the steps are exact, and every part of the shell belongs to exactly one pair of opposite cones about P. The pulls cancel in pairs, and the whole shell pulls P not at all.
:::

The proof uses the inverse square at step 3 and nowhere else. Under any other law the pulls of the two areas would be as PH²/PHⁿ and PK²/PKⁿ, unequal unless PH = PK, and a body inside a shell would be drawn toward the nearer wall or the farther.

A body outside the shell is the harder case. Newton's proof of the seventy-first proposition compares two shells of different sizes with points outside them at distances in the same ratio, and pairs off the small rings that cut both.[@newton1726principia, bk. 1, prop. 71] A shorter route uses the cones of the seventieth, drawn from a point inside.

::: forms Principia, Book I, Proposition 71
With the same supposed, a corpuscle placed outside the spherical surface is attracted toward the centre of the sphere with a force inversely as the square of its distance from that centre.[@newton1726principia, bk. 1, prop. 71]
::: modern
A thin uniform shell of mass M and radius R pulls a body of mass m at the distance D > R from its centre with the force G M m/D², directed to the centre: as a point of mass M at the centre would.
:::

::: proof Proposition 71 by the cones of Proposition 70
Let S be the centre of the shell, P the body outside it at SP = D, and P′ the point of SP inside the shell with SP′ = R²/D. Let Q be any point of the shell.

1. The triangles SP′Q and SQP have the angle at S in common, and SP′ : SQ = (R²/D) : R = R : D = SQ : SP. They are similar, so the angle SQP′ equals the angle SPQ, and QP′ : QP = R : D at every point Q.
2. Draw a narrow cone with its apex at P′ through Q; it cuts from the shell a small area a, at the angle SQP′ with its right section. If ω is the area that the cone cuts from a sphere of unit radius about P′, the area of the right section at Q is $ω QP′²$, and $a = ω QP′²/cos SQP′$.
3. The small area pulls on P along QP, as $a/QP²$. The part of that pull along PS is $a cos SPQ/QP²$. By step 1, $cos SPQ = cos SQP′$, and by step 2 this is $ω QP′²/QP² = ω R²/D²$.
4. The parts of the pulls across PS cancel in pairs by the symmetry of the shell about the line SP.
5. Every ray from P′ meets the shell once, so the small areas ω, summed over all the cones about P′, make the whole surface of the unit sphere, 4π (Archimedes).
6. The pull along PS is therefore, for a shell whose matter is σ to the unit of area,

   G m σ × 4π R²/D² = G (4πR²σ) m/D² = G M m/D².
:::

::: figure prop71-inverse-point
{{svg:ch10.prop71_inverse_point}}
The construction of the proof, for a shell of radius 1 and a body P at 1.8 from the centre S. P′ lies on SP at 1/1.8 from S. For any point Q of the shell the triangles SP′Q and SQP are similar, so the two angles marked in green are equal and QP′ is to QP as 1 to 1.8 wherever Q is; the narrow cone from P′ through Q cuts the small area whose pull on P the proof follows.
:::

A uniform solid sphere is a nest of such shells, each pulling an outside body as a point at the common centre, and the whole sphere pulls in the same way (Proposition 74), and the same holds when the density changes from one shell to the next, as long as it is the same all round at each distance from the centre (Proposition 76).[@newton1726principia, bk. 1, props. 74 and 76] The Earth may be replaced by a point at its centre for a body anywhere outside it, the Sun for the planets, and each planet for its moons. The law of equation {{num:eq:newton-law}}, stated for bodies whose size is small beside their distance, holds without change for spheres at any distance at which they do not touch, with r the distance of their centres.

Both propositions are about a smooth shell, whose matter is spread evenly over its surface. A shell built of separate points obeys them only in the limit of many points, and {{ref:fig:shell-points}} shows how near two such shells come: the pull outside is that of a point at the centre to a few parts in ten thousand, and the pull inside, at half the radius, is a thousandth of what a point at the centre would exert there or less.

::: figure shell-points
{{svg:ch10.shell_points}}
A shell of radius 1 m and mass 10¹⁰ kg made of 162 equal point masses at the vertices of a geodesic sphere, seen along an axis, with the starting places of a body outside it at 2 m from the centre and one inside at 0.5 m. Let go from rest, the outside body falls in 1 s as a twin falls toward a single point of the whole mass, to 3.7 parts in 10⁴ (5.7 in 10⁴ for a shell of 42 points); the inside body moves 0.52 mm (1.05 mm for 42 points), where a point of the whole mass at the centre would have drawn it 1.33 m.
:::

::: sim
`worlds/book/SHELL_ATTRACTS_AS_POINT_42.scene` and `SHELL_ATTRACTS_AS_POINT_162.scene`, written by `tools/book_figures/part1_gravity_shell.py`, build a shell of radius 1 m and mass 10¹⁰ kg from 42 and from 162 equal point masses, fixed at the vertices of a geodesic sphere: the icosahedron, its triangles divided once or twice and the new vertices pushed out to the sphere. Three bodies of 1 kg are let go from rest: one outside the shell at 2 m from its centre, one inside at 0.5 m, both along a direction that passes through no vertex, and a twin of the outside body 2 m from a single point of the whole mass. Each body's potential energy is the sum of −G mᵢ m/rᵢ over the points that pull it, written term by term, so the world states nothing but Newton's law between pairs of points. The general solver steps it by the fourth-order Runge–Kutta rule at 0.01 s for 1 s.

| Points of the shell | outside body moved (m) | its twin moved (m) | outside ÷ twin − 1 | inside body moved (m) |
|---|---|---|---|---|
| 42 | 0.084 674 | 0.084 626 | 5.7 × 10⁻⁴ | 0.001 051 |
| 162 | 0.084 657 | 0.084 626 | 3.7 × 10⁻⁴ | 0.000 520 |

The outside body follows its twin to 3.7 parts in 10⁴ with 162 points, and the inside body moves 0.000 520 m, where a point of the shell's mass at its centre would have drawn it 1.33 m. A shell of points is not a smooth shell: near each point the pull is that point's, and the difference from the smooth shell is carried by the first moment of the points' arrangement that does not vanish, the sixth for the symmetry of the icosahedron. The differences shrink as the points are made more numerous, the inside body's motion by a factor of 2.0 and the outside body's departure from its twin by 1.5 from 42 points to 162, toward Newton's zero inside and his point at the centre outside. The energy is kept to 2 × 10⁻¹³ J.
:::

Inside a uniform solid sphere, at a distance r from its centre, the shells outside r pull nothing by Proposition 70, and those inside pull as a point of their mass, which is to the whole as r³ : R³. The pull is then as (r³/R³)/r², in proportion to r: a body in a tunnel through a uniform Earth would be pulled back toward the centre as by a spring, the case of Proposition 10.[@newton1726principia, bk. 1, prop. 73]

With Proposition 73 the question that Newton and Hooke argued in 1679 has its answer ({{ref:sec:demotu}}). Let a ball fall from the top of a tower 100 m high on the equator, through an Earth that it passes freely. Among the stars the ball starts with the speed of the tower's top, carried round by the turning Earth: ω(R + h) = 7.292 115 × 10⁻⁵ rad/s × 6 371 108.8 m = 464.59 m/s, eastward and at right angles to the radius. Over its first 100 m the Earth pulls it as a point at the centre; below the surface the pull per unit mass is ω₀² r, in proportion to the distance r, with ω₀² = GM/R³. A pull in proportion to the distance acts on each axis apart. Take the x axis through the tower and the y axis eastward: the part of the pull along x is ω₀² x, toward the centre, and the part along y is ω₀² y. A point going uniformly round a circle of radius ρ at the angular speed ω₀ is pulled toward the centre with ω₀² ρ ({{ref:ch:8}}), and the part of that pull along either axis is ω₀² times the point's distance along that axis. So the shadow of such a point on an axis is pulled as the ball is. Along x the ball starts at rest at the distance a, as the shadow of a point on the circle of radius a; along y it starts at 0 with the speed v, as the shadow of a point on the circle of radius v/ω₀. With the time t counted from the release,

x = a cos ω₀t,  y = (v/ω₀) sin ω₀t.  {#eq:tunnel-ellipse}

The path is an ellipse with its centre at the Earth's centre, Proposition 10's case: its semi-axes are a, the distance of the tower's top, and b = v/ω₀, and its period 2π/ω₀ is the same for every ellipse. With GM = 3.986 004 418 × 10¹⁴ m³/s² and R = 6 371 008.8 m, ω₀ = 1.241 528 × 10⁻³ rad/s, the period is 5060.8 s, 84.3 minutes, and b = 464.59/(1.241 528 × 10⁻³) = 374 207 m. The ball passes 374 km from the centre, goes on to the far side of the Earth, and comes back: it never reaches the centre. That is Hooke's "elleipse". Only a resistance in the Earth's matter brings it down to the centre, on a spiral like the one Newton drew.

::: figure fall-1679
{{svg:ch10.fall_1679}}
The run of the question of 1679: two balls let go together from a tower 100 m high on the equator, drawn among the stars for 10 200 s, the Earth's surface dashed. Left, the ball that meets no resistance goes round an ellipse with the centre of the Earth at its middle, passing 374 km from the centre, and returns to its start after 5060.8 s, when the tower has turned 21.1 degrees east. Right, the ball in a resisting Earth spirals in, each swing smaller than the last.
:::

::: sim
`worlds/book/HOOKE_NEWTON_FALL_1679.scene` lets go two balls of 1 kg from 6 371 108.8 m from the Earth's centre with the tower's speed, 464.588 58 m/s. The Earth is a uniform sphere through which they pass freely: its potential energy per kilogram is −GM/r outside and −GM(3R² − r²)/(2R³) inside, written in one line with the functions `smaller` and `larger`. The second ball is also resisted by a medium written as the Rayleigh function ½ k|𝐯|², with k = 2 × 10⁻⁴ kg/s, a force −k𝐯 that makes each swing die as $e^{−kt/2m}$, by the factor e in 10 000 s. This medium is invented for the comparison. The general solver steps the world by the fourth-order Runge–Kutta rule at 5 s for 10 200 s. `tools/book_figures/part1_gravity_runs.py` reads the runs:

- the free ball keeps to the ellipse of equation {{num:eq:tunnel-ellipse}}, its place at each step within 3.5 m of the ellipse's through the first turn and within 8.1 m through the second. The departure comes from the first and last 100 m of each swing, above the surface, where the pull is a point's and weaker than the spring's; halving the step to 2.5 s changes the places read by less than a millimetre. The ball is on the far side at 2530 s, 179.998 degrees from the tower among the stars, and back at its start at 5060 s;
- in one period the Earth turns 21.1 degrees, so the free ball comes back up where the tower stood 84 minutes before, 2350 km west of it;
- the resisted ball passes nearest the centre at 327, 254, 197 and 153 km, at 1335, 3875, 6410 and 8950 s. Its far points are 4942.7, 3834.5, 2974.8 and 2307.8 km from the centre, at 2540, 5075, 7615 and 10 155 s, against $R e^{−kt/2m}$ = 4942.0, 3835.4, 2975.1 and 2307.8 km at those times. They agree to 0.03 per cent, the far points being read at the steps of 5 s. Its swing is slower than the free ball's, with the period 2π/√(ω₀² − (k/2m)²) = 5077.3 s.
:::

The Earth is not quite a sphere, and the third book draws the consequence. A turning Earth whose parts all pull one another as the inverse square must bulge at the equator, where the tendency to recede from the axis lightens the weight. Newton, taking the Earth's matter as uniform, found its diameter at the equator to its axis as 230 to 229, and from that figure and the turning a pull that shrinks from the poles to the equator, so that a seconds pendulum must be shortened as it is carried south.[@newton1726principia, bk. 3, props. 19–20] That is the rest of Richer's line and a quarter at Cayenne, which the turning of a round Earth left unexplained ({{ref:ch:8}}). The modern flattening is 1 part in 298.26, smaller than Newton's 1 in 230 because the Earth is denser toward its centre than at its surface.[@moritz2000grs80]

## Problems

::: problem moon-fall-modern computational
With the modern mean distance of the Moon, 384 400 km, and its sidereal period, 27.3217 days, find its fall in one minute by equation {{num:eq:versed-sine}}, in metres and in Paris feet (0.324 84 m), and the fall at the Earth's mean radius, 6371.0 km, that the inverse square gives for one second. Compare it with G(M + m)/2R² for the Earth's GM = 3.986 × 10¹⁴ m³/s².
::: shows
The fall in a minute is 2π² × 3.844 × 10⁸ × 60²/(2 360 595)² = 4.902 m, 15.09 Paris feet; scaled by (384 400/6371)² = 3640.3 to the ground and by 1/3600 to one second, 4.957 m, against G(M + m)/2R² = 4.970 m: the Moon's fall is smaller by 0.26 per cent, the Sun's mean pull away from the Earth.
:::

::: problem prop1-areas derivation
In Newton's construction of Proposition 1, show that if the impulse at B has a part at right angles to BS, the triangle SBC is no longer equal to SBc, and so that equal areas in equal times require a force directed to S (Proposition 2).
::: shows
The impulse's part along BS moves C on the line through c parallel to SB, which keeps the height over SB; a part across BS moves C off that line, changing the height and with it the area.
:::

::: problem tunnel estimate
A body is dropped into a straight tunnel through the centre of a uniform Earth of radius 6371 km and surface pull 9.82 m/s². Use the end of {{ref:sec:spheres}} and the period of a body on an ellipse centred on the centre of force to find how long it takes to come out at the other side.
::: shows
The pull is (g/R) r toward the centre, the case of Proposition 10, with the period 2π√(R/g) = 5061 s; the crossing takes half of it, 2530 s, 42 minutes, whatever the tunnel's starting point, the same time as a body skimming the surface takes for half a turn.
:::

::: problem shell-other-law derivation
Repeat step 3 of the proof of Proposition 70 for a pull that goes as the inverse cube of the distance. Toward which wall is a body inside the shell drawn?
::: shows
The pulls of HI and KL are as PH²/PH³ = 1/PH and 1/PK: the nearer area pulls harder, and the body is drawn toward the nearer wall.
:::

::: problem apsides computational
By Proposition 45, through what angle does a body go from its farthest point to its nearest on a nearly circular orbit when the force is inversely as the power 5/2 of the distance, as 1/r^{5/2}? How many degrees does the line of the apsides turn in a revolution, and in which direction?
::: shows
n − 3 = −2.5, n = 0.5, the angle 180°/√0.5 = 254.6°; twice it is 509.1°, an advance of 149.1° a revolution, forward, since the force falls off faster than the inverse square.
:::

## Further reading

- Isaac Newton, *The Principia: Mathematical Principles of Natural Philosophy*, translated by I. Bernard Cohen and Anne Whitman (1999), with Cohen's guide to the propositions used here.
- S. Chandrasekhar, *Newton's Principia for the Common Reader* (1995), every proposition of this chapter worked through again.
- John Herivel, *The Background to Newton's Principia* (1965), the manuscripts of *De motu* in Latin and English.
- Alexandre Koyré, "An Unpublished Letter of Robert Hooke to Isaac Newton" (1952), for the correspondence of 1679.
